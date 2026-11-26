"""Cross-source leakage and partition-isolation regression tests."""

from __future__ import annotations

import hashlib
import sqlite3
from collections import Counter

import pytest

import security_analyzer_v1_ml.x2a_leakage as leakage
from security_analyzer_v1_ml.x2a_dataset import (
    SOURCE_PHIUSIIL,
    SOURCE_PHRESHPHISH,
    AdaptedSourceRow,
    X2ADatasetError,
    initialize_x2a_database,
    process_adapted_rows,
)
from security_analyzer_v1_ml.x2a_leakage import (
    PARTITION_RATIOS,
    build_leakage_graph_and_partitions,
)


def _database(rows: list[AdaptedSourceRow]) -> sqlite3.Connection:
    database = sqlite3.connect(":memory:")
    initialize_x2a_database(database)
    process_adapted_rows(
        database=database,
        rows=rows,
        counters=Counter(),
        records_digest=hashlib.sha256(),
    )
    return database


def test_cross_source_duplicate_is_one_partition_component() -> None:
    rows = [
        AdaptedSourceRow(
            source=SOURCE_PHIUSIIL,
            source_key="1",
            raw_url="https://same.example/help",
            label=0,
        ),
        AdaptedSourceRow(
            source=SOURCE_PHRESHPHISH,
            source_key="1",
            raw_url="https://same.example/help",
            label=0,
        ),
        AdaptedSourceRow(
            source=SOURCE_PHIUSIIL,
            source_key="2",
            raw_url="https://different.test/login",
            label=1,
        ),
        AdaptedSourceRow(
            source=SOURCE_PHRESHPHISH,
            source_key="2",
            raw_url="https://another.invalid/verify",
            label=1,
        ),
    ]
    database = _database(rows)
    report = build_leakage_graph_and_partitions(database)
    partitions = {
        row[0]
        for row in database.execute(
            "SELECT partition_name FROM records WHERE exact_digest = "
            "(SELECT exact_digest FROM records GROUP BY exact_digest HAVING COUNT(*)=2)"
        )
    }
    assert len(partitions) == 1
    exact = next(
        item for item in report.relationship_statistics if item.relationship == "exact"
    )
    assert exact.cross_source_groups == 1
    assert report.prohibited_partition_crossings == {
        "exact": 0,
        "normalized": 0,
        "redacted_template": 0,
        "hard_component": 0,
        "unassigned_usable_rows": 0,
    }
    assert set(report.partition_counts) == set(PARTITION_RATIOS)
    database.close()


def test_mixed_label_component_is_quarantined_without_majority_vote() -> None:
    database = _database(
        [
            AdaptedSourceRow(
                source=SOURCE_PHIUSIIL,
                source_key="1",
                raw_url="https://conflict.example/path",
                label=0,
            ),
            AdaptedSourceRow(
                source=SOURCE_PHRESHPHISH,
                source_key="1",
                raw_url="https://conflict.example/path",
                label=1,
            ),
        ]
    )
    report = build_leakage_graph_and_partitions(database)
    assert report.mixed_label_components == 1
    assert report.mixed_label_rows_quarantined == 2
    rows = database.execute(
        "SELECT label, partition_name, quarantine_reason FROM records ORDER BY label"
    ).fetchall()
    assert rows == [
        (0, None, "mixed_label_component"),
        (1, None, "mixed_label_component"),
    ]
    database.close()


def test_same_label_domain_groups_are_isolated_without_becoming_classifier_input() -> (
    None
):
    database = _database(
        [
            AdaptedSourceRow(
                source=SOURCE_PHIUSIIL,
                source_key="1",
                raw_url="https://a.shared.example/first",
                label=0,
            ),
            AdaptedSourceRow(
                source=SOURCE_PHRESHPHISH,
                source_key="2",
                raw_url="https://b.shared.example/second",
                label=0,
            ),
        ]
    )
    report = build_leakage_graph_and_partitions(database)
    assert report.domain_groups_hard_isolated >= 1
    assert report.source_identity_classifier_feature is False
    assert (
        len({row[0] for row in database.execute("SELECT partition_name FROM records")})
        == 1
    )
    database.close()


def test_graph_preconditions_and_repeat_partitioning_fail_closed() -> None:
    empty = sqlite3.connect(":memory:")
    initialize_x2a_database(empty)
    with pytest.raises(X2ADatasetError, match="empty"):
        build_leakage_graph_and_partitions(empty)
    empty.close()
    database = _database(
        [
            AdaptedSourceRow(
                source=SOURCE_PHIUSIIL,
                source_key="1",
                raw_url="https://example.com/help",
                label=0,
            )
        ]
    )
    build_leakage_graph_and_partitions(database)
    with pytest.raises(X2ADatasetError, match="already exist"):
        build_leakage_graph_and_partitions(database)
    database.close()


def test_internal_bounds_and_helpers() -> None:
    disjoint = leakage._DisjointSet(3)
    assert disjoint.union(1, 2) is True
    assert disjoint.union(1, 2) is False
    assert disjoint.find(2) == disjoint.find(1)
    assert leakage._percentile([], 0.5) == 0.0
    assert leakage._unsigned64(-1) == (1 << 64) - 1
    database = sqlite3.connect(":memory:")
    initialize_x2a_database(database)
    with pytest.raises(X2ADatasetError, match="not approved"):
        leakage._union_ordered_relationship(
            database,
            disjoint,
            column="record_id",
            relationship="invalid",
        )
    database.close()


def test_partition_objective_keeps_every_source_class_in_all_three_splits() -> None:
    rows = [
        AdaptedSourceRow(
            source=source,
            source_key=f"{source}-{label}-{index}",
            raw_url=f"https://unit-{source[-3:]}-{label}-{index}.example{index}.com/"
            f"path-{source[-3:]}-{label}-{index}",
            label=label,
        )
        for source in (SOURCE_PHIUSIIL, SOURCE_PHRESHPHISH)
        for label in (0, 1)
        for index in range(40)
    ]
    database = _database(rows)
    hard = leakage._DisjointSet(len(rows))
    domain = leakage._DisjointSet(len(rows))
    assignments = leakage._assign_partitions(database, hard, domain, frozenset())
    counts: Counter[tuple[str, str, int]] = Counter()
    for identifier, source, label in database.execute(
        "SELECT id, source, label FROM records"
    ):
        unit = domain.find(hard.find(int(identifier)))
        counts[(assignments[unit], str(source), int(label))] += 1
    for split in PARTITION_RATIOS:
        for source in (SOURCE_PHIUSIIL, SOURCE_PHRESHPHISH):
            assert counts[(split, source, 0)] > 0
            assert counts[(split, source, 1)] > 0
    database.close()

"""Hierarchical leakage isolation and development partitioning for X2A."""

from __future__ import annotations

import hashlib
import sqlite3
from array import array
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, replace
from typing import Final

from security_analyzer_v1.modeling.json_io import canonical_json_bytes

from security_analyzer_v1_ml.x2a_dataset import (
    SOURCE_PHIUSIIL,
    SOURCE_PHRESHPHISH,
    X2ADatasetError,
)

LEAKAGE_GRAPH_VERSION: Final = "cross-source-url-leakage-graph-1.0.0"
PARTITION_POLICY_VERSION: Final = "source-aware-three-way-groups-1.0.0"
TEMPLATE_HARD_GROUP_CAP: Final = 512
DOMAIN_HARD_GROUP_CAP: Final = 2_500
NEAR_DUPLICATE_BUCKET_CAP: Final = 128
NEAR_DUPLICATE_HAMMING_MAX: Final = 8
NEAR_DUPLICATE_BAND_BITS: Final = 16
PARTITION_RATIOS: Final = {"train": 0.70, "validation": 0.15, "calibration": 0.15}
_SOURCE_CLASS_KEYS: Final = (
    (SOURCE_PHIUSIIL, 0),
    (SOURCE_PHIUSIIL, 1),
    (SOURCE_PHRESHPHISH, 0),
    (SOURCE_PHRESHPHISH, 1),
)


@dataclass(frozen=True, slots=True)
class RelationshipStatistics:
    relationship: str
    duplicate_groups: int
    rows_in_duplicate_groups: int
    cross_source_groups: int
    cross_source_rows: int
    mixed_label_groups: int
    oversized_groups_skipped: int


@dataclass(frozen=True, slots=True)
class LeakagePartitionReport:
    report_version: str
    leakage_graph_version: str
    partition_policy_version: str
    source_rows_before_mixed_label_quarantine: dict[str, int]
    relationship_statistics: tuple[RelationshipStatistics, ...]
    near_duplicate_edges: int
    cross_source_near_duplicate_edges: int
    mixed_label_components: int
    mixed_label_rows_quarantined: int
    hard_component_count: int
    largest_hard_component_rows: int
    median_hard_component_rows: float
    p95_hard_component_rows: float
    domain_groups_hard_isolated: int
    domain_groups_diagnostic_only_mixed_label: int
    domain_groups_diagnostic_only_oversized: int
    partition_unit_count: int
    partition_counts: dict[str, dict[str, dict[str, int]]]
    prohibited_partition_crossings: dict[str, int]
    final_test_created: bool
    source_identity_classifier_feature: bool
    report_digest: str


class _DisjointSet:
    def __init__(self, size: int) -> None:
        self.parent = array("I", range(size + 1))
        self.rank = array("B", [0]) * (size + 1)

    def find(self, value: int) -> int:
        parent = self.parent
        root = value
        while parent[root] != root:
            root = parent[root]
        while parent[value] != value:
            next_value = parent[value]
            parent[value] = root
            value = next_value
        return root

    def union(self, left: int, right: int) -> bool:
        left_root = self.find(left)
        right_root = self.find(right)
        if left_root == right_root:
            return False
        if self.rank[left_root] < self.rank[right_root]:
            left_root, right_root = right_root, left_root
        self.parent[right_root] = left_root
        if self.rank[left_root] == self.rank[right_root]:
            self.rank[left_root] += 1
        return True


def build_leakage_graph_and_partitions(
    database: sqlite3.Connection,
) -> LeakagePartitionReport:
    """Build hard identity/family groups and source-aware development splits."""

    row_count = int(database.execute("SELECT COUNT(*) FROM records").fetchone()[0])
    if row_count < 1:
        raise X2ADatasetError("X2A development dataset is empty")
    identifiers = [
        int(row[0]) for row in database.execute("SELECT id FROM records ORDER BY id")
    ]
    if identifiers != list(range(1, row_count + 1)):
        raise X2ADatasetError("X2A record identifiers are not contiguous")
    existing = int(
        database.execute(
            "SELECT COUNT(*) FROM records WHERE partition_name IS NOT NULL"
        ).fetchone()[0]
    )
    if existing:
        raise X2ADatasetError("X2A development partitions already exist")

    disjoint = _DisjointSet(row_count)
    relationship_reports = [
        _union_ordered_relationship(
            database, disjoint, column="exact_digest", relationship="exact"
        ),
        _union_ordered_relationship(
            database,
            disjoint,
            column="normalized_digest",
            relationship="normalized",
        ),
        _union_ordered_relationship(
            database,
            disjoint,
            column="template_digest",
            relationship="redacted_template",
            group_cap=TEMPLATE_HARD_GROUP_CAP,
        ),
    ]
    near_edges, cross_source_near_edges = _union_near_duplicates(database, disjoint)
    mixed_roots, mixed_rows = _quarantine_mixed_label_components(database, disjoint)
    component_sizes = _write_hard_component_ids(database, disjoint, mixed_roots)
    domain_disjoint, domain_counts = _domain_partition_groups(
        database, disjoint, mixed_roots
    )
    assignments = _assign_partitions(database, disjoint, domain_disjoint, mixed_roots)
    _write_partitions(database, disjoint, domain_disjoint, mixed_roots, assignments)
    crossings = _verify_partition_isolation(database)
    if any(crossings.values()):
        raise X2ADatasetError("A prohibited relationship crosses development splits")
    database.execute(
        "CREATE INDEX IF NOT EXISTS ix_x2a_partition ON records(partition_name)"
    )
    database.commit()

    source_rows = {
        str(source): int(count)
        for source, count in database.execute(
            "SELECT source, COUNT(*) FROM records GROUP BY source ORDER BY source"
        )
    }
    partition_counts = _partition_counts(database)
    component_values = sorted(component_sizes.values())
    report = LeakagePartitionReport(
        report_version="x2a-leakage-partition-report-1.0.0",
        leakage_graph_version=LEAKAGE_GRAPH_VERSION,
        partition_policy_version=PARTITION_POLICY_VERSION,
        source_rows_before_mixed_label_quarantine=source_rows,
        relationship_statistics=tuple(relationship_reports),
        near_duplicate_edges=near_edges,
        cross_source_near_duplicate_edges=cross_source_near_edges,
        mixed_label_components=len(mixed_roots),
        mixed_label_rows_quarantined=mixed_rows,
        hard_component_count=len(component_values),
        largest_hard_component_rows=max(component_values, default=0),
        median_hard_component_rows=_percentile(component_values, 0.50),
        p95_hard_component_rows=_percentile(component_values, 0.95),
        domain_groups_hard_isolated=domain_counts["hard"],
        domain_groups_diagnostic_only_mixed_label=domain_counts["mixed"],
        domain_groups_diagnostic_only_oversized=domain_counts["oversized"],
        partition_unit_count=len(assignments),
        partition_counts=partition_counts,
        prohibited_partition_crossings=crossings,
        final_test_created=False,
        source_identity_classifier_feature=False,
        report_digest="",
    )
    digest = hashlib.sha256(canonical_json_bytes(asdict(report))).hexdigest()
    return replace(report, report_digest=digest)


def _union_ordered_relationship(
    database: sqlite3.Connection,
    disjoint: _DisjointSet,
    *,
    column: str,
    relationship: str,
    group_cap: int | None = None,
) -> RelationshipStatistics:
    if column not in {"exact_digest", "normalized_digest", "template_digest"}:
        raise X2ADatasetError("Leakage relationship column is not approved")
    duplicate_groups = 0
    duplicate_rows = 0
    cross_source_groups = 0
    cross_source_rows = 0
    mixed_label_groups = 0
    oversized = 0
    current: str | None = None
    group: list[tuple[int, str, int]] = []

    def finish() -> None:
        nonlocal duplicate_groups, duplicate_rows, cross_source_groups
        nonlocal cross_source_rows, mixed_label_groups, oversized
        if len(group) < 2:
            return
        duplicate_groups += 1
        duplicate_rows += len(group)
        sources = {source for _identifier, source, _label in group}
        labels = {label for _identifier, _source, label in group}
        if len(sources) > 1:
            cross_source_groups += 1
            cross_source_rows += len(group)
        if len(labels) > 1:
            mixed_label_groups += 1
        if group_cap is not None and len(group) > group_cap:
            oversized += 1
            return
        first = group[0][0]
        for identifier, _source, _label in group[1:]:
            disjoint.union(first, identifier)

    # The interpolated column is allowlisted immediately above.
    query = f"SELECT {column}, id, source, label FROM records ORDER BY {column}, id"  # nosec B608
    for digest, identifier, source, label in database.execute(query):
        digest_text = str(digest)
        if current is not None and digest_text != current:
            finish()
            group = []
        current = digest_text
        group.append((int(identifier), str(source), int(label)))
    finish()
    return RelationshipStatistics(
        relationship=relationship,
        duplicate_groups=duplicate_groups,
        rows_in_duplicate_groups=duplicate_rows,
        cross_source_groups=cross_source_groups,
        cross_source_rows=cross_source_rows,
        mixed_label_groups=mixed_label_groups,
        oversized_groups_skipped=oversized,
    )


def _union_near_duplicates(
    database: sqlite3.Connection, disjoint: _DisjointSet
) -> tuple[int, int]:
    edges: set[tuple[int, int]] = set()
    cross_source_edges = 0
    for shift in range(0, 64, NEAR_DUPLICATE_BAND_BITS):
        expression = f"((near_signature >> {shift}) & 65535)"
        query = (
            "SELECT "
            # The expression uses only fixed integer shifts.
            f"{expression} AS band, id, near_signature, source "  # nosec B608
            f"FROM records ORDER BY {expression}, id"
        )
        current: int | None = None
        bucket: list[tuple[int, int, str]] = []

        def finish(items: list[tuple[int, int, str]]) -> None:
            nonlocal cross_source_edges
            if len(items) < 2 or len(items) > NEAR_DUPLICATE_BUCKET_CAP:
                return
            for left_index, (left_id, left_signature, left_source) in enumerate(items):
                for right_id, right_signature, right_source in items[left_index + 1 :]:
                    pair = (left_id, right_id)
                    if pair in edges:
                        continue
                    distance = (
                        _unsigned64(left_signature) ^ _unsigned64(right_signature)
                    ).bit_count()
                    if distance > NEAR_DUPLICATE_HAMMING_MAX:
                        continue
                    edges.add(pair)
                    if left_source != right_source:
                        cross_source_edges += 1
                    disjoint.union(left_id, right_id)

        for band, identifier, signature, source in database.execute(query):
            band_value = int(band)
            if current is not None and band_value != current:
                finish(bucket)
                bucket = []
            current = band_value
            bucket.append((int(identifier), int(signature), str(source)))
        finish(bucket)
    return len(edges), cross_source_edges


def _quarantine_mixed_label_components(
    database: sqlite3.Connection, disjoint: _DisjointSet
) -> tuple[frozenset[int], int]:
    masks: dict[int, int] = defaultdict(int)
    for identifier, label in database.execute("SELECT id, label FROM records"):
        masks[disjoint.find(int(identifier))] |= 1 << int(label)
    mixed = frozenset(root for root, mask in masks.items() if mask == 3)
    updates: list[tuple[str, int]] = []
    quarantines: list[tuple[str, str, int, str]] = []
    for identifier, record_id, source, label in database.execute(
        "SELECT id, record_id, source, label FROM records"
    ):
        if disjoint.find(int(identifier)) not in mixed:
            continue
        updates.append(("mixed_label_component", int(identifier)))
        quarantines.append(
            (str(source), str(record_id), int(label), "mixed_label_component")
        )
    database.executemany(
        "UPDATE records SET quarantine_reason = ? WHERE id = ?", updates
    )
    database.executemany(
        "INSERT OR IGNORE INTO quarantine VALUES (?, ?, ?, ?)", quarantines
    )
    return mixed, len(updates)


def _write_hard_component_ids(
    database: sqlite3.Connection,
    disjoint: _DisjointSet,
    mixed_roots: frozenset[int],
) -> Counter[int]:
    sizes: Counter[int] = Counter()
    updates: list[tuple[str, int]] = []
    for (identifier,) in database.execute("SELECT id FROM records ORDER BY id"):
        root = disjoint.find(int(identifier))
        if root in mixed_roots:
            continue
        sizes[root] += 1
        component_id = hashlib.sha256(f"x2a-hard\0{root}".encode()).hexdigest()
        updates.append((component_id, int(identifier)))
        if len(updates) >= 10_000:
            database.executemany(
                "UPDATE records SET hard_component_id = ? WHERE id = ?", updates
            )
            updates.clear()
    database.executemany(
        "UPDATE records SET hard_component_id = ? WHERE id = ?", updates
    )
    return sizes


def _domain_partition_groups(
    database: sqlite3.Connection,
    hard: _DisjointSet,
    mixed_roots: frozenset[int],
) -> tuple[_DisjointSet, Counter[str]]:
    count = int(database.execute("SELECT MAX(id) FROM records").fetchone()[0])
    domain = _DisjointSet(count)
    statistics: Counter[str] = Counter()
    current: str | None = None
    group: list[tuple[int, int]] = []

    def finish() -> None:
        usable = [item for item in group if hard.find(item[0]) not in mixed_roots]
        if not usable:
            return
        labels = {label for _identifier, label in usable}
        if len(labels) > 1:
            statistics["mixed"] += 1
            return
        if len(usable) > DOMAIN_HARD_GROUP_CAP:
            statistics["oversized"] += 1
            return
        statistics["hard"] += 1
        first_root = hard.find(usable[0][0])
        for identifier, _label in usable[1:]:
            domain.union(first_root, hard.find(identifier))

    for digest, identifier, label in database.execute(
        "SELECT registered_domain_digest, id, label "
        "FROM records ORDER BY registered_domain_digest, id"
    ):
        digest_text = str(digest)
        if current is not None and digest_text != current:
            finish()
            group = []
        current = digest_text
        group.append((int(identifier), int(label)))
    finish()
    return domain, statistics


def _assign_partitions(
    database: sqlite3.Connection,
    hard: _DisjointSet,
    domain: _DisjointSet,
    mixed_roots: frozenset[int],
) -> dict[int, str]:
    units: dict[int, Counter[tuple[str, int]]] = defaultdict(Counter)
    totals: Counter[tuple[str, int]] = Counter()
    for identifier, source, label in database.execute(
        "SELECT id, source, label FROM records ORDER BY id"
    ):
        hard_root = hard.find(int(identifier))
        if hard_root in mixed_roots:
            continue
        unit = domain.find(hard_root)
        key = (str(source), int(label))
        units[unit][key] += 1
        totals[key] += 1

    targets = {
        split: {key: totals[key] * ratio for key in _SOURCE_CLASS_KEYS}
        for split, ratio in PARTITION_RATIOS.items()
    }
    current = {split: Counter[tuple[str, int]]() for split in PARTITION_RATIOS}
    assignments: dict[int, str] = {}
    ordered_units = sorted(
        units,
        key=lambda unit: (
            -sum(units[unit].values()),
            hashlib.sha256(f"x2a-partition\0{unit}".encode()).hexdigest(),
        ),
    )
    for unit in ordered_units:
        counts = units[unit]
        choices: list[tuple[float, str]] = []
        for candidate_split in PARTITION_RATIOS:
            score = 0.0
            for split in PARTITION_RATIOS:
                for key in _SOURCE_CLASS_KEYS:
                    target = max(1.0, targets[split][key])
                    projected = current[split][key]
                    if split == candidate_split:
                        projected += counts[key]
                    error = (projected - target) / target
                    score += error**2
                    if projected > target:
                        score += 2.0 * error**2
            tie = (
                int(
                    hashlib.sha256(f"{unit}\0{candidate_split}".encode()).hexdigest()[
                        :8
                    ],
                    16,
                )
                / 0xFFFFFFFF
            )
            choices.append((score + tie * 1e-9, candidate_split))
        selected = min(choices)[1]
        assignments[unit] = selected
        current[selected].update(counts)
    return assignments


def _write_partitions(
    database: sqlite3.Connection,
    hard: _DisjointSet,
    domain: _DisjointSet,
    mixed_roots: frozenset[int],
    assignments: dict[int, str],
) -> None:
    updates: list[tuple[str, int]] = []
    for (identifier,) in database.execute("SELECT id FROM records ORDER BY id"):
        hard_root = hard.find(int(identifier))
        if hard_root in mixed_roots:
            continue
        updates.append((assignments[domain.find(hard_root)], int(identifier)))
        if len(updates) >= 10_000:
            database.executemany(
                "UPDATE records SET partition_name = ? WHERE id = ?", updates
            )
            updates.clear()
    database.executemany("UPDATE records SET partition_name = ? WHERE id = ?", updates)


def _verify_partition_isolation(database: sqlite3.Connection) -> dict[str, int]:
    output: dict[str, int] = {}
    for relationship, column in (
        ("exact", "exact_digest"),
        ("normalized", "normalized_digest"),
        ("hard_component", "hard_component_id"),
    ):
        query = (
            "SELECT COUNT(*) FROM (SELECT "
            # The column comes only from the fixed tuple above.
            f"{column} FROM records WHERE partition_name IS NOT NULL "  # nosec B608
            f"GROUP BY {column} HAVING COUNT(DISTINCT partition_name) > 1)"
        )
        output[relationship] = int(database.execute(query).fetchone()[0])
    output["redacted_template"] = int(
        database.execute(
            "SELECT COUNT(*) FROM (SELECT template_digest FROM records "
            "WHERE partition_name IS NOT NULL GROUP BY template_digest "
            "HAVING COUNT(*) <= ? AND COUNT(DISTINCT partition_name) > 1)",
            (TEMPLATE_HARD_GROUP_CAP,),
        ).fetchone()[0]
    )
    output["unassigned_usable_rows"] = int(
        database.execute(
            "SELECT COUNT(*) FROM records "
            "WHERE quarantine_reason IS NULL AND partition_name IS NULL"
        ).fetchone()[0]
    )
    return output


def _partition_counts(
    database: sqlite3.Connection,
) -> dict[str, dict[str, dict[str, int]]]:
    output = {
        split: {
            source: {"benign": 0, "phish": 0}
            for source in (SOURCE_PHIUSIIL, SOURCE_PHRESHPHISH)
        }
        for split in PARTITION_RATIOS
    }
    for split, source, label, count in database.execute(
        "SELECT partition_name, source, label, COUNT(*) FROM records "
        "WHERE partition_name IS NOT NULL "
        "GROUP BY partition_name, source, label"
    ):
        output[str(split)][str(source)]["phish" if int(label) else "benign"] = int(
            count
        )
    return output


def _percentile(values: list[int], fraction: float) -> float:
    if not values:
        return 0.0
    position = (len(values) - 1) * fraction
    lower = int(position)
    upper = min(lower + 1, len(values) - 1)
    weight = position - lower
    return values[lower] * (1.0 - weight) + values[upper] * weight


def _unsigned64(value: int) -> int:
    return value if value >= 0 else value + (1 << 64)

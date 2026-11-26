"""Safe aggregate characterization and hashing capacity analysis for X2A."""

from __future__ import annotations

import math
import re
import sqlite3
from dataclasses import asdict, dataclass
from typing import Any, Final

from security_analyzer_v1_ml.character_hashing import (
    CHARACTER_HASHING_VERSION,
    CollisionAnalysis,
    analyze_hash_capacity,
)
from security_analyzer_v1_ml.url_text_normalization import (
    FRAGMENT_PRESENT,
    USERINFO_PRESENT,
)
from security_analyzer_v1_ml.x2a_dataset import (
    SOURCE_PHIUSIIL,
    SOURCE_PHRESHPHISH,
    X2ADatasetError,
)

ANALYSIS_VERSION: Final = "x2a-safe-aggregate-analysis-1.0.0"
HASH_SAMPLE_PER_SOURCE_CLASS: Final = 1_000
_REPRESENTATION_COLUMNS: Final = (
    "domain_preserving_suffix_text",
    "domain_preserving_suffix_shape",
    "domain_preserving_suffix_removed",
    "domain_masked_suffix_text",
    "domain_masked_suffix_shape",
    "domain_masked_suffix_removed",
)
_SAFE_QUERY_TAIL: Final = re.compile(
    r"\?<QUERY_KEY_(?:AUTHENTICATION|PAYMENT|REDIRECT|TRACKING|NEUTRAL|UNKNOWN)>="
    r"<(?:QUERY_VALUE|EMBEDDED_URL)>"
    r"(?:&<QUERY_KEY_(?:AUTHENTICATION|PAYMENT|REDIRECT|TRACKING|NEUTRAL|UNKNOWN)>="
    r"<(?:QUERY_VALUE|EMBEDDED_URL)>)*$"
)


@dataclass(frozen=True, slots=True)
class GroupConcentration:
    rows: int
    unique_groups: int
    effective_group_count: float
    top_1_share: float
    top_10_share: float
    top_100_share: float
    singleton_group_fraction: float
    frequent_group_fraction: float


@dataclass(frozen=True, slots=True)
class TargetConcentration:
    rows: int
    null_rows: int
    non_null_rows: int
    unique_targets: int
    effective_target_count: float
    top_1_share_of_non_null: float
    top_10_share_of_non_null: float


def analyze_development_dataset(database: sqlite3.Connection) -> dict[str, Any]:
    """Produce only aggregate, non-row-reconstructive X2A evidence."""

    total_rows = int(database.execute("SELECT COUNT(*) FROM records").fetchone()[0])
    usable_rows = int(
        database.execute(
            "SELECT COUNT(*) FROM records WHERE partition_name IS NOT NULL"
        ).fetchone()[0]
    )
    if total_rows < 1 or usable_rows < 1:
        raise X2ADatasetError("X2A partitions are unavailable for analysis")
    domain = {
        label_name: asdict(
            _group_concentration(
                database,
                column="registered_domain_digest",
                source=SOURCE_PHRESHPHISH,
                label=label,
            )
        )
        for label_name, label in (("benign", 0), ("phish", 1))
    }
    target = {
        label_name: asdict(_target_concentration(database, label=label))
        for label_name, label in (("benign", 0), ("phish", 1))
    }
    dates = _date_characterization(database)
    hashing = _hashing_analysis(database, total_rows=usable_rows)
    privacy = _privacy_audit(database)
    source_balance = _source_partition_balance(database)
    return {
        "analysis_version": ANALYSIS_VERSION,
        "total_accepted_rows_before_mixed_label_quarantine": total_rows,
        "usable_partitioned_rows": usable_rows,
        "phreshphish_train_domain_by_class": domain,
        "phreshphish_train_target_by_class": target,
        "phreshphish_train_dates": dates,
        "source_partition_balance": source_balance,
        "hashing": hashing,
        "source_prediction_diagnostic": {
            "status": "ready_for_x2b_not_run",
            "diagnostic_target_only": True,
            "classifier_feature": False,
            "representations": [
                "url-lexical-1.0.0",
                "domain-preserving URL text",
                "domain-masked URL text",
                "eventual combined representations",
            ],
        },
        "privacy_audit": privacy,
        "model_training_performed": False,
        "final_test_created": False,
        "phreshphish_test_used": False,
        "phiusiil_final_tests_unsealed": False,
    }


def _group_concentration(
    database: sqlite3.Connection,
    *,
    column: str,
    source: str,
    label: int,
) -> GroupConcentration:
    if column != "registered_domain_digest":
        raise X2ADatasetError("Unsupported concentration group")
    counts = [
        int(row[0])
        for row in database.execute(
            # The interpolated column is allowlisted immediately above.
            f"SELECT COUNT(*) FROM records WHERE source = ? AND label = ? "  # nosec B608
            f"GROUP BY {column} ORDER BY COUNT(*) DESC",
            (source, label),
        )
    ]
    rows = sum(counts)
    unique = len(counts)
    return GroupConcentration(
        rows=rows,
        unique_groups=unique,
        effective_group_count=_effective_count(counts),
        top_1_share=sum(counts[:1]) / max(1, rows),
        top_10_share=sum(counts[:10]) / max(1, rows),
        top_100_share=sum(counts[:100]) / max(1, rows),
        singleton_group_fraction=sum(value == 1 for value in counts) / max(1, unique),
        frequent_group_fraction=sum(value >= 5 for value in counts) / max(1, unique),
    )


def _target_concentration(
    database: sqlite3.Connection, *, label: int
) -> TargetConcentration:
    rows, nulls = database.execute(
        "SELECT COUNT(*), SUM(target_digest IS NULL) FROM records "
        "WHERE source = ? AND label = ?",
        (SOURCE_PHRESHPHISH, label),
    ).fetchone()
    counts = [
        int(row[0])
        for row in database.execute(
            "SELECT COUNT(*) FROM records WHERE source = ? AND label = ? "
            "AND target_digest IS NOT NULL GROUP BY target_digest "
            "ORDER BY COUNT(*) DESC",
            (SOURCE_PHRESHPHISH, label),
        )
    ]
    row_count = int(rows)
    null_count = int(nulls or 0)
    non_null = row_count - null_count
    return TargetConcentration(
        rows=row_count,
        null_rows=null_count,
        non_null_rows=non_null,
        unique_targets=len(counts),
        effective_target_count=_effective_count(counts),
        top_1_share_of_non_null=sum(counts[:1]) / max(1, non_null),
        top_10_share_of_non_null=sum(counts[:10]) / max(1, non_null),
    )


def _date_characterization(database: sqlite3.Connection) -> dict[str, Any]:
    output: dict[str, Any] = {}
    for name, label in (("benign", 0), ("phish", 1)):
        rows, missing, minimum, maximum = database.execute(
            "SELECT COUNT(*), SUM(observed_date_ordinal IS NULL), "
            "MIN(observed_date_ordinal), MAX(observed_date_ordinal) "
            "FROM records WHERE source = ? AND label = ?",
            (SOURCE_PHRESHPHISH, label),
        ).fetchone()
        month_counts = {
            str(month): int(count)
            for month, count in database.execute(
                "SELECT observed_month, COUNT(*) FROM records "
                "WHERE source = ? AND label = ? AND observed_month IS NOT NULL "
                "GROUP BY observed_month ORDER BY observed_month",
                (SOURCE_PHRESHPHISH, label),
            )
        }
        output[name] = {
            "rows": int(rows),
            "missing_dates": int(missing or 0),
            "minimum_ordinal": int(minimum) if minimum is not None else None,
            "maximum_ordinal": int(maximum) if maximum is not None else None,
            "month_counts": month_counts,
        }
    return output


def _hashing_analysis(
    database: sqlite3.Connection, *, total_rows: int
) -> dict[str, Any]:
    samples: dict[str, list[str]] = {column: [] for column in _REPRESENTATION_COLUMNS}
    select_columns = ", ".join(_REPRESENTATION_COLUMNS)
    for source in (SOURCE_PHIUSIIL, SOURCE_PHRESHPHISH):
        for label in (0, 1):
            rows = database.execute(
                # Columns come only from the fixed module tuple.
                f"SELECT {select_columns} FROM records "  # nosec B608
                "WHERE source = ? AND label = ? AND partition_name IS NOT NULL "
                "ORDER BY record_id LIMIT ?",
                (source, label, HASH_SAMPLE_PER_SOURCE_CLASS),
            )
            for row in rows:
                for index, column in enumerate(_REPRESENTATION_COLUMNS):
                    samples[column].append(str(row[index]))
    analyses: dict[str, CollisionAnalysis] = {
        column: analyze_hash_capacity(texts, estimated_total_rows=total_rows)
        for column, texts in samples.items()
    }
    dimensions = sorted(
        {
            capacity.dimension
            for analysis in analyses.values()
            for capacity in analysis.capacities
        }
    )
    worst_collision = {
        dimension: max(
            next(
                item.collision_fraction
                for item in analysis.capacities
                if item.dimension == dimension
            )
            for analysis in analyses.values()
        )
        for dimension in dimensions
    }
    worst_estimated_bytes = {
        dimension: max(
            next(
                item.estimated_csr_bytes
                for item in analysis.capacities
                if item.dimension == dimension
            )
            for analysis in analyses.values()
        )
        for dimension in dimensions
    }
    selected = min(
        dimensions,
        key=lambda dimension: (worst_collision[dimension], dimension),
    )
    return {
        "implementation": CHARACTER_HASHING_VERSION,
        "sample_per_source_class": HASH_SAMPLE_PER_SOURCE_CLASS,
        "sample_rows_per_representation": len(next(iter(samples.values()))),
        "analyses": {name: asdict(analysis) for name, analysis in analyses.items()},
        "worst_collision_fraction_by_dimension": {
            str(key): value for key, value in worst_collision.items()
        },
        "worst_estimated_csr_bytes_by_dimension": {
            str(key): value for key, value in worst_estimated_bytes.items()
        },
        "selected_dimension_for_x2b": selected,
        "selection_rule": (
            "lowest worst observed collision fraction; smaller dimension breaks "
            "an exact tie"
        ),
        "model_matrix_materialized": False,
        "full_model_matrix_trained": False,
    }


def _privacy_audit(database: sqlite3.Connection) -> dict[str, Any]:
    columns = {str(row[1]) for row in database.execute("PRAGMA table_info(records)")}
    prohibited_columns = sorted(columns & {"url", "raw_url", "raw_query", "fragment"})
    residual_query_values = 0
    residual_fragment_values = 0
    residual_userinfo_values = 0
    select_columns = ", ".join(_REPRESENTATION_COLUMNS)
    for row in database.execute(
        # Columns come only from the fixed module tuple.
        f"SELECT {select_columns} FROM records"  # nosec B608
    ):
        for value in row:
            query, fragment, userinfo = _representation_privacy_violations(str(value))
            residual_query_values += query
            residual_fragment_values += fragment
            residual_userinfo_values += userinfo
    passed = not (
        prohibited_columns
        or residual_query_values
        or residual_fragment_values
        or residual_userinfo_values
    )
    return {
        "passed": passed,
        "prohibited_columns": prohibited_columns,
        "residual_query_value_rows": residual_query_values,
        "residual_fragment_value_rows": residual_fragment_values,
        "residual_userinfo_value_rows": residual_userinfo_values,
        "raw_urls_retained": False,
        "hashing_is_encryption": False,
        "vocabulary_artifact_persisted": False,
    }


def _representation_privacy_violations(text: str) -> tuple[int, int, int]:
    """Validate component markers without treating safe path punctuation as data."""

    scheme_end = text.find("://")
    if scheme_end < 0:
        return (1, 1, 1)
    authority_start = scheme_end + 3
    authority_end = text.find("/", authority_start)
    if authority_end < 0:
        authority_end = len(text)
    authority = text[authority_start:authority_end]
    userinfo_violation = int(
        "@" in authority
        and not (
            authority.startswith(f"{USERINFO_PRESENT}@") and authority.count("@") == 1
        )
    )

    fragment_marker = f"#{FRAGMENT_PRESENT}"
    fragment_count = text.count(FRAGMENT_PRESENT)
    fragment_violation = int(
        fragment_count > 1
        or (fragment_count == 1 and not text.endswith(fragment_marker))
    )
    body = text[: -len(fragment_marker)] if text.endswith(fragment_marker) else text

    query_start = body.rfind("?<QUERY_KEY_")
    query_violation = 0
    if query_start >= 0 and not _SAFE_QUERY_TAIL.fullmatch(body[query_start:]):
        query_violation = 1
    return (query_violation, fragment_violation, userinfo_violation)


def _source_partition_balance(
    database: sqlite3.Connection,
) -> dict[str, dict[str, dict[str, int]]]:
    output: dict[str, dict[str, dict[str, int]]] = {}
    for partition, source, label, count in database.execute(
        "SELECT partition_name, source, label, COUNT(*) FROM records "
        "WHERE partition_name IS NOT NULL "
        "GROUP BY partition_name, source, label "
        "ORDER BY partition_name, source, label"
    ):
        partition_value = str(partition)
        source_value = str(source)
        output.setdefault(partition_value, {}).setdefault(
            source_value, {"benign": 0, "phish": 0}
        )["phish" if int(label) else "benign"] = int(count)
    return output


def _effective_count(counts: list[int]) -> float:
    total = sum(counts)
    if total == 0:
        return 0.0
    denominator = sum((count / total) ** 2 for count in counts)
    return 0.0 if math.isclose(denominator, 0.0) else 1.0 / denominator

"""Safe aggregate and capacity analysis tests for X2A."""

from __future__ import annotations

import hashlib
import sqlite3
from collections import Counter
from datetime import date

import pytest

import security_analyzer_v1_ml.x2a_analysis as analysis_module
from security_analyzer_v1_ml.x2a_analysis import analyze_development_dataset
from security_analyzer_v1_ml.x2a_dataset import (
    SOURCE_PHIUSIIL,
    SOURCE_PHRESHPHISH,
    AdaptedSourceRow,
    X2ADatasetError,
    initialize_x2a_database,
    process_adapted_rows,
)
from security_analyzer_v1_ml.x2a_leakage import build_leakage_graph_and_partitions


def test_analysis_is_aggregate_private_and_training_free() -> None:
    database = sqlite3.connect(":memory:")
    initialize_x2a_database(database)
    rows = [
        AdaptedSourceRow(
            source=SOURCE_PHIUSIIL,
            source_key="1",
            raw_url="https://phi.example/help",
            label=0,
        ),
        AdaptedSourceRow(
            source=SOURCE_PHIUSIIL,
            source_key="2",
            raw_url="https://phi.invalid/login",
            label=1,
        ),
        AdaptedSourceRow(
            source=SOURCE_PHRESHPHISH,
            source_key="1",
            raw_url="https://fresh.example/help?token=private-value",
            label=0,
            observed_date=date(2025, 1, 2),
        ),
        AdaptedSourceRow(
            source=SOURCE_PHRESHPHISH,
            source_key="2",
            raw_url="https://fresh.invalid/login",
            label=1,
            observed_date=date(2025, 2, 3),
            raw_target="Example Target",
        ),
    ]
    process_adapted_rows(
        database=database,
        rows=rows,
        counters=Counter(),
        records_digest=hashlib.sha256(),
    )
    build_leakage_graph_and_partitions(database)
    report = analyze_development_dataset(database)
    assert report["model_training_performed"] is False
    assert report["final_test_created"] is False
    assert report["hashing"]["selected_dimension_for_x2b"] in {
        1 << 18,
        1 << 19,
        1 << 20,
    }
    assert report["hashing"]["model_matrix_materialized"] is False
    assert report["privacy_audit"]["passed"] is True
    assert report["source_prediction_diagnostic"]["classifier_feature"] is False
    assert "private-value" not in str(report)
    assert "Example Target" not in str(report)
    database.close()


def test_analysis_preconditions_and_group_allowlist() -> None:
    database = sqlite3.connect(":memory:")
    initialize_x2a_database(database)
    with pytest.raises(X2ADatasetError, match="unavailable"):
        analyze_development_dataset(database)
    with pytest.raises(X2ADatasetError, match="Unsupported"):
        analysis_module._group_concentration(
            database, column="record_id", source=SOURCE_PHIUSIIL, label=0
        )
    assert analysis_module._effective_count([]) == 0.0
    database.close()


def test_privacy_audit_is_component_aware_for_safe_path_punctuation() -> None:
    safe = (
        "https://example.com/path?mark=shape#part@name"
        "?<QUERY_KEY_UNKNOWN>=<QUERY_VALUE>#<FRAGMENT_PRESENT>"
    )
    assert analysis_module._representation_privacy_violations(safe) == (0, 0, 0)
    assert analysis_module._representation_privacy_violations(
        "https://raw-user@example.com/path"
    ) == (0, 0, 1)
    assert analysis_module._representation_privacy_violations(
        "https://example.com/path?<QUERY_KEY_UNKNOWN>=raw"
    ) == (1, 0, 0)
    assert analysis_module._representation_privacy_violations(
        "https://example.com/path#<FRAGMENT_PRESENT>/extra"
    ) == (0, 1, 0)

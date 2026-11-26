"""Privacy, freeze, metric, and one-time-state tests for PhreshPhish X1."""

from __future__ import annotations

import importlib.util
import socket
import sys
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np
import pyarrow as pa
import pytest
from security_analyzer_v1.analysis.url.vector import URL_FEATURE_NAMES

from security_analyzer_v1_ml.network_guard import DestinationNetworkBlocked

SCRIPT = Path(__file__).parents[2] / "scripts" / "phreshphish_x1.py"
sys.path.insert(0, str(SCRIPT.parents[1]))
SPEC = importlib.util.spec_from_file_location("phreshphish_x1", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
x1 = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = x1
SPEC.loader.exec_module(x1)


def _batch(urls: list[str]) -> pa.RecordBatch:
    count = len(urls)
    return pa.record_batch(
        [
            pa.array([f"{index + 1:064x}" for index in range(count)]),
            pa.array(urls),
            pa.array(
                ["benign" if index % 2 == 0 else "phish" for index in range(count)]
            ),
            pa.array([date(2025, 9, index + 1) for index in range(count)]),
            pa.array(
                [None if index % 2 == 0 else "Example Brand" for index in range(count)]
            ),
        ],
        names=list(x1.PROJECTED_COLUMNS),
    )


def _rows(count: int = 400) -> Any:
    values = np.zeros((count, len(URL_FEATURE_NAMES)), dtype=np.float64)
    values[:, URL_FEATURE_NAMES.index("scheme_is_https")] = 1
    labels = np.asarray([index % 2 for index in range(count)], dtype=np.int64)
    groups = np.arange(count, dtype=np.int64)
    return x1.EvaluationRows(
        values=values,
        labels=labels,
        domain_groups=groups,
        date_ordinals=np.full(count, -1, dtype=np.int64),
        target_groups=np.full(count, -1, dtype=np.int64),
        tlds=["test"] * count,
        observed_rows=count,
        accepted_rows=count,
        quarantined_rows=0,
        excluded_rows=0,
        class_counts={"benign": count // 2, "phish": count // 2},
        quarantine_reasons={},
        exclusion_reasons={},
        source_identifier_digest="a" * 64,
        accepted_records_digest="b" * 64,
        unique_source_identifiers=count,
        duplicate_source_identifiers=0,
        unique_normalized_urls=count,
        independent_domain_groups=count,
        target_group_count=0,
        acquisition={},
    )


def _development_candidate(
    view_id: str = "url-lexical-1.0.0-full-product-contract",
) -> Any:
    payload = {
        "candidate_id": "deterministic_development_policy",
        "version": "development-rule-predictor-1.0.0",
    }
    return x1.CandidateRuntime(
        candidate_id="deterministic_development_policy",
        view_id=view_id,
        model=None,
        calibration_coefficient=None,
        calibration_intercept=None,
        threshold=0.5,
        probabilistic=False,
        artifact_digest=x1._sha256_bytes(x1.canonical_json_bytes(payload)),
        model_digest=None,
        source_config_digest=None,
        source_split_digest=None,
        feature_names=URL_FEATURE_NAMES,
    )


def test_x0_preconditions_resolve_exact_test_projection() -> None:
    root = Path(__file__).parents[2]
    _manifest, _evidence, transfer = x1._validate_x0(root)
    assert transfer == {
        "test_shards": 21,
        "test_rows": 168060,
        "full_test_shard_bytes": 9175760158,
        "projected_column_bytes": 11478108,
        "footer_and_trailer_bytes": 45386,
        "expected_response_body_bytes": 11523494,
    }


def test_batch_processing_quarantines_sensitive_query_without_retaining_it() -> None:
    accumulator = x1._RowAccumulator(expected_rows=2)
    accumulator.process_batch(
        _batch(
            [
                "https://example.com/help",
                "https://example.com/reset?token=abcdefghijklmnop1234",
            ]
        ),
        shard_path="data/test-000.parquet",
        shard_offset=0,
    )
    assert accumulator.observed_rows == 2
    assert accumulator.accepted_rows == 1
    assert accumulator.quarantined_rows == 1
    assert accumulator.quarantine_reasons["sensitive_query_parameter"] == 1
    assert accumulator.quarantine_reasons["token_like_value"] == 1
    assert len(accumulator.tlds) == 1


def test_every_row_transformation_runs_under_destination_guard(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def forbidden_transform(_value: str) -> None:
        socket.getaddrinfo("example.com", 443)

    monkeypatch.setattr(x1, "extract_feature_vector", forbidden_transform)
    accumulator = x1._RowAccumulator(expected_rows=1)
    with pytest.raises(DestinationNetworkBlocked):
        accumulator.process_batch(
            _batch(["https://example.com/help"]),
            shard_path="data/test-000.parquet",
            shard_offset=0,
        )


def test_metric_payload_keeps_risk_probability_and_development_policy_distinct() -> (
    None
):
    labels = np.asarray([0, 0, 1, 1], dtype=np.int64)
    predictions = np.asarray([0, 1, 0, 1], dtype=np.int64)
    probabilities = np.asarray([0.1, 0.8, 0.4, 0.9], dtype=np.float64)
    probabilistic = x1._metric_payload(
        labels=labels, predictions=predictions, probabilities=probabilities
    )
    assert probabilistic["confusion_matrix"] == {
        "true_negative": 1,
        "false_positive": 1,
        "false_negative": 1,
        "true_positive": 1,
    }
    assert probabilistic["pr_auc"] is not None
    assert probabilistic["calibration"]["expected_calibration_error"] >= 0
    development = x1._metric_payload(
        labels=labels, predictions=predictions, probabilities=None
    )
    assert development["pr_auc"] is None
    assert development["calibration"] is None


def test_group_bootstrap_is_deterministic_and_group_aware() -> None:
    labels = np.asarray([index % 2 for index in range(100)], dtype=np.int64)
    predictions = labels.copy()
    predictions[::10] = 1 - predictions[::10]
    groups = np.arange(100, dtype=np.int64)
    first = x1._group_bootstrap(labels=labels, predictions=predictions, groups=groups)
    second = x1._group_bootstrap(labels=labels, predictions=predictions, groups=groups)
    assert first == second
    assert first["independent_groups"] == 100
    assert first["successful_replicates"] >= 475


def test_subgroup_metrics_are_withheld_when_support_is_inadequate() -> None:
    labels = np.asarray([0, 1], dtype=np.int64)
    predictions = np.asarray([0, 1], dtype=np.int64)
    report = x1._subgroup_report(
        name="tiny",
        mask=np.asarray([True, True]),
        labels=labels,
        groups=np.asarray([0, 1], dtype=np.int64),
        predictions=predictions,
        probabilities=np.asarray([0.1, 0.9], dtype=np.float64),
    )
    assert report["status"] == "INSUFFICIENT_SUPPORT"
    assert "metrics" not in report


def test_transfer_classification_uses_multiple_frozen_criteria() -> None:
    candidate = _development_candidate()
    poor = x1._transfer_classification(
        candidate=candidate,
        metrics={"recall": 0.2, "false_positive_rate": 0.4},
        baseline_recall=None,
        subgroup_recall_minimum=0.1,
    )
    assert poor["classification"] == "C_POOR"
    assert len(poor["triggers"]) == 3


def test_protocol_candidate_validation_rejects_digest_drift() -> None:
    candidate = _development_candidate()
    protocol = {"candidates": [x1._candidate_summary(candidate)]}
    x1._validate_protocol_candidates(protocol, (candidate,))
    protocol["candidates"][0]["artifact_digest"] = "0" * 64
    with pytest.raises(x1.X1SafetyError, match="digest"):
        x1._validate_protocol_candidates(protocol, (candidate,))


def test_one_time_registry_prevents_repeat_scoring(tmp_path: Path) -> None:
    rows = _rows()
    candidate = _development_candidate("url-lexical-1.0.0-original-phiusiil-reference")
    registry = tmp_path / "registry.json"
    protocol = {
        "comparison_baselines": {
            "phiusiil_validation": {"calibrated_operating_point": {"recall": 0.9}}
        }
    }
    reports, interpretation = x1.score_frozen_candidates_once(
        rows=rows,
        candidates=(candidate,),
        protocol=protocol,
        protocol_sha256="c" * 64,
        registry_path=registry,
        target_ranks={},
    )
    assert len(reports) == 1
    assert interpretation["classification_is_artifact_or_product_approval"] is False
    assert x1._load_json(registry)["state"] == x1.CONSUMED_STATE
    with pytest.raises(x1.X1SafetyError, match="already exists"):
        x1.score_frozen_candidates_once(
            rows=rows,
            candidates=(candidate,),
            protocol=protocol,
            protocol_sha256="c" * 64,
            registry_path=registry,
            target_ranks={},
        )


def test_date_and_target_diagnostics_are_safe_aggregates() -> None:
    ordinals = np.asarray(
        [date(2025, 9, 1).toordinal(), date(2025, 9, 4).toordinal(), -1, -1],
        dtype=np.int64,
    )
    labels = np.asarray([0, 0, 1, 1], dtype=np.int64)
    dates = x1._date_diagnostics(ordinals, labels)
    assert (
        dates["benign"]["largest_collection_gaps"][0]["days_without_observation"] == 2
    )
    targets, ranks = x1._target_diagnostics(
        np.asarray([-1, -1, 0, 0], dtype=np.int64),
        labels,
        np.asarray([0, 1, 2, 3], dtype=np.int64),
    )
    assert targets["target_is_predictive_input"] is False
    assert ranks == {0: "target_rank_001"}
    assert "Example Brand" not in str(targets)

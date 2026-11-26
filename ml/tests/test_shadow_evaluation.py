"""Offline evaluation, aggregate metrics, and policy-gate tests."""

from __future__ import annotations

import json
from array import array
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast

import pytest
from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    UrlTextNormalizationError,
    transform_url_text,
)
from security_analyzer_v1.modeling.empirical_artifacts import LoadedEmpiricalArtifact
from security_analyzer_v1.modeling.empirical_inference import (
    ResearchEmpiricalInferenceService,
)
from security_analyzer_v1.modeling.empirical_signal import (
    EmpiricalInferenceStatus,
    EmpiricalLimitationId,
    EmpiricalProvenanceStatus,
    EmpiricalResearchSignal,
)

from security_analyzer_v1_ml import shadow_evaluation
from security_analyzer_v1_ml.shadow_corpus import AuthoredCase, PrivateValidationRow
from security_analyzer_v1_ml.shadow_evaluation import (
    ArtifactLifecycleCounters,
    LoadedShadowArtifact,
    PrivateNormalizedInferenceService,
    ShadowAggregate,
    ShadowEvaluationError,
    _duration_ms,
    _large_bins_pass,
    _wilson,
    build_development_shadow_metrics,
    evaluate_authored_cases,
    evaluate_policy_gates,
    evaluate_private_validation,
    load_shadow_artifact,
    verify_x2b_metric_reproduction,
)
from security_analyzer_v1_ml.shadow_outcomes import (
    classify_shadow,
    reconstruct_deterministic,
)
from security_analyzer_v1_ml.shadow_protocol import load_shadow_protocol

ROOT = Path(__file__).resolve().parents[2]


def _signal(
    triggered: bool, *, calibrated: float | None = None
) -> EmpiricalResearchSignal:
    probability = 0.8 if triggered else 0.2
    return EmpiricalResearchSignal(
        available=True,
        artifact_id="artifact",
        artifact_version="version",
        preprocessing_version="url-text-normalized-1.0.0",
        feature_representation_version="url-character-hashing-1.0.0",
        calibration_version="calibration",
        linear_decision_score=0.0,
        uncalibrated_probability=probability,
        calibrated_probability=probability if calibrated is None else calibrated,
        operating_threshold=0.5,
        threshold_triggered=triggered,
        inference_status=EmpiricalInferenceStatus.AVAILABLE,
        inference_duration_ms=0.1,
        limitation_ids=(EmpiricalLimitationId.RESEARCH_ONLY,),
        provenance_status=EmpiricalProvenanceStatus.VERIFIED_RESEARCH,
    )


def _fake_package() -> LoadedEmpiricalArtifact:
    manifest = SimpleNamespace(
        artifact_id="artifact",
        artifact_version="version",
        preprocessing_version="url-text-normalized-1.0.0",
        feature_representation_version="url-character-hashing-1.0.0",
        calibration_version="calibration",
        files=(1, 2, 3, 4),
    )
    model = SimpleNamespace(intercept=0.0, operating_threshold=0.5)
    calibration = SimpleNamespace(coefficient=1.0, intercept=0.0)
    return cast(
        LoadedEmpiricalArtifact,
        SimpleNamespace(
            manifest=manifest,
            model=model,
            calibration=calibration,
            coefficients=array("f", [0.0]) * (1 << 20),
        ),
    )


def test_private_normalized_inference_scores_without_raw_url_transform() -> None:
    counters = ArtifactLifecycleCounters()
    service = PrivateNormalizedInferenceService(_fake_package(), counters)

    signal = service.infer("https://example.com/help")

    assert signal.available is True
    assert signal.threshold_triggered is True
    assert signal.uncalibrated_probability == 0.5
    assert counters.inference_count == 1


def test_private_normalized_inference_contains_failures(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    counters = ArtifactLifecycleCounters()
    service = PrivateNormalizedInferenceService(_fake_package(), counters)
    monkeypatch.setattr(
        shadow_evaluation,
        "hash_normalized_text",
        lambda _text: (_ for _ in ()).throw(UrlTextNormalizationError("invalid")),
    )
    rejected = service.infer("text")
    monkeypatch.setattr(
        shadow_evaluation,
        "hash_normalized_text",
        lambda _text: (_ for _ in ()).throw(RuntimeError("failure")),
    )
    failed = service.infer("text")

    assert rejected.inference_status is EmpiricalInferenceStatus.PREPROCESSING_REJECTED
    assert failed.inference_status is EmpiricalInferenceStatus.INFERENCE_FAILED
    assert counters.inference_count == 2


def test_private_normalized_inference_enforces_time_budget() -> None:
    times = iter((0.0, 1.0))
    service = PrivateNormalizedInferenceService(
        _fake_package(), ArtifactLifecycleCounters(), clock=lambda: next(times)
    )

    signal = service.infer("https://example.com/help")

    assert signal.inference_status is EmpiricalInferenceStatus.TIME_BUDGET_EXCEEDED


class _RawService:
    def infer(self, raw_url: str) -> EmpiricalResearchSignal:
        del raw_url
        return _signal(True)


def test_authored_evaluation_proves_live_public_and_vector_parity() -> None:
    counters = ArtifactLifecycleCounters(successful_load_count=1)
    loaded = LoadedShadowArtifact(
        package=_fake_package(),
        raw_service=cast(ResearchEmpiricalInferenceService, _RawService()),
        normalized_service=PrivateNormalizedInferenceService(_fake_package(), counters),
        counters=counters,
    )
    cases = (
        AuthoredCase(1, "ordinary", "https://example.com/help"),
        AuthoredCase(2, "suspicious", "https://bit.ly/verify"),
    )

    result = evaluate_authored_cases(cases, loaded)

    assert result["case_count"] == 2
    assert result["public_result_equivalence"] is True
    assert result["vector_risk_and_confidence_parity"] is True
    assert counters.inference_count == 2


class _PrivateCorpus:
    def __init__(self, rows: tuple[PrivateValidationRow, ...]) -> None:
        self.rows = rows

    def stream_once(self):  # type: ignore[no-untyped-def]
        yield from self.rows


class _NormalizedService:
    def __init__(self, signals: tuple[EmpiricalResearchSignal, ...]) -> None:
        self._signals = iter(signals)

    def infer(self, text: str) -> EmpiricalResearchSignal:
        del text
        return next(self._signals)


def test_private_evaluation_accounts_evaluated_and_typed_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    vector = transform_url_text("https://example.com/help").lexical_vector
    rows = (
        PrivateValidationRow("private-a", "phiusiil-non-final", 0, vector, "safe-a"),
        PrivateValidationRow("private-b", "phreshphish-train", 1, vector, "safe-b"),
    )
    signals = (
        _signal(False),
        EmpiricalResearchSignal.unavailable(EmpiricalInferenceStatus.ARTIFACT_INVALID),
    )
    loaded = LoadedShadowArtifact(
        package=_fake_package(),
        raw_service=cast(ResearchEmpiricalInferenceService, _RawService()),
        normalized_service=cast(
            PrivateNormalizedInferenceService, _NormalizedService(signals)
        ),
        counters=ArtifactLifecycleCounters(),
    )
    monkeypatch.setattr(shadow_evaluation, "EXPECTED_VALIDATION_ROWS", 2)

    with pytest.raises(ShadowEvaluationError, match="complete inference"):
        evaluate_private_validation(cast(Any, _PrivateCorpus(rows)), loaded)


def test_aggregate_metrics_include_policy_calibration_and_transitions(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    aggregate = ShadowAggregate()
    urls = (
        "https://example.com/help",
        "https://bit.ly/help",
        "https://user@example.com/verify/login",
        "http://example.com/verify/login",
    )
    for index in range(8):
        deterministic = reconstruct_deterministic(
            transform_url_text(urls[index % len(urls)]).lexical_vector
        )
        signal = _signal(index % 2 == 1, calibrated=0.8 if index % 2 else 0.2)
        aggregate.add_private(
            source=("phiusiil-non-final" if index < 4 else "phreshphish-train"),
            label=index % 2,
            signal=signal,
            decision=classify_shadow(deterministic=deterministic, signal=signal),
        )
    monkeypatch.setattr(shadow_evaluation, "EXPECTED_VALIDATION_ROWS", 8)

    metrics = build_development_shadow_metrics(aggregate)

    assert metrics["classification"] == "DEVELOPMENT SHADOW METRICS"
    assert metrics["accounting"]["evaluated"] == 8
    assert metrics["b1"]["calibration"]["overall"]["support"] == 8
    assert sum(metrics["paired_confusion_transitions"].values()) == 8


def test_aggregate_rejects_available_signal_without_probabilities() -> None:
    aggregate = ShadowAggregate()
    deterministic = reconstruct_deterministic(
        transform_url_text("https://example.com/help").lexical_vector
    )
    signal = EmpiricalResearchSignal.unavailable(
        EmpiricalInferenceStatus.PREPROCESSING_REJECTED
    )
    decision = classify_shadow(deterministic=deterministic, signal=signal)

    aggregate.add_private(
        source="phiusiil-non-final", label=0, signal=signal, decision=decision
    )

    assert aggregate.total == 1
    assert aggregate.unavailable == 1


def test_aggregate_rejects_internally_inconsistent_available_signal() -> None:
    aggregate = ShadowAggregate()
    deterministic = reconstruct_deterministic(
        transform_url_text("https://example.com/help").lexical_vector
    )
    valid = _signal(False)
    decision = classify_shadow(deterministic=deterministic, signal=valid)
    broken = SimpleNamespace(
        uncalibrated_probability=None,
        calibrated_probability=0.2,
    )

    with pytest.raises(ShadowEvaluationError, match="lost numeric"):
        aggregate.add_private(
            source="phiusiil-non-final",
            label=0,
            signal=cast(Any, broken),
            decision=decision,
        )


def test_aggregate_rejects_available_decision_without_threshold_state() -> None:
    aggregate = ShadowAggregate()
    deterministic = reconstruct_deterministic(
        transform_url_text("https://example.com/help").lexical_vector
    )
    signal = _signal(False)
    decision = replace(
        classify_shadow(deterministic=deterministic, signal=signal),
        threshold_triggered=None,
    )

    with pytest.raises(ShadowEvaluationError, match="lost threshold"):
        aggregate.add_private(
            source="phiusiil-non-final",
            label=0,
            signal=signal,
            decision=decision,
        )


def test_policy_gates_pass_fail_and_insufficient() -> None:
    protocol = load_shadow_protocol(ROOT, ROOT / "ml/configs/b1_shadow_protocol.json")
    section = {
        "concern_fpr_change": 0.0,
        "high_fpr_change": 0.0,
        "low_to_caution_precision": 1.0,
        "caution_to_high_precision": 1.0,
        "b1_negative_caution_phishing_rate": 0.0,
        "b1_negative_high_phishing_rate": 0.0,
        "low_to_caution_count": 200,
        "caution_to_high_count": 200,
    }
    calibration_section = {
        "expected_calibration_error": 0.0,
        "reliability_bins": [
            {
                "count": 1_000,
                "mean_probability": 0.5,
                "observed_positive_rate": 0.5,
            }
        ],
    }
    metrics = {
        "policy_metrics": {
            "overall": dict(section),
            "phiusiil-non-final": dict(section),
            "phreshphish-train": dict(section),
        },
        "b1": {
            "calibration": {
                "overall": dict(calibration_section),
                "phiusiil-non-final": dict(calibration_section),
                "phreshphish-train": dict(calibration_section),
            }
        },
    }

    passed = evaluate_policy_gates(metrics, protocol)
    metrics["policy_metrics"]["overall"]["low_to_caution_count"] = 199
    insufficient = evaluate_policy_gates(metrics, protocol)
    metrics["policy_metrics"]["overall"]["low_to_caution_count"] = 200
    metrics["policy_metrics"]["overall"]["low_to_caution_precision"] = 0.0
    failed = evaluate_policy_gates(metrics, protocol)

    assert passed["outcome"] == "ROLE_B_SHADOW_POLICY_PASS"
    assert insufficient["outcome"] == "ROLE_B_SHADOW_EVIDENCE_INSUFFICIENT"
    assert failed["outcome"] == "ROLE_B_SHADOW_POLICY_FAIL"
    assert failed["level_2_ready"] is False


def test_x2b_metric_reproduction_detects_drift() -> None:
    protocol = json.loads(
        (ROOT / "ml/configs/x2b_b1_reconstruction_protocol.json").read_text(
            encoding="utf-8"
        )
    )
    targets = protocol["metric_parity_targets"]
    calibration = {
        "overall": dict(targets["calibration"]["overall"]),
        "phiusiil-non-final": dict(
            targets["calibration"]["per_source"]["phiusiil-non-final"]
        ),
        "phreshphish-train": dict(
            targets["calibration"]["per_source"]["phreshphish-train"]
        ),
    }
    metrics = {
        "b1": {
            "validation": json.loads(json.dumps(targets["validation"])),
            "calibration": calibration,
        }
    }

    passed = verify_x2b_metric_reproduction(metrics, protocol)
    metrics["b1"]["validation"]["pooled"]["support"] = 1
    failed = verify_x2b_metric_reproduction(metrics, protocol)

    assert passed["status"] == "PASS"
    assert failed["status"] == "FAIL"
    assert "validation:pooled:support" in failed["failures"]


def test_x2b_reproduction_detects_confusion_rate_and_ranking_drift() -> None:
    protocol = json.loads(
        (ROOT / "ml/configs/x2b_b1_reconstruction_protocol.json").read_text(
            encoding="utf-8"
        )
    )
    targets = protocol["metric_parity_targets"]
    metrics = {
        "b1": {
            "validation": json.loads(json.dumps(targets["validation"])),
            "calibration": {
                "overall": dict(targets["calibration"]["overall"]),
                "phiusiil-non-final": dict(
                    targets["calibration"]["per_source"]["phiusiil-non-final"]
                ),
                "phreshphish-train": dict(
                    targets["calibration"]["per_source"]["phreshphish-train"]
                ),
            },
        }
    }
    pooled = metrics["b1"]["validation"]["pooled"]
    pooled["confusion_matrix"] = {"tn": 0, "fp": 0, "fn": 0, "tp": 0}
    pooled["fpr"] = 1.0
    pooled["roc_auc"] = 0.0
    # The calibration reference belongs to a separate frozen partition and is
    # deliberately outside validation-metric reproduction.
    metrics["b1"]["calibration"]["overall"]["brier_score"] = 1.0

    result = verify_x2b_metric_reproduction(metrics, protocol)

    assert result["status"] == "FAIL"
    assert "validation:pooled:confusion_matrix" in result["failures"]
    assert "validation:pooled:fpr" in result["failures"]
    assert "validation:pooled:roc_auc" in result["failures"]
    assert not any(item.startswith("calibration:") for item in result["failures"])
    assert result["reproduced_scope"] == "frozen_validation_partition_metrics"


def test_large_bin_and_math_helpers_cover_empty_skip_and_failure() -> None:
    gates = {"large_bin_minimum_count": 1_000, "large_bin_absolute_gap_maximum": 0.1}
    calibration = {
        name: {
            "reliability_bins": [
                {"count": 10, "mean_probability": None, "observed_positive_rate": None}
            ]
        }
        for name in ("overall", "phiusiil-non-final", "phreshphish-train")
    }
    assert _large_bins_pass(calibration, gates) is True
    calibration["overall"]["reliability_bins"] = [
        {"count": 1_000, "mean_probability": None, "observed_positive_rate": 0.5}
    ]
    assert _large_bins_pass(calibration, gates) is False
    assert _wilson(0, 0) == {
        "successes": 0,
        "total": 0,
        "lower": 0.0,
        "upper": 1.0,
    }
    assert _duration_ms(2.0, 1.0) == 0.0
    assert _duration_ms(0.0, float("inf")) == 0.0


def test_real_artifact_load_is_one_validated_package() -> None:
    loaded = load_shadow_artifact(ROOT)

    assert loaded.counters.successful_load_count == 1
    assert loaded.counters.artifact_validation_count == 1
    assert loaded.counters.artifact_file_open_count == 5

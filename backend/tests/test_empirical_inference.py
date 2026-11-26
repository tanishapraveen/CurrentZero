"""Synthetic inference semantics, bounds, and fallback tests."""

from __future__ import annotations

import math
from dataclasses import replace
from pathlib import Path

import pytest

from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    HASH_DIMENSION,
    SparseHashedVector,
)
from security_analyzer_v1.modeling.empirical_artifacts import (
    LocalEmpiricalArtifactRegistry,
)
from security_analyzer_v1.modeling.empirical_inference import (
    ResearchEmpiricalInferenceService,
    UnavailableEmpiricalInferenceService,
    _calibrate,
    _duration_ms,
    _float32_sigmoid,
    _float32_sparse_dot,
    _stable_sigmoid,
)
from security_analyzer_v1.modeling.empirical_signal import EmpiricalInferenceStatus
from tests.empirical_artifact_support import write_synthetic_empirical_package


def _package(tmp_path: Path):
    _, digest = write_synthetic_empirical_package(tmp_path)
    return LocalEmpiricalArtifactRegistry(artifact_root=tmp_path).load_research(
        manifest_relative_path="synthetic-empirical/manifest.json",
        expected_manifest_sha256=digest,
    )


def test_synthetic_inference_returns_grounded_research_signal(tmp_path: Path) -> None:
    package = _package(tmp_path)
    service = ResearchEmpiricalInferenceService(package)

    signal = service.infer("https://example.com/help?token=private-value")

    assert signal.available is True
    assert signal.inference_status is EmpiricalInferenceStatus.AVAILABLE
    assert signal.artifact_id == "synthetic-url-runtime-contract"
    assert signal.preprocessing_version == "url-text-normalized-1.0.0"
    assert signal.feature_representation_version == "url-character-hashing-1.0.0"
    assert signal.linear_decision_score == pytest.approx(-0.25)
    assert signal.uncalibrated_probability == pytest.approx(
        1.0 / (1.0 + math.exp(0.25))
    )
    assert signal.calibrated_probability == pytest.approx(
        1.0 / (1.0 + math.exp(-(2.0 * signal.uncalibrated_probability + -1.0)))
    )
    assert signal.threshold_triggered is False
    assert len(signal.limitation_ids) == 4
    assert package.model.threshold_input == "uncalibrated_probability"
    assert package.model.score_semantics == "positive_class_probability"
    assert package.calibration.calibration_input == "uncalibrated_probability"


def test_invalid_url_is_a_minimized_preprocessing_fallback(tmp_path: Path) -> None:
    signal = ResearchEmpiricalInferenceService(_package(tmp_path)).infer("not a url")

    assert signal.available is False
    assert signal.inference_status is EmpiricalInferenceStatus.PREPROCESSING_REJECTED
    assert signal.artifact_id is None
    assert signal.linear_decision_score is None
    assert signal.uncalibrated_probability is None


def test_unexpected_inference_failure_is_contained(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail(_: str):
        raise RuntimeError("private failure marker")

    monkeypatch.setattr(
        "security_analyzer_v1.modeling.empirical_inference.transform_url_text",
        fail,
    )

    signal = ResearchEmpiricalInferenceService(_package(tmp_path)).infer(
        "https://example.com"
    )

    assert signal.available is False
    assert signal.inference_status is EmpiricalInferenceStatus.INFERENCE_FAILED
    assert "private" not in repr(signal)


def test_time_budget_excess_discards_all_model_metadata(tmp_path: Path) -> None:
    times = iter((10.0, 10.251))
    service = ResearchEmpiricalInferenceService(
        _package(tmp_path),
        clock=lambda: next(times),
    )

    signal = service.infer("https://example.com/help")

    assert signal.available is False
    assert signal.inference_status is EmpiricalInferenceStatus.TIME_BUDGET_EXCEEDED
    assert signal.inference_duration_ms == pytest.approx(251.0)
    assert signal.artifact_version is None


def test_clock_anomaly_is_privacy_safe_and_nonnegative(tmp_path: Path) -> None:
    times = iter((10.0, 9.0))
    signal = ResearchEmpiricalInferenceService(
        _package(tmp_path), clock=lambda: next(times)
    ).infer("https://example.com")

    assert signal.available is True
    assert signal.inference_duration_ms == 0.0


def test_unavailable_provider_ignores_raw_input_and_rejects_available_status() -> None:
    service = UnavailableEmpiricalInferenceService(
        EmpiricalInferenceStatus.ARTIFACT_MISSING
    )

    signal = service.infer("https://private.example/path?secret=value")

    assert signal.inference_status is EmpiricalInferenceStatus.ARTIFACT_MISSING
    assert signal.available is False
    with pytest.raises(ValueError, match="cannot use available"):
        UnavailableEmpiricalInferenceService(EmpiricalInferenceStatus.AVAILABLE)


def test_nonfinite_linear_and_calibration_math_fail_safely(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    package = _package(tmp_path)
    package.coefficients[0] = float("nan")
    monkeypatch.setattr(
        "security_analyzer_v1.modeling.empirical_inference.hash_normalized_text",
        lambda _: SparseHashedVector(HASH_DIMENSION, (0,), (1.0,)),
    )
    signal = ResearchEmpiricalInferenceService(package).infer("https://example.com")
    assert signal.inference_status is EmpiricalInferenceStatus.INFERENCE_FAILED

    bad_calibration = package.calibration.model_copy(update={"coefficient": math.nan})
    with pytest.raises(ArithmeticError, match="not finite"):
        _calibrate(0.5, replace(package, calibration=bad_calibration))


def test_math_helpers_cover_positive_sigmoid_and_nonfinite_clock() -> None:
    assert _stable_sigmoid(1.0) == pytest.approx(1.0 / (1.0 + math.exp(-1.0)))
    assert _duration_ms(0.0, math.nan) == 0.0


def test_b1_runtime_uses_native_float32_sparse_and_sigmoid_semantics() -> None:
    linear = _float32_sparse_dot(
        -0.25,
        [0.1, -0.2, 0.3],
        (0, 2),
        (0.7, 0.9),
    )

    assert linear == 0.09000000357627869
    assert _float32_sigmoid(linear) == 0.5224848389625549
    assert _float32_sigmoid(-1.9563349485397339) == 0.12386424839496613
    assert _float32_sigmoid(-1000.0) == 0.0
    assert _float32_sigmoid(1000.0) == 1.0
    with pytest.raises(ArithmeticError, match="not finite"):
        _float32_sigmoid(math.nan)

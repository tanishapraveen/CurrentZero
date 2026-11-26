"""Internal empirical-signal invariants and privacy boundary tests."""

from __future__ import annotations

from dataclasses import fields, replace

import pytest

from security_analyzer_v1.modeling.empirical_signal import (
    EmpiricalInferenceStatus,
    EmpiricalLimitationId,
    EmpiricalProvenanceStatus,
    EmpiricalResearchSignal,
)


def _signal(
    *, probability: float = 0.8, threshold: float = 0.7
) -> EmpiricalResearchSignal:
    return EmpiricalResearchSignal(
        available=True,
        artifact_id="synthetic-url-research",
        artifact_version="synthetic-url-research-1.0.0",
        preprocessing_version="url-text-normalized-1.0.0",
        feature_representation_version="url-character-hashing-1.0.0",
        calibration_version="synthetic-platt-1.0.0",
        linear_decision_score=1.25,
        uncalibrated_probability=probability,
        calibrated_probability=0.75,
        operating_threshold=threshold,
        threshold_triggered=probability >= threshold,
        inference_status=EmpiricalInferenceStatus.AVAILABLE,
        inference_duration_ms=1.25,
        limitation_ids=(
            EmpiricalLimitationId.SYNTHETIC_ARTIFACT,
            EmpiricalLimitationId.RESEARCH_ONLY,
        ),
        provenance_status=EmpiricalProvenanceStatus.VERIFIED_RESEARCH,
    )


def test_available_signal_is_complete_and_has_no_private_or_evidence_fields() -> None:
    signal = _signal()
    names = {item.name for item in fields(signal)}

    assert signal.available is True
    assert signal.threshold_triggered is True
    assert names.isdisjoint(
        {
            "url",
            "normalized_url",
            "query",
            "evidence_id",
            "coefficients",
            "filesystem_path",
            "user_id",
        }
    )


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"artifact_id": None}, "identity"),
        ({"inference_status": EmpiricalInferenceStatus.INFERENCE_FAILED}, "status"),
        ({"provenance_status": EmpiricalProvenanceStatus.NOT_EVALUATED}, "provenance"),
        ({"linear_decision_score": float("nan")}, "linear decision score"),
        ({"uncalibrated_probability": float("nan")}, "uncalibrated probability"),
        ({"uncalibrated_probability": 1.1}, "must be bounded"),
        ({"calibrated_probability": float("inf")}, "finite probability"),
        ({"calibrated_probability": -0.1}, "must be bounded"),
        ({"operating_threshold": float("nan")}, "finite threshold"),
        ({"operating_threshold": -0.1}, "threshold is outside"),
        ({"threshold_triggered": False}, "inconsistent"),
        ({"inference_duration_ms": -1.0}, "negative"),
        (
            {
                "limitation_ids": (
                    EmpiricalLimitationId.RESEARCH_ONLY,
                    EmpiricalLimitationId.RESEARCH_ONLY,
                )
            },
            "unique",
        ),
    ],
)
def test_available_signal_rejects_invalid_shapes(
    changes: dict[str, object], message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        replace(_signal(), **changes)


def test_unavailable_signal_has_no_scores_or_untrusted_metadata() -> None:
    signal = EmpiricalResearchSignal.unavailable(
        EmpiricalInferenceStatus.ARTIFACT_INVALID,
        duration_ms=2.5,
    )

    assert signal.available is False
    assert signal.artifact_id is None
    assert signal.linear_decision_score is None
    assert signal.uncalibrated_probability is None
    assert signal.calibrated_probability is None
    assert signal.operating_threshold is None
    assert signal.threshold_triggered is None
    with pytest.raises(ValueError, match="complete signal"):
        EmpiricalResearchSignal.unavailable(EmpiricalInferenceStatus.AVAILABLE)
    with pytest.raises(ValueError, match="cannot retain"):
        replace(signal, uncalibrated_probability=0.5)
    with pytest.raises(ValueError, match="unevaluated"):
        replace(
            signal,
            provenance_status=EmpiricalProvenanceStatus.VERIFIED_RESEARCH,
        )
    with pytest.raises(ValueError, match="cannot have available"):
        replace(signal, inference_status=EmpiricalInferenceStatus.AVAILABLE)

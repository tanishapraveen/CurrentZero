"""Typed Role-B outcomes and vector-only reconstruction tests."""

from __future__ import annotations

from dataclasses import fields

import pytest
from security_analyzer_v1.analysis.url.empirical_preprocessing import transform_url_text
from security_analyzer_v1.modeling.empirical_signal import (
    EmpiricalInferenceStatus,
    EmpiricalLimitationId,
    EmpiricalProvenanceStatus,
    EmpiricalResearchSignal,
)
from security_analyzer_v1.schemas import ConfidenceLevel, RiskLevel

from security_analyzer_v1_ml.shadow_evaluation import validate_truth_table
from security_analyzer_v1_ml.shadow_outcomes import (
    ShadowBandOutcome,
    ShadowRelationship,
    classify_shadow,
    reconstruct_deterministic,
)


def _signal(triggered: bool) -> EmpiricalResearchSignal:
    probability = 0.8 if triggered else 0.2
    return EmpiricalResearchSignal(
        available=True,
        artifact_id="artifact",
        artifact_version="version",
        preprocessing_version="preprocessing",
        feature_representation_version="features",
        calibration_version="calibration",
        linear_decision_score=0.0,
        uncalibrated_probability=probability,
        calibrated_probability=probability,
        operating_threshold=0.5,
        threshold_triggered=triggered,
        inference_status=EmpiricalInferenceStatus.AVAILABLE,
        inference_duration_ms=0.0,
        limitation_ids=(EmpiricalLimitationId.RESEARCH_ONLY,),
        provenance_status=EmpiricalProvenanceStatus.VERIFIED_RESEARCH,
    )


def test_all_36_truth_table_combinations_pass() -> None:
    assert validate_truth_table() == {"combinations": 36, "status": "PASS"}


@pytest.mark.parametrize(
    ("raw_url", "risk", "confidence", "medium", "low"),
    (
        (
            "https://example.com/help",
            RiskLevel.LOW_RISK,
            ConfidenceLevel.LOW,
            False,
            False,
        ),
        (
            "http://example.com/help",
            RiskLevel.LOW_RISK,
            ConfidenceLevel.LOW,
            True,
            False,
        ),
        (
            "https://bit.ly/help",
            RiskLevel.CAUTION,
            ConfidenceLevel.MODERATE,
            True,
            False,
        ),
        (
            "https://example.com/verify",
            RiskLevel.LOW_RISK,
            ConfidenceLevel.LOW,
            False,
            True,
        ),
        (
            "https://user@example.com/verify/login",
            RiskLevel.HIGH_RISK,
            ConfidenceLevel.MODERATE,
            True,
            False,
        ),
    ),
)
def test_vector_reconstruction_uses_only_encoded_semantics(
    raw_url: str,
    risk: RiskLevel,
    confidence: ConfidenceLevel,
    medium: bool,
    low: bool,
) -> None:
    observed = reconstruct_deterministic(transform_url_text(raw_url).lexical_vector)

    assert observed.risk is risk
    assert observed.confidence is confidence
    assert observed.medium_or_high_indicator is medium
    assert observed.low_indicator is low


def test_relationship_taxonomy_separates_support_from_band_outcome() -> None:
    medium = reconstruct_deterministic(
        transform_url_text("http://example.com/verify/login").lexical_vector
    )
    weak = reconstruct_deterministic(
        transform_url_text("https://example.com/verify").lexical_vector
    )
    none = reconstruct_deterministic(
        transform_url_text("https://example.com/help").lexical_vector
    )

    assert classify_shadow(deterministic=medium, signal=_signal(True)).relationship is (
        ShadowRelationship.SUPPORTED_BY_DETERMINISTIC_EVIDENCE
    )
    assert classify_shadow(deterministic=weak, signal=_signal(True)).relationship is (
        ShadowRelationship.WEAK_DETERMINISTIC_CONTEXT
    )
    model_only = classify_shadow(deterministic=none, signal=_signal(True))
    assert model_only.outcome is ShadowBandOutcome.EMPIRICAL_RAISE_LOW_TO_CAUTION
    assert model_only.relationship is ShadowRelationship.MODEL_ONLY_CONCERN
    assert classify_shadow(deterministic=none, signal=_signal(False)).relationship is (
        ShadowRelationship.UNCERTAIN
    )


def test_negative_disagreement_and_synthetic_relationships() -> None:
    caution = reconstruct_deterministic(
        transform_url_text("https://bit.ly/help").lexical_vector
    )
    negative = classify_shadow(deterministic=caution, signal=_signal(False))
    synthetic = classify_shadow(
        deterministic=caution, signal=_signal(False), known_synthetic=True
    )

    assert negative.outcome is ShadowBandOutcome.AGREEMENT_CAUTION
    assert negative.relationship is ShadowRelationship.EMPIRICAL_NEGATIVE_DISAGREEMENT
    assert (
        synthetic.relationship is ShadowRelationship.KNOWN_SYNTHETIC_EXPECTED_BEHAVIOR
    )


@pytest.mark.parametrize(
    ("status", "outcome", "relationship"),
    (
        (
            EmpiricalInferenceStatus.PREPROCESSING_REJECTED,
            ShadowBandOutcome.EMPIRICAL_UNAVAILABLE,
            ShadowRelationship.EMPIRICAL_UNAVAILABLE,
        ),
        (
            EmpiricalInferenceStatus.ARTIFACT_INVALID,
            ShadowBandOutcome.ARTIFACT_FAILURE,
            ShadowRelationship.ARTIFACT_FAILURE,
        ),
        (
            EmpiricalInferenceStatus.INFERENCE_FAILED,
            ShadowBandOutcome.ARTIFACT_FAILURE,
            ShadowRelationship.ARTIFACT_FAILURE,
        ),
    ),
)
def test_unavailable_and_artifact_failures_preserve_deterministic_result(
    status: EmpiricalInferenceStatus,
    outcome: ShadowBandOutcome,
    relationship: ShadowRelationship,
) -> None:
    deterministic = reconstruct_deterministic(
        transform_url_text("https://example.com/help").lexical_vector
    )
    result = classify_shadow(
        deterministic=deterministic,
        signal=EmpiricalResearchSignal.unavailable(status),
    )

    assert result.outcome is outcome
    assert result.relationship is relationship
    assert result.shadow_risk is deterministic.risk
    assert result.shadow_confidence is deterministic.confidence


def test_available_signal_without_threshold_result_fails_closed() -> None:
    deterministic = reconstruct_deterministic(
        transform_url_text("https://example.com/help").lexical_vector
    )
    signal = object.__new__(EmpiricalResearchSignal)
    valid = _signal(False)
    for field in fields(EmpiricalResearchSignal):
        object.__setattr__(signal, field.name, getattr(valid, field.name))
    object.__setattr__(signal, "threshold_triggered", None)

    with pytest.raises(ValueError, match="lost its threshold"):
        classify_shadow(deterministic=deterministic, signal=signal)

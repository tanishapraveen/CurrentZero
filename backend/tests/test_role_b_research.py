"""Truth-table and monotonicity tests for dark Role-B research policy."""

from __future__ import annotations

import pytest

from security_analyzer_v1.analysis.url.role_b import (
    ROLE_B_RESEARCH_POLICY_VERSION,
    RoleBResearchUncertainty,
    evaluate_role_b_research,
)
from security_analyzer_v1.modeling.empirical_signal import (
    EmpiricalInferenceStatus,
    EmpiricalLimitationId,
    EmpiricalProvenanceStatus,
    EmpiricalResearchSignal,
)
from security_analyzer_v1.schemas import ConfidenceLevel, RiskLevel

RISK_ORDER = {
    RiskLevel.LOW_RISK: 0,
    RiskLevel.CAUTION: 1,
    RiskLevel.HIGH_RISK: 2,
}
CONFIDENCE_ORDER = {
    ConfidenceLevel.LOW: 0,
    ConfidenceLevel.MODERATE: 1,
    ConfidenceLevel.HIGH: 2,
}


def _available(positive: bool) -> EmpiricalResearchSignal:
    score = 0.8 if positive else 0.2
    return EmpiricalResearchSignal(
        available=True,
        artifact_id="synthetic",
        artifact_version="synthetic-1",
        preprocessing_version="url-text-normalized-1.0.0",
        feature_representation_version="url-character-hashing-1.0.0",
        calibration_version="synthetic-calibration-1",
        linear_decision_score=1.0 if positive else -1.0,
        uncalibrated_probability=score,
        calibrated_probability=score,
        operating_threshold=0.5,
        threshold_triggered=positive,
        inference_status=EmpiricalInferenceStatus.AVAILABLE,
        inference_duration_ms=1.0,
        limitation_ids=(EmpiricalLimitationId.SYNTHETIC_ARTIFACT,),
        provenance_status=EmpiricalProvenanceStatus.VERIFIED_RESEARCH,
    )


@pytest.mark.parametrize(
    ("risk", "positive", "expected_risk", "expected_confidence", "disagreement"),
    [
        (RiskLevel.LOW_RISK, False, RiskLevel.LOW_RISK, ConfidenceLevel.HIGH, False),
        (RiskLevel.LOW_RISK, True, RiskLevel.CAUTION, ConfidenceLevel.MODERATE, True),
        (RiskLevel.CAUTION, False, RiskLevel.CAUTION, ConfidenceLevel.MODERATE, True),
        (RiskLevel.CAUTION, True, RiskLevel.HIGH_RISK, ConfidenceLevel.HIGH, False),
        (
            RiskLevel.HIGH_RISK,
            False,
            RiskLevel.HIGH_RISK,
            ConfidenceLevel.MODERATE,
            True,
        ),
        (RiskLevel.HIGH_RISK, True, RiskLevel.HIGH_RISK, ConfidenceLevel.HIGH, False),
    ],
)
def test_available_truth_table_is_monotonic_and_cannot_increase_confidence(
    risk: RiskLevel,
    positive: bool,
    expected_risk: RiskLevel,
    expected_confidence: ConfidenceLevel,
    disagreement: bool,
) -> None:
    decision = evaluate_role_b_research(
        deterministic_risk=risk,
        deterministic_confidence=ConfidenceLevel.HIGH,
        signal=_available(positive),
    )

    assert decision.risk is expected_risk
    assert decision.confidence is expected_confidence
    assert decision.policy_version == ROLE_B_RESEARCH_POLICY_VERSION
    assert RISK_ORDER[decision.risk] >= RISK_ORDER[risk]
    assert (
        CONFIDENCE_ORDER[decision.confidence] <= CONFIDENCE_ORDER[ConfidenceLevel.HIGH]
    )
    assert (RoleBResearchUncertainty.MODEL_DISAGREEMENT in decision.uncertainty) is (
        disagreement
    )


@pytest.mark.parametrize("risk", list(RiskLevel))
@pytest.mark.parametrize("confidence", list(ConfidenceLevel))
def test_unavailable_signal_preserves_risk_and_confidence(
    risk: RiskLevel, confidence: ConfidenceLevel
) -> None:
    decision = evaluate_role_b_research(
        deterministic_risk=risk,
        deterministic_confidence=confidence,
        signal=EmpiricalResearchSignal.unavailable(
            EmpiricalInferenceStatus.ARTIFACT_MISSING
        ),
    )

    assert decision.risk is risk
    assert decision.confidence is confidence
    assert decision.uncertainty == (RoleBResearchUncertainty.EMPIRICAL_UNAVAILABLE,)


def test_low_confidence_is_never_reduced_below_low() -> None:
    for risk, positive in (
        (RiskLevel.LOW_RISK, True),
        (RiskLevel.CAUTION, False),
        (RiskLevel.HIGH_RISK, False),
    ):
        decision = evaluate_role_b_research(
            deterministic_risk=risk,
            deterministic_confidence=ConfidenceLevel.LOW,
            signal=_available(positive),
        )
        assert decision.confidence is ConfidenceLevel.LOW

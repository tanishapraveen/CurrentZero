"""Typed Sprint 3C-B shadow outcomes and vector-only reconstruction."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from security_analyzer_v1.analysis.url.calibration import (
    DevelopmentOrdinalCalibrator,
)
from security_analyzer_v1.analysis.url.predictor import DevelopmentRulePredictor
from security_analyzer_v1.analysis.url.role_b import evaluate_role_b_research
from security_analyzer_v1.analysis.url.vector import UrlFeatureVector
from security_analyzer_v1.modeling.empirical_signal import (
    EmpiricalInferenceStatus,
    EmpiricalResearchSignal,
)
from security_analyzer_v1.schemas import ConfidenceLevel, RiskLevel


class ShadowBandOutcome(StrEnum):
    AGREEMENT_LOW = "agreement_low"
    AGREEMENT_CAUTION = "agreement_caution"
    AGREEMENT_HIGH = "agreement_high"
    EMPIRICAL_RAISE_LOW_TO_CAUTION = "empirical_raise_low_to_caution"
    EMPIRICAL_RAISE_CAUTION_TO_HIGH = "empirical_raise_caution_to_high"
    EMPIRICAL_UNAVAILABLE = "empirical_unavailable"
    ARTIFACT_FAILURE = "artifact_failure"


class ShadowRelationship(StrEnum):
    SUPPORTED_BY_DETERMINISTIC_EVIDENCE = "supported_by_deterministic_evidence"
    WEAK_DETERMINISTIC_CONTEXT = "weak_deterministic_context"
    MODEL_ONLY_CONCERN = "model_only_concern"
    EMPIRICAL_NEGATIVE_DISAGREEMENT = "empirical_negative_disagreement"
    KNOWN_SYNTHETIC_EXPECTED_BEHAVIOR = "known_synthetic_expected_behavior"
    UNCERTAIN = "uncertain"
    EMPIRICAL_UNAVAILABLE = "empirical_unavailable"
    ARTIFACT_FAILURE = "artifact_failure"


@dataclass(frozen=True, slots=True)
class ReconstructedDeterministicResult:
    risk: RiskLevel
    confidence: ConfidenceLevel
    triggered_rules: tuple[str, ...]
    medium_or_high_indicator: bool
    low_indicator: bool


@dataclass(frozen=True, slots=True)
class ShadowDecision:
    deterministic_risk: RiskLevel
    deterministic_confidence: ConfidenceLevel
    shadow_risk: RiskLevel
    shadow_confidence: ConfidenceLevel
    outcome: ShadowBandOutcome
    relationship: ShadowRelationship
    threshold_triggered: bool | None
    failure_status: EmpiricalInferenceStatus | None


def reconstruct_deterministic(
    vector: UrlFeatureVector,
) -> ReconstructedDeterministicResult:
    """Rebuild only semantics fully encoded by the frozen lexical vector."""

    prediction = DevelopmentRulePredictor().predict(vector)
    risk = DevelopmentOrdinalCalibrator().calibrate(prediction).level
    values = vector.as_mapping()
    directly_observed = any(
        (
            values["has_userinfo"] == 1.0,
            values["is_ip_hostname"] == 1.0,
            values["mismatched_brand_count"] > 0,
        )
    )
    layered = any(
        (
            values["is_known_shortener"] == 1.0,
            values["has_excessive_subdomains"] == 1.0,
        )
    )
    confidence = (
        ConfidenceLevel.MODERATE
        if directly_observed or layered
        else ConfidenceLevel.LOW
    )
    medium_or_high = any(
        (
            directly_observed,
            layered,
            values["scheme_is_https"] == 0.0,
            values["has_non_default_port"] == 1.0,
            values["suspicious_token_count"] >= 2,
        )
    )
    low = any(
        (
            values["uses_idn"] == 1.0,
            values["has_long_url"] == 1.0,
            values["encoded_character_count"] > 0,
            values["has_unusual_path_separator"] == 1.0,
            values["suspicious_token_count"] == 1,
        )
    )
    return ReconstructedDeterministicResult(
        risk=risk,
        confidence=confidence,
        triggered_rules=prediction.triggered_rules,
        medium_or_high_indicator=medium_or_high,
        low_indicator=low,
    )


def classify_shadow(
    *,
    deterministic: ReconstructedDeterministicResult,
    signal: EmpiricalResearchSignal,
    known_synthetic: bool = False,
) -> ShadowDecision:
    """Apply the frozen Role-B policy and independent relationship taxonomy."""

    decision = evaluate_role_b_research(
        deterministic_risk=deterministic.risk,
        deterministic_confidence=deterministic.confidence,
        signal=signal,
    )
    if not signal.available:
        artifact_failure = signal.inference_status in {
            EmpiricalInferenceStatus.ARTIFACT_MISSING,
            EmpiricalInferenceStatus.ARTIFACT_INVALID,
            EmpiricalInferenceStatus.INCOMPATIBLE_RUNTIME,
            EmpiricalInferenceStatus.INFERENCE_FAILED,
        }
        return ShadowDecision(
            deterministic_risk=deterministic.risk,
            deterministic_confidence=deterministic.confidence,
            shadow_risk=decision.risk,
            shadow_confidence=decision.confidence,
            outcome=(
                ShadowBandOutcome.ARTIFACT_FAILURE
                if artifact_failure
                else ShadowBandOutcome.EMPIRICAL_UNAVAILABLE
            ),
            relationship=(
                ShadowRelationship.ARTIFACT_FAILURE
                if artifact_failure
                else ShadowRelationship.EMPIRICAL_UNAVAILABLE
            ),
            threshold_triggered=None,
            failure_status=signal.inference_status,
        )

    if signal.threshold_triggered is None:
        raise ValueError("Available empirical signal lost its threshold result")
    outcome = _available_outcome(deterministic.risk, signal.threshold_triggered)
    relationship = _relationship(
        deterministic=deterministic,
        threshold_triggered=signal.threshold_triggered,
        known_synthetic=known_synthetic,
    )
    return ShadowDecision(
        deterministic_risk=deterministic.risk,
        deterministic_confidence=deterministic.confidence,
        shadow_risk=decision.risk,
        shadow_confidence=decision.confidence,
        outcome=outcome,
        relationship=relationship,
        threshold_triggered=signal.threshold_triggered,
        failure_status=None,
    )


def _available_outcome(risk: RiskLevel, threshold_triggered: bool) -> ShadowBandOutcome:
    if risk is RiskLevel.LOW_RISK and threshold_triggered:
        return ShadowBandOutcome.EMPIRICAL_RAISE_LOW_TO_CAUTION
    if risk is RiskLevel.CAUTION and threshold_triggered:
        return ShadowBandOutcome.EMPIRICAL_RAISE_CAUTION_TO_HIGH
    return {
        RiskLevel.LOW_RISK: ShadowBandOutcome.AGREEMENT_LOW,
        RiskLevel.CAUTION: ShadowBandOutcome.AGREEMENT_CAUTION,
        RiskLevel.HIGH_RISK: ShadowBandOutcome.AGREEMENT_HIGH,
    }[risk]


def _relationship(
    *,
    deterministic: ReconstructedDeterministicResult,
    threshold_triggered: bool,
    known_synthetic: bool,
) -> ShadowRelationship:
    if known_synthetic:
        return ShadowRelationship.KNOWN_SYNTHETIC_EXPECTED_BEHAVIOR
    if not threshold_triggered and deterministic.risk is not RiskLevel.LOW_RISK:
        return ShadowRelationship.EMPIRICAL_NEGATIVE_DISAGREEMENT
    if deterministic.medium_or_high_indicator:
        return ShadowRelationship.SUPPORTED_BY_DETERMINISTIC_EVIDENCE
    if deterministic.low_indicator:
        return ShadowRelationship.WEAK_DETERMINISTIC_CONTEXT
    if threshold_triggered:
        return ShadowRelationship.MODEL_ONLY_CONCERN
    return ShadowRelationship.UNCERTAIN

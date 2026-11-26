"""Dark research-only Role-B aggregation policy."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from security_analyzer_v1.modeling.empirical_signal import EmpiricalResearchSignal
from security_analyzer_v1.schemas import ConfidenceLevel, RiskLevel

ROLE_B_RESEARCH_POLICY_VERSION = "role-b-research-policy-1.0.0"


class RoleBResearchUncertainty(StrEnum):
    EMPIRICAL_UNAVAILABLE = "empirical_unavailable"
    MODEL_DISAGREEMENT = "model_disagreement"


@dataclass(frozen=True, slots=True)
class RoleBResearchDecision:
    """Internal decision discarded before public result construction."""

    risk: RiskLevel
    confidence: ConfidenceLevel
    uncertainty: tuple[RoleBResearchUncertainty, ...]
    policy_version: str = ROLE_B_RESEARCH_POLICY_VERSION


def evaluate_role_b_research(
    *,
    deterministic_risk: RiskLevel,
    deterministic_confidence: ConfidenceLevel,
    signal: EmpiricalResearchSignal,
) -> RoleBResearchDecision:
    """Evaluate the approved dark truth table without touching evidence."""

    if not signal.available:
        return RoleBResearchDecision(
            risk=deterministic_risk,
            confidence=deterministic_confidence,
            uncertainty=(RoleBResearchUncertainty.EMPIRICAL_UNAVAILABLE,),
        )

    if signal.threshold_triggered:
        if deterministic_risk is RiskLevel.LOW_RISK:
            return RoleBResearchDecision(
                risk=RiskLevel.CAUTION,
                confidence=_reduce_confidence(deterministic_confidence),
                uncertainty=(RoleBResearchUncertainty.MODEL_DISAGREEMENT,),
            )
        if deterministic_risk is RiskLevel.CAUTION:
            return RoleBResearchDecision(
                risk=RiskLevel.HIGH_RISK,
                confidence=deterministic_confidence,
                uncertainty=(),
            )
        return RoleBResearchDecision(
            risk=RiskLevel.HIGH_RISK,
            confidence=deterministic_confidence,
            uncertainty=(),
        )

    if deterministic_risk in {RiskLevel.CAUTION, RiskLevel.HIGH_RISK}:
        return RoleBResearchDecision(
            risk=deterministic_risk,
            confidence=_reduce_confidence(deterministic_confidence),
            uncertainty=(RoleBResearchUncertainty.MODEL_DISAGREEMENT,),
        )
    return RoleBResearchDecision(
        risk=RiskLevel.LOW_RISK,
        confidence=deterministic_confidence,
        uncertainty=(),
    )


def _reduce_confidence(level: ConfidenceLevel) -> ConfidenceLevel:
    return {
        ConfidenceLevel.HIGH: ConfidenceLevel.MODERATE,
        ConfidenceLevel.MODERATE: ConfidenceLevel.LOW,
        ConfidenceLevel.LOW: ConfidenceLevel.LOW,
    }[level]

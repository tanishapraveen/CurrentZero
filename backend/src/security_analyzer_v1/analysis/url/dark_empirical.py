"""Observation-only empirical wrapper that cannot change public URL results."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from security_analyzer_v1.analysis.url.role_b import (
    RoleBResearchDecision,
    RoleBResearchUncertainty,
    evaluate_role_b_research,
)
from security_analyzer_v1.modeling.empirical_inference import (
    EmpiricalInferenceProvider,
)
from security_analyzer_v1.modeling.empirical_signal import (
    EmpiricalInferenceStatus,
    EmpiricalResearchSignal,
)
from security_analyzer_v1.schemas import (
    AnalysisResult,
    ConfidenceLevel,
    RiskLevel,
    UrlAnalysisRequest,
)
from security_analyzer_v1.services import UrlAnalysisProvider


@dataclass(frozen=True, slots=True)
class DarkEmpiricalDiagnostic:
    """Privacy-safe internal observation with no URL, score, or evidence."""

    available: bool
    inference_status: EmpiricalInferenceStatus
    inference_duration_ms: float
    threshold_triggered: bool | None
    deterministic_risk: RiskLevel
    deterministic_confidence: ConfidenceLevel
    research_risk: RiskLevel
    research_confidence: ConfidenceLevel
    uncertainty: tuple[RoleBResearchUncertainty, ...]
    policy_version: str


class DarkEmpiricalDiagnosticSink(Protocol):
    def record(self, diagnostic: DarkEmpiricalDiagnostic) -> None:
        """Consume a private aggregate-safe diagnostic without request material."""


class NullDarkEmpiricalDiagnosticSink:
    def record(self, diagnostic: DarkEmpiricalDiagnostic) -> None:
        del diagnostic


class DarkEmpiricalUrlAnalysisService:
    """Run dark observation after normal analysis and return that result unchanged."""

    def __init__(
        self,
        *,
        base: UrlAnalysisProvider,
        empirical: EmpiricalInferenceProvider,
        sink: DarkEmpiricalDiagnosticSink | None = None,
    ) -> None:
        self._base = base
        self._empirical = empirical
        self._sink = sink or NullDarkEmpiricalDiagnosticSink()

    def analyze(self, request: UrlAnalysisRequest) -> AnalysisResult:
        result = self._base.analyze(request)
        signal = self._safe_infer(request.url)
        if result.risk is None or result.confidence is None:
            return result
        decision = evaluate_role_b_research(
            deterministic_risk=result.risk.level,
            deterministic_confidence=result.confidence.level,
            signal=signal,
        )
        self._safe_record(signal, decision, result.risk.level, result.confidence.level)
        return result

    def _safe_infer(self, raw_url: str) -> EmpiricalResearchSignal:
        try:
            return self._empirical.infer(raw_url)
        except Exception:
            return EmpiricalResearchSignal.unavailable(
                EmpiricalInferenceStatus.INFERENCE_FAILED
            )

    def _safe_record(
        self,
        signal: EmpiricalResearchSignal,
        decision: RoleBResearchDecision,
        deterministic_risk: RiskLevel,
        deterministic_confidence: ConfidenceLevel,
    ) -> None:
        diagnostic = DarkEmpiricalDiagnostic(
            available=signal.available,
            inference_status=signal.inference_status,
            inference_duration_ms=signal.inference_duration_ms,
            threshold_triggered=signal.threshold_triggered,
            deterministic_risk=deterministic_risk,
            deterministic_confidence=deterministic_confidence,
            research_risk=decision.risk,
            research_confidence=decision.confidence,
            uncertainty=decision.uncertainty,
            policy_version=decision.policy_version,
        )
        try:
            self._sink.record(diagnostic)
        except Exception:
            return

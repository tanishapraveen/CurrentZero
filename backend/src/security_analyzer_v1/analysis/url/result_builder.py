"""Build versioned public results from already computed URL artifacts."""

from collections.abc import Callable
from datetime import UTC, datetime
from typing import Protocol
from uuid import UUID, uuid4

from security_analyzer_v1.analysis.url.calibration import CalibratedUrlRisk
from security_analyzer_v1.analysis.url.evidence import UrlEvidenceSet
from security_analyzer_v1.analysis.url.features import FEATURE_SCHEMA_VERSION
from security_analyzer_v1.analysis.url.predictor import RawUrlPrediction
from security_analyzer_v1.schemas import (
    AnalysisResult,
    AnalysisStage,
    AnalysisStatus,
    ConfidenceAssessment,
    InputType,
    RecommendedAction,
    RiskAssessment,
    RiskLevel,
    UnavailableCheck,
    Uncertainty,
    UserContext,
    UserContextSummary,
)

PASSIVE_URL_POLICY_VERSION = "passive-url-policy-1.0.0"


class UrlResultBuilder(Protocol):
    def build(
        self,
        *,
        prediction: RawUrlPrediction,
        risk: CalibratedUrlRisk,
        confidence: ConfidenceAssessment,
        evidence: UrlEvidenceSet,
        user_context: UserContext | None,
    ) -> AnalysisResult:
        """Assemble a public result without modifying classification artifacts."""


class PassiveUrlResultBuilder:
    def __init__(
        self,
        *,
        id_factory: Callable[[], UUID] = uuid4,
        clock: Callable[[], datetime] | None = None,
    ) -> None:
        self._id_factory = id_factory
        self._clock = clock or (lambda: datetime.now(UTC))

    def build(
        self,
        *,
        prediction: RawUrlPrediction,
        risk: CalibratedUrlRisk,
        confidence: ConfidenceAssessment,
        evidence: UrlEvidenceSet,
        user_context: UserContext | None,
    ) -> AnalysisResult:
        now = self._clock()
        return AnalysisResult(
            analysis_id=self._id_factory(),
            input_type=InputType.URL,
            status=AnalysisStatus.COMPLETE,
            stage=AnalysisStage.PASSIVE_ANALYSIS,
            preliminary=False,
            risk=RiskAssessment(level=risk.level),
            confidence=confidence,
            suspicious_evidence=list(evidence.suspicious),
            protective_evidence=list(evidence.protective),
            unavailable_checks=_unavailable_checks(),
            uncertainty=Uncertainty(
                summary=(
                    "This result is based on passive URL structure only and cannot "
                    "establish that a destination is safe."
                ),
                factors=[
                    "The server did not contact the destination or resolve its DNS.",
                    "No redirect, certificate, domain-age, or reputation check ran.",
                    _predictor_limitation(prediction),
                    "Legitimate and harmful links can look similar.",
                ],
            ),
            recommended_action=_recommended_action(risk.level),
            user_context_summary=_context_summary(user_context),
            model_version=prediction.predictor_version,
            feature_schema_version=FEATURE_SCHEMA_VERSION,
            policy_version=PASSIVE_URL_POLICY_VERSION,
            created_at=now,
            updated_at=now,
        )


def _unavailable_checks() -> list[UnavailableCheck]:
    return [
        UnavailableCheck(
            check_id="active_destination_inspection",
            title="Active destination inspection",
            reason=(
                "Disabled for V1. The server did not contact or browse the destination."
            ),
        ),
        UnavailableCheck(
            check_id="dns_and_network_location",
            title="DNS and network-location checks",
            reason="No DNS resolution or IP-location validation ran.",
        ),
        UnavailableCheck(
            check_id="redirect_chain",
            title="Redirect-chain checks",
            reason="The passive analyzer did not follow redirects.",
        ),
        UnavailableCheck(
            check_id="certificate_and_reputation",
            title="Certificate, age, and reputation checks",
            reason="No certificate, domain-age, or reputation provider was queried.",
        ),
    ]


def _recommended_action(level: RiskLevel) -> RecommendedAction:
    if level is RiskLevel.HIGH_RISK:
        return RecommendedAction(
            summary="Do not open this link. Verify the request another way.",
            steps=[
                "Do not sign in, pay, download, or enter a verification code.",
                (
                    "Open the organization's known app or type its trusted address "
                    "yourself."
                ),
                (
                    "If you already entered credentials, change them from a trusted "
                    "device."
                ),
            ],
        )
    if level is RiskLevel.CAUTION:
        return RecommendedAction(
            summary=(
                "Pause and verify the destination before taking the requested action."
            ),
            steps=[
                "Do not use the submitted link for sign-in or payment yet.",
                "Compare the registered domain with a trusted source.",
                (
                    "If you are unsure, contact the sender using a number, app, or "
                    "website you already trust."
                ),
            ],
        )
    return RecommendedAction(
        summary=(
            "Treat this link carefully. No strong warning sign was found, but this "
            "does not prove safety."
        ),
        steps=[
            "Confirm that you expected the link and recognize the registered domain.",
            "Use a known app or manually entered address for sensitive actions.",
            "Stop if the destination asks for unexpected credentials or payment.",
        ],
    )


def _predictor_limitation(prediction: RawUrlPrediction) -> str:
    if prediction.placeholder:
        return (
            "The deterministic development predictor is not trained or "
            "statistically calibrated."
        )
    if prediction.provider_mode.value == "research":
        return (
            "The configured predictor is a research-only artifact and is not "
            "approved for production use."
        )
    return (
        "The approved model has documented limitations and cannot establish "
        "destination safety."
    )


def _context_summary(context: UserContext | None) -> UserContextSummary | None:
    if context is None:
        return None
    return UserContextSummary(
        summary=(
            "User-provided context was received and kept separate from technical "
            "features. It did not alter the risk classification."
        )
    )

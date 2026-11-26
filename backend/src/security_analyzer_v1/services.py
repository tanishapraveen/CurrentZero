"""Replaceable analysis-provider interface and Sprint 1 fixture implementation."""

from collections.abc import Callable
from datetime import UTC, datetime
from typing import Protocol
from uuid import UUID, uuid4

from security_analyzer_v1.schemas import (
    AnalysisResult,
    AnalysisStage,
    AnalysisStatus,
    ConfidenceAssessment,
    ConfidenceLevel,
    EducationalConcept,
    Evidence,
    EvidenceCategory,
    EvidenceImportance,
    EvidenceSource,
    InputType,
    MessageAnalysisRequest,
    MessageAnalysisResult,
    QrAnalysisRequest,
    QrAnalysisResponse,
    RecommendedAction,
    RiskAssessment,
    RiskLevel,
    UnavailableCheck,
    Uncertainty,
    UrlAnalysisRequest,
    UserContextSummary,
)


class UrlAnalysisProvider(Protocol):
    def analyze(self, request: UrlAnalysisRequest) -> AnalysisResult:
        """Build an analysis result without mutating or retaining the request."""


class QrAnalysisProvider(Protocol):
    def analyze(self, request: QrAnalysisRequest) -> QrAnalysisResponse:
        """Decode and classify a QR image without retaining the request."""


class MessageAnalysisProvider(Protocol):
    def analyze(self, request: MessageAnalysisRequest) -> MessageAnalysisResult:
        """Analyze submitted message content without retaining the request."""


class DevelopmentFixtureProvider:
    """A deterministic development provider, not a phishing detector."""

    def __init__(
        self,
        *,
        id_factory: Callable[[], UUID] = uuid4,
        clock: Callable[[], datetime] | None = None,
    ) -> None:
        self._id_factory = id_factory
        self._clock = clock or (lambda: datetime.now(UTC))

    def analyze(self, request: UrlAnalysisRequest) -> AnalysisResult:
        now = self._clock()
        context_summary = None
        if request.user_context is not None:
            context_summary = UserContextSummary(
                summary=(
                    "Optional context was provided. It did not alter the "
                    "development fixture result or enter a technical feature vector."
                )
            )

        return AnalysisResult(
            analysis_id=self._id_factory(),
            input_type=InputType.URL,
            status=AnalysisStatus.COMPLETE,
            stage=AnalysisStage.DEVELOPMENT_FIXTURE,
            preliminary=False,
            risk=RiskAssessment(level=RiskLevel.CAUTION),
            confidence=ConfidenceAssessment(
                level=ConfidenceLevel.LOW,
                rationale=(
                    "This is a contract fixture. Real passive URL checks are not "
                    "implemented until Sprint 2."
                ),
            ),
            suspicious_evidence=[
                Evidence(
                    evidence_id="development_fixture_only",
                    category=EvidenceCategory.DEVELOPMENT_FIXTURE,
                    title="Development fixture result",
                    explanation=(
                        "The response verifies the application flow only. It is not "
                        "evidence that the submitted destination is malicious or safe."
                    ),
                    observed_value="No destination inspection was performed.",
                    importance=EvidenceImportance.INFORMATIONAL,
                    source=EvidenceSource.DEVELOPMENT_FIXTURE,
                    reliability=ConfidenceLevel.HIGH,
                    educational_concept=EducationalConcept.DEVELOPMENT_LIMITATIONS,
                )
            ],
            protective_evidence=[],
            unavailable_checks=[
                UnavailableCheck(
                    check_id="passive_url_analysis",
                    title="Real passive URL analysis",
                    reason="Scheduled for Sprint 2; this response uses a fixture.",
                ),
                UnavailableCheck(
                    check_id="active_destination_inspection",
                    title="Active destination inspection",
                    reason=(
                        "Disabled for V1. The server did not contact the destination."
                    ),
                ),
            ],
            uncertainty=Uncertainty(
                summary="No real phishing classification has been made.",
                factors=[
                    "The development provider does not extract URL features.",
                    "No destination, DNS, redirect, certificate, or reputation "
                    "check ran.",
                ],
            ),
            recommended_action=RecommendedAction(
                summary="Do not rely on this development result to open the link.",
                steps=[
                    "Avoid opening the destination from the submitted message.",
                    "Verify the request through an independent trusted channel.",
                ],
            ),
            user_context_summary=context_summary,
            model_version="development-fixture-1.0.0",
            feature_schema_version="fixture-schema-1.0.0",
            policy_version="fixture-policy-1.0.0",
            created_at=now,
            updated_at=now,
        )

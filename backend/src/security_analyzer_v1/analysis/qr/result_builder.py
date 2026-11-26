"""Build public QR responses without returning decoded private payloads."""

from collections.abc import Callable
from datetime import UTC, datetime
from typing import Protocol
from uuid import UUID, uuid4

from security_analyzer_v1.analysis.qr.classifier import ClassifiedQrContent
from security_analyzer_v1.schemas import (
    AnalysisResult,
    AnalysisStage,
    AnalysisStatus,
    QrAnalysisResponse,
    QrContentSummary,
    QrContentType,
    QrWebsiteAddress,
    RecommendedAction,
    UnavailableCheck,
    Uncertainty,
    UserContext,
    UserContextSummary,
)

QR_DECODER_VERSION = "pillow-12.3.0+zxing-cpp-3.1.0"
QR_POLICY_VERSION = "qr-content-policy-1.0.0"


class QrResultBuilder(Protocol):
    def build(
        self,
        *,
        content: ClassifiedQrContent,
        url_analysis: AnalysisResult | None,
        user_context: UserContext | None,
    ) -> QrAnalysisResponse:
        """Assemble a QR response from completed classification artifacts."""


class PassiveQrResultBuilder:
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
        content: ClassifiedQrContent,
        url_analysis: AnalysisResult | None,
        user_context: UserContext | None,
    ) -> QrAnalysisResponse:
        now = self._clock()
        status = AnalysisStatus.COMPLETE
        if url_analysis is not None and url_analysis.status is AnalysisStatus.PARTIAL:
            status = AnalysisStatus.PARTIAL
        return QrAnalysisResponse(
            analysis_id=self._id_factory(),
            status=status,
            stage=AnalysisStage.CONTENT_CLASSIFICATION,
            preliminary=False,
            content=QrContentSummary(
                content_type=content.content_type,
                summary=_content_summary(content),
                payload_length=len(content.text),
                scheme_assumed=content.scheme_assumed,
                website_address=(
                    QrWebsiteAddress(address=content.website_address)
                    if content.website_address is not None
                    else None
                ),
            ),
            url_analysis=url_analysis,
            unavailable_checks=_unavailable_checks(content.content_type),
            uncertainty=_uncertainty(content.content_type),
            recommended_action=_recommended_action(content.content_type, url_analysis),
            user_context_summary=_context_summary(user_context),
            decoder_version=QR_DECODER_VERSION,
            policy_version=QR_POLICY_VERSION,
            created_at=now,
            updated_at=now,
        )


def _content_summary(content: ClassifiedQrContent) -> str:
    if content.content_type is QrContentType.URL:
        if content.scheme_assumed:
            return (
                "A URL-like destination was decoded. HTTPS was assumed because "
                "the QR payload did not include a scheme."
            )
        return "An explicit HTTP or HTTPS destination was decoded."
    summaries = {
        QrContentType.PLAIN_TEXT: (
            "Plain text was decoded and was not forced into a URL assessment."
        ),
        QrContentType.EMAIL_ACTION: (
            "The QR code contains an email action. No email was created or sent."
        ),
        QrContentType.TELEPHONE_ACTION: (
            "The QR code contains a telephone action. No call was started."
        ),
        QrContentType.SMS_ACTION: (
            "The QR code contains a message action. No message was created or sent."
        ),
        QrContentType.WIFI_CONFIGURATION: (
            "The QR code contains Wi-Fi configuration data. No network was joined."
        ),
        QrContentType.UNSUPPORTED: (
            "The QR code contains structured content that V1 does not execute."
        ),
    }
    return summaries[content.content_type]


def _unavailable_checks(content_type: QrContentType) -> list[UnavailableCheck]:
    checks = [
        UnavailableCheck(
            check_id="qr_action_execution",
            title="QR action execution",
            reason="Actions encoded in a QR code are never executed.",
        )
    ]
    if content_type is not QrContentType.URL:
        checks.append(
            UnavailableCheck(
                check_id="url_risk_assessment_not_applicable",
                title="URL risk assessment",
                reason="The decoded content was not confidently classified as a URL.",
            )
        )
    return checks


def _uncertainty(content_type: QrContentType) -> Uncertainty:
    factors = [
        (
            "QR decoding identifies encoded content, not the trustworthiness of "
            "its source."
        ),
        (
            "No QR action was executed and the decoded payload was not externally "
            "verified."
        ),
    ]
    if content_type is not QrContentType.URL:
        factors.append("No URL risk score applies to this non-URL content.")
    return Uncertainty(
        summary="The QR image was decoded locally. The app did not follow its content.",
        factors=factors,
    )


def _recommended_action(
    content_type: QrContentType, url_analysis: AnalysisResult | None
) -> RecommendedAction:
    if url_analysis is not None:
        return url_analysis.recommended_action
    if content_type is QrContentType.PLAIN_TEXT:
        return RecommendedAction(
            summary="Review the text without treating the QR source as trusted.",
            steps=[
                "Verify where the QR code came from before acting on its message.",
                "Do not copy sensitive information into another app unless expected.",
            ],
        )
    return RecommendedAction(
        summary="Do not execute the encoded action until its source is verified.",
        steps=[
            "Confirm the QR code with the claimed organization or sender.",
            "Use a known app or trusted contact path instead of the encoded action.",
        ],
    )


def _context_summary(context: UserContext | None) -> UserContextSummary | None:
    if context is None:
        return None
    return UserContextSummary(
        summary=(
            "User-provided QR context was kept separate from decoding and any URL "
            "classification. It did not override technical evidence."
        )
    )

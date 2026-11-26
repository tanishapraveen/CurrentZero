"""Build public message results from technical artifacts and separate context."""

from collections.abc import Callable
from datetime import UTC, datetime
from uuid import UUID, uuid4

from security_analyzer_v1.analysis.message.evidence import (
    MESSAGE_FEATURE_SCHEMA_VERSION,
    MessageEvidenceSet,
    TechnicalMessageInput,
)
from security_analyzer_v1.analysis.message.policy import MessageTechnicalRisk
from security_analyzer_v1.analysis.message.url_analysis import MessageUrlBatch
from security_analyzer_v1.schemas import (
    AnalysisStage,
    AnalysisStatus,
    ConfidenceAssessment,
    ContextualCaution,
    InputType,
    MessageAnalysisResult,
    MessageType,
    RecommendedAction,
    RiskAssessment,
    RiskLevel,
    SenderRecognition,
    UnavailableCheck,
    Uncertainty,
    UserContext,
    UserContextSummary,
)

MESSAGE_POLICY_VERSION = "message-policy-1.2.0"


class MessageResultBuilder:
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
        technical_input: TechnicalMessageInput,
        url_batch: MessageUrlBatch,
        evidence: MessageEvidenceSet,
        risk: MessageTechnicalRisk,
        confidence: ConfidenceAssessment,
        user_context: UserContext | None,
    ) -> MessageAnalysisResult:
        now = self._clock()
        status = (
            AnalysisStatus.PARTIAL
            if url_batch.summary.failed_count or url_batch.summary.skipped_count
            else AnalysisStatus.COMPLETE
        )
        return MessageAnalysisResult(
            analysis_id=self._id_factory(),
            input_type=(
                InputType.EMAIL
                if technical_input.message_type is MessageType.EMAIL
                else InputType.SMS
            ),
            status=status,
            stage=AnalysisStage.AGGREGATION,
            preliminary=False,
            risk=RiskAssessment(level=risk.level),
            confidence=confidence,
            suspicious_evidence=list(evidence.suspicious),
            protective_evidence=list(evidence.protective),
            unavailable_checks=_unavailable_checks(url_batch),
            uncertainty=_uncertainty(evidence, url_batch),
            recommended_action=_recommended_action(risk.level),
            user_context_summary=_context_summary(user_context),
            model_version=risk.predictor_version,
            feature_schema_version=MESSAGE_FEATURE_SCHEMA_VERSION,
            policy_version=MESSAGE_POLICY_VERSION,
            created_at=now,
            updated_at=now,
            message_type=technical_input.message_type,
            requested_actions=list(evidence.requested_actions),
            url_processing=url_batch.summary,
            url_analyses=list(url_batch.analyses),
            contextual_caution=_contextual_caution(user_context),
        )


def _unavailable_checks(url_batch: MessageUrlBatch) -> list[UnavailableCheck]:
    checks = [
        UnavailableCheck(
            check_id="sender_authentication",
            title="Sender authentication",
            reason=(
                "Authenticated sender headers or carrier-origin records were not "
                "supplied and the message origin could not be verified."
            ),
        ),
        UnavailableCheck(
            check_id="technical_message_headers",
            title="Technical message headers",
            reason="The app only received the submitted text and optional details.",
        ),
        UnavailableCheck(
            check_id="active_destination_inspection",
            title="Active destination inspection",
            reason="Extracted links received passive analysis only.",
        ),
        UnavailableCheck(
            check_id="bare_domain_extraction",
            title="Bare-domain extraction",
            reason=(
                "The app finds full HTTP(S) links, clear www links, and reviewed "
                "shortening domains. Other domain names without a scheme may be "
                "missed."
            ),
        ),
    ]
    if url_batch.summary.skipped_count:
        checks.append(
            UnavailableCheck(
                check_id="excess_message_urls",
                title="Links beyond the analysis limit",
                reason=(
                    f"{url_batch.summary.skipped_count} unique link(s) were skipped "
                    "after the first ten."
                ),
            )
        )
    if url_batch.summary.failed_count:
        checks.append(
            UnavailableCheck(
                check_id="failed_url_subanalyses",
                title="Failed link sub-analyses",
                reason=(
                    f"{url_batch.summary.failed_count} selected link(s) could not be "
                    "analyzed."
                ),
            )
        )
    return checks


def _uncertainty(
    evidence: MessageEvidenceSet, url_batch: MessageUrlBatch
) -> Uncertainty:
    factors = [
        "The app did not receive the technical records needed to verify the sender.",
        "The app could not verify where the message came from or who sent it.",
        "No active destination, redirect, certificate, or reputation check ran.",
        "The app only checked submitted text, optional details, and extracted links.",
        "Suspicious or reassuring wording alone does not prove legitimacy or phishing.",
    ]
    if evidence.unmapped_claimed_organization:
        factors.append(
            "The user-supplied claimed organization is outside the reviewed mapping."
        )
    if url_batch.summary.skipped_count or url_batch.summary.failed_count:
        factors.append("Not every detected unique link produced a passive result.")
    return Uncertainty(
        summary=(
            "This development result cannot prove who sent the message or guarantee "
            "that it is safe."
        ),
        factors=factors,
    )


def _recommended_action(level: RiskLevel) -> RecommendedAction:
    if level is RiskLevel.HIGH_RISK:
        return RecommendedAction(
            summary="Do not follow the request; verify it through a known channel.",
            steps=[
                "Do not provide credentials, codes, payment, or personal information.",
                "Do not use links or contact details from the submitted message.",
                (
                    "Open the known app or contact the organization using a number "
                    "or website you already trust."
                ),
            ],
        )
    if level is RiskLevel.CAUTION:
        return RecommendedAction(
            summary="Pause before acting. Verify the sender another way.",
            steps=[
                (
                    "Do not share personal information, credentials, codes, or "
                    "payment yet."
                ),
                "Do not use the message's links or contact details to verify it.",
                "Use a number, app, or website you already trust.",
            ],
        )
    return RecommendedAction(
        summary=(
            "Treat this message carefully. No strong warning sign was found, but "
            "Low Risk does not prove it is safe or genuine."
        ),
        steps=[
            "Confirm that the message was expected and the sender is known.",
            "For sensitive work, use a number, app, or website you already trust.",
            "Stop if later steps request credentials, payment, or a verification code.",
        ],
    )


def _context_summary(context: UserContext | None) -> UserContextSummary | None:
    if context is None:
        return None
    return UserContextSummary(
        summary=(
            "User-provided context was kept outside technical message and URL rules. "
            "It did not change detector confidence, decrease technical risk, or "
            "override evidence."
        )
    )


def _contextual_caution(context: UserContext | None) -> ContextualCaution | None:
    if context is None:
        return None
    concern_ids: list[str] = []
    verification_steps: list[str] = []
    if context.sender_recognition is SenderRecognition.UNKNOWN:
        concern_ids.append("user_context_sender_unknown")
        summary = (
            "You said you do not recognize the sender. This user-provided context "
            "does not prove who sent the message. Verify the sender another way."
        )
        verification_steps.extend(
            [
                "Do not share personal information until the sender is verified.",
                "Use a number, app, or website you already trust.",
            ]
        )
    elif context.sender_recognition is SenderRecognition.UNSURE:
        concern_ids.append("user_context_sender_unsure")
        summary = (
            "You said you are unsure whether you recognize the sender. This "
            "uncertainty is a reason to verify the sender another way."
        )
        verification_steps.extend(
            [
                "Pause before replying or sharing personal information.",
                "Verify the sender through a contact method you already trust.",
            ]
        )
    elif context.sender_recognition is SenderRecognition.RECOGNIZED:
        concern_ids.append("user_context_sender_recognized")
        summary = (
            "You said you recognize the sender. This remains user-provided context "
            "and does not lower or override the technical result."
        )
        verification_steps.append(
            "For sensitive requests, confirm through a contact method you already "
            "trust."
        )
    else:
        concern_ids.append("user_context_additional_circumstances")
        summary = (
            "You provided additional circumstances. They remain separate from the "
            "technical result and do not prove who sent the message."
        )
        verification_steps.append(
            "Verify the circumstances using a number, app, or website you already "
            "trust."
        )
    if context.expected is False:
        concern_ids.append("user_context_message_unexpected")
        verification_steps.append(
            "Treat an unexpected request as a reason to pause before acting."
        )
    return ContextualCaution(
        summary=summary,
        concern_ids=concern_ids,
        verification_steps=verification_steps,
    )

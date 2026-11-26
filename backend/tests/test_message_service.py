"""Message orchestration, aggregation, context separation, and safety tests."""

import json
import logging
from datetime import UTC, datetime
from unittest.mock import patch
from uuid import UUID

import pytest

from security_analyzer_v1.analysis.message.result_builder import MessageResultBuilder
from security_analyzer_v1.analysis.message.service import MessageAnalysisService
from security_analyzer_v1.analysis.url.service import PassiveUrlAnalysisService
from security_analyzer_v1.schemas import (
    MAX_MESSAGE_BODY_LENGTH,
    AnalysisStatus,
    ConfidenceLevel,
    MessageAnalysisRequest,
    MessageType,
    RequestedActionType,
    RiskLevel,
    SenderRecognition,
    UserContext,
)


def _service() -> MessageAnalysisService:
    return MessageAnalysisService(url_provider=PassiveUrlAnalysisService())


@pytest.mark.parametrize("message_type", [MessageType.SMS, MessageType.EMAIL])
def test_embedded_brand_lookalike_escalates_message(message_type: MessageType) -> None:
    with patch("socket.socket.connect", side_effect=AssertionError("network used")):
        result = _service().analyze(
            MessageAnalysisRequest(
                message_type=message_type,
                body="Account update: https://micr0soft-secure-login.example.com/",
            )
        )
    assert result.risk is not None and result.risk.level is RiskLevel.HIGH_RISK
    assert result.url_analyses[0].analysis.risk.level is RiskLevel.HIGH_RISK


def test_low_signal_message_discloses_missing_metadata_and_low_risk_limits() -> None:
    result = _service().analyze(
        MessageAnalysisRequest(
            message_type=MessageType.SMS,
            body="The appointment is scheduled for Tuesday.",
        )
    )

    assert result.status is AnalysisStatus.COMPLETE
    assert result.risk is not None
    assert result.risk.level is RiskLevel.LOW_RISK
    assert result.confidence is not None
    assert result.confidence.level is ConfidenceLevel.LOW
    assert "does not prove it is safe" in result.recommended_action.summary
    assert "guarantee" in result.uncertainty.summary
    unavailable_ids = {item.check_id for item in result.unavailable_checks}
    assert unavailable_ids >= {
        "sender_authentication",
        "technical_message_headers",
        "active_destination_inspection",
        "bare_domain_extraction",
    }


def test_primary_message_language_avoids_release_jargon() -> None:
    result = _service().analyze(
        MessageAnalysisRequest(
            message_type=MessageType.SMS,
            body="Act now and send your password at https://example.com/login",
        )
    )
    assert result.confidence is not None
    primary_copy = " ".join(
        [
            result.confidence.rationale,
            result.uncertainty.summary,
            *result.uncertainty.factors,
            result.recommended_action.summary,
            *result.recommended_action.steps,
            *(item.explanation for item in result.suspicious_evidence),
            *(item.explanation for item in result.protective_evidence),
        ]
    ).lower()

    for jargon in ("lexical", "bounded", "authenticate", "independently"):
        assert jargon not in primary_copy


def test_message_aggregates_multiple_url_results_in_occurrence_order() -> None:
    with patch("socket.socket.connect", side_effect=AssertionError("network used")):
        result = _service().analyze(
            MessageAnalysisRequest(
                message_type=MessageType.EMAIL,
                subject="A routine notice",
                body=(
                    "First https://example.com/help then https://bit.ly/security-check."
                ),
            )
        )

    assert result.url_processing.analyzed_count == 2
    assert result.url_processing.failed_count == 0
    assert [item.occurrence_index for item in result.url_analyses] == sorted(
        item.occurrence_index for item in result.url_analyses
    )
    assert result.risk is not None
    assert result.risk.level is RiskLevel.CAUTION


def test_user_context_does_not_change_technical_result_or_enter_url_rules() -> None:
    technical = MessageAnalysisRequest(
        message_type=MessageType.SMS,
        body="Act now and enter your password at https://example.com/login",
    )
    contextual = technical.model_copy(
        update={
            "user_context": UserContext(
                expected=True,
                source_description="This was expected but verify independently.",
            )
        }
    )

    without_context = _service().analyze(technical)
    with_context = _service().analyze(contextual)

    assert with_context.risk == without_context.risk
    assert with_context.confidence == without_context.confidence
    assert with_context.suspicious_evidence == without_context.suspicious_evidence
    assert with_context.protective_evidence == without_context.protective_evidence
    assert with_context.contextual_caution is not None
    assert with_context.contextual_caution.affects_technical_risk is False
    assert with_context.user_context_summary is not None
    serialized = with_context.model_dump_json()
    assert "This was expected" not in serialized


@pytest.mark.parametrize(
    ("recognition", "concern_id"),
    [
        (SenderRecognition.UNKNOWN, "user_context_sender_unknown"),
        (SenderRecognition.UNSURE, "user_context_sender_unsure"),
        (SenderRecognition.RECOGNIZED, "user_context_sender_recognized"),
    ],
)
def test_sender_recognition_stays_separate_and_produces_specific_guidance(
    recognition: SenderRecognition, concern_id: str
) -> None:
    result = _service().analyze(
        MessageAnalysisRequest(
            message_type=MessageType.SMS,
            body="I need your address.",
            user_context=UserContext(sender_recognition=recognition),
        )
    )

    assert result.risk is not None
    assert result.risk.level is RiskLevel.CAUTION
    assert result.contextual_caution is not None
    assert concern_id in result.contextual_caution.concern_ids
    assert result.contextual_caution.user_provided is True
    assert result.contextual_caution.affects_technical_risk is False
    assert result.confidence is not None
    assert result.confidence.level is ConfidenceLevel.MODERATE


def test_context_omitted_has_no_contextual_caution() -> None:
    result = _service().analyze(
        MessageAnalysisRequest(
            message_type=MessageType.SMS,
            body="I need your address.",
        )
    )

    assert result.risk is not None
    assert result.risk.level is RiskLevel.CAUTION
    assert result.contextual_caution is None


@pytest.mark.parametrize(
    ("body", "expected_risk", "evidence_id"),
    [
        ("I need your address.", RiskLevel.CAUTION, "message_address_request"),
        ("Send your phone number.", RiskLevel.CAUTION, "message_phone_request"),
        ("Send your password.", RiskLevel.HIGH_RISK, "message_credential_request"),
    ],
)
def test_unknown_sender_sensitive_requests_keep_technical_policy_and_context_separate(
    body: str, expected_risk: RiskLevel, evidence_id: str
) -> None:
    result = _service().analyze(
        MessageAnalysisRequest(
            message_type=MessageType.SMS,
            body=body,
            user_context=UserContext(sender_recognition=SenderRecognition.UNKNOWN),
        )
    )

    assert result.risk is not None
    assert result.risk.level is expected_risk
    assert evidence_id in {item.evidence_id for item in result.suspicious_evidence}
    assert result.contextual_caution is not None
    assert "user_context_sender_unknown" in result.contextual_caution.concern_ids


def test_expected_ordinary_logistical_message_can_remain_low_risk() -> None:
    result = _service().analyze(
        MessageAnalysisRequest(
            message_type=MessageType.SMS,
            body="The delivery is scheduled for Tuesday afternoon.",
            user_context=UserContext(
                expected=True,
                sender_recognition=SenderRecognition.RECOGNIZED,
            ),
        )
    )

    assert result.risk is not None
    assert result.risk.level is RiskLevel.LOW_RISK


def test_delivery_failure_information_update_with_bare_shortener_is_high_risk() -> None:
    result = _service().analyze(
        MessageAnalysisRequest(
            message_type=MessageType.SMS,
            body=(
                "USPS Notice: Your package cannot be delivered due to an incomplete "
                "address. Update info here: bit.ly"
            ),
        )
    )

    assert result.risk is not None and result.risk.level is RiskLevel.HIGH_RISK
    assert result.confidence is not None
    assert result.confidence.level is ConfidenceLevel.MODERATE
    assert result.url_processing.detected_count == 1
    assert result.url_processing.analyzed_count == 1
    assert {
        "message_delivery_problem",
        "message_delivery_information_request",
        "message_caution_url",
    } <= {item.evidence_id for item in result.suspicious_evidence}
    assert any(
        item.action_type is RequestedActionType.PROVIDE_PERSONAL_INFORMATION
        for item in result.requested_actions
    )


@pytest.mark.parametrize(
    "body",
    [
        "Your package is scheduled for delivery Tuesday afternoon.",
        "The expected package was delivered to the front desk.",
        "We discussed postal delivery options during class.",
        "USPS operates a large delivery network.",
    ],
)
def test_benign_delivery_and_postal_mentions_remain_low_risk(body: str) -> None:
    result = _service().analyze(
        MessageAnalysisRequest(message_type=MessageType.SMS, body=body)
    )

    assert result.risk is not None and result.risk.level is RiskLevel.LOW_RISK


def test_delivery_problem_without_requested_action_is_not_high_risk() -> None:
    result = _service().analyze(
        MessageAnalysisRequest(
            message_type=MessageType.SMS,
            body=(
                "The status page says delivery failed; "
                "customer service is reviewing it."
            ),
        )
    )

    assert result.risk is not None
    assert result.risk.level is RiskLevel.CAUTION


@pytest.mark.parametrize(
    "body",
    [
        "Delivery could not be completed. Sign in to verify your password.",
        "Delivery failed. Pay now for a redelivery fee.",
        "Delivery failed. Act now and click here: https://example.com/help",
        "Delivery failed. Verify your account to reschedule.",
        "Delivery failed. Update your mailing address at https://example.com/help",
    ],
)
def test_delivery_problem_plus_requested_action_is_high_risk(body: str) -> None:
    result = _service().analyze(
        MessageAnalysisRequest(message_type=MessageType.SMS, body=body)
    )

    assert result.risk is not None and result.risk.level is RiskLevel.HIGH_RISK
    assert "message_delivery_problem" in {
        item.evidence_id for item in result.suspicious_evidence
    }


def test_expected_sender_cannot_lower_address_request_below_caution() -> None:
    result = _service().analyze(
        MessageAnalysisRequest(
            message_type=MessageType.SMS,
            body="Please send your home address.",
            user_context=UserContext(
                expected=True,
                sender_recognition=SenderRecognition.RECOGNIZED,
            ),
        )
    )

    assert result.risk is not None
    assert result.risk.level is RiskLevel.CAUTION


def test_more_than_ten_urls_is_partial_and_explicitly_unavailable() -> None:
    body = " ".join(f"https://example{i}.com/path" for i in range(12))

    result = _service().analyze(
        MessageAnalysisRequest(message_type=MessageType.SMS, body=body)
    )

    assert result.status is AnalysisStatus.PARTIAL
    assert result.url_processing.skipped_count == 2
    assert len(result.url_analyses) == 10
    assert result.confidence is not None
    assert result.confidence.level is ConfidenceLevel.LOW
    assert "excess_message_urls" in {
        item.check_id for item in result.unavailable_checks
    }


def test_failed_url_subanalysis_is_partial_without_fabricated_url_result() -> None:
    class FailingProvider:
        def analyze(self, request):  # type: ignore[no-untyped-def]
            raise RuntimeError("private failure detail")

    result = MessageAnalysisService(url_provider=FailingProvider()).analyze(
        MessageAnalysisRequest(
            message_type=MessageType.EMAIL,
            body="Review https://example.com/private",
        )
    )

    assert result.status is AnalysisStatus.PARTIAL
    assert result.url_processing.failed_count == 1
    assert result.url_analyses[0].analysis is None
    assert "private failure detail" not in result.model_dump_json()


def test_raw_body_and_metadata_are_absent_from_repr_response_and_logs(caplog) -> None:  # type: ignore[no-untyped-def]
    private_body = "Share the code TEST-OTP-000000 with private.person@example.com"
    request = MessageAnalysisRequest(
        message_type=MessageType.EMAIL,
        body=private_body,
        displayed_sender="Private Person <private.person@example.com>",
    )

    with caplog.at_level(logging.INFO):
        result = _service().analyze(request)

    serialized = result.model_dump_json()
    assert private_body not in repr(request)
    assert private_body not in serialized
    assert "TEST-OTP-000000" not in serialized
    assert "private.person@example.com" not in serialized
    assert private_body not in caplog.text


def test_maximum_length_hostile_body_remains_bounded() -> None:
    result = _service().analyze(
        MessageAnalysisRequest(
            message_type=MessageType.SMS,
            body="a" * MAX_MESSAGE_BODY_LENGTH,
        )
    )

    assert result.url_processing.detected_count == 0
    assert len(json.loads(result.model_dump_json())["protective_evidence"]) == 2


def test_result_builder_is_injectable_for_reproducible_contract_fixtures() -> None:
    fixture_time = datetime(2026, 1, 1, tzinfo=UTC)
    fixture_id = UUID("00000000-0000-4000-8000-000000000003")
    service = MessageAnalysisService(
        url_provider=PassiveUrlAnalysisService(),
        result_builder=MessageResultBuilder(
            id_factory=lambda: fixture_id,
            clock=lambda: fixture_time,
        ),
    )

    result = service.analyze(
        MessageAnalysisRequest(
            message_type=MessageType.SMS,
            body="A deterministic fixture message.",
        )
    )

    assert result.analysis_id == fixture_id
    assert result.created_at == fixture_time
    assert result.updated_at == fixture_time

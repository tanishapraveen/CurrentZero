"""Deterministic message evidence, policy, and privacy tests."""

import json

import pytest

from security_analyzer_v1.analysis.message.evidence import (
    RULES,
    DeterministicMessageEvidenceGenerator,
    IndicatorRule,
    MessageEvidenceSet,
    TechnicalMessageInput,
)
from security_analyzer_v1.analysis.message.policy import (
    DevelopmentMessageRiskClassifier,
    MessageConfidenceCalculator,
)
from security_analyzer_v1.analysis.message.url_analysis import (
    MessageUrlBatch,
    MessageUrlBatchAnalyzer,
)
from security_analyzer_v1.analysis.message.url_extraction import MessageUrlExtractor
from security_analyzer_v1.analysis.url.service import PassiveUrlAnalysisService
from security_analyzer_v1.schemas import (
    ConfidenceLevel,
    EvidenceSource,
    MessageType,
    RequestedActionType,
    RiskLevel,
)


def _generate(
    body: str,
    *,
    subject: str | None = None,
    claimed_organization: str | None = None,
) -> tuple[MessageEvidenceSet, MessageUrlBatch]:
    technical_input = TechnicalMessageInput(
        message_type=MessageType.EMAIL,
        body=body,
        subject=subject,
        claimed_organization=claimed_organization,
    )
    extraction = MessageUrlExtractor().extract(body)
    batch = MessageUrlBatchAnalyzer(url_provider=PassiveUrlAnalysisService()).analyze(
        extraction
    )
    return DeterministicMessageEvidenceGenerator().generate(
        technical_input, batch
    ), batch


@pytest.mark.parametrize("rule", RULES, ids=lambda rule: rule.rule_id)
def test_each_message_rule_returns_a_safe_category_without_echoing_phrase(
    rule: IndicatorRule,
) -> None:
    submitted_phrase = rule.phrases[0]

    evidence, _ = _generate(submitted_phrase)

    item = next(
        item
        for item in evidence.suspicious
        if item.evidence_id == f"message_{rule.rule_id}"
    )
    assert item.source is EvidenceSource.MESSAGE_ANALYSIS
    assert item.observed_value is not None
    assert "request detected" in item.observed_value or (
        item.observed_value == "1 matching phrase(s)"
    )
    assert submitted_phrase not in item.model_dump_json()


def test_verification_code_is_never_repeated_in_evidence() -> None:
    fake_code = "TEST-OTP-000000"
    evidence, _ = _generate(f"Reply with the code {fake_code} immediately.")

    serialized = json.dumps(
        [item.model_dump(mode="json") for item in evidence.suspicious]
    )
    assert "message_verification_code_request" in serialized
    assert fake_code not in serialized
    assert any(
        action.action_type is RequestedActionType.PROVIDE_VERIFICATION_CODE
        for action in evidence.requested_actions
    )


@pytest.mark.parametrize(
    "body",
    [
        "Send your verification code now so we can stop a payment.",
        "Please update your address now.",
        "Click the link now to keep your account open.",
        "Pay now.",
    ],
)
def test_action_now_is_pressure_without_echoing_submission(body: str) -> None:
    evidence, _ = _generate(body)
    assert "urgency" in evidence.manipulation_rule_ids
    assert "message_urgency" in {item.evidence_id for item in evidence.suspicious}
    assert "message_no_manipulation_detected" not in {
        item.evidence_id for item in evidence.protective
    }
    assert body not in json.dumps(
        [item.model_dump(mode="json") for item in evidence.suspicious]
    )


@pytest.mark.parametrize(
    "body",
    [
        "I now understand the lesson.",
        "The store is now open.",
        "You can send it tomorrow. I am home now.",
        "Never send your verification code now or later.",
        "Do not click the link now.",
        'The phrase "send your code now" is a warning sign.',
        "> Send your verification code now.\nThat was the suspicious message.",
        "For example, send your verification code now.",
    ],
)
def test_now_alone_and_quoted_or_negated_requests_are_not_pressure(body: str) -> None:
    evidence, _ = _generate(body)
    assert "urgency" not in evidence.manipulation_rule_ids
    assert "message_urgency" not in {item.evidence_id for item in evidence.suspicious}


def test_urgent_action_alone_is_not_proof_of_high_risk() -> None:
    evidence, _ = _generate("Please call now.")
    assert "urgency" in evidence.manipulation_rule_ids
    assert (
        DevelopmentMessageRiskClassifier().classify(evidence).level
        is not RiskLevel.HIGH_RISK
    )


def test_subject_only_evidence_is_labeled_as_user_metadata() -> None:
    evidence, _ = _generate("Ordinary body.", subject="Urgent final notice")

    item = next(
        item for item in evidence.suspicious if item.evidence_id == "message_urgency"
    )
    assert item.source is EvidenceSource.USER_METADATA
    assert item.user_provided is True


def test_reviewed_claim_domain_alignment_is_weak_protective_evidence() -> None:
    evidence, _ = _generate(
        "Review https://paypal.com/help", claimed_organization="PayPal"
    )

    protective_ids = {item.evidence_id for item in evidence.protective}
    assert "message_claimed_org_domain_alignment" in protective_ids
    assert evidence.claimed_brand_mismatch is False


def test_reviewed_claim_domain_mismatch_is_suspicious_user_metadata() -> None:
    evidence, _ = _generate(
        "Review https://example.com/help", claimed_organization="PayPal"
    )

    mismatch = next(
        item
        for item in evidence.suspicious
        if item.evidence_id == "message_claimed_org_domain_mismatch"
    )
    assert mismatch.source is EvidenceSource.USER_METADATA
    assert mismatch.user_provided is True
    assert evidence.claimed_brand_mismatch is True


def test_protective_evidence_does_not_override_high_risk_url() -> None:
    evidence, batch = _generate(
        "An ordinary note: https://user@paypal-login.example.com/verify"
    )

    result = DevelopmentMessageRiskClassifier().classify(evidence)
    assert result.level is RiskLevel.HIGH_RISK
    assert "message_high_risk_url" in {item.evidence_id for item in evidence.suspicious}
    assert "message_no_sensitive_action_detected" in {
        item.evidence_id for item in evidence.protective
    }
    assert (
        MessageConfidenceCalculator().calculate(evidence, batch).level
        is ConfidenceLevel.MODERATE
    )


def test_low_signal_message_has_only_weak_protective_observations() -> None:
    evidence, batch = _generate("The appointment is scheduled for Tuesday.")

    result = DevelopmentMessageRiskClassifier().classify(evidence)
    confidence = MessageConfidenceCalculator().calculate(evidence, batch)
    assert result.level is RiskLevel.LOW_RISK
    assert confidence.level is ConfidenceLevel.LOW
    assert evidence.suspicious == ()
    assert {item.evidence_id for item in evidence.protective} == {
        "message_no_manipulation_detected",
        "message_no_sensitive_action_detected",
    }
    assert all(item.reliability is ConfidenceLevel.LOW for item in evidence.protective)


def test_sensitive_action_plus_manipulation_is_high_risk() -> None:
    evidence, _ = _generate("Act now and enter your password.")

    result = DevelopmentMessageRiskClassifier().classify(evidence)

    assert result.level is RiskLevel.HIGH_RISK
    assert result.placeholder is True


def test_credential_request_without_manipulation_is_high_risk() -> None:
    evidence, _ = _generate("Please enter your password in the portal.")

    assert DevelopmentMessageRiskClassifier().classify(evidence).level is (
        RiskLevel.HIGH_RISK
    )


@pytest.mark.parametrize(
    ("body", "evidence_id"),
    [
        ("I need your address.", "message_address_request"),
        ("Could you send your residential address?", "message_address_request"),
        ("What is your phone number?", "message_phone_request"),
        ("Please provide your mobile number.", "message_phone_request"),
        ("Send your contact details.", "message_contact_information_request"),
        ("Confirm your identity information.", "message_identity_information_request"),
        ("Provide your passport number.", "message_government_identifier_request"),
        ("Send your bank account number.", "message_financial_account_request"),
        ("Reply with your one-time code.", "message_verification_code_request"),
    ],
)
def test_bounded_request_intent_recognizes_categories_without_echoing_input(
    body: str, evidence_id: str
) -> None:
    evidence, _ = _generate(body)

    item = next(item for item in evidence.suspicious if item.evidence_id == evidence_id)
    assert item.observed_value is not None
    assert "request detected" in item.observed_value
    assert body not in item.model_dump_json()


@pytest.mark.parametrize(
    "body",
    [
        "Never share your address with anyone.",
        "Do not send your phone number to an unknown person.",
        "Educational example: send your home address.",
        "The lesson quoted “send your home address” as a warning.",
        "The mailing address appears on the envelope.",
        "We discussed address formatting yesterday.",
    ],
)
def test_warning_education_quotes_and_ordinary_mentions_are_not_requests(
    body: str,
) -> None:
    evidence, _ = _generate(body)

    assert not {
        "message_address_request",
        "message_phone_request",
        "message_contact_information_request",
    } & {item.evidence_id for item in evidence.suspicious}


@pytest.mark.parametrize(
    "body",
    [
        "Never act on a message that says delivery failed.",
        "Educational example: delivery failed: update your delivery information.",
        "The lesson quoted “delivery failed: update your delivery information.”",
    ],
)
def test_delivery_warning_and_education_examples_do_not_create_delivery_evidence(
    body: str,
) -> None:
    evidence, _ = _generate(body)

    assert not {
        "message_delivery_problem",
        "message_delivery_information_request",
    } & {item.evidence_id for item in evidence.suspicious}


def test_personal_request_with_low_risk_url_is_caution() -> None:
    evidence, _ = _generate("Send your mailing address using https://example.com/help")

    assert evidence.strongest_url_risk is RiskLevel.LOW_RISK
    assert DevelopmentMessageRiskClassifier().classify(evidence).level is (
        RiskLevel.CAUTION
    )


def test_personal_request_with_caution_url_is_high_risk() -> None:
    evidence, _ = _generate(
        "Send your mailing address using https://bit.ly/security-check"
    )

    assert evidence.strongest_url_risk is RiskLevel.CAUTION
    assert DevelopmentMessageRiskClassifier().classify(evidence).level is (
        RiskLevel.HIGH_RISK
    )


def test_personal_request_with_high_risk_url_is_high_risk() -> None:
    evidence, _ = _generate(
        "Send your mailing address using https://user@paypal-login.example.com/verify"
    )

    assert evidence.strongest_url_risk is RiskLevel.HIGH_RISK
    assert DevelopmentMessageRiskClassifier().classify(evidence).level is (
        RiskLevel.HIGH_RISK
    )


def test_reassuring_wording_does_not_cancel_personal_request() -> None:
    evidence, _ = _generate(
        "This is completely safe and trustworthy. Send your home address."
    )

    assert "message_address_request" in {
        item.evidence_id for item in evidence.suspicious
    }
    assert DevelopmentMessageRiskClassifier().classify(evidence).level is (
        RiskLevel.CAUTION
    )


@pytest.mark.parametrize(
    "body",
    [
        "Your account will be suspended.",
        "Keep this confidential.",
        "Official notice from the bank security team.",
    ],
)
def test_authoritative_direct_social_engineering_signals_are_caution(
    body: str,
) -> None:
    evidence, _ = _generate(body)

    assert DevelopmentMessageRiskClassifier().classify(evidence).level is (
        RiskLevel.CAUTION
    )


@pytest.mark.parametrize(
    "body",
    [
        "Act now and send your home address.",
        "Send your phone number and keep this confidential.",
        "Send your contact details, then call this number.",
    ],
)
def test_personal_request_plus_pressure_is_high_risk(body: str) -> None:
    evidence, _ = _generate(body)

    assert DevelopmentMessageRiskClassifier().classify(evidence).level is (
        RiskLevel.HIGH_RISK
    )


@pytest.mark.parametrize(
    "body",
    [
        "Provide your passport number.",
        "Send your bank account number.",
        "Pay now with a gift card.",
        "Disable antivirus.",
    ],
)
def test_authoritative_high_risk_requests_are_high_risk(body: str) -> None:
    evidence, _ = _generate(body)

    assert DevelopmentMessageRiskClassifier().classify(evidence).level is (
        RiskLevel.HIGH_RISK
    )

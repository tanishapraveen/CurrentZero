"""Separate deterministic message risk and confidence policies."""

from dataclasses import dataclass

from security_analyzer_v1.analysis.message.evidence import MessageEvidenceSet
from security_analyzer_v1.analysis.message.url_analysis import MessageUrlBatch
from security_analyzer_v1.schemas import (
    ConfidenceAssessment,
    ConfidenceLevel,
    RiskLevel,
)

MESSAGE_PREDICTOR_VERSION = "development-message-decision-table-1.2.0"

_HIGH_RISK_REQUESTS = {
    "credential_request",
    "verification_code_request",
    "payment_request",
    "financial_account_request",
    "government_identifier_request",
    "disable_security_request",
}
_PERSONAL_INFORMATION_REQUESTS = {
    "address_request",
    "phone_request",
    "contact_information_request",
    "identity_information_request",
    "personal_information_request",
    "delivery_information_request",
}
_PERSONAL_COMBINATION_SIGNALS = {
    "urgency",
    "threat",
    "impersonation",
    "secrecy_or_bypass",
    "alternate_contact_request",
}
_DIRECT_CAUTION_SIGNALS = {
    "threat",
    "secrecy_or_bypass",
    "impersonation",
    "download_request",
    "account_verification_request",
    "delivery_problem",
}
_DELIVERY_ACTION_REQUESTS = (
    _HIGH_RISK_REQUESTS
    | _PERSONAL_INFORMATION_REQUESTS
    | {
        "account_verification_request",
        "alternate_contact_request",
        "download_request",
        "open_link_request",
    }
)


@dataclass(frozen=True, slots=True)
class MessageTechnicalRisk:
    level: RiskLevel
    predictor_version: str = MESSAGE_PREDICTOR_VERSION
    placeholder: bool = True


class DevelopmentMessageRiskClassifier:
    """Named ordinal decisions, not learned weights or probabilities."""

    def classify(self, evidence: MessageEvidenceSet) -> MessageTechnicalRisk:
        if evidence.strongest_url_risk is RiskLevel.HIGH_RISK:
            return MessageTechnicalRisk(level=RiskLevel.HIGH_RISK)
        if evidence.rule_ids & _HIGH_RISK_REQUESTS:
            return MessageTechnicalRisk(level=RiskLevel.HIGH_RISK)
        if "delivery_problem" in evidence.rule_ids and (
            evidence.rule_ids & _DELIVERY_ACTION_REQUESTS
        ):
            return MessageTechnicalRisk(level=RiskLevel.HIGH_RISK)
        personal_requests = evidence.rule_ids & _PERSONAL_INFORMATION_REQUESTS
        personal_escalation = (
            evidence.strongest_url_risk is RiskLevel.CAUTION
            or evidence.claimed_brand_mismatch
            or bool(evidence.rule_ids & _PERSONAL_COMBINATION_SIGNALS)
        )
        if personal_requests and personal_escalation:
            return MessageTechnicalRisk(level=RiskLevel.HIGH_RISK)
        if (
            personal_requests
            or evidence.strongest_url_risk is RiskLevel.CAUTION
            or evidence.claimed_brand_mismatch
            or bool(evidence.rule_ids & _DIRECT_CAUTION_SIGNALS)
            or len(evidence.manipulation_rule_ids) >= 2
        ):
            return MessageTechnicalRisk(level=RiskLevel.CAUTION)
        return MessageTechnicalRisk(level=RiskLevel.LOW_RISK)


class MessageConfidenceCalculator:
    """Describe evidence specificity and coverage without receiving risk."""

    def calculate(
        self, evidence: MessageEvidenceSet, url_batch: MessageUrlBatch
    ) -> ConfidenceAssessment:
        if url_batch.summary.failed_count or url_batch.summary.skipped_count:
            return ConfidenceAssessment(
                level=ConfidenceLevel.LOW,
                rationale=(
                    "Low confidence: at least one detected link failed analysis or "
                    "was skipped by the ten-link limit. The app also could not verify "
                    "who sent the message."
                ),
            )
        specific_rules = evidence.sensitive_rule_ids | {
            rule_id
            for rule_id in evidence.rule_ids
            if rule_id in {"threat", "secrecy_or_bypass"}
        }
        if (
            specific_rules
            or evidence.claimed_brand_mismatch
            or evidence.strongest_url_risk in {RiskLevel.CAUTION, RiskLevel.HIGH_RISK}
        ):
            return ConfidenceAssessment(
                level=ConfidenceLevel.MODERATE,
                rationale=(
                    "Moderate confidence: the message or one of its links showed a "
                    "clear warning sign. The app still could not verify who sent it."
                ),
            )
        return ConfidenceAssessment(
            level=ConfidenceLevel.LOW,
            rationale=(
                "Low confidence: the app only checked the submitted text and link "
                "structure. It could not verify who sent the message."
            ),
        )

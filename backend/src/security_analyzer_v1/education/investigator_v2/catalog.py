"""Reviewed deterministic claims, actions, attack patterns, and limitations."""

from __future__ import annotations

from dataclasses import dataclass

from security_analyzer_v1.education.investigator_v2.context import (
    EvidenceDispositionV2,
    InvestigatorContextV2,
)
from security_analyzer_v1.education.investigator_v2.schemas import (
    AttackPatternIdV2,
    InvestigatorIntentV2,
    LimitationIdV2,
    SafeActionIdV2,
)
from security_analyzer_v1.schemas import RequestedActionType, RiskLevel

INVESTIGATOR_V2_CATALOG_VERSION = "investigator-v2-catalog-1.0.0"


@dataclass(frozen=True, slots=True)
class SafeActionDefinition:
    action_id: SafeActionIdV2
    title: str
    explanation: str


SAFE_ACTIONS: dict[SafeActionIdV2, SafeActionDefinition] = {
    SafeActionIdV2.STOP_INTERACTION: SafeActionDefinition(
        SafeActionIdV2.STOP_INTERACTION,
        "Pause the interaction",
        "Do not click, open, download, reply, or continue through the supplied route.",
    ),
    SafeActionIdV2.VERIFY_OFFICIAL_CHANNEL: SafeActionDefinition(
        SafeActionIdV2.VERIFY_OFFICIAL_CHANNEL,
        "Verify independently",
        "Use contact information you obtained independently from a source you trust.",
    ),
    SafeActionIdV2.NAVIGATE_OFFICIALLY: SafeActionDefinition(
        SafeActionIdV2.NAVIGATE_OFFICIALLY,
        "Open the official service yourself",
        "Use a known official app, saved bookmark, or address you type yourself.",
    ),
    SafeActionIdV2.CONTACT_TRUSTED_SOURCE: SafeActionDefinition(
        SafeActionIdV2.CONTACT_TRUSTED_SOURCE,
        "Contact the claimed organization separately",
        "Start a new contact using information you already trust, not details in "
        "the questionable request.",
    ),
    SafeActionIdV2.SECURE_CREDENTIALS: SafeActionDefinition(
        SafeActionIdV2.SECURE_CREDENTIALS,
        "Protect the affected account",
        "If a password or code was shared, use the official service to change the "
        "password and review account access.",
    ),
    SafeActionIdV2.PROTECT_PAYMENT_ACCOUNT: SafeActionDefinition(
        SafeActionIdV2.PROTECT_PAYMENT_ACCOUNT,
        "Contact the payment provider",
        "If payment information was shared, contact the provider through its "
        "official app, statement, or known number.",
    ),
    SafeActionIdV2.REPORT_AND_REMOVE: SafeActionDefinition(
        SafeActionIdV2.REPORT_AND_REMOVE,
        "Report and remove it",
        "Use the platform or organization's official reporting option, then "
        "remove the suspicious content when appropriate.",
    ),
    SafeActionIdV2.ASK_TRUSTED_SUPPORT: SafeActionDefinition(
        SafeActionIdV2.ASK_TRUSTED_SUPPORT,
        "Ask someone you trust",
        "A trusted adult, IT administrator, or security team can help verify the "
        "request without using its supplied route.",
    ),
}


@dataclass(frozen=True, slots=True)
class AttackPatternMatch:
    pattern_id: AttackPatternIdV2
    evidence_ids: tuple[str, ...]


_CREDENTIAL_ACTIONS = {
    RequestedActionType.PROVIDE_CREDENTIALS,
    RequestedActionType.PROVIDE_VERIFICATION_CODE,
    RequestedActionType.VERIFY_ACCOUNT,
}


def attack_patterns(context: InvestigatorContextV2) -> tuple[AttackPatternMatch, ...]:
    matches: list[AttackPatternMatch] = []
    evidence_ids = {item.evidence_id for item in context.evidence}
    structural_ids = tuple(
        item
        for item in (
            "brand_lookalike_domain",
            "brand_domain_mismatch",
            "url_userinfo_deception",
        )
        if item in evidence_ids
    )
    if structural_ids:
        matches.append(
            AttackPatternMatch(
                AttackPatternIdV2.STRUCTURAL_DESTINATION_DECEPTION,
                structural_ids,
            )
        )
    for action in context.requested_actions:
        pattern: AttackPatternIdV2 | None = None
        if action.action_type in _CREDENTIAL_ACTIONS:
            pattern = AttackPatternIdV2.CREDENTIAL_OR_CODE_CAPTURE
        elif action.action_type is RequestedActionType.MAKE_PAYMENT:
            pattern = AttackPatternIdV2.PAYMENT_DIVERSION
        elif action.action_type is RequestedActionType.PROVIDE_PERSONAL_INFORMATION:
            pattern = AttackPatternIdV2.PERSONAL_INFORMATION_COLLECTION
        elif (
            action.action_type
            in {
                RequestedActionType.OPEN_LINK,
                RequestedActionType.DOWNLOAD_OR_OPEN,
                RequestedActionType.CONTACT_ALTERNATE,
                RequestedActionType.DISABLE_SECURITY,
            }
            and context.flags.has_social_engineering
        ):
            pattern = AttackPatternIdV2.PRESSURED_LINK_INTERACTION
        if pattern is not None and not any(
            existing.pattern_id is pattern for existing in matches
        ):
            matches.append(AttackPatternMatch(pattern, action.supporting_evidence_ids))
    return tuple(matches)


def applicable_safe_action_ids(
    context: InvestigatorContextV2,
) -> frozenset[SafeActionIdV2]:
    available = {
        SafeActionIdV2.STOP_INTERACTION,
        SafeActionIdV2.VERIFY_OFFICIAL_CHANNEL,
        SafeActionIdV2.ASK_TRUSTED_SUPPORT,
    }
    if context.flags.has_url or context.flags.has_qr:
        available.add(SafeActionIdV2.NAVIGATE_OFFICIALLY)
    if context.flags.has_social_engineering or context.user_context.provided:
        available.add(SafeActionIdV2.CONTACT_TRUSTED_SOURCE)
    action_types = {item.action_type for item in context.requested_actions}
    if action_types & _CREDENTIAL_ACTIONS:
        available.add(SafeActionIdV2.SECURE_CREDENTIALS)
    if RequestedActionType.MAKE_PAYMENT in action_types:
        available.add(SafeActionIdV2.PROTECT_PAYMENT_ACCOUNT)
    if context.risk in {RiskLevel.CAUTION, RiskLevel.HIGH_RISK} or any(
        item.disposition is EvidenceDispositionV2.SUSPICIOUS
        for item in context.evidence
    ):
        available.add(SafeActionIdV2.REPORT_AND_REMOVE)
    return frozenset(available)


def applicable_limitation_ids(
    context: InvestigatorContextV2,
) -> frozenset[LimitationIdV2]:
    limitations = {LimitationIdV2.PASSIVE_ONLY}
    if context.flags.has_url:
        limitations.add(LimitationIdV2.DESTINATION_NOT_OPENED)
    if context.input_type.value in {"email", "sms", "screenshot"}:
        limitations.add(LimitationIdV2.SENDER_NOT_VERIFIED)
    if context.flags.has_social_engineering:
        limitations.add(LimitationIdV2.WORDING_NOT_PROOF)
    if context.flags.ocr_limited:
        limitations.add(LimitationIdV2.OCR_LIMITED)
    if context.analysis_status.value == "insufficient_evidence":
        limitations.add(LimitationIdV2.INSUFFICIENT_EVIDENCE)
    if context.risk is RiskLevel.LOW_RISK:
        limitations.add(LimitationIdV2.LOW_RISK_NOT_SAFE)
    return frozenset(limitations)


CLAIMS_BY_INTENT: dict[InvestigatorIntentV2, frozenset[str]] = {
    InvestigatorIntentV2.WHY_FLAGGED: frozenset({"result_overview", "evidence_reason"}),
    InvestigatorIntentV2.MOST_IMPORTANT_CLUE: frozenset({"strongest_clue"}),
    InvestigatorIntentV2.WHAT_ATTACKER_WANTS: frozenset({"possible_pattern_goal"}),
    InvestigatorIntentV2.WHAT_COULD_HAPPEN: frozenset({"conditional_outcome"}),
    InvestigatorIntentV2.WHAT_SHOULD_I_DO: frozenset(
        {"detector_action", "safe_action"}
    ),
    InvestigatorIntentV2.HOW_TO_VERIFY_SAFELY: frozenset({"independent_verification"}),
    InvestigatorIntentV2.WHY_THIS_RISK_LEVEL: frozenset({"risk_level_reason"}),
    InvestigatorIntentV2.WHY_THIS_CONFIDENCE: frozenset({"confidence_reason"}),
    InvestigatorIntentV2.EXPLAIN_EVIDENCE: frozenset({"selected_evidence"}),
    InvestigatorIntentV2.EXPLAIN_SIMPLY: frozenset({"simple_summary"}),
    InvestigatorIntentV2.TECHNICAL_EXPLANATION: frozenset({"technical_summary"}),
    InvestigatorIntentV2.HOW_TO_SPOT_NEXT_TIME: frozenset({"recognition_pattern"}),
    InvestigatorIntentV2.WHAT_WAS_NOT_CHECKED: frozenset({"analysis_limits"}),
    InvestigatorIntentV2.WHAT_IF_I_ALREADY_INTERACTED: frozenset(
        {"conditional_recovery"}
    ),
    InvestigatorIntentV2.CUSTOM_ANALYSIS_QUESTION: frozenset({"question_boundary"}),
}


LIMITATION_TEXT: dict[LimitationIdV2, str] = {
    LimitationIdV2.PASSIVE_ONLY: (
        "The analysis used passive checks and did not investigate a live destination."
    ),
    LimitationIdV2.SENDER_NOT_VERIFIED: (
        "The analysis did not verify who sent or created the content."
    ),
    LimitationIdV2.DESTINATION_NOT_OPENED: (
        "The destination was not opened, so page contents and ownership were not "
        "verified."
    ),
    LimitationIdV2.WORDING_NOT_PROOF: (
        "Pressure or suspicious wording is a warning pattern, not proof by itself."
    ),
    LimitationIdV2.OCR_LIMITED: (
        "Some screenshot text could not be read reliably and was not treated as a "
        "confirmed fact."
    ),
    LimitationIdV2.INSUFFICIENT_EVIDENCE: (
        "There was not enough reliable evidence to assign Risk or Confidence."
    ),
    LimitationIdV2.HISTORICAL_CONTEXT_LIMITED: (
        "This saved result lacks newer grounding fields, so only its existing "
        "explanation is available."
    ),
    LimitationIdV2.LOW_RISK_NOT_SAFE: (
        "Low Risk means fewer warning signs were observed; it is not a safety "
        "guarantee."
    ),
}

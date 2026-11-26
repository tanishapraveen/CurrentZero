"""Bounded deterministic message evidence and requested-action extraction."""

import re
from dataclasses import dataclass, field

from security_analyzer_v1.analysis.message.url_analysis import MessageUrlBatch
from security_analyzer_v1.analysis.url.rules import BRAND_RULES, BrandRule
from security_analyzer_v1.schemas import (
    ConfidenceLevel,
    EducationalConcept,
    Evidence,
    EvidenceCategory,
    EvidenceImportance,
    EvidenceSource,
    MessageType,
    RequestedAction,
    RequestedActionType,
    RiskLevel,
)

MESSAGE_FEATURE_SCHEMA_VERSION = "message-indicators-1.2.1"


@dataclass(frozen=True, slots=True, repr=False)
class TechnicalMessageInput:
    message_type: MessageType
    body: str = field(repr=False)
    displayed_sender: str | None = field(default=None, repr=False)
    subject: str | None = field(default=None, repr=False)
    claimed_organization: str | None = field(default=None, repr=False)

    def __repr__(self) -> str:
        return f"TechnicalMessageInput(message_type={self.message_type.value!r})"


@dataclass(frozen=True, slots=True)
class IndicatorRule:
    rule_id: str
    title: str
    explanation: str
    phrases: tuple[str, ...]
    importance: EvidenceImportance
    reliability: ConfidenceLevel
    concept: EducationalConcept
    sensitive: bool = False
    manipulation: bool = False
    action_type: RequestedActionType | None = None
    action_summary: str | None = None


@dataclass(frozen=True, slots=True)
class MessageEvidenceSet:
    suspicious: tuple[Evidence, ...]
    protective: tuple[Evidence, ...]
    requested_actions: tuple[RequestedAction, ...]
    rule_ids: frozenset[str]
    sensitive_rule_ids: frozenset[str]
    manipulation_rule_ids: frozenset[str]
    strongest_url_risk: RiskLevel | None
    claimed_brand_mismatch: bool
    unmapped_claimed_organization: bool


@dataclass(frozen=True, slots=True, repr=False)
class VisibleTextInput:
    """Neutral bounded visible text, independent of email/SMS provenance."""

    primary_text: str = field(repr=False)
    secondary_text: str = field(default="", repr=False)


@dataclass(frozen=True, slots=True)
class VisibleTextRuleMatch:
    rule: IndicatorRule = field(repr=False)
    primary_count: int
    secondary_count: int

    @property
    def count(self) -> int:
        return self.primary_count + self.secondary_count


@dataclass(frozen=True, slots=True)
class VisibleTextSignals:
    matches: tuple[VisibleTextRuleMatch, ...]
    rule_ids: frozenset[str]
    sensitive_rule_ids: frozenset[str]
    manipulation_rule_ids: frozenset[str]


class VisibleTextSignalEngine:
    """Extract neutral deterministic signals from bounded English text."""

    def analyze(self, visible_text: VisibleTextInput) -> VisibleTextSignals:
        primary = visible_text.primary_text.casefold()
        secondary = visible_text.secondary_text.casefold()
        matches: list[VisibleTextRuleMatch] = []
        rule_ids: set[str] = set()
        sensitive: set[str] = set()
        manipulation: set[str] = set()
        for rule in RULES:
            primary_count = _rule_count(primary, rule)
            secondary_count = _rule_count(secondary, rule)
            if not primary_count and not secondary_count:
                continue
            matches.append(
                VisibleTextRuleMatch(
                    rule=rule,
                    primary_count=primary_count,
                    secondary_count=secondary_count,
                )
            )
            rule_ids.add(rule.rule_id)
            if rule.sensitive:
                sensitive.add(rule.rule_id)
            if rule.manipulation:
                manipulation.add(rule.rule_id)
        return VisibleTextSignals(
            matches=tuple(matches),
            rule_ids=frozenset(rule_ids),
            sensitive_rule_ids=frozenset(sensitive),
            manipulation_rule_ids=frozenset(manipulation),
        )


RULES: tuple[IndicatorRule, ...] = (
    IndicatorRule(
        rule_id="urgency",
        title="Urgency or time pressure",
        explanation=(
            "The submitted wording uses time pressure. Urgency can be legitimate "
            "and is not proof of phishing by itself."
        ),
        phrases=(
            "act now",
            "immediately",
            "urgent",
            "expires today",
            "within 24 hours",
            "final notice",
        ),
        importance=EvidenceImportance.MEDIUM,
        reliability=ConfidenceLevel.MODERATE,
        concept=EducationalConcept.URGENCY_AND_SOCIAL_ENGINEERING,
        manipulation=True,
    ),
    IndicatorRule(
        rule_id="threat",
        title="Threat or fear language",
        explanation=(
            "The message describes a consequence intended to pressure action. "
            "The wording alone cannot establish malicious intent."
        ),
        phrases=(
            "account will be suspended",
            "legal action",
            "you will be arrested",
            "service will be terminated",
            "account will be closed",
        ),
        importance=EvidenceImportance.HIGH,
        reliability=ConfidenceLevel.MODERATE,
        concept=EducationalConcept.URGENCY_AND_SOCIAL_ENGINEERING,
        manipulation=True,
    ),
    IndicatorRule(
        rule_id="delivery_problem",
        title="Delivery problem or redelivery pressure",
        explanation=(
            "The message describes a package or delivery problem that may pressure "
            "the recipient to act. This can be legitimate and is not proof of "
            "phishing by itself."
        ),
        phrases=(
            "cannot be delivered",
            "could not be delivered",
            "delivery could not be completed",
            "delivery cannot be completed",
            "unable to deliver",
            "delivery failed",
            "delivery attempt failed",
            "incomplete address",
            "redelivery required",
        ),
        importance=EvidenceImportance.MEDIUM,
        reliability=ConfidenceLevel.MODERATE,
        concept=EducationalConcept.URGENCY_AND_SOCIAL_ENGINEERING,
        manipulation=True,
    ),
    IndicatorRule(
        rule_id="unexpected_benefit",
        title="Prize, reward, refund, or unexpected benefit",
        explanation=(
            "The message offers an unexpected benefit. Offers can be genuine, so "
            "check the offer using a number, app, or website you already trust."
        ),
        phrases=(
            "you won",
            "claim your prize",
            "unexpected refund",
            "free gift",
            "claim your reward",
        ),
        importance=EvidenceImportance.MEDIUM,
        reliability=ConfidenceLevel.MODERATE,
        concept=EducationalConcept.URGENCY_AND_SOCIAL_ENGINEERING,
        manipulation=True,
    ),
    IndicatorRule(
        rule_id="impersonation",
        title="Authority or identity claim",
        explanation=(
            "The message claims authority or an organizational identity that "
            "pasted text alone cannot prove."
        ),
        phrases=(
            "we are from",
            "official notice",
            "bank security team",
            "it department",
            "the ceo",
            "tax agency",
        ),
        importance=EvidenceImportance.MEDIUM,
        reliability=ConfidenceLevel.MODERATE,
        concept=EducationalConcept.URGENCY_AND_SOCIAL_ENGINEERING,
        manipulation=True,
    ),
    IndicatorRule(
        rule_id="open_link_request",
        title="Link-opening request",
        explanation=(
            "The message asks the recipient to open or follow a link. The linked "
            "destination is assessed separately when it can be extracted."
        ),
        phrases=("click here", "click the link", "follow the link", "visit this link"),
        importance=EvidenceImportance.MEDIUM,
        reliability=ConfidenceLevel.MODERATE,
        concept=EducationalConcept.SAFE_VERIFICATION,
        action_type=RequestedActionType.OPEN_LINK,
        action_summary="The message appears to request opening or following a link.",
    ),
    IndicatorRule(
        rule_id="credential_request",
        title="Credential or password request",
        explanation=(
            "The message asks for sign-in credentials or a password. The submitted "
            "value is never reproduced."
        ),
        phrases=(
            "enter your password",
            "confirm your password",
            "send your password",
            "login credentials",
            "sign in to verify",
        ),
        importance=EvidenceImportance.CRITICAL,
        reliability=ConfidenceLevel.HIGH,
        concept=EducationalConcept.CREDENTIAL_REQUESTS,
        sensitive=True,
        action_type=RequestedActionType.PROVIDE_CREDENTIALS,
        action_summary="The message appears to request credentials or a password.",
    ),
    IndicatorRule(
        rule_id="verification_code_request",
        title="Verification-code request",
        explanation=(
            "The message asks for a verification or one-time code. Detected code "
            "values are never copied into evidence."
        ),
        phrases=(
            "send the verification code",
            "reply with the code",
            "one-time code",
            "security code",
            "share the code",
        ),
        importance=EvidenceImportance.CRITICAL,
        reliability=ConfidenceLevel.HIGH,
        concept=EducationalConcept.CREDENTIAL_REQUESTS,
        sensitive=True,
        action_type=RequestedActionType.PROVIDE_VERIFICATION_CODE,
        action_summary="The message appears to request a verification code.",
    ),
    IndicatorRule(
        rule_id="payment_request",
        title="Payment, transfer, gift-card, or cryptocurrency request",
        explanation=(
            "The message asks for a financial transfer or payment-like action. "
            "No account or payment identifiers are reproduced."
        ),
        phrases=(
            "gift card",
            "wire transfer",
            "send bitcoin",
            "send cryptocurrency",
            "payment required",
            "pay now",
        ),
        importance=EvidenceImportance.CRITICAL,
        reliability=ConfidenceLevel.HIGH,
        concept=EducationalConcept.URGENCY_AND_SOCIAL_ENGINEERING,
        sensitive=True,
        action_type=RequestedActionType.MAKE_PAYMENT,
        action_summary="The message appears to request payment or a transfer.",
    ),
    IndicatorRule(
        rule_id="address_request",
        title="Address-information request",
        explanation=(
            "The message asks for home, residential, mailing, or street-address "
            "information. No submitted address is included in the evidence."
        ),
        phrases=(
            "send your address",
            "provide your home address",
            "confirm your mailing address",
        ),
        importance=EvidenceImportance.HIGH,
        reliability=ConfidenceLevel.MODERATE,
        concept=EducationalConcept.CREDENTIAL_REQUESTS,
        sensitive=True,
        action_type=RequestedActionType.PROVIDE_PERSONAL_INFORMATION,
        action_summary="The message appears to request address information.",
    ),
    IndicatorRule(
        rule_id="delivery_information_request",
        title="Delivery-information update request",
        explanation=(
            "A nearby package or delivery problem is paired with a request to "
            "update address or personal delivery information. No submitted value "
            "is included in the evidence."
        ),
        phrases=("delivery failed: update your delivery information",),
        importance=EvidenceImportance.HIGH,
        reliability=ConfidenceLevel.MODERATE,
        concept=EducationalConcept.CREDENTIAL_REQUESTS,
        sensitive=True,
        action_type=RequestedActionType.PROVIDE_PERSONAL_INFORMATION,
        action_summary=(
            "The message appears to request address or delivery information."
        ),
    ),
    IndicatorRule(
        rule_id="phone_request",
        title="Phone-number request",
        explanation=(
            "The message asks for a phone, mobile, telephone, or cell number. No "
            "submitted number is included in the evidence."
        ),
        phrases=(
            "send your phone number",
            "provide your mobile number",
            "what is your telephone number",
        ),
        importance=EvidenceImportance.HIGH,
        reliability=ConfidenceLevel.MODERATE,
        concept=EducationalConcept.CREDENTIAL_REQUESTS,
        sensitive=True,
        action_type=RequestedActionType.PROVIDE_PERSONAL_INFORMATION,
        action_summary="The message appears to request phone-number information.",
    ),
    IndicatorRule(
        rule_id="contact_information_request",
        title="Contact-information request",
        explanation=(
            "The message asks for contact details. No submitted email address, "
            "phone number, or other contact value is included in the evidence."
        ),
        phrases=(
            "send your contact information",
            "provide your contact details",
            "confirm your email address",
        ),
        importance=EvidenceImportance.HIGH,
        reliability=ConfidenceLevel.MODERATE,
        concept=EducationalConcept.CREDENTIAL_REQUESTS,
        sensitive=True,
        action_type=RequestedActionType.PROVIDE_PERSONAL_INFORMATION,
        action_summary="The message appears to request contact information.",
    ),
    IndicatorRule(
        rule_id="identity_information_request",
        title="Identity-information request",
        explanation=(
            "The message asks for identity details. No submitted identity value is "
            "included in the evidence."
        ),
        phrases=(
            "send your identity information",
            "provide your identification details",
            "confirm your identity details",
        ),
        importance=EvidenceImportance.HIGH,
        reliability=ConfidenceLevel.MODERATE,
        concept=EducationalConcept.CREDENTIAL_REQUESTS,
        sensitive=True,
        action_type=RequestedActionType.PROVIDE_PERSONAL_INFORMATION,
        action_summary="The message appears to request identity information.",
    ),
    IndicatorRule(
        rule_id="government_identifier_request",
        title="Government-identifier request",
        explanation=(
            "The message asks for a government-issued identifier. No submitted "
            "identifier is included in the evidence."
        ),
        phrases=(
            "send your social security number",
            "provide your passport number",
            "confirm your driver license number",
        ),
        importance=EvidenceImportance.CRITICAL,
        reliability=ConfidenceLevel.HIGH,
        concept=EducationalConcept.CREDENTIAL_REQUESTS,
        sensitive=True,
        action_type=RequestedActionType.PROVIDE_PERSONAL_INFORMATION,
        action_summary=(
            "The message appears to request a government-issued identifier."
        ),
    ),
    IndicatorRule(
        rule_id="financial_account_request",
        title="Financial or account-information request",
        explanation=(
            "The message asks for financial or account information. No submitted "
            "account, routing, or card value is included in the evidence."
        ),
        phrases=(
            "send your bank account number",
            "provide your routing number",
            "confirm your card number",
        ),
        importance=EvidenceImportance.CRITICAL,
        reliability=ConfidenceLevel.HIGH,
        concept=EducationalConcept.CREDENTIAL_REQUESTS,
        sensitive=True,
        action_type=RequestedActionType.PROVIDE_PERSONAL_INFORMATION,
        action_summary=(
            "The message appears to request financial or account information."
        ),
    ),
    IndicatorRule(
        rule_id="personal_information_request",
        title="Personal-information request",
        explanation=(
            "The message asks for personal information. No submitted personal value "
            "is included in the evidence."
        ),
        phrases=(
            "send your personal information",
            "provide your personal details",
            "confirm your date of birth",
        ),
        importance=EvidenceImportance.HIGH,
        reliability=ConfidenceLevel.MODERATE,
        concept=EducationalConcept.CREDENTIAL_REQUESTS,
        sensitive=True,
        action_type=RequestedActionType.PROVIDE_PERSONAL_INFORMATION,
        action_summary=("The message appears to request personal information."),
    ),
    IndicatorRule(
        rule_id="download_request",
        title="Download or open-content request",
        explanation=(
            "The message asks the recipient to download, install, or open content. "
            "No attachment or destination was opened."
        ),
        phrases=(
            "download the attachment",
            "open the attachment",
            "install this app",
            "open the file",
        ),
        importance=EvidenceImportance.HIGH,
        reliability=ConfidenceLevel.MODERATE,
        concept=EducationalConcept.SAFE_VERIFICATION,
        sensitive=True,
        action_type=RequestedActionType.DOWNLOAD_OR_OPEN,
        action_summary="The message appears to request opening or downloading content.",
    ),
    IndicatorRule(
        rule_id="alternate_contact_request",
        title="Alternate contact request",
        explanation=(
            "The message asks the recipient to switch to another contact path. "
            "Phone numbers and email addresses are not reproduced."
        ),
        phrases=(
            "call this number",
            "reply to this email",
            "contact us at",
            "message this number",
        ),
        importance=EvidenceImportance.MEDIUM,
        reliability=ConfidenceLevel.MODERATE,
        concept=EducationalConcept.SAFE_VERIFICATION,
        action_type=RequestedActionType.CONTACT_ALTERNATE,
        action_summary="The message appears to request using another contact path.",
    ),
    IndicatorRule(
        rule_id="secrecy_or_bypass",
        title="Secrecy or bypass request",
        explanation=(
            "The message asks for secrecy or bypassing a normal process. This is a "
            "social-engineering indicator, not proof by itself."
        ),
        phrases=(
            "do not tell",
            "keep this confidential",
            "bypass approval",
            "outside normal process",
            "do not contact",
        ),
        importance=EvidenceImportance.HIGH,
        reliability=ConfidenceLevel.MODERATE,
        concept=EducationalConcept.URGENCY_AND_SOCIAL_ENGINEERING,
        manipulation=True,
    ),
    IndicatorRule(
        rule_id="disable_security_request",
        title="Request to disable security protections",
        explanation=(
            "The message asks for a security protection or warning to be disabled "
            "or ignored."
        ),
        phrases=(
            "disable antivirus",
            "turn off security",
            "ignore the warning",
            "disable two-factor",
            "bypass security",
        ),
        importance=EvidenceImportance.CRITICAL,
        reliability=ConfidenceLevel.HIGH,
        concept=EducationalConcept.SAFE_VERIFICATION,
        sensitive=True,
        action_type=RequestedActionType.DISABLE_SECURITY,
        action_summary="The message appears to request disabling a security control.",
    ),
    IndicatorRule(
        rule_id="account_verification_request",
        title="Account-verification request",
        explanation=(
            "The message asks for account verification. This can be legitimate, but "
            "the request should be verified through a known channel."
        ),
        phrases=(
            "verify your account",
            "confirm your account",
            "validate your account",
        ),
        importance=EvidenceImportance.MEDIUM,
        reliability=ConfidenceLevel.MODERATE,
        concept=EducationalConcept.SAFE_VERIFICATION,
        action_type=RequestedActionType.VERIFY_ACCOUNT,
        action_summary="The message appears to request account verification.",
    ),
)

_REQUEST_TARGETS: dict[str, tuple[re.Pattern[str], ...]] = {
    "credential_request": (
        re.compile(r"\bpasswords?\b"),
        re.compile(r"\b(?:login|sign[- ]?in|account) credentials?\b"),
        re.compile(r"\b(?:login|sign[- ]?in) details?\b"),
    ),
    "verification_code_request": (
        re.compile(r"\b(?:verification|security|authentication) codes?\b"),
        re.compile(r"\bone[- ]?time (?:password|passcode|codes?)\b"),
        re.compile(r"\b(?:2fa|two[- ]factor) codes?\b"),
        re.compile(r"\botp\b"),
    ),
    "address_request": (
        re.compile(
            r"(?<!email )(?<!web )\b(?:home|residential|mailing|street) address\b"
        ),
        re.compile(r"(?<!email )(?<!web )\baddress\b"),
    ),
    "phone_request": (
        re.compile(r"\b(?:phone|mobile|telephone|cell) (?:number|contact)\b"),
    ),
    "contact_information_request": (
        re.compile(r"\bcontact (?:information|details?)\b"),
        re.compile(r"\bemail address\b"),
    ),
    "identity_information_request": (
        re.compile(r"\bidentity (?:information|details?)\b"),
        re.compile(r"\bidentification (?:information|details?)\b"),
        re.compile(r"\bid (?:information|details?)\b"),
    ),
    "government_identifier_request": (
        re.compile(r"\b(?:social security|national identification) number\b"),
        re.compile(r"\bssn\b"),
        re.compile(r"\bpassport (?:number|details?)\b"),
        re.compile(r"\bdriver(?:'s)? licen[cs]e (?:number|details?)\b"),
        re.compile(r"\b(?:national|government|taxpayer) id(?:entifier)?\b"),
    ),
    "financial_account_request": (
        re.compile(r"\b(?:bank|financial) account (?:number|information|details?)\b"),
        re.compile(r"\b(?:routing|card|credit card|debit card) number\b"),
        re.compile(r"\bfinancial (?:information|details?)\b"),
    ),
    "personal_information_request": (
        re.compile(r"\bpersonal (?:information|details?)\b"),
        re.compile(r"\b(?:date of birth|birth date)\b"),
    ),
    "disable_security_request": (
        re.compile(r"\b(?:antivirus|security protections?|security warnings?)\b"),
        re.compile(r"\b(?:two[- ]factor|2fa)\b"),
    ),
}

_REQUEST_OBSERVED_VALUES: dict[str, str] = {
    "credential_request": "Credential request detected",
    "verification_code_request": "Verification-code request detected",
    "address_request": "Address-information request detected",
    "delivery_information_request": "Delivery-information request detected",
    "phone_request": "Phone-number request detected",
    "contact_information_request": "Contact-information request detected",
    "identity_information_request": "Identity-information request detected",
    "government_identifier_request": "Government-identifier request detected",
    "financial_account_request": "Financial-account request detected",
    "personal_information_request": "Personal-information request detected",
    "disable_security_request": "Security-disable request detected",
}

_REQUEST_INTENT = re.compile(
    r"\b(?:ask(?:ing|ed)? for|bypass|can (?:i|we) have|confirm|disable|disclose|"
    r"enter|give|ignore|"
    r"i need|may (?:i|we) have|need(?:ed|s)?|provide|reply with|request(?:ing|ed)?|"
    r"require(?:d|s)?|send|share|submit|supply|tell (?:me|us)|update|verify|"
    r"turn off|what(?:'s| is)|where is)\b"
)
_REQUEST_SUFFIX = re.compile(r"^\s*(?:is|are|was|were)?\s*(?:needed|required)\b")
_WARNING_LANGUAGE = re.compile(
    r"\b(?:avoid|beware of|do not|don't|must not|mustn't|never|should not|"
    r"shouldn't)\b"
)
_EDUCATIONAL_LANGUAGE = re.compile(
    r"\b(?:awareness (?:example|lesson)|educational (?:example|text)|for example|"
    r"for instance|lesson (?:quoted|says|text)|the phrase|training example)\b"
)
_QUOTED_CONTENT = re.compile(
    '"[^"\n]*"|\u201c[^\u201d\n]*\u201d|\u2018[^\u2019\n]*\u2019'
)
_DELIVERY_INFORMATION_REQUEST = re.compile(
    r"\b(?:cannot be delivered|could not be delivered|unable to deliver|"
    r"delivery failed|delivery attempt failed|incomplete address|"
    r"redelivery required)\b.{0,220}"
    r"\b(?:confirm|provide|submit|update)\s+(?:your\s+)?"
    r"(?:(?:home|mailing|shipping|delivery)\s+)?"
    r"(?:address|delivery details?|shipping details?|personal information|"
    r"personal details?|information|info)\b",
    re.DOTALL,
)


class DeterministicMessageEvidenceGenerator:
    def __init__(
        self, *, visible_text_engine: VisibleTextSignalEngine | None = None
    ) -> None:
        self._visible_text_engine = visible_text_engine or VisibleTextSignalEngine()

    def generate(
        self, technical_input: TechnicalMessageInput, url_batch: MessageUrlBatch
    ) -> MessageEvidenceSet:
        body = technical_input.body.casefold()
        suspicious: list[Evidence] = []
        protective: list[Evidence] = []
        actions: list[RequestedAction] = []
        rule_ids: set[str] = set()
        sensitive: set[str] = set()
        manipulation: set[str] = set()

        text_signals = self._visible_text_engine.analyze(
            VisibleTextInput(
                primary_text=technical_input.body,
                secondary_text=technical_input.subject or "",
            )
        )
        for match in text_signals.matches:
            rule = match.rule
            body_count = match.primary_count
            count = match.count
            rule_ids.add(rule.rule_id)
            if rule.sensitive:
                sensitive.add(rule.rule_id)
            if rule.manipulation:
                manipulation.add(rule.rule_id)
            source = (
                EvidenceSource.MESSAGE_ANALYSIS
                if body_count
                else EvidenceSource.USER_METADATA
            )
            evidence_id = f"message_{rule.rule_id}"
            suspicious.append(
                _evidence(
                    evidence_id=evidence_id,
                    category=EvidenceCategory.MESSAGE_CONTENT,
                    title=rule.title,
                    explanation=rule.explanation,
                    observed_value=_REQUEST_OBSERVED_VALUES.get(
                        rule.rule_id, f"{count} matching phrase(s)"
                    ),
                    importance=rule.importance,
                    source=source,
                    reliability=rule.reliability,
                    concept=rule.concept,
                )
            )
            if rule.action_type is not None and rule.action_summary is not None:
                actions.append(
                    RequestedAction(
                        action_id=f"action_{rule.rule_id}",
                        action_type=rule.action_type,
                        summary=rule.action_summary,
                        supporting_evidence_ids=[evidence_id],
                    )
                )

        strongest_url, url_counts = _url_risk_summary(url_batch)
        if strongest_url is RiskLevel.HIGH_RISK:
            suspicious.append(
                _url_finding(
                    "message_high_risk_url",
                    "A linked destination has a High Risk passive result",
                    "Strong technical URL evidence remains decisive even when other "
                    "message wording appears reassuring.",
                    url_counts[RiskLevel.HIGH_RISK],
                    EvidenceImportance.CRITICAL,
                )
            )
        elif strongest_url is RiskLevel.CAUTION:
            suspicious.append(
                _url_finding(
                    "message_caution_url",
                    "A linked destination requires caution",
                    "At least one analyzed link produced a Caution passive result.",
                    url_counts[RiskLevel.CAUTION],
                    EvidenceImportance.HIGH,
                )
            )

        claimed_rules, claim_from_metadata, unmapped_claim = _claimed_brands(
            technical_input, body, "impersonation" in rule_ids
        )
        domains = _registered_domains(url_batch)
        mismatch = False
        aligned = False
        for brand in claimed_rules:
            mismatch = mismatch or any(
                domain not in brand.official_registered_domains for domain in domains
            )
            aligned = aligned or any(
                domain in brand.official_registered_domains for domain in domains
            )
        if mismatch:
            suspicious.append(
                _evidence(
                    evidence_id="message_claimed_org_domain_mismatch",
                    category=EvidenceCategory.DOMAIN,
                    title="Claimed organization and linked domain do not align",
                    explanation=(
                        "A reviewed organization claim does not align with at least "
                        "one linked registered domain. This is supporting evidence, "
                        "not proof of impersonation."
                    ),
                    observed_value=(
                        "A linked registered domain is outside the reviewed mapping."
                    ),
                    importance=EvidenceImportance.HIGH,
                    source=(
                        EvidenceSource.USER_METADATA
                        if claim_from_metadata
                        else EvidenceSource.MESSAGE_ANALYSIS
                    ),
                    reliability=ConfidenceLevel.MODERATE,
                    concept=EducationalConcept.SUSPICIOUS_DOMAINS,
                )
            )
        if aligned:
            protective.append(
                _evidence(
                    evidence_id="message_claimed_org_domain_alignment",
                    category=EvidenceCategory.DOMAIN,
                    title="A linked domain aligns with the reviewed claim mapping",
                    explanation=(
                        "At least one linked registered domain aligns with the local "
                        "organization mapping. This does not prove who sent the "
                        "message or erase conflicting evidence."
                    ),
                    observed_value="One or more reviewed domain alignments observed.",
                    importance=EvidenceImportance.LOW,
                    source=(
                        EvidenceSource.USER_METADATA
                        if claim_from_metadata
                        else EvidenceSource.MESSAGE_ANALYSIS
                    ),
                    reliability=ConfidenceLevel.MODERATE,
                    concept=EducationalConcept.SUSPICIOUS_DOMAINS,
                )
            )

        if not sensitive:
            protective.append(
                _evidence(
                    evidence_id="message_no_sensitive_action_detected",
                    category=EvidenceCategory.REQUESTED_ACTION,
                    title="No sensitive action request was detected",
                    explanation=(
                        "The app did not detect a request for credentials, a code, "
                        "payment, personal data, a download, or weaker security. "
                        "This is only weak reassuring evidence."
                    ),
                    observed_value="0 sensitive-action rule matches",
                    importance=EvidenceImportance.INFORMATIONAL,
                    source=EvidenceSource.MESSAGE_ANALYSIS,
                    reliability=ConfidenceLevel.LOW,
                    concept=EducationalConcept.SAFE_VERIFICATION,
                )
            )
        if not manipulation:
            protective.append(
                _evidence(
                    evidence_id="message_no_manipulation_detected",
                    category=EvidenceCategory.SOCIAL_ENGINEERING,
                    title="No manipulation indicator was detected",
                    explanation=(
                        "The app did not detect urgency, threats, rewards, authority "
                        "pressure, or secrecy. Missing these phrases does not prove "
                        "the message is genuine."
                    ),
                    observed_value="0 manipulation-rule matches",
                    importance=EvidenceImportance.INFORMATIONAL,
                    source=EvidenceSource.MESSAGE_ANALYSIS,
                    reliability=ConfidenceLevel.LOW,
                    concept=EducationalConcept.URGENCY_AND_SOCIAL_ENGINEERING,
                )
            )
        if strongest_url is RiskLevel.LOW_RISK and url_counts[RiskLevel.LOW_RISK]:
            protective.append(
                _url_finding(
                    "message_low_risk_urls",
                    "Analyzed links produced Low Risk passive results",
                    "Low Risk passive URL results are reassuring observations, not "
                    "proof that the destinations or sender are safe.",
                    url_counts[RiskLevel.LOW_RISK],
                    EvidenceImportance.LOW,
                )
            )

        return MessageEvidenceSet(
            suspicious=tuple(suspicious),
            protective=tuple(protective),
            requested_actions=tuple(actions),
            rule_ids=frozenset(rule_ids),
            sensitive_rule_ids=frozenset(sensitive),
            manipulation_rule_ids=frozenset(manipulation),
            strongest_url_risk=strongest_url,
            claimed_brand_mismatch=mismatch,
            unmapped_claimed_organization=unmapped_claim,
        )


def _phrase_count(text: str, phrases: tuple[str, ...]) -> int:
    return sum(text.count(phrase) for phrase in phrases)


def _rule_count(text: str, rule: IndicatorRule) -> int:
    if rule.rule_id == "urgency":
        return _urgency_count(text, rule.phrases)
    if rule.rule_id == "delivery_problem":
        return _guarded_phrase_count(text, rule.phrases)
    if rule.rule_id == "delivery_information_request":
        return _delivery_information_request_count(text)
    targets = _REQUEST_TARGETS.get(rule.rule_id)
    if targets is None:
        return _phrase_count(text, rule.phrases)
    count = _request_count(text, targets)
    if rule.rule_id == "credential_request":
        count += _guarded_phrase_count(text, ("sign in to verify",))
    return count


def _urgency_count(text: str, phrases: tuple[str, ...]) -> int:
    # "Now" is pressure when attached to a request, not simply when mentioned.
    # Reuse the same quotation, educational-context, and warning safeguards as
    # sensitive-action extraction. No private matched text enters evidence.
    count = 0
    for segment in _candidate_segments(text):
        if _EDUCATIONAL_LANGUAGE.search(segment) or _WARNING_LANGUAGE.search(segment):
            continue
        phrase_count = _phrase_count(segment, phrases)
        action_now = re.search(
            r"\b(?:send|share|enter|provide|reply|pay|click|tap|open|update|"
            r"verify|confirm|sign in|log in|download|call)\b[^.!?\n]{0,100}\bnow\b",
            segment,
        )
        count += phrase_count or int(action_now is not None)
    return count


def _request_count(text: str, targets: tuple[re.Pattern[str], ...]) -> int:
    matches: set[tuple[int, int, int]] = set()
    for segment_index, segment in enumerate(_candidate_segments(text)):
        if _EDUCATIONAL_LANGUAGE.search(segment):
            continue
        for target in targets:
            for match in target.finditer(segment):
                if not _has_request_intent(segment, match.start(), match.end()):
                    continue
                matches.add((segment_index, match.start(), match.end()))
    return len(matches)


def _guarded_phrase_count(text: str, phrases: tuple[str, ...]) -> int:
    count = 0
    for segment in _candidate_segments(text):
        if _EDUCATIONAL_LANGUAGE.search(segment) or _WARNING_LANGUAGE.search(segment):
            continue
        count += _phrase_count(segment, phrases)
    return count


def _delivery_information_request_count(text: str) -> int:
    without_quotes = _QUOTED_CONTENT.sub(" ", text)
    without_forwarded_lines = "\n".join(
        line
        for line in without_quotes.splitlines()
        if not line.lstrip().startswith(">")
    )
    count = 0
    for match in _DELIVERY_INFORMATION_REQUEST.finditer(without_forwarded_lines):
        context = without_forwarded_lines[max(0, match.start() - 96) : match.end()]
        if _EDUCATIONAL_LANGUAGE.search(context) or _WARNING_LANGUAGE.search(context):
            continue
        count += 1
    return count


def _candidate_segments(text: str) -> tuple[str, ...]:
    without_quotes = _QUOTED_CONTENT.sub(" ", text)
    without_forwarded_lines = "\n".join(
        line
        for line in without_quotes.splitlines()
        if not line.lstrip().startswith(">")
    )
    return tuple(
        segment.strip()
        for segment in re.split(r"(?<=[.!?])|\n+", without_forwarded_lines)
        if segment.strip()
    )


def _has_request_intent(segment: str, start: int, end: int) -> bool:
    before = segment[max(0, start - 120) : start]
    after = segment[end : end + 48]
    warning = _WARNING_LANGUAGE.search(before[-72:])
    if warning is not None:
        return False
    return (
        _REQUEST_INTENT.search(before) is not None
        or _REQUEST_SUFFIX.search(after) is not None
    )


def _url_risk_summary(
    batch: MessageUrlBatch,
) -> tuple[RiskLevel | None, dict[RiskLevel, int]]:
    counts = dict.fromkeys(RiskLevel, 0)
    for item in batch.analyses:
        if item.analysis is not None and item.analysis.risk is not None:
            counts[item.analysis.risk.level] += 1
    strongest = next(
        (level for level in reversed(tuple(RiskLevel)) if counts[level]), None
    )
    return strongest, counts


def _registered_domains(batch: MessageUrlBatch) -> set[str]:
    domains: set[str] = set()
    for item in batch.analyses:
        if item.analysis is None:
            continue
        for evidence in item.analysis.protective_evidence:
            if (
                evidence.evidence_id == "registered_domain_identified"
                and evidence.observed_value is not None
            ):
                domains.add(evidence.observed_value.casefold())
    return domains


def _claimed_brands(
    technical_input: TechnicalMessageInput,
    body: str,
    body_has_identity_claim: bool,
) -> tuple[tuple[BrandRule, ...], bool, bool]:
    metadata_tokens = _word_tokens(technical_input.claimed_organization or "")
    from_metadata = tuple(
        rule
        for rule in BRAND_RULES
        if rule.brand_id in metadata_tokens
        or rule.display_name.casefold() in metadata_tokens
    )
    if from_metadata:
        return from_metadata, True, False
    if technical_input.claimed_organization:
        return (), True, True
    if not body_has_identity_claim:
        return (), False, False
    body_tokens = _word_tokens(body)
    return (
        tuple(
            rule
            for rule in BRAND_RULES
            if rule.brand_id in body_tokens
            or rule.display_name.casefold() in body_tokens
        ),
        False,
        False,
    )


def _word_tokens(value: str) -> set[str]:
    normalized = "".join(
        character if character.isalnum() else " " for character in value.casefold()
    )
    return set(normalized.split())


def _url_finding(
    evidence_id: str,
    title: str,
    explanation: str,
    count: int,
    importance: EvidenceImportance,
) -> Evidence:
    return _evidence(
        evidence_id=evidence_id,
        category=EvidenceCategory.URL_FINDING,
        title=title,
        explanation=explanation,
        observed_value=f"{count} analyzed URL result(s)",
        importance=importance,
        source=EvidenceSource.URL_SUB_ANALYSIS,
        reliability=ConfidenceLevel.MODERATE,
        concept=EducationalConcept.SUSPICIOUS_DOMAINS,
    )


def _evidence(
    *,
    evidence_id: str,
    category: EvidenceCategory,
    title: str,
    explanation: str,
    observed_value: str | None,
    importance: EvidenceImportance,
    source: EvidenceSource,
    reliability: ConfidenceLevel,
    concept: EducationalConcept,
) -> Evidence:
    return Evidence(
        evidence_id=evidence_id,
        category=category,
        title=title,
        explanation=explanation,
        observed_value=observed_value,
        importance=importance,
        source=source,
        reliability=reliability,
        user_provided=source is EvidenceSource.USER_METADATA,
        educational_concept=concept,
    )

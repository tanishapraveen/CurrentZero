"""Versioned educational concept and Learn catalog with fail-fast validation."""

from __future__ import annotations

import re
from typing import Annotated, Literal, Self

from pydantic import ConfigDict, Field, StringConstraints, model_validator

from security_analyzer_v1.education.schemas import (
    EDUCATION_CATALOG_VERSION,
    LearnPracticeItem,
    LearnTopicDetail,
    LearnTopicSummary,
)
from security_analyzer_v1.schemas import (
    EducationalConcept,
    EvidenceCategory,
    StrictModel,
)

CatalogIdentifier = Annotated[
    str, StringConstraints(pattern=r"^[a-z0-9_]+$", max_length=64)
]
CatalogText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2_000)
]

REQUIRED_TOPIC_IDS = frozenset(
    {
        "understanding_url_structure",
        "registered_domains_and_subdomains",
        "qr_code_risks",
        "urgency_and_social_engineering",
        "credential_and_code_requests",
        "safe_independent_verification",
    }
)
UNSAFE_LINK_PATTERN = re.compile(r"(?i)(?:https?://|www\.|\]\s*\()")
DOMAIN_PATTERN = re.compile(r"(?i)\b(?:[a-z0-9-]+\.)+[a-z]{2,63}\b")
SAFE_EXAMPLE_DOMAINS = ("example.com", "example.org", "example.net")


class FrozenCatalogModel(StrictModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class CatalogAnswerOption(FrozenCatalogModel):
    answer_id: CatalogIdentifier
    text: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=280)
    ]


class CatalogKnowledgeCheckTemplate(FrozenCatalogModel):
    question: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)
    ]
    options: tuple[CatalogAnswerOption, ...] = Field(min_length=3, max_length=4)
    correct_answer_id: CatalogIdentifier
    answer_explanation: CatalogText

    @model_validator(mode="after")
    def validate_options(self) -> Self:
        answer_ids = [option.answer_id for option in self.options]
        normalized_text = [option.text.casefold() for option in self.options]
        if len(answer_ids) != len(set(answer_ids)):
            raise ValueError("catalog answer IDs must be unique")
        if len(normalized_text) != len(set(normalized_text)):
            raise ValueError("catalog answer text must be unique")
        if self.correct_answer_id not in answer_ids:
            raise ValueError("catalog correct answer must reference an option")
        return self


class ConceptDefinition(FrozenCatalogModel):
    concept_id: EducationalConcept
    title: CatalogText
    plain_language_explanation: CatalogText
    why_it_matters: CatalogText
    pattern: CatalogText
    safe_action: CatalogText
    remember: CatalogText
    eligible_evidence_categories: tuple[EvidenceCategory, ...] = Field(min_length=1)
    knowledge_check: CatalogKnowledgeCheckTemplate
    learn_topic_id: CatalogIdentifier
    priority: int = Field(ge=1, le=100)
    catalog_version: Literal["education-catalog-1.2.0"] = "education-catalog-1.2.0"


class LearnTopicDefinition(FrozenCatalogModel):
    topic_id: CatalogIdentifier
    title: CatalogText
    summary: CatalogText
    explanation: CatalogText
    example: CatalogText
    warning_signs: tuple[CatalogText, ...] = Field(min_length=1, max_length=6)
    safer_action: CatalogText
    concept_ids: tuple[EducationalConcept, ...] = Field(min_length=1)
    practice: LearnPracticeItem | None = None
    catalog_version: Literal["education-catalog-1.2.0"] = "education-catalog-1.2.0"

    def to_summary(self) -> LearnTopicSummary:
        return LearnTopicSummary(
            topic_id=self.topic_id,
            title=self.title,
            summary=self.summary,
        )

    def to_detail(self) -> LearnTopicDetail:
        return LearnTopicDetail(
            topic_id=self.topic_id,
            title=self.title,
            summary=self.summary,
            explanation=self.explanation,
            example=self.example,
            warning_signs=list(self.warning_signs),
            safer_action=self.safer_action,
            concept_ids=[concept.value for concept in self.concept_ids],
            practice=self.practice,
        )


class EducationCatalog(FrozenCatalogModel):
    catalog_version: Literal["education-catalog-1.2.0"]
    concepts: tuple[ConceptDefinition, ...] = Field(min_length=1)
    topics: tuple[LearnTopicDefinition, ...] = Field(min_length=6)

    @model_validator(mode="after")
    def validate_relationships_and_safety(self) -> Self:
        concept_ids = [concept.concept_id for concept in self.concepts]
        topic_ids = [topic.topic_id for topic in self.topics]
        if len(concept_ids) != len(set(concept_ids)):
            raise ValueError("catalog concept IDs must be unique")
        if len(topic_ids) != len(set(topic_ids)):
            raise ValueError("catalog topic IDs must be unique")
        if set(topic_ids) != REQUIRED_TOPIC_IDS:
            raise ValueError("catalog must contain exactly the required V1 topics")
        if set(concept_ids) != set(EducationalConcept):
            raise ValueError("catalog must define every supported concept exactly once")

        concept_set = set(concept_ids)
        topic_set = set(topic_ids)
        referenced_concepts: set[EducationalConcept] = set()
        for topic in self.topics:
            if len(topic.concept_ids) != len(set(topic.concept_ids)):
                raise ValueError("topic concept references must be unique")
            if not set(topic.concept_ids).issubset(concept_set):
                raise ValueError("topic references a missing concept")
            referenced_concepts.update(topic.concept_ids)
        if referenced_concepts != concept_set:
            raise ValueError("catalog contains an orphaned concept")
        for concept in self.concepts:
            if concept.learn_topic_id not in topic_set:
                raise ValueError("concept references a missing Learn topic")
            matching_topic = next(
                topic
                for topic in self.topics
                if topic.topic_id == concept.learn_topic_id
            )
            if concept.concept_id not in matching_topic.concept_ids:
                raise ValueError("concept and Learn topic references disagree")

        for text in _catalog_text_values(self):
            if UNSAFE_LINK_PATTERN.search(text):
                raise ValueError(
                    "catalog text cannot contain clickable or external links"
                )
            for domain_match in DOMAIN_PATTERN.finditer(text):
                domain = domain_match.group(0).lower()
                if not any(
                    domain == safe_domain or domain.endswith(f".{safe_domain}")
                    for safe_domain in SAFE_EXAMPLE_DOMAINS
                ) and not domain.endswith(".invalid"):
                    raise ValueError(
                        "catalog examples must use safe documentation domains"
                    )
        return self

    def concept(self, concept_id: EducationalConcept) -> ConceptDefinition:
        return next(item for item in self.concepts if item.concept_id is concept_id)

    def topic(self, topic_id: str) -> LearnTopicDefinition | None:
        return next((item for item in self.topics if item.topic_id == topic_id), None)


def _catalog_text_values(catalog: EducationCatalog) -> tuple[str, ...]:
    values: list[str] = []

    def collect(value: object) -> None:
        if isinstance(value, str):
            values.append(value)
        elif isinstance(value, dict):
            for nested in value.values():
                collect(nested)
        elif isinstance(value, (list, tuple)):
            for nested in value:
                collect(nested)

    collect(catalog.model_dump(mode="python"))
    return tuple(values)


def _option(answer_id: str, text: str) -> dict[str, str]:
    return {"answer_id": answer_id, "text": text}


DEFAULT_CATALOG_DATA: dict[str, object] = {
    "catalog_version": EDUCATION_CATALOG_VERSION,
    "concepts": [
        {
            "concept_id": "url_structure",
            "title": "Read a web address in sections",
            "plain_language_explanation": (
                "A web address has a scheme, host, path, and sometimes a query. "
                "The host tells you which destination receives the request."
            ),
            "why_it_matters": (
                "Extra words elsewhere in the address can distract from the real "
                "host or hide an unexpected request."
            ),
            "pattern": (
                "Misleading links often place reassuring words in the path, query, "
                "or subdomain where they do not identify the destination owner."
            ),
            "safe_action": (
                "Pause before opening a link and identify the host and registered "
                "domain first."
            ),
            "remember": (
                "The host identifies the destination; familiar words elsewhere do "
                "not prove who controls it."
            ),
            "eligible_evidence_categories": ["url_structure", "domain"],
            "knowledge_check": {
                "question": (
                    "Which part of a web address identifies the destination host?"
                ),
                "options": [
                    _option("host", "The host"),
                    _option("page_color", "The page color"),
                    _option("message_logo", "The message logo"),
                ],
                "correct_answer_id": "host",
                "answer_explanation": (
                    "The host identifies the destination. Page design and logos do "
                    "not establish who controls it."
                ),
            },
            "learn_topic_id": "understanding_url_structure",
            "priority": 20,
            "catalog_version": EDUCATION_CATALOG_VERSION,
        },
        {
            "concept_id": "suspicious_domains",
            "title": "Find the registered domain",
            "plain_language_explanation": (
                "The registered domain is the core name controlled by an owner. "
                "Words before it are subdomains and can imitate a familiar brand."
            ),
            "why_it_matters": (
                "A convincing brand word in a subdomain does not prove that the "
                "brand controls the registered domain."
            ),
            "pattern": (
                "Imitation domains can combine familiar names with extra words or "
                "place a brand name before an unrelated registered domain."
            ),
            "safe_action": (
                "Verify the registered domain, or use an official app or saved "
                "bookmark instead of the supplied link."
            ),
            "remember": (
                "Read the registered domain before trusting a familiar-looking name."
            ),
            "eligible_evidence_categories": ["domain", "url_finding"],
            "knowledge_check": {
                "question": "In login.example.com, which name should you verify?",
                "options": [
                    _option("example_domain", "example.com"),
                    _option("login_word", "login"),
                    _option("entire_message", "The sender's full message"),
                ],
                "correct_answer_id": "example_domain",
                "answer_explanation": (
                    "example.com is the registered domain in this safe example. "
                    "The word login is only a subdomain."
                ),
            },
            "learn_topic_id": "registered_domains_and_subdomains",
            "priority": 10,
            "catalog_version": EDUCATION_CATALOG_VERSION,
        },
        {
            "concept_id": "qr_code_risks",
            "title": "A QR code can hide its destination",
            "plain_language_explanation": (
                "A QR image stores text or an action that is difficult to inspect "
                "before scanning."
            ),
            "why_it_matters": (
                "The image can conceal an unexpected destination or request even "
                "when the sticker or sign looks familiar."
            ),
            "pattern": (
                "A replaced sticker or unexpected QR image can borrow trust from its "
                "surroundings while encoding different content."
            ),
            "safe_action": (
                "Review the decoded content first. Check the source using contact "
                "information you already trust."
            ),
            "remember": (
                "The appearance or location of a QR code does not verify its encoded "
                "destination."
            ),
            "eligible_evidence_categories": ["qr_content"],
            "knowledge_check": {
                "question": "Why should you review decoded QR content before acting?",
                "options": [
                    _option("hidden_content", "The image can hide a destination"),
                    _option("camera_damage", "Scanning damages the camera"),
                    _option("color_proof", "A familiar color proves ownership"),
                ],
                "correct_answer_id": "hidden_content",
                "answer_explanation": (
                    "QR images can hide destinations or actions, so inspect the "
                    "decoded type and verify the source first."
                ),
            },
            "learn_topic_id": "qr_code_risks",
            "priority": 5,
            "catalog_version": EDUCATION_CATALOG_VERSION,
        },
        {
            "concept_id": "urgency_and_social_engineering",
            "title": "Urgency can reduce careful checking",
            "plain_language_explanation": (
                "Artificial deadlines, threats, or rewards can pressure someone to "
                "act before verifying a request."
            ),
            "why_it_matters": (
                "Pressure is not proof of phishing, but it can make a risky request "
                "harder to evaluate calmly."
            ),
            "pattern": (
                "Social-engineering messages may use urgency, threats, secrecy, or "
                "rewards to shorten the time available for careful verification."
            ),
            "safe_action": (
                "Pause. Contact the person or organization using a number, app, or "
                "website you already trust."
            ),
            "remember": (
                "A real deadline still gives you time to check a sensitive request "
                "another way."
            ),
            "eligible_evidence_categories": [
                "social_engineering",
                "message_content",
            ],
            "knowledge_check": {
                "question": "What is a safer response to an unexpected urgent request?",
                "options": [
                    _option("pause_verify", "Pause and check another way"),
                    _option("act_fast", "Act immediately to meet the deadline"),
                    _option("forward_request", "Forward it to more people"),
                ],
                "correct_answer_id": "pause_verify",
                "answer_explanation": (
                    "Pausing and using a separate trusted contact method reduces "
                    "the effect of artificial pressure."
                ),
            },
            "learn_topic_id": "urgency_and_social_engineering",
            "priority": 8,
            "catalog_version": EDUCATION_CATALOG_VERSION,
        },
        {
            "concept_id": "credential_requests",
            "title": "Protect credentials and verification codes",
            "plain_language_explanation": (
                "Passwords and one-time codes can grant access. Payment details and "
                "personal information can also enable fraud."
            ),
            "why_it_matters": (
                "A person who receives these values may be able to enter an account "
                "or complete a transaction."
            ),
            "pattern": (
                "Attackers may begin with a small personal request, then ask for "
                "credentials, codes, identity details, or payment information."
            ),
            "safe_action": (
                "Do not send passwords or codes. Open an official app or contact the "
                "organization using information you already trust."
            ),
            "remember": (
                "Pause before sharing personal information, even when a link shows "
                "fewer warning signs."
            ),
            "eligible_evidence_categories": [
                "requested_action",
                "message_content",
            ],
            "knowledge_check": {
                "question": (
                    "What should you do with an unexpected verification-code request?"
                ),
                "options": [
                    _option("do_not_share", "Do not share the code"),
                    _option("reply_code", "Reply with the code"),
                    _option("post_code", "Post the code publicly"),
                ],
                "correct_answer_id": "do_not_share",
                "answer_explanation": (
                    "A verification code can authorize access. Keep it private and "
                    "verify the request through an official channel."
                ),
            },
            "learn_topic_id": "credential_and_code_requests",
            "priority": 6,
            "catalog_version": EDUCATION_CATALOG_VERSION,
        },
        {
            "concept_id": "safe_verification",
            "title": "Check the request another way",
            "plain_language_explanation": (
                "Use contact information you already trust. Do not rely on details "
                "from the questionable request."
            ),
            "why_it_matters": (
                "A suspicious message can control its links, phone numbers, and reply "
                "instructions."
            ),
            "pattern": (
                "A questionable request may try to keep every verification step "
                "inside channels and contact details it supplied."
            ),
            "safe_action": (
                "Use a saved bookmark, official app, statement, or known phone number "
                "to check the request."
            ),
            "remember": (
                "Start with contact information you chose, not information in the "
                "questionable request."
            ),
            "eligible_evidence_categories": [
                "requested_action",
                "message_content",
                "url_structure",
                "domain",
                "user_context",
            ],
            "knowledge_check": {
                "question": "Which method is safer for checking the request?",
                "options": [
                    _option("known_method", "Use a known official contact method"),
                    _option("message_reply", "Reply using the supplied details"),
                    _option("message_link", "Open the supplied link"),
                ],
                "correct_answer_id": "known_method",
                "answer_explanation": (
                    "A known official contact method does not depend on information "
                    "controlled by the questionable request."
                ),
            },
            "learn_topic_id": "safe_independent_verification",
            "priority": 30,
            "catalog_version": EDUCATION_CATALOG_VERSION,
        },
        {
            "concept_id": "development_limitations",
            "title": "Unavailable checks affect certainty",
            "plain_language_explanation": (
                "A result can describe observed risk while still lacking network, "
                "sender, reputation, or other checks."
            ),
            "why_it_matters": (
                "Risk and confidence answer different questions. Missing checks can "
                "limit confidence without erasing observed warning signs."
            ),
            "pattern": (
                "Passive analysis can identify visible patterns without contacting "
                "the sender or destination, so some facts necessarily remain unknown."
            ),
            "safe_action": (
                "Read the checks that did not run. Check the request another way "
                "before taking a sensitive action."
            ),
            "remember": (
                "An unavailable check is uncertainty to manage, not evidence of safety."
            ),
            "eligible_evidence_categories": ["development_fixture"],
            "knowledge_check": {
                "question": "What do unavailable checks tell you?",
                "options": [
                    _option("limits", "They describe limits on the analysis"),
                    _option("safe_proof", "They prove the destination is safe"),
                    _option("risk_erased", "They erase observed warning signs"),
                ],
                "correct_answer_id": "limits",
                "answer_explanation": (
                    "Unavailable checks describe what remains unknown. They neither "
                    "prove safety nor erase evidence that was observed."
                ),
            },
            "learn_topic_id": "safe_independent_verification",
            "priority": 40,
            "catalog_version": EDUCATION_CATALOG_VERSION,
        },
    ],
    "topics": [
        {
            "topic_id": "understanding_url_structure",
            "title": "Understanding URL structure",
            "summary": "Learn which parts of a web address identify the destination.",
            "explanation": (
                "Read a web address from the scheme to the host, then the path and "
                "query. The host is the destination name; paths and queries describe "
                "what is requested there."
            ),
            "example": (
                "In portal.example.com/account, portal is a subdomain, example.com "
                "is the registered domain, and account is the path."
            ),
            "warning_signs": [
                "An at sign that makes one name look like the destination",
                "Very long paths or many encoded characters",
                "An unexpected IP address instead of a familiar domain",
            ],
            "safer_action": "Identify the host and registered domain before acting.",
            "concept_ids": ["url_structure"],
            "practice": {
                "prompt": "Which part is the host in portal.example.com/account?",
                "options": [
                    _option("portal_host", "portal.example.com"),
                    _option("account_path", "account"),
                    _option("visual_style", "The visual style"),
                ],
                "correct_answer_id": "portal_host",
                "explanation": "portal.example.com is the host in this safe example.",
            },
            "catalog_version": EDUCATION_CATALOG_VERSION,
        },
        {
            "topic_id": "registered_domains_and_subdomains",
            "title": "Registered domains and misleading subdomains",
            "summary": (
                "Separate the core registered domain from words placed before it."
            ),
            "explanation": (
                "A site owner controls a registered domain and can create subdomains "
                "before it. A familiar word in that earlier position is not ownership "
                "proof."
            ),
            "example": (
                "In bank.security.example.org, example.org is the registered domain; "
                "bank and security are subdomains."
            ),
            "warning_signs": [
                "A brand name appears only before an unrelated registered domain",
                "Many subdomain levels make the core domain hard to spot",
                "A shortened link hides the destination domain",
            ],
            "safer_action": (
                "Use a known official app or bookmark when the domain is unclear."
            ),
            "concept_ids": ["suspicious_domains"],
            "practice": None,
            "catalog_version": EDUCATION_CATALOG_VERSION,
        },
        {
            "topic_id": "qr_code_risks",
            "title": "QR-code risks",
            "summary": "Understand why an image can hide a destination or action.",
            "explanation": (
                "A QR code stores text or an action in an image. Its surrounding sign "
                "or sticker does not prove who created the encoded content."
            ),
            "example": (
                "A synthetic event poster may encode tickets.example.com, plain text, "
                "or another action; inspect the decoded type first."
            ),
            "warning_signs": [
                "A sticker appears to cover another QR code",
                "The source is unexpected or cannot be verified",
                "The decoded content requests credentials, payment, or codes",
            ],
            "safer_action": (
                "Review decoded content and verify the source before acting."
            ),
            "concept_ids": ["qr_code_risks"],
            "practice": None,
            "catalog_version": EDUCATION_CATALOG_VERSION,
        },
        {
            "topic_id": "urgency_and_social_engineering",
            "title": "Urgency and social engineering",
            "summary": "Notice pressure that encourages action before verification.",
            "explanation": (
                "Urgency, threats, rewards, authority claims, and secrecy can "
                "influence "
                "decisions. Wording alone does not prove phishing, so consider it with "
                "the requested action and technical evidence."
            ),
            "example": (
                "A synthetic message says an account closes today unless the reader "
                "acts immediately. The safer response is to pause and verify."
            ),
            "warning_signs": [
                "A deadline leaves little time to think",
                "A threat or reward is tied to immediate action",
                "The sender discourages checking through an official source",
            ],
            "safer_action": ("Pause. Use a number, app, or website you already trust."),
            "concept_ids": ["urgency_and_social_engineering"],
            "practice": None,
            "catalog_version": EDUCATION_CATALOG_VERSION,
        },
        {
            "topic_id": "credential_and_code_requests",
            "title": "Credential and verification-code requests",
            "summary": "Protect information that can grant access or authorize action.",
            "explanation": (
                "Passwords, one-time codes, payment details, and personal information "
                "can enable account access or fraud. Treat unexpected requests for "
                "these values cautiously."
            ),
            "example": (
                "A synthetic support message asks for code 000000. A legitimate code "
                "should remain private and be entered only in a verified official flow."
            ),
            "warning_signs": [
                "A message asks you to send a password or one-time code",
                "Payment or gift cards are requested unexpectedly",
                "The request combines sensitive data with pressure or secrecy",
            ],
            "safer_action": (
                "Do not share the value; open a known official app instead."
            ),
            "concept_ids": ["credential_requests"],
            "practice": None,
            "catalog_version": EDUCATION_CATALOG_VERSION,
        },
        {
            "topic_id": "safe_independent_verification",
            "title": "Safe ways to check a request",
            "summary": (
                "Check a request without relying on contact details it supplied."
            ),
            "explanation": (
                "Use a source you already trust, such as a saved bookmark, official "
                "app, statement, or known phone number. Also review what the app could "
                "not check."
            ),
            "example": (
                "For a synthetic billing notice, open the provider's known app rather "
                "than using a link or phone number included in the notice."
            ),
            "warning_signs": [
                "Every verification path comes from the same questionable message",
                "The sender discourages using an official channel",
                "Important technical or sender checks were unavailable",
            ],
            "safer_action": "Use a number, app, or website you already trust.",
            "concept_ids": ["safe_verification", "development_limitations"],
            "practice": {
                "prompt": "Which option checks the request another way?",
                "options": [
                    _option("saved_app", "Open a known official app"),
                    _option("supplied_link", "Open the supplied link"),
                    _option("supplied_number", "Call the supplied phone number"),
                ],
                "correct_answer_id": "saved_app",
                "explanation": (
                    "A known official app does not depend on supplied details."
                ),
            },
            "catalog_version": EDUCATION_CATALOG_VERSION,
        },
    ],
}


def load_catalog(payload: object = DEFAULT_CATALOG_DATA) -> EducationCatalog:
    """Validate catalog data through the same fail-fast startup boundary."""

    return EducationCatalog.model_validate(payload)

"""Strict public and internal contracts for deterministic Investigator 2.0."""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated, Literal, Self

from pydantic import Field, StringConstraints, model_validator

from security_analyzer_v1.education.schemas import Identifier
from security_analyzer_v1.schemas import (
    ConfidenceLevel,
    EducationalConcept,
    RiskLevel,
    StrictModel,
)

INVESTIGATOR_CAPABILITY_VERSION = "investigator-capabilities-2.0.0"
INVESTIGATOR_RESPONSE_SCHEMA_VERSION = "investigator-response-2.0.0"
INVESTIGATOR_PLAN_SCHEMA_VERSION = "investigator-response-plan-2.0.0"
INVESTIGATOR_GENERATOR_VERSION = "deterministic-investigator-v2-1.0.0"
INVESTIGATOR_VALIDATOR_VERSION = "investigator-grounding-validator-2.0.0"
MAX_CUSTOM_QUESTION_CHARACTERS = 500
MAX_INVESTIGATOR_RESPONSE_BYTES = 65_536

QuestionText = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=MAX_CUSTOM_QUESTION_CHARACTERS,
    ),
]
AnswerText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=8_000),
]
LabelText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=280),
]


class InvestigatorIntentV2(StrEnum):
    WHY_FLAGGED = "why_flagged"
    MOST_IMPORTANT_CLUE = "most_important_clue"
    WHAT_ATTACKER_WANTS = "what_attacker_wants"
    WHAT_COULD_HAPPEN = "what_could_happen"
    WHAT_SHOULD_I_DO = "what_should_i_do"
    HOW_TO_VERIFY_SAFELY = "how_to_verify_safely"
    WHY_THIS_RISK_LEVEL = "why_this_risk_level"
    WHY_THIS_CONFIDENCE = "why_this_confidence"
    EXPLAIN_EVIDENCE = "explain_evidence"
    EXPLAIN_SIMPLY = "explain_simply"
    TECHNICAL_EXPLANATION = "technical_explanation"
    HOW_TO_SPOT_NEXT_TIME = "how_to_spot_next_time"
    WHAT_WAS_NOT_CHECKED = "what_was_not_checked"
    WHAT_IF_I_ALREADY_INTERACTED = "what_if_i_already_interacted"
    CUSTOM_ANALYSIS_QUESTION = "custom_analysis_question"


class ExplanationDepthV2(StrEnum):
    SIMPLE = "simple"
    DETAILED = "detailed"
    TECHNICAL = "technical"


class InvestigatorResponseModeV2(StrEnum):
    DETERMINISTIC_ONLY = "deterministic_only"


class InvestigatorGroundingStatusV2(StrEnum):
    PASSED = "passed"
    STATIC_FALLBACK = "static_fallback"


class InvestigatorBoundaryReasonV2(StrEnum):
    QUESTION_OUT_OF_SCOPE = "question_out_of_scope"
    INTENT_NOT_APPLICABLE = "intent_not_applicable"


class ResponseConditionalityV2(StrEnum):
    FACTUAL = "factual"
    CONDITIONAL = "conditional"


class ResponseSectionIdV2(StrEnum):
    ANSWER = "answer"
    WHY_IT_MATTERS = "why_it_matters"
    EVIDENCE = "evidence"
    SAFE_ACTION = "safe_action"
    UNCERTAINTY = "uncertainty"
    LEARNING = "learning"


class SafeActionIdV2(StrEnum):
    STOP_INTERACTION = "stop_interaction"
    VERIFY_OFFICIAL_CHANNEL = "verify_official_channel"
    NAVIGATE_OFFICIALLY = "navigate_officially"
    CONTACT_TRUSTED_SOURCE = "contact_trusted_source"
    SECURE_CREDENTIALS = "secure_credentials"
    PROTECT_PAYMENT_ACCOUNT = "protect_payment_account"
    REPORT_AND_REMOVE = "report_and_remove"
    ASK_TRUSTED_SUPPORT = "ask_trusted_support"


class AttackPatternIdV2(StrEnum):
    STRUCTURAL_DESTINATION_DECEPTION = "structural_destination_deception"
    CREDENTIAL_OR_CODE_CAPTURE = "credential_or_code_capture"
    PAYMENT_DIVERSION = "payment_diversion"
    PERSONAL_INFORMATION_COLLECTION = "personal_information_collection"
    PRESSURED_LINK_INTERACTION = "pressured_link_interaction"


class LimitationIdV2(StrEnum):
    PASSIVE_ONLY = "passive_only"
    SENDER_NOT_VERIFIED = "sender_not_verified"
    DESTINATION_NOT_OPENED = "destination_not_opened"
    WORDING_NOT_PROOF = "wording_not_proof"
    OCR_LIMITED = "ocr_limited"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"
    HISTORICAL_CONTEXT_LIMITED = "historical_context_limited"
    LOW_RISK_NOT_SAFE = "low_risk_not_safe"


class InvestigatorFollowUpV2(StrictModel):
    follow_up_id: Identifier
    intent: InvestigatorIntentV2
    label: LabelText
    evidence_id: Identifier | None = None


class InvestigatorDepthOptionV2(StrictModel):
    depth: ExplanationDepthV2
    label: LabelText
    description: LabelText


class InvestigatorEvidenceReferenceV2(StrictModel):
    evidence_id: Identifier
    label: LabelText


class InvestigatorSafeActionV2(StrictModel):
    action_id: SafeActionIdV2
    title: LabelText
    explanation: AnswerText


class InvestigatorConceptReferenceV2(StrictModel):
    concept_id: EducationalConcept
    title: LabelText
    learn_topic_id: Identifier


class InvestigatorLimitationV2(StrictModel):
    limitation_id: LimitationIdV2
    explanation: AnswerText


class InvestigatorGroundingMetadataV2(StrictModel):
    status: InvestigatorGroundingStatusV2
    used_evidence_ids: list[Identifier] = Field(max_length=20)
    used_concept_ids: list[EducationalConcept] = Field(max_length=10)
    safe_action_ids: list[SafeActionIdV2] = Field(max_length=10)
    limitation_ids: list[LimitationIdV2] = Field(max_length=10)


class InvestigatorAnswerV2(StrictModel):
    intent: InvestigatorIntentV2
    depth: ExplanationDepthV2
    answer: AnswerText
    why_this_matters: AnswerText | None = None
    evidence_references: list[InvestigatorEvidenceReferenceV2] = Field(max_length=10)
    safe_actions: list[InvestigatorSafeActionV2] = Field(max_length=5)
    educational_concepts: list[InvestigatorConceptReferenceV2] = Field(max_length=5)
    limitations: list[InvestigatorLimitationV2] = Field(max_length=8)


class InvestigatorSessionResponseV2(StrictModel):
    schema_version: Literal["investigator-response-2.0.0"] = (
        "investigator-response-2.0.0"
    )
    capability_version: Literal["investigator-capabilities-2.0.0"] = (
        "investigator-capabilities-2.0.0"
    )
    response_mode: Literal[InvestigatorResponseModeV2.DETERMINISTIC_ONLY] = (
        InvestigatorResponseModeV2.DETERMINISTIC_ONLY
    )
    deterministic_overview: InvestigatorAnswerV2
    supported_follow_ups: list[InvestigatorFollowUpV2] = Field(
        min_length=3, max_length=5
    )
    depth_options: list[InvestigatorDepthOptionV2] = Field(min_length=3, max_length=3)
    custom_question_max_characters: Literal[500] = 500
    generator_version: Literal["deterministic-investigator-v2-1.0.0"] = (
        "deterministic-investigator-v2-1.0.0"
    )


class InvestigatorRespondRequestV2(StrictModel):
    question_intent: InvestigatorIntentV2
    custom_question: QuestionText | None = Field(default=None, repr=False)
    evidence_id: Identifier | None = None
    depth: ExplanationDepthV2 = ExplanationDepthV2.SIMPLE

    @model_validator(mode="after")
    def validate_conditional_fields(self) -> Self:
        custom = self.question_intent is InvestigatorIntentV2.CUSTOM_ANALYSIS_QUESTION
        if custom != (self.custom_question is not None):
            raise ValueError(
                "custom_question is required only for custom analysis questions"
            )
        evidence = self.question_intent is InvestigatorIntentV2.EXPLAIN_EVIDENCE
        if evidence != (self.evidence_id is not None):
            raise ValueError("evidence_id is required only when explaining evidence")
        return self


class InvestigatorAnswerResponseV2(StrictModel):
    schema_version: Literal["investigator-response-2.0.0"] = (
        "investigator-response-2.0.0"
    )
    response_mode: Literal[InvestigatorResponseModeV2.DETERMINISTIC_ONLY] = (
        InvestigatorResponseModeV2.DETERMINISTIC_ONLY
    )
    answer: InvestigatorAnswerV2
    grounding: InvestigatorGroundingMetadataV2
    suggested_follow_ups: list[InvestigatorFollowUpV2] = Field(
        min_length=3, max_length=5
    )
    boundary_reason: InvestigatorBoundaryReasonV2 | None = None
    fallback_used: bool = False
    generator_version: Literal["deterministic-investigator-v2-1.0.0"] = (
        "deterministic-investigator-v2-1.0.0"
    )


class InvestigatorResponsePlanV2(StrictModel):
    """Typed claims are validated before reviewed prose is rendered."""

    schema_version: Literal["investigator-response-plan-2.0.0"] = (
        "investigator-response-plan-2.0.0"
    )
    intent: InvestigatorIntentV2
    risk: RiskLevel | None
    confidence: ConfidenceLevel | None
    allowed_claim_ids: list[Identifier] = Field(min_length=1, max_length=20)
    evidence_ids: list[Identifier] = Field(max_length=20)
    attack_pattern_ids: list[AttackPatternIdV2] = Field(max_length=5)
    concept_ids: list[EducationalConcept] = Field(max_length=10)
    safe_action_ids: list[SafeActionIdV2] = Field(max_length=8)
    limitation_ids: list[LimitationIdV2] = Field(max_length=8)
    conditionality: ResponseConditionalityV2
    depth: ExplanationDepthV2
    response_section_ids: list[ResponseSectionIdV2] = Field(min_length=1, max_length=6)
    boundary_reason: InvestigatorBoundaryReasonV2 | None = None

    @model_validator(mode="after")
    def validate_unique_references(self) -> Self:
        collections = (
            self.allowed_claim_ids,
            self.evidence_ids,
            self.attack_pattern_ids,
            self.concept_ids,
            self.safe_action_ids,
            self.limitation_ids,
            self.response_section_ids,
        )
        if any(len(values) != len(set(values)) for values in collections):
            raise ValueError("response-plan references must be unique")
        conditional_intents = {
            InvestigatorIntentV2.WHAT_ATTACKER_WANTS,
            InvestigatorIntentV2.WHAT_COULD_HAPPEN,
            InvestigatorIntentV2.WHAT_IF_I_ALREADY_INTERACTED,
        }
        if self.intent in conditional_intents and (
            self.conditionality is not ResponseConditionalityV2.CONDITIONAL
        ):
            raise ValueError("attacker and consequence plans must be conditional")
        if self.boundary_reason is not None and self.allowed_claim_ids != [
            "question_boundary"
        ]:
            raise ValueError("boundary plans may contain only the boundary claim")
        return self


class InvestigatorGroundingTraceV2(StrictModel):
    intent: InvestigatorIntentV2
    evidence_ids: list[Identifier] = Field(max_length=20)
    concept_ids: list[EducationalConcept] = Field(max_length=10)
    safe_action_ids: list[SafeActionIdV2] = Field(max_length=8)
    limitation_ids: list[LimitationIdV2] = Field(max_length=8)
    attack_pattern_ids: list[AttackPatternIdV2] = Field(max_length=5)
    response_mode: InvestigatorResponseModeV2
    depth: ExplanationDepthV2
    generator_version: Literal["deterministic-investigator-v2-1.0.0"] = (
        "deterministic-investigator-v2-1.0.0"
    )
    validator_version: Literal["investigator-grounding-validator-2.0.0"] = (
        "investigator-grounding-validator-2.0.0"
    )

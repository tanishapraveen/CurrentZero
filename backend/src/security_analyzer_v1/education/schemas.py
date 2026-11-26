"""Versioned public contracts for the Sprint 4 educational layer."""

from enum import StrEnum
from typing import Annotated, Literal, Self
from uuid import UUID

from pydantic import Field, StringConstraints, model_validator

from security_analyzer_v1.schemas import (
    ConfidenceLevel,
    EducationalConcept,
    InputType,
    RecommendedAction,
    RiskLevel,
    StrictModel,
)

EDUCATION_SCHEMA_VERSION = "1.1.0"
EDUCATION_CATALOG_VERSION = "education-catalog-1.2.0"

Identifier = Annotated[str, StringConstraints(pattern=r"^[a-z0-9_]+$", max_length=64)]
ShortText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2_000)
]


class InvestigatorProviderMode(StrEnum):
    DETERMINISTIC = "deterministic"
    EXTERNAL = "external"


class GroundingStatus(StrEnum):
    NOT_REQUIRED = "not_required"
    PASSED = "passed"
    FALLBACK = "fallback"


class FallbackReason(StrEnum):
    PROVIDER_DISABLED = "provider_disabled"
    PROVIDER_TIMEOUT = "provider_timeout"
    PROVIDER_UNAVAILABLE = "provider_unavailable"
    PROVIDER_EXCEPTION = "provider_exception"
    MALFORMED_OUTPUT = "malformed_output"
    GROUNDING_FAILED = "grounding_failed"
    UNSAFE_OUTPUT = "unsafe_output"


class InvestigatorSectionKind(StrEnum):
    RISK = "risk"
    CONFIDENCE = "confidence"
    EVIDENCE = "evidence"
    UNCERTAINTY = "uncertainty"
    UNAVAILABLE_CHECKS = "unavailable_checks"
    SAFE_ACTION = "safe_action"


class InvestigatorExplanation(StrictModel):
    claim_id: Identifier
    section: InvestigatorSectionKind
    title: ShortText
    explanation: ShortText
    evidence_ids: list[Identifier] = Field(default_factory=list, max_length=20)
    uncertainty_ids: list[Identifier] = Field(default_factory=list, max_length=20)
    educational_concept: EducationalConcept | None = None


class PrimaryExplanation(StrictModel):
    claim_id: Identifier
    title: ShortText
    explanation: ShortText
    evidence_ids: list[Identifier] = Field(default_factory=list, max_length=20)
    uncertainty_ids: list[Identifier] = Field(default_factory=list, max_length=20)


class TeachingFinding(StrictModel):
    finding_id: Identifier
    title: ShortText
    observed: ShortText
    why_it_matters: ShortText
    pattern: ShortText
    safer_action: ShortText
    remember: ShortText
    evidence_ids: list[Identifier] = Field(min_length=1, max_length=20)
    educational_concept: EducationalConcept


class StrategyInsight(StrictModel):
    insight_id: Identifier
    title: ShortText
    explanation: ShortText
    evidence_ids: list[Identifier] = Field(min_length=1, max_length=20)
    educational_concept: EducationalConcept


class ReusableLesson(StrictModel):
    lesson_id: Identifier
    title: ShortText
    takeaway: ShortText
    evidence_ids: list[Identifier] = Field(min_length=1, max_length=20)
    educational_concept: EducationalConcept


class AnalysisVersionMetadata(StrictModel):
    model_version: ShortText | None = None
    feature_schema_version: ShortText | None = None
    decoder_version: ShortText | None = None
    policy_version: ShortText


class InvestigatorResponse(StrictModel):
    schema_version: Literal["1.1.0"] = "1.1.0"
    analysis_id: UUID
    input_type: InputType
    provider_mode: InvestigatorProviderMode
    grounding_status: GroundingStatus
    fallback_used: bool
    fallback_reason: FallbackReason | None
    risk: RiskLevel | None
    confidence: ConfidenceLevel | None
    primary_explanation: PrimaryExplanation
    teaching_findings: list[TeachingFinding] = Field(max_length=5)
    strategy_insights: list[StrategyInsight] = Field(max_length=4)
    reusable_lessons: list[ReusableLesson] = Field(max_length=3)
    explanations: list[InvestigatorExplanation] = Field(min_length=1, max_length=20)
    recommended_action_id: Identifier
    recommended_action: RecommendedAction
    analysis_versions: AnalysisVersionMetadata
    catalog_version: Literal["education-catalog-1.2.0"] = "education-catalog-1.2.0"

    @model_validator(mode="after")
    def validate_fallback_metadata(self) -> Self:
        disabled_primary = (
            not self.fallback_used
            and self.fallback_reason is FallbackReason.PROVIDER_DISABLED
            and self.provider_mode is InvestigatorProviderMode.DETERMINISTIC
            and self.grounding_status is GroundingStatus.NOT_REQUIRED
        )
        if not self.fallback_used and self.fallback_reason is not None:
            if not disabled_primary:
                raise ValueError("non-fallback metadata must mean provider disabled")
            return self
        if self.fallback_used != (self.fallback_reason is not None):
            raise ValueError("fallback_used must match fallback_reason presence")
        if self.fallback_used and self.grounding_status is not GroundingStatus.FALLBACK:
            raise ValueError("fallback output must use fallback grounding status")
        if not self.fallback_used and self.grounding_status is GroundingStatus.FALLBACK:
            raise ValueError("fallback grounding status requires fallback metadata")
        return self


class KnowledgeCheckStatus(StrEnum):
    AVAILABLE = "available"
    NO_CHECK_AVAILABLE = "no_check_available"


class KnowledgeCheckOption(StrictModel):
    answer_id: Identifier
    text: ShortText


class KnowledgeCheck(StrictModel):
    schema_version: Literal["1.0.0"] = "1.0.0"
    analysis_id: UUID
    status: KnowledgeCheckStatus
    check_id: Identifier | None
    concept_id: Identifier | None
    question: ShortText | None
    options: list[KnowledgeCheckOption] = Field(max_length=4)
    evidence_ids: list[Identifier] = Field(max_length=20)
    catalog_version: Literal["education-catalog-1.2.0"] = "education-catalog-1.2.0"

    @model_validator(mode="after")
    def validate_availability(self) -> Self:
        available_values = (
            self.check_id,
            self.concept_id,
            self.question,
        )
        if self.status is KnowledgeCheckStatus.AVAILABLE:
            if any(value is None for value in available_values):
                raise ValueError("available checks require IDs and a question")
            general_guidance = (
                self.check_id == "check_v2_safe_verification_guidance"
                and self.concept_id == "safe_verification"
                and not self.evidence_ids
            )
            if len(self.options) < 3 or (
                not self.evidence_ids and not general_guidance
            ):
                raise ValueError("available checks require options and evidence")
            answer_ids = [option.answer_id for option in self.options]
            if len(answer_ids) != len(set(answer_ids)):
                raise ValueError("Knowledge Check answer IDs must be unique")
        elif any(value is not None for value in available_values) or any(
            (self.options, self.evidence_ids)
        ):
            raise ValueError("unavailable checks cannot include question content")
        return self


class KnowledgeCheckAnswerRequest(StrictModel):
    check_id: Identifier
    selected_answer_id: Identifier


class KnowledgeCheckAnswerResult(StrictModel):
    schema_version: Literal["1.0.0"] = "1.0.0"
    analysis_id: UUID
    check_id: Identifier
    concept_id: Identifier
    selected_answer_id: Identifier
    correct_answer_id: Identifier
    correct: bool
    explanation: ShortText
    catalog_version: Literal["education-catalog-1.2.0"] = "education-catalog-1.2.0"


class LearnedConcept(StrictModel):
    concept_id: Identifier
    title: ShortText
    takeaway: ShortText
    evidence_ids: list[Identifier] = Field(min_length=1, max_length=20)


class TodayYouLearnedResponse(StrictModel):
    schema_version: Literal["1.0.0"] = "1.0.0"
    analysis_id: UUID
    concepts: list[LearnedConcept] = Field(min_length=1, max_length=3)
    safe_habit: ShortText
    catalog_version: Literal["education-catalog-1.2.0"] = "education-catalog-1.2.0"


class LearnPracticeOption(StrictModel):
    answer_id: Identifier
    text: ShortText


class LearnPracticeItem(StrictModel):
    prompt: ShortText
    options: list[LearnPracticeOption] = Field(min_length=3)
    correct_answer_id: Identifier
    explanation: ShortText

    @model_validator(mode="after")
    def validate_correct_answer(self) -> Self:
        answer_ids = [option.answer_id for option in self.options]
        if len(answer_ids) != len(set(answer_ids)):
            raise ValueError("practice answer IDs must be unique")
        if self.correct_answer_id not in answer_ids:
            raise ValueError("correct practice answer must reference an option")
        return self


class LearnTopicSummary(StrictModel):
    topic_id: Identifier
    title: ShortText
    summary: ShortText


class LearnTopicListResponse(StrictModel):
    schema_version: Literal["1.0.0"] = "1.0.0"
    topics: list[LearnTopicSummary] = Field(min_length=6, max_length=20)
    catalog_version: Literal["education-catalog-1.2.0"] = "education-catalog-1.2.0"


class LearnTopicDetail(LearnTopicSummary):
    explanation: ShortText
    example: ShortText
    warning_signs: list[ShortText] = Field(min_length=1)
    safer_action: ShortText
    concept_ids: list[Identifier] = Field(min_length=1)
    practice: LearnPracticeItem | None = None


class LearnTopicDetailResponse(StrictModel):
    schema_version: Literal["1.0.0"] = "1.0.0"
    topic: LearnTopicDetail
    catalog_version: Literal["education-catalog-1.2.0"] = "education-catalog-1.2.0"

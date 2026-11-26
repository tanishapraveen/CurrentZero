"""Typed public contracts for the additive V2 result experience."""

from enum import StrEnum
from typing import Literal, Self

from pydantic import Field, model_validator

from security_analyzer_v1.education.schemas import (
    AnalysisVersionMetadata,
    FallbackReason,
    GroundingStatus,
    Identifier,
    InvestigatorProviderMode,
    PrimaryExplanation,
    ReusableLesson,
    ShortText,
    StrategyInsight,
    TeachingFinding,
)
from security_analyzer_v1.schemas import (
    ConfidenceLevel,
    EducationalConcept,
    InputType,
    RecommendedAction,
    RiskLevel,
    StrictModel,
)

RESULT_EXPERIENCE_SCHEMA_VERSION: Literal["result-experience-2.2.0"] = (
    "result-experience-2.2.0"
)
COMPOSITION_POLICY_VERSION: Literal["result-composition-policy-2.2.2"] = (
    "result-composition-policy-2.2.2"
)
ACTION_WORDING_VERSION: Literal["immediate-action-wording-1.0.0"] = (
    "immediate-action-wording-1.0.0"
)
SAFER_EXAMPLE_DISCLAIMER: Literal[
    "This example shows clearer communication patterns, but clear wording alone "
    "does not prove that a message is legitimate."
] = (
    "This example shows clearer communication patterns, but clear wording alone "
    "does not prove that a message is legitimate."
)


class AnatomyAvailability(StrEnum):
    AVAILABLE = "available"
    EMPTY = "empty"


class AnatomyCategory(StrEnum):
    HOOK = "hook"
    PRESSURE = "pressure"
    REQUESTED_ACTION = "requested_action"
    LIKELY_GOAL = "likely_goal"
    POTENTIAL_OUTCOME = "potential_outcome"
    DEFENSE = "defense"


class AnatomyBasis(StrEnum):
    OBSERVED = "observed"
    INFERRED = "inferred"


class ImmediateSafeAction(StrictModel):
    action_id: Identifier
    summary: ShortText
    source_action_id: Identifier
    source_step_index: int | None = Field(default=None, ge=0, le=20)
    wording_version: Literal["immediate-action-wording-1.0.0"] = ACTION_WORDING_VERSION


class NextStep(StrictModel):
    step_id: Identifier
    text: ShortText
    source_action_id: Identifier
    source_step_index: int = Field(ge=0, le=20)


class AttackAnatomyItem(StrictModel):
    item_id: Identifier
    category: AnatomyCategory
    title: ShortText
    summary: ShortText
    basis: AnatomyBasis
    evidence_ids: list[Identifier] = Field(min_length=1, max_length=20)
    educational_concepts: list[EducationalConcept] = Field(
        min_length=1,
        max_length=5,
    )
    source_action_id: Identifier | None = None


class AttackAnatomy(StrictModel):
    status: AnatomyAvailability
    items: list[AttackAnatomyItem] = Field(max_length=5)
    empty_reason: ShortText | None = None

    @model_validator(mode="after")
    def validate_availability(self) -> Self:
        if self.status is AnatomyAvailability.AVAILABLE:
            if not self.items or self.empty_reason is not None:
                raise ValueError("available Attack Anatomy requires items only")
        elif self.items or self.empty_reason is None:
            raise ValueError("empty Attack Anatomy requires only an honest reason")
        categories = [item.category for item in self.items]
        if len(categories) != len(set(categories)):
            raise ValueError("Attack Anatomy categories must be unique")
        return self


class StrategySection(StrictModel):
    title: ShortText
    insights: list[StrategyInsight] = Field(min_length=1, max_length=4)


class SaferExampleDifference(StrictModel):
    difference_id: Identifier
    title: ShortText
    explanation: ShortText


class SaferExample(StrictModel):
    example_id: Identifier
    concept_id: EducationalConcept
    title: ShortText
    synthetic: Literal[True] = True
    example_text: ShortText
    differences: list[SaferExampleDifference] = Field(min_length=2, max_length=4)
    evidence_ids: list[Identifier] = Field(min_length=1, max_length=20)
    disclaimer: Literal[
        "This example shows clearer communication patterns, but clear wording alone "
        "does not prove that a message is legitimate."
    ] = SAFER_EXAMPLE_DISCLAIMER


class ResultExperienceResponse(StrictModel):
    """Presentation-only V2 composition; the path remains the resource reference."""

    schema_version: Literal["result-experience-2.2.0"] = (
        RESULT_EXPERIENCE_SCHEMA_VERSION
    )
    input_type: InputType | Literal["screenshot"]
    provider_mode: InvestigatorProviderMode
    grounding_status: GroundingStatus
    fallback_used: bool
    fallback_reason: FallbackReason | None
    risk: RiskLevel | None
    confidence: ConfidenceLevel | None
    primary_explanation: PrimaryExplanation
    immediate_safe_action: ImmediateSafeAction
    teaching_cards: list[TeachingFinding] = Field(max_length=5)
    next_steps: list[NextStep] = Field(max_length=4)
    attack_anatomy: AttackAnatomy
    strategy: StrategySection | None
    reusable_lessons: list[ReusableLesson] = Field(max_length=3)
    safer_example: SaferExample | None
    recommended_action_id: Identifier
    recommended_action: RecommendedAction
    analysis_versions: AnalysisVersionMetadata
    catalog_version: Literal["education-catalog-1.2.0"] = "education-catalog-1.2.0"
    composition_policy_version: Literal["result-composition-policy-2.2.2"] = (
        COMPOSITION_POLICY_VERSION
    )

    @model_validator(mode="after")
    def validate_action_provenance_and_metadata(self) -> Self:
        if self.immediate_safe_action.source_action_id != self.recommended_action_id:
            raise ValueError("Immediate Safe Action must cite the detector action")
        step_index = self.immediate_safe_action.source_step_index
        if step_index is not None and step_index >= len(self.recommended_action.steps):
            raise ValueError("Immediate Safe Action step index is out of range")

        step_ids = [step.step_id for step in self.next_steps]
        if len(step_ids) != len(set(step_ids)):
            raise ValueError("Next Step IDs must be unique")
        for step in self.next_steps:
            if step.source_action_id != self.recommended_action_id:
                raise ValueError("Next Steps must cite the detector action")
            if step.source_step_index >= len(self.recommended_action.steps):
                raise ValueError("Next Step index is out of range")

        disabled_primary = (
            not self.fallback_used
            and self.fallback_reason is FallbackReason.PROVIDER_DISABLED
            and self.provider_mode is InvestigatorProviderMode.DETERMINISTIC
            and self.grounding_status is GroundingStatus.NOT_REQUIRED
        )
        if not self.fallback_used and self.fallback_reason is not None:
            if not disabled_primary:
                raise ValueError("non-fallback metadata must mean provider disabled")
        elif self.fallback_used != (self.fallback_reason is not None):
            raise ValueError("fallback metadata is inconsistent")
        elif (
            self.fallback_used and self.grounding_status is not GroundingStatus.FALLBACK
        ):
            raise ValueError("fallback output requires fallback grounding status")
        return self

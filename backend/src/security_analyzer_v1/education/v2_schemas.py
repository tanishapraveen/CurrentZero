"""Additive education contracts for V2-only analysis input types."""

from typing import Literal, Self
from uuid import UUID

from pydantic import Field, model_validator

from security_analyzer_v1.education.schemas import (
    AnalysisVersionMetadata,
    FallbackReason,
    GroundingStatus,
    Identifier,
    InvestigatorExplanation,
    InvestigatorProviderMode,
    PrimaryExplanation,
    ReusableLesson,
    StrategyInsight,
    TeachingFinding,
)
from security_analyzer_v1.schemas import (
    ConfidenceLevel,
    RecommendedAction,
    RiskLevel,
    StrictModel,
)


class ScreenshotInvestigatorResponse(StrictModel):
    """Investigator response that does not widen the frozen V1 input enum."""

    schema_version: Literal["2.0.0"] = "2.0.0"
    analysis_id: UUID
    input_type: Literal["screenshot"] = "screenshot"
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

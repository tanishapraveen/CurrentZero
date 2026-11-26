"""Strict internal contracts for optional grounded wording generation."""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated, Literal, Self
from uuid import UUID

from pydantic import ConfigDict, Field, StringConstraints, model_validator

from security_analyzer_v1.education.investigator_v2.context import (
    EvidenceBasisV2,
    EvidenceDispositionV2,
    InvestigatorInputTypeV2,
    WasExpectedV2,
)
from security_analyzer_v1.education.investigator_v2.schemas import (
    ExplanationDepthV2,
    InvestigatorAnswerResponseV2,
    InvestigatorIntentV2,
    ResponseConditionalityV2,
)
from security_analyzer_v1.education.schemas import Identifier
from security_analyzer_v1.schemas import (
    ConfidenceLevel,
    EducationalConcept,
    EvidenceImportance,
    RequestedActionType,
    RiskLevel,
    StrictModel,
)

GROUNDED_REQUEST_SCHEMA_VERSION = "grounded-investigator-request-1.0.0"
GROUNDED_GENERATION_SCHEMA_VERSION = "grounded-investigator-generation-1.0.0"
GROUNDED_PROMPT_VERSION = "grounded-investigator-prompt-1.0.0"
GROUNDED_VALIDATOR_VERSION = "grounded-investigator-validator-1.1.0"
MAX_PROVIDER_INPUT_TOKENS = 2_000
MAX_PROVIDER_RESPONSE_BYTES = 65_536

ProviderSummary = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=320),
]
ProviderAnswer = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=2_400),
]
ProviderWhy = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=800),
]
ProviderUncertaintyText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=600),
]
SafetyIdentifier = Annotated[
    str,
    StringConstraints(pattern=r"^sid1_[A-Za-z0-9_-]{43}$", max_length=48),
]


class FrozenProviderModel(StrictModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class ProviderCallStatusV1(StrEnum):
    SUCCESS = "success"
    REFUSAL = "refusal"
    RATE_LIMITED = "rate_limited"
    TRANSIENT_FAILURE = "transient_failure"
    UNAVAILABLE = "unavailable"


class ProviderFallbackReasonV1(StrEnum):
    PROVIDER_DISABLED = "provider_disabled"
    PROVIDER_UNAVAILABLE = "provider_unavailable"
    PROVIDER_REFUSAL = "provider_refusal"
    PROVIDER_RATE_LIMITED = "provider_rate_limited"
    PROVIDER_TIMEOUT = "provider_timeout"
    PROVIDER_TRANSIENT_FAILURE = "provider_transient_failure"
    PROVIDER_EXCEPTION = "provider_exception"
    QUESTION_PRIVACY = "question_privacy"
    PROJECTION_FAILED = "projection_failed"
    TOKEN_LIMIT = "token_limit"  # nosec B105 - typed fallback reason
    RATE_GUARD = "rate_guard"
    COST_GUARD = "cost_guard"
    CIRCUIT_OPEN = "circuit_open"
    MALFORMED_OUTPUT = "malformed_output"
    GROUNDING_FAILED = "grounding_failed"
    SAFETY_FAILED = "safety_failed"


class OwnerScopeKindV1(StrEnum):
    ANONYMOUS_SESSION = "anonymous_session"
    AUTHENTICATED_OWNER = "authenticated_owner"


class ProviderCircuitStateV1(StrEnum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


class ProviderEvidenceV1(FrozenProviderModel):
    evidence_id: Identifier
    safe_summary: ProviderSummary
    basis: EvidenceBasisV2
    disposition: EvidenceDispositionV2
    reliability: ConfidenceLevel
    importance: EvidenceImportance
    concept_id: EducationalConcept


class ProviderClaimV1(FrozenProviderModel):
    claim_id: Identifier
    approved_statement: ProviderSummary
    conditionality: ResponseConditionalityV2
    supporting_evidence_ids: tuple[Identifier, ...] = Field(max_length=20)
    supporting_concept_ids: tuple[EducationalConcept, ...] = Field(max_length=10)
    supporting_action_ids: tuple[Identifier, ...] = Field(max_length=8)
    supporting_limitation_ids: tuple[Identifier, ...] = Field(max_length=8)


class ProviderConceptV1(FrozenProviderModel):
    concept_id: EducationalConcept
    safe_summary: ProviderSummary


class ProviderSafeActionV1(FrozenProviderModel):
    safe_action_id: Identifier
    safe_summary: ProviderSummary


class ProviderLimitationV1(FrozenProviderModel):
    limitation_id: Identifier
    safe_summary: ProviderSummary


class ProviderUncertaintyV1(FrozenProviderModel):
    uncertainty_id: Identifier
    safe_summary: ProviderSummary


class GroundedInvestigatorRequestV1(FrozenProviderModel):
    schema_version: Literal["grounded-investigator-request-1.0.0"] = (
        "grounded-investigator-request-1.0.0"
    )
    prompt_version: Literal["grounded-investigator-prompt-1.0.0"] = (
        "grounded-investigator-prompt-1.0.0"
    )
    request_id: UUID
    input_type: InvestigatorInputTypeV2
    depth: ExplanationDepthV2
    intent_id: InvestigatorIntentV2
    risk_level: RiskLevel | None
    confidence_level: ConfidenceLevel | None
    evidence: tuple[ProviderEvidenceV1, ...] = Field(max_length=20)
    requested_action_categories: tuple[RequestedActionType, ...] = Field(max_length=9)
    concepts: tuple[ProviderConceptV1, ...] = Field(max_length=10)
    safe_actions: tuple[ProviderSafeActionV1, ...] = Field(max_length=8)
    limitations: tuple[ProviderLimitationV1, ...] = Field(max_length=8)
    uncertainty: ProviderUncertaintyV1
    response_plan: tuple[ProviderClaimV1, ...] = Field(min_length=1, max_length=20)
    was_expected: WasExpectedV2 | None
    user_question: (
        Annotated[
            str,
            StringConstraints(strip_whitespace=True, min_length=1, max_length=500),
        ]
        | None
    ) = Field(default=None, repr=False)
    allowed_followup_ids: tuple[Identifier, ...] = Field(max_length=5)
    catalog_version: Literal["education-catalog-1.2.0"] = "education-catalog-1.2.0"

    @model_validator(mode="after")
    def validate_references(self) -> Self:
        collections = (
            [item.evidence_id for item in self.evidence],
            [item.concept_id for item in self.concepts],
            [item.safe_action_id for item in self.safe_actions],
            [item.limitation_id for item in self.limitations],
            [item.claim_id for item in self.response_plan],
            list(self.requested_action_categories),
            list(self.allowed_followup_ids),
        )
        if any(len(values) != len(set(values)) for values in collections):
            raise ValueError("provider request references must be unique")
        evidence_ids = set(collections[0])
        concept_ids = set(collections[1])
        action_ids = set(collections[2])
        limitation_ids = set(collections[3])
        for claim in self.response_plan:
            if not set(claim.supporting_evidence_ids).issubset(evidence_ids):
                raise ValueError("provider claim cites unavailable evidence")
            if not set(claim.supporting_concept_ids).issubset(concept_ids):
                raise ValueError("provider claim cites unavailable concepts")
            if not set(claim.supporting_action_ids).issubset(action_ids):
                raise ValueError("provider claim cites unavailable actions")
            if not set(claim.supporting_limitation_ids).issubset(limitation_ids):
                raise ValueError("provider claim cites unavailable limitations")
        return self


class GroundedInvestigatorGenerationV1(StrictModel):
    schema_version: Literal["grounded-investigator-generation-1.0.0"] = (
        "grounded-investigator-generation-1.0.0"
    )
    answer: ProviderAnswer
    why_this_matters: ProviderWhy | None
    used_evidence_ids: list[Identifier] = Field(max_length=20)
    used_concept_ids: list[EducationalConcept] = Field(max_length=10)
    used_safe_action_ids: list[Identifier] = Field(max_length=8)
    used_limitation_ids: list[Identifier] = Field(max_length=8)
    conditional_claim_ids: list[Identifier] = Field(max_length=20)
    uncertainty_statement: ProviderUncertaintyText | None
    suggested_followup_ids: list[Identifier] = Field(max_length=3)

    @model_validator(mode="after")
    def validate_unique_references(self) -> Self:
        collections = (
            self.used_evidence_ids,
            self.used_concept_ids,
            self.used_safe_action_ids,
            self.used_limitation_ids,
            self.conditional_claim_ids,
            self.suggested_followup_ids,
        )
        if any(len(values) != len(set(values)) for values in collections):
            raise ValueError("provider generation references must be unique")
        return self


class ProviderUsageV1(FrozenProviderModel):
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    reasoning_tokens: int = Field(default=0, ge=0)


class ProviderCallResultV1(FrozenProviderModel):
    status: ProviderCallStatusV1
    raw_output: str | None = Field(default=None, repr=False)
    returned_model_identifier: Annotated[
        str | None,
        StringConstraints(strip_whitespace=True, max_length=200),
    ] = None
    usage: ProviderUsageV1 | None = None

    @model_validator(mode="after")
    def validate_status_payload(self) -> Self:
        if (self.status is ProviderCallStatusV1.SUCCESS) != (
            self.raw_output is not None
        ):
            raise ValueError("only successful provider results contain output")
        return self


class ProviderInvocationV1(FrozenProviderModel):
    request: GroundedInvestigatorRequestV1
    safety_identifier: SafetyIdentifier = Field(repr=False)
    maximum_output_tokens: int = Field(ge=1, le=700)


class GroundedHarnessOutcomeV1(FrozenProviderModel):
    deterministic_response: InvestigatorAnswerResponseV2
    generation: GroundedInvestigatorGenerationV1 | None = None
    external_wording_accepted: bool = False
    fallback_reason: ProviderFallbackReasonV1 | None = None
    request_id: UUID | None = None

    @model_validator(mode="after")
    def validate_outcome(self) -> Self:
        if self.external_wording_accepted != (self.generation is not None):
            raise ValueError("accepted wording must contain one validated generation")
        if self.external_wording_accepted == (self.fallback_reason is not None):
            raise ValueError("outcome must be either accepted or a typed fallback")
        return self

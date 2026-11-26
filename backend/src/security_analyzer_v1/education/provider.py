"""Strict optional-provider boundary and deterministic fallback coordination."""

from __future__ import annotations

import asyncio
from typing import Literal, Protocol

from pydantic import Field, ValidationError, model_validator

from security_analyzer_v1.education.investigator import (
    DETECTOR_RECOMMENDED_ACTION_ID,
    DeterministicInvestigator,
)
from security_analyzer_v1.education.references import (
    FrozenStrictModel,
    TrustedAnalysisSnapshot,
)
from security_analyzer_v1.education.schemas import (
    FallbackReason,
    GroundingStatus,
    Identifier,
    InvestigatorExplanation,
    InvestigatorProviderMode,
    InvestigatorResponse,
    InvestigatorSectionKind,
)
from security_analyzer_v1.schemas import (
    ConfidenceLevel,
    EducationalConcept,
    InputType,
    RiskLevel,
    StrictModel,
)

PROVIDER_INPUT_SCHEMA_VERSION = "investigator-provider-input-1.0.0"
PROVIDER_OUTPUT_SCHEMA_VERSION = "investigator-provider-output-1.0.0"

_UNSAFE_CLAIM_MARKERS = (
    "active_inspection",
    "destination_safe",
    "open_destination",
    "sender_verified",
    "verified_legitimate",
)


class ProviderClaim(FrozenStrictModel):
    """One allowlisted claim the provider may select by identifier only."""

    claim_id: Identifier
    section: InvestigatorSectionKind
    evidence_ids: tuple[Identifier, ...] = ()
    uncertainty_ids: tuple[Identifier, ...] = ()
    educational_concept: EducationalConcept | None = None


class MinimizedProviderInput(FrozenStrictModel):
    """Provider payload containing no detector narrative or raw submission data."""

    schema_version: Literal["investigator-provider-input-1.0.0"] = (
        "investigator-provider-input-1.0.0"
    )
    input_type: InputType
    risk: RiskLevel | None
    confidence: ConfidenceLevel | None
    available_claims: tuple[ProviderClaim, ...]
    recommended_action_id: Identifier
    catalog_version: Literal["education-catalog-1.2.0"] = "education-catalog-1.2.0"


class ProviderClaimSelection(StrictModel):
    claim_id: Identifier
    evidence_ids: list[Identifier] = Field(default_factory=list, max_length=20)
    uncertainty_ids: list[Identifier] = Field(default_factory=list, max_length=20)

    @model_validator(mode="after")
    def validate_unique_references(self) -> ProviderClaimSelection:
        if len(self.evidence_ids) != len(set(self.evidence_ids)):
            raise ValueError("provider evidence IDs must be unique")
        if len(self.uncertainty_ids) != len(set(self.uncertainty_ids)):
            raise ValueError("provider uncertainty IDs must be unique")
        return self


class ProviderInvestigatorDraft(StrictModel):
    """Provider output is selection metadata, never free-form detector claims."""

    schema_version: Literal["investigator-provider-output-1.0.0"] = (
        "investigator-provider-output-1.0.0"
    )
    risk: RiskLevel | None
    confidence: ConfidenceLevel | None
    claim_selections: list[ProviderClaimSelection] = Field(
        min_length=1,
        max_length=20,
    )
    recommended_action_id: Identifier

    @model_validator(mode="after")
    def validate_unique_claims(self) -> ProviderInvestigatorDraft:
        claim_ids = [selection.claim_id for selection in self.claim_selections]
        if len(claim_ids) != len(set(claim_ids)):
            raise ValueError("provider claim IDs must be unique")
        return self


class ExternalInvestigatorProvider(Protocol):
    async def generate(self, payload: MinimizedProviderInput) -> object:
        """Return a strict claim-selection draft without changing classification."""


class ProviderUnavailableError(RuntimeError):
    """The provider is temporarily unavailable and a bounded retry is safe."""


class ProviderConfigurationError(RuntimeError):
    """External mode was enabled without an approved provider implementation."""


class GroundingViolationError(RuntimeError):
    """A typed provider draft does not match the trusted deterministic report."""

    def __init__(self, reason: FallbackReason) -> None:
        super().__init__(reason.value)
        self.reason = reason


def build_provider_input(report: InvestigatorResponse) -> MinimizedProviderInput:
    """Reduce the trusted report to identifiers and authoritative enums."""

    return MinimizedProviderInput(
        input_type=report.input_type,
        risk=report.risk,
        confidence=report.confidence,
        available_claims=tuple(
            ProviderClaim(
                claim_id=claim.claim_id,
                section=claim.section,
                evidence_ids=tuple(claim.evidence_ids),
                uncertainty_ids=tuple(claim.uncertainty_ids),
                educational_concept=claim.educational_concept,
            )
            for claim in report.explanations
        ),
        recommended_action_id=report.recommended_action_id,
    )


class ProviderGroundingValidator:
    """Validate provider selections against one immutable baseline report."""

    def validate(
        self,
        draft: ProviderInvestigatorDraft,
        baseline: InvestigatorResponse,
    ) -> list[InvestigatorExplanation]:
        if (
            draft.risk is not baseline.risk
            or draft.confidence is not baseline.confidence
        ):
            raise GroundingViolationError(FallbackReason.UNSAFE_OUTPUT)
        if draft.recommended_action_id != DETECTOR_RECOMMENDED_ACTION_ID:
            raise GroundingViolationError(FallbackReason.UNSAFE_OUTPUT)

        allowed = {claim.claim_id: claim for claim in baseline.explanations}
        selected_ids: set[str] = set()
        for selection in draft.claim_selections:
            claim = allowed.get(selection.claim_id)
            if claim is None:
                if any(
                    marker in selection.claim_id for marker in _UNSAFE_CLAIM_MARKERS
                ):
                    raise GroundingViolationError(FallbackReason.UNSAFE_OUTPUT)
                raise GroundingViolationError(FallbackReason.GROUNDING_FAILED)
            if selection.evidence_ids != claim.evidence_ids:
                raise GroundingViolationError(FallbackReason.GROUNDING_FAILED)
            if selection.uncertainty_ids != claim.uncertainty_ids:
                raise GroundingViolationError(FallbackReason.GROUNDING_FAILED)
            selected_ids.add(selection.claim_id)

        selected = [
            claim for claim in baseline.explanations if claim.claim_id in selected_ids
        ]
        selected_sections = {claim.section for claim in selected}
        if selected_sections != set(InvestigatorSectionKind):
            raise GroundingViolationError(FallbackReason.GROUNDING_FAILED)
        return selected


class InvestigatorCoordinator:
    """Use a bounded optional provider, with deterministic output on every failure."""

    def __init__(
        self,
        *,
        deterministic: DeterministicInvestigator,
        external_enabled: bool,
        provider: ExternalInvestigatorProvider | None = None,
        timeout_seconds: float = 5.0,
        max_retries: int = 1,
        grounding_validator: ProviderGroundingValidator | None = None,
    ) -> None:
        if timeout_seconds <= 0 or timeout_seconds > 30:
            raise ValueError("provider timeout must be within 30 seconds")
        if max_retries not in (0, 1):
            raise ValueError("provider retries must be zero or one")
        if external_enabled and provider is None:
            raise ProviderConfigurationError(
                "external Investigator mode requires an approved provider"
            )
        self._deterministic = deterministic
        self._external_enabled = external_enabled
        self._provider = provider
        self._timeout_seconds = timeout_seconds
        self._max_retries = max_retries
        self._grounding = grounding_validator or ProviderGroundingValidator()

    async def investigate(
        self,
        snapshot: TrustedAnalysisSnapshot,
    ) -> InvestigatorResponse:
        baseline = self._deterministic.investigate(snapshot)
        if not self._external_enabled:
            return baseline

        provider = self._provider
        if provider is None:  # pragma: no cover - constructor invariant
            raise ProviderConfigurationError("external provider is unavailable")
        provider_input = build_provider_input(baseline)
        attempts = self._max_retries + 1
        raw_output: object | None = None
        for attempt in range(attempts):
            try:
                raw_output = await asyncio.wait_for(
                    provider.generate(provider_input),
                    timeout=self._timeout_seconds,
                )
                break
            except TimeoutError:
                if attempt + 1 == attempts:
                    return self._fallback(baseline, FallbackReason.PROVIDER_TIMEOUT)
            except ProviderUnavailableError:
                if attempt + 1 == attempts:
                    return self._fallback(
                        baseline,
                        FallbackReason.PROVIDER_UNAVAILABLE,
                    )
            except Exception:  # provider exceptions must never expose provider details
                return self._fallback(baseline, FallbackReason.PROVIDER_EXCEPTION)

        try:
            draft = ProviderInvestigatorDraft.model_validate(raw_output)
        except ValidationError:
            return self._fallback(baseline, FallbackReason.MALFORMED_OUTPUT)
        try:
            explanations = self._grounding.validate(draft, baseline)
        except GroundingViolationError as error:
            return self._fallback(baseline, error.reason)
        return baseline.model_copy(
            update={
                "provider_mode": InvestigatorProviderMode.EXTERNAL,
                "grounding_status": GroundingStatus.PASSED,
                "fallback_used": False,
                "fallback_reason": None,
                "explanations": explanations,
            }
        )

    @staticmethod
    def _fallback(
        baseline: InvestigatorResponse,
        reason: FallbackReason,
    ) -> InvestigatorResponse:
        return baseline.model_copy(
            update={
                "provider_mode": InvestigatorProviderMode.DETERMINISTIC,
                "grounding_status": GroundingStatus.FALLBACK,
                "fallback_used": True,
                "fallback_reason": reason,
            }
        )

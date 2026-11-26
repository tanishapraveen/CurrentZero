"""Provider-independent offline orchestration with deterministic fallback."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from decimal import ROUND_HALF_UP, Decimal
from time import monotonic
from uuid import UUID

from pydantic import SecretStr

from security_analyzer_v1.education.investigator_v2.context import (
    InvestigatorContextV2,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.catalog import (
    PROVIDER_POLICY_CATALOG_VERSION,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.controls import (
    OUTPUT_TOKEN_LIMITS,
    BudgetReservation,
    ExternalProviderAdmissionController,
    ProviderBudgetGuard,
    ProviderCircuitBreaker,
    ProviderControlError,
    ProviderPricing,
    ProviderTokenGuard,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.observability import (
    ProviderMetricEventV1,
    ProviderMetricStatusV1,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.privacy import (
    QuestionPrivacyGuard,
    derive_safety_identifier,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.projection import (
    ProviderPrivacyProjectorV1,
    ProviderProjectionError,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.protocol import (
    GroundedInvestigatorProvider,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.schemas import (
    GROUNDED_REQUEST_SCHEMA_VERSION,
    GroundedHarnessOutcomeV1,
    OwnerScopeKindV1,
    ProviderCallResultV1,
    ProviderCallStatusV1,
    ProviderFallbackReasonV1,
    ProviderInvocationV1,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.validation import (
    GroundedGenerationParserV1,
    GroundedGenerationValidatorV1,
    ProviderOutputValidationError,
)
from security_analyzer_v1.education.investigator_v2.schemas import (
    InvestigatorAnswerResponseV2,
    InvestigatorFollowUpV2,
    InvestigatorResponsePlanV2,
)

MetricEmitter = Callable[[ProviderMetricEventV1], None]


class GroundedInvestigatorHarnessV1:
    def __init__(
        self,
        *,
        external_enabled: bool,
        provider: GroundedInvestigatorProvider | None,
        projector: ProviderPrivacyProjectorV1,
        token_guard: ProviderTokenGuard,
        pricing: ProviderPricing,
        budget_guard: ProviderBudgetGuard,
        admission: ExternalProviderAdmissionController,
        circuit_breaker: ProviderCircuitBreaker,
        safety_id_key: SecretStr,
        provider_name: str = "offline_candidate",
        requested_model_identifier: str = "gpt-5.6-terra",
        hard_deadline_seconds: float = 6.0,
        maximum_retries: int = 1,
        question_guard: QuestionPrivacyGuard | None = None,
        parser: GroundedGenerationParserV1 | None = None,
        validator: GroundedGenerationValidatorV1 | None = None,
        metric_emitter: MetricEmitter | None = None,
        clock: Callable[[], float] = monotonic,
    ) -> None:
        if hard_deadline_seconds <= 0 or hard_deadline_seconds > 6:
            raise ValueError("provider hard deadline must be within six seconds")
        if maximum_retries not in (0, 1):
            raise ValueError("provider retries must be zero or one")
        if len(safety_id_key.get_secret_value().encode("utf-8")) < 32:
            raise ValueError(
                "the dedicated safety-ID key must contain at least 32 bytes"
            )
        self._external_enabled = external_enabled
        self._provider = provider
        self._projector = projector
        self._token_guard = token_guard
        self._pricing = pricing
        self._budget = budget_guard
        self._admission = admission
        self._circuit = circuit_breaker
        self._safety_id_key = safety_id_key
        self._provider_name = provider_name
        self._requested_model = requested_model_identifier
        self._deadline_seconds = hard_deadline_seconds
        self._maximum_retries = maximum_retries
        self._question_guard = question_guard or QuestionPrivacyGuard()
        self._parser = parser or GroundedGenerationParserV1()
        self._validator = validator or GroundedGenerationValidatorV1()
        self._emit = metric_emitter
        self._clock = clock

    async def generate(
        self,
        *,
        context: InvestigatorContextV2,
        plan: InvestigatorResponsePlanV2,
        deterministic_response: InvestigatorAnswerResponseV2,
        follow_ups: list[InvestigatorFollowUpV2],
        custom_question: str | None,
        owner_scope: str,
        owner_kind: OwnerScopeKindV1,
        analysis_scope: str,
    ) -> GroundedHarnessOutcomeV1:
        if not self._external_enabled:
            return self._fallback(
                deterministic_response,
                ProviderFallbackReasonV1.PROVIDER_DISABLED,
            )
        if self._provider is None:
            return self._fallback(
                deterministic_response,
                ProviderFallbackReasonV1.PROVIDER_UNAVAILABLE,
            )
        question = self._question_guard.validate(custom_question)
        if not question.accepted:
            return self._fallback(
                deterministic_response,
                ProviderFallbackReasonV1.QUESTION_PRIVACY,
            )
        try:
            request = self._projector.project(
                context=context,
                plan=plan,
                user_question=question.normalized_question,
                follow_ups=follow_ups,
            )
        except (ProviderProjectionError, ValueError):
            return self._fallback(
                deterministic_response,
                ProviderFallbackReasonV1.PROJECTION_FAILED,
            )
        try:
            safety_identifier = derive_safety_identifier(
                dedicated_key=self._safety_id_key,
                scope_kind=owner_kind,
                internal_scope=owner_scope,
            )
            input_tokens = self._token_guard.require_request_within_limit(request)
            self._admission.check_rate(
                analysis_scope=analysis_scope,
                owner_scope=owner_scope,
                owner_kind=owner_kind,
            )
            maximum_output = OUTPUT_TOKEN_LIMITS[plan.depth]
            estimated_cost = self._pricing.estimate(
                input_tokens=input_tokens,
                output_tokens=maximum_output,
            )
            reservation = self._budget.authorize(estimated_cost)
        except (ProviderControlError, ValueError) as error:
            reason = (
                error.reason
                if isinstance(error, ProviderControlError)
                else ProviderFallbackReasonV1.PROJECTION_FAILED
            )
            return self._fallback(
                deterministic_response,
                reason,
                request_id=request.request_id,
            )
        invocation = ProviderInvocationV1(
            request=request,
            safety_identifier=safety_identifier,
            maximum_output_tokens=maximum_output,
        )
        started = self._clock()
        result: ProviderCallResultV1 | None = None
        failure_reason: ProviderFallbackReasonV1 | None = None
        schema_passed = False
        grounding_passed = False
        provider_called = False
        half_open_probe = False
        try:
            async with self._admission.provider_slot():
                half_open_probe = self._circuit.before_call()
                provider_called = True
                result = await self._invoke(invocation, started=started)
            if result.status is not ProviderCallStatusV1.SUCCESS:
                failure_reason = _fallback_for_status(result.status)
                if result.status is ProviderCallStatusV1.REFUSAL:
                    self._circuit.record_success(half_open_probe=half_open_probe)
                else:
                    self._circuit.record_failure(half_open_probe=half_open_probe)
                return self._fallback(
                    deterministic_response,
                    failure_reason,
                    request_id=request.request_id,
                )
            try:
                generation = self._parser.parse(result.raw_output or "")
                schema_passed = True
                self._validator.validate(generation, request)
                grounding_passed = True
                combined_output = " ".join(
                    value
                    for value in (
                        generation.answer,
                        generation.why_this_matters or "",
                        generation.uncertainty_statement or "",
                    )
                    if value
                )
                self._token_guard.require_output_within_limit(
                    value=combined_output,
                    depth=plan.depth,
                )
            except ProviderOutputValidationError as error:
                failure_reason = error.reason
                self._circuit.record_failure(half_open_probe=half_open_probe)
                return self._fallback(
                    deterministic_response,
                    error.reason,
                    request_id=request.request_id,
                )
            except ProviderControlError as error:
                failure_reason = error.reason
                self._circuit.record_failure(half_open_probe=half_open_probe)
                return self._fallback(
                    deterministic_response,
                    error.reason,
                    request_id=request.request_id,
                )
            self._circuit.record_success(half_open_probe=half_open_probe)
            return GroundedHarnessOutcomeV1(
                deterministic_response=deterministic_response,
                generation=generation,
                external_wording_accepted=True,
                request_id=request.request_id,
            )
        except TimeoutError:
            failure_reason = ProviderFallbackReasonV1.PROVIDER_TIMEOUT
            if provider_called:
                self._circuit.record_failure(half_open_probe=half_open_probe)
            return self._fallback(
                deterministic_response,
                failure_reason,
                request_id=request.request_id,
            )
        except ProviderControlError as error:
            failure_reason = error.reason
            if provider_called:
                self._circuit.record_failure(half_open_probe=half_open_probe)
            return self._fallback(
                deterministic_response,
                error.reason,
                request_id=request.request_id,
            )
        except Exception:
            failure_reason = ProviderFallbackReasonV1.PROVIDER_EXCEPTION
            if provider_called:
                self._circuit.record_failure(half_open_probe=half_open_probe)
            return self._fallback(
                deterministic_response,
                failure_reason,
                request_id=request.request_id,
            )
        finally:
            if provider_called:
                actual_cost = self._actual_or_estimated_cost(
                    result=result,
                    estimated_cost=estimated_cost,
                )
                self._settle_budget(reservation, actual_cost)
            else:
                self._budget.release(reservation)
            self._emit_metric(
                request_id=request.request_id,
                result=result,
                started=started,
                estimated_cost=estimated_cost,
                fallback_reason=failure_reason,
                schema_passed=schema_passed,
                grounding_passed=grounding_passed,
            )

    async def _invoke(
        self,
        invocation: ProviderInvocationV1,
        *,
        started: float,
    ) -> ProviderCallResultV1:
        provider = self._provider
        if provider is None:
            return ProviderCallResultV1(status=ProviderCallStatusV1.UNAVAILABLE)
        attempts = self._maximum_retries + 1
        for attempt in range(attempts):
            remaining = self._deadline_seconds - (self._clock() - started)
            if remaining <= 0:
                raise TimeoutError
            result = await asyncio.wait_for(
                provider.generate(invocation),
                timeout=remaining,
            )
            can_retry = (
                result.status is ProviderCallStatusV1.TRANSIENT_FAILURE
                and attempt == 0
                and self._maximum_retries == 1
                and self._deadline_seconds - (self._clock() - started) >= 4.0
            )
            if not can_retry:
                return result
            await asyncio.sleep(0.1)
        raise TimeoutError

    def _actual_or_estimated_cost(
        self,
        *,
        result: ProviderCallResultV1 | None,
        estimated_cost: Decimal,
    ) -> Decimal:
        if result is None or result.usage is None:
            return estimated_cost
        return self._pricing.estimate(
            input_tokens=result.usage.input_tokens,
            output_tokens=result.usage.output_tokens,
        )

    def _settle_budget(
        self,
        reservation: BudgetReservation,
        actual_cost: Decimal,
    ) -> None:
        try:
            self._budget.settle(reservation, actual_cost_usd=actual_cost)
        except ValueError:
            self._budget.release(reservation)

    def _emit_metric(
        self,
        *,
        request_id: UUID,
        result: ProviderCallResultV1 | None,
        started: float,
        estimated_cost: Decimal,
        fallback_reason: ProviderFallbackReasonV1 | None,
        schema_passed: bool,
        grounding_passed: bool,
    ) -> None:
        if self._emit is None:
            return
        usage = result.usage if result is not None else None
        microusd = int(
            (estimated_cost * Decimal(1_000_000)).quantize(
                Decimal("1"),
                rounding=ROUND_HALF_UP,
            )
        )
        self._emit(
            ProviderMetricEventV1(
                request_id=request_id,
                provider=self._provider_name,
                requested_model_identifier=self._requested_model,
                returned_model_identifier=(
                    result.returned_model_identifier if result is not None else None
                ),
                prompt_version="grounded-investigator-prompt-1.0.0",
                schema_version=GROUNDED_REQUEST_SCHEMA_VERSION,
                catalog_version=PROVIDER_POLICY_CATALOG_VERSION,
                validator_version=self._validator.version,
                latency_ms=max(0, int((self._clock() - started) * 1_000)),
                input_tokens=usage.input_tokens if usage is not None else None,
                output_tokens=usage.output_tokens if usage is not None else None,
                reasoning_tokens=usage.reasoning_tokens if usage is not None else None,
                estimated_cost_microusd=microusd,
                status=(
                    ProviderMetricStatusV1.FALLBACK
                    if fallback_reason is not None
                    else ProviderMetricStatusV1.ACCEPTED
                ),
                fallback_reason=fallback_reason,
                schema_passed=schema_passed,
                grounding_passed=grounding_passed,
                refusal=(
                    result is not None and result.status is ProviderCallStatusV1.REFUSAL
                ),
                circuit_state=self._circuit.state,
            )
        )

    @staticmethod
    def _fallback(
        deterministic_response: InvestigatorAnswerResponseV2,
        reason: ProviderFallbackReasonV1,
        *,
        request_id: UUID | None = None,
    ) -> GroundedHarnessOutcomeV1:
        return GroundedHarnessOutcomeV1(
            deterministic_response=deterministic_response,
            fallback_reason=reason,
            request_id=request_id,
        )


def _fallback_for_status(status: ProviderCallStatusV1) -> ProviderFallbackReasonV1:
    return {
        ProviderCallStatusV1.REFUSAL: ProviderFallbackReasonV1.PROVIDER_REFUSAL,
        ProviderCallStatusV1.RATE_LIMITED: (
            ProviderFallbackReasonV1.PROVIDER_RATE_LIMITED
        ),
        ProviderCallStatusV1.TRANSIENT_FAILURE: (
            ProviderFallbackReasonV1.PROVIDER_TRANSIENT_FAILURE
        ),
        ProviderCallStatusV1.UNAVAILABLE: (
            ProviderFallbackReasonV1.PROVIDER_UNAVAILABLE
        ),
    }[status]

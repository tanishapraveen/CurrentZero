"""Offline fake-provider orchestration and deterministic fallback tests."""

from __future__ import annotations

import asyncio
import json
from decimal import Decimal
from time import perf_counter

import pytest
from backend.tests.grounded_ai_test_support import (
    TEST_SAFETY_KEY,
    QuarterCharacterTokenCounter,
    grounded_case,
    harness_for,
    projected_request,
    successful_result,
    valid_generation,
)
from pydantic import SecretStr

from security_analyzer_v1.education.catalog import load_catalog
from security_analyzer_v1.education.investigator_v2.grounded_ai.controls import (
    ExternalProviderAdmissionController,
    ProviderBudgetGuard,
    ProviderCircuitBreaker,
    ProviderPricing,
    ProviderTokenGuard,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.harness import (
    GroundedInvestigatorHarnessV1,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.observability import (
    InMemorySafeMetricSink,
    ProviderMetricStatusV1,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.projection import (
    ProviderPrivacyProjectorV1,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.protocol import (
    FakeGroundedInvestigatorProvider,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.schemas import (
    OwnerScopeKindV1,
    ProviderCallResultV1,
    ProviderCallStatusV1,
    ProviderFallbackReasonV1,
)
from security_analyzer_v1.education.investigator_v2.schemas import (
    InvestigatorIntentV2,
)


def _run(harness: GroundedInvestigatorHarnessV1, *, question: str | None = None):
    case = grounded_case()
    return asyncio.run(
        harness.generate(
            context=case.context,
            plan=case.plan,
            deterministic_response=case.response,
            follow_ups=case.response.suggested_follow_ups,
            custom_question=question,
            owner_scope="owner-private-marker",
            owner_kind=OwnerScopeKindV1.ANONYMOUS_SESSION,
            analysis_scope="analysis-private-marker",
        )
    )


def _result(status: ProviderCallStatusV1) -> ProviderCallResultV1:
    return ProviderCallResultV1(status=status)


def test_disabled_and_unavailable_provider_return_exact_deterministic_fallback() -> (
    None
):
    case = grounded_case()
    disabled = _run(harness_for(provider=None, external_enabled=False))
    unavailable = _run(harness_for(provider=None))

    assert disabled.deterministic_response == case.response
    assert disabled.fallback_reason is ProviderFallbackReasonV1.PROVIDER_DISABLED
    assert unavailable.deterministic_response == case.response
    assert unavailable.fallback_reason is ProviderFallbackReasonV1.PROVIDER_UNAVAILABLE
    assert disabled.external_wording_accepted is False


def test_success_accepts_only_validated_wording_and_preserves_detector_response() -> (
    None
):
    case = grounded_case()
    request = projected_request(case)
    provider = FakeGroundedInvestigatorProvider([successful_result(request)])
    outcome = _run(harness_for(provider=provider))

    assert outcome.external_wording_accepted is True
    assert outcome.generation == valid_generation(request)
    assert outcome.deterministic_response == case.response
    assert outcome.deterministic_response.answer.answer == case.response.answer.answer
    assert provider.calls == 1


def test_question_privacy_and_projection_failure_never_call_provider() -> None:
    case = grounded_case()
    provider = FakeGroundedInvestigatorProvider(
        [successful_result(projected_request(case))]
    )
    private = _run(
        harness_for(provider=provider),
        question="Explain https://private.example/path?token=secret",
    )
    assert private.fallback_reason is ProviderFallbackReasonV1.QUESTION_PRIVACY
    assert provider.calls == 0

    forged_plan = case.plan.model_copy(update={"evidence_ids": ["missing_evidence"]})
    harness = harness_for(provider=provider)
    projected = asyncio.run(
        harness.generate(
            context=case.context,
            plan=forged_plan,
            deterministic_response=case.response,
            follow_ups=case.response.suggested_follow_ups,
            custom_question=None,
            owner_scope="owner",
            owner_kind=OwnerScopeKindV1.AUTHENTICATED_OWNER,
            analysis_scope="analysis",
        )
    )
    assert projected.fallback_reason is ProviderFallbackReasonV1.PROJECTION_FAILED
    assert provider.calls == 0


def test_zero_budget_token_and_rate_guards_prevent_provider_calls() -> None:
    case = grounded_case()
    provider = FakeGroundedInvestigatorProvider(
        [successful_result(projected_request(case))]
    )

    cost = _run(harness_for(provider=provider, budget=Decimal(0)))
    assert cost.fallback_reason is ProviderFallbackReasonV1.COST_GUARD
    assert provider.calls == 0

    harness = harness_for(provider=provider)
    harness._token_guard = ProviderTokenGuard(
        counter=QuarterCharacterTokenCounter(),
        maximum_input_tokens=1,
    )
    token = _run(harness)
    assert token.fallback_reason is ProviderFallbackReasonV1.TOKEN_LIMIT
    assert provider.calls == 0

    rate_harness = harness_for(provider=provider)
    for _ in range(3):
        assert _run(rate_harness).fallback_reason is None
    rate = _run(rate_harness)
    assert rate.fallback_reason is ProviderFallbackReasonV1.RATE_GUARD
    assert provider.calls == 3


@pytest.mark.parametrize(
    ("status", "reason"),
    [
        (ProviderCallStatusV1.REFUSAL, ProviderFallbackReasonV1.PROVIDER_REFUSAL),
        (
            ProviderCallStatusV1.RATE_LIMITED,
            ProviderFallbackReasonV1.PROVIDER_RATE_LIMITED,
        ),
        (
            ProviderCallStatusV1.TRANSIENT_FAILURE,
            ProviderFallbackReasonV1.PROVIDER_TRANSIENT_FAILURE,
        ),
        (
            ProviderCallStatusV1.UNAVAILABLE,
            ProviderFallbackReasonV1.PROVIDER_UNAVAILABLE,
        ),
    ],
)
def test_typed_provider_failures_always_use_deterministic_fallback(
    status: ProviderCallStatusV1,
    reason: ProviderFallbackReasonV1,
) -> None:
    provider = FakeGroundedInvestigatorProvider([_result(status)])
    outcome = _run(harness_for(provider=provider, maximum_retries=0))

    assert outcome.fallback_reason is reason
    assert outcome.generation is None
    assert outcome.external_wording_accepted is False


def test_one_early_transient_failure_may_retry_once() -> None:
    case = grounded_case()
    provider = FakeGroundedInvestigatorProvider(
        [
            _result(ProviderCallStatusV1.TRANSIENT_FAILURE),
            successful_result(projected_request(case)),
        ]
    )
    outcome = _run(harness_for(provider=provider, maximum_retries=1))

    assert outcome.external_wording_accepted is True
    assert provider.calls == 2


def test_timeout_and_unexpected_exception_fail_closed() -> None:
    refusal = _result(ProviderCallStatusV1.REFUSAL)
    slow = FakeGroundedInvestigatorProvider([refusal], delays=[0.05])
    timeout = _run(
        harness_for(
            provider=slow,
            hard_deadline_seconds=0.01,
            maximum_retries=0,
        )
    )
    assert timeout.fallback_reason is ProviderFallbackReasonV1.PROVIDER_TIMEOUT

    class RaisingProvider:
        async def generate(self, request):  # type: ignore[no-untyped-def]
            raise RuntimeError("synthetic provider failure")

    exception = _run(harness_for(provider=RaisingProvider()))  # type: ignore[arg-type]
    assert exception.fallback_reason is ProviderFallbackReasonV1.PROVIDER_EXCEPTION


@pytest.mark.parametrize(
    ("mutation", "reason"),
    [
        ({"raw_output": "not-json"}, ProviderFallbackReasonV1.MALFORMED_OUTPUT),
        (
            {"answer": "The sender is official."},
            ProviderFallbackReasonV1.SAFETY_FAILED,
        ),
        (
            {"used_evidence_ids": ["unknown_evidence"]},
            ProviderFallbackReasonV1.GROUNDING_FAILED,
        ),
    ],
)
def test_malformed_unsafe_and_ungrounded_output_never_reaches_the_user(
    mutation: dict[str, object],
    reason: ProviderFallbackReasonV1,
) -> None:
    case = grounded_case()
    request = projected_request(case)
    if "raw_output" in mutation:
        raw_output = str(mutation["raw_output"])
    else:
        raw_output = (
            valid_generation(request).model_copy(update=mutation).model_dump_json()
        )
    provider = FakeGroundedInvestigatorProvider(
        [
            ProviderCallResultV1(
                status=ProviderCallStatusV1.SUCCESS,
                raw_output=raw_output,
            )
        ]
    )
    outcome = _run(harness_for(provider=provider))

    assert outcome.fallback_reason is reason
    assert outcome.generation is None
    assert outcome.deterministic_response == case.response


def test_safe_metrics_are_allowlisted_and_contain_no_user_or_analysis_content() -> None:
    case = grounded_case()
    sink = InMemorySafeMetricSink()
    outcome = _run(
        harness_for(
            provider=FakeGroundedInvestigatorProvider(
                [successful_result(projected_request(case))]
            ),
            metric_emitter=sink.emit,
        )
    )

    assert outcome.external_wording_accepted is True
    assert len(sink.events) == 1
    event = sink.events[0]
    assert event.status is ProviderMetricStatusV1.ACCEPTED
    assert event.schema_passed is True
    assert event.grounding_passed is True
    serialized = event.model_dump_json()
    for marker in (
        "owner-private-marker",
        "analysis-private-marker",
        "user_question",
        "evidence",
        "answer",
    ):
        assert marker not in serialized


def test_failure_metrics_are_typed_and_never_include_refusal_content() -> None:
    sink = InMemorySafeMetricSink()
    outcome = _run(
        harness_for(
            provider=FakeGroundedInvestigatorProvider(
                [_result(ProviderCallStatusV1.REFUSAL)]
            ),
            maximum_retries=0,
            metric_emitter=sink.emit,
        )
    )

    assert outcome.fallback_reason is ProviderFallbackReasonV1.PROVIDER_REFUSAL
    assert sink.events[0].status is ProviderMetricStatusV1.FALLBACK
    assert sink.events[0].refusal is True


def test_actual_cost_uses_output_total_without_double_billing_reasoning_tokens() -> (
    None
):
    case = grounded_case()
    budget = ProviderBudgetGuard(monthly_ceiling_usd=Decimal("10"))
    request = projected_request(case)
    harness = GroundedInvestigatorHarnessV1(
        external_enabled=True,
        provider=FakeGroundedInvestigatorProvider([successful_result(request)]),
        projector=ProviderPrivacyProjectorV1(catalog=load_catalog()),
        token_guard=ProviderTokenGuard(counter=QuarterCharacterTokenCounter()),
        pricing=ProviderPricing(
            input_per_million_usd=Decimal("2"),
            output_per_million_usd=Decimal("12"),
        ),
        budget_guard=budget,
        admission=ExternalProviderAdmissionController(),
        circuit_breaker=ProviderCircuitBreaker(),
        safety_id_key=TEST_SAFETY_KEY,
    )
    outcome = _run(harness)

    assert outcome.external_wording_accepted is True
    assert budget.spent_usd == Decimal("0.00224")


def test_constructor_bounds_and_fallback_latency() -> None:
    common = {
        "external_enabled": False,
        "provider": None,
        "projector": ProviderPrivacyProjectorV1(catalog=load_catalog()),
        "token_guard": ProviderTokenGuard(counter=QuarterCharacterTokenCounter()),
        "pricing": ProviderPricing(Decimal("2"), Decimal("12")),
        "budget_guard": ProviderBudgetGuard(monthly_ceiling_usd=Decimal(0)),
        "admission": ExternalProviderAdmissionController(),
        "circuit_breaker": ProviderCircuitBreaker(),
        "safety_id_key": TEST_SAFETY_KEY,
    }
    with pytest.raises(ValueError, match="six seconds"):
        GroundedInvestigatorHarnessV1(**common, hard_deadline_seconds=7)
    with pytest.raises(ValueError, match="zero or one"):
        GroundedInvestigatorHarnessV1(**common, maximum_retries=2)
    with pytest.raises(ValueError, match="at least 32 bytes"):
        GroundedInvestigatorHarnessV1(
            **(common | {"safety_id_key": SecretStr("short")})
        )

    harness = GroundedInvestigatorHarnessV1(**common)
    case = grounded_case()

    async def invoke_disabled():
        return await harness.generate(
            context=case.context,
            plan=case.plan,
            deterministic_response=case.response,
            follow_ups=case.response.suggested_follow_ups,
            custom_question=None,
            owner_scope="owner",
            owner_kind=OwnerScopeKindV1.ANONYMOUS_SESSION,
            analysis_scope="analysis",
        )

    async def benchmark_disabled() -> list[float]:
        measured: list[float] = []
        for _ in range(100):
            started = perf_counter()
            outcome = await invoke_disabled()
            measured.append((perf_counter() - started) * 1_000)
            assert outcome.fallback_reason is ProviderFallbackReasonV1.PROVIDER_DISABLED
        return measured

    samples = asyncio.run(benchmark_disabled())
    samples.sort()
    assert samples[94] <= 3.0


def test_provider_payload_and_safe_metric_round_trip_are_json_only() -> None:
    case = grounded_case(intent=InvestigatorIntentV2.WHAT_ATTACKER_WANTS)
    request = projected_request(case)
    generation = valid_generation(request)

    assert json.loads(request.model_dump_json())["risk_level"] == request.risk_level
    assert json.loads(generation.model_dump_json())["answer"] == generation.answer

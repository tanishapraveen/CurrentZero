"""Deterministic cost, rate, token, concurrency, and circuit controls."""

from __future__ import annotations

import asyncio
from decimal import Decimal

import pytest
from backend.tests.grounded_ai_test_support import (
    QuarterCharacterTokenCounter,
    grounded_case,
    projected_request,
)

from security_analyzer_v1.education.investigator_v2.grounded_ai.controls import (
    ExternalProviderAdmissionController,
    ProviderBudgetGuard,
    ProviderCircuitBreaker,
    ProviderControlError,
    ProviderPricing,
    ProviderTokenGuard,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.protocol import (
    FakeGroundedInvestigatorProvider,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.schemas import (
    OwnerScopeKindV1,
    ProviderCallResultV1,
    ProviderCallStatusV1,
    ProviderCircuitStateV1,
    ProviderFallbackReasonV1,
    ProviderInvocationV1,
)
from security_analyzer_v1.education.investigator_v2.schemas import (
    ExplanationDepthV2,
)


class MutableClock:
    def __init__(self) -> None:
        self.value = 0.0

    def __call__(self) -> float:
        return self.value


def _assert_control_reason(
    captured: pytest.ExceptionInfo[ProviderControlError],
    reason: ProviderFallbackReasonV1,
) -> None:
    assert captured.value.reason is reason


def test_token_guard_enforces_input_and_depth_specific_output_limits() -> None:
    request = projected_request(grounded_case())
    counter = QuarterCharacterTokenCounter()
    count = ProviderTokenGuard(counter=counter).require_request_within_limit(request)
    assert 0 < count <= 2_000

    blocked = ProviderTokenGuard(counter=counter, maximum_input_tokens=1)
    with pytest.raises(ProviderControlError) as input_error:
        blocked.require_request_within_limit(request)
    _assert_control_reason(input_error, ProviderFallbackReasonV1.TOKEN_LIMIT)

    guard = ProviderTokenGuard(counter=counter)
    assert (
        guard.require_output_within_limit(
            value="a" * 1_200,
            depth=ExplanationDepthV2.SIMPLE,
        )
        == 300
    )
    with pytest.raises(ProviderControlError) as output_error:
        guard.require_output_within_limit(
            value="a" * 1_204,
            depth=ExplanationDepthV2.SIMPLE,
        )
    _assert_control_reason(output_error, ProviderFallbackReasonV1.TOKEN_LIMIT)
    with pytest.raises(ValueError, match="positive"):
        ProviderTokenGuard(counter=counter, maximum_input_tokens=0)


def test_pricing_is_decimal_configured_and_rejects_invalid_counts() -> None:
    pricing = ProviderPricing(
        input_per_million_usd=Decimal("2"),
        output_per_million_usd=Decimal("12"),
    )

    assert pricing.estimate(input_tokens=1_000, output_tokens=500) == Decimal("0.008")
    with pytest.raises(ValueError, match="cannot be negative"):
        ProviderPricing(
            input_per_million_usd=Decimal("-1"),
            output_per_million_usd=Decimal("1"),
        )
    with pytest.raises(ValueError, match="cannot be negative"):
        pricing.estimate(input_tokens=-1, output_tokens=1)


def test_budget_guard_defaults_can_hard_stop_and_reservations_do_not_overshoot() -> (
    None
):
    disabled = ProviderBudgetGuard(monthly_ceiling_usd=Decimal(0))
    assert disabled.hard_disabled is True
    with pytest.raises(ProviderControlError) as zero_budget:
        disabled.authorize(Decimal("0.001"))
    _assert_control_reason(zero_budget, ProviderFallbackReasonV1.COST_GUARD)

    guard = ProviderBudgetGuard(monthly_ceiling_usd=Decimal("10"))
    first = guard.authorize(Decimal("8"))
    assert first.alert_threshold_reached is True
    with pytest.raises(ProviderControlError) as stop_threshold:
        guard.authorize(Decimal("1.5"))
    _assert_control_reason(stop_threshold, ProviderFallbackReasonV1.COST_GUARD)
    guard.release(first)
    reservation = guard.authorize(Decimal("1"))
    guard.settle(reservation, actual_cost_usd=Decimal("10"))
    assert guard.spent_usd == Decimal("10")
    assert guard.hard_disabled is True
    with pytest.raises(ValueError, match="already-settled"):
        guard.settle(reservation, actual_cost_usd=Decimal("1"))


def test_budget_guard_validates_ceiling_cost_and_unknown_release_is_safe() -> None:
    with pytest.raises(ValueError, match="cannot be negative"):
        ProviderBudgetGuard(monthly_ceiling_usd=Decimal("-1"))
    guard = ProviderBudgetGuard(monthly_ceiling_usd=Decimal("1"))
    with pytest.raises(ValueError, match="cannot be negative"):
        guard.authorize(Decimal("-0.1"))
    reservation = guard.authorize(Decimal("0.1"))
    with pytest.raises(ValueError, match="cannot be negative"):
        guard.settle(reservation, actual_cost_usd=Decimal("-0.1"))
    guard.release(reservation)
    guard.release(reservation)


def test_rate_limits_enforce_analysis_owner_and_daily_windows() -> None:
    clock = MutableClock()
    admission = ExternalProviderAdmissionController(clock=clock)
    for _ in range(3):
        admission.check_rate(
            analysis_scope="analysis-a",
            owner_scope="owner-a",
            owner_kind=OwnerScopeKindV1.ANONYMOUS_SESSION,
        )
    with pytest.raises(ProviderControlError) as owner_minute:
        admission.check_rate(
            analysis_scope="analysis-a",
            owner_scope="owner-a",
            owner_kind=OwnerScopeKindV1.ANONYMOUS_SESSION,
        )
    _assert_control_reason(owner_minute, ProviderFallbackReasonV1.RATE_GUARD)

    clock.value = 61
    admission.check_rate(
        analysis_scope="analysis-a",
        owner_scope="owner-a",
        owner_kind=OwnerScopeKindV1.ANONYMOUS_SESSION,
    )
    admission.check_rate(
        analysis_scope="analysis-a",
        owner_scope="owner-a",
        owner_kind=OwnerScopeKindV1.ANONYMOUS_SESSION,
    )
    with pytest.raises(ProviderControlError) as analysis_total:
        admission.check_rate(
            analysis_scope="analysis-a",
            owner_scope="owner-a",
            owner_kind=OwnerScopeKindV1.ANONYMOUS_SESSION,
        )
    _assert_control_reason(analysis_total, ProviderFallbackReasonV1.RATE_GUARD)


def test_anonymous_and_authenticated_daily_limits_differ() -> None:
    for kind, limit in (
        (OwnerScopeKindV1.ANONYMOUS_SESSION, 20),
        (OwnerScopeKindV1.AUTHENTICATED_OWNER, 50),
    ):
        admission = ExternalProviderAdmissionController()
        for index in range(limit):
            admission.check_rate(
                analysis_scope=f"analysis-{index}",
                owner_scope="owner",
                owner_kind=kind,
                now=float(index * 61),
            )
        with pytest.raises(ProviderControlError) as daily:
            admission.check_rate(
                analysis_scope="another-analysis",
                owner_scope="owner",
                owner_kind=kind,
                now=float(limit * 61),
            )
        _assert_control_reason(daily, ProviderFallbackReasonV1.RATE_GUARD)


def test_project_limit_and_concurrency_limit_are_fail_closed() -> None:
    admission = ExternalProviderAdmissionController(maximum_concurrency=1)
    for index in range(60):
        admission.check_rate(
            analysis_scope=f"analysis-{index}",
            owner_scope=f"owner-{index}",
            owner_kind=OwnerScopeKindV1.AUTHENTICATED_OWNER,
            now=0,
        )
    with pytest.raises(ProviderControlError) as project:
        admission.check_rate(
            analysis_scope="analysis-over",
            owner_scope="owner-over",
            owner_kind=OwnerScopeKindV1.AUTHENTICATED_OWNER,
            now=0,
        )
    _assert_control_reason(project, ProviderFallbackReasonV1.RATE_GUARD)

    async def exercise() -> None:
        async with admission.provider_slot():
            with pytest.raises(ProviderControlError) as concurrent:
                async with admission.provider_slot():
                    raise AssertionError("unreachable")
            _assert_control_reason(concurrent, ProviderFallbackReasonV1.RATE_GUARD)

    asyncio.run(exercise())
    with pytest.raises(ValueError, match="positive"):
        ExternalProviderAdmissionController(maximum_concurrency=0)


def test_circuit_opens_after_five_failures_and_recovers_with_one_probe() -> None:
    clock = MutableClock()
    circuit = ProviderCircuitBreaker(clock=clock, open_seconds=60)
    for _ in range(5):
        assert circuit.before_call() is False
        circuit.record_failure(half_open_probe=False)
    assert circuit.state is ProviderCircuitStateV1.OPEN
    with pytest.raises(ProviderControlError) as still_open:
        circuit.before_call()
    _assert_control_reason(still_open, ProviderFallbackReasonV1.CIRCUIT_OPEN)

    clock.value = 61
    assert circuit.before_call() is True
    with pytest.raises(ProviderControlError) as second_probe:
        circuit.before_call()
    _assert_control_reason(second_probe, ProviderFallbackReasonV1.CIRCUIT_OPEN)
    circuit.record_success(half_open_probe=True)
    assert circuit.state is ProviderCircuitStateV1.CLOSED


def test_circuit_opens_at_twenty_percent_recent_failure_rate() -> None:
    circuit = ProviderCircuitBreaker()
    for index in range(20):
        probe = circuit.before_call()
        if index in {1, 6, 11, 19}:
            circuit.record_failure(half_open_probe=probe)
        else:
            circuit.record_success(half_open_probe=probe)
    assert circuit.state is ProviderCircuitStateV1.OPEN
    with pytest.raises(ValueError, match="positive"):
        ProviderCircuitBreaker(open_seconds=0)


def test_fake_provider_is_scripted_and_has_no_hidden_fallback_input() -> None:
    result = ProviderCallResultV1(status=ProviderCallStatusV1.REFUSAL)
    with pytest.raises(ValueError, match="requires at least one"):
        FakeGroundedInvestigatorProvider([])
    with pytest.raises(ValueError, match="must match"):
        FakeGroundedInvestigatorProvider([result], delays=[-1])

    request = projected_request(grounded_case())
    invocation = ProviderInvocationV1(
        request=request,
        safety_identifier="sid1_" + "a" * 43,
        maximum_output_tokens=300,
    )
    provider = FakeGroundedInvestigatorProvider([result])
    assert asyncio.run(provider.generate(invocation)) == result
    assert asyncio.run(provider.generate(invocation)) == result
    assert provider.calls == 2
    assert provider.last_request_id == str(request.request_id)

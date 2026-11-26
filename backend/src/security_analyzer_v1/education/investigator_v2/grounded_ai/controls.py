"""Local token, rate, budget, concurrency, and circuit-breaker controls."""

from __future__ import annotations

import asyncio
from collections import deque
from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager
from dataclasses import dataclass
from decimal import Decimal
from threading import Lock
from time import monotonic
from typing import Protocol
from uuid import UUID, uuid4

from security_analyzer_v1.education.investigator_v2.grounded_ai.prompt import (
    build_prompt_bundle,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.schemas import (
    GroundedInvestigatorRequestV1,
    OwnerScopeKindV1,
    ProviderCircuitStateV1,
    ProviderFallbackReasonV1,
)
from security_analyzer_v1.education.investigator_v2.schemas import (
    ExplanationDepthV2,
)

OUTPUT_TOKEN_LIMITS: dict[ExplanationDepthV2, int] = {
    ExplanationDepthV2.SIMPLE: 300,
    ExplanationDepthV2.DETAILED: 500,
    ExplanationDepthV2.TECHNICAL: 700,
}


class ProviderControlError(RuntimeError):
    def __init__(self, reason: ProviderFallbackReasonV1) -> None:
        super().__init__(reason.value)
        self.reason = reason


class ProviderTokenCounter(Protocol):
    def count_text(self, value: str) -> int:
        """Return a safe token count for the frozen provider/model encoding."""


class ConservativeCharacterTokenCounter:
    """Offline upper bound; a reviewed model tokenizer may replace it in 5B-1B."""

    def count_text(self, value: str) -> int:
        return len(value)


class ProviderTokenGuard:
    def __init__(
        self,
        *,
        counter: ProviderTokenCounter,
        maximum_input_tokens: int = 2_000,
    ) -> None:
        if maximum_input_tokens <= 0:
            raise ValueError("maximum provider input tokens must be positive")
        self._counter = counter
        self.maximum_input_tokens = maximum_input_tokens

    def count_request(self, request: GroundedInvestigatorRequestV1) -> int:
        prompt = build_prompt_bundle(request)
        return self._counter.count_text(prompt.model_dump_json())

    def require_request_within_limit(
        self,
        request: GroundedInvestigatorRequestV1,
    ) -> int:
        count = self.count_request(request)
        if count > self.maximum_input_tokens:
            raise ProviderControlError(ProviderFallbackReasonV1.TOKEN_LIMIT)
        return count

    def require_output_within_limit(
        self,
        *,
        value: str,
        depth: ExplanationDepthV2,
    ) -> int:
        count = self._counter.count_text(value)
        if count > OUTPUT_TOKEN_LIMITS[depth]:
            raise ProviderControlError(ProviderFallbackReasonV1.TOKEN_LIMIT)
        return count


@dataclass(frozen=True, slots=True)
class ProviderPricing:
    input_per_million_usd: Decimal
    output_per_million_usd: Decimal

    def __post_init__(self) -> None:
        if self.input_per_million_usd < 0 or self.output_per_million_usd < 0:
            raise ValueError("provider pricing cannot be negative")

    def estimate(self, *, input_tokens: int, output_tokens: int) -> Decimal:
        if input_tokens < 0 or output_tokens < 0:
            raise ValueError("token counts cannot be negative")
        million = Decimal(1_000_000)
        return (
            Decimal(input_tokens) * self.input_per_million_usd
            + Decimal(output_tokens) * self.output_per_million_usd
        ) / million


@dataclass(frozen=True, slots=True)
class BudgetReservation:
    reservation_id: UUID
    estimated_cost_usd: Decimal
    alert_threshold_reached: bool


class ProviderBudgetGuard:
    """Concurrency-safe local reservations prevent parallel budget overshoot."""

    def __init__(self, *, monthly_ceiling_usd: Decimal) -> None:
        if monthly_ceiling_usd < 0:
            raise ValueError("monthly provider budget cannot be negative")
        self._ceiling = monthly_ceiling_usd
        self._spent = Decimal(0)
        self._reserved: dict[UUID, Decimal] = {}
        self._lock = Lock()

    def authorize(self, estimated_cost_usd: Decimal) -> BudgetReservation:
        if estimated_cost_usd < 0:
            raise ValueError("estimated provider cost cannot be negative")
        with self._lock:
            if self._ceiling == 0 or self._spent >= self._ceiling:
                raise ProviderControlError(ProviderFallbackReasonV1.COST_GUARD)
            projected = self._spent + sum(self._reserved.values()) + estimated_cost_usd
            ratio = projected / self._ceiling
            if ratio >= Decimal("0.95"):
                raise ProviderControlError(ProviderFallbackReasonV1.COST_GUARD)
            reservation = BudgetReservation(
                reservation_id=uuid4(),
                estimated_cost_usd=estimated_cost_usd,
                alert_threshold_reached=ratio >= Decimal("0.80"),
            )
            self._reserved[reservation.reservation_id] = estimated_cost_usd
            return reservation

    def settle(
        self,
        reservation: BudgetReservation,
        *,
        actual_cost_usd: Decimal,
    ) -> None:
        if actual_cost_usd < 0:
            raise ValueError("actual provider cost cannot be negative")
        with self._lock:
            if self._reserved.pop(reservation.reservation_id, None) is None:
                raise ValueError("unknown or already-settled budget reservation")
            self._spent += actual_cost_usd

    def release(self, reservation: BudgetReservation) -> None:
        with self._lock:
            self._reserved.pop(reservation.reservation_id, None)

    @property
    def spent_usd(self) -> Decimal:
        with self._lock:
            return self._spent

    @property
    def hard_disabled(self) -> bool:
        with self._lock:
            return self._ceiling == 0 or self._spent >= self._ceiling


@dataclass(slots=True)
class _RateWindow:
    count: int
    started_at: float


class ExternalProviderAdmissionController:
    def __init__(
        self,
        *,
        clock: Callable[[], float] = monotonic,
        maximum_concurrency: int = 10,
        capacity: int = 50_000,
    ) -> None:
        if maximum_concurrency <= 0 or capacity <= 0:
            raise ValueError("provider admission bounds must be positive")
        self._clock = clock
        self._capacity = capacity
        self._windows: dict[tuple[str, str], _RateWindow] = {}
        self._window_lock = Lock()
        self._active = 0
        self._maximum_concurrency = maximum_concurrency
        self._active_lock = asyncio.Lock()

    def check_rate(
        self,
        *,
        analysis_scope: str,
        owner_scope: str,
        owner_kind: OwnerScopeKindV1,
        now: float | None = None,
    ) -> None:
        current = self._clock() if now is None else now
        daily_limit = 20 if owner_kind is OwnerScopeKindV1.ANONYMOUS_SESSION else 50
        limits = (
            ("analysis_total", analysis_scope, 5, 86_400),
            ("owner_minute", owner_scope, 3, 60),
            ("owner_daily", owner_scope, daily_limit, 86_400),
            ("project_minute", "project", 60, 60),
        )
        with self._window_lock:
            self._cleanup(current)
            pending: list[tuple[tuple[str, str], _RateWindow]] = []
            for purpose, subject, limit, seconds in limits:
                key = (purpose, subject)
                window = self._windows.get(key)
                if window is None or current - window.started_at >= seconds:
                    window = _RateWindow(count=0, started_at=current)
                if window.count >= limit:
                    raise ProviderControlError(ProviderFallbackReasonV1.RATE_GUARD)
                pending.append((key, window))
            for key, window in pending:
                window.count += 1
                self._windows[key] = window
            while len(self._windows) > self._capacity:
                self._windows.pop(next(iter(self._windows)))

    @asynccontextmanager
    async def provider_slot(self) -> AsyncIterator[None]:
        async with self._active_lock:
            if self._active >= self._maximum_concurrency:
                raise ProviderControlError(ProviderFallbackReasonV1.RATE_GUARD)
            self._active += 1
        try:
            yield
        finally:
            async with self._active_lock:
                self._active -= 1

    def _cleanup(self, now: float) -> None:
        periods = {
            "analysis_total": 86_400,
            "owner_minute": 60,
            "owner_daily": 86_400,
            "project_minute": 60,
        }
        expired = [
            key
            for key, window in self._windows.items()
            if now - window.started_at >= periods[key[0]]
        ]
        for key in expired:
            del self._windows[key]


class ProviderCircuitBreaker:
    def __init__(
        self,
        *,
        clock: Callable[[], float] = monotonic,
        open_seconds: float = 60.0,
    ) -> None:
        if open_seconds <= 0:
            raise ValueError("circuit open period must be positive")
        self._clock = clock
        self._open_seconds = open_seconds
        self._state = ProviderCircuitStateV1.CLOSED
        self._opened_at = 0.0
        self._half_open_probe_active = False
        self._consecutive_failures = 0
        self._recent: deque[bool] = deque(maxlen=20)
        self._lock = Lock()

    def before_call(self) -> bool:
        """Return whether this request is the sole half-open probe."""

        with self._lock:
            now = self._clock()
            if self._state is ProviderCircuitStateV1.OPEN:
                if now - self._opened_at < self._open_seconds:
                    raise ProviderControlError(ProviderFallbackReasonV1.CIRCUIT_OPEN)
                self._state = ProviderCircuitStateV1.HALF_OPEN
            if self._state is ProviderCircuitStateV1.HALF_OPEN:
                if self._half_open_probe_active:
                    raise ProviderControlError(ProviderFallbackReasonV1.CIRCUIT_OPEN)
                self._half_open_probe_active = True
                return True
            return False

    def record_success(self, *, half_open_probe: bool) -> None:
        with self._lock:
            self._recent.append(True)
            self._consecutive_failures = 0
            if half_open_probe:
                self._state = ProviderCircuitStateV1.CLOSED
                self._half_open_probe_active = False

    def record_failure(self, *, half_open_probe: bool) -> None:
        with self._lock:
            self._recent.append(False)
            self._consecutive_failures += 1
            failure_threshold_reached = len(
                self._recent
            ) == self._recent.maxlen and self._recent.count(False) * 5 >= len(
                self._recent
            )
            if (
                half_open_probe
                or self._consecutive_failures >= 5
                or failure_threshold_reached
            ):
                self._state = ProviderCircuitStateV1.OPEN
                self._opened_at = self._clock()
                self._half_open_probe_active = False

    @property
    def state(self) -> ProviderCircuitStateV1:
        with self._lock:
            return self._state

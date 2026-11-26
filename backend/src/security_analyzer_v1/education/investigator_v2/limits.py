"""Bounded local admission for the default-off deterministic capability."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager
from dataclasses import dataclass
from threading import Lock
from time import monotonic


class InvestigatorLimitError(RuntimeError):
    def __init__(self, *, code: str, retry_after: int) -> None:
        super().__init__(code)
        self.code = code
        self.retry_after = retry_after


@dataclass(slots=True)
class _Window:
    count: int
    started_at: float


class InvestigatorAdmissionController:
    """Process-local review-mode limits; production activation remains blocked."""

    def __init__(
        self,
        *,
        clock: Callable[[], float] = monotonic,
        capacity: int = 20_000,
    ) -> None:
        self._clock = clock
        self._capacity = capacity
        self._windows: dict[tuple[str, str], _Window] = {}
        self._window_lock = Lock()
        self._active: set[str] = set()
        self._active_lock = asyncio.Lock()

    def check_rate(
        self,
        *,
        owner_key: str,
        analysis_key: str,
        custom: bool,
        now: float | None = None,
    ) -> None:
        current = self._clock() if now is None else now
        limits = [
            ("analysis_minute", analysis_key, 6, 60),
            ("analysis_window", analysis_key, 30, 900),
            ("owner_window", owner_key, 60, 900),
        ]
        if custom:
            limits.append(("custom_daily", analysis_key, 10, 86_400))
        with self._window_lock:
            self._cleanup(current)
            for purpose, subject, limit, seconds in limits:
                key = (purpose, subject)
                window = self._windows.get(key)
                if window is None or current - window.started_at >= seconds:
                    window = _Window(count=0, started_at=current)
                    self._windows[key] = window
                if window.count >= limit:
                    remaining = seconds - (current - window.started_at)
                    raise InvestigatorLimitError(
                        code="investigator_rate_limited",
                        retry_after=max(1, int(remaining) + 1),
                    )
            for purpose, subject, _limit, _seconds in limits:
                self._windows[(purpose, subject)].count += 1
            while len(self._windows) > self._capacity:
                self._windows.pop(next(iter(self._windows)))

    @asynccontextmanager
    async def one_active(self, key: str) -> AsyncIterator[None]:
        async with self._active_lock:
            if key in self._active:
                raise InvestigatorLimitError(
                    code="investigator_request_active",
                    retry_after=1,
                )
            self._active.add(key)
        try:
            yield
        finally:
            async with self._active_lock:
                self._active.discard(key)

    def _cleanup(self, now: float) -> None:
        periods = {
            "analysis_minute": 60,
            "analysis_window": 900,
            "owner_window": 900,
            "custom_daily": 86_400,
        }
        expired = [
            key
            for key, window in self._windows.items()
            if now - window.started_at >= periods[key[0]]
        ]
        for key in expired:
            del self._windows[key]

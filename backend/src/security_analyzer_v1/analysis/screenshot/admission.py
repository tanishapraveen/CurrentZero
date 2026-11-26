"""In-memory owner/session rate and one-shot OCR capacity admission."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass
from threading import Lock
from time import monotonic

from security_analyzer_v1.analysis.screenshot.limits import (
    MAX_ACTIVE_OCR_WORKERS,
    MAX_WAITING_OCR_REQUESTS,
    NORMAL_PROCESSING_DEADLINE_SECONDS,
)


class ScreenshotAdmissionError(RuntimeError):
    def __init__(self, *, code: str, message: str, retry_after: int) -> None:
        super().__init__(message)
        self.code = code
        self.safe_message = message
        self.retry_after = retry_after


@dataclass(slots=True)
class _Bucket:
    tokens: float
    updated_at: float


class ScreenshotAdmissionController:
    """Five/minute token bucket (burst two) plus two active/four waiting."""

    def __init__(self, *, rate_capacity: int = 10_000) -> None:
        self._buckets: dict[str, _Bucket] = {}
        self._rate_capacity = rate_capacity
        self._bucket_lock = Lock()
        self._condition = asyncio.Condition()
        self._active = 0
        self._waiting = 0

    def check_rate(self, owner_key: str, *, now: float | None = None) -> None:
        current = monotonic() if now is None else now
        refill_rate = 5 / 60
        with self._bucket_lock:
            bucket = self._buckets.get(owner_key)
            if bucket is None:
                # An idle bucket has fully refilled after 24 seconds. Expiring
                # it after a minute preserves the existing burst/rate contract.
                self._buckets = {
                    key: value
                    for key, value in self._buckets.items()
                    if current - value.updated_at < 60
                }
                if len(self._buckets) >= self._rate_capacity:
                    raise ScreenshotAdmissionError(
                        code="analysis_capacity_reached",
                        message="Screenshot analysis is busy. Try again shortly.",
                        retry_after=60,
                    )
                bucket = _Bucket(tokens=2, updated_at=current)
                self._buckets[owner_key] = bucket
            elapsed = max(current - bucket.updated_at, 0)
            bucket.tokens = min(2, bucket.tokens + elapsed * refill_rate)
            bucket.updated_at = current
            if bucket.tokens < 1:
                retry_after = max(1, int((1 - bucket.tokens) / refill_rate) + 1)
                raise ScreenshotAdmissionError(
                    code="screenshot_rate_limit_reached",
                    message="Screenshot analysis is temporarily rate-limited.",
                    retry_after=retry_after,
                )
            bucket.tokens -= 1

    @asynccontextmanager
    async def admit_capacity(self) -> AsyncIterator[None]:
        admitted = False
        async with self._condition:
            if self._active < MAX_ACTIVE_OCR_WORKERS:
                self._active += 1
                admitted = True
            elif self._waiting >= MAX_WAITING_OCR_REQUESTS:
                raise ScreenshotAdmissionError(
                    code="analysis_capacity_reached",
                    message="Screenshot analysis is at capacity. Try again shortly.",
                    retry_after=5,
                )
            else:
                self._waiting += 1
                deadline = monotonic() + NORMAL_PROCESSING_DEADLINE_SECONDS
                try:
                    while self._active >= MAX_ACTIVE_OCR_WORKERS:
                        remaining = deadline - monotonic()
                        if remaining <= 0:
                            raise ScreenshotAdmissionError(
                                code="analysis_capacity_reached",
                                message=(
                                    "Screenshot analysis is at capacity. Try again "
                                    "shortly."
                                ),
                                retry_after=5,
                            )
                        try:
                            await asyncio.wait_for(
                                self._condition.wait(), timeout=remaining
                            )
                        except TimeoutError as error:
                            raise ScreenshotAdmissionError(
                                code="analysis_capacity_reached",
                                message=(
                                    "Screenshot analysis is at capacity. Try again "
                                    "shortly."
                                ),
                                retry_after=5,
                            ) from error
                    self._active += 1
                    admitted = True
                finally:
                    self._waiting -= 1
        try:
            yield
        finally:
            if admitted:
                async with self._condition:
                    self._active -= 1
                    self._condition.notify(1)

"""Narrow provider protocol and deterministic in-memory fake."""

from __future__ import annotations

import asyncio
from collections import deque
from typing import Protocol, runtime_checkable

from security_analyzer_v1.education.investigator_v2.grounded_ai.schemas import (
    ProviderCallResultV1,
    ProviderInvocationV1,
)


@runtime_checkable
class GroundedInvestigatorProvider(Protocol):
    async def generate(
        self,
        request: ProviderInvocationV1,
    ) -> ProviderCallResultV1:
        """Return one typed provider result without changing detector state."""


class FakeGroundedInvestigatorProvider:
    """Scripted provider with no socket, SDK, credential, or network dependency."""

    def __init__(
        self,
        results: list[ProviderCallResultV1],
        *,
        delays: list[float] | None = None,
    ) -> None:
        if not results:
            raise ValueError("the fake provider requires at least one result")
        delay_values = delays or [0.0] * len(results)
        if len(delay_values) != len(results) or any(
            value < 0 for value in delay_values
        ):
            raise ValueError(
                "fake-provider delays must match results and be non-negative"
            )
        self._results = deque(results)
        self._delays = deque(delay_values)
        self.calls = 0
        self.last_request_id: str | None = None

    async def generate(
        self,
        request: ProviderInvocationV1,
    ) -> ProviderCallResultV1:
        self.calls += 1
        self.last_request_id = str(request.request.request_id)
        delay = self._delays.popleft()
        if delay:
            await asyncio.sleep(delay)
        result = self._results.popleft()
        if not self._results:
            self._results.append(result)
            self._delays.append(0.0)
        return result

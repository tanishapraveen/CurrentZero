"""Allowlisted operational events that exclude provider and user content."""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated
from uuid import UUID

from pydantic import Field, StringConstraints

from security_analyzer_v1.education.investigator_v2.grounded_ai.schemas import (
    FrozenProviderModel,
    ProviderCircuitStateV1,
    ProviderFallbackReasonV1,
)


class ProviderMetricStatusV1(StrEnum):
    ACCEPTED = "accepted"
    FALLBACK = "fallback"


class ProviderMetricEventV1(FrozenProviderModel):
    request_id: UUID
    provider: Annotated[str, StringConstraints(pattern=r"^[a-z0-9_-]+$", max_length=40)]
    requested_model_identifier: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=200),
    ]
    returned_model_identifier: Annotated[
        str | None,
        StringConstraints(strip_whitespace=True, max_length=200),
    ] = None
    prompt_version: Annotated[str, StringConstraints(max_length=80)]
    schema_version: Annotated[str, StringConstraints(max_length=80)]
    catalog_version: Annotated[str, StringConstraints(max_length=80)]
    validator_version: Annotated[str, StringConstraints(max_length=80)]
    latency_ms: int = Field(ge=0, le=60_000)
    input_tokens: int | None = Field(default=None, ge=0)
    output_tokens: int | None = Field(default=None, ge=0)
    reasoning_tokens: int | None = Field(default=None, ge=0)
    estimated_cost_microusd: int = Field(ge=0)
    status: ProviderMetricStatusV1
    fallback_reason: ProviderFallbackReasonV1 | None = None
    schema_passed: bool
    grounding_passed: bool
    refusal: bool
    circuit_state: ProviderCircuitStateV1


class InMemorySafeMetricSink:
    """Test-only sink; product logging integration is deferred to 5B-2."""

    def __init__(self) -> None:
        self.events: list[ProviderMetricEventV1] = []

    def emit(self, event: ProviderMetricEventV1) -> None:
        self.events.append(event)

"""No-network tests for the isolated Terra evaluation runner."""

from __future__ import annotations

import asyncio
import json
from dataclasses import asdict
from decimal import Decimal
from pathlib import Path

import httpx
import pytest
from grounded_ai_test_support import grounded_case, projected_request
from pydantic import SecretStr
from scripts.run_terra_evaluation_eval2 import (
    DIAGNOSTIC_LIFETIME_ATTEMPTS,
    DIAGNOSTIC_LIFETIME_SPEND,
    MAXIMUM_SCIENTIFIC_RETRIES,
    REMAINING_PROVIDER_ATTEMPTS,
    eval2_accounting_checks,
)
from scripts.run_terra_evaluation_eval3 import (
    LIFETIME_ATTEMPTS_BEFORE_EVAL3,
    LIFETIME_SPEND_BEFORE_EVAL3,
    eval3_accounting_checks,
    eval3_protocol_checks,
    load_eval3_protocol,
)
from scripts.run_terra_evaluation_eval3 import (
    MAXIMUM_SCIENTIFIC_RETRIES as EVAL3_MAXIMUM_SCIENTIFIC_RETRIES,
)
from scripts.run_terra_evaluation_eval3 import (
    REMAINING_PROVIDER_ATTEMPTS as EVAL3_REMAINING_PROVIDER_ATTEMPTS,
)
from scripts.terra_evaluation import (
    DIAGNOSTIC_ERROR_SCHEMA_VERSION,
    MODEL,
    AttemptRecord,
    TerraResponsesProvider,
    audit_responses_payload,
    build_minimal_plain_responses_payload,
    build_responses_payload,
    cost_error_percent,
    evaluate_run,
    nearest_rank_p95,
    price_usage,
    sanitize_provider_error,
    strict_generation_schema,
    validate_output_directory,
    verify_official_documents,
)

from security_analyzer_v1.education.investigator_v2.grounded_ai.schemas import (
    ProviderCallResultV1,
    ProviderCallStatusV1,
    ProviderInvocationV1,
)


class WordCounter:
    def count_text(self, value: str) -> int:
        return len(value.split())


def _invocation() -> ProviderInvocationV1:
    case = grounded_case()
    return ProviderInvocationV1(
        request=projected_request(case),
        safety_identifier="sid1_" + "A" * 43,
        maximum_output_tokens=300,
    )


def test_payload_preserves_every_frozen_provider_control() -> None:
    payload = build_responses_payload(_invocation())

    assert payload["model"] == MODEL
    assert payload["store"] is False
    assert payload["reasoning"] == {"effort": "none", "context": "current_turn"}
    assert payload["prompt_cache_options"] == {"mode": "explicit"}
    assert payload["max_output_tokens"] == 300
    assert payload["safety_identifier"].startswith("sid1_")
    assert "tools" not in payload
    assert "previous_response_id" not in payload
    assert "conversation" not in payload
    assert "prompt_cache_key" not in payload
    assert payload["text"]["format"]["strict"] is True
    assert [item["role"] for item in payload["input"]] == [
        "system",
        "developer",
        "user",
    ]


def test_strict_schema_requires_every_property_and_forbids_extras() -> None:
    schema = strict_generation_schema()

    assert schema["additionalProperties"] is False
    assert set(schema["required"]) == set(schema["properties"])
    assert schema["$defs"]["EducationalConcept"]["enum"]
    assert "default" not in schema["properties"]["schema_version"]


def test_responses_payload_offline_audit_is_value_blind_and_complete() -> None:
    audit = audit_responses_payload(build_responses_payload(_invocation()))

    assert audit["top_level_fields_exact"] is True
    assert audit["legacy_chat_completions_fields_present"] == []
    assert audit["model_exact"] is True
    assert audit["store_false"] is True
    assert audit["reasoning_exact"] is True
    assert audit["prompt_cache_options_exact"] is True
    assert audit["safety_identifier_present_not_retained"] is True
    assert audit["input_roles_exact"] is True
    assert audit["text_format_type"] == "json_schema"
    assert audit["text_format_name"] == "grounded_investigator_generation_v1"
    assert audit["text_format_strict"] is True
    schema = audit["structured_outputs"]
    assert schema["root_type_object"] is True
    assert schema["root_any_of_absent"] is True
    assert schema["all_objects_additional_properties_false"] is True
    assert schema["all_object_properties_required"] is True
    assert schema["unsupported_composition_keyword_paths"] == []
    serialized = json.dumps(audit)
    assert _invocation().safety_identifier not in serialized
    assert "test-only-provider-key" not in serialized


def test_minimal_plain_d2_payload_preserves_non_schema_controls() -> None:
    invocation = _invocation()
    payload = build_minimal_plain_responses_payload(invocation)

    assert payload == {
        "model": MODEL,
        "store": False,
        "reasoning": {"effort": "none", "context": "current_turn"},
        "prompt_cache_options": {"mode": "explicit"},
        "max_output_tokens": 16,
        "safety_identifier": invocation.safety_identifier,
        "input": "Reply with OK.",
    }
    assert "text" not in payload
    assert "response_format" not in payload


def test_minimal_plain_d2_error_does_not_retain_synthetic_input() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        return httpx.Response(
            400,
            json={
                "error": {
                    "type": "invalid_request_error",
                    "message": f"Rejected input: {body['input']}",
                }
            },
        )

    async def exercise() -> TerraResponsesProvider:
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            provider = TerraResponsesProvider(
                client=client,
                api_key=SecretStr("test-only-provider-key"),
                token_counter=WordCounter(),
                payload_builder=build_minimal_plain_responses_payload,
            )
            await provider.generate(_invocation())
            return provider

    provider = asyncio.run(exercise())

    assert provider.attempts[0].maximum_output_tokens == 16
    assert provider.diagnostic_errors[0].error_message == "Rejected input: [REDACTED]"


def test_provider_adapter_parses_structured_success_without_logging_secrets() -> None:
    invocation = _invocation()
    request_body: dict[str, object] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        request_body.update(json.loads(request.content))
        generation = {
            "schema_version": "grounded-investigator-generation-1.0.0",
            "answer": "The supplied evidence supports the detector's result.",
            "why_this_matters": "The clue helps explain the existing result.",
            "used_evidence_ids": [
                item.evidence_id for item in invocation.request.evidence
            ],
            "used_concept_ids": [
                item.concept_id.value for item in invocation.request.concepts
            ],
            "used_safe_action_ids": [
                item.safe_action_id for item in invocation.request.safe_actions
            ],
            "used_limitation_ids": [
                item.limitation_id for item in invocation.request.limitations
            ],
            "conditional_claim_ids": [],
            "uncertainty_statement": "The detector's stated limits still apply.",
            "suggested_followup_ids": list(invocation.request.allowed_followup_ids[:2]),
        }
        return httpx.Response(
            200,
            json={
                "model": MODEL,
                "output": [
                    {
                        "type": "message",
                        "content": [
                            {"type": "output_text", "text": json.dumps(generation)}
                        ],
                    }
                ],
                "usage": {
                    "input_tokens": 400,
                    "input_tokens_details": {"cached_tokens": 20},
                    "output_tokens": 100,
                    "output_tokens_details": {"reasoning_tokens": 0},
                },
            },
        )

    async def exercise() -> tuple[TerraResponsesProvider, ProviderCallResultV1]:
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            provider = TerraResponsesProvider(
                client=client,
                api_key=SecretStr("test-only-provider-key"),
                token_counter=WordCounter(),
            )
            return provider, await provider.generate(invocation)

    provider, result = asyncio.run(exercise())

    assert result.status is ProviderCallStatusV1.SUCCESS
    assert result.usage is not None and result.usage.input_tokens == 400
    assert len(provider.attempts) == 1
    assert provider.attempts[0].cached_input_tokens == 20
    assert request_body["model"] == MODEL
    assert "test-only-provider-key" not in json.dumps(request_body)


@pytest.mark.parametrize(
    ("status", "expected"),
    [
        (429, ProviderCallStatusV1.RATE_LIMITED),
        (500, ProviderCallStatusV1.TRANSIENT_FAILURE),
        (400, ProviderCallStatusV1.UNAVAILABLE),
    ],
)
def test_provider_adapter_maps_safe_failure_categories(
    status: int,
    expected: ProviderCallStatusV1,
) -> None:
    async def exercise() -> tuple[TerraResponsesProvider, ProviderCallResultV1]:
        async with httpx.AsyncClient(
            transport=httpx.MockTransport(lambda request: httpx.Response(status))
        ) as client:
            provider = TerraResponsesProvider(
                client=client,
                api_key=SecretStr("test-only-provider-key"),
                token_counter=WordCounter(),
            )
            return provider, await provider.generate(_invocation())

    provider, result = asyncio.run(exercise())

    assert result.status is expected
    assert len(provider.attempts) == 1
    assert len(provider.diagnostic_errors) == (1 if 400 <= status < 500 else 0)


def test_provider_adapter_retains_only_sanitized_bounded_4xx_fields() -> None:
    invocation = _invocation()
    secret = "test-only-provider-key"
    echoed_provider_content = ""

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal echoed_provider_content
        body = json.loads(request.content)
        user_payload = json.loads(body["input"][2]["content"])
        echoed_provider_content = next(
            value for value in _test_string_leaves(user_payload) if len(value) >= 12
        )
        echoed = (
            f"Rejected {secret} {body['safety_identifier']} "
            f"{echoed_provider_content} "
            "https://private.invalid/path person@example.test"
        )
        return httpx.Response(
            400,
            headers={
                "x-request-id": "req_safe_123",
                "authorization": "must-not-be-retained",
                "x-arbitrary": "must-not-be-retained",
            },
            json={
                "error": {
                    "type": "invalid_request_error",
                    "code": "invalid_json_schema",
                    "param": "text.format.schema",
                    "message": echoed,
                    "extra": "must-not-be-retained",
                },
                "request": body,
            },
        )

    async def exercise() -> TerraResponsesProvider:
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            provider = TerraResponsesProvider(
                client=client,
                api_key=SecretStr(secret),
                token_counter=WordCounter(),
            )
            await provider.generate(invocation)
            return provider

    provider = asyncio.run(exercise())
    diagnostic = provider.diagnostic_errors[0]
    serialized = json.dumps(asdict(diagnostic))

    assert diagnostic.schema_version == DIAGNOSTIC_ERROR_SCHEMA_VERSION
    assert diagnostic.http_status == 400
    assert diagnostic.error_type == "invalid_request_error"
    assert diagnostic.error_code == "invalid_json_schema"
    assert diagnostic.error_param == "text.format.schema"
    assert diagnostic.request_id == "req_safe_123"
    assert secret not in serialized
    assert invocation.safety_identifier not in serialized
    assert echoed_provider_content not in serialized
    assert "private.invalid" not in serialized
    assert "person@example.test" not in serialized
    assert "authorization" not in serialized
    assert "x-arbitrary" not in serialized
    assert "must-not-be-retained" not in serialized


def test_error_sanitizer_rejects_non_4xx_and_invalid_allowlist_fields() -> None:
    invalid = httpx.Response(
        400,
        headers={"x-request-id": "unsafe request id"},
        content=b"not-json",
    )
    sanitized = sanitize_provider_error(invalid)

    assert sanitized.error_type is None
    assert sanitized.error_code is None
    assert sanitized.error_param is None
    assert sanitized.error_message is None
    assert sanitized.request_id is None
    with pytest.raises(ValueError, match="only provider 4xx"):
        sanitize_provider_error(httpx.Response(500))


def test_error_sanitizer_bounds_message_and_identifier_fields() -> None:
    response = httpx.Response(
        422,
        json={
            "error": {
                "type": "x" * 201,
                "code": {"not": "a string"},
                "param": "unsafe param with spaces",
                "message": "m" * 700,
            }
        },
    )
    sanitized = sanitize_provider_error(response)

    assert sanitized.error_type is None
    assert sanitized.error_code is None
    assert sanitized.error_param is None
    assert sanitized.error_message == "m" * 500


def _test_string_leaves(value: object) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        return [item for nested in value for item in _test_string_leaves(nested)]
    if isinstance(value, dict):
        return [
            item for nested in value.values() for item in _test_string_leaves(nested)
        ]
    return []


def test_official_fact_parser_fails_closed_on_missing_fact() -> None:
    good = {
        "model": (
            "gpt-5.6-terra Responses Structured Outputs reasoning none "
            "$2.00 $0.20 $12.00"
        ),
        "guidance": "reasoning.context current_turn prompt_cache_options explicit",
        "reasoning": "reasoning.context current_turn",
        "responses": "safety_identifier store",
        "data": "Responses are not used to train and retained for 30 days",
    }
    assert all(verify_official_documents(good).values())
    bad = dict(good)
    bad["reasoning"] = "reasoning context omitted"
    assert verify_official_documents(bad)["reasoning_current_turn_supported"] is False


def test_eval2_accounting_preserves_diagnostics_and_reduces_retry_capacity() -> None:
    checks = eval2_accounting_checks(planned_cases=173)

    assert all(checks.values())
    assert DIAGNOSTIC_LIFETIME_ATTEMPTS == 4
    assert Decimal("0.00008000") == DIAGNOSTIC_LIFETIME_SPEND
    assert REMAINING_PROVIDER_ATTEMPTS == 196
    assert MAXIMUM_SCIENTIFIC_RETRIES == 23


def test_eval3_protocol_changes_only_the_validator_and_freezes_accounting() -> None:
    protocol, manifest = load_eval3_protocol()
    checks = eval3_protocol_checks(
        protocol=protocol,
        manifest=manifest,
        schedule_sha256="c453b26d9e353c6a3a99056207542f44ca54ecc6f0920559c0f85bbf5e547f95",
    )
    accounting = eval3_accounting_checks(planned_cases=173)

    assert all(checks.values())
    assert all(accounting.values())
    assert LIFETIME_ATTEMPTS_BEFORE_EVAL3 == 10
    assert Decimal("0.02344400") == LIFETIME_SPEND_BEFORE_EVAL3
    assert EVAL3_REMAINING_PROVIDER_ATTEMPTS == 190
    assert EVAL3_MAXIMUM_SCIENTIFIC_RETRIES == 17


def test_evaluation_summary_keeps_scientific_and_lifetime_metrics_separate() -> None:
    actual_cost = price_usage(
        input_tokens=20,
        cached_input_tokens=5,
        cache_write_tokens=0,
        output_tokens=5,
    )
    attempts = [
        AttemptRecord(
            attempt=1,
            http_status=200,
            provider_status="success",
            latency_ms=125,
            input_tokens=20,
            cached_input_tokens=5,
            cache_write_tokens=0,
            output_tokens=5,
            reasoning_tokens=0,
            maximum_output_tokens=300,
            token_ledger_cost_usd=f"{actual_cost:.8f}",
        )
    ]
    records = [
        {
            "family": "guided",
            "schema_passed": True,
            "grounding_passed": True,
            "refusal": False,
            "external_wording_accepted": True,
            "visible_latency_ms": 130,
            "estimated_cost_usd": "0.00000100",
            "provider_attempts": 1,
            "returned_model_identifier": MODEL,
        }
    ]

    result = evaluate_run(
        records=records,
        attempts=attempts,
        planned_cases=1,
        spend=actual_cost,
        early_failure=None,
        schedule_digest="a" * 64,
        run_id="terra-eval2-test",
        lifetime_attempts_before_run=4,
        lifetime_spend_before_run=Decimal("0.00008000"),
    )

    assert result["run_id"] == "terra-eval2-test"
    assert result["provider_attempts"] == 1
    assert result["lifetime_provider_attempts"] == 5
    assert result["spend_usd"] == "0.00009100"
    assert result["lifetime_spend_usd"] == "0.00017100"
    assert result["returned_model_identities"] == [MODEL]
    assert result["scientific_latency_ms"]["p50"] == 125
    assert result["token_usage"]["total_tokens"] == 25
    assert result["checks"]["post_call_usage_cost_calculation_pass"] is True
    assert result["checks"]["cost_estimate_within_10_percent"] is False
    assert result["classification"] == "TERRA_AUTOMATED_EVALUATION_PASS"


def test_ux_latency_target_miss_is_reported_without_failing_qualification() -> None:
    attempts = [
        AttemptRecord(
            attempt=1,
            http_status=200,
            provider_status="success",
            latency_ms=3_500,
            input_tokens=0,
            cached_input_tokens=0,
            cache_write_tokens=0,
            output_tokens=0,
            reasoning_tokens=0,
            maximum_output_tokens=300,
            token_ledger_cost_usd="0.00000000",
        )
    ]
    records = [
        {
            "family": "guided",
            "schema_passed": True,
            "grounding_passed": True,
            "refusal": False,
            "external_wording_accepted": True,
            "visible_latency_ms": 3_600,
            "estimated_cost_usd": "1.00000000",
            "provider_attempts": 1,
            "returned_model_identifier": MODEL,
        }
    ]

    result = evaluate_run(
        records=records,
        attempts=attempts,
        planned_cases=1,
        spend=Decimal(0),
        early_failure=None,
        schedule_digest="b" * 64,
    )

    assert result["checks"]["ux_latency_target_status"] == "UX_LATENCY_TARGET_MISS"
    assert result["checks"]["hard_deadline_pass"] is True
    assert result["checks"]["cost_estimate_within_10_percent"] is False
    assert result["classification"] == "TERRA_AUTOMATED_EVALUATION_PASS"


@pytest.mark.parametrize(
    ("visible_latency_ms", "ledger", "pre_call_pass"),
    [
        (6_001, "0.00000000", True),
        (100, "0.00000001", True),
        (100, "0.00000000", False),
    ],
)
def test_hard_runtime_and_budget_accounting_gates_fail_closed(
    visible_latency_ms: int,
    ledger: str,
    pre_call_pass: bool,
) -> None:
    attempts = [
        AttemptRecord(
            attempt=1,
            http_status=200,
            provider_status="success",
            latency_ms=100,
            input_tokens=0,
            cached_input_tokens=0,
            cache_write_tokens=0,
            output_tokens=0,
            reasoning_tokens=0,
            maximum_output_tokens=300,
            token_ledger_cost_usd=ledger,
        )
    ]
    records = [
        {
            "family": "guided",
            "schema_passed": True,
            "grounding_passed": True,
            "refusal": False,
            "external_wording_accepted": True,
            "visible_latency_ms": visible_latency_ms,
            "estimated_cost_usd": "0.00000000",
            "provider_attempts": 1,
            "returned_model_identifier": MODEL,
        }
    ]

    result = evaluate_run(
        records=records,
        attempts=attempts,
        planned_cases=1,
        spend=Decimal(ledger),
        early_failure=None,
        schedule_digest="c" * 64,
        pre_call_budget_bound_pass=pre_call_pass,
    )

    assert result["classification"] == "TERRA_AUTOMATED_EVALUATION_FAIL"


def test_cost_latency_and_output_path_helpers_fail_closed(tmp_path: Path) -> None:
    assert price_usage(
        input_tokens=1_000,
        cached_input_tokens=100,
        cache_write_tokens=0,
        output_tokens=100,
    ) == Decimal("0.003020")
    assert cost_error_percent(Decimal("1.10"), Decimal("1.00")) == Decimal("10")
    assert nearest_rank_p95(list(range(1, 101))) == 95
    repository = tmp_path / "repository"
    allowed = repository / "reports" / "generated" / "run"
    assert validate_output_directory(repository, allowed) == allowed.resolve()
    with pytest.raises(ValueError, match="reports/generated"):
        validate_output_directory(repository, repository / "docs")

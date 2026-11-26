"""Run only the bounded Sprint 5B-1B-D request-contract diagnostic."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
from dataclasses import asdict
from decimal import Decimal
from pathlib import Path
from typing import Any

import httpx
from pydantic import SecretStr
from security_analyzer_v1.education.catalog import load_catalog
from security_analyzer_v1.education.investigator_v2.grounded_ai.privacy import (
    derive_safety_identifier,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.projection import (
    ProviderPrivacyProjectorV1,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.schemas import (
    OwnerScopeKindV1,
    ProviderInvocationV1,
)

from scripts.terra_evaluation import (
    MAX_ATTEMPTS,
    MAX_SPEND,
    TerraResponsesProvider,
    TiktokenCounter,
    audit_responses_payload,
    build_minimal_plain_responses_payload,
    build_responses_payload,
    build_schedule,
    fetch_official_documents,
    run_preflight,
    silence_http_logging,
    validate_output_directory,
    write_json,
)

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = (
    REPOSITORY_ROOT / "reports" / "generated" / "terra_request_diagnostic_5b1b"
)
DIAGNOSTIC_RUN_SCHEMA_VERSION = "terra-request-contract-diagnostic-1.0.0"
LIFETIME_ATTEMPTS_BEFORE_DIAGNOSTIC = 1
LIFETIME_SPEND_BEFORE_DIAGNOSTIC = Decimal(0)
MAXIMUM_ADDITIONAL_DIAGNOSTIC_ATTEMPTS = 3


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    execution = parser.add_mutually_exclusive_group()
    execution.add_argument(
        "--execute-d1",
        action="store_true",
        help="Permit only reconstruction and resend of frozen case 1.",
    )
    execution.add_argument(
        "--execute-d2",
        action="store_true",
        help="Permit only the frozen minimal plain-text transport diagnostic.",
    )
    parser.add_argument("--output-directory", type=Path, default=DEFAULT_OUTPUT)
    return parser.parse_args()


def _first_invocation(*, repository_root: Path) -> ProviderInvocationV1:
    repaired, cases = build_schedule(repository_root=repository_root)
    case = cases[0]
    projected = ProviderPrivacyProjectorV1(catalog=load_catalog()).project(
        context=case.context,
        plan=case.plan,
        user_question=case.question,
        follow_ups=case.deterministic.suggested_follow_ups,
    )
    safety_key = SecretStr(os.environ["EXTERNAL_AI_SAFETY_ID_KEY"])
    safety_identifier = derive_safety_identifier(
        dedicated_key=safety_key,
        scope_kind=OwnerScopeKindV1.AUTHENTICATED_OWNER,
        internal_scope=f"synthetic-eval-owner-{case.case_id}",
    )
    safety_key = SecretStr("")
    return ProviderInvocationV1(
        request=projected,
        safety_identifier=safety_identifier,
        maximum_output_tokens=repaired.protocol.maximum_output_tokens[case.depth],
    )


async def _run_d1(
    *,
    invocation: ProviderInvocationV1,
    counter: TiktokenCounter,
) -> dict[str, Any]:
    api_key = SecretStr(os.environ["OPENAI_API_KEY"])
    timeout = httpx.Timeout(5.8, connect=3.0)
    async with httpx.AsyncClient(timeout=timeout, follow_redirects=False) as client:
        provider = TerraResponsesProvider(
            client=client,
            api_key=api_key,
            token_counter=counter,
            maximum_attempts=MAXIMUM_ADDITIONAL_DIAGNOSTIC_ATTEMPTS,
            maximum_spend_usd=MAX_SPEND - LIFETIME_SPEND_BEFORE_DIAGNOSTIC,
        )
        result = await provider.generate(invocation)
        diagnostic_errors = [asdict(item) for item in provider.diagnostic_errors]
        attempts = [asdict(item) for item in provider.attempts]
        diagnostic_spend = provider.spent_usd
        provider.clear_credential()
    api_key = SecretStr("")
    return {
        "provider_status": result.status.value,
        "returned_model_identifier_present": result.returned_model_identifier
        is not None,
        "usage_present": result.usage is not None,
        "diagnostic_errors": diagnostic_errors,
        "attempts": attempts,
        "additional_provider_attempts": len(attempts),
        "total_lifetime_provider_attempts": (
            LIFETIME_ATTEMPTS_BEFORE_DIAGNOSTIC + len(attempts)
        ),
        "diagnostic_spend_usd": f"{diagnostic_spend:.8f}",
        "total_lifetime_spend_usd": (
            f"{LIFETIME_SPEND_BEFORE_DIAGNOSTIC + diagnostic_spend:.8f}"
        ),
        "generation_discarded_not_evaluation_data": result.raw_output is not None,
    }


async def _run_d2(
    *,
    invocation: ProviderInvocationV1,
    counter: TiktokenCounter,
) -> dict[str, Any]:
    api_key = SecretStr(os.environ["OPENAI_API_KEY"])
    timeout = httpx.Timeout(5.8, connect=3.0)
    async with httpx.AsyncClient(timeout=timeout, follow_redirects=False) as client:
        provider = TerraResponsesProvider(
            client=client,
            api_key=api_key,
            token_counter=counter,
            maximum_attempts=1,
            maximum_spend_usd=MAX_SPEND - LIFETIME_SPEND_BEFORE_DIAGNOSTIC,
            payload_builder=build_minimal_plain_responses_payload,
        )
        result = await provider.generate(invocation)
        diagnostic_errors = [asdict(item) for item in provider.diagnostic_errors]
        attempts = [asdict(item) for item in provider.attempts]
        diagnostic_spend = provider.spent_usd
        provider.clear_credential()
    api_key = SecretStr("")
    return {
        "provider_status": result.status.value,
        "returned_model_identifier_present": result.returned_model_identifier
        is not None,
        "usage_present": result.usage is not None,
        "diagnostic_errors": diagnostic_errors,
        "attempts": attempts,
        "additional_provider_attempts": 1 + len(attempts),
        "total_lifetime_provider_attempts": (
            LIFETIME_ATTEMPTS_BEFORE_DIAGNOSTIC + 1 + len(attempts)
        ),
        "diagnostic_spend_usd": f"{diagnostic_spend:.8f}",
        "total_lifetime_spend_usd": (
            f"{LIFETIME_SPEND_BEFORE_DIAGNOSTIC + diagnostic_spend:.8f}"
        ),
        "generation_discarded_not_evaluation_data": result.raw_output is not None,
    }


def main() -> int:
    args = parse_args()
    silence_http_logging()
    output = validate_output_directory(REPOSITORY_ROOT, args.output_directory)
    counter = TiktokenCounter()
    documents = fetch_official_documents()
    preflight, _ = run_preflight(
        repository_root=REPOSITORY_ROOT,
        output_directory=output,
        counter=counter,
        documents=documents,
    )
    invocation = _first_invocation(repository_root=REPOSITORY_ROOT)
    audit = audit_responses_payload(build_responses_payload(invocation))
    safe_offline = {
        "schema_version": DIAGNOSTIC_RUN_SCHEMA_VERSION,
        "phase": "offline_audit",
        "preflight_passed": preflight["passed"],
        "frozen_schedule_sha256": preflight["schedule_sha256"],
        "request_audit": audit,
        "lifetime_provider_attempts_before_diagnostic": (
            LIFETIME_ATTEMPTS_BEFORE_DIAGNOSTIC
        ),
        "maximum_total_provider_attempts": MAX_ATTEMPTS,
        "maximum_additional_diagnostic_attempts": (
            MAXIMUM_ADDITIONAL_DIAGNOSTIC_ATTEMPTS
        ),
        "lifetime_spend_before_diagnostic_usd": (
            f"{LIFETIME_SPEND_BEFORE_DIAGNOSTIC:.8f}"
        ),
        "maximum_total_spend_usd": f"{MAX_SPEND:.2f}",
        "normal_product_provider_flag": "disabled",
        "synthetic_only": True,
    }
    write_json(output / "offline_request_audit.json", safe_offline)
    print(
        json.dumps(
            {
                "preflight_passed": preflight["passed"],
                "offline_request_audit_passed": all(
                    (
                        audit["top_level_fields_exact"],
                        not audit["legacy_chat_completions_fields_present"],
                        audit["model_exact"],
                        audit["store_false"],
                        audit["reasoning_exact"],
                        audit["prompt_cache_options_exact"],
                        audit["input_roles_exact"],
                        audit["structured_outputs"]["root_type_object"],
                        audit["structured_outputs"]["root_any_of_absent"],
                        audit["structured_outputs"][
                            "all_objects_additional_properties_false"
                        ],
                        audit["structured_outputs"]["all_object_properties_required"],
                        not audit["structured_outputs"][
                            "unsupported_composition_keyword_paths"
                        ],
                    )
                ),
                "provider_attempts_this_run": 0,
            },
            indent=2,
            sort_keys=True,
        )
    )
    if not preflight["passed"]:
        return 2
    if not args.execute_d1 and not args.execute_d2:
        return 0
    phase = "D1"
    if args.execute_d2:
        d1_path = output / "d1_result.json"
        if not d1_path.is_file():
            raise RuntimeError("D2 requires the completed D1 diagnostic record")
        d1 = json.loads(d1_path.read_text(encoding="utf-8"))
        if d1.get("additional_provider_attempts") != 1:
            raise RuntimeError("D1 provider-attempt accounting changed")
        phase = "D2"
        result = asyncio.run(_run_d2(invocation=invocation, counter=counter))
    else:
        result = asyncio.run(_run_d1(invocation=invocation, counter=counter))
    report = {
        "schema_version": DIAGNOSTIC_RUN_SCHEMA_VERSION,
        "phase": phase,
        "diagnostic_only_not_evaluation_data": True,
        "preflight_passed": True,
        "request_audit": audit,
        **result,
    }
    write_json(output / f"{phase.casefold()}_result.json", report)
    print(
        json.dumps(
            {
                "provider_status": report["provider_status"],
                "additional_provider_attempts": report["additional_provider_attempts"],
                "total_lifetime_provider_attempts": report[
                    "total_lifetime_provider_attempts"
                ],
                "diagnostic_spend_usd": report["diagnostic_spend_usd"],
                "sanitized_error_captured": bool(report["diagnostic_errors"]),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

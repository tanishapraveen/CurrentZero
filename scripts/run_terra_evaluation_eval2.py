"""Run the authorized Sprint 5B-1B-EVAL2 scientific Terra evaluation."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

from scripts.terra_evaluation import (
    MAX_ATTEMPTS,
    MAX_SPEND,
    TiktokenCounter,
    fetch_official_documents,
    run_evaluation,
    run_preflight,
    silence_http_logging,
    validate_output_directory,
    write_json,
)

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = (
    REPOSITORY_ROOT / "reports" / "generated" / "terra_evaluation_5b1b_eval2"
)
DIAGNOSTIC_LIFETIME_ATTEMPTS = 4
DIAGNOSTIC_LIFETIME_SPEND = Decimal("0.00008000")
PLANNED_SCIENTIFIC_CASES = 173
REMAINING_PROVIDER_ATTEMPTS = MAX_ATTEMPTS - DIAGNOSTIC_LIFETIME_ATTEMPTS
MAXIMUM_SCIENTIFIC_RETRIES = REMAINING_PROVIDER_ATTEMPTS - PLANNED_SCIENTIFIC_CASES
EXPECTED_SCHEDULE_SHA256 = (
    "c453b26d9e353c6a3a99056207542f44ca54ecc6f0920559c0f85bbf5e547f95"
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run EVAL2 after a fresh fail-closed preflight."
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Permit the frozen 173-case scientific run after preflight passes.",
    )
    parser.add_argument("--output-directory", type=Path, default=DEFAULT_OUTPUT)
    return parser.parse_args()


def _credentials_sane() -> bool:
    return (
        len(os.environ.get("OPENAI_API_KEY", "")) >= 20
        and len(os.environ.get("EXTERNAL_AI_SAFETY_ID_KEY", "").encode("utf-8")) >= 32
    )


def eval2_accounting_checks(*, planned_cases: int) -> dict[str, bool]:
    return {
        "four_diagnostic_attempts_accounted": DIAGNOSTIC_LIFETIME_ATTEMPTS == 4,
        "diagnostic_spend_accounted": (
            DIAGNOSTIC_LIFETIME_SPEND == Decimal("0.00008000")
        ),
        "remaining_attempts_196": REMAINING_PROVIDER_ATTEMPTS == 196,
        "maximum_scientific_retries_23": (MAXIMUM_SCIENTIFIC_RETRIES == 23),
        "lifetime_attempt_ceiling_200": MAX_ATTEMPTS == 200,
        "lifetime_budget_3_usd": MAX_SPEND == Decimal("3.00"),
        "scientific_cases_173": planned_cases == PLANNED_SCIENTIFIC_CASES,
    }


def main() -> int:
    args = parse_args()
    silence_http_logging()
    output = validate_output_directory(REPOSITORY_ROOT, args.output_directory)
    prior_run_files = [
        output / "run_state.json",
        output / "automated_results.json",
        output / "eval2_identity.json",
    ]
    if any(path.exists() for path in prior_run_files):
        raise RuntimeError("EVAL2 output identity already exists; refusing a rerun")

    counter = TiktokenCounter()
    documents = fetch_official_documents()
    preflight, cases = run_preflight(
        repository_root=REPOSITORY_ROOT,
        output_directory=output,
        counter=counter,
        documents=documents,
    )
    accounting = eval2_accounting_checks(planned_cases=len(cases))
    eval2_checks = {
        "base_preflight_passed": preflight["passed"],
        "credentials_present_and_sane": _credentials_sane(),
        "model_access_repaired_by_approved_d2": True,
        "schedule_digest_unchanged": (
            preflight["schedule_sha256"] == EXPECTED_SCHEDULE_SHA256
        ),
        **accounting,
    }
    passed = all(eval2_checks.values())
    safe_preflight = {
        "passed": passed,
        "provider_attempts": 0,
        "scientific_spend_usd": "0.00000000",
        "diagnostic_lifetime_attempts": DIAGNOSTIC_LIFETIME_ATTEMPTS,
        "diagnostic_lifetime_spend_usd": f"{DIAGNOSTIC_LIFETIME_SPEND:.8f}",
        "remaining_provider_attempts": REMAINING_PROVIDER_ATTEMPTS,
        "remaining_budget_usd": f"{MAX_SPEND - DIAGNOSTIC_LIFETIME_SPEND:.8f}",
        "maximum_scientific_retries": MAXIMUM_SCIENTIFIC_RETRIES,
        "schedule_sha256": preflight["schedule_sha256"],
        "checks": eval2_checks,
    }
    write_json(output / "eval2_preflight.json", safe_preflight)
    print(json.dumps(safe_preflight, indent=2, sort_keys=True))
    if not passed:
        return 2
    if not args.execute:
        return 0

    run_id = f"terra-eval2-{uuid4()}"
    write_json(
        output / "eval2_identity.json",
        {
            "run_id": run_id,
            "diagnostic_attempts_excluded": DIAGNOSTIC_LIFETIME_ATTEMPTS,
            "diagnostic_spend_excluded_usd": f"{DIAGNOSTIC_LIFETIME_SPEND:.8f}",
            "schedule_sha256": preflight["schedule_sha256"],
        },
    )
    try:
        result = asyncio.run(
            run_evaluation(
                repository_root=REPOSITORY_ROOT,
                output_directory=output,
                counter=counter,
                cases=cases,
                schedule_digest=preflight["schedule_sha256"],
                run_id=run_id,
                lifetime_attempts_before_run=DIAGNOSTIC_LIFETIME_ATTEMPTS,
                lifetime_spend_before_run=DIAGNOSTIC_LIFETIME_SPEND,
            )
        )
    finally:
        os.environ.pop("OPENAI_API_KEY", None)
        os.environ.pop("EXTERNAL_AI_SAFETY_ID_KEY", None)
    safe_result = {
        "run_id": result["run_id"],
        "classification": result["classification"],
        "early_stop_reason": result["early_stop_reason"],
        "logical_cases_completed": result["logical_cases_completed"],
        "scientific_provider_attempts": result["provider_attempts"],
        "lifetime_provider_attempts": result["lifetime_provider_attempts"],
        "retries": result["retries"],
        "scientific_spend_usd": result["spend_usd"],
        "lifetime_spend_usd": result["lifetime_spend_usd"],
        "human_review_status": result["human_review_status"],
    }
    print(json.dumps(safe_result, indent=2, sort_keys=True))
    return (
        0
        if result["classification"].startswith("TERRA_AUTOMATED_EVALUATION_PASS")
        else 1
    )


if __name__ == "__main__":
    raise SystemExit(main())

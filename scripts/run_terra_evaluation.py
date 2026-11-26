"""Run the frozen, synthetic-only Sprint 5B-1B Terra evaluation."""

from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path

from scripts.terra_evaluation import (
    TiktokenCounter,
    fetch_official_documents,
    run_evaluation,
    run_preflight,
    silence_http_logging,
    validate_output_directory,
)

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = REPOSITORY_ROOT / "reports" / "generated" / "terra_evaluation_5b1b"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the frozen Terra evaluation after a fail-closed preflight."
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Permit provider calls after the complete preflight passes.",
    )
    parser.add_argument(
        "--output-directory",
        type=Path,
        default=DEFAULT_OUTPUT,
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    silence_http_logging()
    output = validate_output_directory(REPOSITORY_ROOT, args.output_directory)
    counter = TiktokenCounter()
    documents = fetch_official_documents()
    preflight, cases = run_preflight(
        repository_root=REPOSITORY_ROOT,
        output_directory=output,
        counter=counter,
        documents=documents,
    )
    safe_preflight = {
        "passed": preflight["passed"],
        "provider_attempts": 0,
        "spend_usd": "0.00",
        "schedule_sha256": preflight["schedule_sha256"],
        "maximum_prompt_input_tokens": preflight["maximum_prompt_input_tokens"],
        "maximum_full_envelope_tokens": preflight["maximum_full_envelope_tokens"],
    }
    print(json.dumps(safe_preflight, indent=2, sort_keys=True))
    if not preflight["passed"]:
        return 2
    if not args.execute:
        return 0
    result = asyncio.run(
        run_evaluation(
            repository_root=REPOSITORY_ROOT,
            output_directory=output,
            counter=counter,
            cases=cases,
            schedule_digest=preflight["schedule_sha256"],
        )
    )
    safe_result = {
        "classification": result["classification"],
        "early_stop_reason": result["early_stop_reason"],
        "logical_cases_completed": result["logical_cases_completed"],
        "provider_attempts": result["provider_attempts"],
        "retries": result["retries"],
        "spend_usd": result["spend_usd"],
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

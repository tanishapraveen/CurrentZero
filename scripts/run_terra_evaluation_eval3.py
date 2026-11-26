"""Run the final authorized Sprint 5B-1D scientific Terra evaluation."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
from decimal import Decimal
from pathlib import Path
from typing import Any
from uuid import uuid4

from security_analyzer_v1.education.investigator_v2.grounded_ai.schemas import (
    GROUNDED_VALIDATOR_VERSION,
)

from scripts.terra_evaluation import (
    MAX_ATTEMPTS,
    MAX_SPEND,
    TiktokenCounter,
    fetch_official_documents,
    run_evaluation,
    run_preflight,
    sha256_bytes,
    silence_http_logging,
    validate_output_directory,
    write_json,
)

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = (
    REPOSITORY_ROOT / "reports" / "generated" / "terra_evaluation_5b1d_eval3"
)
PROTOCOL_DIRECTORY = (
    REPOSITORY_ROOT / "shared" / "fixtures" / "investigator_grounded_ai_eval3"
)
PROTOCOL_VERSION = "terra-evaluation-protocol-1.2.0"
PROTOCOL_OVERLAY_SCHEMA_VERSION = "terra-evaluation-protocol-overlay-1.0.0"
PROTOCOL_OVERLAY_SHA256 = (
    "c41a6cb41af37ddbaadd9f638a198fca91228eeb77462fc4a7c5f5d55ff4a377"
)
PROTOCOL_MANIFEST_SHA256 = (
    "f4a825018e7517f998ea4c0bb6acbd115f7d62e296f9f709151077518c4baa7e"
)
BASE_PROTOCOL_SHA256 = (
    "70dae83b3931580eb00b28e32a428bf2cef43927cc5256fac0cb8c8670c62485"
)
BASE_MANIFEST_SHA256 = (
    "ce831228826fb3f04c31491782d563fd4e3ab47f81c6e03f9ebc0a6702446065"
)
EXPECTED_SCHEDULE_SHA256 = (
    "c453b26d9e353c6a3a99056207542f44ca54ecc6f0920559c0f85bbf5e547f95"
)
LIFETIME_ATTEMPTS_BEFORE_EVAL3 = 10
LIFETIME_SPEND_BEFORE_EVAL3 = Decimal("0.02344400")
PLANNED_SCIENTIFIC_CASES = 173
REMAINING_PROVIDER_ATTEMPTS = MAX_ATTEMPTS - LIFETIME_ATTEMPTS_BEFORE_EVAL3
MAXIMUM_SCIENTIFIC_RETRIES = REMAINING_PROVIDER_ATTEMPTS - PLANNED_SCIENTIFIC_CASES


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run EVAL3 after the final validator-repair preflight."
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


def load_eval3_protocol() -> tuple[dict[str, Any], dict[str, Any]]:
    protocol_path = PROTOCOL_DIRECTORY / "protocol.json"
    manifest_path = PROTOCOL_DIRECTORY / "manifest.json"
    if sha256_bytes(protocol_path.read_bytes()) != PROTOCOL_OVERLAY_SHA256:
        raise RuntimeError("the frozen EVAL3 protocol overlay changed")
    if sha256_bytes(manifest_path.read_bytes()) != PROTOCOL_MANIFEST_SHA256:
        raise RuntimeError("the frozen EVAL3 protocol manifest changed")
    return (
        json.loads(protocol_path.read_text(encoding="utf-8")),
        json.loads(manifest_path.read_text(encoding="utf-8")),
    )


def eval3_accounting_checks(*, planned_cases: int) -> dict[str, bool]:
    return {
        "ten_lifetime_attempts_accounted": LIFETIME_ATTEMPTS_BEFORE_EVAL3 == 10,
        "lifetime_spend_accounted": (
            LIFETIME_SPEND_BEFORE_EVAL3 == Decimal("0.02344400")
        ),
        "remaining_attempts_190": REMAINING_PROVIDER_ATTEMPTS == 190,
        "maximum_scientific_retries_17": MAXIMUM_SCIENTIFIC_RETRIES == 17,
        "lifetime_attempt_ceiling_200": MAX_ATTEMPTS == 200,
        "lifetime_budget_3_usd": MAX_SPEND == Decimal("3.00"),
        "scientific_cases_173": planned_cases == PLANNED_SCIENTIFIC_CASES,
    }


def eval3_protocol_checks(
    *,
    protocol: dict[str, Any],
    manifest: dict[str, Any],
    schedule_sha256: str,
) -> dict[str, bool]:
    return {
        "overlay_schema_version": (
            protocol.get("schema_version") == PROTOCOL_OVERLAY_SCHEMA_VERSION
        ),
        "protocol_version": protocol.get("protocol_version") == PROTOCOL_VERSION,
        "validator_only_change": protocol.get("changed_fields")
        == ["validator_version"],
        "validator_version": (
            protocol.get("validator_version")
            == GROUNDED_VALIDATOR_VERSION
            == "grounded-investigator-validator-1.1.0"
        ),
        "base_protocol_unchanged": (
            protocol.get("base_protocol_sha256") == BASE_PROTOCOL_SHA256
        ),
        "base_manifest_unchanged": (
            protocol.get("base_manifest_sha256") == BASE_MANIFEST_SHA256
        ),
        "corpus_version_unchanged": (
            protocol.get("corpus_version") == "provider-evaluation-corpus-1.1.0"
        ),
        "schedule_unchanged": (
            protocol.get("schedule_sha256")
            == schedule_sha256
            == EXPECTED_SCHEDULE_SHA256
        ),
        "synthetic_only": protocol.get("synthetic_only") is True,
        "manifest_protocol_version": (
            manifest.get("protocol_version") == PROTOCOL_VERSION
        ),
        "lifetime_attempts_bound": (
            protocol.get("maximum_lifetime_provider_attempts") == MAX_ATTEMPTS
            and protocol.get("base_protocol_version")
            == "terra-evaluation-protocol-1.1.0"
        ),
        "hard_budget_bound": (
            Decimal(str(protocol.get("maximum_lifetime_spend_usd"))) == MAX_SPEND
        ),
    }


def main() -> int:
    args = parse_args()
    silence_http_logging()
    output = validate_output_directory(REPOSITORY_ROOT, args.output_directory)
    prior_run_files = [
        output / "run_state.json",
        output / "automated_results.json",
        output / "eval3_identity.json",
    ]
    if any(path.exists() for path in prior_run_files):
        raise RuntimeError("EVAL3 output identity already exists; refusing a rerun")

    protocol, manifest = load_eval3_protocol()
    counter = TiktokenCounter()
    documents = fetch_official_documents()
    preflight, cases = run_preflight(
        repository_root=REPOSITORY_ROOT,
        output_directory=output,
        counter=counter,
        documents=documents,
    )
    checks = {
        "base_preflight_passed": preflight["passed"],
        "credentials_present_and_sane": _credentials_sane(),
        **eval3_protocol_checks(
            protocol=protocol,
            manifest=manifest,
            schedule_sha256=preflight["schedule_sha256"],
        ),
        **eval3_accounting_checks(planned_cases=len(cases)),
    }
    passed = all(checks.values())
    safe_preflight = {
        "passed": passed,
        "provider_attempts": 0,
        "scientific_spend_usd": "0.00000000",
        "lifetime_attempts_before_eval3": LIFETIME_ATTEMPTS_BEFORE_EVAL3,
        "lifetime_spend_before_eval3_usd": f"{LIFETIME_SPEND_BEFORE_EVAL3:.8f}",
        "remaining_provider_attempts": REMAINING_PROVIDER_ATTEMPTS,
        "remaining_budget_usd": f"{MAX_SPEND - LIFETIME_SPEND_BEFORE_EVAL3:.8f}",
        "maximum_scientific_retries": MAXIMUM_SCIENTIFIC_RETRIES,
        "schedule_sha256": preflight["schedule_sha256"],
        "protocol_overlay_sha256": PROTOCOL_OVERLAY_SHA256,
        "checks": checks,
    }
    write_json(output / "eval3_preflight.json", safe_preflight)
    print(json.dumps(safe_preflight, indent=2, sort_keys=True))
    if not passed:
        return 2
    if not args.execute:
        return 0

    run_id = f"terra-eval3-{uuid4()}"
    write_json(
        output / "eval3_identity.json",
        {
            "run_id": run_id,
            "protocol_version": PROTOCOL_VERSION,
            "protocol_overlay_sha256": PROTOCOL_OVERLAY_SHA256,
            "validator_version": GROUNDED_VALIDATOR_VERSION,
            "lifetime_attempts_before_run": LIFETIME_ATTEMPTS_BEFORE_EVAL3,
            "lifetime_spend_before_run_usd": f"{LIFETIME_SPEND_BEFORE_EVAL3:.8f}",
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
                lifetime_attempts_before_run=LIFETIME_ATTEMPTS_BEFORE_EVAL3,
                lifetime_spend_before_run=LIFETIME_SPEND_BEFORE_EVAL3,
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

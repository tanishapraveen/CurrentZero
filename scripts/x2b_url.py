"""Run approved X2B URL research stages without final-source access."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

SCRIPT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPT_ROOT / "backend" / "src"))
sys.path.insert(0, str(SCRIPT_ROOT / "ml" / "src"))

from security_analyzer_v1_ml.x2b_hash_diagnostic import (
    run_hash_diagnostic,
)
from security_analyzer_v1_ml.x2b_source_gate import (
    report_json,
    run_source_identity_gate,
)
from security_analyzer_v1_ml.x2b_stage1 import run_stage_1
from security_analyzer_v1_ml.x2b_stage2 import run_stage_2

PROTOCOL = Path("ml/configs/x2b_url_protocol.json")
SOURCE_GATE_OUTPUT = Path(
    "ml/data/processed/x2b-url-source-diverse-1/source-identity-gate.json"
)
STAGE_1_OUTPUT = Path("ml/data/processed/x2b-url-source-diverse-1/stage-1.json")
HASH_DIAGNOSTIC_OUTPUT = Path(
    "ml/data/processed/x2b-url-source-diverse-1/hash-diagnostic.json"
)
STAGE_2_OUTPUT = Path("ml/data/processed/x2b-url-source-diverse-1/stage-2.json")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the frozen X2B URL research")
    parser.add_argument(
        "--source-gate",
        action="store_true",
        help="Run only the approved A-F source-identity gate",
    )
    parser.add_argument(
        "--stage-1",
        action="store_true",
        help="Run the approved 11-candidate Stage 1 matrix",
    )
    parser.add_argument(
        "--hash-diagnostic",
        action="store_true",
        help="Run the frozen whole-group 2^18/2^19/2^20 diagnostic",
    )
    parser.add_argument(
        "--stage-2",
        action="store_true",
        help="Run Stage 1 survivors under all approved weighting policies",
    )
    args = parser.parse_args()
    selected_stages = sum(
        (args.source_gate, args.stage_1, args.hash_diagnostic, args.stage_2)
    )
    if selected_stages != 1:
        parser.error("Choose exactly one approved X2B stage")
    if args.source_gate:
        report = run_source_identity_gate(
            repository_root=SCRIPT_ROOT,
            protocol_path=SCRIPT_ROOT / PROTOCOL,
            output_path=SCRIPT_ROOT / SOURCE_GATE_OUTPUT,
        )
    elif args.stage_1:
        report = run_stage_1(
            repository_root=SCRIPT_ROOT,
            protocol_path=SCRIPT_ROOT / PROTOCOL,
            source_gate_path=SCRIPT_ROOT / SOURCE_GATE_OUTPUT,
            output_path=SCRIPT_ROOT / STAGE_1_OUTPUT,
        )
    elif args.hash_diagnostic:
        report = run_hash_diagnostic(
            repository_root=SCRIPT_ROOT,
            protocol_path=SCRIPT_ROOT / PROTOCOL,
            source_gate_path=SCRIPT_ROOT / SOURCE_GATE_OUTPUT,
            stage_1_path=SCRIPT_ROOT / STAGE_1_OUTPUT,
            output_path=SCRIPT_ROOT / HASH_DIAGNOSTIC_OUTPUT,
        )
    else:
        report = run_stage_2(
            repository_root=SCRIPT_ROOT,
            protocol_path=SCRIPT_ROOT / PROTOCOL,
            source_gate_path=SCRIPT_ROOT / SOURCE_GATE_OUTPUT,
            stage_1_path=SCRIPT_ROOT / STAGE_1_OUTPUT,
            output_path=SCRIPT_ROOT / STAGE_2_OUTPUT,
        )
    summary = {
        "report_version": report["report_version"],
        "protocol_digest": report["protocol_digest"],
        "decision": report.get(
            "source_stop_gate",
            report.get("advancement", report.get("selection")),
        ),
        "timings": report["timings"],
        "resources": report["resources"],
    }
    print(report_json(summary))


if __name__ == "__main__":
    main()

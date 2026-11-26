"""Run one approved private B1 reconstruction or compare independent runs."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend" / "src"))
sys.path.insert(0, str(ROOT / "ml" / "src"))

from security_analyzer_v1_ml.b1_materialization import (
    finalize_reproducible_runs,
    materialize_b1_run,
)

PROTOCOL = ROOT / "ml/configs/x2b_b1_reconstruction_protocol.json"
RUN_ROOT = ROOT / "ml/runs/private/b1m"
ARTIFACT = ROOT / (
    "ml/artifacts/private/x2b-b1-domain-preserving-source-class-balanced"
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Frozen B1 reconstruction")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--run", choices=("A", "B"))
    action.add_argument("--finalize", action="store_true")
    args = parser.parse_args()
    if args.run:
        run = materialize_b1_run(
            repository_root=ROOT,
            protocol_path=PROTOCOL,
            run_id=args.run,
            run_directory=RUN_ROOT / f"run-{args.run.casefold()}",
        )
        safe = {
            "status": "PASS",
            "run_id": run.run_id,
            "manifest_sha256": run.manifest_sha256,
            "artifact_bytes": run.artifact_bytes,
            "coefficient_sha256": run.coefficient_sha256,
            "parity_reference_sha256": run.parity_reference_sha256,
        }
    else:
        safe = finalize_reproducible_runs(
            repository_root=ROOT,
            run_a_directory=RUN_ROOT / "run-a",
            run_b_directory=RUN_ROOT / "run-b",
            artifact_directory=ARTIFACT,
            parity_reference_path=RUN_ROOT / "canonical-parity-reference.json",
            reproducibility_path=RUN_ROOT / "reproducibility.json",
        )
        safe = {
            "status": "PASS",
            "artifact_id": safe["artifact_id"],
            "artifact_version": safe["artifact_version"],
            "manifest_sha256": safe["manifest_sha256"],
            "artifact_byte_identity": safe["run_a_run_b_artifact_byte_identity"],
            "parity_reference_byte_identity": safe[
                "run_a_run_b_parity_reference_byte_identity"
            ],
        }
    print(json.dumps(safe, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

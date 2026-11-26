"""Run the approved offline-only Sprint 3C-B shadow evaluation."""

from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import asdict
from pathlib import Path
from typing import Any, cast

from security_analyzer_v1_ml.shadow_corpus import (
    PrivateValidationCorpus,
    load_authored_cases,
)
from security_analyzer_v1_ml.shadow_evaluation import (
    X2B_RECONSTRUCTION_PROTOCOL,
    evaluate_authored_cases,
    evaluate_policy_gates,
    evaluate_private_validation,
    load_shadow_artifact,
    validate_truth_table,
    verify_x2b_metric_reproduction,
)
from security_analyzer_v1_ml.shadow_protocol import (
    EXPECTED_AUTHORED_CASES,
    EXPECTED_VALIDATION_ROWS,
    file_sha256,
    load_shadow_protocol,
)
from security_analyzer_v1_ml.shadow_reporting import write_safe_shadow_report
from security_analyzer_v1_ml.x2b_reconstruction import (
    DatabaseGateEvidence,
    verify_reconstruction_database_gate,
)


def _arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Offline research-only B1 shadow evaluation"
    )
    parser.add_argument(
        "mode",
        choices=("preflight", "evaluate"),
        help="Preflight never opens a private validation-row stream",
    )
    parser.add_argument(
        "--repository-root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("ml/runs/private/3c-b/shadow-report.json"),
    )
    return parser.parse_args()


def main() -> int:
    args = _arguments()
    root = args.repository_root.resolve(strict=True)
    protocol_path = root / "ml/configs/b1_shadow_protocol.json"
    protocol = load_shadow_protocol(root, protocol_path)
    truth_table = validate_truth_table()
    loaded = load_shadow_artifact(root)
    authored_path = root / str(protocol.bindings["authored_corpus_path"])
    authored = evaluate_authored_cases(load_authored_cases(authored_path), loaded)
    preflight = {
        "protocol_sha256": protocol.sha256,
        "authored_corpus_sha256": file_sha256(authored_path),
        "truth_table": truth_table,
        "authored": authored,
        "artifact_lifecycle": asdict(loaded.counters),
        "private_validation_rows_accessed": False,
    }
    if args.mode == "preflight":
        print(json.dumps(preflight, indent=2, sort_keys=True))
        return 0

    started = time.perf_counter()
    reconstruction_protocol_path = root / X2B_RECONSTRUCTION_PROTOCOL
    before = verify_reconstruction_database_gate(
        repository_root=root,
        protocol_path=reconstruction_protocol_path,
    )
    database_path = root / str(protocol.bindings["development_database_path"])
    corpus = PrivateValidationCorpus(database_path)
    aggregate, metrics = evaluate_private_validation(corpus, loaded)
    reconstruction_protocol = cast(
        dict[str, Any],
        json.loads(reconstruction_protocol_path.read_text(encoding="utf-8")),
    )
    reproduction = verify_x2b_metric_reproduction(metrics, reconstruction_protocol)
    gates = evaluate_policy_gates(metrics, protocol)
    after = verify_reconstruction_database_gate(
        repository_root=root,
        protocol_path=reconstruction_protocol_path,
    )
    database_unchanged = before == after
    lifecycle = asdict(loaded.counters)
    expected_inferences = EXPECTED_AUTHORED_CASES + EXPECTED_VALIDATION_ROWS
    infrastructure_pass = all(
        (
            database_unchanged,
            reproduction["status"] == "PASS",
            aggregate.total == EXPECTED_VALIDATION_ROWS,
            authored["case_count"] == EXPECTED_AUTHORED_CASES,
            lifecycle["successful_load_count"] == 1,
            lifecycle["artifact_validation_count"] == 1,
            lifecycle["inference_count"] == expected_inferences,
        )
    )
    if not infrastructure_pass:
        gates = {
            **gates,
            "outcome": "SPRINT_3C_B_GATE_FAILURE",
            "infrastructure_pass": False,  # nosec B105 - boolean gate, not a secret
        }
    report = {
        "report_schema_version": "b1-shadow-report-1.0.0",
        "sprint": "3C-B",
        "classification": "research_only_dark_development_evidence",
        "protocol": {
            "sha256": protocol.sha256,
            "role_b_policy_version": protocol.bindings["role_b_policy_version"],
            "artifact_id": protocol.bindings["artifact_id"],
            "artifact_version": protocol.bindings["artifact_version"],
            "artifact_manifest_sha256": protocol.bindings["artifact_manifest_sha256"],
            "operating_threshold": protocol.bindings["operating_threshold"],
            "retention_deadline": protocol.bindings["retention_deadline"],
        },
        "truth_table": truth_table,
        "authored": authored,
        "development_shadow_metrics": metrics,
        "x2b_metric_reproduction": reproduction,
        "shadow_policy_validation": gates,
        "artifact_lifecycle": lifecycle,
        "database_integrity": {
            "before": _database_gate_summary(before),
            "after": _database_gate_summary(after),
            "unchanged": database_unchanged,
        },
        "private_stream": {
            "expected": EXPECTED_VALIDATION_ROWS,
            "accounted": aggregate.total,
            "stream_count": 1,
            "row_level_output_persisted": False,
        },
        "public_result_equivalence": authored["public_result_equivalence"],
        "level_2_ready": False,
        "independent_evidence": False,
        "elapsed_seconds": time.perf_counter() - started,
        "blocked": protocol.values["blocked"],
    }
    output = args.output if args.output.is_absolute() else root / args.output
    write_safe_shadow_report(output, report)
    print(
        json.dumps(
            {
                "outcome": gates["outcome"],
                "report": str(output),
                "accounted": aggregate.total,
                "database_unchanged": database_unchanged,
                "artifact_lifecycle": lifecycle,
                "x2b_metric_reproduction": reproduction["status"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if infrastructure_pass else 2


def _database_gate_summary(evidence: DatabaseGateEvidence) -> dict[str, Any]:
    return {
        "sha256": evidence.database_sha256,
        "bytes": evidence.database_bytes,
        "schema_sha256": evidence.schema_sha256,
        "read_only": evidence.read_only,
        "query_only": evidence.query_only,
        "partition_source_class_counts": [
            {
                "partition": partition,
                "source": source,
                "label": label,
                "count": count,
            }
            for partition, source, label, count in (
                evidence.partition_source_class_counts
            )
        ],
    }


if __name__ == "__main__":
    sys.exit(main())

from __future__ import annotations

import hashlib
import json
import sqlite3
import struct
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from scipy.sparse import csr_matrix
from security_analyzer_v1.analysis.url.vector import URL_FEATURE_NAMES

import security_analyzer_v1_ml.x2b_stage1 as stage1
from security_analyzer_v1_ml.x2b_protocol import protocol_digest
from security_analyzer_v1_ml.x2b_source_gate import SOURCE_PHI, SOURCE_PHRESH

ROOT = Path(__file__).resolve().parents[2]
PROTOCOL = ROOT / "ml/configs/x2b_url_protocol.json"
GIB = 1024**3


class FakeProbe:
    def available_memory_bytes(self) -> int:
        return 8 * GIB

    def process_rss_bytes(self) -> int:
        return 64 * 1024**2

    def free_disk_bytes(self, path: Path) -> int:
        del path
        return 100 * GIB


def test_stage_1_runs_all_candidates_on_private_fixture(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "repository"
    private = root / "private"
    private.mkdir(parents=True)
    database_path = private / "development.sqlite3"
    _create_database(database_path)
    aggregate = private / "aggregate.json"
    leakage = private / "leakage.json"
    aggregate.write_text("{}", encoding="utf-8")
    leakage.write_text("{}", encoding="utf-8")
    protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
    protocol["inputs"] = {
        "database_path": "private/development.sqlite3",
        "database_sha256": _digest(database_path),
        "database_bytes": database_path.stat().st_size,
        "aggregate_analysis_path": "private/aggregate.json",
        "aggregate_analysis_sha256": _digest(aggregate),
        "leakage_report_path": "private/leakage.json",
        "leakage_report_sha256": _digest(leakage),
        "partitions": {"train": 24, "validation": 12, "calibration": 12},
        "sources": [SOURCE_PHI, SOURCE_PHRESH],
    }
    protocol["candidates"][2]["parameters"]["n_estimators"] = 2
    protocol_path = root / "protocol.json"
    protocol_path.write_text(json.dumps(protocol), encoding="utf-8")
    source_gate_path = private / "source-gate.json"
    source_gate_path.write_text(
        json.dumps(_source_gate(protocol_digest(protocol))), encoding="utf-8"
    )
    monkeypatch.setattr(stage1, "SystemResourceProbe", FakeProbe)

    def fake_hash(texts: tuple[str, ...], *, dimension: int) -> csr_matrix:
        del dimension
        return csr_matrix(
            np.asarray(
                [
                    [
                        1.0,
                        float("phresh" in text),
                        float("label-1" in text),
                        float("masked" in text),
                    ]
                    for text in texts
                ],
                dtype=np.float32,
            )
        )

    monkeypatch.setattr(stage1, "hash_url_texts", fake_hash)
    output = private / "stage-1.json"

    report = stage1.run_stage_1(
        repository_root=root,
        protocol_path=protocol_path,
        source_gate_path=source_gate_path,
        output_path=output,
    )

    assert output.is_file()
    assert len(report["candidate_reports"]) == 33
    assert {item["candidate_id"] for item in report["candidate_reports"]} == {
        "A1",
        "A2",
        "A3",
        "B1",
        "B2",
        "B3",
        "B4",
        "C1",
        "C2",
        "C3",
        "C4",
    }
    assert report["boundaries"]["calibration_partition_consulted"] is False
    assert report["privacy"]["row_predictions_persisted"] is False
    assert len(report["advancement"]["advanced_candidate_ids"]) <= 3
    with pytest.raises(stage1.X2BSourceGateError, match="already exists"):
        stage1.run_stage_1(
            repository_root=root,
            protocol_path=protocol_path,
            source_gate_path=source_gate_path,
            output_path=output,
        )


def test_stage_1_safe_helpers_and_reduction_rules() -> None:
    sources = np.asarray((0, 1, 0), dtype=np.int64)
    assert stage1._policy_mask(sources, "natural-pooled").tolist() == [True] * 3
    assert stage1._policy_mask(sources, "phiusiil-only").tolist() == [True, False, True]
    assert stage1._threshold_selection_mask(sources, "phreshphish-only").tolist() == [
        False,
        True,
        False,
    ]
    with pytest.raises(stage1.X2BSourceGateError, match="unknown"):
        stage1._policy_mask(sources, "unknown")
    assert stage1._candidate_representation("A1") == "A"
    assert stage1._candidate_representation("B2") == "D"
    assert stage1._candidate_representation("C1") == "A+B"

    labels = np.asarray((0, 0, 1, 1), dtype=np.int64)
    scores = np.asarray((0.1, 0.2, 0.8, 0.9), dtype=np.float64)
    threshold = stage1._choose_threshold(labels, scores)
    metrics = stage1._metrics(labels, scores, threshold)
    assert metrics["pr_auc"] == 1.0
    assert metrics["roc_auc"] == 1.0
    assert metrics["f1"] == 1.0

    floor = {
        "minimum_held_source_pr_auc_above_prevalence": 0.05,
        "minimum_held_source_roc_auc": 0.60,
        "minimum_recall": 0.50,
        "maximum_fpr": 0.50,
    }
    assert stage1._passes_floor(
        {
            "pr_auc": 0.70,
            "prevalence": 0.50,
            "roc_auc": 0.75,
            "recall": 0.6,
            "fpr": 0.2,
        },
        floor,
    )
    assert not stage1._passes_floor(
        {
            "pr_auc": 0.52,
            "prevalence": 0.50,
            "roc_auc": 0.75,
            "recall": 0.6,
            "fpr": 0.2,
        },
        floor,
    )
    better = {
        "minimum_held_source_pr_auc": 0.8,
        "minimum_held_source_roc_auc": 0.8,
        "minimum_held_source_recall": 0.8,
        "maximum_held_source_fpr": 0.1,
        "source_susceptibility_roc_auc": 0.7,
        "natural_pooled_training_seconds": 1.0,
        "model_size_estimate_bytes": 10,
    }
    worse = dict(better)
    worse["minimum_held_source_recall"] = 0.7
    assert stage1._dominates(better, worse)
    assert not stage1._dominates(worse, better)


def test_source_gate_guards(tmp_path: Path) -> None:
    protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
    with pytest.raises(stage1.X2BSourceGateError, match="unavailable"):
        stage1._load_source_gate(tmp_path / "missing.json", protocol)
    malformed = tmp_path / "malformed.json"
    malformed.write_text("[]", encoding="utf-8")
    with pytest.raises(stage1.X2BSourceGateError, match="invalid"):
        stage1._load_source_gate(malformed, protocol)
    stopped = tmp_path / "stopped.json"
    value = _source_gate(protocol_digest(protocol))
    value["source_stop_gate"] = {
        "status": "STOP_SOURCE_SHORTCUT",
        "stop_before_phishing_matrix": True,
    }
    stopped.write_text(json.dumps(value), encoding="utf-8")
    with pytest.raises(stage1.X2BSourceGateError, match="does not authorize"):
        stage1._load_source_gate(stopped, protocol)


def _source_gate(digest: str) -> dict[str, Any]:
    return {
        "protocol_digest": digest,
        "source_stop_gate": {
            "status": "PASS_CONTINUE_X2B",
            "stop_before_phishing_matrix": False,
        },
        "representations": {
            name: {"overall": {"roc_auc": 0.70 + index / 100, "pr_auc": 0.72}}
            for index, name in enumerate("ABCDEF")
        },
    }


def _create_database(path: Path) -> None:
    database = sqlite3.connect(path)
    database.execute(
        """
        CREATE TABLE records (
          record_id TEXT NOT NULL UNIQUE, source TEXT NOT NULL, label INTEGER NOT NULL,
          registered_domain_digest TEXT NOT NULL, hard_component_id TEXT,
          features BLOB NOT NULL, domain_preserving_suffix_text TEXT NOT NULL,
          domain_masked_suffix_text TEXT NOT NULL,
          domain_masked_suffix_removed TEXT NOT NULL, partition_name TEXT
        )
        """
    )
    rows: list[tuple[Any, ...]] = []
    index = 0
    for partition, count_per_cell in (
        ("train", 6),
        ("validation", 3),
        ("calibration", 3),
    ):
        for source_index, source in enumerate((SOURCE_PHI, SOURCE_PHRESH)):
            for label in (0, 1):
                for _ in range(count_per_cell):
                    index += 1
                    values = [float(label), float(source_index)] + [0.0] * (
                        len(URL_FEATURE_NAMES) - 2
                    )
                    source_marker = "phresh" if source_index else "phi"
                    marker = f"{source_marker} label-{label} {index}"
                    rows.append(
                        (
                            f"{index:08d}",
                            source,
                            label,
                            f"domain-{index}",
                            f"component-{index}",
                            struct.pack(f"<{len(values)}d", *values),
                            f"preserving {marker}",
                            f"masked {marker}",
                            f"masked resistant {marker}",
                            partition,
                        )
                    )
    database.executemany("INSERT INTO records VALUES (?,?,?,?,?,?,?,?,?,?)", rows)
    database.commit()
    database.close()


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

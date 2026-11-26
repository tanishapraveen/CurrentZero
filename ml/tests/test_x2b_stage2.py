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

import security_analyzer_v1_ml.x2b_stage2 as stage2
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


def test_stage_2_runs_survivors_and_global_calibration(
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
        "partitions": {"train": 32, "validation": 16, "calibration": 16},
        "sources": [SOURCE_PHI, SOURCE_PHRESH],
    }
    protocol_path = root / "protocol.json"
    protocol_path.write_text(json.dumps(protocol), encoding="utf-8")
    digest = protocol_digest(protocol)
    source_gate_path = private / "source-gate.json"
    source_gate_path.write_text(json.dumps(_source_gate(digest)), encoding="utf-8")
    stage_1_path = private / "stage-1.json"
    stage_1_path.write_text(json.dumps(_stage_1(digest)), encoding="utf-8")
    monkeypatch.setattr(stage2, "SystemResourceProbe", FakeProbe, raising=False)
    monkeypatch.setattr(
        stage2,
        "_resource_monitor",
        lambda protocol, output_root: stage2.ResourceMonitor(
            probe=FakeProbe(),
            output_root=output_root,
            start_minimum=4 * GIB,
            sustained_minimum=2 * GIB,
            sustained_measurements=3,
            sustained_seconds=10,
            rss_ceiling=1536 * 1024**2,
            disk_minimum=20 * GIB,
        ),
    )

    def fake_hash(texts: tuple[str, ...], *, dimension: int) -> csr_matrix:
        del dimension
        return csr_matrix(
            np.asarray(
                [
                    [1.0, float("label-1" in text), float("phresh" in text)]
                    for text in texts
                ],
                dtype=np.float32,
            )
        )

    monkeypatch.setattr(stage2, "hash_url_texts", fake_hash)
    monkeypatch.setattr("security_analyzer_v1_ml.x2b_stage1.hash_url_texts", fake_hash)
    output = private / "stage-2.json"

    report = stage2.run_stage_2(
        repository_root=root,
        protocol_path=protocol_path,
        source_gate_path=source_gate_path,
        stage_1_path=stage_1_path,
        output_path=output,
    )

    assert output.is_file()
    assert report["advanced_candidate_ids"] == ["A1", "B2"]
    assert len(report["candidate_reports"]) == 12
    assert report["selection"]["artifact_approved"] is False
    assert report["calibration"]["separate_source_calibrators"] is False
    assert report["calibration"]["overall"]["support"] == 16
    assert report["privacy"]["row_predictions_persisted"] is False
    assert all(item["operating_curve"] for item in report["candidate_reports"])
    capped = report["training_policy_counts"]["group-capped-source-balanced"]
    assert capped["rows_after_policy"] < capped["rows_before_policy"]
    with pytest.raises(stage2.X2BSourceGateError, match="already exists"):
        stage2.run_stage_2(
            repository_root=root,
            protocol_path=protocol_path,
            source_gate_path=source_gate_path,
            stage_1_path=stage_1_path,
            output_path=output,
        )


def test_policy_group_subgroup_and_bootstrap_helpers() -> None:
    groups = tuple(["large"] * 30 + [f"single-{index}" for index in range(10)])
    mask = stage2._group_cap_mask(groups, 25)
    assert int(np.sum(mask)) == 35
    with pytest.raises(stage2.X2BSourceGateError, match="cap"):
        stage2._group_cap_mask(groups, 0)

    values = np.asarray((0, 0, 1, 1), dtype=np.int64)
    weights = stage2._balanced_weights(values, np.ones(4, dtype=np.bool_))
    assert np.mean(weights) == 1.0
    assert stage2._target_bucket(None, {}) == "target-null"
    assert stage2._target_bucket("a", {"a": 1}) == "rank-1"
    assert stage2._target_bucket("a", {"a": 3}) == "ranks-2-10"
    assert stage2._target_bucket("missing", {}) == "rank-11+"
    assert stage2._effective_support(["a", "b"]) == 2.0

    labels = np.asarray(([0, 1] * 60), dtype=np.int64)
    scores = np.asarray(([0.1, 0.9] * 60), dtype=np.float64)
    bootstrap_groups = tuple(f"group-{index // 2}" for index in range(120))
    protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
    interval = stage2._group_bootstrap_interval(
        labels, scores, 0.5, bootstrap_groups, protocol
    )
    assert interval["available"] is True
    assert interval["recall_interval"] == [1.0, 1.0]
    unavailable = stage2._group_bootstrap_interval(
        labels[:4], scores[:4], 0.5, bootstrap_groups[:4], protocol
    )
    assert unavailable["available"] is False
    curve = stage2._operating_curve(labels, scores)
    assert curve
    assert all("fpr" in point and "recall" in point for point in curve)


def test_stage_2_prerequisite_guards(tmp_path: Path) -> None:
    protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
    with pytest.raises(stage2.X2BSourceGateError, match="unavailable"):
        stage2._load_bound_report(tmp_path / "missing", protocol, None, None)
    invalid = tmp_path / "invalid.json"
    invalid.write_text("{}", encoding="utf-8")
    with pytest.raises(stage2.X2BSourceGateError, match="binding"):
        stage2._load_bound_report(invalid, protocol, None, None)
    with pytest.raises(stage2.X2BSourceGateError, match="no scientifically"):
        stage2._advanced_candidates(
            {"advancement": {"advanced_candidate_ids": []}}, protocol
        )
    with pytest.raises(stage2.X2BSourceGateError, match="exceeds"):
        stage2._advanced_candidates(
            {"advancement": {"advanced_candidate_ids": ["A1"] * 4}}, protocol
        )


def _source_gate(digest: str) -> dict[str, Any]:
    return {
        "protocol_digest": digest,
        "source_stop_gate": {"status": "PASS_CONTINUE_X2B"},
        "representations": {
            name: {"overall": {"roc_auc": 0.70, "pr_auc": 0.72}} for name in "ABCDEF"
        },
    }


def _stage_1(digest: str) -> dict[str, Any]:
    metric = {
        "support": 16,
        "prevalence": 0.5,
        "precision": 1.0,
        "recall": 1.0,
        "f1": 1.0,
        "specificity": 1.0,
        "fpr": 0.0,
        "fnr": 0.0,
        "pr_auc": 1.0,
        "roc_auc": 1.0,
    }
    candidate_reports = [
        {
            "candidate_id": candidate_id,
            "training_policy": policy,
            "pooled_validation": metric,
        }
        for candidate_id in (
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
        )
        for policy in ("natural-pooled", "phiusiil-only", "phreshphish-only")
    ]
    floor = [
        {
            "candidate_id": candidate_id,
            "minimum_held_source_recall": 1.0,
            "maximum_held_source_fpr": 0.0,
        }
        for candidate_id in ("A1", "B2")
    ]
    return {
        "protocol_digest": digest,
        "candidate_reports": candidate_reports,
        "advancement": {
            "advanced_candidate_ids": ["A1", "B2"],
            "floor_assessments": floor,
        },
    }


def _create_database(path: Path) -> None:
    database = sqlite3.connect(path)
    database.execute(
        """
        CREATE TABLE records (
          record_id TEXT NOT NULL UNIQUE, source TEXT NOT NULL, label INTEGER NOT NULL,
          registered_domain_digest TEXT NOT NULL, hard_component_id TEXT,
          target_digest TEXT, features BLOB NOT NULL,
          domain_preserving_suffix_text TEXT NOT NULL,
          domain_masked_suffix_text TEXT NOT NULL,
          domain_masked_suffix_removed TEXT NOT NULL, partition_name TEXT
        )
        """
    )
    rows: list[tuple[Any, ...]] = []
    index = 0
    for partition, count_per_cell in (
        ("train", 8),
        ("validation", 4),
        ("calibration", 4),
    ):
        for source_index, source in enumerate((SOURCE_PHI, SOURCE_PHRESH)):
            for label in (0, 1):
                for cell_index in range(count_per_cell):
                    index += 1
                    values = [float(label), float(source_index)] + [0.0] * (
                        len(URL_FEATURE_NAMES) - 2
                    )
                    source_marker = "phresh" if source_index else "phi"
                    marker = f"{source_marker} label-{label} {index}"
                    component = (
                        "large-component"
                        if partition == "train"
                        else f"component-{index}"
                    )
                    rows.append(
                        (
                            f"{index:08d}",
                            source,
                            label,
                            f"domain-{cell_index % 3}",
                            component,
                            None if label == 0 else f"target-{cell_index % 2}",
                            struct.pack(f"<{len(values)}d", *values),
                            f"preserving {marker}",
                            f"masked {marker}",
                            f"masked resistant {marker}",
                            partition,
                        )
                    )
    database.executemany("INSERT INTO records VALUES (?,?,?,?,?,?,?,?,?,?,?)", rows)
    database.commit()
    database.close()


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

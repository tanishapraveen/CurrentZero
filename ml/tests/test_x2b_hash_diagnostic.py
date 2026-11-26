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

import security_analyzer_v1_ml.x2b_hash_diagnostic as diagnostic
from security_analyzer_v1_ml.x2b_protocol import protocol_digest
from security_analyzer_v1_ml.x2b_source_gate import (
    SOURCE_PHI,
    SOURCE_PHRESH,
    ResourceMonitor,
)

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


def test_hash_diagnostic_runs_frozen_dimensions(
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
    protocol_path = root / "protocol.json"
    protocol_path.write_text(json.dumps(protocol), encoding="utf-8")
    digest = protocol_digest(protocol)
    source_gate = private / "source.json"
    source_gate.write_text(
        json.dumps(
            {
                "protocol_digest": digest,
                "source_stop_gate": {"status": "PASS_CONTINUE_X2B"},
            }
        ),
        encoding="utf-8",
    )
    stage_1 = private / "stage1.json"
    stage_1.write_text(json.dumps({"protocol_digest": digest}), encoding="utf-8")
    monkeypatch.setattr(
        diagnostic,
        "_resource_monitor",
        lambda protocol, output_root: ResourceMonitor(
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

    monkeypatch.setattr(diagnostic, "hash_url_texts", fake_hash)
    output = private / "hash.json"

    report = diagnostic.run_hash_diagnostic(
        repository_root=root,
        protocol_path=protocol_path,
        source_gate_path=source_gate,
        stage_1_path=stage_1,
        output_path=output,
    )

    assert [item["dimension"] for item in report["dimensions"]] == [
        1 << 18,
        1 << 19,
        1 << 20,
    ]
    assert report["selection"]["resampled_after_results"] is False
    assert report["privacy"]["raw_ngrams_or_vocabulary_persisted"] is False
    assert output.is_file()
    with pytest.raises(diagnostic.X2BSourceGateError, match="already exists"):
        diagnostic.run_hash_diagnostic(
            repository_root=root,
            protocol_path=protocol_path,
            source_gate_path=source_gate,
            stage_1_path=stage_1,
            output_path=output,
        )


def test_hash_selection_and_prerequisite_guards(tmp_path: Path) -> None:
    database = sqlite3.connect(":memory:")
    database.execute(
        "CREATE TABLE records (hard_component_id TEXT, source TEXT, label INTEGER, "
        "partition_name TEXT)"
    )
    database.executemany(
        "INSERT INTO records VALUES (?,?,?,?)",
        [
            (f"group-{index}", source, label, "train")
            for index, (source, label) in enumerate(
                [
                    (SOURCE_PHI, 0),
                    (SOURCE_PHI, 1),
                    (SOURCE_PHRESH, 0),
                    (SOURCE_PHRESH, 1),
                ]
                * 3
            )
        ],
    )
    selected = diagnostic._select_whole_groups(
        database, partition="train", row_cap=8, seed=7
    )
    assert len(selected) == 8
    with pytest.raises(diagnostic.X2BSourceGateError, match="cap"):
        diagnostic._select_whole_groups(database, partition="train", row_cap=0, seed=7)
    database.close()

    protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
    with pytest.raises(diagnostic.X2BSourceGateError, match="unavailable"):
        diagnostic._verify_prerequisite(
            tmp_path / "missing", protocol, source_gate=False
        )
    invalid = tmp_path / "invalid.json"
    invalid.write_text("{}", encoding="utf-8")
    with pytest.raises(diagnostic.X2BSourceGateError, match="binding"):
        diagnostic._verify_prerequisite(invalid, protocol, source_gate=False)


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

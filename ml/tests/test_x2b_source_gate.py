from __future__ import annotations

import hashlib
import json
import sqlite3
import struct
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from scipy.sparse import csr_matrix
from security_analyzer_v1.analysis.url.vector import URL_FEATURE_NAMES

import security_analyzer_v1_ml.x2b_source_gate as source_gate
from security_analyzer_v1_ml.x2b_protocol import load_x2b_protocol
from security_analyzer_v1_ml.x2b_source_gate import (
    ResourceMonitor,
    X2BSourceGateError,
)

ROOT = Path(__file__).resolve().parents[2]
PROTOCOL = ROOT / "ml/configs/x2b_url_protocol.json"
GIB = 1024**3


class FakeProbe:
    def __init__(
        self,
        *,
        available: Iterator[int] | None = None,
        rss: int = 64 * 1024**2,
        disk: int = 100 * GIB,
    ) -> None:
        self._available = available or iter([8 * GIB] * 1000)
        self._rss = rss
        self._disk = disk

    def available_memory_bytes(self) -> int:
        return next(self._available)

    def process_rss_bytes(self) -> int:
        return self._rss

    def free_disk_bytes(self, path: Path) -> int:
        del path
        return self._disk


def _monitor(probe: FakeProbe) -> ResourceMonitor:
    return ResourceMonitor(
        probe=probe,
        output_root=ROOT,
        start_minimum=4 * GIB,
        sustained_minimum=2 * GIB,
        sustained_measurements=3,
        sustained_seconds=10,
        rss_ceiling=1536 * 1024**2,
        disk_minimum=20 * GIB,
    )


def test_resource_monitor_records_safe_measurements() -> None:
    monitor = _monitor(FakeProbe(available=iter((5 * GIB, 4 * GIB))))

    monitor.preflight()
    monitor.checkpoint()

    assert monitor.report() == {
        "initial_available_ram_bytes": 5 * GIB,
        "minimum_available_ram_bytes": 4 * GIB,
        "peak_process_rss_bytes": 64 * 1024**2,
        "minimum_free_disk_bytes": 100 * GIB,
    }


@pytest.mark.parametrize(
    ("probe", "message"),
    (
        (FakeProbe(available=iter((3 * GIB,))), "available-memory"),
        (FakeProbe(rss=2 * GIB), "process-memory"),
        (FakeProbe(disk=19 * GIB), "free-disk"),
    ),
)
def test_resource_monitor_preflight_fails_closed(
    probe: FakeProbe, message: str
) -> None:
    with pytest.raises(X2BSourceGateError, match=message):
        _monitor(probe).preflight()


def test_resource_monitor_stops_after_sustained_low_memory(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monitor = _monitor(FakeProbe(available=iter((5 * GIB, 1 * GIB, 1 * GIB, 1 * GIB))))
    moments = iter((0.0, 5.0, 10.0))
    monkeypatch.setattr(source_gate.time, "monotonic", lambda: next(moments))
    monitor.preflight()

    monitor.checkpoint()
    monitor.checkpoint()
    with pytest.raises(X2BSourceGateError, match="sustained low"):
        monitor.checkpoint()


def test_resource_monitor_checkpoint_fails_closed() -> None:
    uninitialized = _monitor(FakeProbe())
    with pytest.raises(X2BSourceGateError, match="not initialized"):
        uninitialized.checkpoint()

    rss = _monitor(FakeProbe(rss=2 * GIB))
    rss.low_readings = []
    with pytest.raises(X2BSourceGateError, match="process-memory"):
        rss.checkpoint()

    disk = _monitor(FakeProbe(disk=19 * GIB))
    disk.low_readings = []
    with pytest.raises(X2BSourceGateError, match="free-disk"):
        disk.checkpoint()


def test_metrics_and_source_stop_rule() -> None:
    expected = np.asarray((0, 0, 1, 1), dtype=np.int64)
    metrics = source_gate._binary_metrics(
        expected, np.asarray((0.1, 0.2, 0.8, 0.9), dtype=np.float64)
    )
    assert metrics["accuracy"] == 1.0
    assert metrics["confusion_matrix"] == {"tn": 2, "fp": 0, "fn": 0, "tp": 2}

    protocol = load_x2b_protocol(PROTOCOL)
    representation_metrics = {
        name: {"overall": {"roc_auc": 0.995, "pr_auc": 0.996}}
        for name in source_gate.REPRESENTATION_IDS
    }
    decision = source_gate._source_stop_decision(representation_metrics, protocol)
    assert decision["status"] == "STOP_SOURCE_SHORTCUT"

    representation_metrics["D"]["overall"]["roc_auc"] = 0.95
    decision = source_gate._source_stop_decision(representation_metrics, protocol)
    assert decision["status"] == "PASS_CONTINUE_X2B"

    single_class = source_gate._binary_metrics(
        np.asarray((1, 1), dtype=np.int64),
        np.asarray((0.2, 0.8), dtype=np.float64),
    )
    assert single_class["roc_auc"] is None
    assert source_gate._ratio(1, 0) == 0.0


@pytest.mark.parametrize(
    ("count", "bucket"),
    (
        (1, "singleton"),
        (2, "rare"),
        (6, "common"),
        (21, "frequent"),
        (101, "highest_concentration"),
    ),
)
def test_domain_frequency_buckets(count: int, bucket: str) -> None:
    assert source_gate._domain_bucket(count) == bucket


def test_source_gate_runs_on_bounded_private_fixture(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "repository"
    root.mkdir()
    data = root / "private"
    data.mkdir()
    database_path = data / "development.sqlite3"
    _create_database(database_path)
    aggregate_path = data / "aggregate.json"
    leakage_path = data / "leakage.json"
    aggregate_path.write_text("{}", encoding="utf-8")
    leakage_path.write_text("{}", encoding="utf-8")
    protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
    protocol["inputs"] = {
        "database_path": "private/development.sqlite3",
        "database_sha256": _digest(database_path),
        "database_bytes": database_path.stat().st_size,
        "aggregate_analysis_path": "private/aggregate.json",
        "aggregate_analysis_sha256": _digest(aggregate_path),
        "leakage_report_path": "private/leakage.json",
        "leakage_report_sha256": _digest(leakage_path),
        "partitions": {"train": 8, "validation": 4, "calibration": 4},
        "sources": [source_gate.SOURCE_PHI, source_gate.SOURCE_PHRESH],
    }
    protocol_path = root / "protocol.json"
    protocol_path.write_text(json.dumps(protocol), encoding="utf-8")
    monkeypatch.setattr(source_gate, "SystemResourceProbe", FakeProbe)

    def fake_hash(texts: tuple[str, ...], *, dimension: int) -> csr_matrix:
        del dimension
        values = np.asarray(
            [[1.0, float("phresh" in text), float(len(text) % 3)] for text in texts],
            dtype=np.float32,
        )
        return csr_matrix(values)

    monkeypatch.setattr(source_gate, "hash_url_texts", fake_hash)
    output = root / "private/output.json"

    report = source_gate.run_source_identity_gate(
        repository_root=root,
        protocol_path=protocol_path,
        output_path=output,
    )

    assert output.is_file()
    assert report["phishing_candidate_matrix_started"] is False
    assert set(report["representations"]) == set("ABCDEF")
    assert report["privacy"]["row_predictions_persisted"] is False
    assert json.loads(output.read_text(encoding="utf-8"))["report_version"] == (
        source_gate.REPORT_VERSION
    )
    with pytest.raises(X2BSourceGateError, match="already exists"):
        source_gate.run_source_identity_gate(
            repository_root=root,
            protocol_path=protocol_path,
            output_path=output,
        )


def test_database_guards_and_safe_helpers(tmp_path: Path) -> None:
    protocol = load_x2b_protocol(PROTOCOL)
    with pytest.raises(X2BSourceGateError, match="unavailable"):
        source_gate._open_database(tmp_path / "missing.sqlite3")
    with pytest.raises(X2BSourceGateError, match="leaves"):
        source_gate._require_within(tmp_path.parent, tmp_path)
    with pytest.raises(X2BSourceGateError, match="section"):
        source_gate._mapping({}, "missing")

    empty = sqlite3.connect(":memory:")
    empty.execute(
        "CREATE TABLE records (source TEXT, partition_name TEXT, "
        "registered_domain_digest TEXT)"
    )
    with pytest.raises(X2BSourceGateError, match="partition counts"):
        source_gate._verify_database(empty, protocol)
    with pytest.raises(X2BSourceGateError, match="approved source"):
        source_gate._source_counts(empty, "train")
    monitor = _monitor(FakeProbe())
    monitor.preflight()
    with pytest.raises(X2BSourceGateError, match="domains"):
        source_gate._training_domain_counts(empty, monitor)
    empty.close()

    assert json.loads(source_gate.report_json({"safe": True})) == {"safe": True}
    probe = source_gate.SystemResourceProbe()
    assert probe.available_memory_bytes() > 0
    assert probe.process_rss_bytes() > 0
    assert probe.free_disk_bytes(ROOT) > 0


def _create_database(path: Path) -> None:
    database = sqlite3.connect(path)
    database.executescript(
        """
        CREATE TABLE records (
          record_id TEXT NOT NULL UNIQUE,
          source TEXT NOT NULL,
          label INTEGER NOT NULL,
          registered_domain_digest TEXT NOT NULL,
          hard_component_id TEXT,
          features BLOB NOT NULL,
          domain_preserving_suffix_text TEXT NOT NULL,
          domain_masked_suffix_text TEXT NOT NULL,
          domain_masked_suffix_removed TEXT NOT NULL,
          partition_name TEXT
        );
        """
    )
    rows: list[tuple[Any, ...]] = []
    index = 0
    for partition, count_per_cell in (
        ("train", 2),
        ("validation", 1),
        ("calibration", 1),
    ):
        for source_index, source in enumerate(
            (source_gate.SOURCE_PHI, source_gate.SOURCE_PHRESH)
        ):
            for label in (0, 1):
                for _ in range(count_per_cell):
                    index += 1
                    values = [float(source_index), float(label)] + [0.0] * (
                        len(URL_FEATURE_NAMES) - 2
                    )
                    marker = "phresh" if source_index else "phi"
                    rows.append(
                        (
                            f"{index:08d}",
                            source,
                            label,
                            f"domain-{index}",
                            f"component-{index}",
                            struct.pack(f"<{len(values)}d", *values),
                            f"preserve {marker} {index}",
                            f"masked {marker} {index}",
                            f"resistant {marker} {index}",
                            partition,
                        )
                    )
    database.executemany("INSERT INTO records VALUES (?,?,?,?,?,?,?,?,?,?)", rows)
    database.commit()
    database.close()


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

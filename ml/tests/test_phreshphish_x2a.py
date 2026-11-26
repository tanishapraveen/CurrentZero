"""Frozen protocol and safe adaptation tests for PhreshPhish X2A."""

from __future__ import annotations

import importlib.util
import sys
from datetime import date
from pathlib import Path

import pyarrow as pa
import pytest

SCRIPT = Path(__file__).parents[2] / "scripts" / "phreshphish_x2a.py"
sys.path.insert(0, str(SCRIPT.parents[1]))
SPEC = importlib.util.spec_from_file_location("phreshphish_x2a", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
x2a = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = x2a
SPEC.loader.exec_module(x2a)


def test_preaccess_freeze_matches_train_evidence_and_consumed_test_state() -> None:
    result = x2a.validate_preaccess(Path(__file__).parents[2])
    assert result["train_shards"] == 56
    assert result["train_rows"] == 498_255
    assert result["projected_bytes"] == 34_037_387
    assert result["metadata_bytes"] == 112_549
    assert result["response_body_bytes"] == 34_149_936


def test_frozen_schema_matches_observed_pinned_train_arrow_types() -> None:
    expected_schema = {
        "sha256": "large_string",
        "url": "large_string",
        "label": "large_string",
        "date": "date32[day]",
        "target": "large_string",
    }
    protocol = x2a._load_json(Path(__file__).parents[2] / x2a.PROTOCOL)
    assert expected_schema == x2a.EXPECTED_ARROW_SCHEMA
    assert expected_schema == protocol["transport"]["expected_schema"]


def test_only_train_records_are_selected() -> None:
    root = Path(__file__).parents[2]
    manifest = x2a._load_json(root / x2a.MANIFEST)
    evidence = x2a._load_json(root / x2a.X0_EVIDENCE)
    files, inventory = x2a._train_records(manifest, evidence)
    assert len(files) == len(inventory) == 56
    assert all(str(item["path"]).startswith("data/train-") for item in files)
    assert all(str(item["path"]).startswith("data/train-") for item in inventory)


def test_batch_adapter_maps_only_approved_fields_without_repr_leakage() -> None:
    batch = pa.record_batch(
        [
            pa.array(["a" * 64], type=pa.large_string()),
            pa.array(
                ["https://example.com/help?token=private"],
                type=pa.large_string(),
            ),
            pa.array(["phish"], type=pa.large_string()),
            pa.array([date(2025, 1, 2)]),
            pa.array(["Example Brand"], type=pa.large_string()),
        ],
        names=list(x2a.PROJECTED_COLUMNS),
    )
    rows = x2a._batch_rows(batch, path="data/train-000.parquet", offset=0)
    assert len(rows) == 1 and rows[0].label == 1
    assert rows[0].observed_date == date(2025, 1, 2)
    assert "private" not in repr(rows[0])
    assert "Example Brand" not in repr(rows[0])


def test_batch_adapter_fails_closed_on_bad_identifier_or_label() -> None:
    def batch(identifier: str, label: str) -> pa.RecordBatch:
        return pa.record_batch(
            [
                pa.array([identifier]),
                pa.array(["https://example.com"]),
                pa.array([label]),
                pa.array([date(2025, 1, 2)]),
                pa.array([None], type=pa.string()),
            ],
            names=list(x2a.PROJECTED_COLUMNS),
        )

    with pytest.raises(x2a.X2ASafetyError, match="identifier"):
        x2a._batch_rows(batch("bad", "phish"), path="data/train-000.parquet", offset=0)
    with pytest.raises(x2a.X2ASafetyError, match="label"):
        x2a._batch_rows(
            batch("a" * 64, "unknown"), path="data/train-000.parquet", offset=0
        )

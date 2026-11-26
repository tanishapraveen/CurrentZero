"""Safety and deterministic-metadata tests for the PhreshPhish X0 tool."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

import pytest

SCRIPT = Path(__file__).parents[2] / "scripts" / "phreshphish_x0.py"
SPEC = importlib.util.spec_from_file_location("phreshphish_x0", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
x0 = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = x0
SPEC.loader.exec_module(x0)


def _entry(path: str, size: int = 10) -> dict[str, Any]:
    return {
        "type": "file",
        "path": path,
        "size": size,
        "oid": "a" * 40,
        "lfs": {"oid": "b" * 64},
        "xetHash": "c" * 64,
    }


def test_canonical_json_and_intervals_are_deterministic() -> None:
    assert x0.canonical_json_bytes({"b": 2, "a": 1}) == b'{"a":1,"b":2}\n'
    assert x0.sha256_json({"a": 1}) == x0.sha256_json({"a": 1})
    merged = x0.merge_intervals(
        (x0.ByteInterval(10, 19), x0.ByteInterval(0, 4), x0.ByteInterval(5, 9))
    )
    assert merged == (x0.ByteInterval(0, 19),)
    assert x0.intersections(
        x0.ByteInterval(4, 12),
        (x0.ByteInterval(0, 5), x0.ByteInterval(10, 15)),
    ) == (x0.ByteInterval(4, 5), x0.ByteInterval(10, 12))
    assert x0.intervals_overlap(x0.ByteInterval(0, 3), x0.ByteInterval(3, 4))
    assert not x0.intervals_overlap(x0.ByteInterval(0, 2), x0.ByteInterval(3, 4))
    with pytest.raises(x0.X0SafetyError, match="Invalid"):
        x0.merge_intervals((x0.ByteInterval(2, 1),))


def test_manifest_classification_and_pinned_pagination() -> None:
    data = x0._manifest_file(_entry("data/train-007.parquet", 123))
    assert data is not None
    assert data["split"] == "train"
    assert data["shard_index"] == 7
    assert data["storage_backend"] == "xet"
    benchmark = x0._manifest_file(_entry("benchmark/benchmark-005/12.txt"))
    assert benchmark is not None
    assert benchmark["split"] == "benchmark-005"
    support = x0._manifest_file(_entry("benchmark/benign.txt", 5))
    assert support is not None
    assert support["category"] == "benchmark_support"
    assert support["shard_index"] is None
    assert x0._manifest_file(_entry("README.md")) is None
    prefix = (
        "https://huggingface.co/api/datasets/phreshphish/phreshphish/tree/"
        f"{x0.DATASET_REVISION}"
    )
    next_url = f"{prefix}?cursor=opaque"
    assert x0._parse_next_link(f'<{next_url}>; rel="next"') == next_url
    assert x0._parse_next_link(None) is None
    with pytest.raises(x0.X0SafetyError, match="pinned revision"):
        x0._parse_next_link(
            '<https://huggingface.co/api/datasets/example/other/tree/main>; rel="next"'
        )


def test_manifest_rejects_invalid_metadata_and_count() -> None:
    bad = _entry("data/train-000.parquet")
    bad["xetHash"] = "bad"
    with pytest.raises(x0.X0SafetyError, match="Xet"):
        x0._manifest_file(bad)
    with pytest.raises(x0.X0SafetyError, match="file count"):
        x0.build_manifest([_entry("data/train-000.parquet")], retrieved_at="now")
    with pytest.raises(x0.X0SafetyError, match="declared data shard"):
        x0._pinned_resolve_url("data/../README.md")


def test_build_manifest_exact_safe_totals(monkeypatch: pytest.MonkeyPatch) -> None:
    entries = [_entry(f"data/train-{index:03d}.parquet", 10) for index in range(56)]
    entries += [_entry(f"data/test-{index:03d}.parquet", 20) for index in range(21)]
    entries += [
        _entry(f"benchmark/benchmark-005/{index}.txt", 1) for index in range(975)
    ]
    entries.append(_entry("benchmark/benign.txt", 5))
    entries += [
        _entry("README.md", 2),
        _entry(".gitattributes", 3),
        _entry(".gitignore", 4),
    ]
    manifest = x0.build_manifest(entries, retrieved_at="2026-08-07T00:00:00Z")
    assert manifest["counts"] == {
        "train_shards": 56,
        "test_shards": 21,
        "benchmark_shards": 975,
        "benchmark_support_files": 1,
        "benchmark_files_total": 976,
        "total_payload_files": 1053,
        "repository_metadata_files": 3,
        "repository_files_total": 1056,
    }
    assert manifest["totals"] == {
        "train_bytes": 560,
        "test_bytes": 420,
        "benchmark_bytes": 980,
        "dataset_payload_bytes": 1960,
        "repository_metadata_bytes": 9,
        "repository_all_files_bytes": 1969,
    }
    assert len(json.dumps(manifest["files_digest"])) == 66
    monkeypatch.setattr(x0, "_APPROVED_REDIRECT_SUFFIXES", (".example",))
    assert x0._approved_transport_url("https://files.example/path")
    assert not x0._approved_transport_url("http://files.example/path")
    assert not x0._approved_transport_url("https://evil.invalid/path")


def test_sparse_reader_refuses_unbounded_operations_without_network() -> None:
    reader = object.__new__(x0.PinnedSparseRangeFile)
    reader.size = 100
    reader.position = 0
    reader.stage = "metadata"
    reader.client_reads = []
    reader.allowed = ()
    reader.transfers = []
    with pytest.raises(x0.X0SafetyError, match="seek"):
        reader.seek(-1)
    with pytest.raises(x0.X0SafetyError, match="seek mode"):
        reader.seek(0, 99)
    reader.position = 0
    assert reader.readable() and reader.seekable()
    assert reader.tell() == 0
    assert reader.seek(-4, 2) == 96
    reader.position = 0
    assert reader.read(4) == b"\x00\x00\x00\x00"
    reader.size = 20 * 1024 * 1024
    reader.position = 0
    with pytest.raises(x0.X0SafetyError, match="unbounded"):
        reader.read()


def test_safe_directory_snapshot_contains_only_aggregate_digest(tmp_path: Path) -> None:
    nested = tmp_path / "nested"
    nested.mkdir()
    (nested / "file.bin").write_bytes(b"abc")
    snapshot = x0._directory_snapshot((tmp_path,))
    assert snapshot["file_count"] == 1
    assert snapshot["total_bytes"] == 3
    assert len(str(snapshot["inventory_digest"])) == 64

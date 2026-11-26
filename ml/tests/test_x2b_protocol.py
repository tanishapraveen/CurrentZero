from __future__ import annotations

import json
from pathlib import Path

import pytest

from security_analyzer_v1_ml.x2b_protocol import (
    X2BProtocolError,
    load_x2b_protocol,
    protocol_digest,
    verify_input_digests,
)

ROOT = Path(__file__).resolve().parents[2]
PROTOCOL = ROOT / "ml/configs/x2b_url_protocol.json"


def test_frozen_protocol_loads_and_has_stable_digest() -> None:
    protocol = load_x2b_protocol(PROTOCOL)

    assert protocol_digest(protocol) == (
        "a54bbbb348f86c945571e0daa6b37908b4ac9aea659c1e062ef3993d14413069"
    )


def test_protocol_rejects_material_gate_change(tmp_path: Path) -> None:
    protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
    protocol["source_gate"]["near_perfect_minimum_roc_auc"] = 0.98
    changed = tmp_path / "changed.json"
    changed.write_text(json.dumps(protocol), encoding="utf-8")

    with pytest.raises(X2BProtocolError, match="near_perfect"):
        load_x2b_protocol(changed)


def test_protocol_rejects_prohibited_boundary_change(tmp_path: Path) -> None:
    protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
    protocol["state_boundaries"]["phreshphish_test_access_forbidden"] = False
    changed = tmp_path / "changed.json"
    changed.write_text(json.dumps(protocol), encoding="utf-8")

    with pytest.raises(X2BProtocolError, match="boundary"):
        load_x2b_protocol(changed)


@pytest.mark.skip(
    reason="Sprint 3 retention closed: private inputs deleted; do not reacquire"
)
def test_frozen_x2a_inputs_match_protocol() -> None:
    protocol = load_x2b_protocol(PROTOCOL)

    verify_input_digests(protocol, ROOT)


@pytest.mark.parametrize(
    ("contents", "message"),
    (
        (b"not json", "invalid JSON"),
        (b"[]", "root must be an object"),
    ),
)
def test_protocol_rejects_invalid_documents(
    tmp_path: Path, contents: bytes, message: str
) -> None:
    path = tmp_path / "protocol.json"
    path.write_bytes(contents)

    with pytest.raises(X2BProtocolError, match=message):
        load_x2b_protocol(path)


def test_protocol_rejects_missing_and_oversized_documents(tmp_path: Path) -> None:
    with pytest.raises(X2BProtocolError, match="missing"):
        load_x2b_protocol(tmp_path / "missing.json")
    oversized = tmp_path / "oversized.json"
    oversized.write_bytes(b" " * (128 * 1024 + 1))
    with pytest.raises(X2BProtocolError, match="byte limit"):
        load_x2b_protocol(oversized)


@pytest.mark.parametrize(
    ("mutation", "message"),
    (
        (("protocol_schema_version",), "schema"),
        (("experiment_id",), "identity"),
        (("execution", "dense_character_matrices_forbidden"), "Dense"),
        (("source_gate", "representations"), "representations"),
        (("candidates",), "candidate list"),
        (("hash_diagnostic", "dimensions"), "hash dimensions"),
    ),
)
def test_protocol_rejects_other_material_changes(
    tmp_path: Path, mutation: tuple[str, ...], message: str
) -> None:
    protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
    if mutation in {
        ("protocol_schema_version",),
        ("experiment_id",),
        ("candidates",),
    }:
        protocol[mutation[0]] = "changed"
    elif mutation == ("source_gate", "representations"):
        protocol[mutation[0]][mutation[1]] = ["A"]
    elif mutation == ("hash_diagnostic", "dimensions"):
        protocol[mutation[0]][mutation[1]] = [262144]
    else:
        protocol[mutation[0]][mutation[1]] = False
    changed = tmp_path / "changed.json"
    changed.write_text(json.dumps(protocol), encoding="utf-8")

    with pytest.raises(X2BProtocolError, match=message):
        load_x2b_protocol(changed)


def test_input_verification_rejects_bad_paths_and_digests(tmp_path: Path) -> None:
    protocol = load_x2b_protocol(PROTOCOL)
    bad_path = json.loads(json.dumps(protocol))
    bad_path["inputs"]["database_path"] = "../outside.sqlite3"
    with pytest.raises(X2BProtocolError, match="leaves"):
        verify_input_digests(bad_path, ROOT)

    missing = json.loads(json.dumps(protocol))
    missing["inputs"]["database_path"] = "missing.sqlite3"
    with pytest.raises(X2BProtocolError, match="unavailable"):
        verify_input_digests(missing, tmp_path)

    private = tmp_path / "input.bin"
    private.write_bytes(b"approved")
    changed = json.loads(json.dumps(protocol))
    for prefix in ("database", "aggregate_analysis", "leakage_report"):
        changed["inputs"][f"{prefix}_path"] = "input.bin"
        changed["inputs"][f"{prefix}_sha256"] = "0" * 64
    with pytest.raises(X2BProtocolError, match="digest changed"):
        verify_input_digests(changed, tmp_path)


def test_protocol_rejects_missing_sections_and_changed_candidate_ids(
    tmp_path: Path,
) -> None:
    missing_section = json.loads(PROTOCOL.read_text(encoding="utf-8"))
    del missing_section["execution"]
    missing_path = tmp_path / "missing-section.json"
    missing_path.write_text(json.dumps(missing_section), encoding="utf-8")
    with pytest.raises(X2BProtocolError, match=r"execution.*invalid"):
        load_x2b_protocol(missing_path)

    changed_candidates = json.loads(PROTOCOL.read_text(encoding="utf-8"))
    changed_candidates["candidates"][0]["candidate_id"] = "changed"
    changed_path = tmp_path / "changed-candidates.json"
    changed_path.write_text(json.dumps(changed_candidates), encoding="utf-8")
    with pytest.raises(X2BProtocolError, match="candidate matrix changed"):
        load_x2b_protocol(changed_path)


def test_input_verification_rejects_missing_path_or_digest() -> None:
    protocol = load_x2b_protocol(PROTOCOL)
    del protocol["inputs"]["database_sha256"]

    with pytest.raises(X2BProtocolError, match="path or digest is invalid"):
        verify_input_digests(protocol, ROOT)

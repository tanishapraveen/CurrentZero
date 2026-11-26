"""Frozen protocol and corpus integrity tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from security_analyzer_v1_ml.shadow_protocol import (
    EXPECTED_AUTHORED_CASES,
    EXPECTED_VALIDATION_ROWS,
    ShadowProtocolError,
    _list,
    _list_of_mappings,
    _mapping,
    file_sha256,
    load_shadow_protocol,
)

ROOT = Path(__file__).resolve().parents[2]


def test_repository_shadow_protocol_and_corpus_are_frozen() -> None:
    protocol = load_shadow_protocol(ROOT, ROOT / "ml/configs/b1_shadow_protocol.json")

    assert protocol.bindings["authored_case_count"] == EXPECTED_AUTHORED_CASES
    assert protocol.values["private_validation_corpus"]["expected_rows"] == (
        EXPECTED_VALIDATION_ROWS
    )
    assert protocol.gates["minimum_labeled_support_per_escalation_branch"] == 200
    assert len(protocol.sha256) == 64


def test_file_sha256_is_stable(tmp_path: Path) -> None:
    path = tmp_path / "value.bin"
    path.write_bytes(b"shadow")

    assert file_sha256(path) == (
        "0bb09d80600eec3eb9d7793a6f859bedde2a2d83899b70bd78e961ed674b32f4"
    )


@pytest.mark.parametrize(
    ("mutation", "message"),
    (
        (lambda value: value.update(protocol_schema_version="changed"), "schema"),
        (lambda value: value.update(approval_state="public"), "research-only"),
        (
            lambda value: value["bindings"].update(artifact_id="changed"),
            "artifact_id",
        ),
        (
            lambda value: value["private_validation_corpus"].update(partition="train"),
            "partition",
        ),
        (
            lambda value: value["private_validation_corpus"].update(expected_rows=1),
            "row-count",
        ),
        (
            lambda value: value["private_validation_corpus"].update(
                source_class_counts=[]
            ),
            "counts",
        ),
        (
            lambda value: value["private_validation_corpus"].update(allowed_columns=[]),
            "allowlist",
        ),
    ),
)
def test_protocol_rejects_frozen_binding_changes(
    tmp_path: Path, mutation: object, message: str
) -> None:
    root = _copy_freeze(tmp_path)
    path = root / "ml/configs/b1_shadow_protocol.json"
    value = json.loads(path.read_text(encoding="utf-8"))
    mutation(value)  # type: ignore[operator]
    path.write_text(json.dumps(value), encoding="utf-8")

    with pytest.raises(ShadowProtocolError, match=message):
        load_shadow_protocol(root, path)


def test_protocol_rejects_changed_corpus_digest(tmp_path: Path) -> None:
    root = _copy_freeze(tmp_path)
    corpus = root / "ml/configs/b1_shadow_authored_corpus.json"
    corpus.write_text("{}", encoding="utf-8")

    with pytest.raises(ShadowProtocolError, match="integrity"):
        load_shadow_protocol(root, root / "ml/configs/b1_shadow_protocol.json")


def test_protocol_rejects_invalid_json_and_outside_path(tmp_path: Path) -> None:
    invalid = tmp_path / "invalid.json"
    invalid.write_text("[]", encoding="utf-8")
    with pytest.raises(ShadowProtocolError, match="root"):
        load_shadow_protocol(tmp_path, invalid)

    outside = tmp_path.parent / "outside-shadow.json"
    outside.write_text("{}", encoding="utf-8")
    try:
        with pytest.raises(ShadowProtocolError, match="leaves"):
            load_shadow_protocol(tmp_path, outside)
    finally:
        outside.unlink()


@pytest.mark.parametrize(
    ("mutation", "message"),
    (
        (
            lambda value: value.update(corpus_schema_version="changed"),
            "corpus schema",
        ),
        (lambda value: value.update(case_count=1), "declared count"),
        (lambda value: value.update(network_contact=True), "network"),
        (lambda value: value.update(families=[]), "count or uniqueness"),
    ),
)
def test_protocol_rejects_invalid_authored_corpus(
    tmp_path: Path, mutation: object, message: str
) -> None:
    root = _copy_freeze(tmp_path)
    corpus_path = root / "ml/configs/b1_shadow_authored_corpus.json"
    corpus = json.loads(corpus_path.read_text(encoding="utf-8"))
    mutation(corpus)  # type: ignore[operator]
    corpus_path.write_text(json.dumps(corpus), encoding="utf-8")
    protocol_path = root / "ml/configs/b1_shadow_protocol.json"
    protocol = json.loads(protocol_path.read_text(encoding="utf-8"))
    protocol["bindings"]["authored_corpus_sha256"] = file_sha256(corpus_path)
    protocol_path.write_text(json.dumps(protocol), encoding="utf-8")

    with pytest.raises(ShadowProtocolError, match=message):
        load_shadow_protocol(root, protocol_path)


def test_protocol_internal_shape_guards_reject_wrong_types() -> None:
    with pytest.raises(ShadowProtocolError, match="object"):
        _mapping({"value": []}, "value")
    with pytest.raises(ShadowProtocolError, match="list"):
        _list({"value": {}}, "value")
    with pytest.raises(ShadowProtocolError, match="mapping list"):
        _list_of_mappings({"value": [1]}, "value")


def _copy_freeze(tmp_path: Path) -> Path:
    config = tmp_path / "ml/configs"
    config.mkdir(parents=True)
    protocol = json.loads(
        (ROOT / "ml/configs/b1_shadow_protocol.json").read_text(encoding="utf-8")
    )
    corpus_source = ROOT / "ml/configs/b1_shadow_authored_corpus.json"
    corpus = corpus_source.read_bytes()
    (config / "b1_shadow_authored_corpus.json").write_bytes(corpus)
    protocol["bindings"]["authored_corpus_sha256"] = file_sha256(corpus_source)
    (config / "b1_shadow_protocol.json").write_text(
        json.dumps(protocol), encoding="utf-8"
    )
    return tmp_path

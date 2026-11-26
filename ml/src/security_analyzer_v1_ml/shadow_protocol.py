"""Frozen Sprint 3C-B protocol loading and identity checks."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final, cast

from security_analyzer_v1.analysis.url.role_b import (
    ROLE_B_RESEARCH_POLICY_VERSION,
)

SHADOW_PROTOCOL_SCHEMA_VERSION: Final = "b1-shadow-protocol-1.0.0"
SHADOW_CORPUS_SCHEMA_VERSION: Final = "b1-shadow-authored-corpus-1.0.0"
EXPECTED_ARTIFACT_ID: Final = "x2b-b1-domain-preserving-source-class-balanced"
EXPECTED_ARTIFACT_VERSION: Final = "1.0.0-research.1"
EXPECTED_MANIFEST_SHA256: Final = (
    "180c73b2f88e52bf8944ab2ee285efa2b21003c4b969d2980cc83a3fc00125d6"
)
EXPECTED_DATABASE_SHA256: Final = (
    "86690a2ee4a33d44a0d2aa858f2c79d38738520fe07ccf634912af380301777b"
)
EXPECTED_DATABASE_BYTES: Final = 1_323_446_272
EXPECTED_VALIDATION_ROWS: Final = 80_679
EXPECTED_AUTHORED_CASES: Final = 148
EXPECTED_THRESHOLD: Final = 0.6245134472846985
EXPECTED_RETENTION_DEADLINE: Final = "2026-09-10"
EXPECTED_SOURCE_CLASS_COUNTS: Final = (
    ("phiusiil-non-final", 0, 16_729),
    ("phiusiil-non-final", 1, 10_159),
    ("phreshphish-train", 0, 26_986),
    ("phreshphish-train", 1, 26_805),
)


class ShadowProtocolError(ValueError):
    """Fail-closed error for a changed or malformed frozen protocol."""


@dataclass(frozen=True, slots=True)
class ShadowProtocol:
    path: Path
    sha256: str
    values: dict[str, Any]

    @property
    def bindings(self) -> dict[str, Any]:
        return cast(dict[str, Any], self.values["bindings"])

    @property
    def gates(self) -> dict[str, Any]:
        return cast(dict[str, Any], self.values["shadow_policy_validation_gates"])


def load_shadow_protocol(repository_root: Path, protocol_path: Path) -> ShadowProtocol:
    """Load and validate every immutable identity needed before evaluation."""

    root = repository_root.resolve(strict=True)
    path = _inside_root(root, protocol_path)
    values = _load_object(path)
    if values.get("protocol_schema_version") != SHADOW_PROTOCOL_SCHEMA_VERSION:
        raise ShadowProtocolError("Shadow protocol schema changed")
    if values.get("approval_state") != "research_only_dark":
        raise ShadowProtocolError("Shadow protocol is not research-only and dark")

    bindings = _mapping(values, "bindings")
    expected_bindings: dict[str, object] = {
        "artifact_id": EXPECTED_ARTIFACT_ID,
        "artifact_version": EXPECTED_ARTIFACT_VERSION,
        "artifact_manifest_sha256": EXPECTED_MANIFEST_SHA256,
        "role_b_policy_version": ROLE_B_RESEARCH_POLICY_VERSION,
        "operating_threshold": EXPECTED_THRESHOLD,
        "threshold_input": "uncalibrated_positive_class_probability",
        "authored_case_count": EXPECTED_AUTHORED_CASES,
        "development_database_sha256": EXPECTED_DATABASE_SHA256,
        "development_database_bytes": EXPECTED_DATABASE_BYTES,
        "retention_deadline": EXPECTED_RETENTION_DEADLINE,
    }
    for key, expected in expected_bindings.items():
        if bindings.get(key) != expected:
            raise ShadowProtocolError(f"Frozen binding changed: {key}")

    corpus = _mapping(values, "private_validation_corpus")
    if corpus.get("partition") != "validation":
        raise ShadowProtocolError("Private partition binding changed")
    if corpus.get("expected_rows") != EXPECTED_VALIDATION_ROWS:
        raise ShadowProtocolError("Private row-count binding changed")
    counts = tuple(
        (str(item["source"]), int(item["label"]), int(item["count"]))
        for item in _list_of_mappings(corpus, "source_class_counts")
    )
    if counts != EXPECTED_SOURCE_CLASS_COUNTS or sum(item[2] for item in counts) != (
        EXPECTED_VALIDATION_ROWS
    ):
        raise ShadowProtocolError("Private source/class counts changed")
    if corpus.get("allowed_columns") != [
        "record_id",
        "source",
        "label",
        "features",
        "partition_name",
        "domain_preserving_suffix_text",
    ]:
        raise ShadowProtocolError("Private field allowlist changed")

    authored_path = _inside_root(root, root / str(bindings["authored_corpus_path"]))
    digest = file_sha256(authored_path)
    if digest != bindings.get("authored_corpus_sha256"):
        raise ShadowProtocolError("Authored corpus integrity check failed")
    authored = _load_object(authored_path)
    _validate_authored_corpus(authored)

    return ShadowProtocol(path=path, sha256=file_sha256(path), values=values)


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _validate_authored_corpus(values: dict[str, Any]) -> None:
    if values.get("corpus_schema_version") != SHADOW_CORPUS_SCHEMA_VERSION:
        raise ShadowProtocolError("Authored corpus schema changed")
    if values.get("case_count") != EXPECTED_AUTHORED_CASES:
        raise ShadowProtocolError("Authored corpus declared count changed")
    if values.get("network_contact") is not False:
        raise ShadowProtocolError("Authored corpus network boundary changed")
    families = _list_of_mappings(values, "families")
    urls = [str(url) for family in families for url in _list(family, "urls")]
    if len(urls) != EXPECTED_AUTHORED_CASES or len(set(urls)) != len(urls):
        raise ShadowProtocolError("Authored corpus count or uniqueness changed")


def _load_object(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ShadowProtocolError("Frozen JSON is unavailable or invalid") from error
    if not isinstance(value, dict):
        raise ShadowProtocolError("Frozen JSON root must be an object")
    return cast(dict[str, Any], value)


def _mapping(values: dict[str, Any], key: str) -> dict[str, Any]:
    value = values.get(key)
    if not isinstance(value, dict):
        raise ShadowProtocolError(f"Frozen object is invalid: {key}")
    return cast(dict[str, Any], value)


def _list(values: dict[str, Any], key: str) -> list[Any]:
    value = values.get(key)
    if not isinstance(value, list):
        raise ShadowProtocolError(f"Frozen list is invalid: {key}")
    return value


def _list_of_mappings(values: dict[str, Any], key: str) -> list[dict[str, Any]]:
    result = _list(values, key)
    if any(not isinstance(item, dict) for item in result):
        raise ShadowProtocolError(f"Frozen mapping list is invalid: {key}")
    return result


def _inside_root(root: Path, path: Path) -> Path:
    candidate = path if path.is_absolute() else root / path
    try:
        resolved = candidate.resolve(strict=True)
        resolved.relative_to(root)
    except (OSError, ValueError) as error:
        raise ShadowProtocolError("Frozen path leaves the repository") from error
    if not resolved.is_file() or resolved.is_symlink():
        raise ShadowProtocolError("Frozen path must be a regular file")
    return resolved

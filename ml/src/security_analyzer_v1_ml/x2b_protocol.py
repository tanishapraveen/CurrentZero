"""Strict loader and pre-result guards for the frozen X2B protocol."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Final, cast

from security_analyzer_v1.modeling.json_io import canonical_json_bytes

PROTOCOL_SCHEMA_VERSION: Final = "x2b-url-protocol-1.0.0"
EXPECTED_EXPERIMENT_ID: Final = "v2-sprint-3b-url-x2b-source-diverse-1"
EXPECTED_CANDIDATE_IDS: Final = tuple(
    ("A1", "A2", "A3", "B1", "B2", "B3", "B4", "C1", "C2", "C3", "C4")
)
EXPECTED_SOURCE_REPRESENTATIONS: Final = tuple("ABCDEF")
EXPECTED_HASH_DIMENSIONS: Final = (1 << 18, 1 << 19, 1 << 20)


class X2BProtocolError(ValueError):
    """Raised when the pre-result X2B protocol is missing or changed."""


def load_x2b_protocol(path: Path) -> dict[str, Any]:
    """Load the bounded JSON protocol and enforce its material frozen fields."""

    if not path.is_file() or path.is_symlink():
        raise X2BProtocolError("X2B protocol is missing or is a symbolic link")
    raw = path.read_bytes()
    if len(raw) > 128 * 1024:
        raise X2BProtocolError("X2B protocol exceeds its byte limit")
    try:
        value = json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise X2BProtocolError("X2B protocol is invalid JSON") from error
    if not isinstance(value, dict):
        raise X2BProtocolError("X2B protocol root must be an object")
    protocol = cast(dict[str, Any], value)
    _validate_protocol(protocol)
    return protocol


def protocol_digest(protocol: dict[str, Any]) -> str:
    """Return the canonical SHA-256 used to bind an X2B run to its protocol."""

    return hashlib.sha256(canonical_json_bytes(protocol)).hexdigest()


def verify_input_digests(protocol: dict[str, Any], repository_root: Path) -> None:
    """Fail closed when any frozen X2A input differs from the approved bytes."""

    inputs = _mapping(protocol, "inputs")
    for prefix in ("database", "aggregate_analysis", "leakage_report"):
        configured = inputs.get(f"{prefix}_path")
        expected = inputs.get(f"{prefix}_sha256")
        if not isinstance(configured, str) or not isinstance(expected, str):
            raise X2BProtocolError("X2B input path or digest is invalid")
        candidate = (repository_root.resolve() / configured).resolve(strict=False)
        try:
            candidate.relative_to(repository_root.resolve())
        except ValueError as error:
            raise X2BProtocolError("X2B input leaves the repository") from error
        if not candidate.is_file() or candidate.is_symlink():
            raise X2BProtocolError("Frozen X2A input is unavailable")
        digest = hashlib.sha256()
        with candidate.open("rb") as handle:
            for block in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(block)
        if digest.hexdigest() != expected:
            raise X2BProtocolError("Frozen X2A input digest changed")


def _validate_protocol(protocol: dict[str, Any]) -> None:
    if protocol.get("protocol_schema_version") != PROTOCOL_SCHEMA_VERSION:
        raise X2BProtocolError("X2B protocol schema changed")
    if protocol.get("experiment_id") != EXPECTED_EXPERIMENT_ID:
        raise X2BProtocolError("X2B experiment identity changed")
    execution = _mapping(protocol, "execution")
    _require_equal(execution, "batch_rows", 2048)
    _require_equal(execution, "linear_epochs", 3)
    _require_equal(execution, "minimum_start_available_ram_bytes", 4 * 1024**3)
    _require_equal(execution, "sustained_stop_available_ram_bytes", 2 * 1024**3)
    _require_equal(execution, "maximum_process_rss_bytes", 1536 * 1024**2)
    _require_equal(execution, "minimum_free_disk_bytes", 20 * 1024**3)
    if execution.get("dense_character_matrices_forbidden") is not True:
        raise X2BProtocolError("Dense character matrices must remain forbidden")

    representations = _mapping(protocol, "representations")
    _require_equal(representations, "D", "domain_masked_suffix_removed")
    _require_equal(representations, "primary_hash_dimension", 1 << 20)

    source_gate = _mapping(protocol, "source_gate")
    _require_equal(source_gate, "near_perfect_minimum_roc_auc", 0.99)
    _require_equal(source_gate, "near_perfect_minimum_pr_auc", 0.99)
    _require_equal(source_gate, "barely_reduced_maximum_absolute_drop", 0.02)
    if tuple(source_gate.get("representations", ())) != EXPECTED_SOURCE_REPRESENTATIONS:
        raise X2BProtocolError("Source-gate representations changed")

    candidates = protocol.get("candidates")
    if not isinstance(candidates, list):
        raise X2BProtocolError("X2B candidate list is invalid")
    candidate_ids = tuple(
        item.get("candidate_id") for item in candidates if isinstance(item, dict)
    )
    if candidate_ids != EXPECTED_CANDIDATE_IDS:
        raise X2BProtocolError("X2B candidate matrix changed")

    stage = _mapping(protocol, "stage_design")
    _require_equal(stage, "group_cap_rows_per_hard_component", 25)
    advancement = _mapping(stage, "advancement")
    _require_equal(advancement, "maximum_families", 3)
    _require_equal(advancement, "minimum_held_source_pr_auc_above_prevalence", 0.05)
    _require_equal(advancement, "minimum_held_source_roc_auc", 0.60)
    _require_equal(advancement, "minimum_recall", 0.50)
    _require_equal(advancement, "maximum_fpr", 0.50)

    hashing = _mapping(protocol, "hash_diagnostic")
    if tuple(hashing.get("dimensions", ())) != EXPECTED_HASH_DIMENSIONS:
        raise X2BProtocolError("X2B hash dimensions changed")
    _require_equal(hashing, "training_row_cap", 80_000)
    _require_equal(hashing, "validation_row_cap", 20_000)

    boundaries = _mapping(protocol, "state_boundaries")
    if not boundaries or any(value is not True for value in boundaries.values()):
        raise X2BProtocolError("X2B prohibited-source or product boundary changed")


def _mapping(value: dict[str, Any], key: str) -> dict[str, Any]:
    item = value.get(key)
    if not isinstance(item, dict):
        raise X2BProtocolError(f"X2B protocol section {key!r} is invalid")
    return cast(dict[str, Any], item)


def _require_equal(value: dict[str, Any], key: str, expected: object) -> None:
    if value.get(key) != expected:
        raise X2BProtocolError(f"Frozen X2B value {key!r} changed")

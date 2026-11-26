"""Frozen B1 reconstruction factories and fail-closed database preflight.

This module does not train or materialize a model. The database gate performs
only integrity, schema/metadata, and aggregate-count checks before a separately
approved reconstruction may read training fields.
"""

from __future__ import annotations

import hashlib
import math
import sqlite3
import sys
from collections.abc import Mapping
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

import numpy as np
from numpy.typing import NDArray
from scipy.sparse import csr_matrix
from security_analyzer_v1.modeling.json_io import (
    canonical_json_bytes,
    strict_json_loads,
)
from sklearn.linear_model import LogisticRegression, SGDClassifier

RECONSTRUCTION_PROTOCOL_SCHEMA_VERSION = "x2b-b1-reconstruction-protocol-1.0.0"
SCHEMA_SNAPSHOT_VERSION = "x2b-reconstruction-sqlite-schema-1.0.0"
RECONSTRUCTION_IDENTITY = (
    "A deterministic reconstruction of the frozen X2B B1 training protocol."
)


class B1ReconstructionError(RuntimeError):
    """Raised when a frozen reconstruction invariant fails closed."""


@dataclass(frozen=True, slots=True)
class SyntheticDtypeProbe:
    input_dtype: str
    coefficient_dtype: str
    intercept_dtype: str
    average_coefficient_dtype: str
    average_intercept_dtype: str
    standard_coefficient_dtype: str
    standard_intercept_dtype: str
    calibration_input_dtype: str
    calibration_coefficient_dtype: str
    calibration_intercept_dtype: str


@dataclass(frozen=True, slots=True)
class DatabaseGateEvidence:
    database_sha256: str
    database_bytes: int
    schema_sha256: str
    metadata: tuple[tuple[str, str], ...]
    partition_source_class_counts: tuple[tuple[str, str, int, int], ...]
    read_only: bool
    query_only: bool


def make_b1_estimator() -> SGDClassifier:
    """Instantiate B1 with every effective scikit-learn 1.9.0 parameter."""

    return SGDClassifier(
        loss="log_loss",
        penalty="l2",
        alpha=0.000001,
        l1_ratio=0.15,
        fit_intercept=True,
        max_iter=1000,
        tol=0.001,
        shuffle=False,
        verbose=0,
        epsilon=0.1,
        n_jobs=None,
        random_state=20260809,
        learning_rate="optimal",
        eta0=0.01,
        power_t=0.5,
        early_stopping=False,
        validation_fraction=0.1,
        n_iter_no_change=5,
        class_weight=None,
        warm_start=False,
        average=True,
    )


def make_b1_calibrator() -> LogisticRegression:
    """Instantiate the X2B calibrator with every effective 1.9.0 parameter."""

    return LogisticRegression(
        penalty="deprecated",
        C=1.0,
        l1_ratio=0.0,
        dual=False,
        tol=0.0001,
        fit_intercept=True,
        intercept_scaling=1,
        class_weight=None,
        random_state=20260809,
        solver="lbfgs",
        max_iter=1000,
        verbose=0,
        warm_start=False,
        n_jobs=None,
    )


def run_synthetic_dtype_probe() -> SyntheticDtypeProbe:
    """Determine native fitted dtypes without opening any research database."""

    values = np.asarray(
        (
            (0, 1, 0, 2),
            (1, 0, 3, 0),
            (0, 2, 1, 0),
            (3, 0, 0, 1),
            (0, 1, 2, 0),
            (2, 0, 0, 3),
        ),
        dtype=np.float32,
    )
    inputs = csr_matrix(values)
    labels = np.asarray((0, 1, 0, 1, 0, 1), dtype=np.int64)
    weights = np.asarray((1, 0.5, 1.5, 1, 1, 0.75), dtype=np.float64)
    estimator = make_b1_estimator()
    estimator.partial_fit(
        inputs,
        labels,
        classes=np.asarray((0, 1), dtype=np.int64),
        sample_weight=weights,
    )

    calibration_input = np.asarray(
        ((0.05,), (0.2,), (0.4,), (0.6,), (0.8,), (0.95,)),
        dtype=np.float64,
    )
    calibrator = make_b1_calibrator()
    calibrator.fit(calibration_input, labels)

    return SyntheticDtypeProbe(
        input_dtype=str(inputs.dtype),
        coefficient_dtype=str(estimator.coef_.dtype),
        intercept_dtype=str(estimator.intercept_.dtype),
        average_coefficient_dtype=str(estimator._average_coef.dtype),
        average_intercept_dtype=str(estimator._average_intercept.dtype),
        standard_coefficient_dtype=str(estimator._standard_coef.dtype),
        standard_intercept_dtype=str(estimator._standard_intercept.dtype),
        calibration_input_dtype=str(calibration_input.dtype),
        calibration_coefficient_dtype=str(calibrator.coef_.dtype),
        calibration_intercept_dtype=str(calibrator.intercept_.dtype),
    )


def verify_reconstruction_database_gate(
    *, repository_root: Path, protocol_path: Path
) -> DatabaseGateEvidence:
    """Verify the frozen database without selecting any model-input field."""

    protocol = _load_protocol(protocol_path)
    inputs = _mapping(protocol, "inputs")
    database_path = _approved_database_path(
        repository_root, _required_string(inputs, "database_path")
    )
    expected_bytes = _required_integer(inputs, "database_bytes")
    expected_digest = _required_sha256(inputs, "database_sha256")
    before = database_path.stat()
    if before.st_size != expected_bytes:
        raise B1ReconstructionError("B1 reconstruction database byte count changed")
    actual_digest = _file_sha256(database_path)
    after_digest = database_path.stat()
    if actual_digest != expected_digest or _file_identity(before) != _file_identity(
        after_digest
    ):
        raise B1ReconstructionError("B1 reconstruction database integrity changed")

    uri = f"file:{database_path.resolve().as_posix()}?mode=ro&immutable=1"
    with closing(sqlite3.connect(uri, uri=True)) as database:
        database.execute("PRAGMA query_only=ON")
        query_only = int(database.execute("PRAGMA query_only").fetchone()[0]) == 1
        if not query_only:
            raise B1ReconstructionError("B1 reconstruction query-only mode failed")
        snapshot = canonical_schema_snapshot(database)
        schema_digest = schema_sha256(snapshot)
        expected_schema_digest = _required_sha256(inputs, "schema_sha256")
        if schema_digest != expected_schema_digest:
            raise B1ReconstructionError("B1 reconstruction database schema changed")
        _verify_required_schema(snapshot, _mapping(inputs, "required_schema"))
        metadata = tuple(
            (str(key), str(value))
            for key, value in database.execute(
                "SELECT key, value FROM metadata ORDER BY key"
            )
        )
        expected_metadata = tuple(
            (str(key), str(value))
            for key, value in sorted(_mapping(inputs, "required_metadata").items())
        )
        if metadata != expected_metadata:
            raise B1ReconstructionError("B1 reconstruction metadata changed")
        counts = tuple(
            (str(partition), str(source), int(label), int(count))
            for partition, source, label, count in database.execute(
                "SELECT partition_name, source, label, COUNT(*) FROM records "
                "WHERE partition_name IS NOT NULL "
                "GROUP BY partition_name, source, label "
                "ORDER BY partition_name, source, label"
            )
        )
        expected_counts = tuple(
            (
                str(item["partition"]),
                str(item["source"]),
                int(item["label"]),
                int(item["count"]),
            )
            for item in _required_list(inputs, "partition_source_class_counts")
        )
        if counts != expected_counts:
            raise B1ReconstructionError(
                "B1 reconstruction partition/source/class counts changed"
            )

    final = database_path.stat()
    if _file_identity(before) != _file_identity(final):
        raise B1ReconstructionError("B1 reconstruction database changed during gate")
    if _file_sha256(database_path) != expected_digest:
        raise B1ReconstructionError("B1 reconstruction database changed during gate")
    return DatabaseGateEvidence(
        database_sha256=actual_digest,
        database_bytes=expected_bytes,
        schema_sha256=schema_digest,
        metadata=metadata,
        partition_source_class_counts=counts,
        read_only=True,
        query_only=query_only,
    )


def canonical_schema_snapshot(database: sqlite3.Connection) -> dict[str, Any]:
    """Return a row-free canonical description of the SQLite schema."""

    objects = []
    tables = []
    rows = database.execute(
        "SELECT type, name, tbl_name, sql FROM sqlite_schema "
        "WHERE name NOT LIKE 'sqlite_%' ORDER BY type, name"
    ).fetchall()
    for object_type, name, table_name, sql in rows:
        objects.append(
            {
                "type": str(object_type),
                "name": str(name),
                "table_name": str(table_name),
                "sql": _normalize_schema_sql(sql),
            }
        )
        if str(object_type) != "table":
            continue
        table = str(name)
        columns = [
            {
                "cid": int(cid),
                "name": str(column_name),
                "type": str(column_type),
                "not_null": bool(not_null),
                "default": default_value,
                "primary_key_order": int(primary_key),
                "hidden": int(hidden),
            }
            for (
                cid,
                column_name,
                column_type,
                not_null,
                default_value,
                primary_key,
                hidden,
            ) in database.execute(
                'SELECT cid, name, type, "notnull", dflt_value, pk, hidden '
                "FROM pragma_table_xinfo(?) ORDER BY cid",
                (table,),
            )
        ]
        foreign_keys = [
            tuple(value)
            for value in database.execute(
                'SELECT id, seq, "table", "from", "to", on_update, '
                "on_delete, match FROM pragma_foreign_key_list(?) ORDER BY id, seq",
                (table,),
            )
        ]
        indexes = []
        for sequence, index_name, unique, origin, partial in database.execute(
            'SELECT seq, name, "unique", origin, partial '
            "FROM pragma_index_list(?) ORDER BY name",
            (table,),
        ):
            indexes.append(
                {
                    "sequence": int(sequence),
                    "name": str(index_name),
                    "unique": bool(unique),
                    "origin": str(origin),
                    "partial": bool(partial),
                    "columns": [
                        tuple(value)
                        for value in database.execute(
                            "SELECT seqno, cid, name, desc, coll, key "
                            "FROM pragma_index_xinfo(?) ORDER BY seqno",
                            (str(index_name),),
                        )
                    ],
                }
            )
        tables.append(
            {
                "name": table,
                "columns": columns,
                "foreign_keys": foreign_keys,
                "indexes": indexes,
            }
        )
    return {
        "schema_snapshot_version": SCHEMA_SNAPSHOT_VERSION,
        "objects": objects,
        "tables": tables,
    }


def schema_sha256(snapshot: Mapping[str, Any]) -> str:
    return hashlib.sha256(canonical_json_bytes(snapshot)).hexdigest()


def _verify_required_schema(
    snapshot: Mapping[str, Any], required: Mapping[str, Any]
) -> None:
    tables = {
        str(item["name"]): item
        for item in cast(list[dict[str, Any]], snapshot["tables"])
    }
    required_tables = _required_list(required, "tables")
    if set(tables) != {str(item["name"]) for item in required_tables}:
        raise B1ReconstructionError("B1 reconstruction table set changed")
    objects = {
        str(item["name"]): str(item["sql"])
        for item in cast(list[dict[str, Any]], snapshot["objects"])
    }
    for expected_table in required_tables:
        name = str(expected_table["name"])
        observed_columns = {
            str(item["name"]): (str(item["type"]), bool(item["not_null"]))
            for item in cast(list[dict[str, Any]], tables[name]["columns"])
        }
        expected_columns = {
            str(item["name"]): (str(item["type"]), bool(item["not_null"]))
            for item in cast(list[dict[str, Any]], expected_table["columns"])
        }
        if observed_columns != expected_columns:
            raise B1ReconstructionError(f"B1 reconstruction columns changed for {name}")
        table_sql = objects[name]
        if any(
            str(fragment) not in table_sql
            for fragment in cast(list[str], expected_table["constraint_fragments"])
        ):
            raise B1ReconstructionError(
                f"B1 reconstruction constraints changed for {name}"
            )
    required_indexes = {str(value) for value in _required_list(required, "indexes")}
    observed_indexes = {
        str(item["name"])
        for item in cast(list[dict[str, Any]], snapshot["objects"])
        if item["type"] == "index"
    }
    if observed_indexes != required_indexes:
        raise B1ReconstructionError("B1 reconstruction index set changed")


def _load_protocol(path: Path) -> dict[str, Any]:
    if not path.is_file() or path.is_symlink():
        raise B1ReconstructionError("B1 reconstruction protocol is unavailable")
    try:
        value = strict_json_loads(path.read_text(encoding="ascii"))
    except (OSError, UnicodeDecodeError, ValueError) as error:
        raise B1ReconstructionError("B1 reconstruction protocol is invalid") from error
    if not isinstance(value, dict):
        raise B1ReconstructionError("B1 reconstruction protocol is invalid")
    protocol = cast(dict[str, Any], value)
    if (
        protocol.get("protocol_schema_version")
        != RECONSTRUCTION_PROTOCOL_SCHEMA_VERSION
    ):
        raise B1ReconstructionError("B1 reconstruction protocol version is invalid")
    if protocol.get("reconstruction_identity") != RECONSTRUCTION_IDENTITY:
        raise B1ReconstructionError("B1 reconstruction identity is invalid")
    return protocol


def _approved_database_path(root: Path, relative_value: str) -> Path:
    relative = Path(relative_value)
    if relative.is_absolute() or bool(relative.anchor) or ".." in relative.parts:
        raise B1ReconstructionError("B1 reconstruction database path is forbidden")
    root_resolved = root.resolve(strict=True)
    current = root_resolved
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            raise B1ReconstructionError(
                "B1 reconstruction database links are forbidden"
            )
    try:
        resolved = current.resolve(strict=True)
        resolved.relative_to(root_resolved)
    except (OSError, ValueError) as error:
        raise B1ReconstructionError(
            "B1 reconstruction database leaves the repository"
        ) from error
    if not resolved.is_file():
        raise B1ReconstructionError("B1 reconstruction database is unavailable")
    return resolved


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _file_identity(value: Any) -> tuple[int, int, int]:
    return (int(value.st_size), int(value.st_mtime_ns), int(value.st_ctime_ns))


def _normalize_schema_sql(value: object) -> str:
    return " ".join(str(value or "").split())


def _mapping(value: Mapping[str, Any], key: str) -> dict[str, Any]:
    item = value.get(key)
    if not isinstance(item, dict):
        raise B1ReconstructionError(f"B1 reconstruction section {key!r} is invalid")
    return cast(dict[str, Any], item)


def _required_list(value: Mapping[str, Any], key: str) -> list[Any]:
    item = value.get(key)
    if not isinstance(item, list):
        raise B1ReconstructionError(f"B1 reconstruction list {key!r} is invalid")
    return item


def _required_string(value: Mapping[str, Any], key: str) -> str:
    item = value.get(key)
    if not isinstance(item, str) or not item:
        raise B1ReconstructionError(f"B1 reconstruction value {key!r} is invalid")
    return item


def _required_integer(value: Mapping[str, Any], key: str) -> int:
    item = value.get(key)
    if not isinstance(item, int) or isinstance(item, bool) or item <= 0:
        raise B1ReconstructionError(f"B1 reconstruction value {key!r} is invalid")
    return item


def _required_sha256(value: Mapping[str, Any], key: str) -> str:
    item = _required_string(value, key)
    if len(item) != 64 or any(
        character not in "0123456789abcdef" for character in item
    ):
        raise B1ReconstructionError(f"B1 reconstruction digest {key!r} is invalid")
    return item


def sigmoid(value: float) -> float:
    """Stable scalar sigmoid used by parity tests and future materialization."""

    if not math.isfinite(value):
        raise B1ReconstructionError("B1 reconstruction score is non-finite")
    if value >= 0:
        return 1.0 / (1.0 + math.exp(-value))
    exponential = math.exp(value)
    return exponential / (1.0 + exponential)


def calibrate_probability(
    probability: float, *, coefficient: float, intercept: float
) -> float:
    """Apply the authoritative X2B calibrator to base probability directly."""

    if not all(math.isfinite(value) for value in (probability, coefficient, intercept)):
        raise B1ReconstructionError("B1 reconstruction calibration is non-finite")
    if not 0 <= probability <= 1:
        raise B1ReconstructionError("B1 reconstruction probability is out of range")
    return sigmoid(coefficient * probability + intercept)


def positive_probability(estimator: SGDClassifier, values: Any) -> NDArray[np.float64]:
    """Return B1 positive-class probability with an explicit float64 boundary."""

    probabilities = np.asarray(estimator.predict_proba(values)[:, 1], dtype=np.float64)
    if probabilities.ndim != 1 or not np.all(np.isfinite(probabilities)):
        raise B1ReconstructionError("B1 reconstruction probability output is invalid")
    return probabilities


def interpreter_build() -> str:
    """Return the exact build string for reconstruction provenance."""

    return sys.version

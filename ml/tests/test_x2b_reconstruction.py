"""B1 reconstruction specification, dtype, schema, and fail-closed gate tests."""

from __future__ import annotations

import hashlib
import inspect
import json
import math
import sqlite3
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import sklearn
from scipy.sparse import csr_matrix
from security_analyzer_v1.modeling.json_io import canonical_json_bytes

import security_analyzer_v1_ml.x2b_reconstruction as reconstruction
from security_analyzer_v1_ml.x2a_dataset import initialize_x2a_database
from security_analyzer_v1_ml.x2b_reconstruction import (
    B1ReconstructionError,
    calibrate_probability,
    canonical_schema_snapshot,
    make_b1_calibrator,
    make_b1_estimator,
    positive_probability,
    run_synthetic_dtype_probe,
    schema_sha256,
    sigmoid,
    verify_reconstruction_database_gate,
)

ROOT = Path(__file__).parents[2]
PROTOCOL = ROOT / "ml" / "configs" / "x2b_b1_reconstruction_protocol.json"


def _protocol() -> dict[str, Any]:
    value: dict[str, Any] = json.loads(PROTOCOL.read_text(encoding="ascii"))
    return value


def _create_database(path: Path) -> None:
    with sqlite3.connect(path) as database:
        initialize_x2a_database(database)
        database.execute(
            "CREATE INDEX IF NOT EXISTS ix_x2a_partition ON records(partition_name)"
        )
        identifier = 0
        for partition in ("calibration", "train", "validation"):
            for source in ("phiusiil-non-final", "phreshphish-train"):
                for label in (0, 1):
                    identifier += 1
                    marker = f"{identifier:064x}"
                    database.execute(
                        """INSERT INTO records (
                        record_id, source, label, exact_digest, normalized_digest,
                        registered_domain_digest, template_digest, near_signature,
                        target_digest, observed_month, observed_date_ordinal, tld,
                        features, domain_preserving_suffix_text,
                        domain_preserving_suffix_shape,
                        domain_preserving_suffix_removed, domain_masked_suffix_text,
                        domain_masked_suffix_shape, domain_masked_suffix_removed,
                        partition_name, hard_component_id, quarantine_reason
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                                  ?, ?, ?, ?, ?)""",
                        (
                            marker,
                            source,
                            label,
                            marker,
                            marker,
                            marker,
                            marker,
                            identifier,
                            None,
                            None,
                            None,
                            "test",
                            bytes(8),
                            "https://example.test/",
                            "https://example.test/",
                            "https://example/",
                            "https://<DOMAIN>.test/",
                            "https://<DOMAIN>.test/",
                            "https://<DOMAIN>/",
                            partition,
                            marker,
                            None,
                        ),
                    )
        database.commit()
        database.execute("PRAGMA wal_checkpoint(TRUNCATE)")


def _write_gate_fixture(root: Path) -> tuple[Path, Path, dict[str, Any]]:
    database_path = root / "data.sqlite3"
    _create_database(database_path)
    with sqlite3.connect(database_path) as database:
        snapshot = canonical_schema_snapshot(database)
    protocol = _protocol()
    inputs = protocol["inputs"]
    inputs["database_path"] = "data.sqlite3"
    inputs["database_bytes"] = database_path.stat().st_size
    inputs["database_sha256"] = _sha256(database_path)
    inputs["schema_sha256"] = schema_sha256(snapshot)
    inputs["partition_source_class_counts"] = [
        {"partition": partition, "source": source, "label": label, "count": 1}
        for partition in ("calibration", "train", "validation")
        for source in ("phiusiil-non-final", "phreshphish-train")
        for label in (0, 1)
    ]
    protocol_path = root / "protocol.json"
    protocol_path.write_bytes(canonical_json_bytes(protocol))
    return database_path, protocol_path, protocol


def _write_protocol(path: Path, protocol: dict[str, Any]) -> None:
    path.write_bytes(canonical_json_bytes(protocol))


def _refresh_database_integrity(
    database_path: Path, protocol_path: Path, protocol: dict[str, Any]
) -> None:
    protocol["inputs"]["database_bytes"] = database_path.stat().st_size
    protocol["inputs"]["database_sha256"] = _sha256(database_path)
    _write_protocol(protocol_path, protocol)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_frozen_estimators_record_every_effective_parameter() -> None:
    protocol = _protocol()

    assert (
        make_b1_estimator().get_params(deep=False)
        == protocol["estimator"]["parameters"]
    )
    assert (
        make_b1_calibrator().get_params(deep=False)
        == protocol["calibrator"]["parameters"]
    )
    assert (
        protocol["environment"]["reconstruction"]["dependencies"]["scikit-learn"]
        == "1.9.0"
    )


@pytest.mark.skipif(
    sys.version != _protocol()["environment"]["reconstruction"]["python_full_build"],
    reason="Historical research environment only; current product Python differs",
)
def test_reconstruction_runtime_and_pinned_sklearn_sources_match_protocol() -> None:
    protocol = _protocol()["environment"]["reconstruction"]
    source_hashes = protocol["pinned_source_sha256"]

    assert sys.version == protocol["python_full_build"]
    assert (
        hashlib.sha256((Path(sys.base_prefix) / "python.exe").read_bytes()).hexdigest()
        == protocol["python_executable_sha256"]
    )
    assert sklearn.__version__ == protocol["dependencies"]["scikit-learn"]
    for estimator, key in (
        (
            make_b1_estimator().__class__,
            "sklearn.linear_model._stochastic_gradient.py",
        ),
        (make_b1_calibrator().__class__, "sklearn.linear_model._logistic.py"),
    ):
        source_path = inspect.getsourcefile(estimator)
        assert source_path is not None
        assert (
            hashlib.sha256(Path(source_path).read_bytes()).hexdigest()
            == source_hashes[key]
        )


def test_synthetic_probe_freezes_native_sgd_and_calibrator_dtypes() -> None:
    result = run_synthetic_dtype_probe()

    assert result.input_dtype == "float32"
    assert {
        result.coefficient_dtype,
        result.intercept_dtype,
        result.average_coefficient_dtype,
        result.average_intercept_dtype,
        result.standard_coefficient_dtype,
        result.standard_intercept_dtype,
    } == {"float32"}
    assert result.calibration_input_dtype == "float64"
    assert result.calibration_coefficient_dtype == "float64"
    assert result.calibration_intercept_dtype == "float64"


def test_protocol_records_original_build_absence_and_reconstruction_identity() -> None:
    protocol = _protocol()

    original = protocol["environment"]["original_x2b"]
    assert original["exact_python_build"] is None
    assert original["exact_python_build_recoverable"] is False
    assert protocol["original_x2b_identity"]["original_model_binary_retained"] is False
    assert (
        protocol["original_x2b_identity"]["byte_identity_with_original_claim_permitted"]
        is False
    )
    assert protocol["reconstruction_identity"] == reconstruction.RECONSTRUCTION_IDENTITY


def test_calibration_uses_probability_not_logit_and_threshold_scale_is_frozen() -> None:
    protocol = _protocol()
    probability = 0.8
    coefficient = 2.0
    intercept = -1.0

    direct = calibrate_probability(
        probability, coefficient=coefficient, intercept=intercept
    )
    logit_based = sigmoid(
        coefficient * math.log(probability / (1.0 - probability)) + intercept
    )

    assert direct == pytest.approx(sigmoid(0.6))
    assert direct != pytest.approx(logit_based)
    semantics = protocol["score_semantics"]
    assert semantics["threshold_input"] == "uncalibrated_probability"
    assert semantics["calibration_input"] == "uncalibrated_probability"
    assert semantics["operating_threshold"] == 0.6245134472846985


def test_probability_helpers_are_bounded_and_fail_closed() -> None:
    estimator = make_b1_estimator()
    values = csr_matrix(np.asarray(((0, 1), (1, 0)), dtype=np.float32))
    estimator.partial_fit(
        values,
        np.asarray((0, 1), dtype=np.int64),
        classes=np.asarray((0, 1), dtype=np.int64),
    )
    output = positive_probability(estimator, values)

    assert output.dtype == np.float64
    assert np.all((output >= 0) & (output <= 1))
    assert sigmoid(-1.0) == pytest.approx(1.0 / (1.0 + math.e))
    for call in (
        lambda: sigmoid(math.inf),
        lambda: calibrate_probability(-0.1, coefficient=1.0, intercept=0.0),
        lambda: calibrate_probability(0.5, coefficient=math.nan, intercept=0.0),
    ):
        with pytest.raises(B1ReconstructionError):
            call()


def test_schema_fingerprint_is_derived_without_private_database_access() -> None:
    with sqlite3.connect(":memory:") as database:
        initialize_x2a_database(database)
        database.execute(
            "CREATE INDEX IF NOT EXISTS ix_x2a_partition ON records(partition_name)"
        )
        snapshot = canonical_schema_snapshot(database)

    protocol = _protocol()
    assert schema_sha256(snapshot) == protocol["inputs"]["schema_sha256"]
    assert {item["name"] for item in snapshot["tables"]} == {
        "metadata",
        "counters",
        "records",
        "quarantine",
    }


def test_database_gate_reads_only_schema_metadata_and_aggregate_count_columns(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, protocol_path, _ = _write_gate_fixture(tmp_path)
    reads: set[tuple[str, str]] = set()
    original_connect = reconstruction.sqlite3.connect

    def monitored_connect(*args: Any, **kwargs: Any) -> sqlite3.Connection:
        database = original_connect(*args, **kwargs)

        def authorize(
            action: int,
            argument1: str | None,
            argument2: str | None,
            database_name: str | None,
            trigger: str | None,
        ) -> int:
            del database_name, trigger
            if action == sqlite3.SQLITE_READ and argument1 in {"records", "metadata"}:
                reads.add((str(argument1), str(argument2)))
            return sqlite3.SQLITE_OK

        database.set_authorizer(authorize)
        return database

    monkeypatch.setattr(reconstruction.sqlite3, "connect", monitored_connect)
    evidence = verify_reconstruction_database_gate(
        repository_root=tmp_path, protocol_path=protocol_path
    )

    assert evidence.read_only is True
    assert evidence.query_only is True
    assert reads <= {
        ("metadata", "key"),
        ("metadata", "value"),
        ("records", "partition_name"),
        ("records", "source"),
        ("records", "label"),
    }
    assert ("records", "domain_preserving_suffix_text") not in reads


@pytest.mark.parametrize(
    ("mutate", "message"),
    [
        (
            lambda protocol: protocol["inputs"].update({"database_sha256": "0" * 64}),
            "integrity changed",
        ),
        (
            lambda protocol: protocol["inputs"].update(
                {"database_bytes": protocol["inputs"]["database_bytes"] + 1}
            ),
            "byte count changed",
        ),
        (
            lambda protocol: protocol.update(
                {"reconstruction_identity": "unsupported"}
            ),
            "identity is invalid",
        ),
        (
            lambda protocol: protocol.update(
                {"protocol_schema_version": "unsupported"}
            ),
            "version is invalid",
        ),
    ],
)
def test_database_gate_rejects_protocol_or_file_identity_changes(
    tmp_path: Path,
    mutate: Callable[[dict[str, Any]], None],
    message: str,
) -> None:
    _, protocol_path, protocol = _write_gate_fixture(tmp_path)
    mutate(protocol)
    _write_protocol(protocol_path, protocol)

    with pytest.raises(B1ReconstructionError, match=message):
        verify_reconstruction_database_gate(
            repository_root=tmp_path, protocol_path=protocol_path
        )


def test_database_gate_rejects_schema_metadata_and_count_drift(tmp_path: Path) -> None:
    for case in ("schema", "metadata", "count"):
        root = tmp_path / case
        root.mkdir()
        database_path, protocol_path, protocol = _write_gate_fixture(root)
        if case == "schema":
            with sqlite3.connect(database_path) as database:
                database.execute("CREATE TABLE unexpected (value TEXT)")
                database.commit()
                database.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        elif case == "metadata":
            with sqlite3.connect(database_path) as database:
                database.execute(
                    "UPDATE metadata SET value = 'changed' WHERE key = "
                    "'feature_schema_version'"
                )
                database.commit()
                database.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        else:
            protocol["inputs"]["partition_source_class_counts"][0]["count"] = 2
        _refresh_database_integrity(database_path, protocol_path, protocol)

        message = {
            "schema": "schema changed",
            "metadata": "metadata changed",
            "count": "counts changed",
        }[case]
        with pytest.raises(B1ReconstructionError, match=message):
            verify_reconstruction_database_gate(
                repository_root=root, protocol_path=protocol_path
            )


@pytest.mark.parametrize(
    ("mutation", "message"),
    [
        (
            lambda required: required["tables"].pop(),
            "table set changed",
        ),
        (
            lambda required: required["tables"][0]["columns"].pop(),
            "columns changed",
        ),
        (
            lambda required: required["tables"][0]["constraint_fragments"].append(
                "NOT A REAL CONSTRAINT"
            ),
            "constraints changed",
        ),
        (
            lambda required: required["indexes"].pop(),
            "index set changed",
        ),
    ],
)
def test_database_gate_requires_exact_tables_columns_constraints_and_indexes(
    tmp_path: Path,
    mutation: Callable[[dict[str, Any]], object],
    message: str,
) -> None:
    _, protocol_path, protocol = _write_gate_fixture(tmp_path)
    mutation(protocol["inputs"]["required_schema"])
    _write_protocol(protocol_path, protocol)

    with pytest.raises(B1ReconstructionError, match=message):
        verify_reconstruction_database_gate(
            repository_root=tmp_path, protocol_path=protocol_path
        )


def test_database_gate_rejects_paths_links_and_missing_or_invalid_protocols(
    tmp_path: Path,
) -> None:
    _, protocol_path, protocol = _write_gate_fixture(tmp_path)
    protocol["inputs"]["database_path"] = "../outside.sqlite3"
    _write_protocol(protocol_path, protocol)
    with pytest.raises(B1ReconstructionError, match="path is forbidden"):
        verify_reconstruction_database_gate(
            repository_root=tmp_path, protocol_path=protocol_path
        )

    missing = tmp_path / "missing.json"
    with pytest.raises(B1ReconstructionError, match="protocol is unavailable"):
        verify_reconstruction_database_gate(
            repository_root=tmp_path, protocol_path=missing
        )
    protocol_path.write_text("[]", encoding="ascii")
    with pytest.raises(B1ReconstructionError, match="protocol is invalid"):
        verify_reconstruction_database_gate(
            repository_root=tmp_path, protocol_path=protocol_path
        )


def test_database_gate_detects_change_during_verification(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, protocol_path, _ = _write_gate_fixture(tmp_path)
    expected = reconstruction._file_sha256(tmp_path / "data.sqlite3")
    digests = iter((expected, "0" * 64))
    monkeypatch.setattr(reconstruction, "_file_sha256", lambda _: next(digests))

    with pytest.raises(B1ReconstructionError, match="changed during gate"):
        verify_reconstruction_database_gate(
            repository_root=tmp_path, protocol_path=protocol_path
        )


def test_database_gate_requires_query_only_mode(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, protocol_path, _ = _write_gate_fixture(tmp_path)
    original_connect = reconstruction.sqlite3.connect

    class QueryOnlyDisabled:
        def __init__(self, database: sqlite3.Connection) -> None:
            self.database = database

        def execute(self, sql: str, *args: object) -> object:
            if sql == "PRAGMA query_only":
                return type("Result", (), {"fetchone": lambda self: (0,)})()
            return self.database.execute(sql, *args)

        def close(self) -> None:
            self.database.close()

    monkeypatch.setattr(
        reconstruction.sqlite3,
        "connect",
        lambda *args, **kwargs: QueryOnlyDisabled(original_connect(*args, **kwargs)),
    )

    with pytest.raises(B1ReconstructionError, match="query-only mode failed"):
        verify_reconstruction_database_gate(
            repository_root=tmp_path, protocol_path=protocol_path
        )


def test_database_gate_rejects_database_link_directory_and_missing_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, protocol_path, protocol = _write_gate_fixture(tmp_path)
    original_is_symlink = Path.is_symlink
    monkeypatch.setattr(
        Path,
        "is_symlink",
        lambda self: self.name == "data.sqlite3" or original_is_symlink(self),
    )
    with pytest.raises(B1ReconstructionError, match="links are forbidden"):
        verify_reconstruction_database_gate(
            repository_root=tmp_path, protocol_path=protocol_path
        )
    monkeypatch.setattr(Path, "is_symlink", original_is_symlink)

    folder = tmp_path / "folder"
    folder.mkdir()
    protocol["inputs"]["database_path"] = "folder"
    _write_protocol(protocol_path, protocol)
    with pytest.raises(B1ReconstructionError, match="database is unavailable"):
        verify_reconstruction_database_gate(
            repository_root=tmp_path, protocol_path=protocol_path
        )

    protocol["inputs"]["database_path"] = "missing.sqlite3"
    _write_protocol(protocol_path, protocol)
    with pytest.raises(B1ReconstructionError, match="leaves the repository"):
        verify_reconstruction_database_gate(
            repository_root=tmp_path, protocol_path=protocol_path
        )


def test_database_gate_rejects_malformed_protocol_values(tmp_path: Path) -> None:
    _, protocol_path, protocol = _write_gate_fixture(tmp_path)
    cases = (
        ("invalid-json", None, "protocol is invalid"),
        ("path", None, "value 'database_path' is invalid"),
        ("bytes", False, "value 'database_bytes' is invalid"),
        ("digest", "not-a-digest", "digest 'database_sha256' is invalid"),
    )
    for case, value, message in cases:
        if case == "invalid-json":
            protocol_path.write_text("{", encoding="ascii")
        else:
            current = json.loads(json.dumps(protocol))
            field = {
                "path": "database_path",
                "bytes": "database_bytes",
                "digest": "database_sha256",
            }[case]
            current["inputs"][field] = value
            _write_protocol(protocol_path, current)
        with pytest.raises(B1ReconstructionError, match=message):
            verify_reconstruction_database_gate(
                repository_root=tmp_path, protocol_path=protocol_path
            )


def test_database_gate_detects_file_identity_change_before_final_hash(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, protocol_path, _ = _write_gate_fixture(tmp_path)
    calls = iter(
        (
            (1, 1, 1),
            (1, 1, 1),
            (1, 1, 1),
            (1, 1, 2),
        )
    )
    monkeypatch.setattr(reconstruction, "_file_identity", lambda _: next(calls))

    with pytest.raises(B1ReconstructionError, match="changed during gate"):
        verify_reconstruction_database_gate(
            repository_root=tmp_path, protocol_path=protocol_path
        )


def test_metric_parity_tolerances_and_research_boundaries_are_predeclared() -> None:
    protocol = _protocol()
    targets = protocol["metric_parity_targets"]
    tolerances = protocol["metric_parity_tolerances"]
    boundaries = protocol["state_boundaries"]

    assert targets["validation"]["pooled"]["confusion_matrix"] == {
        "tn": 43263,
        "fp": 452,
        "fn": 3576,
        "tp": 33388,
    }
    assert targets["calibration"]["overall"]["brier_score"] == pytest.approx(
        0.029816440390350876
    )
    assert tolerances["threshold_absolute"] == 0.0
    assert tolerances["calibration_metric_absolute"] == 1e-9
    assert all(value is False for value in boundaries.values())


def test_low_level_protocol_shape_and_probability_output_fail_closed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, protocol_path, protocol = _write_gate_fixture(tmp_path)
    del protocol["inputs"]
    _write_protocol(protocol_path, protocol)
    with pytest.raises(B1ReconstructionError, match="section 'inputs'"):
        verify_reconstruction_database_gate(
            repository_root=tmp_path, protocol_path=protocol_path
        )

    class InvalidEstimator:
        def predict_proba(self, values: object) -> np.ndarray:
            del values
            return np.asarray(((math.nan, math.nan),))

    with pytest.raises(B1ReconstructionError, match="probability output"):
        positive_probability(InvalidEstimator(), object())  # type: ignore[arg-type]

    monkeypatch.setattr(reconstruction, "canonical_schema_snapshot", lambda _: {})
    assert reconstruction._normalize_schema_sql(" A   B\n C ") == "A B C"
    assert reconstruction.interpreter_build() == sys.version
    monkeypatch.setattr(reconstruction.sys, "version", "synthetic-build-identity")
    assert reconstruction.interpreter_build() == "synthetic-build-identity"

    for call in (
        lambda: reconstruction._required_list({}, "items"),
        lambda: reconstruction._required_string({}, "value"),
        lambda: reconstruction._required_integer({}, "value"),
        lambda: reconstruction._required_sha256({"value": "z" * 64}, "value"),
    ):
        with pytest.raises(B1ReconstructionError):
            call()

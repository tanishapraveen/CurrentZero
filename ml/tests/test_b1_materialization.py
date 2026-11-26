"""Focused B1 materialization tests without private database row access."""

from __future__ import annotations

import json
import sqlite3
import struct
from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast

import numpy as np
import pytest
from scipy.sparse import csr_matrix
from security_analyzer_v1.modeling.empirical_artifacts import (
    LocalEmpiricalArtifactRegistry,
)
from security_analyzer_v1.modeling.json_io import canonical_json_bytes

from security_analyzer_v1_ml import b1_materialization as materialization
from security_analyzer_v1_ml.b1_materialization import (
    B1_ARTIFACT_ID,
    B1_ARTIFACT_VERSION,
    B1_RECONSTRUCTION_PROTOCOL_SHA256,
    B1_THRESHOLD,
    RUNTIME_PROBABILITY_TOLERANCE,
    SOURCE_CLASS_WEIGHTS,
    EnvironmentEvidence,
    MaterializationBatch,
    PartitionScores,
    _build_private_parity_reference,
    _calibration_metrics,
    _compare_calibration_targets,
    _compare_stage_2_reliability,
    _compare_validation_section,
    _compare_validation_targets,
    _existing_private_directory,
    _fit_b1,
    _fit_calibrator,
    _load_json,
    _materialization_batches,
    _new_private_directory,
    _new_private_file,
    _open_read_only_database,
    _parity_case,
    _score_partition,
    _validation_metrics,
    _verify_metric_parity,
    _verify_native_estimator,
    _verify_protocol_bindings,
    _write_artifact_package,
    finalize_reproducible_runs,
    float64_hex,
    materialize_b1_run,
    remove_private_directory_for_failed_run,
    verify_materialization_environment,
)
from security_analyzer_v1_ml.x2b_reconstruction import (
    B1ReconstructionError,
    make_b1_estimator,
)

ROOT = Path(__file__).resolve().parents[2]
PROTOCOL_PATH = ROOT / "ml/configs/x2b_b1_reconstruction_protocol.json"


def _protocol() -> dict[str, Any]:
    return json.loads(PROTOCOL_PATH.read_text(encoding="ascii"))


def _fitted_pair():
    values = csr_matrix(
        (
            np.asarray((1.0, 0.7, 0.5, 1.0, 0.9, 0.4), dtype=np.float32),
            np.asarray((0, 17, 21, 0, 17, 21), dtype=np.int32),
            np.asarray((0, 3, 6), dtype=np.int32),
        ),
        shape=(2, 1_048_576),
    )
    estimator = make_b1_estimator()
    estimator.partial_fit(
        values,
        np.asarray((0, 1), dtype=np.int64),
        classes=np.asarray((0, 1), dtype=np.int64),
        sample_weight=np.asarray((1.0, 1.0), dtype=np.float64),
    )
    base = np.asarray(estimator.predict_proba(values)[:, 1], dtype=np.float64)
    calibration = type(
        "Calibration",
        (),
        {
            "probabilities": np.tile(base, 3),
            "labels": np.asarray((0, 1, 0, 1, 0, 1), dtype=np.int64),
        },
    )()
    calibrator = _fit_calibrator(calibration)
    return estimator, calibrator, values


@pytest.mark.skipif(
    materialization.sys.version != materialization._EXPECTED_PYTHON_BUILD,
    reason="Historical research environment only; current product Python differs",
)
def test_environment_and_protocol_match_frozen_bindings() -> None:
    evidence = verify_materialization_environment(ROOT)
    _verify_protocol_bindings(_protocol())

    assert evidence.python_build.startswith("3.12.13 (main, Aug  7 2026")
    assert evidence.architecture == "AMD64"
    assert dict(evidence.dependency_versions)["scikit-learn"] == "1.9.0"
    assert len(evidence.dependency_lock_sha256) == 64


def test_authoritative_protocol_digest_and_identity_are_frozen() -> None:
    import hashlib

    assert hashlib.sha256(PROTOCOL_PATH.read_bytes()).hexdigest() == (
        B1_RECONSTRUCTION_PROTOCOL_SHA256
    )
    assert B1_ARTIFACT_ID == "x2b-b1-domain-preserving-source-class-balanced"
    assert B1_ARTIFACT_VERSION == "1.0.0-research.1"
    assert B1_THRESHOLD == 0.6245134472846985
    assert RUNTIME_PROBABILITY_TOLERANCE == 1e-9


def test_exact_decimal_weights_convert_to_frozen_binary64() -> None:
    expected_hex = {
        ("phiusiil-non-final", 0): "3feec14f8a4af33f",
        ("phiusiil-non-final", 1): "6329fbe751c4ff3f",
        ("phreshphish-train", 0): "591465aed7eae73f",
        ("phreshphish-train", 1): "ab5a5c3e0e14e83f",
    }

    assert {
        key: struct.pack("<d", value).hex()
        for key, value in SOURCE_CLASS_WEIGHTS.items()
    } == expected_hex
    assert (
        float64_hex(SOURCE_CLASS_WEIGHTS[("phiusiil-non-final", 0)])
        == (expected_hex[("phiusiil-non-final", 0)])
    )


def test_artifact_writer_emits_loadable_private_reconstruction(tmp_path: Path) -> None:
    estimator, calibrator, _values = _fitted_pair()
    package = tmp_path / "artifact"

    digest = _write_artifact_package(package, _protocol(), estimator, calibrator)
    loaded = LocalEmpiricalArtifactRegistry(artifact_root=tmp_path).load_research(
        manifest_relative_path="artifact/manifest.json",
        expected_manifest_sha256=digest,
    )

    assert loaded.manifest.synthetic is False
    assert loaded.manifest.approval_state == "research_only"
    assert loaded.model.operating_threshold == B1_THRESHOLD
    assert loaded.model.threshold_input == "uncalibrated_probability"
    assert loaded.calibration.calibration_input == "uncalibrated_probability"
    assert len(loaded.coefficients) == 1_048_576


def test_artifact_writer_preserves_native_parameter_bytes(tmp_path: Path) -> None:
    estimator, calibrator, _values = _fitted_pair()
    package = tmp_path / "artifact"
    _write_artifact_package(package, _protocol(), estimator, calibrator)

    assert (package / "coefficients-0000.f32le").read_bytes() == (
        estimator.coef_[0].tobytes(order="C")
    )
    model = _load_json(package / "model.json")
    calibration = _load_json(package / "calibration.json")
    assert (
        struct.pack("<f", float(model["intercept"])) == estimator.intercept_.tobytes()
    )
    assert struct.pack("<d", float(calibration["coefficient"])) == (
        calibrator.coef_[0, 0].tobytes()
    )
    assert struct.pack("<d", float(calibration["intercept"])) == (
        calibrator.intercept_[0].tobytes()
    )


def test_private_parity_case_contains_no_text() -> None:
    estimator, calibrator, values = _fitted_pair()

    case = _parity_case(
        kind="synthetic",
        opaque_record_id="opaque",
        origin="inert-synthetic-fixture",
        matrix=values.getrow(0),
        estimator=estimator,
        calibrator=calibrator,
    )

    serialized = canonical_json_bytes(case)
    assert b"raw_url" not in serialized
    assert b"normalized_text" not in serialized
    assert case["expected_threshold_result"] is (
        case["expected_uncalibrated_probability"] >= B1_THRESHOLD
    )
    assert len(case["sparse_indices"]) == len(case["sparse_values"])


def test_validation_parity_accepts_exact_and_rejects_drift() -> None:
    target = {
        "support": 4,
        "confusion_matrix": {"tn": 1, "fp": 1, "fn": 0, "tp": 2},
        "threshold": B1_THRESHOLD,
        "precision": 2 / 3,
        "recall": 1.0,
        "f1": 0.8,
        "specificity": 0.5,
        "fpr": 0.5,
        "fnr": 0.0,
        "pr_auc": 0.9,
        "roc_auc": 0.8,
    }
    tolerances = {
        "validation_ranking_metric_absolute": 1e-10,
        "validation_rate_metric_absolute": 1e-12,
    }

    _compare_validation_section(target, target, tolerances)
    changed = dict(target)
    changed["recall"] = 0.99
    with pytest.raises(B1ReconstructionError, match="RECONSTRUCTION_PARITY_FAILURE"):
        _compare_validation_section(changed, target, tolerances)


def test_calibration_parity_accepts_exact_and_rejects_drift() -> None:
    section = {
        "support": 2,
        "brier_score": 0.1,
        "log_loss": 0.2,
        "expected_calibration_error": 0.3,
    }
    actual = {
        "overall": section,
        "phiusiil-non-final": section,
        "phreshphish-train": section,
        "benign": section,
        "phishing": section,
    }
    target = {
        "overall": section,
        "per_source": {
            "phiusiil-non-final": section,
            "phreshphish-train": section,
        },
        "class_conditional": {"benign": section, "phishing": section},
    }
    tolerances = {"calibration_metric_absolute": 1e-9}

    _compare_calibration_targets(actual, target, tolerances)
    changed = {**actual, "overall": {**section, "brier_score": 0.1001}}
    with pytest.raises(B1ReconstructionError, match="RECONSTRUCTION_PARITY_FAILURE"):
        _compare_calibration_targets(changed, target, tolerances)


def test_materialization_batches_are_ascending_and_reject_sources(
    tmp_path: Path,
) -> None:
    database_path = tmp_path / "rows.sqlite3"
    import sqlite3

    database = sqlite3.connect(database_path)
    database.execute(
        "CREATE TABLE records(record_id TEXT, source TEXT, label INTEGER, "
        "domain_preserving_suffix_text TEXT, partition_name TEXT)"
    )
    database.executemany(
        "INSERT INTO records VALUES(?,?,?,?,?)",
        (
            ("b", "phreshphish-train", 1, "https://example.test/b", "train"),
            ("a", "phiusiil-non-final", 0, "https://example.test/a", "train"),
        ),
    )
    database.commit()
    database.close()

    opened = _open_read_only_database(database_path)
    batches = list(_materialization_batches(opened, "train"))
    opened.close()
    assert batches[0].record_ids == ("a", "b")
    assert batches[0].labels.dtype == np.int64


def test_materialization_batches_fail_closed_on_unknown_source(tmp_path: Path) -> None:
    database_path = tmp_path / "rows.sqlite3"
    import sqlite3

    database = sqlite3.connect(database_path)
    database.execute(
        "CREATE TABLE records(record_id TEXT, source TEXT, label INTEGER, "
        "domain_preserving_suffix_text TEXT, partition_name TEXT)"
    )
    database.execute(
        "INSERT INTO records VALUES(?,?,?,?,?)",
        ("a", "sealed-final-test", 1, "https://example.test/a", "train"),
    )
    database.commit()
    database.close()
    opened = _open_read_only_database(database_path)
    with pytest.raises(B1ReconstructionError, match="unapproved source"):
        list(_materialization_batches(opened, "train"))
    opened.close()


def test_finalize_requires_byte_identical_artifacts_and_parity(tmp_path: Path) -> None:
    estimator, calibrator, _values = _fitted_pair()
    for name in ("run-a", "run-b"):
        run = tmp_path / name
        run.mkdir()
        _write_artifact_package(run / "artifact", _protocol(), estimator, calibrator)
        (run / "private-parity-reference.json").write_bytes(
            canonical_json_bytes({"private": True})
        )

    evidence = finalize_reproducible_runs(
        repository_root=tmp_path,
        run_a_directory=tmp_path / "run-a",
        run_b_directory=tmp_path / "run-b",
        artifact_directory=tmp_path / "private" / "artifact",
        parity_reference_path=tmp_path / "private" / "parity.json",
        reproducibility_path=tmp_path / "private" / "reproducibility.json",
    )

    assert evidence["run_a_run_b_artifact_byte_identity"] is True
    assert evidence["run_a_run_b_parity_reference_byte_identity"] is True
    assert evidence["original_x2b_binary_identity_claimed"] is False


def test_finalize_rejects_artifact_or_parity_difference(tmp_path: Path) -> None:
    estimator, calibrator, _values = _fitted_pair()
    for name in ("run-a", "run-b"):
        run = tmp_path / name
        run.mkdir()
        _write_artifact_package(run / "artifact", _protocol(), estimator, calibrator)
        (run / "private-parity-reference.json").write_bytes(
            canonical_json_bytes({"run": name})
        )

    with pytest.raises(B1ReconstructionError, match="RECONSTRUCTION_PARITY_FAILURE"):
        finalize_reproducible_runs(
            repository_root=tmp_path,
            run_a_directory=tmp_path / "run-a",
            run_b_directory=tmp_path / "run-b",
            artifact_directory=tmp_path / "artifact",
            parity_reference_path=tmp_path / "parity.json",
            reproducibility_path=tmp_path / "reproducibility.json",
        )


def test_private_path_guards_reject_existing_and_outside_targets(
    tmp_path: Path,
) -> None:
    existing = tmp_path / "existing"
    existing.mkdir()
    with pytest.raises(B1ReconstructionError, match="already exists"):
        _new_private_directory(tmp_path, existing)
    with pytest.raises(B1ReconstructionError, match="leaves the repository"):
        _new_private_directory(tmp_path, tmp_path.parent / "outside")
    existing_file = tmp_path / "existing.json"
    existing_file.write_text("{}", encoding="ascii")
    with pytest.raises(B1ReconstructionError, match="already exists"):
        _new_private_file(tmp_path, existing_file)


def test_materialize_run_orchestrates_private_package_and_final_gate(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    estimator, calibrator, _values = _fitted_pair()
    scores = PartitionScores(
        record_ids=("one", "two"),
        sources=("phiusiil-non-final", "phreshphish-train"),
        labels=np.asarray((0, 1), dtype=np.int64),
        probabilities=np.asarray((0.2, 0.8), dtype=np.float64),
    )
    environment = EnvironmentEvidence(
        python_executable="approved-python",
        python_build="approved-build",
        platform="approved-platform",
        architecture="AMD64",
        executable_sha256="a" * 64,
        dependency_versions=(("scikit-learn", "1.9.0"),),
        dependency_lock_sha256="b" * 64,
    )
    gate = SimpleNamespace(
        database_sha256="c" * 64,
        database_bytes=1_323_446_272,
        schema_sha256="d" * 64,
    )
    database = sqlite3.connect(":memory:")
    monkeypatch.setattr(
        materialization, "verify_materialization_environment", lambda _root: environment
    )
    monkeypatch.setattr(
        materialization, "verify_reconstruction_database_gate", lambda **_kwargs: gate
    )
    monkeypatch.setattr(materialization, "_verify_x2b_evidence", lambda _root: None)
    monkeypatch.setattr(
        materialization, "_open_read_only_database", lambda _path: database
    )
    monkeypatch.setattr(materialization, "_fit_b1", lambda _database: estimator)
    monkeypatch.setattr(
        materialization,
        "_score_partition",
        lambda _database, _partition, _estimator: scores,
    )
    monkeypatch.setattr(materialization, "_fit_calibrator", lambda _scores: calibrator)
    monkeypatch.setattr(
        materialization,
        "_verify_metric_parity",
        lambda *_args: {"status": "PASS"},
    )
    monkeypatch.setattr(
        materialization,
        "_build_private_parity_reference",
        lambda *_args: {"private": True, "contains_raw_url": False},
    )

    result = materialize_b1_run(
        repository_root=tmp_path,
        protocol_path=PROTOCOL_PATH,
        run_id="A",
        run_directory=tmp_path / "run-a",
    )

    recorded = _load_json(result.run_directory / "run-result.json")
    assert result.run_id == "A"
    assert result.artifact_bytes > 4_194_304
    assert len(result.coefficient_sha256) == 64
    assert recorded["metric_parity"] == {"status": "PASS"}
    assert recorded["training"]["method"] == "partial_fit"
    assert recorded["boundaries"]["product_activation"] is False


def test_materialize_run_rejects_identity_and_protocol_drift(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    with pytest.raises(B1ReconstructionError, match="run identity"):
        materialize_b1_run(
            repository_root=tmp_path,
            protocol_path=PROTOCOL_PATH,
            run_id="C",
            run_directory=tmp_path / "run-c",
        )

    monkeypatch.setattr(
        materialization,
        "verify_materialization_environment",
        lambda _root: SimpleNamespace(),
    )
    changed_protocol = tmp_path / "changed.json"
    changed_protocol.write_text("{}", encoding="ascii")
    with pytest.raises(B1ReconstructionError, match="protocol digest changed"):
        materialize_b1_run(
            repository_root=tmp_path,
            protocol_path=changed_protocol,
            run_id="B",
            run_directory=tmp_path / "run-b",
        )


def test_fit_b1_preserves_first_call_classes_epochs_order_and_weights(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class FakeEstimator:
        def __init__(self) -> None:
            self.calls: list[dict[str, Any]] = []

        def partial_fit(self, _matrix: object, labels: object, **kwargs: Any) -> None:
            self.calls.append({"labels": labels, **kwargs})

    estimator = FakeEstimator()
    labels = np.zeros(376_501, dtype=np.int64)
    sources = ("phiusiil-non-final",) * 376_501
    batch = MaterializationBatch(
        record_ids=("opaque",),
        sources=sources,
        labels=labels,
        texts=("text",),
    )
    matrix = SimpleNamespace(dtype=np.dtype("float32"))
    monkeypatch.setattr(materialization, "make_b1_estimator", lambda: estimator)
    monkeypatch.setattr(
        materialization, "_materialization_batches", lambda *_args: iter((batch,))
    )
    monkeypatch.setattr(
        materialization, "hash_url_texts", lambda *_args, **_kwargs: matrix
    )
    monkeypatch.setattr(materialization, "_verify_native_estimator", lambda value: None)

    fitted = _fit_b1(cast(Any, object()))

    assert fitted is estimator
    assert len(estimator.calls) == 3
    assert estimator.calls[0]["classes"].tolist() == [0, 1]
    assert "classes" not in estimator.calls[1]
    assert estimator.calls[0]["sample_weight"].dtype == np.float64


def test_fit_and_score_fail_closed_on_changed_hashing_counts_and_empty_partition(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    batch = MaterializationBatch(
        record_ids=("opaque",),
        sources=("phiusiil-non-final",),
        labels=np.asarray((0,), dtype=np.int64),
        texts=("text",),
    )
    monkeypatch.setattr(
        materialization, "_materialization_batches", lambda *_args: iter((batch,))
    )
    monkeypatch.setattr(
        materialization,
        "hash_url_texts",
        lambda *_args, **_kwargs: SimpleNamespace(dtype=np.dtype("float64")),
    )
    with pytest.raises(B1ReconstructionError, match="hashing dtype changed"):
        _fit_b1(cast(Any, object()))

    monkeypatch.setattr(
        materialization, "_materialization_batches", lambda *_args: iter(())
    )
    with pytest.raises(B1ReconstructionError, match="partition is empty"):
        _score_partition(cast(Any, object()), "validation", cast(Any, object()))


def test_score_partition_collects_ordered_batches(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    batches = (
        MaterializationBatch(
            record_ids=("a",),
            sources=("phiusiil-non-final",),
            labels=np.asarray((0,), dtype=np.int64),
            texts=("one",),
        ),
        MaterializationBatch(
            record_ids=("b",),
            sources=("phreshphish-train",),
            labels=np.asarray((1,), dtype=np.int64),
            texts=("two",),
        ),
    )
    monkeypatch.setattr(
        materialization, "_materialization_batches", lambda *_args: iter(batches)
    )
    monkeypatch.setattr(
        materialization, "hash_url_texts", lambda *_args, **_kwargs: object()
    )
    values = iter((np.asarray((0.1,)), np.asarray((0.9,))))
    monkeypatch.setattr(
        materialization, "positive_probability", lambda *_args: next(values)
    )

    scores = _score_partition(cast(Any, object()), "validation", cast(Any, object()))

    assert scores.record_ids == ("a", "b")
    assert scores.sources == ("phiusiil-non-final", "phreshphish-train")
    assert scores.labels.tolist() == [0, 1]
    assert scores.probabilities.tolist() == [0.1, 0.9]


def test_private_parity_reference_covers_development_and_inert_runtime(
    tmp_path: Path,
) -> None:
    estimator, calibrator, _values = _fitted_pair()
    package = tmp_path / "artifact"
    digest = _write_artifact_package(package, _protocol(), estimator, calibrator)
    loaded = LocalEmpiricalArtifactRegistry(artifact_root=tmp_path).load_research(
        manifest_relative_path="artifact/manifest.json",
        expected_manifest_sha256=digest,
    )
    database = sqlite3.connect(":memory:")
    database.execute(
        "CREATE TABLE records(record_id TEXT, partition_name TEXT, "
        "domain_preserving_suffix_text TEXT)"
    )
    rows = tuple(
        (f"record-{index}", "validation", f"example.test/path-{index}")
        for index in range(4)
    )
    database.executemany("INSERT INTO records VALUES(?,?,?)", rows)
    validation = PartitionScores(
        record_ids=tuple(row[0] for row in rows),
        sources=("phiusiil-non-final",) * 4,
        labels=np.asarray((0, 0, 1, 1), dtype=np.int64),
        probabilities=np.asarray((0.01, B1_THRESHOLD - 0.01, B1_THRESHOLD, 0.99)),
    )

    reference = _build_private_parity_reference(
        database, validation, estimator, calibrator, loaded
    )

    assert len(reference["cases"]) == 10
    assert len(reference["three_way_runtime_cases"]) == 6
    assert reference["contains_raw_url"] is False
    assert reference["contains_normalized_text"] is False
    assert all("raw_url" not in case for case in reference["cases"])


def test_metric_builders_and_target_comparators_cover_all_frozen_groups() -> None:
    scores = PartitionScores(
        record_ids=("a", "b", "c", "d"),
        sources=(
            "phiusiil-non-final",
            "phiusiil-non-final",
            "phreshphish-train",
            "phreshphish-train",
        ),
        labels=np.asarray((0, 1, 0, 1), dtype=np.int64),
        probabilities=np.asarray((0.1, 0.9, 0.2, 0.8), dtype=np.float64),
    )
    validation = _validation_metrics(scores)
    calibration = _calibration_metrics(
        scores, np.asarray((0.05, 0.95, 0.15, 0.85), dtype=np.float64)
    )
    validation_target = {
        "pooled": validation["pooled"],
        "per_source": validation["per_source"],
    }
    calibration_target = {
        "overall": calibration["overall"],
        "per_source": {
            "phiusiil-non-final": calibration["phiusiil-non-final"],
            "phreshphish-train": calibration["phreshphish-train"],
        },
        "class_conditional": {
            "benign": calibration["benign"],
            "phishing": calibration["phishing"],
        },
    }
    tolerances = {
        "validation_ranking_metric_absolute": 1e-10,
        "validation_rate_metric_absolute": 1e-12,
        "calibration_metric_absolute": 1e-9,
        "reliability_bin_probability_absolute": 1e-9,
    }

    _compare_validation_targets(validation, validation_target, tolerances)
    _compare_calibration_targets(calibration, calibration_target, tolerances)
    _compare_stage_2_reliability(
        calibration,
        {"calibration": calibration_target},
        tolerances,
    )

    assert validation["pooled"]["support"] == 4
    assert calibration["overall"]["support"] == 4


def test_metric_parity_orchestration_returns_safe_aggregate_sections(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    validation_actual = {"pooled": {"support": 2}, "per_source": {}}
    calibration_section = {
        "support": 2,
        "brier_score": 0.1,
        "log_loss": 0.2,
        "expected_calibration_error": 0.3,
        "reliability_bins": [{"count": 2}],
    }
    calibration_actual = {
        name: dict(calibration_section)
        for name in (
            "overall",
            "phiusiil-non-final",
            "phreshphish-train",
            "benign",
            "phishing",
        )
    }
    compared: list[str] = []
    monkeypatch.setattr(
        materialization, "_validation_metrics", lambda _scores: validation_actual
    )
    monkeypatch.setattr(
        materialization,
        "_calibration_metrics",
        lambda _scores, _calibrated: calibration_actual,
    )
    monkeypatch.setattr(
        materialization,
        "_compare_validation_targets",
        lambda *_args: compared.append("validation"),
    )
    monkeypatch.setattr(
        materialization,
        "_compare_calibration_targets",
        lambda *_args: compared.append("calibration"),
    )
    monkeypatch.setattr(
        materialization,
        "_compare_stage_2_reliability",
        lambda *_args: compared.append("reliability"),
    )
    monkeypatch.setattr(materialization, "_load_json", lambda _path: {})
    protocol = {
        "metric_parity_targets": {"validation": {}, "calibration": {}},
        "metric_parity_tolerances": {"absolute": 0.0},
    }
    empty_scores = PartitionScores(
        (), (), np.asarray([], dtype=np.int64), np.asarray([])
    )

    result = _verify_metric_parity(
        tmp_path,
        protocol,
        empty_scores,
        empty_scores,
        np.asarray([], dtype=np.float64),
    )

    assert compared == ["validation", "calibration", "reliability"]
    assert result["status"] == "PASS"
    assert "reliability_bins" not in result["calibration"]["overall"]


@pytest.mark.parametrize(
    ("field", "value"),
    (
        ("support", 3),
        ("confusion_matrix", {"tn": 0, "fp": 2, "fn": 0, "tp": 2}),
        ("pr_auc", 0.5),
        ("threshold", 0.5),
    ),
)
def test_validation_parity_rejects_each_frozen_invariant(
    field: str, value: object
) -> None:
    section = {
        "support": 4,
        "confusion_matrix": {"tn": 1, "fp": 1, "fn": 0, "tp": 2},
        "threshold": B1_THRESHOLD,
        "precision": 2 / 3,
        "recall": 1.0,
        "f1": 0.8,
        "specificity": 0.5,
        "fpr": 0.5,
        "fnr": 0.0,
        "pr_auc": 0.9,
        "roc_auc": 0.8,
    }
    changed = {**section, field: value}
    tolerances = {
        "validation_ranking_metric_absolute": 1e-10,
        "validation_rate_metric_absolute": 1e-12,
    }
    with pytest.raises(B1ReconstructionError, match="RECONSTRUCTION_PARITY_FAILURE"):
        _compare_validation_section(changed, section, tolerances)


def test_reliability_and_calibration_reject_count_support_and_probability_drift() -> (
    None
):
    section = {
        "support": 2,
        "brier_score": 0.1,
        "log_loss": 0.2,
        "expected_calibration_error": 0.3,
        "reliability_bins": [
            {
                "count": 2,
                "lower": 0.0,
                "upper": 1.0,
                "mean_probability": 0.5,
                "observed_positive_rate": 0.5,
            }
        ],
    }
    actual = {
        name: dict(section)
        for name in (
            "overall",
            "phiusiil-non-final",
            "phreshphish-train",
            "benign",
            "phishing",
        )
    }
    target = {
        "overall": section,
        "per_source": {
            "phiusiil-non-final": section,
            "phreshphish-train": section,
        },
        "class_conditional": {"benign": section, "phishing": section},
    }
    tolerances = {
        "calibration_metric_absolute": 1e-9,
        "reliability_bin_probability_absolute": 1e-9,
    }
    changed_support = {**actual, "overall": {**section, "support": 3}}
    with pytest.raises(B1ReconstructionError, match="RECONSTRUCTION_PARITY_FAILURE"):
        _compare_calibration_targets(changed_support, target, tolerances)

    changed_bin = {
        **section,
        "reliability_bins": [{**section["reliability_bins"][0], "count": 3}],
    }
    changed_actual = {**actual, "overall": changed_bin}
    with pytest.raises(B1ReconstructionError, match="RECONSTRUCTION_PARITY_FAILURE"):
        _compare_stage_2_reliability(
            changed_actual,
            {"calibration": target},
            tolerances,
        )


def test_private_json_path_cleanup_and_protocol_guards_fail_closed(
    tmp_path: Path,
) -> None:
    invalid_json = tmp_path / "invalid.json"
    invalid_json.write_text("[]", encoding="ascii")
    with pytest.raises(B1ReconstructionError, match="JSON evidence is invalid"):
        _load_json(invalid_json)
    with pytest.raises(B1ReconstructionError, match="JSON evidence is unavailable"):
        _load_json(tmp_path / "missing.json")

    outside = tmp_path.parent
    with pytest.raises(B1ReconstructionError, match="leaves the repository"):
        _existing_private_directory(tmp_path, outside)

    failed = tmp_path / "run-a"
    failed.mkdir()
    remove_private_directory_for_failed_run(failed)
    assert not failed.exists()
    with pytest.raises(B1ReconstructionError, match="cleanup target is invalid"):
        remove_private_directory_for_failed_run(tmp_path / "other")

    changed = _protocol()
    changed["score_semantics"] = {
        **changed["score_semantics"],
        "threshold_input": "calibrated_probability",
    }
    with pytest.raises(B1ReconstructionError, match="binding changed"):
        _verify_protocol_bindings(changed)


def test_native_estimator_validation_rejects_dtype_shape_and_nonfinite() -> None:
    estimator, _calibrator, _values = _fitted_pair()
    _verify_native_estimator(estimator)

    names = (
        "coef_",
        "intercept_",
        "_average_coef",
        "_average_intercept",
        "_standard_coef",
        "_standard_intercept",
    )
    valid = {name: np.asarray(getattr(estimator, name)).copy() for name in names}

    wrong_dtype = SimpleNamespace(**valid)
    wrong_dtype.coef_ = wrong_dtype.coef_.astype(np.float64)
    with pytest.raises(B1ReconstructionError, match="native dtype changed"):
        _verify_native_estimator(cast(Any, wrong_dtype))

    wrong_shape = SimpleNamespace(**valid)
    wrong_shape.coef_ = np.zeros((1, 2), dtype=np.float32)
    with pytest.raises(B1ReconstructionError, match="dimension changed"):
        _verify_native_estimator(cast(Any, wrong_shape))

    nonfinite = SimpleNamespace(**valid)
    nonfinite.intercept_ = np.asarray((np.nan,), dtype=np.float32)
    with pytest.raises(B1ReconstructionError, match="non-finite"):
        _verify_native_estimator(cast(Any, nonfinite))


def test_fit_count_calibrator_dtype_and_artifact_shape_fail_closed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    valid_estimator, valid_calibrator, _values = _fitted_pair()

    class FakeEstimator:
        def partial_fit(self, *_args: object, **_kwargs: object) -> None:
            return None

    batch = MaterializationBatch(
        record_ids=("opaque",),
        sources=("phiusiil-non-final",),
        labels=np.asarray((0,), dtype=np.int64),
        texts=("text",),
    )
    monkeypatch.setattr(materialization, "make_b1_estimator", FakeEstimator)
    monkeypatch.setattr(
        materialization, "_materialization_batches", lambda *_args: iter((batch,))
    )
    monkeypatch.setattr(
        materialization,
        "hash_url_texts",
        lambda *_args, **_kwargs: SimpleNamespace(dtype=np.dtype("float32")),
    )
    with pytest.raises(B1ReconstructionError, match="row count changed"):
        _fit_b1(cast(Any, object()))

    class WrongDtypeCalibrator:
        coef_ = np.asarray(((1.0,),), dtype=np.float32)
        intercept_ = np.asarray((0.0,), dtype=np.float32)

        def fit(self, *_args: object, **_kwargs: object) -> None:
            return None

    monkeypatch.setattr(materialization, "make_b1_calibrator", WrongDtypeCalibrator)
    scores = PartitionScores(
        ("a", "b"),
        ("phiusiil-non-final", "phreshphish-train"),
        np.asarray((0, 1), dtype=np.int64),
        np.asarray((0.2, 0.8), dtype=np.float64),
    )
    with pytest.raises(B1ReconstructionError, match="calibrator native dtype changed"):
        _fit_calibrator(scores)

    valid_estimator.coef_ = np.zeros((1, 2), dtype=np.float32)
    with pytest.raises(B1ReconstructionError, match="payload is incompatible"):
        _write_artifact_package(
            tmp_path / "invalid-artifact",
            _protocol(),
            valid_estimator,
            valid_calibrator,
        )


def test_materialization_batches_reject_invalid_label(tmp_path: Path) -> None:
    database_path = tmp_path / "rows.sqlite3"
    database = sqlite3.connect(database_path)
    database.execute(
        "CREATE TABLE records(record_id TEXT, source TEXT, label INTEGER, "
        "domain_preserving_suffix_text TEXT, partition_name TEXT)"
    )
    database.execute(
        "INSERT INTO records VALUES(?,?,?,?,?)",
        ("a", "phiusiil-non-final", 2, "example.test/a", "train"),
    )
    database.commit()
    database.close()
    opened = _open_read_only_database(database_path)
    with pytest.raises(B1ReconstructionError, match="invalid label"):
        list(_materialization_batches(opened, "train"))
    opened.close()


def test_environment_gate_rejects_build_platform_interpreter_dependencies_and_lock(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Simulate each approved prerequisite so every rejection branch is tested
    # independently of the workstation's current Python patch release.
    monkeypatch.setattr(
        materialization.sys, "version", materialization._EXPECTED_PYTHON_BUILD
    )
    monkeypatch.setattr(
        materialization.platform, "platform", lambda: materialization._EXPECTED_PLATFORM
    )
    monkeypatch.setattr(materialization.platform, "machine", lambda: "AMD64")
    approved_dependencies = dict(materialization._EXPECTED_DEPENDENCIES)
    monkeypatch.setattr(
        materialization, "package_version", lambda name: approved_dependencies[name]
    )
    monkeypatch.setattr(
        materialization.np,
        "__version__",
        materialization._EXPECTED_DEPENDENCIES["numpy"],
    )
    monkeypatch.setattr(
        materialization.sklearn,
        "__version__",
        materialization._EXPECTED_DEPENDENCIES["scikit-learn"],
    )
    monkeypatch.setattr(
        materialization,
        "_file_sha256",
        lambda _: materialization._EXPECTED_EXECUTABLE_SHA256,
    )
    with monkeypatch.context() as scoped:
        scoped.setattr(materialization.sys, "version", "changed")
        with pytest.raises(B1ReconstructionError, match="Python build changed"):
            verify_materialization_environment(tmp_path)
    with monkeypatch.context() as scoped:
        scoped.setattr(materialization.platform, "platform", lambda: "changed")
        with pytest.raises(B1ReconstructionError, match="platform changed"):
            verify_materialization_environment(tmp_path)

    with monkeypatch.context() as scoped:
        scoped.setattr(materialization, "_file_sha256", lambda _path: "changed")
        with pytest.raises(B1ReconstructionError, match="interpreter changed"):
            verify_materialization_environment(tmp_path)

    with monkeypatch.context() as scoped:
        scoped.setattr(
            materialization,
            "_file_sha256",
            lambda _path: materialization._EXPECTED_EXECUTABLE_SHA256,
        )
        scoped.setattr(materialization, "_EXPECTED_DEPENDENCIES", {})
        with pytest.raises(B1ReconstructionError, match="dependencies changed"):
            verify_materialization_environment(tmp_path)

    with monkeypatch.context() as scoped:
        scoped.setattr(
            materialization,
            "_file_sha256",
            lambda _path: materialization._EXPECTED_EXECUTABLE_SHA256,
        )
        with pytest.raises(B1ReconstructionError, match="lock is unavailable"):
            verify_materialization_environment(tmp_path)

    lock_directory = tmp_path / "ml"
    lock_directory.mkdir()
    (lock_directory / "requirements.lock").write_text(
        "synthetic lock", encoding="ascii"
    )
    accepted = verify_materialization_environment(tmp_path)
    assert accepted.python_build == materialization._EXPECTED_PYTHON_BUILD
    assert dict(accepted.dependency_versions) == approved_dependencies
    assert accepted.architecture == "AMD64"


def test_current_unapproved_python_remains_blocked(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(materialization.sys, "version", "unapproved-product-runtime")
    with pytest.raises(B1ReconstructionError, match="Python build changed"):
        verify_materialization_environment(ROOT)


def test_protocol_gate_rejects_estimator_and_calibrator_parameter_drift() -> None:
    estimator_changed = _protocol()
    estimator_changed["estimator"] = {
        "parameters": {**estimator_changed["estimator"]["parameters"], "alpha": 1.0}
    }
    with pytest.raises(B1ReconstructionError, match="estimator configuration changed"):
        _verify_protocol_bindings(estimator_changed)

    calibrator_changed = _protocol()
    calibrator_changed["calibrator"] = {
        "parameters": {
            **calibrator_changed["calibrator"]["parameters"],
            "C": 2.0,
        }
    }
    with pytest.raises(B1ReconstructionError, match="calibrator configuration changed"):
        _verify_protocol_bindings(calibrator_changed)

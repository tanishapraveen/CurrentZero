"""Approved deterministic B1 reconstruction and private artifact packaging.

This module is intentionally limited to the frozen X2B B1 candidate. It never
selects a model, changes a threshold, opens a final-test source, or activates an
empirical result in the public product.
"""

from __future__ import annotations

import hashlib
import platform
import shutil
import sqlite3
import struct
import sys
import time
from collections.abc import Iterator, Mapping, Sequence
from contextlib import closing
from dataclasses import dataclass
from decimal import Decimal
from importlib.metadata import version as package_version
from pathlib import Path
from typing import Any, Final, cast

import numpy as np
import sklearn
from numpy.typing import NDArray
from scipy.sparse import csr_matrix
from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    HASH_DIMENSION,
    hash_normalized_text,
    transform_url_text,
)
from security_analyzer_v1.modeling.empirical_artifacts import (
    EMPIRICAL_COEFFICIENT_FILENAME,
    EMPIRICAL_PAYLOAD_FILENAMES,
    LoadedEmpiricalArtifact,
    LocalEmpiricalArtifactRegistry,
)
from security_analyzer_v1.modeling.empirical_inference import (
    ResearchEmpiricalInferenceService,
)
from security_analyzer_v1.modeling.json_io import (
    canonical_json_bytes,
    strict_json_loads,
)
from sklearn.linear_model import LogisticRegression, SGDClassifier
from threadpoolctl import threadpool_limits

from security_analyzer_v1_ml.character_hashing import hash_url_texts
from security_analyzer_v1_ml.x2b_reconstruction import (
    B1ReconstructionError,
    make_b1_calibrator,
    make_b1_estimator,
    positive_probability,
    verify_reconstruction_database_gate,
)
from security_analyzer_v1_ml.x2b_stage1 import _metrics
from security_analyzer_v1_ml.x2b_stage2 import _calibration_quality

B1_ARTIFACT_ID: Final = "x2b-b1-domain-preserving-source-class-balanced"
B1_ARTIFACT_VERSION: Final = "1.0.0-research.1"
B1_CALIBRATION_VERSION: Final = "x2b-b1-probability-calibration-1.0.0"
B1_RECONSTRUCTION_PROTOCOL_SHA256: Final = (
    "47ca56aaa5bdb35edb929d60a2eea67c6723a49356a249cb26e10de39d045d5c"
)
X2B_PROTOCOL_SHA256: Final = (
    "a54bbbb348f86c945571e0daa6b37908b4ac9aea659c1e062ef3993d14413069"
)
X2B_STAGE_2_SHA256: Final = (
    "b5f0fca90b0e7305e204fabd5f55daa295297bcd8f29fef3de75ba4371265cb5"
)
B1_THRESHOLD: Final = 0.6245134472846985
BATCH_ROWS: Final = 2048
EPOCHS: Final = 3
RUNTIME_PROBABILITY_TOLERANCE: Final = 1e-9

_WEIGHT_TEXT: Final = {
    ("phiusiil-non-final", 0): "1.205698310425660009991417628",
    ("phiusiil-non-final", 1): "1.985429674316571042861964225",
    ("phreshphish-train", 0): "0.7474172979497196944431209999",
    ("phreshphish-train", 1): "0.7524481981261791321587311739",
}
SOURCE_CLASS_WEIGHTS: Final = {
    key: float(Decimal(value)) for key, value in _WEIGHT_TEXT.items()
}

_EXPECTED_DEPENDENCIES: Final = {
    "joblib": "1.5.3",
    "narwhals": "2.24.0",
    "numpy": "2.5.1",
    "pyarrow": "25.0.0",
    "scikit-learn": "1.9.0",
    "scipy": "1.18.0",
    "threadpoolctl": "3.6.0",
}
_EXPECTED_PYTHON_BUILD: Final = (
    "3.12.13 (main, Aug  7 2026, 02:26:41) [MSC v.1944 64 bit (AMD64)]"
)
_EXPECTED_PLATFORM: Final = "Windows-11-10.0.26200-SP0"
_EXPECTED_EXECUTABLE_SHA256: Final = (
    "d8e3f0adf246db00358c0c4ed349cf714898178f9558fb0e944f79f5c07f8eaa"
)

_LIMITATIONS: Final = (
    "Private research-only reconstruction; not approved for product classification.",
    "The original X2B fitted parameters were not retained.",
    "No untouched external confirmation has occurred.",
    "Material source and domain instability remains documented.",
    "Production and public distribution remain blocked.",
)

_INERT_FIXTURES: Final = (
    ("short-structure", "https://example.com/a"),
    (
        "long-structure",
        "https://example.com/" + "lesson/" * 220 + "finish",
    ),
    (
        "privacy-placeholders",
        "https://student@example.test/path/student@example.test/550e8400-e29b-41d4-a716-446655440000",
    ),
    (
        "query-replacement",
        "https://example.com/help?token=synthetic-value&next=https%3A%2F%2Fexample.org",
    ),
    ("idn-punycode", "https://xn--bcher-kva.example/help"),
    (
        "bounded-maximum-input",
        "https://example.com/" + "a" * (2048 - len("https://example.com/")),
    ),
)


@dataclass(frozen=True, slots=True)
class EnvironmentEvidence:
    python_executable: str
    python_build: str
    platform: str
    architecture: str
    executable_sha256: str
    dependency_versions: tuple[tuple[str, str], ...]
    dependency_lock_sha256: str


@dataclass(frozen=True, slots=True)
class MaterializationBatch:
    record_ids: tuple[str, ...]
    sources: tuple[str, ...]
    labels: NDArray[np.int64]
    texts: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class PartitionScores:
    record_ids: tuple[str, ...]
    sources: tuple[str, ...]
    labels: NDArray[np.int64]
    probabilities: NDArray[np.float64]


@dataclass(frozen=True, slots=True)
class RunResult:
    run_id: str
    run_directory: Path
    manifest_sha256: str
    artifact_bytes: int
    coefficient_sha256: str
    parity_reference_sha256: str
    safe_result_sha256: str


def verify_materialization_environment(repository_root: Path) -> EnvironmentEvidence:
    """Fail closed unless the approved interpreter and dependency set is active."""

    root = repository_root.resolve(strict=True)
    executable = Path(sys.base_prefix) / "python.exe"
    versions = {
        "joblib": package_version("joblib"),
        "narwhals": package_version("narwhals"),
        "numpy": np.__version__,
        "pyarrow": package_version("pyarrow"),
        "scikit-learn": sklearn.__version__,
        "scipy": package_version("scipy"),
        "threadpoolctl": package_version("threadpoolctl"),
    }
    if sys.version != _EXPECTED_PYTHON_BUILD:
        raise B1ReconstructionError("B1 reconstruction Python build changed")
    if platform.platform() != _EXPECTED_PLATFORM or platform.machine() != "AMD64":
        raise B1ReconstructionError("B1 reconstruction platform changed")
    executable_sha256 = _file_sha256(executable)
    if executable_sha256 != _EXPECTED_EXECUTABLE_SHA256:
        raise B1ReconstructionError("B1 reconstruction interpreter changed")
    if versions != _EXPECTED_DEPENDENCIES:
        raise B1ReconstructionError("B1 reconstruction dependencies changed")
    lock_path = root / "ml" / "requirements.lock"
    if not lock_path.is_file() or lock_path.is_symlink():
        raise B1ReconstructionError("B1 reconstruction dependency lock is unavailable")
    return EnvironmentEvidence(
        python_executable=str(Path(sys.executable).resolve()),
        python_build=sys.version,
        platform=platform.platform(),
        architecture=platform.machine(),
        executable_sha256=executable_sha256,
        dependency_versions=tuple(sorted(versions.items())),
        dependency_lock_sha256=_file_sha256(lock_path),
    )


def materialize_b1_run(
    *, repository_root: Path, protocol_path: Path, run_id: str, run_directory: Path
) -> RunResult:
    """Independently reconstruct, validate, and package one private B1 run."""

    root = repository_root.resolve(strict=True)
    if run_id not in {"A", "B"}:
        raise B1ReconstructionError("B1 reconstruction run identity is invalid")
    output = _new_private_directory(root, run_directory)
    started = time.perf_counter()
    environment = verify_materialization_environment(root)
    protocol_digest = _file_sha256(protocol_path)
    if protocol_digest != B1_RECONSTRUCTION_PROTOCOL_SHA256:
        raise B1ReconstructionError("B1 reconstruction protocol digest changed")
    protocol = _load_json(protocol_path)
    _verify_protocol_bindings(protocol)
    gate = verify_reconstruction_database_gate(
        repository_root=root, protocol_path=protocol_path
    )
    _verify_x2b_evidence(root)
    database_path = root / str(
        cast(Mapping[str, Any], protocol["inputs"])["database_path"]
    )

    with closing(_open_read_only_database(database_path)) as database:
        training_started = time.perf_counter()
        estimator = _fit_b1(database)
        training_seconds = time.perf_counter() - training_started
        validation = _score_partition(database, "validation", estimator)
        calibration_base = _score_partition(database, "calibration", estimator)
        calibrator = _fit_calibrator(calibration_base)
        calibration_probabilities = np.asarray(
            calibrator.predict_proba(calibration_base.probabilities.reshape(-1, 1))[
                :, 1
            ],
            dtype=np.float64,
        )
        metrics = _verify_metric_parity(
            root,
            protocol,
            validation,
            calibration_base,
            calibration_probabilities,
        )
        package = output / "artifact"
        manifest_sha256 = _write_artifact_package(
            package,
            protocol,
            estimator,
            calibrator,
        )
        loaded = LocalEmpiricalArtifactRegistry(artifact_root=output).load_research(
            manifest_relative_path="artifact/manifest.json",
            expected_manifest_sha256=manifest_sha256,
        )
        parity_reference = _build_private_parity_reference(
            database,
            validation,
            estimator,
            calibrator,
            loaded,
        )

    parity_path = output / "private-parity-reference.json"
    _write_json(parity_path, parity_reference)
    parity_digest = _file_sha256(parity_path)
    artifact_files = _artifact_file_evidence(package)
    artifact_bytes = sum(int(item["size_bytes"]) for item in artifact_files)
    safe_result = {
        "run_result_schema_version": "x2b-b1-materialization-run-1.0.0",
        "run_id": run_id,
        "artifact_id": B1_ARTIFACT_ID,
        "artifact_version": B1_ARTIFACT_VERSION,
        "reconstruction_protocol_sha256": protocol_digest,
        "database_sha256": gate.database_sha256,
        "database_bytes": gate.database_bytes,
        "schema_sha256": gate.schema_sha256,
        "environment": {
            "python_build": environment.python_build,
            "platform": environment.platform,
            "architecture": environment.architecture,
            "executable_sha256": environment.executable_sha256,
            "dependency_versions": dict(environment.dependency_versions),
            "dependency_lock_sha256": environment.dependency_lock_sha256,
        },
        "training": {
            "method": "partial_fit",
            "epochs": EPOCHS,
            "batch_rows": BATCH_ROWS,
            "row_order": "record_id_ascending_each_epoch",
            "thread_count": 1,
            "weight_conversion": (
                "exact decimal text to IEEE-754 binary64 using Python Decimal "
                "then float"
            ),
            "training_seconds": training_seconds,
        },
        "metric_parity": metrics,
        "artifact_files": artifact_files,
        "manifest_sha256": manifest_sha256,
        "artifact_bytes": artifact_bytes,
        "parity_reference_sha256": parity_digest,
        "elapsed_seconds": time.perf_counter() - started,
        "boundaries": _safe_boundaries(),
    }
    result_path = output / "run-result.json"
    _write_json(result_path, safe_result)
    final_gate = verify_reconstruction_database_gate(
        repository_root=root, protocol_path=protocol_path
    )
    if final_gate != gate:
        raise B1ReconstructionError("B1 reconstruction database gate changed")
    return RunResult(
        run_id=run_id,
        run_directory=output,
        manifest_sha256=manifest_sha256,
        artifact_bytes=artifact_bytes,
        coefficient_sha256=next(
            str(item["sha256"])
            for item in artifact_files
            if item["filename"] == EMPIRICAL_COEFFICIENT_FILENAME
        ),
        parity_reference_sha256=parity_digest,
        safe_result_sha256=_file_sha256(result_path),
    )


def finalize_reproducible_runs(
    *,
    repository_root: Path,
    run_a_directory: Path,
    run_b_directory: Path,
    artifact_directory: Path,
    parity_reference_path: Path,
    reproducibility_path: Path,
) -> dict[str, Any]:
    """Require independent byte identity before retaining a canonical package."""

    root = repository_root.resolve(strict=True)
    run_a = _existing_private_directory(root, run_a_directory)
    run_b = _existing_private_directory(root, run_b_directory)
    a_package = run_a / "artifact"
    b_package = run_b / "artifact"
    filenames = ("manifest.json", *sorted(EMPIRICAL_PAYLOAD_FILENAMES))
    mismatches = [
        name
        for name in filenames
        if (a_package / name).read_bytes() != (b_package / name).read_bytes()
    ]
    if mismatches:
        raise B1ReconstructionError("RECONSTRUCTION_PARITY_FAILURE")
    if (run_a / "private-parity-reference.json").read_bytes() != (
        run_b / "private-parity-reference.json"
    ).read_bytes():
        raise B1ReconstructionError("RECONSTRUCTION_PARITY_FAILURE")

    destination = _new_private_directory(root, artifact_directory)
    for name in filenames:
        shutil.copyfile(a_package / name, destination / name)
    parity_destination = _new_private_file(root, parity_reference_path)
    shutil.copyfile(run_a / "private-parity-reference.json", parity_destination)
    manifest_sha256 = _file_sha256(destination / "manifest.json")
    LocalEmpiricalArtifactRegistry(artifact_root=destination.parent).load_research(
        manifest_relative_path=f"{destination.name}/manifest.json",
        expected_manifest_sha256=manifest_sha256,
    )
    evidence = {
        "reproducibility_schema_version": "x2b-b1-run-reproducibility-1.0.0",
        "artifact_id": B1_ARTIFACT_ID,
        "artifact_version": B1_ARTIFACT_VERSION,
        "run_a_run_b_artifact_byte_identity": True,
        "run_a_run_b_parity_reference_byte_identity": True,
        "original_x2b_binary_identity_claimed": False,
        "manifest_sha256": manifest_sha256,
        "artifact_files": _artifact_file_evidence(destination),
        "parity_reference_sha256": _file_sha256(parity_destination),
        "boundaries": _safe_boundaries(),
    }
    evidence_path = _new_private_file(root, reproducibility_path)
    _write_json(evidence_path, evidence)
    return evidence


def _fit_b1(database: sqlite3.Connection) -> SGDClassifier:
    estimator = make_b1_estimator()
    classes = np.asarray((0, 1), dtype=np.int64)
    first = True
    with threadpool_limits(limits=1):
        for _epoch in range(EPOCHS):
            observed = 0
            for batch in _materialization_batches(database, "train"):
                matrix = hash_url_texts(batch.texts, dimension=HASH_DIMENSION)
                if matrix.dtype != np.float32:
                    raise B1ReconstructionError("B1 hashing dtype changed")
                weights = np.asarray(
                    [
                        SOURCE_CLASS_WEIGHTS[(source, int(label))]
                        for source, label in zip(
                            batch.sources, batch.labels, strict=True
                        )
                    ],
                    dtype=np.float64,
                )
                if first:
                    estimator.partial_fit(
                        matrix,
                        batch.labels,
                        classes=classes,
                        sample_weight=weights,
                    )
                    first = False
                else:
                    estimator.partial_fit(
                        matrix,
                        batch.labels,
                        sample_weight=weights,
                    )
                observed += len(batch.labels)
            if observed != 376_501:
                raise B1ReconstructionError("B1 training row count changed")
    _verify_native_estimator(estimator)
    return estimator


def _score_partition(
    database: sqlite3.Connection, partition: str, estimator: SGDClassifier
) -> PartitionScores:
    record_ids: list[str] = []
    sources: list[str] = []
    labels: list[NDArray[np.int64]] = []
    probabilities: list[NDArray[np.float64]] = []
    with threadpool_limits(limits=1):
        for batch in _materialization_batches(database, partition):
            matrix = hash_url_texts(batch.texts, dimension=HASH_DIMENSION)
            record_ids.extend(batch.record_ids)
            sources.extend(batch.sources)
            labels.append(batch.labels)
            probabilities.append(positive_probability(estimator, matrix))
    if not labels:
        raise B1ReconstructionError(f"B1 {partition} partition is empty")
    return PartitionScores(
        record_ids=tuple(record_ids),
        sources=tuple(sources),
        labels=np.concatenate(labels),
        probabilities=np.concatenate(probabilities),
    )


def _fit_calibrator(calibration: PartitionScores) -> LogisticRegression:
    values = np.asarray(calibration.probabilities.reshape(-1, 1), dtype=np.float64)
    calibrator = make_b1_calibrator()
    with threadpool_limits(limits=1):
        calibrator.fit(values, calibration.labels)
    if (
        values.dtype != np.float64
        or calibrator.coef_.dtype != np.float64
        or calibrator.intercept_.dtype != np.float64
    ):
        raise B1ReconstructionError("B1 calibrator native dtype changed")
    return calibrator


def _materialization_batches(
    database: sqlite3.Connection, partition: str
) -> Iterator[MaterializationBatch]:
    last_record_id = ""
    while True:
        rows = database.execute(
            "SELECT record_id, source, label, domain_preserving_suffix_text "
            "FROM records WHERE partition_name = ? AND record_id > ? "
            "ORDER BY record_id LIMIT ?",
            (partition, last_record_id, BATCH_ROWS),
        ).fetchall()
        if not rows:
            return
        sources = tuple(str(row[1]) for row in rows)
        labels = np.asarray([int(row[2]) for row in rows], dtype=np.int64)
        if set(sources) - {"phiusiil-non-final", "phreshphish-train"}:
            raise B1ReconstructionError("B1 encountered an unapproved source")
        if set(labels.tolist()) - {0, 1}:
            raise B1ReconstructionError("B1 encountered an invalid label")
        batch = MaterializationBatch(
            record_ids=tuple(str(row[0]) for row in rows),
            sources=sources,
            labels=labels,
            texts=tuple(str(row[3]) for row in rows),
        )
        yield batch
        last_record_id = batch.record_ids[-1]


def _verify_metric_parity(
    root: Path,
    protocol: Mapping[str, Any],
    validation: PartitionScores,
    calibration_base: PartitionScores,
    calibrated: NDArray[np.float64],
) -> dict[str, Any]:
    validation_actual = _validation_metrics(validation)
    calibration_actual = _calibration_metrics(calibration_base, calibrated)
    targets = cast(Mapping[str, Any], protocol["metric_parity_targets"])
    tolerances = cast(Mapping[str, Any], protocol["metric_parity_tolerances"])
    _compare_validation_targets(
        validation_actual, cast(Mapping[str, Any], targets["validation"]), tolerances
    )
    _compare_calibration_targets(
        calibration_actual,
        cast(Mapping[str, Any], targets["calibration"]),
        tolerances,
    )
    stage_2 = _load_json(
        root / "ml/data/processed/x2b-url-source-diverse-1/stage-2.json"
    )
    _compare_stage_2_reliability(calibration_actual, stage_2, tolerances)
    return {
        "status": "PASS",
        "threshold": B1_THRESHOLD,
        "validation": validation_actual,
        "calibration": {
            name: {
                key: value
                for key, value in cast(Mapping[str, Any], section).items()
                if key != "reliability_bins"
            }
            for name, section in calibration_actual.items()
        },
        "tolerances": dict(tolerances),
    }


def _validation_metrics(scores: PartitionScores) -> dict[str, Any]:
    sources = np.asarray(scores.sources)
    return {
        "pooled": _metrics(scores.labels, scores.probabilities, B1_THRESHOLD),
        "per_source": {
            source: _metrics(
                scores.labels[sources == source],
                scores.probabilities[sources == source],
                B1_THRESHOLD,
            )
            for source in ("phiusiil-non-final", "phreshphish-train")
        },
    }


def _calibration_metrics(
    scores: PartitionScores, calibrated: NDArray[np.float64]
) -> dict[str, Any]:
    sources = np.asarray(scores.sources)
    return {
        "overall": _calibration_quality(scores.labels, calibrated, 10),
        "phiusiil-non-final": _calibration_quality(
            scores.labels[sources == "phiusiil-non-final"],
            calibrated[sources == "phiusiil-non-final"],
            10,
        ),
        "phreshphish-train": _calibration_quality(
            scores.labels[sources == "phreshphish-train"],
            calibrated[sources == "phreshphish-train"],
            10,
        ),
        "benign": _calibration_quality(
            scores.labels[scores.labels == 0], calibrated[scores.labels == 0], 10
        ),
        "phishing": _calibration_quality(
            scores.labels[scores.labels == 1], calibrated[scores.labels == 1], 10
        ),
    }


def _compare_validation_targets(
    actual: Mapping[str, Any],
    target: Mapping[str, Any],
    tolerances: Mapping[str, Any],
) -> None:
    _compare_validation_section(
        cast(Mapping[str, Any], actual["pooled"]),
        cast(Mapping[str, Any], target["pooled"]),
        tolerances,
    )
    for source in ("phiusiil-non-final", "phreshphish-train"):
        _compare_validation_section(
            cast(
                Mapping[str, Any], cast(Mapping[str, Any], actual["per_source"])[source]
            ),
            cast(
                Mapping[str, Any], cast(Mapping[str, Any], target["per_source"])[source]
            ),
            tolerances,
        )


def _compare_validation_section(
    actual: Mapping[str, Any],
    target: Mapping[str, Any],
    tolerances: Mapping[str, Any],
) -> None:
    if int(actual["support"]) != int(target["support"]):
        _parity_failure()
    if dict(cast(Mapping[str, Any], actual["confusion_matrix"])) != dict(
        cast(Mapping[str, Any], target["confusion_matrix"])
    ):
        _parity_failure()
    ranking = float(tolerances["validation_ranking_metric_absolute"])
    rates = float(tolerances["validation_rate_metric_absolute"])
    for key in ("pr_auc", "roc_auc"):
        if key in target and abs(float(actual[key]) - float(target[key])) > ranking:
            _parity_failure()
    for key in ("precision", "recall", "f1", "specificity", "fpr", "fnr"):
        if key in target and abs(float(actual[key]) - float(target[key])) > rates:
            _parity_failure()
    if float(actual["threshold"]) != float(target.get("threshold", B1_THRESHOLD)):
        _parity_failure()


def _compare_calibration_targets(
    actual: Mapping[str, Any],
    target: Mapping[str, Any],
    tolerances: Mapping[str, Any],
) -> None:
    pairs = {
        "overall": cast(Mapping[str, Any], target["overall"]),
        "phiusiil-non-final": cast(Mapping[str, Any], target["per_source"])[
            "phiusiil-non-final"
        ],
        "phreshphish-train": cast(Mapping[str, Any], target["per_source"])[
            "phreshphish-train"
        ],
        "benign": cast(Mapping[str, Any], target["class_conditional"])["benign"],
        "phishing": cast(Mapping[str, Any], target["class_conditional"])["phishing"],
    }
    tolerance = float(tolerances["calibration_metric_absolute"])
    for name, expected in pairs.items():
        observed = cast(Mapping[str, Any], actual[name])
        if int(observed["support"]) != int(expected["support"]):
            _parity_failure()
        for key in ("brier_score", "log_loss", "expected_calibration_error"):
            if abs(float(observed[key]) - float(expected[key])) > tolerance:
                _parity_failure()


def _compare_stage_2_reliability(
    actual: Mapping[str, Any],
    stage_2: Mapping[str, Any],
    tolerances: Mapping[str, Any],
) -> None:
    calibration = cast(Mapping[str, Any], stage_2["calibration"])
    targets = {
        "overall": calibration["overall"],
        "phiusiil-non-final": cast(Mapping[str, Any], calibration["per_source"])[
            "phiusiil-non-final"
        ],
        "phreshphish-train": cast(Mapping[str, Any], calibration["per_source"])[
            "phreshphish-train"
        ],
        "benign": cast(Mapping[str, Any], calibration["class_conditional"])["benign"],
        "phishing": cast(Mapping[str, Any], calibration["class_conditional"])[
            "phishing"
        ],
    }
    tolerance = float(tolerances["reliability_bin_probability_absolute"])
    for name, target in targets.items():
        observed_bins = cast(
            Sequence[Mapping[str, Any]],
            cast(Mapping[str, Any], actual[name])["reliability_bins"],
        )
        target_bins = cast(
            Sequence[Mapping[str, Any]],
            cast(Mapping[str, Any], target)["reliability_bins"],
        )
        if len(observed_bins) != len(target_bins):
            _parity_failure()
        for observed, expected in zip(observed_bins, target_bins, strict=True):
            if int(observed["count"]) != int(expected["count"]):
                _parity_failure()
            for key in ("lower", "upper", "mean_probability", "observed_positive_rate"):
                if observed[key] is None or expected[key] is None:
                    if observed[key] is not expected[key]:
                        _parity_failure()
                elif abs(float(observed[key]) - float(expected[key])) > tolerance:
                    _parity_failure()


def _write_artifact_package(
    package: Path,
    protocol: Mapping[str, Any],
    estimator: SGDClassifier,
    calibrator: LogisticRegression,
) -> str:
    package.mkdir(parents=True, exist_ok=False)
    coefficient_path = package / EMPIRICAL_COEFFICIENT_FILENAME
    coefficients = np.asarray(estimator.coef_[0])
    if coefficients.dtype != np.float32 or coefficients.shape != (HASH_DIMENSION,):
        raise B1ReconstructionError("B1 coefficient payload is incompatible")
    if sys.byteorder != "little" or coefficients.dtype.byteorder not in {"=", "<"}:
        raise B1ReconstructionError("B1 coefficient byte order is incompatible")
    coefficient_path.write_bytes(coefficients.tobytes(order="C"))
    if coefficient_path.stat().st_size != 4_194_304:
        raise B1ReconstructionError("B1 coefficient byte count changed")

    intercept = float(estimator.intercept_[0])
    calibration_coefficient = float(calibrator.coef_[0, 0])
    calibration_intercept = float(calibrator.intercept_[0])
    model = {
        "model_schema_version": "empirical-url-logistic-model-2.0.0",
        "artifact_id": B1_ARTIFACT_ID,
        "artifact_version": B1_ARTIFACT_VERSION,
        "model_type": "sklearn_sgd_logistic_deterministic_reconstruction",
        "coefficient_file": EMPIRICAL_COEFFICIENT_FILENAME,
        "coefficient_count": HASH_DIMENSION,
        "coefficient_dtype": "float32",
        "byte_order": "little",
        "intercept_count": 1,
        "intercept_dtype": "float32",
        "intercept": intercept,
        "linear_score_semantics": "decision_function",
        "probability_transform": "sigmoid_linear_score",
        "score_semantics": "positive_class_probability",
        "operating_threshold": B1_THRESHOLD,
        "threshold_input": "uncalibrated_probability",
        "preprocessing_version": "url-text-normalized-1.0.0",
        "feature_representation_version": "url-character-hashing-1.0.0",
        "representation": "domain_preserving_suffix_text",
        "hash_dimension": HASH_DIMENSION,
        "character_ngram_minimum": 3,
        "character_ngram_maximum": 5,
        "hash_seed": 0,
        "alternate_sign": False,
        "l2_normalization": True,
    }
    calibration = {
        "calibration_schema_version": "empirical-url-calibration-2.0.0",
        "artifact_id": B1_ARTIFACT_ID,
        "artifact_version": B1_ARTIFACT_VERSION,
        "calibration_version": B1_CALIBRATION_VERSION,
        "method": "sklearn-logistic-regression-on-probability-1.0.0",
        "coefficient": calibration_coefficient,
        "intercept": calibration_intercept,
        "coefficient_dtype": "float64",
        "intercept_dtype": "float64",
        "calibration_input": "uncalibrated_probability",
        "output_semantics": "calibrated_positive_class_probability",
    }
    evaluation = {
        "evaluation_schema_version": "x2b-b1-reconstruction-evaluation-1.0.0",
        "artifact_id": B1_ARTIFACT_ID,
        "artifact_version": B1_ARTIFACT_VERSION,
        "synthetic": False,
        "empirical_metrics_present": True,
        "claim": (
            "A deterministic reconstruction of the frozen X2B B1 training protocol."
        ),
        "checks": [
            "Frozen input and environment integrity passed.",
            "Frozen X2B aggregate metric parity passed.",
            "Artifact schema and numeric validation passed.",
        ],
        "limitations": list(_LIMITATIONS),
        "reconstruction_protocol_sha256": B1_RECONSTRUCTION_PROTOCOL_SHA256,
        "x2b_stage_2_sha256": X2B_STAGE_2_SHA256,
        "metric_parity_passed": True,
    }
    _write_json(package / "model.json", model)
    _write_json(package / "calibration.json", calibration)
    _write_json(package / "evaluation.json", evaluation)
    inputs = cast(Mapping[str, Any], protocol["inputs"])
    manifest = {
        "manifest_schema_version": "empirical-url-research-manifest-2.0.0",
        "approval_state": "research_only",
        "artifact_id": B1_ARTIFACT_ID,
        "artifact_version": B1_ARTIFACT_VERSION,
        "artifact_type": "x2b_b1_deterministic_reconstruction",
        "preprocessing_version": "url-text-normalized-1.0.0",
        "feature_representation_version": "url-character-hashing-1.0.0",
        "representation": "domain_preserving_suffix_text",
        "calibration_version": B1_CALIBRATION_VERSION,
        "training_data_version": "x2a-url-development-1.0.0",
        "synthetic": False,
        "provenance": {
            "provenance_kind": "x2b_b1_reconstruction",
            "authored_by": "security-analyzer-project",
            "purpose": "deterministic-x2b-b1-protocol-reconstruction",
            "data_source": "frozen-x2a-private-research-database",
            "created_at": "2026-08-12T00:00:00Z",
            "reconstruction_protocol_sha256": B1_RECONSTRUCTION_PROTOCOL_SHA256,
            "source_database_sha256": inputs["database_sha256"],
            "source_database_schema_sha256": inputs["schema_sha256"],
            "original_model_binary_retained": False,
            "reconstruction_identity": (
                "A deterministic reconstruction of the frozen X2B B1 training protocol."
            ),
        },
        "limitations": list(_LIMITATIONS),
        "files": [],
    }
    manifest["files"] = _artifact_file_evidence(package, include_manifest=False)
    _write_json(package / "manifest.json", manifest)
    return _file_sha256(package / "manifest.json")


def _build_private_parity_reference(
    database: sqlite3.Connection,
    validation: PartitionScores,
    estimator: SGDClassifier,
    calibrator: LogisticRegression,
    package: LoadedEmpiricalArtifact,
) -> dict[str, Any]:
    cases: list[dict[str, Any]] = []
    probabilities = validation.probabilities
    choices = {
        "minimum-probability": int(np.argmin(probabilities)),
        "maximum-probability": int(np.argmax(probabilities)),
    }
    below = np.flatnonzero(probabilities < B1_THRESHOLD)
    above = np.flatnonzero(probabilities >= B1_THRESHOLD)
    if len(below) == 0 or len(above) == 0:
        raise B1ReconstructionError("B1 threshold parity cases are unavailable")
    choices["near-below-threshold"] = int(below[np.argmax(probabilities[below])])
    choices["near-above-threshold"] = int(above[np.argmin(probabilities[above])])
    for kind, index in choices.items():
        record_id = validation.record_ids[index]
        row = database.execute(
            "SELECT domain_preserving_suffix_text FROM records "
            "WHERE partition_name = 'validation' AND record_id = ?",
            (record_id,),
        ).fetchone()
        if row is None:
            raise B1ReconstructionError("B1 parity record is unavailable")
        matrix = hash_url_texts((str(row[0]),), dimension=HASH_DIMENSION)
        cases.append(
            _parity_case(
                kind=kind,
                opaque_record_id=record_id,
                origin="authorized-development-validation",
                matrix=matrix,
                estimator=estimator,
                calibrator=calibrator,
            )
        )

    runtime_checks = []
    for kind, raw_url in _INERT_FIXTURES:
        bundle = transform_url_text(raw_url)
        text = bundle.domain_preserving_suffix_text
        matrix = hash_url_texts((text,), dimension=HASH_DIMENSION)
        runtime_vector = hash_normalized_text(text)
        if runtime_vector.indices != tuple(int(value) for value in matrix.indices):
            raise B1ReconstructionError("B1 runtime hash index parity failed")
        np.testing.assert_allclose(
            np.asarray(runtime_vector.values, dtype=np.float32),
            matrix.data,
            rtol=0,
            atol=0,
        )
        case = _parity_case(
            kind=kind,
            opaque_record_id=hashlib.sha256(
                f"b1m-inert-fixture:{kind}".encode("ascii")
            ).hexdigest(),
            origin="inert-synthetic-fixture",
            matrix=matrix,
            estimator=estimator,
            calibrator=calibrator,
        )
        runtime_signal = ResearchEmpiricalInferenceService(package).infer(raw_url)
        if not runtime_signal.available:
            raise B1ReconstructionError("B1 runtime parity inference failed")
        if (
            abs(
                cast(float, runtime_signal.uncalibrated_probability)
                - float(case["expected_uncalibrated_probability"])
            )
            > RUNTIME_PROBABILITY_TOLERANCE
            or abs(
                cast(float, runtime_signal.calibrated_probability)
                - float(case["expected_calibrated_probability"])
            )
            > RUNTIME_PROBABILITY_TOLERANCE
            or runtime_signal.threshold_triggered != case["expected_threshold_result"]
        ):
            raise B1ReconstructionError("B1 three-way runtime parity failed")
        case["representation_sha256"] = hashlib.sha256(text.encode("utf-8")).hexdigest()
        case["representation_characters"] = len(text)
        cases.append(case)
        runtime_checks.append(kind)
    return {
        "parity_reference_schema_version": "x2b-b1-private-parity-reference-1.0.0",
        "artifact_id": B1_ARTIFACT_ID,
        "artifact_version": B1_ARTIFACT_VERSION,
        "reconstruction_protocol_sha256": B1_RECONSTRUCTION_PROTOCOL_SHA256,
        "probability_absolute_tolerance": RUNTIME_PROBABILITY_TOLERANCE,
        "sparse_index_and_float32_value_tolerance": 0.0,
        "threshold_disagreement_allowed": False,
        "cases": cases,
        "three_way_runtime_cases": runtime_checks,
        "contains_raw_url": False,
        "contains_normalized_text": False,
        "private": True,
    }


def _parity_case(
    *,
    kind: str,
    opaque_record_id: str,
    origin: str,
    matrix: csr_matrix,
    estimator: SGDClassifier,
    calibrator: LogisticRegression,
) -> dict[str, Any]:
    base = float(positive_probability(estimator, matrix)[0])
    calibrated = float(
        calibrator.predict_proba(np.asarray([[base]], dtype=np.float64))[0, 1]
    )
    return {
        "case_kind": kind,
        "opaque_record_id": opaque_record_id,
        "origin": origin,
        "sparse_indices": [int(value) for value in matrix.indices],
        "sparse_values": [float(value) for value in matrix.data],
        "expected_uncalibrated_probability": base,
        "expected_calibrated_probability": calibrated,
        "expected_threshold_result": base >= B1_THRESHOLD,
    }


def _verify_native_estimator(estimator: SGDClassifier) -> None:
    values = (
        estimator.coef_,
        estimator.intercept_,
        estimator._average_coef,
        estimator._average_intercept,
        estimator._standard_coef,
        estimator._standard_intercept,
    )
    if any(value.dtype != np.float32 for value in values):
        raise B1ReconstructionError("B1 estimator native dtype changed")
    if estimator.coef_.shape != (1, HASH_DIMENSION):
        raise B1ReconstructionError("B1 estimator dimension changed")
    if not all(np.all(np.isfinite(value)) for value in values):
        raise B1ReconstructionError("B1 estimator parameters are non-finite")


def _verify_protocol_bindings(protocol: Mapping[str, Any]) -> None:
    original = cast(Mapping[str, Any], protocol["original_x2b_identity"])
    score = cast(Mapping[str, Any], protocol["score_semantics"])
    if (
        original["commit"] != "c6e07db53c2345f026b2b6b13a921a8795f5d956"
        or original["protocol_sha256"] != X2B_PROTOCOL_SHA256
        or original["stage_2_sha256"] != X2B_STAGE_2_SHA256
        or float(score["operating_threshold"]) != B1_THRESHOLD
        or score["threshold_input"] != "uncalibrated_probability"
        or score["calibration_input"] != "uncalibrated_probability"
    ):
        raise B1ReconstructionError("B1 reconstruction binding changed")
    if (
        make_b1_estimator().get_params(deep=False)
        != cast(Mapping[str, Any], protocol["estimator"])["parameters"]
    ):
        raise B1ReconstructionError("B1 estimator configuration changed")
    if (
        make_b1_calibrator().get_params(deep=False)
        != cast(Mapping[str, Any], protocol["calibrator"])["parameters"]
    ):
        raise B1ReconstructionError("B1 calibrator configuration changed")


def _verify_x2b_evidence(root: Path) -> None:
    stage_2 = root / "ml/data/processed/x2b-url-source-diverse-1/stage-2.json"
    if _file_sha256(stage_2) != X2B_STAGE_2_SHA256:
        raise B1ReconstructionError("B1 X2B Stage 2 evidence changed")


def _open_read_only_database(path: Path) -> sqlite3.Connection:
    uri = f"file:{path.resolve(strict=True).as_posix()}?mode=ro&immutable=1"
    database = sqlite3.connect(uri, uri=True)
    database.execute("PRAGMA query_only=ON")
    if int(database.execute("PRAGMA query_only").fetchone()[0]) != 1:
        database.close()
        raise B1ReconstructionError("B1 query-only database mode failed")
    return database


def _artifact_file_evidence(
    package: Path, *, include_manifest: bool = True
) -> list[dict[str, Any]]:
    names = sorted(EMPIRICAL_PAYLOAD_FILENAMES)
    if include_manifest:
        names = ["manifest.json", *names]
    return [
        {
            "filename": name,
            "sha256": _file_sha256(package / name),
            "size_bytes": (package / name).stat().st_size,
        }
        for name in names
    ]


def _safe_boundaries() -> dict[str, bool]:
    return {
        "research_only": True,
        "private": True,
        "original_model_binary_retained": False,
        "external_confirmation_claimed": False,
        "product_activation": False,
        "production_approval": False,
        "sealed_test_access": False,
        "phreshphish_test_access": False,
        "raw_urls_persisted": False,
        "row_predictions_logged": False,
    }


def _new_private_directory(root: Path, path: Path) -> Path:
    resolved_root = root.resolve(strict=True)
    candidate = path if path.is_absolute() else resolved_root / path
    if candidate.exists() or candidate.is_symlink():
        raise B1ReconstructionError("B1 private output already exists")
    candidate.parent.mkdir(parents=True, exist_ok=True)
    resolved_parent = candidate.parent.resolve(strict=True)
    try:
        resolved_parent.relative_to(resolved_root)
    except ValueError as error:
        raise B1ReconstructionError(
            "B1 private output leaves the repository"
        ) from error
    candidate.mkdir()
    return candidate.resolve(strict=True)


def _existing_private_directory(root: Path, path: Path) -> Path:
    candidate = path if path.is_absolute() else root / path
    resolved = candidate.resolve(strict=True)
    try:
        resolved.relative_to(root.resolve(strict=True))
    except ValueError as error:
        raise B1ReconstructionError("B1 private input leaves the repository") from error
    if candidate.is_symlink() or not resolved.is_dir():
        raise B1ReconstructionError("B1 private input is invalid")
    return resolved


def _new_private_file(root: Path, path: Path) -> Path:
    candidate = path if path.is_absolute() else root / path
    if candidate.exists() or candidate.is_symlink():
        raise B1ReconstructionError("B1 private output already exists")
    candidate.parent.mkdir(parents=True, exist_ok=True)
    try:
        candidate.parent.resolve(strict=True).relative_to(root.resolve(strict=True))
    except ValueError as error:
        raise B1ReconstructionError(
            "B1 private output leaves the repository"
        ) from error
    return candidate


def _parity_failure() -> None:
    raise B1ReconstructionError("RECONSTRUCTION_PARITY_FAILURE")


def _load_json(path: Path) -> dict[str, Any]:
    if not path.is_file() or path.is_symlink():
        raise B1ReconstructionError("B1 bound JSON evidence is unavailable")
    try:
        value = strict_json_loads(path.read_text(encoding="ascii"))
    except (OSError, UnicodeDecodeError, ValueError) as error:
        raise B1ReconstructionError("B1 bound JSON evidence is invalid") from error
    if not isinstance(value, dict):
        raise B1ReconstructionError("B1 bound JSON evidence is invalid")
    return cast(dict[str, Any], value)


def _write_json(path: Path, value: object) -> None:
    path.write_bytes(canonical_json_bytes(value))


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def float64_hex(value: float) -> str:
    """Exact round-trip diagnostic for a frozen binary64 value."""

    return struct.pack("<d", value).hex()


def remove_private_directory_for_failed_run(path: Path) -> None:
    """Remove only a newly created, ignored run after a failed reconstruction."""

    if path.name not in {"run-a", "run-b"}:
        raise B1ReconstructionError("B1 failed-run cleanup target is invalid")
    if path.exists() and path.is_dir() and not path.is_symlink():
        shutil.rmtree(path)

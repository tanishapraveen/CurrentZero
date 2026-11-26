"""Temporary synthetic empirical artifact builder for runtime tests only."""

from __future__ import annotations

import hashlib
import json
import sys
from array import array
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from security_analyzer_v1.analysis.url.empirical_preprocessing import HASH_DIMENSION
from security_analyzer_v1.modeling.empirical_artifacts import (
    EMPIRICAL_COEFFICIENT_FILENAME,
    EMPIRICAL_PAYLOAD_FILENAMES,
)
from security_analyzer_v1.modeling.json_io import canonical_json_bytes

SYNTHETIC_ARTIFACT_ID = "synthetic-url-runtime-contract"
SYNTHETIC_ARTIFACT_VERSION = "synthetic-url-runtime-contract-2.0.0"
SYNTHETIC_CALIBRATION_VERSION = "synthetic-probability-calibration-2.0.0"


def write_synthetic_empirical_package(root: Path) -> tuple[Path, str]:
    package = root / "synthetic-empirical"
    package.mkdir(parents=True)

    coefficients = array("f", [0.0]) * HASH_DIMENSION
    coefficients[0] = 0.25
    coefficients[17] = -0.5
    coefficients[HASH_DIMENSION - 1] = 0.75
    if sys.byteorder != "little":
        coefficients.byteswap()
    with (package / EMPIRICAL_COEFFICIENT_FILENAME).open("wb") as handle:
        coefficients.tofile(handle)

    write_json(
        package / "model.json",
        {
            "model_schema_version": "empirical-url-logistic-model-2.0.0",
            "artifact_id": SYNTHETIC_ARTIFACT_ID,
            "artifact_version": SYNTHETIC_ARTIFACT_VERSION,
            "model_type": "synthetic_sparse_logistic",
            "coefficient_file": EMPIRICAL_COEFFICIENT_FILENAME,
            "coefficient_count": HASH_DIMENSION,
            "coefficient_dtype": "float32",
            "byte_order": "little",
            "intercept_count": 1,
            "intercept_dtype": "float32",
            "intercept": -0.25,
            "linear_score_semantics": "decision_function",
            "probability_transform": "sigmoid_linear_score",
            "score_semantics": "positive_class_probability",
            "operating_threshold": 0.5,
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
        },
    )
    write_json(
        package / "calibration.json",
        {
            "calibration_schema_version": "empirical-url-calibration-2.0.0",
            "artifact_id": SYNTHETIC_ARTIFACT_ID,
            "artifact_version": SYNTHETIC_ARTIFACT_VERSION,
            "calibration_version": SYNTHETIC_CALIBRATION_VERSION,
            "method": "sklearn-logistic-regression-on-probability-1.0.0",
            "coefficient": 2.0,
            "intercept": -1.0,
            "coefficient_dtype": "float64",
            "intercept_dtype": "float64",
            "calibration_input": "uncalibrated_probability",
            "output_semantics": "calibrated_positive_class_probability",
        },
    )
    limitations = [
        "Synthetic parameters only.",
        "No empirical model performance claim.",
        "Not approved for product classification.",
        "No external confirmation has occurred.",
    ]
    write_json(
        package / "evaluation.json",
        {
            "evaluation_schema_version": "synthetic-runtime-evaluation-2.0.0",
            "artifact_id": SYNTHETIC_ARTIFACT_ID,
            "artifact_version": SYNTHETIC_ARTIFACT_VERSION,
            "synthetic": True,
            "empirical_metrics_present": False,
            "claim": (
                "Runtime contract checks only; no empirical performance or "
                "product claim."
            ),
            "checks": ["loader", "hashing", "inference"],
            "limitations": limitations,
        },
    )
    manifest = {
        "manifest_schema_version": "empirical-url-research-manifest-2.0.0",
        "approval_state": "research_only",
        "artifact_id": SYNTHETIC_ARTIFACT_ID,
        "artifact_version": SYNTHETIC_ARTIFACT_VERSION,
        "artifact_type": "synthetic_empirical_url_logistic",
        "preprocessing_version": "url-text-normalized-1.0.0",
        "feature_representation_version": "url-character-hashing-1.0.0",
        "representation": "domain_preserving_suffix_text",
        "calibration_version": SYNTHETIC_CALIBRATION_VERSION,
        "training_data_version": "synthetic-only-1.0.0",
        "synthetic": True,
        "provenance": {
            "provenance_kind": "synthetic",
            "authored_by": "security-analyzer-project",
            "purpose": "runtime-contract-verification-only",
            "data_source": "locally-authored-synthetic-no-user-data",
            "created_at": datetime(2026, 8, 11, tzinfo=UTC).isoformat(),
        },
        "limitations": limitations,
        "files": [],
    }
    write_json(package / "manifest.json", manifest)
    return package, refresh_manifest(package)


def refresh_manifest(package: Path) -> str:
    manifest_path = package / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="ascii"))
    manifest["files"] = [
        {
            "filename": filename,
            "sha256": file_sha256(package / filename),
            "size_bytes": (package / filename).stat().st_size,
        }
        for filename in sorted(EMPIRICAL_PAYLOAD_FILENAMES)
    ]
    write_json(manifest_path, manifest)
    return file_sha256(manifest_path)


def read_json(path: Path) -> dict[str, Any]:
    value: dict[str, Any] = json.loads(path.read_text(encoding="ascii"))
    return value


def write_json(path: Path, value: object) -> None:
    path.write_bytes(canonical_json_bytes(value))


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

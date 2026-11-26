"""Fail-closed loader for versioned, non-executable empirical URL artifacts."""

from __future__ import annotations

import hashlib
import math
import re
import sys
from array import array
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    ALTERNATE_SIGN,
    CHARACTER_NGRAM_RANGE,
    HASH_DIMENSION,
    HASH_SEED,
    L2_NORMALIZATION,
    URL_CHARACTER_HASHING_VERSION,
    URL_TEXT_NORMALIZATION_VERSION,
)
from security_analyzer_v1.modeling.artifacts import ArtifactValidationError
from security_analyzer_v1.modeling.json_io import strict_json_loads

EMPIRICAL_MANIFEST_SCHEMA_VERSION = "empirical-url-research-manifest-2.0.0"
EMPIRICAL_MODEL_SCHEMA_VERSION = "empirical-url-logistic-model-2.0.0"
EMPIRICAL_CALIBRATION_SCHEMA_VERSION = "empirical-url-calibration-2.0.0"
EMPIRICAL_EVALUATION_SCHEMA_VERSION = "synthetic-runtime-evaluation-2.0.0"
EMPIRICAL_RECONSTRUCTION_EVALUATION_SCHEMA_VERSION = (
    "x2b-b1-reconstruction-evaluation-1.0.0"
)
EMPIRICAL_REPRESENTATION = "domain_preserving_suffix_text"
EMPIRICAL_COEFFICIENT_FILENAME = "coefficients-0000.f32le"
EMPIRICAL_COEFFICIENT_BYTES = HASH_DIMENSION * 4
EMPIRICAL_COEFFICIENT_DTYPES = frozenset({"float32"})
MAX_EMPIRICAL_JSON_BYTES = 256 * 1024
MAX_EMPIRICAL_PACKAGE_BYTES = EMPIRICAL_COEFFICIENT_BYTES + (
    4 * MAX_EMPIRICAL_JSON_BYTES
)
MAX_EMPIRICAL_PARAMETER_MAGNITUDE = 1_000_000.0
EMPIRICAL_PAYLOAD_FILENAMES = frozenset(
    {
        "model.json",
        EMPIRICAL_COEFFICIENT_FILENAME,
        "calibration.json",
        "evaluation.json",
    }
)
EMPIRICAL_PACKAGE_FILENAMES = frozenset({"manifest.json", *EMPIRICAL_PAYLOAD_FILENAMES})
SHA256_PATTERN = re.compile(r"^[a-f0-9]{64}$")

NonBlank = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Sha256Digest = Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{64}$")]
EmpiricalFilename = Literal[
    "model.json",
    "coefficients-0000.f32le",
    "calibration.json",
    "evaluation.json",
]


class EmpiricalArtifactFile(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    filename: EmpiricalFilename
    sha256: Sha256Digest
    size_bytes: int = Field(ge=1, le=EMPIRICAL_COEFFICIENT_BYTES)


class EmpiricalArtifactProvenance(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    provenance_kind: Literal["synthetic", "x2b_b1_reconstruction"]
    authored_by: Literal["security-analyzer-project"]
    purpose: Literal[
        "runtime-contract-verification-only",
        "deterministic-x2b-b1-protocol-reconstruction",
    ]
    data_source: Literal[
        "locally-authored-synthetic-no-user-data",
        "frozen-x2a-private-research-database",
    ]
    created_at: datetime
    reconstruction_protocol_sha256: Sha256Digest | None = None
    source_database_sha256: Sha256Digest | None = None
    source_database_schema_sha256: Sha256Digest | None = None
    original_model_binary_retained: bool | None = None
    reconstruction_identity: (
        Literal[
            "A deterministic reconstruction of the frozen X2B B1 training protocol."
        ]
        | None
    ) = None

    @model_validator(mode="after")
    def validate_provenance_kind(self) -> EmpiricalArtifactProvenance:
        reconstruction_fields = (
            self.reconstruction_protocol_sha256,
            self.source_database_sha256,
            self.source_database_schema_sha256,
            self.original_model_binary_retained,
            self.reconstruction_identity,
        )
        if self.provenance_kind == "synthetic":
            if (
                self.purpose != "runtime-contract-verification-only"
                or self.data_source != "locally-authored-synthetic-no-user-data"
                or any(value is not None for value in reconstruction_fields)
            ):
                raise ValueError("Synthetic empirical provenance is inconsistent")
            return self
        if (
            self.purpose != "deterministic-x2b-b1-protocol-reconstruction"
            or self.data_source != "frozen-x2a-private-research-database"
            or any(value is None for value in reconstruction_fields)
            or self.original_model_binary_retained is not False
        ):
            raise ValueError("Reconstructed empirical provenance is incomplete")
        return self


class EmpiricalArtifactManifest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    manifest_schema_version: Literal["empirical-url-research-manifest-2.0.0"]
    approval_state: Literal["research_only"]
    artifact_id: NonBlank
    artifact_version: NonBlank
    artifact_type: Literal[
        "synthetic_empirical_url_logistic",
        "x2b_b1_deterministic_reconstruction",
    ]
    preprocessing_version: Literal["url-text-normalized-1.0.0"]
    feature_representation_version: Literal["url-character-hashing-1.0.0"]
    representation: Literal["domain_preserving_suffix_text"]
    calibration_version: NonBlank
    training_data_version: NonBlank
    synthetic: bool
    provenance: EmpiricalArtifactProvenance
    limitations: tuple[NonBlank, ...] = Field(min_length=4)
    files: tuple[EmpiricalArtifactFile, ...] = Field(min_length=4, max_length=4)

    @model_validator(mode="after")
    def validate_file_contract(self) -> EmpiricalArtifactManifest:
        names = [item.filename for item in self.files]
        if len(names) != len(set(names)):
            raise ValueError("Empirical artifact file entries must be unique")
        if set(names) != EMPIRICAL_PAYLOAD_FILENAMES:
            raise ValueError("Empirical artifact file list is incompatible")
        coefficient = next(
            item
            for item in self.files
            if item.filename == EMPIRICAL_COEFFICIENT_FILENAME
        )
        if coefficient.size_bytes != EMPIRICAL_COEFFICIENT_BYTES:
            raise ValueError("Empirical coefficient byte count is incompatible")
        if sum(item.size_bytes for item in self.files) > MAX_EMPIRICAL_PACKAGE_BYTES:
            raise ValueError("Empirical artifact package exceeds its byte limit")
        expected_synthetic = self.artifact_type == "synthetic_empirical_url_logistic"
        if self.synthetic is not expected_synthetic:
            raise ValueError("Empirical artifact synthetic identity is inconsistent")
        expected_provenance = "synthetic" if self.synthetic else "x2b_b1_reconstruction"
        if self.provenance.provenance_kind != expected_provenance:
            raise ValueError("Empirical artifact provenance kind is inconsistent")
        if self.synthetic and self.training_data_version != "synthetic-only-1.0.0":
            raise ValueError("Synthetic empirical training-data identity is invalid")
        if (
            not self.synthetic
            and self.training_data_version != "x2a-url-development-1.0.0"
        ):
            raise ValueError("Reconstruction training-data identity is invalid")
        return self


class EmpiricalLogisticModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    model_schema_version: Literal["empirical-url-logistic-model-2.0.0"]
    artifact_id: NonBlank
    artifact_version: NonBlank
    model_type: Literal[
        "synthetic_sparse_logistic",
        "sklearn_sgd_logistic_deterministic_reconstruction",
    ]
    coefficient_file: Literal["coefficients-0000.f32le"]
    coefficient_count: Literal[1_048_576]
    coefficient_dtype: Literal["float32"]
    byte_order: Literal["little"]
    intercept_count: Literal[1]
    intercept_dtype: Literal["float32"]
    intercept: float
    linear_score_semantics: Literal["decision_function"]
    probability_transform: Literal["sigmoid_linear_score"]
    score_semantics: Literal["positive_class_probability"]
    operating_threshold: float = Field(ge=0, le=1)
    threshold_input: Literal["uncalibrated_probability"]
    preprocessing_version: Literal["url-text-normalized-1.0.0"]
    feature_representation_version: Literal["url-character-hashing-1.0.0"]
    representation: Literal["domain_preserving_suffix_text"]
    hash_dimension: Literal[1_048_576]
    character_ngram_minimum: Literal[3]
    character_ngram_maximum: Literal[5]
    hash_seed: Literal[0]
    alternate_sign: Literal[False]
    l2_normalization: Literal[True]

    @model_validator(mode="after")
    def validate_parameters(self) -> EmpiricalLogisticModel:
        if not math.isfinite(self.intercept):
            raise ValueError("Empirical intercept must be finite")
        if abs(self.intercept) > MAX_EMPIRICAL_PARAMETER_MAGNITUDE:
            raise ValueError("Empirical intercept exceeds the safe magnitude")
        return self


class EmpiricalCalibrationArtifact(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    calibration_schema_version: Literal["empirical-url-calibration-2.0.0"]
    artifact_id: NonBlank
    artifact_version: NonBlank
    calibration_version: NonBlank
    method: Literal["sklearn-logistic-regression-on-probability-1.0.0"]
    coefficient: float
    intercept: float
    coefficient_dtype: Literal["float64"]
    intercept_dtype: Literal["float64"]
    calibration_input: Literal["uncalibrated_probability"]
    output_semantics: Literal["calibrated_positive_class_probability"]

    @model_validator(mode="after")
    def validate_parameters(self) -> EmpiricalCalibrationArtifact:
        values = (self.coefficient, self.intercept)
        if not all(math.isfinite(value) for value in values):
            raise ValueError("Empirical calibration parameters must be finite")
        if any(abs(value) > MAX_EMPIRICAL_PARAMETER_MAGNITUDE for value in values):
            raise ValueError("Empirical calibration exceeds the safe magnitude")
        return self


class EmpiricalRuntimeEvaluation(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    evaluation_schema_version: Literal[
        "synthetic-runtime-evaluation-2.0.0",
        "x2b-b1-reconstruction-evaluation-1.0.0",
    ]
    artifact_id: NonBlank
    artifact_version: NonBlank
    synthetic: bool
    empirical_metrics_present: bool
    claim: NonBlank
    checks: tuple[NonBlank, ...] = Field(min_length=1)
    limitations: tuple[NonBlank, ...] = Field(min_length=4)
    reconstruction_protocol_sha256: Sha256Digest | None = None
    x2b_stage_2_sha256: Sha256Digest | None = None
    metric_parity_passed: bool | None = None

    @model_validator(mode="after")
    def validate_evaluation_kind(self) -> EmpiricalRuntimeEvaluation:
        reconstruction_fields = (
            self.reconstruction_protocol_sha256,
            self.x2b_stage_2_sha256,
            self.metric_parity_passed,
        )
        if self.evaluation_schema_version == EMPIRICAL_EVALUATION_SCHEMA_VERSION:
            if (
                not self.synthetic
                or self.empirical_metrics_present
                or self.claim
                != (
                    "Runtime contract checks only; no empirical performance or "
                    "product claim."
                )
                or any(value is not None for value in reconstruction_fields)
            ):
                raise ValueError("Synthetic empirical evaluation is inconsistent")
            return self
        if (
            self.synthetic
            or not self.empirical_metrics_present
            or self.claim
            != "A deterministic reconstruction of the frozen X2B B1 training protocol."
            or any(value is None for value in reconstruction_fields)
            or self.metric_parity_passed is not True
        ):
            raise ValueError("Reconstruction evaluation is incomplete")
        return self


@dataclass(frozen=True, slots=True)
class LoadedEmpiricalArtifact:
    manifest: EmpiricalArtifactManifest
    model: EmpiricalLogisticModel
    calibration: EmpiricalCalibrationArtifact
    evaluation: EmpiricalRuntimeEvaluation
    coefficients: array[float] = field(repr=False)
    manifest_sha256: str


class LocalEmpiricalArtifactRegistry:
    """Load only the frozen research formats without executable code."""

    def __init__(self, *, artifact_root: Path) -> None:
        self._root = _real_directory(artifact_root)

    def load_research(
        self,
        *,
        manifest_relative_path: str,
        expected_manifest_sha256: str,
    ) -> LoadedEmpiricalArtifact:
        if not SHA256_PATTERN.fullmatch(expected_manifest_sha256):
            raise ArtifactValidationError(
                "Expected empirical manifest digest is invalid"
            )
        manifest_path = self._approved_manifest_path(manifest_relative_path)
        manifest_bytes = _bounded_read(manifest_path, MAX_EMPIRICAL_JSON_BYTES)
        actual_digest = hashlib.sha256(manifest_bytes).hexdigest()
        if actual_digest != expected_manifest_sha256:
            raise ArtifactValidationError("Empirical manifest integrity check failed")
        manifest = _parse_json_model(
            manifest_bytes,
            EmpiricalArtifactManifest,
            "manifest",
        )
        package_directory = manifest_path.parent
        entries = tuple(package_directory.iterdir())
        if {entry.name for entry in entries} != EMPIRICAL_PACKAGE_FILENAMES:
            raise ArtifactValidationError(
                "Empirical package contains unexpected entries"
            )
        if any(entry.is_symlink() or not entry.is_file() for entry in entries):
            raise ArtifactValidationError(
                "Empirical package entries must be regular files"
            )

        payloads: dict[str, bytes] = {}
        for item in manifest.files:
            path = _bounded_package_file(
                package_directory / item.filename,
                root=self._root,
                max_bytes=item.size_bytes,
            )
            if path.stat().st_size != item.size_bytes:
                raise ArtifactValidationError(
                    "Empirical artifact file size check failed"
                )
            payload = _bounded_read(path, item.size_bytes)
            if len(payload) != item.size_bytes:
                raise ArtifactValidationError(
                    "Empirical artifact file size check failed"
                )
            if hashlib.sha256(payload).hexdigest() != item.sha256:
                raise ArtifactValidationError(
                    "Empirical artifact integrity check failed"
                )
            payloads[item.filename] = payload

        model = _parse_json_model(
            payloads["model.json"],
            EmpiricalLogisticModel,
            "model",
        )
        calibration = _parse_json_model(
            payloads["calibration.json"],
            EmpiricalCalibrationArtifact,
            "calibration",
        )
        evaluation = _parse_json_model(
            payloads["evaluation.json"],
            EmpiricalRuntimeEvaluation,
            "evaluation",
        )
        coefficients = _load_coefficients(
            payloads[EMPIRICAL_COEFFICIENT_FILENAME], model.coefficient_dtype
        )
        _validate_compatibility(manifest, model, calibration, evaluation)
        return LoadedEmpiricalArtifact(
            manifest=manifest,
            model=model,
            calibration=calibration,
            evaluation=evaluation,
            coefficients=coefficients,
            manifest_sha256=actual_digest,
        )

    def _approved_manifest_path(self, relative: str) -> Path:
        candidate = Path(relative)
        if (
            candidate.is_absolute()
            or bool(candidate.anchor)
            or ".." in candidate.parts
            or candidate.name != "manifest.json"
        ):
            raise ArtifactValidationError("Empirical artifact path is forbidden")
        path = self._root / candidate
        _reject_symlink_components(self._root, candidate)
        return _bounded_package_file(
            path,
            root=self._root,
            max_bytes=MAX_EMPIRICAL_JSON_BYTES,
        )


def _parse_json_model[ModelT: BaseModel](
    payload: bytes,
    model_type: type[ModelT],
    label: str,
) -> ModelT:
    try:
        value = strict_json_loads(payload.decode("ascii"))
        return model_type.model_validate(value)
    except (UnicodeDecodeError, ValueError) as error:
        raise ArtifactValidationError(
            f"Empirical artifact {label} metadata is invalid"
        ) from error


def _validate_compatibility(
    manifest: EmpiricalArtifactManifest,
    model: EmpiricalLogisticModel,
    calibration: EmpiricalCalibrationArtifact,
    evaluation: EmpiricalRuntimeEvaluation,
) -> None:
    identities = {
        (manifest.artifact_id, manifest.artifact_version),
        (model.artifact_id, model.artifact_version),
        (calibration.artifact_id, calibration.artifact_version),
        (evaluation.artifact_id, evaluation.artifact_version),
    }
    if len(identities) != 1:
        raise ArtifactValidationError("Empirical artifact identity differs by file")
    if model.preprocessing_version != manifest.preprocessing_version:
        raise ArtifactValidationError("Empirical preprocessing version differs")
    if model.feature_representation_version != manifest.feature_representation_version:
        raise ArtifactValidationError("Empirical feature representation differs")
    if model.representation != manifest.representation:
        raise ArtifactValidationError("Empirical text representation differs")
    if calibration.calibration_version != manifest.calibration_version:
        raise ArtifactValidationError("Empirical calibration version differs")
    if evaluation.synthetic is not manifest.synthetic:
        raise ArtifactValidationError("Empirical evaluation identity differs")
    if manifest.synthetic != (model.model_type == "synthetic_sparse_logistic"):
        raise ArtifactValidationError("Empirical model identity differs")
    if manifest.preprocessing_version != URL_TEXT_NORMALIZATION_VERSION:
        raise ArtifactValidationError("Empirical preprocessing is incompatible")
    if manifest.feature_representation_version != URL_CHARACTER_HASHING_VERSION:
        raise ArtifactValidationError("Empirical hashing is incompatible")
    if model.hash_dimension != HASH_DIMENSION:
        raise ArtifactValidationError("Empirical hash dimension is incompatible")
    if (
        (model.character_ngram_minimum, model.character_ngram_maximum)
        != CHARACTER_NGRAM_RANGE
        or model.hash_seed != HASH_SEED
        or model.alternate_sign != ALTERNATE_SIGN
        or model.l2_normalization != L2_NORMALIZATION
    ):
        raise ArtifactValidationError("Empirical hashing parameters are incompatible")


def _load_coefficients(payload: bytes, dtype: str = "float32") -> array[float]:
    if dtype not in EMPIRICAL_COEFFICIENT_DTYPES:
        raise ArtifactValidationError("Empirical coefficient dtype is unsupported")
    coefficients = array("f")
    try:
        coefficients.frombytes(payload)
    except (BufferError, ValueError) as error:
        raise ArtifactValidationError(
            "Empirical coefficients cannot be loaded"
        ) from error
    if sys.byteorder != "little":
        coefficients.byteswap()
    if len(coefficients) != HASH_DIMENSION:
        raise ArtifactValidationError("Empirical coefficient dimension is incompatible")
    try:
        coefficient_sum = math.fsum(coefficients)
    except (OverflowError, ValueError):
        coefficient_sum = math.nan
    if (
        not math.isfinite(coefficient_sum)
        or min(coefficients) < -MAX_EMPIRICAL_PARAMETER_MAGNITUDE
        or max(coefficients) > MAX_EMPIRICAL_PARAMETER_MAGNITUDE
    ):
        raise ArtifactValidationError("Empirical coefficients are outside safe bounds")
    return coefficients


def _real_directory(path: Path) -> Path:
    if path.is_symlink():
        raise ArtifactValidationError("Empirical artifact root links are forbidden")
    try:
        resolved = path.resolve(strict=True)
    except OSError as error:
        raise ArtifactValidationError(
            "Empirical artifact root is unavailable"
        ) from error
    if not resolved.is_dir():
        raise ArtifactValidationError("Empirical artifact root must be a directory")
    return resolved


def _reject_symlink_components(root: Path, relative: Path) -> None:
    current = root
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            raise ArtifactValidationError("Empirical artifact links are forbidden")


def _bounded_package_file(path: Path, *, root: Path, max_bytes: int) -> Path:
    if path.is_symlink():
        raise ArtifactValidationError("Empirical artifact links are forbidden")
    try:
        resolved = path.resolve(strict=True)
        resolved.relative_to(root)
    except (OSError, ValueError) as error:
        raise ArtifactValidationError(
            "Empirical artifact file leaves its root"
        ) from error
    if not resolved.is_file():
        raise ArtifactValidationError("Empirical artifact entry must be a file")
    if resolved.stat().st_size > max_bytes:
        raise ArtifactValidationError("Empirical artifact file exceeds its byte limit")
    return resolved


def _bounded_read(path: Path, max_bytes: int) -> bytes:
    if path.stat().st_size > max_bytes:
        raise ArtifactValidationError("Empirical artifact metadata is too large")
    payload = path.read_bytes()
    if len(payload) > max_bytes:
        raise ArtifactValidationError("Empirical artifact metadata is too large")
    return payload

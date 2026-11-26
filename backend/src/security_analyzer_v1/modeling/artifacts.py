"""Strict transparent-model artifact schemas and fail-closed local registry."""

import hashlib
import math
import re
from datetime import datetime
from enum import StrEnum
from pathlib import Path
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)

from security_analyzer_v1.analysis.url.features import FEATURE_SCHEMA_VERSION
from security_analyzer_v1.analysis.url.vector import (
    URL_FEATURE_CONTRACT,
    URL_FEATURE_NAMES,
    FeatureLogicalType,
)
from security_analyzer_v1.modeling.json_io import strict_json_loads

MAX_MANIFEST_BYTES = 256 * 1024
MAX_ARTIFACT_FILE_BYTES = 5 * 1024 * 1024
MAX_ARTIFACT_PACKAGE_BYTES = 10 * 1024 * 1024
MAX_PARAMETER_MAGNITUDE = 1_000_000.0
EXPECTED_ARTIFACT_FILES = frozenset(
    {"model.json", "calibration.json", "evaluation.json"}
)
SHA256_PATTERN = re.compile(r"^[a-f0-9]{64}$")

NonBlank = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
SafeFilename = Annotated[
    str,
    StringConstraints(pattern=r"^[a-z][a-z0-9_-]{0,63}\.json$"),
]
Sha256Digest = Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{64}$")]


class ArtifactValidationError(RuntimeError):
    """Publicly safe artifact validation failure."""


class ProductionArtifactError(ArtifactValidationError):
    """Production cannot trust the requested artifact."""


class ArtifactApprovalState(StrEnum):
    RESEARCH_ONLY = "research_only"
    APPROVED_FOR_PRODUCTION = "approved_for_production"


class ArtifactFile(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    filename: SafeFilename
    sha256: Sha256Digest
    size_bytes: int = Field(ge=1, le=MAX_ARTIFACT_FILE_BYTES)


class ArtifactDependency(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    name: NonBlank
    version: NonBlank
    license: NonBlank


class ArtifactProvenance(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    dataset_name: NonBlank
    dataset_owner: NonBlank
    dataset_license: NonBlank
    permitted_use: tuple[NonBlank, ...] = Field(min_length=1)
    synthetic: bool


class ArtifactManifest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    manifest_schema_version: Literal["transparent-model-manifest-1.0.0"]
    approval_state: ArtifactApprovalState
    model_version: NonBlank
    model_type: Literal["transparent_logistic_json"]
    feature_schema_version: NonBlank
    feature_names: tuple[NonBlank, ...]
    feature_logical_types: tuple[FeatureLogicalType, ...]
    preprocessing_version: NonBlank
    training_data_version: NonBlank
    split_version: NonBlank
    split_digest: Sha256Digest
    calibration_version: NonBlank
    threshold_method: NonBlank
    caution_minimum: float = Field(gt=0, lt=1)
    high_risk_minimum: float = Field(gt=0, lt=1)
    experiment_timestamp: datetime
    dependencies: tuple[ArtifactDependency, ...] = Field(min_length=1)
    provenance: ArtifactProvenance
    evaluation_schema_version: NonBlank
    limitations: tuple[NonBlank, ...] = Field(min_length=1)
    files: tuple[ArtifactFile, ...] = Field(min_length=3, max_length=3)

    @model_validator(mode="after")
    def validate_compatibility_metadata(self) -> "ArtifactManifest":
        if self.feature_schema_version != FEATURE_SCHEMA_VERSION:
            raise ValueError("Artifact feature schema version is incompatible")
        if self.feature_names != URL_FEATURE_NAMES:
            raise ValueError("Artifact feature names or order are incompatible")
        expected_types = tuple(item.logical_type for item in URL_FEATURE_CONTRACT)
        if self.feature_logical_types != expected_types:
            raise ValueError("Artifact feature logical types are incompatible")
        if self.high_risk_minimum <= self.caution_minimum:
            raise ValueError("Artifact thresholds are not increasing")
        filenames = [item.filename for item in self.files]
        if len(filenames) != len(set(filenames)):
            raise ValueError("Artifact file entries must be unique")
        if set(filenames) != EXPECTED_ARTIFACT_FILES:
            raise ValueError("Artifact file list is incomplete or unexpected")
        if self.provenance.synthetic and (
            self.approval_state is ArtifactApprovalState.APPROVED_FOR_PRODUCTION
        ):
            raise ValueError("A synthetic-data artifact cannot be production approved")
        return self


class TransparentLogisticModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    model_schema_version: Literal["transparent-logistic-model-1.0.0"]
    model_type: Literal["transparent_logistic_json"]
    model_version: NonBlank
    feature_schema_version: NonBlank
    feature_names: tuple[NonBlank, ...]
    preprocessing_version: Literal["standard-scaler-1.0.0"]
    means: tuple[float, ...]
    scales: tuple[float, ...]
    coefficients: tuple[float, ...]
    intercept: float

    @model_validator(mode="after")
    def validate_numeric_contract(self) -> "TransparentLogisticModel":
        if self.feature_schema_version != FEATURE_SCHEMA_VERSION:
            raise ValueError("Model feature schema is incompatible")
        if self.feature_names != URL_FEATURE_NAMES:
            raise ValueError("Model feature order is incompatible")
        expected = len(URL_FEATURE_NAMES)
        if any(
            len(values) != expected
            for values in (self.means, self.scales, self.coefficients)
        ):
            raise ValueError("Model vector dimension is incompatible")
        all_values = (*self.means, *self.scales, *self.coefficients, self.intercept)
        if not all(math.isfinite(value) for value in all_values):
            raise ValueError("Model parameters must be finite")
        if any(abs(value) > MAX_PARAMETER_MAGNITUDE for value in all_values):
            raise ValueError("Model parameter magnitude exceeds the safe limit")
        if any(value <= 0 for value in self.scales):
            raise ValueError("Model scales must be positive")
        return self


class SigmoidCalibrationArtifact(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    calibration_schema_version: Literal["sigmoid-calibration-1.0.0"]
    calibration_version: NonBlank
    method: Literal["platt-logit-1.0.0"]
    coefficient: float
    intercept: float
    input_clip_epsilon: float = Field(ge=1e-12, le=0.01)
    minimum_samples_per_class: int = Field(ge=4)

    @model_validator(mode="after")
    def validate_parameters(self) -> "SigmoidCalibrationArtifact":
        values = (self.coefficient, self.intercept)
        if not all(math.isfinite(value) for value in values):
            raise ValueError("Calibration parameters must be finite")
        if any(abs(value) > MAX_PARAMETER_MAGNITUDE for value in values):
            raise ValueError("Calibration parameter magnitude exceeds the safe limit")
        return self


class EvaluationMetricSummary(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    precision: float = Field(ge=0, le=1)
    recall: float = Field(ge=0, le=1)
    f1: float = Field(ge=0, le=1)
    false_positive_rate: float = Field(ge=0, le=1)
    false_negative_rate: float = Field(ge=0, le=1)
    brier_score: float = Field(ge=0, le=1)
    expected_calibration_error: float = Field(ge=0, le=1)


class SyntheticEvaluationArtifact(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    evaluation_schema_version: Literal["synthetic-evaluation-artifact-1.0.0"]
    disclaimer: NonBlank
    experiment_id: NonBlank
    final_test_consumed: Literal[True]
    final_test_split_digest: Sha256Digest
    metrics: EvaluationMetricSummary
    limitations: tuple[NonBlank, ...] = Field(min_length=1)

    @field_validator("disclaimer")
    @classmethod
    def require_non_empirical_disclaimer(cls, value: str) -> str:
        required = (
            "Synthetic pipeline verification metrics; not empirical product "
            "performance; not suitable for model selection claims; not suitable "
            "for production approval."
        )
        if value != required:
            raise ValueError("Synthetic evaluation disclaimer is incompatible")
        return value


class LoadedArtifactPackage(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True, frozen=True)

    manifest: ArtifactManifest
    model: TransparentLogisticModel
    calibration: SigmoidCalibrationArtifact
    evaluation: SyntheticEvaluationArtifact
    manifest_sha256: str


class LocalArtifactRegistry:
    """Load immutable local artifacts without importing artifact-provided code."""

    def __init__(self, *, artifact_root: Path) -> None:
        self._root = _real_directory(artifact_root)

    def load_research(
        self,
        *,
        manifest_relative_path: str,
        expected_manifest_sha256: str,
    ) -> LoadedArtifactPackage:
        if not SHA256_PATTERN.fullmatch(expected_manifest_sha256):
            raise ArtifactValidationError("Expected manifest digest is invalid")
        manifest_path = self._approved_relative_file(
            manifest_relative_path,
            max_bytes=MAX_MANIFEST_BYTES,
        )
        manifest_bytes = manifest_path.read_bytes()
        actual_manifest_digest = hashlib.sha256(manifest_bytes).hexdigest()
        if actual_manifest_digest != expected_manifest_sha256:
            raise ArtifactValidationError("Manifest integrity verification failed")
        manifest = _parse_model(manifest_bytes, ArtifactManifest, "manifest")
        package_directory = manifest_path.parent
        expected_names = {"manifest.json", *EXPECTED_ARTIFACT_FILES}
        actual_names = {entry.name for entry in package_directory.iterdir()}
        if actual_names != expected_names:
            raise ArtifactValidationError("Artifact package contains unexpected files")
        if sum(item.size_bytes for item in manifest.files) > MAX_ARTIFACT_PACKAGE_BYTES:
            raise ArtifactValidationError(
                "Artifact package exceeds the total byte limit"
            )

        payloads: dict[str, bytes] = {}
        for entry in manifest.files:
            path = self._package_file(package_directory, entry)
            payload = path.read_bytes()
            if len(payload) != entry.size_bytes:
                raise ArtifactValidationError("Artifact file size verification failed")
            if hashlib.sha256(payload).hexdigest() != entry.sha256:
                raise ArtifactValidationError(
                    "Artifact file integrity verification failed"
                )
            payloads[entry.filename] = payload

        model = _parse_model(
            payloads["model.json"],
            TransparentLogisticModel,
            "model",
        )
        calibration = _parse_model(
            payloads["calibration.json"],
            SigmoidCalibrationArtifact,
            "calibration",
        )
        evaluation = _parse_model(
            payloads["evaluation.json"],
            SyntheticEvaluationArtifact,
            "evaluation",
        )
        _validate_cross_file_compatibility(manifest, model, calibration, evaluation)
        return LoadedArtifactPackage(
            manifest=manifest,
            model=model,
            calibration=calibration,
            evaluation=evaluation,
            manifest_sha256=actual_manifest_digest,
        )

    def load_for_production(
        self,
        *,
        manifest_relative_path: str,
        expected_manifest_sha256: str,
    ) -> LoadedArtifactPackage:
        package = self.load_research(
            manifest_relative_path=manifest_relative_path,
            expected_manifest_sha256=expected_manifest_sha256,
        )
        if package.manifest.approval_state is not (
            ArtifactApprovalState.APPROVED_FOR_PRODUCTION
        ):
            raise ProductionArtifactError("Artifact is not approved for production")
        raise ProductionArtifactError(
            "Sprint 6 has no reviewed human-approval verifier; production remains "
            "blocked"
        )

    def _approved_relative_file(self, relative: str, *, max_bytes: int) -> Path:
        candidate = Path(relative)
        if candidate.is_absolute() or ".." in candidate.parts:
            raise ArtifactValidationError("Artifact path traversal is forbidden")
        path = self._root / candidate
        return _bounded_real_file(path, root=self._root, max_bytes=max_bytes)

    def _package_file(self, directory: Path, entry: ArtifactFile) -> Path:
        return _bounded_real_file(
            directory / entry.filename,
            root=self._root,
            max_bytes=MAX_ARTIFACT_FILE_BYTES,
        )


def _parse_model[ModelT: BaseModel](
    data: bytes,
    model_type: type[ModelT],
    label: str,
) -> ModelT:
    try:
        value = strict_json_loads(data.decode("ascii"))
        return model_type.model_validate(value)
    except (UnicodeDecodeError, ValueError) as error:
        raise ArtifactValidationError(
            f"Artifact {label} metadata is invalid"
        ) from error


def _validate_cross_file_compatibility(
    manifest: ArtifactManifest,
    model: TransparentLogisticModel,
    calibration: SigmoidCalibrationArtifact,
    evaluation: SyntheticEvaluationArtifact,
) -> None:
    if model.model_version != manifest.model_version:
        raise ArtifactValidationError("Model version differs from manifest")
    if model.preprocessing_version != manifest.preprocessing_version:
        raise ArtifactValidationError("Preprocessing version differs from manifest")
    if calibration.calibration_version != manifest.calibration_version:
        raise ArtifactValidationError("Calibration version differs from manifest")
    if evaluation.evaluation_schema_version != manifest.evaluation_schema_version:
        raise ArtifactValidationError("Evaluation version differs from manifest")
    if evaluation.final_test_split_digest != manifest.split_digest:
        raise ArtifactValidationError("Evaluation split differs from manifest")


def _real_directory(path: Path) -> Path:
    if path.is_symlink():
        raise ArtifactValidationError("Artifact root symlinks are forbidden")
    try:
        resolved = path.resolve(strict=True)
    except OSError as error:
        raise ArtifactValidationError("Artifact root is unavailable") from error
    if not resolved.is_dir():
        raise ArtifactValidationError("Artifact root must be a directory")
    return resolved


def _bounded_real_file(path: Path, *, root: Path, max_bytes: int) -> Path:
    if path.is_symlink():
        raise ArtifactValidationError("Artifact symlinks are forbidden")
    try:
        resolved = path.resolve(strict=True)
        resolved.relative_to(root)
    except (OSError, ValueError) as error:
        raise ArtifactValidationError(
            "Artifact file leaves the approved root"
        ) from error
    if not resolved.is_file():
        raise ArtifactValidationError("Artifact entry must be a file")
    if resolved.stat().st_size > max_bytes:
        raise ArtifactValidationError("Artifact file exceeds its byte limit")
    return resolved

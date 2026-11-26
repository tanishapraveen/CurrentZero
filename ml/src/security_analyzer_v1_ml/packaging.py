"""Reproducible research-only transparent artifact packaging."""

import hashlib
import importlib.metadata
import math
from dataclasses import dataclass
from pathlib import Path

from security_analyzer_v1.analysis.url.features import FEATURE_SCHEMA_VERSION
from security_analyzer_v1.analysis.url.vector import (
    URL_FEATURE_CONTRACT,
    URL_FEATURE_NAMES,
)
from security_analyzer_v1.modeling.artifacts import (
    ArtifactApprovalState,
    ArtifactDependency,
    ArtifactFile,
    ArtifactManifest,
    ArtifactProvenance,
    EvaluationMetricSummary,
    SigmoidCalibrationArtifact,
    SyntheticEvaluationArtifact,
    TransparentLogisticModel,
)
from security_analyzer_v1.modeling.json_io import canonical_json_bytes
from sklearn.linear_model import LogisticRegression

from security_analyzer_v1_ml.calibration import FittedSigmoidCalibrator
from security_analyzer_v1_ml.config import ExperimentConfig
from security_analyzer_v1_ml.data import IngestedDataset
from security_analyzer_v1_ml.evaluation import SyntheticEvaluationReport
from security_analyzer_v1_ml.splits import SplitManifest
from security_analyzer_v1_ml.training import FittedCandidate

MODEL_VERSION = "research-synthetic-logistic-1.0.0"
CALIBRATION_VERSION = "research-synthetic-sigmoid-1.0.0"


class ArtifactPackagingError(RuntimeError):
    """Raised when a research artifact cannot be packaged safely."""


@dataclass(frozen=True, slots=True)
class PackageBuildResult:
    package_directory: Path
    manifest_sha256: str
    file_sha256: dict[str, str]


def build_research_artifact(
    *,
    output_directory: Path,
    candidate: FittedCandidate,
    calibrator: FittedSigmoidCalibrator,
    evaluation: SyntheticEvaluationReport,
    dataset: IngestedDataset,
    split: SplitManifest,
    config: ExperimentConfig,
) -> PackageBuildResult:
    if output_directory.is_symlink():
        raise ArtifactPackagingError("Artifact output symlinks are forbidden")
    if output_directory.exists():
        raise ArtifactPackagingError("Artifact output must not already exist")
    if candidate.kind != "transparent_logistic":
        raise ArtifactPackagingError(
            "The initial safe JSON format supports only transparent logistic models"
        )
    if (
        not isinstance(candidate.estimator, LogisticRegression)
        or candidate.scaler is None
    ):
        raise ArtifactPackagingError("Selected logistic candidate is incomplete")
    if evaluation.final_test_split_digest != split.split_digest:
        raise ArtifactPackagingError("Evaluation and split digests differ")
    if set(calibrator.calibration_record_ids) != {
        assignment.record_id
        for assignment in split.assignments
        if assignment.split.value == "calibration"
    }:
        raise ArtifactPackagingError("Calibration record identities differ from split")

    model = _model_artifact(candidate)
    calibration = SigmoidCalibrationArtifact(
        calibration_schema_version="sigmoid-calibration-1.0.0",
        calibration_version=CALIBRATION_VERSION,
        method=calibrator.method,
        coefficient=calibrator.coefficient,
        intercept=calibrator.intercept,
        input_clip_epsilon=calibrator.input_clip_epsilon,
        minimum_samples_per_class=calibrator.minimum_samples_per_class,
    )
    evaluation_artifact = SyntheticEvaluationArtifact(
        evaluation_schema_version="synthetic-evaluation-artifact-1.0.0",
        disclaimer=evaluation.disclaimer,
        experiment_id=evaluation.experiment_id,
        final_test_consumed=True,
        final_test_split_digest=evaluation.final_test_split_digest,
        metrics=EvaluationMetricSummary(
            precision=evaluation.metrics.precision,
            recall=evaluation.metrics.recall,
            f1=evaluation.metrics.f1,
            false_positive_rate=evaluation.metrics.false_positive_rate,
            false_negative_rate=evaluation.metrics.false_negative_rate,
            brier_score=evaluation.calibration.brier_score,
            expected_calibration_error=(
                evaluation.calibration.expected_calibration_error
            ),
        ),
        limitations=tuple(item.explanation for item in evaluation.limitations),
    )
    payload_models = {
        "model.json": model,
        "calibration.json": calibration,
        "evaluation.json": evaluation_artifact,
    }
    payloads = {
        name: canonical_json_bytes(value.model_dump(mode="json"))
        for name, value in payload_models.items()
    }
    entries = tuple(
        ArtifactFile(
            filename=name,
            sha256=hashlib.sha256(payload).hexdigest(),
            size_bytes=len(payload),
        )
        for name, payload in sorted(payloads.items())
    )
    manifest = ArtifactManifest(
        manifest_schema_version="transparent-model-manifest-1.0.0",
        approval_state=ArtifactApprovalState.RESEARCH_ONLY,
        model_version=MODEL_VERSION,
        model_type="transparent_logistic_json",
        feature_schema_version=FEATURE_SCHEMA_VERSION,
        feature_names=URL_FEATURE_NAMES,
        feature_logical_types=tuple(item.logical_type for item in URL_FEATURE_CONTRACT),
        preprocessing_version=candidate.preprocessing_version,
        training_data_version=dataset.manifest.dataset_version,
        split_version=split.split_version,
        split_digest=split.split_digest,
        calibration_version=CALIBRATION_VERSION,
        threshold_method=config.thresholds.method,
        caution_minimum=config.thresholds.caution_minimum,
        high_risk_minimum=config.thresholds.high_risk_minimum,
        experiment_timestamp=config.experiment_timestamp,
        dependencies=_dependency_inventory(),
        provenance=ArtifactProvenance(
            dataset_name=dataset.manifest.dataset_name,
            dataset_owner=dataset.manifest.owner,
            dataset_license=dataset.manifest.license,
            permitted_use=tuple(dataset.manifest.permitted_use),
            synthetic=True,
        ),
        evaluation_schema_version=evaluation_artifact.evaluation_schema_version,
        limitations=evaluation_artifact.limitations,
        files=entries,
    )
    manifest_payload = canonical_json_bytes(manifest.model_dump(mode="json"))
    output_directory.mkdir(parents=True, exist_ok=False)
    for name, payload in payloads.items():
        (output_directory / name).write_bytes(payload)
    (output_directory / "manifest.json").write_bytes(manifest_payload)
    return PackageBuildResult(
        package_directory=output_directory.resolve(),
        manifest_sha256=hashlib.sha256(manifest_payload).hexdigest(),
        file_sha256={entry.filename: entry.sha256 for entry in entries},
    )


def _model_artifact(candidate: FittedCandidate) -> TransparentLogisticModel:
    estimator = candidate.estimator
    scaler = candidate.scaler
    if not isinstance(estimator, LogisticRegression) or scaler is None:
        raise ArtifactPackagingError("Candidate is not a fitted logistic model")
    if estimator.coef_.shape != (1, len(URL_FEATURE_NAMES)):
        raise ArtifactPackagingError("Logistic coefficient shape is incompatible")
    if estimator.intercept_.shape != (1,):
        raise ArtifactPackagingError("Logistic intercept shape is incompatible")
    values = (
        *scaler.mean_.tolist(),
        *scaler.scale_.tolist(),
        *estimator.coef_[0].tolist(),
        float(estimator.intercept_[0]),
    )
    if not all(math.isfinite(float(value)) for value in values):
        raise ArtifactPackagingError("Fitted model contains non-finite parameters")
    return TransparentLogisticModel(
        model_schema_version="transparent-logistic-model-1.0.0",
        model_type="transparent_logistic_json",
        model_version=MODEL_VERSION,
        feature_schema_version=FEATURE_SCHEMA_VERSION,
        feature_names=URL_FEATURE_NAMES,
        preprocessing_version="standard-scaler-1.0.0",
        means=tuple(float(value) for value in scaler.mean_),
        scales=tuple(float(value) for value in scaler.scale_),
        coefficients=tuple(float(value) for value in estimator.coef_[0]),
        intercept=float(estimator.intercept_[0]),
    )


def _dependency_inventory() -> tuple[ArtifactDependency, ...]:
    licenses = {
        "joblib": "BSD-3-Clause",
        "narwhals": "MIT",
        "numpy": "BSD-3-Clause with bundled third-party notices",
        "scikit-learn": "BSD-3-Clause",
        "scipy": "BSD-3-Clause with bundled third-party notices",
        "threadpoolctl": "BSD-3-Clause",
    }
    return tuple(
        ArtifactDependency(
            name=name,
            version=importlib.metadata.version(name),
            license=license_name,
        )
        for name, license_name in sorted(licenses.items())
    )

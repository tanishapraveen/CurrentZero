"""Construct tiny inert transparent artifacts for runtime security tests."""

import hashlib
from datetime import UTC, datetime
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

DISCLAIMER = (
    "Synthetic pipeline verification metrics; not empirical product performance; "
    "not suitable for model selection claims; not suitable for production approval."
)


def write_test_artifact(root: Path) -> tuple[Path, str]:
    package = root / "artifact"
    package.mkdir(parents=True)
    model = TransparentLogisticModel(
        model_schema_version="transparent-logistic-model-1.0.0",
        model_type="transparent_logistic_json",
        model_version="research-test-logistic-1.0.0",
        feature_schema_version=FEATURE_SCHEMA_VERSION,
        feature_names=URL_FEATURE_NAMES,
        preprocessing_version="standard-scaler-1.0.0",
        means=tuple(0.0 for _ in URL_FEATURE_NAMES),
        scales=tuple(1.0 for _ in URL_FEATURE_NAMES),
        coefficients=tuple(0.01 for _ in URL_FEATURE_NAMES),
        intercept=-1.0,
    )
    calibration = SigmoidCalibrationArtifact(
        calibration_schema_version="sigmoid-calibration-1.0.0",
        calibration_version="research-test-sigmoid-1.0.0",
        method="platt-logit-1.0.0",
        coefficient=1.0,
        intercept=0.0,
        input_clip_epsilon=1e-9,
        minimum_samples_per_class=4,
    )
    evaluation = SyntheticEvaluationArtifact(
        evaluation_schema_version="synthetic-evaluation-artifact-1.0.0",
        disclaimer=DISCLAIMER,
        experiment_id="research-test-experiment",
        final_test_consumed=True,
        final_test_split_digest="a" * 64,
        metrics=EvaluationMetricSummary(
            precision=0.5,
            recall=0.5,
            f1=0.5,
            false_positive_rate=0.5,
            false_negative_rate=0.5,
            brier_score=0.25,
            expected_calibration_error=0.25,
        ),
        limitations=("Synthetic runtime test only.",),
    )
    payloads = {
        "model.json": canonical_json_bytes(model.model_dump(mode="json")),
        "calibration.json": canonical_json_bytes(calibration.model_dump(mode="json")),
        "evaluation.json": canonical_json_bytes(evaluation.model_dump(mode="json")),
    }
    files = tuple(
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
        model_version=model.model_version,
        model_type=model.model_type,
        feature_schema_version=FEATURE_SCHEMA_VERSION,
        feature_names=URL_FEATURE_NAMES,
        feature_logical_types=tuple(item.logical_type for item in URL_FEATURE_CONTRACT),
        preprocessing_version=model.preprocessing_version,
        training_data_version="synthetic-runtime-test-1.0.0",
        split_version="test-split-1.0.0",
        split_digest=evaluation.final_test_split_digest,
        calibration_version=calibration.calibration_version,
        threshold_method="fixed-synthetic-research-policy-1.0.0",
        caution_minimum=0.35,
        high_risk_minimum=0.70,
        experiment_timestamp=datetime(2026, 7, 29, tzinfo=UTC),
        dependencies=(
            ArtifactDependency(
                name="python",
                version="3.12",
                license="PSF-2.0",
            ),
        ),
        provenance=ArtifactProvenance(
            dataset_name="Inert runtime fixture",
            dataset_owner="Project author",
            dataset_license="Project-authored test fixture",
            permitted_use=("Runtime security tests",),
            synthetic=True,
        ),
        evaluation_schema_version=evaluation.evaluation_schema_version,
        limitations=evaluation.limitations,
        files=files,
    )
    for name, payload in payloads.items():
        (package / name).write_bytes(payload)
    return rewrite_manifest(package, manifest.model_dump(mode="json"))


def rewrite_manifest(package: Path, value: object) -> tuple[Path, str]:
    payload = canonical_json_bytes(value)
    path = package / "manifest.json"
    path.write_bytes(payload)
    return path, hashlib.sha256(payload).hexdigest()


def rewrite_referenced_file(
    package: Path,
    manifest_value: dict[str, object],
    filename: str,
    payload: bytes,
) -> str:
    (package / filename).write_bytes(payload)
    entries = manifest_value["files"]
    assert isinstance(entries, list)
    for entry in entries:
        assert isinstance(entry, dict)
        if entry["filename"] == filename:
            entry["sha256"] = hashlib.sha256(payload).hexdigest()
            entry["size_bytes"] = len(payload)
    _, digest = rewrite_manifest(package, manifest_value)
    return digest

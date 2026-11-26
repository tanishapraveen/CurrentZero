"""One-command, configuration-driven synthetic pipeline verification."""

import argparse
import hashlib
import importlib.metadata
import os
import platform
from datetime import UTC
from pathlib import Path

from pydantic import BaseModel, ConfigDict
from security_analyzer_v1.modeling.json_io import canonical_json_bytes

from security_analyzer_v1_ml.config import ExperimentConfig, load_experiment_config


class PipelineRunError(RuntimeError):
    """Raised when a configured pipeline run cannot proceed safely."""


class ReproducibilityEnvironment(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    environment_schema_version: str = "reproducibility-environment-1.0.0"
    python_version: str
    platform: str
    python_seed: int
    numpy_seed: int
    sklearn_seed: int
    split_seed: int
    thread_count: int
    solver: str
    source_date_epoch: int
    environment_variables: dict[str, str]
    dependency_versions: dict[str, str]


class PipelineRunResult(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    output_root: Path
    manifest_sha256: str
    reproducibility_manifest_sha256: str
    selected_candidate: str
    split_digest: str


def run_pipeline(
    *,
    repository_root: Path,
    config_path: Path,
    output_root: Path | None,
    allow_final_test: bool,
) -> PipelineRunResult:
    root = repository_root.resolve(strict=True)
    config = load_experiment_config(config_path.resolve(strict=True))
    if not allow_final_test:
        raise PipelineRunError(
            "Final test use requires the explicit --allow-final-test switch"
        )
    target = (
        output_root if output_root is not None else root / Path(config.output_directory)
    )
    target = target.resolve(strict=False)
    try:
        target.relative_to(root)
    except ValueError as error:
        raise PipelineRunError(
            "Pipeline output must remain inside the repository"
        ) from error
    if target.is_symlink() or target.exists():
        raise PipelineRunError("Pipeline output must be a new, clean directory")
    target.mkdir(parents=True, exist_ok=False)
    environment = _configure_environment(config)

    # Delayed imports keep the scientific stack out of ordinary production startup.
    from security_analyzer_v1_ml.calibration import fit_sigmoid_calibrator
    from security_analyzer_v1_ml.data import load_dataset
    from security_analyzer_v1_ml.evaluation import evaluate_final_test_once
    from security_analyzer_v1_ml.packaging import build_research_artifact
    from security_analyzer_v1_ml.splits import (
        SplitName,
        create_split_manifest,
        records_for_split,
    )
    from security_analyzer_v1_ml.training import train_and_select

    dataset_manifest_path = (root / Path(config.dataset_manifest)).resolve(strict=True)
    dataset = load_dataset(
        dataset_manifest_path,
        approved_root=dataset_manifest_path.parent,
    )
    split = create_split_manifest(dataset, config.split)
    selection = train_and_select(
        training_records=records_for_split(dataset, split, SplitName.TRAIN),
        validation_records=records_for_split(dataset, split, SplitName.VALIDATION),
        config=config,
    )
    calibrator = fit_sigmoid_calibrator(
        candidate=selection.selected,
        calibration_records=records_for_split(dataset, split, SplitName.CALIBRATION),
        config=config.calibration,
        random_state=config.sklearn_seed,
        thread_count=config.thread_count,
    )
    evaluation = evaluate_final_test_once(
        candidate=selection.selected,
        calibrator=calibrator,
        test_records=records_for_split(dataset, split, SplitName.TEST),
        threshold_config=config.thresholds,
        evaluation_config=config.evaluation,
        experiment_id=config.experiment_id,
        split_digest=split.split_digest,
        state_path=target / "operational" / "final-test-state.json",
        allow_final_test=allow_final_test,
        disclaimer=config.synthetic_disclaimer,
    )
    package = build_research_artifact(
        output_directory=target / "artifact",
        candidate=selection.selected,
        calibrator=calibrator,
        evaluation=evaluation,
        dataset=dataset,
        split=split,
        config=config,
    )

    scientific = target / "scientific"
    scientific.mkdir()
    outputs = {
        "environment.json": environment.model_dump(mode="json"),
        "split-manifest.json": split.model_dump(mode="json"),
        "selection.json": {
            "selection_schema_version": "synthetic-selection-report-1.0.0",
            "disclaimer": config.synthetic_disclaimer,
            "selected_candidate": selection.selected.kind,
            "selection_rule": selection.selection_rule,
            "candidate_results": [
                result.model_dump(mode="json") for result in selection.candidate_results
            ],
            "baseline_results": [
                result.model_dump(mode="json") for result in selection.baseline_results
            ],
        },
        "evaluation-report.json": evaluation.model_dump(mode="json"),
    }
    output_digests: dict[str, str] = {}
    for name, value in sorted(outputs.items()):
        payload = canonical_json_bytes(value)
        (scientific / name).write_bytes(payload)
        output_digests[name] = hashlib.sha256(payload).hexdigest()
    reproducibility_manifest = {
        "reproducibility_schema_version": "pipeline-reproducibility-1.0.0",
        "experiment_id": config.experiment_id,
        "experiment_timestamp": config.experiment_timestamp.isoformat(),
        "disclaimer": config.synthetic_disclaimer,
        "scientific_output_sha256": output_digests,
        "artifact_manifest_sha256": package.manifest_sha256,
        "artifact_file_sha256": package.file_sha256,
        "operational_outputs_excluded": ["operational/final-test-state.json"],
    }
    reproducibility_payload = canonical_json_bytes(reproducibility_manifest)
    (scientific / "reproducibility-manifest.json").write_bytes(reproducibility_payload)
    return PipelineRunResult(
        output_root=target,
        manifest_sha256=package.manifest_sha256,
        reproducibility_manifest_sha256=hashlib.sha256(
            reproducibility_payload
        ).hexdigest(),
        selected_candidate=selection.selected.kind,
        split_digest=split.split_digest,
    )


def _configure_environment(config: ExperimentConfig) -> ReproducibilityEnvironment:
    timestamp = config.experiment_timestamp
    if timestamp.tzinfo is None:
        raise PipelineRunError("Experiment timestamp must include a timezone")
    source_date_epoch = int(timestamp.astimezone(UTC).timestamp())
    controlled = {
        "PYTHONHASHSEED": str(config.python_seed),
        "OMP_NUM_THREADS": str(config.thread_count),
        "OPENBLAS_NUM_THREADS": str(config.thread_count),
        "MKL_NUM_THREADS": str(config.thread_count),
        "NUMEXPR_NUM_THREADS": str(config.thread_count),
        "SOURCE_DATE_EPOCH": str(source_date_epoch),
    }
    for name, value in controlled.items():
        os.environ[name] = value
    dependency_names = (
        "joblib",
        "narwhals",
        "numpy",
        "scikit-learn",
        "scipy",
        "threadpoolctl",
    )
    return ReproducibilityEnvironment(
        python_version=platform.python_version(),
        platform=platform.platform(),
        python_seed=config.python_seed,
        numpy_seed=config.numpy_seed,
        sklearn_seed=config.sklearn_seed,
        split_seed=config.split.seed,
        thread_count=config.thread_count,
        solver=config.logistic.solver,
        source_date_epoch=source_date_epoch,
        environment_variables=controlled,
        dependency_versions={
            name: importlib.metadata.version(name) for name in dependency_names
        },
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the research-only synthetic pipeline verification."
    )
    parser.add_argument(
        "--repository-root",
        type=Path,
        default=Path.cwd(),
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("ml/configs/synthetic_pipeline.toml"),
    )
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--allow-final-test",
        action="store_true",
        help="Explicitly consume the final test split once for this clean run.",
    )
    arguments = parser.parse_args()
    repository_root = arguments.repository_root.resolve(strict=True)
    config_path = arguments.config
    if not config_path.is_absolute():
        config_path = repository_root / config_path
    output = arguments.output
    if output is not None and not output.is_absolute():
        output = repository_root / output
    result = run_pipeline(
        repository_root=repository_root,
        config_path=config_path,
        output_root=output,
        allow_final_test=arguments.allow_final_test,
    )
    print(f"research_only manifest_sha256={result.manifest_sha256}")


if __name__ == "__main__":
    main()

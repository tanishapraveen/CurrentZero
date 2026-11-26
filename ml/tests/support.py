"""Shared construction of one frozen research-only artifact package."""

from pathlib import Path

from security_analyzer_v1_ml.calibration import (
    FittedSigmoidCalibrator,
    fit_sigmoid_calibrator,
)
from security_analyzer_v1_ml.config import ExperimentConfig, load_experiment_config
from security_analyzer_v1_ml.data import IngestedDataset, load_dataset
from security_analyzer_v1_ml.evaluation import (
    SyntheticEvaluationReport,
    evaluate_final_test_once,
)
from security_analyzer_v1_ml.packaging import (
    PackageBuildResult,
    build_research_artifact,
)
from security_analyzer_v1_ml.splits import (
    SplitManifest,
    SplitName,
    create_split_manifest,
    records_for_split,
)
from security_analyzer_v1_ml.training import TrainingSelection, train_and_select

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
FIXTURE_ROOT = REPOSITORY_ROOT / "ml" / "fixtures" / "synthetic"
CONFIG_PATH = REPOSITORY_ROOT / "ml" / "configs" / "synthetic_pipeline.toml"


def build_frozen_package(
    root: Path,
) -> tuple[
    PackageBuildResult,
    ExperimentConfig,
    IngestedDataset,
    SplitManifest,
    TrainingSelection,
    FittedSigmoidCalibrator,
    SyntheticEvaluationReport,
]:
    config = load_experiment_config(CONFIG_PATH)
    dataset = load_dataset(
        FIXTURE_ROOT / "dataset_manifest.json",
        approved_root=FIXTURE_ROOT,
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
        state_path=root / "operational" / "final-test-state.json",
        allow_final_test=True,
        disclaimer=config.synthetic_disclaimer,
    )
    package = build_research_artifact(
        output_directory=root / "artifact",
        candidate=selection.selected,
        calibrator=calibrator,
        evaluation=evaluation,
        dataset=dataset,
        split=split,
        config=config,
    )
    return package, config, dataset, split, selection, calibrator, evaluation

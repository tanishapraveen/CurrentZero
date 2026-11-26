"""Final-test isolation and evaluation-metric tests."""

from pathlib import Path

import numpy as np
import pytest

from security_analyzer_v1_ml.calibration import (
    FittedSigmoidCalibrator,
    fit_sigmoid_calibrator,
)
from security_analyzer_v1_ml.config import load_experiment_config
from security_analyzer_v1_ml.data import IngestedDataset, load_dataset
from security_analyzer_v1_ml.evaluation import (
    SYNTHETIC_DISCLAIMER_REQUIRED,
    EvaluationValidationError,
    SyntheticEvaluationReport,
    calibration_quality,
    evaluate_final_test_once,
)
from security_analyzer_v1_ml.run_state import FinalTestStateError
from security_analyzer_v1_ml.splits import (
    SplitManifest,
    SplitName,
    create_split_manifest,
    records_for_split,
)
from security_analyzer_v1_ml.training import TrainingSelection, train_and_select

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
FIXTURE_ROOT = REPOSITORY_ROOT / "ml" / "fixtures" / "synthetic"
CONFIG = load_experiment_config(
    REPOSITORY_ROOT / "ml" / "configs" / "synthetic_pipeline.toml"
)


def _frozen_inputs() -> tuple[
    IngestedDataset,
    SplitManifest,
    TrainingSelection,
    FittedSigmoidCalibrator,
]:
    dataset = load_dataset(
        FIXTURE_ROOT / "dataset_manifest.json",
        approved_root=FIXTURE_ROOT,
    )
    split = create_split_manifest(dataset, CONFIG.split)
    selection = train_and_select(
        training_records=records_for_split(dataset, split, SplitName.TRAIN),
        validation_records=records_for_split(dataset, split, SplitName.VALIDATION),
        config=CONFIG,
    )
    calibrator = fit_sigmoid_calibrator(
        candidate=selection.selected,
        calibration_records=records_for_split(dataset, split, SplitName.CALIBRATION),
        config=CONFIG.calibration,
        random_state=CONFIG.sklearn_seed,
        thread_count=CONFIG.thread_count,
    )
    return dataset, split, selection, calibrator


def test_final_evaluation_is_explicit_once_and_prominently_disclaimed(
    tmp_path: Path,
) -> None:
    dataset, split, selection, calibrator = _frozen_inputs()
    test_records = records_for_split(dataset, split, SplitName.TEST)
    state_path = tmp_path / "operational" / "final-test-state.json"

    report = evaluate_final_test_once(
        candidate=selection.selected,
        calibrator=calibrator,
        test_records=test_records,
        threshold_config=CONFIG.thresholds,
        evaluation_config=CONFIG.evaluation,
        experiment_id=CONFIG.experiment_id,
        split_digest=split.split_digest,
        state_path=state_path,
        allow_final_test=True,
        disclaimer=CONFIG.synthetic_disclaimer,
    )

    assert report.disclaimer == SYNTHETIC_DISCLAIMER_REQUIRED
    assert report.final_test_consumed is True
    assert report.metrics.support_negative == 4
    assert report.metrics.support_positive == 4
    assert len(report.per_class_metrics) == 2
    assert len(report.calibration.reliability_bins) == 5
    assert len(report.threshold_behavior) == 5
    assert set(report.source_family_metrics) == {"local-synthetic-v1"}
    assert {item.code for item in report.limitations} >= {
        "synthetic_data_only",
        "mutation_family_robustness_unavailable",
        "public_confidence_not_evaluated",
    }
    with pytest.raises(FinalTestStateError, match="already consumed"):
        evaluate_final_test_once(
            candidate=selection.selected,
            calibrator=calibrator,
            test_records=test_records,
            threshold_config=CONFIG.thresholds,
            evaluation_config=CONFIG.evaluation,
            experiment_id=CONFIG.experiment_id,
            split_digest=split.split_digest,
            state_path=state_path,
            allow_final_test=True,
            disclaimer=CONFIG.synthetic_disclaimer,
        )


def test_final_evaluation_never_uses_metrics_as_an_acceptance_gate(
    tmp_path: Path,
) -> None:
    dataset, split, selection, calibrator = _frozen_inputs()
    report = evaluate_final_test_once(
        candidate=selection.selected,
        calibrator=calibrator,
        test_records=records_for_split(dataset, split, SplitName.TEST),
        threshold_config=CONFIG.thresholds,
        evaluation_config=CONFIG.evaluation,
        experiment_id=CONFIG.experiment_id,
        split_digest=split.split_digest,
        state_path=tmp_path / "state.json",
        allow_final_test=True,
        disclaimer=CONFIG.synthetic_disclaimer,
    )

    assert report.metrics.f1 >= 0
    assert report.failure_record_ids == tuple(report.failure_record_ids)


def test_calibration_metrics_match_hand_calculation_and_empty_bins() -> None:
    metrics = calibration_quality(
        [0, 0, 1, 1],
        np.asarray([0.1, 0.3, 0.7, 0.9]),
        bins=5,
    )

    assert metrics.brier_score == pytest.approx(0.05)
    assert metrics.log_loss == pytest.approx(0.2310177298)
    assert metrics.expected_calibration_error == pytest.approx(0.2)
    assert any(item.count == 0 for item in metrics.reliability_bins)


@pytest.mark.parametrize(
    ("expected", "probabilities", "bins"),
    [
        ([], np.asarray([]), 5),
        ([0], np.asarray([0.1, 0.2]), 5),
        ([2], np.asarray([0.2]), 5),
        ([0], np.asarray([float("nan")]), 5),
        ([0], np.asarray([-0.1]), 5),
        ([0], np.asarray([1.1]), 5),
        ([0], np.asarray([0.1]), 1),
    ],
)
def test_invalid_calibration_metric_inputs_fail_closed(
    expected: list[int],
    probabilities: np.ndarray,
    bins: int,
) -> None:
    with pytest.raises(EvaluationValidationError, match="invalid"):
        calibration_quality(expected, probabilities, bins=bins)


def test_evaluation_rejects_empty_test_and_missing_disclaimer(tmp_path: Path) -> None:
    _, split, selection, calibrator = _frozen_inputs()
    with pytest.raises(EvaluationValidationError, match="cannot be empty"):
        evaluate_final_test_once(
            candidate=selection.selected,
            calibrator=calibrator,
            test_records=(),
            threshold_config=CONFIG.thresholds,
            evaluation_config=CONFIG.evaluation,
            experiment_id=CONFIG.experiment_id,
            split_digest=split.split_digest,
            state_path=tmp_path / "empty.json",
            allow_final_test=True,
            disclaimer=CONFIG.synthetic_disclaimer,
        )

    value = {
        "disclaimer": "unsupported claim",
        "experiment_id": "test",
        "final_test_consumed": True,
        "final_test_split_digest": "a" * 64,
        "final_test_reason": "test",
        "selected_candidate": "transparent_logistic",
        "calibration_method": "test",
        "threshold_method": "test",
        "primary_threshold": 0.5,
        "class_distribution": {},
        "metrics": {
            "confusion_matrix": {
                "true_negative": 0,
                "false_positive": 0,
                "false_negative": 0,
                "true_positive": 0,
            },
            "precision": 0,
            "recall": 0,
            "f1": 0,
            "false_positive_rate": 0,
            "false_negative_rate": 0,
            "support_negative": 0,
            "support_positive": 0,
        },
        "per_class_metrics": [],
        "calibration": {
            "brier_score": 0,
            "log_loss": 0,
            "expected_calibration_error": 0,
            "reliability_bins": [],
        },
        "threshold_behavior": [],
        "risk_band_distribution": {},
        "source_family_metrics": {},
        "failure_record_ids": [],
        "limitations": [],
    }
    with pytest.raises(ValueError, match="disclaimer"):
        SyntheticEvaluationReport.model_validate(value)

"""Held-out calibration mechanics and limitation tests."""

from pathlib import Path

import numpy as np
import pytest

from security_analyzer_v1_ml.calibration import (
    CalibrationLimitation,
    CalibrationLimitationCode,
    FittedSigmoidCalibrator,
    fit_sigmoid_calibrator,
)
from security_analyzer_v1_ml.config import load_experiment_config
from security_analyzer_v1_ml.data import (
    IngestedDataset,
    IngestedRecord,
    ResearchLabel,
    load_dataset,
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
CONFIG = load_experiment_config(
    REPOSITORY_ROOT / "ml" / "configs" / "synthetic_pipeline.toml"
)


def _inputs() -> tuple[
    IngestedDataset,
    SplitManifest,
    TrainingSelection,
    tuple[IngestedRecord, ...],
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
    calibration = records_for_split(dataset, split, SplitName.CALIBRATION)
    return dataset, split, selection, calibration


def test_calibrator_is_reproducible_and_uses_only_calibration_records() -> None:
    _, _, selection, records = _inputs()
    first = fit_sigmoid_calibrator(
        candidate=selection.selected,
        calibration_records=records,
        config=CONFIG.calibration,
        random_state=CONFIG.sklearn_seed,
        thread_count=CONFIG.thread_count,
    )
    second = fit_sigmoid_calibrator(
        candidate=selection.selected,
        calibration_records=records,
        config=CONFIG.calibration,
        random_state=CONFIG.sklearn_seed,
        thread_count=CONFIG.thread_count,
    )

    assert first == second
    assert set(first.calibration_record_ids) == {record.record_id for record in records}
    calibrated = first.calibrate(np.asarray([0.0, 0.5, 1.0]))
    assert np.all(np.isfinite(calibrated))
    assert np.all(calibrated >= 0)
    assert np.all(calibrated <= 1)
    assert calibrated[0] < calibrated[1] < calibrated[2]


@pytest.mark.parametrize(
    ("records_mode", "code"),
    [
        ("empty", CalibrationLimitationCode.EMPTY_SPLIT),
        ("single", CalibrationLimitationCode.SINGLE_CLASS),
        ("undersized", CalibrationLimitationCode.UNDERSIZED_CLASS),
    ],
)
def test_calibration_limitations_are_typed(records_mode: str, code: str) -> None:
    _, _, selection, records = _inputs()
    selected: tuple[IngestedRecord, ...]
    if records_mode == "empty":
        selected = ()
    elif records_mode == "single":
        selected = tuple(
            record
            for record in records
            if record.label is ResearchLabel.CONSTRUCTED_NEUTRAL
        )
    else:
        selected = tuple(
            next(record for record in records if record.label is label)
            for label in ResearchLabel
        )

    with pytest.raises(CalibrationLimitation) as captured:
        fit_sigmoid_calibrator(
            candidate=selection.selected,
            calibration_records=selected,
            config=CONFIG.calibration,
            random_state=CONFIG.sklearn_seed,
            thread_count=CONFIG.thread_count,
        )

    assert captured.value.code == code


@pytest.mark.parametrize(
    "values",
    [
        np.asarray([[0.5]]),
        np.asarray([float("nan")]),
        np.asarray([-0.1]),
        np.asarray([1.1]),
    ],
)
def test_calibrator_rejects_invalid_runtime_scores(values: np.ndarray) -> None:
    _, _, selection, records = _inputs()
    calibrator = fit_sigmoid_calibrator(
        candidate=selection.selected,
        calibration_records=records,
        config=CONFIG.calibration,
        random_state=CONFIG.sklearn_seed,
        thread_count=CONFIG.thread_count,
    )

    with pytest.raises(CalibrationLimitation) as captured:
        calibrator.calibrate(values)

    assert captured.value.code is CalibrationLimitationCode.INVALID_INPUT


def test_calibrator_rejects_non_finite_fitted_parameters() -> None:
    _, _, selection, records = _inputs()

    class InvalidEstimator:
        coef_ = np.asarray([[float("inf")]])
        intercept_ = np.asarray([0.0])

        def fit(self, values, labels):  # type: ignore[no-untyped-def]
            return self

    with pytest.MonkeyPatch.context() as monkeypatch:
        monkeypatch.setattr(
            "security_analyzer_v1_ml.calibration.LogisticRegression",
            lambda **kwargs: InvalidEstimator(),
        )
        with pytest.raises(CalibrationLimitation, match="non-finite"):
            fit_sigmoid_calibrator(
                candidate=selection.selected,
                calibration_records=records,
                config=CONFIG.calibration,
                random_state=CONFIG.sklearn_seed,
                thread_count=CONFIG.thread_count,
            )


def test_calibrator_rejects_non_finite_runtime_output() -> None:
    calibrator = FittedSigmoidCalibrator(
        method="platt-logit-1.0.0",
        coefficient=float("nan"),
        intercept=0.0,
        input_clip_epsilon=1e-6,
        calibration_record_ids=("fixture",),
        minimum_samples_per_class=1,
    )

    with pytest.raises(CalibrationLimitation, match="non-finite"):
        calibrator.calibrate(np.asarray([0.5]))

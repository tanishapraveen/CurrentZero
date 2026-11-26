"""Reproducible baseline and validation-only selection tests."""

from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from security_analyzer_v1_ml.config import load_experiment_config
from security_analyzer_v1_ml.data import IngestedDataset, ResearchLabel, load_dataset
from security_analyzer_v1_ml.metrics import binary_classification_metrics
from security_analyzer_v1_ml.splits import (
    SplitName,
    create_split_manifest,
    records_for_split,
)
from security_analyzer_v1_ml.training import (
    BaselineKind,
    CandidateValidation,
    TrainingValidationError,
    select_candidate,
    train_and_select,
)

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
FIXTURE_ROOT = REPOSITORY_ROOT / "ml" / "fixtures" / "synthetic"
CONFIG = load_experiment_config(
    REPOSITORY_ROOT / "ml" / "configs" / "synthetic_pipeline.toml"
)


def _dataset() -> IngestedDataset:
    return load_dataset(
        FIXTURE_ROOT / "dataset_manifest.json",
        approved_root=FIXTURE_ROOT,
    )


def test_baselines_are_reproducible_and_use_only_train_and_validation() -> None:
    dataset = _dataset()
    split = create_split_manifest(dataset, CONFIG.split)
    training = records_for_split(dataset, split, SplitName.TRAIN)
    validation = records_for_split(dataset, split, SplitName.VALIDATION)

    first = train_and_select(
        training_records=training,
        validation_records=validation,
        config=CONFIG,
    )
    second = train_and_select(
        training_records=training,
        validation_records=validation,
        config=CONFIG,
    )

    assert first.selected.kind == second.selected.kind
    assert np.array_equal(
        first.selected.predict_scores(validation),
        second.selected.predict_scores(validation),
    )
    assert first.candidate_results == second.candidate_results
    assert {item.baseline for item in first.baseline_results} == set(BaselineKind)
    assert first.baseline_results[0].probabilistic is False
    train_ids = {record.record_id for record in training}
    validation_ids = {record.record_id for record in validation}
    for result in first.candidate_results:
        assert set(result.training_record_ids) == train_ids
        assert set(result.validation_record_ids) == validation_ids
        assert train_ids.isdisjoint(result.validation_record_ids)


def test_tree_is_constrained_and_logistic_preprocessing_is_recorded() -> None:
    dataset = _dataset()
    split = create_split_manifest(dataset, CONFIG.split)
    result = train_and_select(
        training_records=records_for_split(dataset, split, SplitName.TRAIN),
        validation_records=records_for_split(dataset, split, SplitName.VALIDATION),
        config=CONFIG,
    )
    by_name = {item.candidate: item for item in result.candidate_results}

    assert by_name["constrained_tree"].hyperparameters["max_depth"] == 3
    assert by_name["constrained_tree"].hyperparameters["min_samples_leaf"] == 2
    assert by_name["transparent_logistic"].preprocessing_version == (
        "standard-scaler-1.0.0"
    )
    assert "Synthetic selection proves mechanics only" in result.selection_rule


def test_candidate_selection_uses_declared_metric_and_tie_priority() -> None:
    metrics = binary_classification_metrics([0, 1], [0, 1])
    logistic = CandidateValidation(
        candidate="transparent_logistic",
        metrics=metrics,
        training_record_ids=("train",),
        validation_record_ids=("validation",),
        preprocessing_version="test",
        hyperparameters={},
    )
    tree = CandidateValidation(
        candidate="constrained_tree",
        metrics=metrics,
        training_record_ids=("train",),
        validation_record_ids=("validation",),
        preprocessing_version="test",
        hyperparameters={},
    )

    assert (
        select_candidate(
            (logistic, tree),
            ("transparent_logistic", "constrained_tree"),
        )
        == "transparent_logistic"
    )
    assert (
        select_candidate(
            (logistic, tree),
            ("constrained_tree", "transparent_logistic"),
        )
        == "constrained_tree"
    )
    with pytest.raises(TrainingValidationError, match="incomplete"):
        select_candidate(
            (logistic,),
            ("transparent_logistic", "constrained_tree"),
        )


def test_training_rejects_empty_or_single_class_splits() -> None:
    dataset = _dataset()
    neutral = tuple(
        record
        for record in dataset.records
        if record.label is ResearchLabel.CONSTRUCTED_NEUTRAL
    )
    with pytest.raises(TrainingValidationError, match="cannot be empty"):
        train_and_select(
            training_records=(),
            validation_records=neutral,
            config=CONFIG,
        )
    with pytest.raises(TrainingValidationError, match="both research classes"):
        train_and_select(
            training_records=neutral,
            validation_records=neutral,
            config=CONFIG,
        )


def test_prediction_rejects_invalid_probability_shape() -> None:
    dataset = _dataset()
    split = create_split_manifest(dataset, CONFIG.split)
    validation = records_for_split(dataset, split, SplitName.VALIDATION)
    result = train_and_select(
        training_records=records_for_split(dataset, split, SplitName.TRAIN),
        validation_records=validation,
        config=CONFIG,
    )

    class InvalidEstimator:
        def predict_proba(self, values):  # type: ignore[no-untyped-def]
            return np.zeros((len(values), 1))

    invalid = replace(result.selected, estimator=InvalidEstimator())
    with pytest.raises(TrainingValidationError, match="score shape"):
        invalid.predict_scores(validation)

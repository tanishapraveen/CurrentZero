"""Reproducible transparent baselines and validation-only candidate selection."""

import math
import random
from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol, cast

import numpy as np
from numpy.typing import NDArray
from pydantic import BaseModel, ConfigDict
from security_analyzer_v1.analysis.url.predictor import (
    DevelopmentRiskBand,
    DevelopmentRulePredictor,
)
from security_analyzer_v1.analysis.url.vector import URL_PREPROCESSING_VERSION
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from threadpoolctl import threadpool_limits

from security_analyzer_v1_ml.config import CandidateName, ExperimentConfig
from security_analyzer_v1_ml.data import IngestedRecord
from security_analyzer_v1_ml.metrics import BinaryMetrics, binary_classification_metrics

FloatMatrix = NDArray[np.float64]
FloatVector = NDArray[np.float64]


class TrainingValidationError(ValueError):
    """Raised when a split cannot support the declared training operation."""


class BaselineKind(StrEnum):
    DETERMINISTIC_POLICY = "deterministic_policy"
    TRANSPARENT_LOGISTIC = "transparent_logistic"
    CONSTRAINED_TREE = "constrained_tree"


class ProbabilityModel(Protocol):
    def predict_proba(self, values: FloatMatrix) -> FloatMatrix:
        """Return two-class probabilities."""


class CandidateValidation(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    candidate: CandidateName
    metrics: BinaryMetrics
    training_record_ids: tuple[str, ...]
    validation_record_ids: tuple[str, ...]
    preprocessing_version: str
    hyperparameters: dict[str, str | int | float]


class BaselineComparison(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    baseline: BaselineKind
    metrics: BinaryMetrics
    probabilistic: bool
    preprocessing_version: str


@dataclass(frozen=True, slots=True)
class FittedCandidate:
    kind: CandidateName
    estimator: ProbabilityModel
    scaler: StandardScaler | None
    preprocessing_version: str
    hyperparameters: dict[str, str | int | float]

    def predict_scores(self, records: tuple[IngestedRecord, ...]) -> FloatVector:
        matrix, _ = _matrix(records, require_both_classes=False)
        if self.scaler is not None:
            matrix = self.scaler.transform(matrix)
        probabilities = self.estimator.predict_proba(matrix)
        if probabilities.shape != (len(records), 2):
            raise TrainingValidationError("Candidate returned an invalid score shape")
        scores = probabilities[:, 1]
        if not np.all(np.isfinite(scores)) or np.any(scores < 0) or np.any(scores > 1):
            raise TrainingValidationError(
                "Candidate returned invalid probability values"
            )
        return scores


@dataclass(frozen=True, slots=True)
class TrainingSelection:
    selected: FittedCandidate
    candidate_results: tuple[CandidateValidation, ...]
    baseline_results: tuple[BaselineComparison, ...]
    selection_rule: str


def train_and_select(
    *,
    training_records: tuple[IngestedRecord, ...],
    validation_records: tuple[IngestedRecord, ...],
    config: ExperimentConfig,
) -> TrainingSelection:
    """Train and select without accepting calibration or final-test records."""
    random.seed(config.python_seed)
    np.random.seed(config.numpy_seed)
    train_values, train_labels = _matrix(training_records, require_both_classes=True)
    _, validation_labels = _matrix(
        validation_records,
        require_both_classes=True,
    )
    training_ids = tuple(record.record_id for record in training_records)
    validation_ids = tuple(record.record_id for record in validation_records)

    with threadpool_limits(limits=config.thread_count):
        scaler = StandardScaler(copy=True, with_mean=True, with_std=True)
        scaled_train = cast(FloatMatrix, scaler.fit_transform(train_values))
        logistic = LogisticRegression(
            C=config.logistic.c,
            class_weight=None,
            l1_ratio=0.0,
            max_iter=config.logistic.max_iter,
            random_state=config.sklearn_seed,
            solver=config.logistic.solver,
        )
        logistic.fit(scaled_train, train_labels)
        logistic_candidate = FittedCandidate(
            kind="transparent_logistic",
            estimator=logistic,
            scaler=scaler,
            preprocessing_version="standard-scaler-1.0.0",
            hyperparameters={
                "solver": config.logistic.solver,
                "penalty": config.logistic.penalty,
                "c": config.logistic.c,
                "max_iter": config.logistic.max_iter,
                "random_state": config.sklearn_seed,
            },
        )

        tree = DecisionTreeClassifier(
            criterion=config.tree.criterion,
            max_depth=config.tree.max_depth,
            min_samples_leaf=config.tree.min_samples_leaf,
            random_state=config.sklearn_seed,
        )
        tree.fit(train_values, train_labels)
        tree_candidate = FittedCandidate(
            kind="constrained_tree",
            estimator=tree,
            scaler=None,
            preprocessing_version=URL_PREPROCESSING_VERSION,
            hyperparameters={
                "criterion": config.tree.criterion,
                "max_depth": config.tree.max_depth,
                "min_samples_leaf": config.tree.min_samples_leaf,
                "random_state": config.sklearn_seed,
            },
        )

    candidates = (logistic_candidate, tree_candidate)
    candidate_results = tuple(
        _candidate_validation(
            candidate,
            validation_records=validation_records,
            validation_labels=validation_labels,
            training_ids=training_ids,
            validation_ids=validation_ids,
        )
        for candidate in candidates
    )
    selected_name = select_candidate(candidate_results, config.selection_tie_priority)
    selected = next(
        candidate for candidate in candidates if candidate.kind == selected_name
    )
    policy_labels = _development_policy_labels(validation_records)
    policy_metrics = binary_classification_metrics(
        validation_labels.tolist(),
        policy_labels,
    )
    baseline_results = (
        BaselineComparison(
            baseline=BaselineKind.DETERMINISTIC_POLICY,
            metrics=policy_metrics,
            probabilistic=False,
            preprocessing_version=URL_PREPROCESSING_VERSION,
        ),
        *(
            BaselineComparison(
                baseline=BaselineKind(result.candidate),
                metrics=result.metrics,
                probabilistic=True,
                preprocessing_version=result.preprocessing_version,
            )
            for result in candidate_results
        ),
    )
    return TrainingSelection(
        selected=selected,
        candidate_results=candidate_results,
        baseline_results=baseline_results,
        selection_rule=(
            "Select the highest validation F1; exact ties use the configured "
            "transparent-candidate priority. Synthetic selection proves mechanics only."
        ),
    )


def select_candidate(
    results: tuple[CandidateValidation, ...],
    tie_priority: tuple[CandidateName, CandidateName],
) -> CandidateName:
    if {result.candidate for result in results} != set(tie_priority):
        raise TrainingValidationError("Candidate selection inputs are incomplete")
    priority = {name: index for index, name in enumerate(tie_priority)}
    return max(
        results,
        key=lambda result: (result.metrics.f1, -priority[result.candidate]),
    ).candidate


def _candidate_validation(
    candidate: FittedCandidate,
    *,
    validation_records: tuple[IngestedRecord, ...],
    validation_labels: NDArray[np.int64],
    training_ids: tuple[str, ...],
    validation_ids: tuple[str, ...],
) -> CandidateValidation:
    scores = candidate.predict_scores(validation_records)
    predicted = [int(score >= 0.5) for score in scores]
    return CandidateValidation(
        candidate=candidate.kind,
        metrics=binary_classification_metrics(validation_labels.tolist(), predicted),
        training_record_ids=training_ids,
        validation_record_ids=validation_ids,
        preprocessing_version=candidate.preprocessing_version,
        hyperparameters=candidate.hyperparameters,
    )


def _development_policy_labels(records: tuple[IngestedRecord, ...]) -> list[int]:
    predictor = DevelopmentRulePredictor()
    return [
        int(predictor.predict(record.vector).band is not DevelopmentRiskBand.LOW)
        for record in records
    ]


def _matrix(
    records: tuple[IngestedRecord, ...],
    *,
    require_both_classes: bool,
) -> tuple[FloatMatrix, NDArray[np.int64]]:
    if not records:
        raise TrainingValidationError("A model split cannot be empty")
    values = np.asarray([record.vector.values for record in records], dtype=np.float64)
    labels = np.asarray(
        [record.label.binary_value for record in records], dtype=np.int64
    )
    if values.ndim != 2 or values.shape[0] != len(records):
        raise TrainingValidationError("Feature matrix shape is invalid")
    if not np.all(np.isfinite(values)):
        raise TrainingValidationError("Feature matrix contains non-finite values")
    if require_both_classes and set(labels.tolist()) != {0, 1}:
        raise TrainingValidationError("The split must contain both research classes")
    if any(not math.isfinite(float(value)) for value in labels):
        raise TrainingValidationError("Label vector contains invalid values")
    return values, labels

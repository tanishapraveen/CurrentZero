"""Held-out sigmoid calibration with typed research limitations."""

import math
from dataclasses import dataclass
from enum import StrEnum
from typing import Literal

import numpy as np
from numpy.typing import NDArray
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits

from security_analyzer_v1_ml.config import CalibrationConfig
from security_analyzer_v1_ml.data import IngestedRecord
from security_analyzer_v1_ml.training import FittedCandidate

FloatVector = NDArray[np.float64]


class CalibrationLimitationCode(StrEnum):
    EMPTY_SPLIT = "empty_calibration_split"
    SINGLE_CLASS = "single_class_calibration_split"
    UNDERSIZED_CLASS = "undersized_calibration_class"
    INVALID_INPUT = "invalid_calibration_input"


class CalibrationLimitation(ValueError):
    """A typed reason why statistical calibration cannot be represented."""

    def __init__(self, code: CalibrationLimitationCode, message: str) -> None:
        super().__init__(message)
        self.code = code


@dataclass(frozen=True, slots=True)
class FittedSigmoidCalibrator:
    method: Literal["platt-logit-1.0.0"]
    coefficient: float
    intercept: float
    input_clip_epsilon: float
    calibration_record_ids: tuple[str, ...]
    minimum_samples_per_class: int

    def calibrate(self, scores: FloatVector) -> FloatVector:
        if scores.ndim != 1 or not np.all(np.isfinite(scores)):
            raise CalibrationLimitation(
                CalibrationLimitationCode.INVALID_INPUT,
                "Calibration scores must be a finite one-dimensional vector",
            )
        if np.any(scores < 0) or np.any(scores > 1):
            raise CalibrationLimitation(
                CalibrationLimitationCode.INVALID_INPUT,
                "Calibration scores must remain between zero and one",
            )
        clipped = np.clip(
            scores,
            self.input_clip_epsilon,
            1.0 - self.input_clip_epsilon,
        )
        logits = np.log(clipped / (1.0 - clipped))
        linear = self.coefficient * logits + self.intercept
        calibrated = np.asarray([_stable_sigmoid(value) for value in linear])
        if not np.all(np.isfinite(calibrated)):
            raise CalibrationLimitation(
                CalibrationLimitationCode.INVALID_INPUT,
                "Calibrator produced a non-finite value",
            )
        return calibrated


def fit_sigmoid_calibrator(
    *,
    candidate: FittedCandidate,
    calibration_records: tuple[IngestedRecord, ...],
    config: CalibrationConfig,
    random_state: int,
    thread_count: int,
) -> FittedSigmoidCalibrator:
    if not calibration_records:
        raise CalibrationLimitation(
            CalibrationLimitationCode.EMPTY_SPLIT,
            "Calibration split is empty",
        )
    labels = np.asarray(
        [record.label.binary_value for record in calibration_records],
        dtype=np.int64,
    )
    class_counts = {label: int(np.sum(labels == label)) for label in (0, 1)}
    if any(count == 0 for count in class_counts.values()):
        raise CalibrationLimitation(
            CalibrationLimitationCode.SINGLE_CLASS,
            "Calibration split must contain both research classes",
        )
    if any(count < config.minimum_samples_per_class for count in class_counts.values()):
        raise CalibrationLimitation(
            CalibrationLimitationCode.UNDERSIZED_CLASS,
            "Calibration split does not meet the minimum per-class support",
        )

    raw_scores = candidate.predict_scores(calibration_records)
    clipped = np.clip(
        raw_scores,
        config.input_clip_epsilon,
        1.0 - config.input_clip_epsilon,
    )
    logits = np.log(clipped / (1.0 - clipped)).reshape(-1, 1)
    with threadpool_limits(limits=thread_count):
        estimator = LogisticRegression(
            C=config.c,
            class_weight=None,
            l1_ratio=0.0,
            max_iter=config.max_iter,
            random_state=random_state,
            solver=config.solver,
        )
        estimator.fit(logits, labels)
    coefficient = float(estimator.coef_[0, 0])
    intercept = float(estimator.intercept_[0])
    if not all(math.isfinite(value) for value in (coefficient, intercept)):
        raise CalibrationLimitation(
            CalibrationLimitationCode.INVALID_INPUT,
            "Calibrator parameters are non-finite",
        )
    return FittedSigmoidCalibrator(
        method=config.method,
        coefficient=coefficient,
        intercept=intercept,
        input_clip_epsilon=config.input_clip_epsilon,
        calibration_record_ids=tuple(
            record.record_id for record in calibration_records
        ),
        minimum_samples_per_class=config.minimum_samples_per_class,
    )


def _stable_sigmoid(value: float) -> float:
    if value >= 0:
        return 1.0 / (1.0 + math.exp(-value))
    exponential = math.exp(value)
    return exponential / (1.0 + exponential)

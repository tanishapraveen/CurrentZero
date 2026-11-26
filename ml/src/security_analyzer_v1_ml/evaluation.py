"""One-time held-out evaluation with explicit synthetic-claim boundaries."""

import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from pydantic import BaseModel, ConfigDict, Field, model_validator
from security_analyzer_v1.schemas import RiskLevel

from security_analyzer_v1_ml.calibration import FittedSigmoidCalibrator
from security_analyzer_v1_ml.config import EvaluationConfig, ThresholdConfig
from security_analyzer_v1_ml.data import IngestedRecord, ResearchLabel
from security_analyzer_v1_ml.metrics import BinaryMetrics, binary_classification_metrics
from security_analyzer_v1_ml.run_state import consume_final_test
from security_analyzer_v1_ml.training import FittedCandidate

FloatVector = NDArray[np.float64]
SYNTHETIC_DISCLAIMER_REQUIRED = (
    "Synthetic pipeline verification metrics; not empirical product performance; "
    "not suitable for model selection claims; not suitable for production approval."
)


class EvaluationValidationError(ValueError):
    """Raised when frozen evaluation inputs are invalid."""


class ReliabilityBin(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    lower_bound: float = Field(ge=0, le=1)
    upper_bound: float = Field(ge=0, le=1)
    count: int = Field(ge=0)
    mean_likelihood: float | None = Field(default=None, ge=0, le=1)
    observed_positive_rate: float | None = Field(default=None, ge=0, le=1)


class CalibrationMetrics(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    brier_score: float = Field(ge=0, le=1)
    log_loss: float = Field(ge=0)
    expected_calibration_error: float = Field(ge=0, le=1)
    reliability_bins: tuple[ReliabilityBin, ...]


class PerClassMetrics(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    label: ResearchLabel
    precision: float = Field(ge=0, le=1)
    recall: float = Field(ge=0, le=1)
    f1: float = Field(ge=0, le=1)
    support: int = Field(ge=0)


class ThresholdBehavior(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    threshold: float = Field(gt=0, lt=1)
    metrics: BinaryMetrics
    predicted_positive_count: int = Field(ge=0)


class ResearchLimitation(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str
    explanation: str


class SyntheticEvaluationReport(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    report_version: str = "synthetic-evaluation-report-1.0.0"
    disclaimer: str
    experiment_id: str
    final_test_consumed: bool
    final_test_split_digest: str
    final_test_reason: str
    selected_candidate: str
    calibration_method: str
    threshold_method: str
    primary_threshold: float
    class_distribution: dict[ResearchLabel, int]
    metrics: BinaryMetrics
    per_class_metrics: tuple[PerClassMetrics, ...]
    calibration: CalibrationMetrics
    threshold_behavior: tuple[ThresholdBehavior, ...]
    risk_band_distribution: dict[RiskLevel, int]
    source_family_metrics: dict[str, BinaryMetrics]
    failure_record_ids: tuple[str, ...]
    limitations: tuple[ResearchLimitation, ...]

    @model_validator(mode="after")
    def enforce_claim_boundary(self) -> "SyntheticEvaluationReport":
        if self.disclaimer != SYNTHETIC_DISCLAIMER_REQUIRED:
            raise ValueError("Synthetic evaluation disclaimer is required verbatim")
        if not self.final_test_consumed:
            raise ValueError("A final evaluation report must record test consumption")
        return self


def evaluate_final_test_once(
    *,
    candidate: FittedCandidate,
    calibrator: FittedSigmoidCalibrator,
    test_records: tuple[IngestedRecord, ...],
    threshold_config: ThresholdConfig,
    evaluation_config: EvaluationConfig,
    experiment_id: str,
    split_digest: str,
    state_path: Path,
    allow_final_test: bool,
    disclaimer: str,
) -> SyntheticEvaluationReport:
    if not test_records:
        raise EvaluationValidationError("Final test split cannot be empty")
    consume_final_test(
        state_path,
        experiment_id=experiment_id,
        split_digest=split_digest,
        reason=evaluation_config.final_test_reason,
        allow_final_test=allow_final_test,
    )
    labels = np.asarray(
        [record.label.binary_value for record in test_records],
        dtype=np.int64,
    )
    raw_scores = candidate.predict_scores(test_records)
    calibrated = calibrator.calibrate(raw_scores)
    primary_threshold = 0.5
    predicted = [int(score >= primary_threshold) for score in calibrated]
    metrics = binary_classification_metrics(labels.tolist(), predicted)
    per_class = _per_class(labels.tolist(), predicted)
    calibration_metrics = calibration_quality(
        labels.tolist(),
        calibrated,
        bins=evaluation_config.ece_bins,
    )
    threshold_behavior = tuple(
        ThresholdBehavior(
            threshold=threshold,
            metrics=binary_classification_metrics(
                labels.tolist(),
                [int(score >= threshold) for score in calibrated],
            ),
            predicted_positive_count=sum(score >= threshold for score in calibrated),
        )
        for threshold in evaluation_config.threshold_grid
    )
    source_family_metrics = _source_family_metrics(
        test_records,
        predicted,
    )
    return SyntheticEvaluationReport(
        disclaimer=disclaimer,
        experiment_id=experiment_id,
        final_test_consumed=True,
        final_test_split_digest=split_digest,
        final_test_reason=evaluation_config.final_test_reason,
        selected_candidate=candidate.kind,
        calibration_method=calibrator.method,
        threshold_method=threshold_config.method,
        primary_threshold=primary_threshold,
        class_distribution={
            label: sum(record.label is label for record in test_records)
            for label in ResearchLabel
        },
        metrics=metrics,
        per_class_metrics=per_class,
        calibration=calibration_metrics,
        threshold_behavior=threshold_behavior,
        risk_band_distribution=dict(
            Counter(_risk_band(score, threshold_config) for score in calibrated)
        ),
        source_family_metrics=source_family_metrics,
        failure_record_ids=tuple(
            record.record_id
            for record, expected, actual in zip(
                test_records,
                labels.tolist(),
                predicted,
                strict=True,
            )
            if expected != actual
        ),
        limitations=(
            ResearchLimitation(
                code="synthetic_data_only",
                explanation=(
                    "The report verifies calculations on authored inert examples and "
                    "does not estimate real phishing-detection performance."
                ),
            ),
            ResearchLimitation(
                code="mutation_family_robustness_unavailable",
                explanation=(
                    "The fixture lacks repeated, empirical mutation families with "
                    "enough support for robustness measurement."
                ),
            ),
            ResearchLimitation(
                code="public_confidence_not_evaluated",
                explanation=(
                    "Risk-likelihood calibration is separate from the application's "
                    "qualitative evidence-coverage confidence."
                ),
            ),
            ResearchLimitation(
                code="single_synthetic_source_family",
                explanation=(
                    "Source-family comparison is mechanically reported for one "
                    "synthetic source and cannot measure cross-source generalization."
                ),
            ),
        ),
    )


def calibration_quality(
    expected: list[int],
    probabilities: FloatVector,
    *,
    bins: int,
) -> CalibrationMetrics:
    if (
        not expected
        or len(expected) != len(probabilities)
        or bins < 2
        or any(value not in {0, 1} for value in expected)
        or not np.all(np.isfinite(probabilities))
        or np.any(probabilities < 0)
        or np.any(probabilities > 1)
    ):
        raise EvaluationValidationError("Calibration metric inputs are invalid")
    labels = np.asarray(expected, dtype=np.float64)
    brier = float(np.mean((probabilities - labels) ** 2))
    epsilon = 1e-15
    clipped = np.clip(probabilities, epsilon, 1.0 - epsilon)
    log_loss = float(
        -np.mean(labels * np.log(clipped) + (1.0 - labels) * np.log(1.0 - clipped))
    )
    reliability: list[ReliabilityBin] = []
    ece = 0.0
    for index in range(bins):
        lower = index / bins
        upper = (index + 1) / bins
        if index == bins - 1:
            selected = (probabilities >= lower) & (probabilities <= upper)
        else:
            selected = (probabilities >= lower) & (probabilities < upper)
        count = int(np.sum(selected))
        if count:
            mean_likelihood = float(np.mean(probabilities[selected]))
            observed_rate = float(np.mean(labels[selected]))
            ece += (count / len(labels)) * abs(mean_likelihood - observed_rate)
        else:
            mean_likelihood = None
            observed_rate = None
        reliability.append(
            ReliabilityBin(
                lower_bound=lower,
                upper_bound=upper,
                count=count,
                mean_likelihood=mean_likelihood,
                observed_positive_rate=observed_rate,
            )
        )
    if not all(math.isfinite(value) for value in (brier, log_loss, ece)):
        raise EvaluationValidationError("Calibration metrics are non-finite")
    return CalibrationMetrics(
        brier_score=brier,
        log_loss=log_loss,
        expected_calibration_error=ece,
        reliability_bins=tuple(reliability),
    )


def _per_class(
    expected: list[int], predicted: list[int]
) -> tuple[PerClassMetrics, ...]:
    positive = binary_classification_metrics(expected, predicted)
    negative = binary_classification_metrics(
        [1 - value for value in expected],
        [1 - value for value in predicted],
    )
    return (
        PerClassMetrics(
            label=ResearchLabel.CONSTRUCTED_NEUTRAL,
            precision=negative.precision,
            recall=negative.recall,
            f1=negative.f1,
            support=negative.support_positive,
        ),
        PerClassMetrics(
            label=ResearchLabel.CONSTRUCTED_PHISHING_LIKE,
            precision=positive.precision,
            recall=positive.recall,
            f1=positive.f1,
            support=positive.support_positive,
        ),
    )


def _source_family_metrics(
    records: tuple[IngestedRecord, ...],
    predicted: list[int],
) -> dict[str, BinaryMetrics]:
    grouped: dict[str, list[tuple[int, int]]] = defaultdict(list)
    for record, actual in zip(records, predicted, strict=True):
        grouped[record.source_id].append((record.label.binary_value, actual))
    return {
        source: binary_classification_metrics(
            [item[0] for item in values],
            [item[1] for item in values],
        )
        for source, values in sorted(grouped.items())
    }


def _risk_band(probability: float, config: ThresholdConfig) -> RiskLevel:
    if probability >= config.high_risk_minimum:
        return RiskLevel.HIGH_RISK
    if probability >= config.caution_minimum:
        return RiskLevel.CAUTION
    return RiskLevel.LOW_RISK

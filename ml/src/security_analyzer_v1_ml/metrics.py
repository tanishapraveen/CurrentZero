"""One deterministic binary metric implementation shared by all baselines."""

from collections.abc import Sequence

from pydantic import BaseModel, ConfigDict, Field


class MetricValidationError(ValueError):
    """Raised when metric inputs are incomplete or incompatible."""


class ConfusionMatrix(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    true_negative: int = Field(ge=0)
    false_positive: int = Field(ge=0)
    false_negative: int = Field(ge=0)
    true_positive: int = Field(ge=0)


class BinaryMetrics(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    confusion_matrix: ConfusionMatrix
    precision: float = Field(ge=0, le=1)
    recall: float = Field(ge=0, le=1)
    f1: float = Field(ge=0, le=1)
    false_positive_rate: float = Field(ge=0, le=1)
    false_negative_rate: float = Field(ge=0, le=1)
    support_negative: int = Field(ge=0)
    support_positive: int = Field(ge=0)


def binary_classification_metrics(
    expected: Sequence[int],
    predicted: Sequence[int],
) -> BinaryMetrics:
    if not expected or len(expected) != len(predicted):
        raise MetricValidationError("Metric inputs must be non-empty and equal length")
    if any(value not in {0, 1} for value in (*expected, *predicted)):
        raise MetricValidationError("Binary metrics accept only zero and one")

    paired = tuple(zip(expected, predicted, strict=True))
    true_negative = sum(e == 0 and p == 0 for e, p in paired)
    false_positive = sum(e == 0 and p == 1 for e, p in paired)
    false_negative = sum(e == 1 and p == 0 for e, p in paired)
    true_positive = sum(e == 1 and p == 1 for e, p in paired)
    precision = _safe_ratio(true_positive, true_positive + false_positive)
    recall = _safe_ratio(true_positive, true_positive + false_negative)
    f1 = _safe_ratio(2 * precision * recall, precision + recall)
    return BinaryMetrics(
        confusion_matrix=ConfusionMatrix(
            true_negative=true_negative,
            false_positive=false_positive,
            false_negative=false_negative,
            true_positive=true_positive,
        ),
        precision=precision,
        recall=recall,
        f1=f1,
        false_positive_rate=_safe_ratio(false_positive, false_positive + true_negative),
        false_negative_rate=_safe_ratio(false_negative, false_negative + true_positive),
        support_negative=true_negative + false_positive,
        support_positive=true_positive + false_negative,
    )


def _safe_ratio(numerator: float, denominator: float) -> float:
    return numerator / denominator if denominator else 0.0

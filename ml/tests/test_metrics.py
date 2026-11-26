"""Independent metric calculation regression tests."""

import pytest

from security_analyzer_v1_ml.metrics import (
    MetricValidationError,
    binary_classification_metrics,
)


def test_binary_metrics_match_hand_calculation() -> None:
    metrics = binary_classification_metrics(
        [0, 0, 0, 1, 1, 1],
        [0, 1, 0, 1, 0, 1],
    )

    assert metrics.confusion_matrix.model_dump() == {
        "true_negative": 2,
        "false_positive": 1,
        "false_negative": 1,
        "true_positive": 2,
    }
    assert metrics.precision == pytest.approx(2 / 3)
    assert metrics.recall == pytest.approx(2 / 3)
    assert metrics.f1 == pytest.approx(2 / 3)
    assert metrics.false_positive_rate == pytest.approx(1 / 3)
    assert metrics.false_negative_rate == pytest.approx(1 / 3)


def test_zero_denominators_are_reported_as_zero() -> None:
    metrics = binary_classification_metrics([0, 0], [0, 0])

    assert metrics.precision == 0
    assert metrics.recall == 0
    assert metrics.f1 == 0
    assert metrics.false_positive_rate == 0
    assert metrics.false_negative_rate == 0


@pytest.mark.parametrize(
    ("expected", "predicted"),
    [
        ([], []),
        ([0], []),
        ([2], [1]),
        ([1], [-1]),
    ],
)
def test_invalid_metric_inputs_fail_closed(
    expected: list[int],
    predicted: list[int],
) -> None:
    with pytest.raises(MetricValidationError):
        binary_classification_metrics(expected, predicted)

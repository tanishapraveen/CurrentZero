"""Experiment configuration validation tests."""

from pathlib import Path

import pytest

from security_analyzer_v1_ml.config import (
    ExperimentConfigError,
    load_experiment_config,
)

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = REPOSITORY_ROOT / "ml" / "configs" / "synthetic_pipeline.toml"


def test_checked_in_experiment_configuration_is_explicit_and_reproducible() -> None:
    config = load_experiment_config(CONFIG_PATH)

    assert config.experiment_id == "synthetic-pipeline-verification-1.0.0"
    assert config.thread_count == 1
    assert config.logistic.solver == "liblinear"
    assert config.tree.max_depth == 3
    assert config.tree.min_samples_leaf == 2
    assert config.selection_tie_priority[0] == "transparent_logistic"
    assert config.experiment_timestamp.isoformat() == "2026-07-29T00:00:00+00:00"


@pytest.mark.parametrize(
    "contents",
    [
        "not = [valid",
        'experiment_id = "missing-required-fields"',
        "\xff",
    ],
)
def test_invalid_experiment_configuration_fails_closed(
    tmp_path: Path,
    contents: str,
) -> None:
    path = tmp_path / "invalid.toml"
    path.write_bytes(contents.encode("latin-1"))

    with pytest.raises(ExperimentConfigError, match="invalid"):
        load_experiment_config(path)


def test_missing_configuration_fails_closed(tmp_path: Path) -> None:
    with pytest.raises(ExperimentConfigError, match="invalid"):
        load_experiment_config(tmp_path / "missing.toml")


@pytest.mark.parametrize(
    ("original", "replacement", "expected_cause"),
    [
        (
            "high_risk_minimum = 0.70",
            "high_risk_minimum = 0.30",
            "High Risk threshold must exceed Caution threshold",
        ),
        (
            "threshold_grid = [0.10, 0.25, 0.50, 0.75, 0.90]",
            "threshold_grid = [0.00, 0.25, 0.50, 0.75, 0.90]",
            "Evaluation thresholds must be inside zero and one",
        ),
        (
            "threshold_grid = [0.10, 0.25, 0.50, 0.75, 0.90]",
            "threshold_grid = [0.10, 0.25, 0.25, 0.75, 0.90]",
            "Evaluation thresholds must be unique and increasing",
        ),
        (
            'selection_tie_priority = ["transparent_logistic", "constrained_tree"]',
            'selection_tie_priority = ["transparent_logistic", "transparent_logistic"]',
            "Selection priority must include each candidate once",
        ),
    ],
)
def test_experiment_configuration_rejects_unsafe_research_policy_values(
    tmp_path: Path,
    original: str,
    replacement: str,
    expected_cause: str,
) -> None:
    contents = CONFIG_PATH.read_text(encoding="utf-8")
    assert original in contents
    path = tmp_path / "unsafe-policy.toml"
    path.write_text(contents.replace(original, replacement), encoding="utf-8")

    with pytest.raises(ExperimentConfigError, match="invalid") as caught:
        load_experiment_config(path)

    assert caught.value.__cause__ is not None
    assert expected_cause in str(caught.value.__cause__)

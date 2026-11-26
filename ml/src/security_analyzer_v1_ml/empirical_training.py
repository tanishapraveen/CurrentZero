"""Validation-only empirical URL training, diagnostics, and calibration."""

import argparse
import hashlib
import json
import math
import os
import random
import sqlite3
import struct
import time
from collections import Counter, defaultdict
from contextlib import closing
from dataclasses import asdict, dataclass
from pathlib import Path
from statistics import median
from typing import Any, Literal, Protocol, cast

import numpy as np
from numpy.typing import NDArray
from security_analyzer_v1.analysis.url.predictor import (
    DevelopmentRiskBand,
    DevelopmentRulePredictor,
)
from security_analyzer_v1.analysis.url.vector import (
    URL_FEATURE_NAMES,
    URL_PREPROCESSING_VERSION,
    UrlFeatureVector,
)
from security_analyzer_v1.modeling.json_io import canonical_json_bytes
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score, roc_curve
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from threadpoolctl import threadpool_limits

from security_analyzer_v1_ml.empirical_config import (
    EmpiricalExperimentConfig,
    load_empirical_config,
    repository_path,
)
from security_analyzer_v1_ml.empirical_splits import EmpiricalSplitName

FloatMatrix = NDArray[np.float64]
FloatVector = NDArray[np.float64]
IntVector = NDArray[np.int64]
CandidateFamily = Literal[
    "standardized_logistic", "constrained_tree", "bounded_random_forest"
]
ClassWeightName = Literal["ordinary", "balanced"]

ROW_RANDOM_DIAGNOSTIC_LABEL = (
    "LEAKAGE-INFLATION DIAGNOSTIC — NOT VALID MODEL PERFORMANCE"
)


class EmpiricalTrainingError(RuntimeError):
    """Raised when training could touch sealed data or produce invalid evidence."""


class ProbabilityEstimator(Protocol):
    def predict_proba(self, values: FloatMatrix) -> FloatMatrix: ...


@dataclass(frozen=True, slots=True)
class MetricPoint:
    threshold: float
    precision: float
    recall: float
    f1: float
    false_positive_rate: float
    false_negative_rate: float
    true_positive: int
    false_positive: int
    true_negative: int
    false_negative: int


@dataclass(frozen=True, slots=True)
class CandidateReport:
    candidate_id: str
    family: str
    class_weight: str
    hyperparameters: dict[str, str | int | float]
    probabilistic: bool
    pr_auc: float | None
    roc_auc: float | None
    provisional_operating_point: MetricPoint
    operating_curve: tuple[MetricPoint, ...]
    training_seconds: float
    median_inference_ms_per_1000: float
    artifact_size_estimate_bytes: int


@dataclass(frozen=True, slots=True)
class CalibrationQuality:
    support: int
    phishing_verified: int
    legitimate_reference: int
    brier_score: float
    log_loss: float
    expected_calibration_error: float
    class_conditional_brier: dict[str, float]
    reliability_bins: tuple[dict[str, float | int | None], ...]


@dataclass(frozen=True, slots=True)
class CalibrationReport:
    method: str
    coefficient: float
    intercept: float
    calibration_set_apparent_quality: CalibrationQuality
    validation_quality_after_calibration: CalibrationQuality
    calibration_independent_groups: int
    calibration_groups_per_class: dict[str, int]
    isotonic_support_threshold: int
    isotonic_support_met: bool
    isotonic_used: bool


@dataclass(frozen=True, slots=True)
class GroupUncertainty:
    method: str
    replicates: int
    recall_interval_95: tuple[float, float]
    false_positive_rate_interval_95: tuple[float, float]


@dataclass(frozen=True, slots=True)
class AblationResult:
    name: str
    removed_features: tuple[str, ...]
    pr_auc: float
    pr_auc_change: float
    operating_point: MetricPoint


@dataclass(frozen=True, slots=True)
class EmpiricalTrainingReport:
    report_version: str
    experiment_id: str
    config_digest: str
    split_digest: str
    selection_rule: str
    candidate_reports: tuple[CandidateReport, ...]
    development_policy_report: CandidateReport
    recommended_candidate_id: str
    recommendation_status: str
    recommendation_reason: str
    calibrated_validation_operating_point: MetricPoint
    calibrated_validation_curve: tuple[MetricPoint, ...]
    calibration: CalibrationReport
    group_uncertainty: GroupUncertainty
    source_shortcut_diagnostics: dict[str, Any]
    ablations: tuple[AblationResult, ...]
    row_random_diagnostic_label: str
    row_random_diagnostic: dict[str, Any]
    proposed_frozen_gates: dict[str, Any]
    final_test_sealed: bool
    final_test_metrics_present: bool
    calibrated_probability_is_product_confidence: bool
    limitations: tuple[str, ...]
    total_training_seconds: float


@dataclass(slots=True)
class PartitionArrays:
    values: FloatMatrix
    labels: IntVector
    record_ids: list[str]
    group_ids: list[str]


@dataclass(slots=True)
class FittedModel:
    family: CandidateFamily
    class_weight: ClassWeightName
    hyperparameters: dict[str, str | int | float]
    estimator: ProbabilityEstimator
    scaler: StandardScaler | None
    feature_indices: NDArray[np.int64]

    def scores(self, values: FloatMatrix) -> FloatVector:
        selected = values[:, self.feature_indices]
        if self.scaler is not None:
            selected = cast(FloatMatrix, self.scaler.transform(selected))
        probabilities = self.estimator.predict_proba(selected)
        if probabilities.shape != (len(values), 2):
            raise EmpiricalTrainingError("Candidate returned an invalid score shape")
        scores = np.asarray(probabilities[:, 1], dtype=np.float64)
        if not np.all(np.isfinite(scores)) or np.any(scores < 0) or np.any(scores > 1):
            raise EmpiricalTrainingError("Candidate returned invalid probabilities")
        return scores


def run_pre_final_training(
    *, repository_root: Path, config_path: Path
) -> EmpiricalTrainingReport:
    config = load_empirical_config(config_path)
    _configure_reproducibility(config)
    work = repository_path(repository_root, config.work_directory)
    run_directory = repository_path(repository_root, config.run_directory)
    partition_path = work / "supervised-partitions.sqlite3"
    split_summary_path = work / "split-summary.json"
    if not partition_path.is_file() or not split_summary_path.is_file():
        raise EmpiricalTrainingError("Leakage-safe partitions are required")
    split_summary = json.loads(split_summary_path.read_text(encoding="ascii"))
    if not split_summary.get("final_test_sealed"):
        raise EmpiricalTrainingError("Final test must be sealed before model selection")
    if split_summary.get("config_digest") != config.digest:
        raise EmpiricalTrainingError("Training and split configuration digests differ")
    run_directory.mkdir(parents=True, exist_ok=True)
    arrays_root = work / "arrays"
    train = _materialize_partition(
        partition_path, EmpiricalSplitName.TRAIN, arrays_root, len(URL_FEATURE_NAMES)
    )
    validation = _materialize_partition(
        partition_path,
        EmpiricalSplitName.VALIDATION,
        arrays_root,
        len(URL_FEATURE_NAMES),
    )
    calibration = _materialize_partition(
        partition_path,
        EmpiricalSplitName.CALIBRATION,
        arrays_root,
        len(URL_FEATURE_NAMES),
    )
    for split_name, values in (
        ("training", train),
        ("validation", validation),
        ("calibration", calibration),
    ):
        _validate_partition(split_name, values)

    started = time.perf_counter()
    candidate_reports = []
    specifications = _candidate_specifications(config)
    for family, weight, parameters in specifications:
        fitted, training_seconds = _fit_model(
            family=family,
            class_weight=weight,
            parameters=parameters,
            values=train.values,
            labels=train.labels,
            seed=config.seed,
            feature_indices=np.arange(len(URL_FEATURE_NAMES), dtype=np.int64),
        )
        scores = fitted.scores(validation.values)
        candidate_reports.append(
            _candidate_report(
                fitted=fitted,
                scores=scores,
                expected=validation.labels,
                config=config,
                training_seconds=training_seconds,
                latency_values=validation.values,
            )
        )
    policy_report = _development_policy_report(validation, config)
    selected_report, reason = _select_candidate(tuple(candidate_reports), config)
    selected_spec = next(
        item
        for item in specifications
        if _candidate_id(*item) == selected_report.candidate_id
    )
    selected, _ = _fit_model(
        family=selected_spec[0],
        class_weight=selected_spec[1],
        parameters=selected_spec[2],
        values=train.values,
        labels=train.labels,
        seed=config.seed,
        feature_indices=np.arange(len(URL_FEATURE_NAMES), dtype=np.int64),
    )
    calibration_scores = selected.scores(calibration.values)
    calibrator = _fit_platt(
        calibration_scores,
        calibration.labels,
        seed=config.seed,
    )
    calibrated_calibration = _apply_platt(calibrator, calibration_scores)
    raw_validation_scores = selected.scores(validation.values)
    calibrated_validation = _apply_platt(calibrator, raw_validation_scores)
    calibrated_curve = _operating_curve(
        calibration=calibrated_validation, expected=validation.labels
    )
    calibrated_point = _choose_operating_point(
        validation.labels,
        calibrated_validation,
        recall_goal=config.selection.provisional_phishing_recall_goal,
        fpr_goal=config.selection.provisional_benign_fpr_goal,
    )
    group_counts = _groups_per_class(calibration)
    calibration_report = CalibrationReport(
        method=config.calibration.default_method,
        coefficient=float(calibrator.coef_[0, 0]),
        intercept=float(calibrator.intercept_[0]),
        calibration_set_apparent_quality=_calibration_quality(
            calibration.labels,
            calibrated_calibration,
            bins=config.calibration.reliability_bins,
        ),
        validation_quality_after_calibration=_calibration_quality(
            validation.labels,
            calibrated_validation,
            bins=config.calibration.reliability_bins,
        ),
        calibration_independent_groups=len(set(calibration.group_ids)),
        calibration_groups_per_class=group_counts,
        isotonic_support_threshold=(
            config.calibration.isotonic_minimum_independent_groups_per_class
        ),
        isotonic_support_met=all(
            value >= config.calibration.isotonic_minimum_independent_groups_per_class
            for value in group_counts.values()
        ),
        isotonic_used=False,
    )
    uncertainty = _group_bootstrap_uncertainty(
        validation.labels,
        calibrated_validation,
        validation.group_ids,
        threshold=calibrated_point.threshold,
        seed=config.seed,
    )
    diagnostics = _source_shortcut_diagnostics(partition_path)
    ablations = _run_ablations(
        selected=selected,
        selected_report=selected_report,
        train=train,
        validation=validation,
        config=config,
    )
    row_random = _row_random_diagnostic(
        selected=selected,
        train=train,
        validation=validation,
        config=config,
    )
    shortcut_blocked = bool(diagnostics["material_source_shortcut_risk"])
    if shortcut_blocked:
        reason += (
            " This remains a conditional research comparison only: material "
            "single-source formatting shortcuts block artifact approval."
        )
    gates = _proposed_gates(
        calibrated_point,
        uncertainty,
        source_shortcut_blocked=shortcut_blocked,
    )
    report = EmpiricalTrainingReport(
        report_version="empirical-url-pre-final-report-1.0.0",
        experiment_id=config.experiment_id,
        config_digest=config.digest,
        split_digest=str(split_summary["split_digest"]),
        selection_rule=(
            "Apply provisional recall/FPR feasibility, then PR-AUC; prefer the "
            "simpler eligible family within the configured material difference."
        ),
        candidate_reports=tuple(candidate_reports),
        development_policy_report=policy_report,
        recommended_candidate_id=selected_report.candidate_id,
        recommendation_status=(
            "CONDITIONAL_RESEARCH_COMPARISON_ONLY_SOURCE_SHORTCUT_BLOCK"
            if shortcut_blocked
            else "PROVISIONAL_RESEARCH_CANDIDATE_PENDING_FINAL_TEST"
        ),
        recommendation_reason=reason,
        calibrated_validation_operating_point=calibrated_point,
        calibrated_validation_curve=calibrated_curve,
        calibration=calibration_report,
        group_uncertainty=uncertainty,
        source_shortcut_diagnostics=diagnostics,
        ablations=ablations,
        row_random_diagnostic_label=ROW_RANDOM_DIAGNOSTIC_LABEL,
        row_random_diagnostic=row_random,
        proposed_frozen_gates=gates,
        final_test_sealed=True,
        final_test_metrics_present=False,
        calibrated_probability_is_product_confidence=False,
        limitations=(
            "Temporal generalization was not empirically established from PhiUSIIL.",
            "PhiUSIIL is a single source, so held-source-out stability is unavailable.",
            (
                "Source labels are publisher-provided and were not independently "
                "reverified."
            ),
            (
                "Calibration-set quality after fitting is apparent fit quality, "
                "not a final-test estimate."
            ),
            (
                "No final-test row was loaded or scored; all numerical gates "
                "remain proposals."
            ),
        ),
        total_training_seconds=time.perf_counter() - started,
    )
    report_payload = canonical_json_bytes(asdict(report))
    (run_directory / "pre-final-report.json").write_bytes(report_payload)
    artifact_payload = canonical_json_bytes(
        _safe_research_artifact(selected, calibrator, config, split_summary)
    )
    (run_directory / "recommended-research-candidate.json").write_bytes(
        artifact_payload
    )
    scientific_report_payload = _scientific_report_payload(report)
    (run_directory / "reproducibility-digests.json").write_bytes(
        canonical_json_bytes(
            {
                "scientific_report_sha256": hashlib.sha256(
                    scientific_report_payload
                ).hexdigest(),
                "operational_report_sha256": hashlib.sha256(report_payload).hexdigest(),
                "research_candidate_sha256": hashlib.sha256(
                    artifact_payload
                ).hexdigest(),
                "config_digest": config.digest,
                "split_digest": split_summary["split_digest"],
                "final_test_unseal_event": None,
                "operational_fields_excluded_from_scientific_digest": [
                    "candidate_reports[].training_seconds",
                    "candidate_reports[].median_inference_ms_per_1000",
                    "development_policy_report.training_seconds",
                    "development_policy_report.median_inference_ms_per_1000",
                    "total_training_seconds",
                ],
            }
        )
    )
    return report


def _configure_reproducibility(config: EmpiricalExperimentConfig) -> None:
    random.seed(config.seed)
    np.random.seed(config.seed)
    for name in (
        "OMP_NUM_THREADS",
        "OPENBLAS_NUM_THREADS",
        "MKL_NUM_THREADS",
        "NUMEXPR_NUM_THREADS",
    ):
        os.environ[name] = str(config.thread_count)


def _materialize_partition(
    database_path: Path,
    split: EmpiricalSplitName,
    arrays_root: Path,
    feature_count: int,
) -> PartitionArrays:
    if split is EmpiricalSplitName.FINAL_TEST:
        raise EmpiricalTrainingError("Final-test arrays cannot be materialized")
    arrays_root.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(database_path)) as database:
        count = int(
            database.execute(
                "SELECT COUNT(*) FROM records WHERE split = ?", (split.value,)
            ).fetchone()[0]
        )
        if count < 1:
            raise EmpiricalTrainingError(f"{split.value} partition is empty")
        values_path = arrays_root / f"{split.value}-values.npy"
        labels_path = arrays_root / f"{split.value}-labels.npy"
        values = np.lib.format.open_memmap(
            values_path,
            mode="w+",
            dtype=np.float64,
            shape=(count, feature_count),
        )
        labels = np.lib.format.open_memmap(
            labels_path,
            mode="w+",
            dtype=np.int64,
            shape=(count,),
        )
        record_ids: list[str] = []
        group_ids: list[str] = []
        for index, (record_id, group_id, label, features) in enumerate(
            database.execute(
                """SELECT record_id, group_id, label, features FROM records
                   WHERE split = ? ORDER BY record_id""",
                (split.value,),
            )
        ):
            unpacked = struct.unpack(f"<{feature_count}d", features)
            values[index] = unpacked
            labels[index] = int(label)
            record_ids.append(str(record_id))
            group_ids.append(str(group_id))
        values.flush()
        labels.flush()
    return PartitionArrays(
        values=cast(FloatMatrix, values),
        labels=cast(IntVector, labels),
        record_ids=record_ids,
        group_ids=group_ids,
    )


def _validate_partition(name: str, partition: PartitionArrays) -> None:
    if partition.values.shape != (len(partition.labels), len(URL_FEATURE_NAMES)):
        raise EmpiricalTrainingError(f"{name} feature shape is invalid")
    if set(partition.labels.tolist()) != {0, 1}:
        raise EmpiricalTrainingError(f"{name} must contain both classes")
    if not np.all(np.isfinite(partition.values)):
        raise EmpiricalTrainingError(f"{name} contains non-finite features")
    if len(set(partition.record_ids)) != len(partition.record_ids):
        raise EmpiricalTrainingError(f"{name} contains duplicate record IDs")


def _candidate_specifications(
    config: EmpiricalExperimentConfig,
) -> tuple[tuple[CandidateFamily, ClassWeightName, dict[str, str | int | float]], ...]:
    values: list[
        tuple[CandidateFamily, ClassWeightName, dict[str, str | int | float]]
    ] = []
    for weight in config.candidates.class_weights:
        typed_weight = weight
        for c_value in config.candidates.logistic_c:
            values.append(("standardized_logistic", typed_weight, {"c": c_value}))
        for depth in config.candidates.tree_max_depth:
            for leaf in config.candidates.tree_min_samples_leaf:
                values.append(
                    (
                        "constrained_tree",
                        typed_weight,
                        {"max_depth": depth, "min_samples_leaf": leaf},
                    )
                )
        for estimators in config.candidates.forest_estimators:
            for depth in config.candidates.forest_max_depth:
                for leaf in config.candidates.forest_min_samples_leaf:
                    values.append(
                        (
                            "bounded_random_forest",
                            typed_weight,
                            {
                                "n_estimators": estimators,
                                "max_depth": depth,
                                "min_samples_leaf": leaf,
                                "max_features": "sqrt",
                            },
                        )
                    )
    return tuple(values)


def _fit_model(
    *,
    family: CandidateFamily,
    class_weight: ClassWeightName,
    parameters: dict[str, str | int | float],
    values: FloatMatrix,
    labels: IntVector,
    seed: int,
    feature_indices: NDArray[np.int64],
) -> tuple[FittedModel, float]:
    weight: str | None = None if class_weight == "ordinary" else "balanced"
    selected = values[:, feature_indices]
    scaler: StandardScaler | None = None
    started = time.perf_counter()
    with threadpool_limits(limits=1):
        if family == "standardized_logistic":
            scaler = StandardScaler(copy=True, with_mean=True, with_std=True)
            transformed = cast(FloatMatrix, scaler.fit_transform(selected))
            estimator: ProbabilityEstimator = LogisticRegression(
                C=float(parameters["c"]),
                class_weight=weight,
                max_iter=1000,
                random_state=seed,
                solver="lbfgs",
            )
            estimator.fit(transformed, labels)  # type: ignore[attr-defined]
        elif family == "constrained_tree":
            estimator = DecisionTreeClassifier(
                criterion="gini",
                max_depth=int(parameters["max_depth"]),
                min_samples_leaf=int(parameters["min_samples_leaf"]),
                class_weight=weight,
                random_state=seed,
            )
            estimator.fit(selected, labels)  # type: ignore[attr-defined]
        elif family == "bounded_random_forest":
            estimator = RandomForestClassifier(
                n_estimators=int(parameters["n_estimators"]),
                max_depth=int(parameters["max_depth"]),
                min_samples_leaf=int(parameters["min_samples_leaf"]),
                max_features=str(parameters["max_features"]),
                class_weight=weight,
                random_state=seed,
                n_jobs=1,
            )
            estimator.fit(selected, labels)  # type: ignore[attr-defined]
        else:
            raise EmpiricalTrainingError("Unapproved candidate family")
    return (
        FittedModel(
            family=family,
            class_weight=class_weight,
            hyperparameters=parameters,
            estimator=estimator,
            scaler=scaler,
            feature_indices=feature_indices,
        ),
        time.perf_counter() - started,
    )


def _candidate_report(
    *,
    fitted: FittedModel,
    scores: FloatVector,
    expected: IntVector,
    config: EmpiricalExperimentConfig,
    training_seconds: float,
    latency_values: FloatMatrix,
) -> CandidateReport:
    return CandidateReport(
        candidate_id=_candidate_id(
            fitted.family, fitted.class_weight, fitted.hyperparameters
        ),
        family=fitted.family,
        class_weight=fitted.class_weight,
        hyperparameters=fitted.hyperparameters,
        probabilistic=True,
        pr_auc=float(average_precision_score(expected, scores)),
        roc_auc=float(roc_auc_score(expected, scores)),
        provisional_operating_point=_choose_operating_point(
            expected,
            scores,
            recall_goal=config.selection.provisional_phishing_recall_goal,
            fpr_goal=config.selection.provisional_benign_fpr_goal,
        ),
        operating_curve=_operating_curve(calibration=scores, expected=expected),
        training_seconds=training_seconds,
        median_inference_ms_per_1000=_latency_estimate(fitted, latency_values),
        artifact_size_estimate_bytes=len(
            canonical_json_bytes(_safe_model_parameters(fitted))
        ),
    )


def _development_policy_report(
    validation: PartitionArrays, config: EmpiricalExperimentConfig
) -> CandidateReport:
    predictor = DevelopmentRulePredictor()
    predictions = []
    for values in validation.values:
        vector = UrlFeatureVector(
            schema_version=config.feature_schema_version,
            preprocessing_version=URL_PREPROCESSING_VERSION,
            names=URL_FEATURE_NAMES,
            values=tuple(float(value) for value in values),
        )
        band = predictor.predict(vector).band
        predictions.append(int(band is not DevelopmentRiskBand.LOW))
    scores = np.asarray(predictions, dtype=np.float64)
    point = _metric_point(validation.labels, scores, 0.5)
    return CandidateReport(
        candidate_id="deterministic_development_policy",
        family="deterministic_development_policy",
        class_weight="not_applicable",
        hyperparameters={"version": predictor.version},
        probabilistic=False,
        pr_auc=None,
        roc_auc=None,
        provisional_operating_point=point,
        operating_curve=(point,),
        training_seconds=0.0,
        median_inference_ms_per_1000=0.0,
        artifact_size_estimate_bytes=0,
    )


def _select_candidate(
    reports: tuple[CandidateReport, ...], config: EmpiricalExperimentConfig
) -> tuple[CandidateReport, str]:
    eligible = [
        report
        for report in reports
        if report.provisional_operating_point.recall
        >= config.selection.provisional_phishing_recall_goal
        and report.provisional_operating_point.false_positive_rate
        <= config.selection.provisional_benign_fpr_goal
    ]
    pool = eligible or list(reports)
    best_pr_auc = max(cast(float, report.pr_auc) for report in pool)
    materially_equivalent = [
        report
        for report in pool
        if best_pr_auc - cast(float, report.pr_auc)
        <= config.selection.material_pr_auc_difference
    ]
    complexity = {
        "standardized_logistic": 0,
        "constrained_tree": 1,
        "bounded_random_forest": 2,
    }
    selected = min(
        materially_equivalent,
        key=lambda report: (
            complexity[report.family],
            -report.provisional_operating_point.recall,
            report.provisional_operating_point.false_positive_rate,
            -cast(float, report.pr_auc),
            report.artifact_size_estimate_bytes,
            report.candidate_id,
        ),
    )
    eligibility_text = (
        "met both provisional operating goals"
        if eligible
        else (
            "no candidate met both provisional goals; this is a constrained "
            "recommendation"
        )
    )
    reason = (
        f"{selected.family} {eligibility_text}; it was within "
        f"{config.selection.material_pr_auc_difference:.3f} PR-AUC of the best "
        "candidate in its comparison pool and won the predeclared simplicity tie-break."
    )
    return selected, reason


def _fit_platt(
    scores: FloatVector, labels: IntVector, *, seed: int
) -> LogisticRegression:
    if set(labels.tolist()) != {0, 1}:
        raise EmpiricalTrainingError("Calibration split must contain both classes")
    clipped = np.clip(scores, 1e-8, 1 - 1e-8)
    logits = np.log(clipped / (1 - clipped)).reshape(-1, 1)
    calibrator = LogisticRegression(
        C=1.0,
        class_weight=None,
        max_iter=1000,
        random_state=seed,
        solver="lbfgs",
    )
    with threadpool_limits(limits=1):
        calibrator.fit(logits, labels)
    return calibrator


def _apply_platt(calibrator: LogisticRegression, scores: FloatVector) -> FloatVector:
    clipped = np.clip(scores, 1e-8, 1 - 1e-8)
    logits = np.log(clipped / (1 - clipped)).reshape(-1, 1)
    return np.asarray(calibrator.predict_proba(logits)[:, 1], dtype=np.float64)


def _operating_curve(
    *, calibration: FloatVector, expected: IntVector
) -> tuple[MetricPoint, ...]:
    thresholds = tuple(float(value) for value in np.linspace(0.05, 0.95, 19))
    return tuple(
        _metric_point(expected, calibration, threshold) for threshold in thresholds
    )


def _choose_operating_point(
    expected: IntVector,
    scores: FloatVector,
    *,
    recall_goal: float,
    fpr_goal: float,
) -> MetricPoint:
    fpr_values, recall_values, thresholds = roc_curve(expected, scores)
    points = [
        _metric_point(expected, scores, float(threshold))
        for fpr, recall, threshold in zip(
            fpr_values, recall_values, thresholds, strict=True
        )
        if math.isfinite(float(threshold)) and 0 <= threshold <= 1
    ]
    feasible = [
        point
        for point in points
        if point.recall >= recall_goal and point.false_positive_rate <= fpr_goal
    ]
    if feasible:
        return max(feasible, key=lambda item: (item.threshold, item.f1))
    return max(
        points,
        key=lambda item: (
            item.recall - max(0.0, item.false_positive_rate - fpr_goal),
            item.f1,
            item.threshold,
        ),
    )


def _metric_point(
    expected: IntVector, scores: FloatVector, threshold: float
) -> MetricPoint:
    predicted = scores >= threshold
    positive = expected == 1
    negative = ~positive
    true_positive = int(np.sum(predicted & positive))
    false_positive = int(np.sum(predicted & negative))
    true_negative = int(np.sum(~predicted & negative))
    false_negative = int(np.sum(~predicted & positive))
    precision = _ratio(true_positive, true_positive + false_positive)
    recall = _ratio(true_positive, true_positive + false_negative)
    return MetricPoint(
        threshold=threshold,
        precision=precision,
        recall=recall,
        f1=_ratio(2 * precision * recall, precision + recall),
        false_positive_rate=_ratio(false_positive, false_positive + true_negative),
        false_negative_rate=_ratio(false_negative, false_negative + true_positive),
        true_positive=true_positive,
        false_positive=false_positive,
        true_negative=true_negative,
        false_negative=false_negative,
    )


def _calibration_quality(
    expected: IntVector, probabilities: FloatVector, *, bins: int
) -> CalibrationQuality:
    labels = np.asarray(expected, dtype=np.float64)
    clipped = np.clip(probabilities, 1e-15, 1 - 1e-15)
    brier = float(np.mean((probabilities - labels) ** 2))
    log_loss = float(
        -np.mean(labels * np.log(clipped) + (1 - labels) * np.log(1 - clipped))
    )
    reliability = []
    ece = 0.0
    for index in range(bins):
        lower = index / bins
        upper = (index + 1) / bins
        selected = (
            (probabilities >= lower) & (probabilities <= upper)
            if index == bins - 1
            else (probabilities >= lower) & (probabilities < upper)
        )
        count = int(np.sum(selected))
        mean_probability = float(np.mean(probabilities[selected])) if count else None
        observed_rate = float(np.mean(labels[selected])) if count else None
        if count and mean_probability is not None and observed_rate is not None:
            ece += count / len(labels) * abs(mean_probability - observed_rate)
        reliability.append(
            {
                "lower": lower,
                "upper": upper,
                "count": count,
                "mean_probability": mean_probability,
                "observed_positive_rate": observed_rate,
            }
        )
    return CalibrationQuality(
        support=len(labels),
        phishing_verified=int(np.sum(expected == 1)),
        legitimate_reference=int(np.sum(expected == 0)),
        brier_score=brier,
        log_loss=log_loss,
        expected_calibration_error=ece,
        class_conditional_brier={
            "phishing_verified": float(
                np.mean((probabilities[expected == 1] - 1) ** 2)
            ),
            "legitimate_reference": float(np.mean(probabilities[expected == 0] ** 2)),
        },
        reliability_bins=tuple(reliability),
    )


def _groups_per_class(partition: PartitionArrays) -> dict[str, int]:
    groups: dict[int, set[str]] = defaultdict(set)
    for label, group_id in zip(partition.labels, partition.group_ids, strict=True):
        groups[int(label)].add(group_id)
    return {
        "phishing_verified": len(groups[1]),
        "legitimate_reference": len(groups[0]),
    }


def _group_bootstrap_uncertainty(
    expected: IntVector,
    scores: FloatVector,
    group_ids: list[str],
    *,
    threshold: float,
    seed: int,
    replicates: int = 500,
) -> GroupUncertainty:
    grouped: dict[str, list[int]] = defaultdict(list)
    for index, group_id in enumerate(group_ids):
        grouped[group_id].append(index)
    groups = sorted(grouped)
    if len(groups) < 2:
        raise EmpiricalTrainingError("Group bootstrap needs independent groups")
    generator = np.random.default_rng(seed)
    recalls = []
    false_positive_rates = []
    for _ in range(replicates):
        selected_groups = generator.choice(groups, size=len(groups), replace=True)
        selected_indices = np.asarray(
            [index for group in selected_groups for index in grouped[str(group)]],
            dtype=np.int64,
        )
        point = _metric_point(
            expected[selected_indices], scores[selected_indices], threshold
        )
        recalls.append(point.recall)
        false_positive_rates.append(point.false_positive_rate)
    return GroupUncertainty(
        method="deterministic group bootstrap percentile interval",
        replicates=replicates,
        recall_interval_95=(
            float(np.quantile(recalls, 0.025)),
            float(np.quantile(recalls, 0.975)),
        ),
        false_positive_rate_interval_95=(
            float(np.quantile(false_positive_rates, 0.025)),
            float(np.quantile(false_positive_rates, 0.975)),
        ),
    )


def _source_shortcut_diagnostics(partition_path: Path) -> dict[str, Any]:
    sums = {0: np.zeros(len(URL_FEATURE_NAMES)), 1: np.zeros(len(URL_FEATURE_NAMES))}
    counts = Counter[int]()
    tlds: dict[int, Counter[str]] = {0: Counter(), 1: Counter()}
    domains: dict[int, Counter[str]] = {0: Counter(), 1: Counter()}
    with closing(sqlite3.connect(partition_path)) as database:
        for label, features, domain, tld in database.execute(
            "SELECT label, features, registered_domain_digest, tld FROM records"
        ):
            label_value = int(label)
            vector = np.asarray(
                struct.unpack(f"<{len(URL_FEATURE_NAMES)}d", features),
                dtype=np.float64,
            )
            sums[label_value] += vector
            counts[label_value] += 1
            tlds[label_value][str(tld)] += 1
            domains[label_value][str(domain)] += 1
    feature_means = {
        name: {
            "legitimate_reference": float(sums[0][index] / counts[0]),
            "phishing_verified": float(sums[1][index] / counts[1]),
            "absolute_gap": float(
                abs(sums[1][index] / counts[1] - sums[0][index] / counts[0])
            ),
        }
        for index, name in enumerate(URL_FEATURE_NAMES)
    }
    concentration = {
        "legitimate_reference": max(domains[0].values(), default=0) / counts[0],
        "phishing_verified": max(domains[1].values(), default=0) / counts[1],
    }
    all_tlds = set(tlds[0]) | set(tlds[1])
    tld_total_variation = 0.5 * sum(
        abs(tlds[0][tld] / counts[0] - tlds[1][tld] / counts[1]) for tld in all_tlds
    )
    scheme_gap = feature_means["scheme_is_https"]["absolute_gap"]
    material_shortcut = bool(
        scheme_gap > 0.20
        or tld_total_variation > 0.20
        or concentration["phishing_verified"] > 0.05
    )
    return {
        "single_source": "UCI PhiUSIIL",
        "held_source_out_supported": False,
        "source_specific_formatting_artifacts": (
            "Only one source is present; scheme, assumed-scheme, URL length, "
            "path/query, TLD, brand, shortener, and token gaps are reported as "
            "possible collection shortcuts rather than phishing facts."
        ),
        "feature_means_by_source_label": feature_means,
        "registered_domain_top_one_concentration": concentration,
        "tld_distribution_total_variation": tld_total_variation,
        "unique_registered_domain_counts": {
            "legitimate_reference": len(domains[0]),
            "phishing_verified": len(domains[1]),
        },
        "top_tld_counts": {
            "legitimate_reference": tlds[0].most_common(15),
            "phishing_verified": tlds[1].most_common(15),
        },
        "used_assumed_scheme_explicitly_tested": True,
        "material_source_shortcut_risk": material_shortcut,
        "artifact_approval_blocked_by_source_shortcut": material_shortcut,
        "shortcut_risk_factors": {
            "scheme_is_https_absolute_gap": scheme_gap,
            "tld_distribution_total_variation": tld_total_variation,
            "phishing_top_domain_concentration": concentration["phishing_verified"],
        },
    }


def _run_ablations(
    *,
    selected: FittedModel,
    selected_report: CandidateReport,
    train: PartitionArrays,
    validation: PartitionArrays,
    config: EmpiricalExperimentConfig,
) -> tuple[AblationResult, ...]:
    groups = {
        "scheme_formatting": ("scheme_is_https", "used_assumed_scheme"),
        "used_assumed_scheme": ("used_assumed_scheme",),
        "mismatched_brand_count": ("mismatched_brand_count",),
        "is_known_shortener": ("is_known_shortener",),
        "suspicious_token_count": ("suspicious_token_count",),
        "path_query_derived": (
            "path_length",
            "query_length",
            "path_segment_count",
            "query_parameter_count",
            "has_unusual_path_separator",
        ),
    }
    baseline = cast(float, selected_report.pr_auc)
    results = []
    for name, removed in groups.items():
        retained = np.asarray(
            [
                index
                for index, feature in enumerate(URL_FEATURE_NAMES)
                if feature not in removed
            ],
            dtype=np.int64,
        )
        fitted, _ = _fit_model(
            family=selected.family,
            class_weight=selected.class_weight,
            parameters=selected.hyperparameters,
            values=train.values,
            labels=train.labels,
            seed=config.seed,
            feature_indices=retained,
        )
        scores = fitted.scores(validation.values)
        pr_auc = float(average_precision_score(validation.labels, scores))
        results.append(
            AblationResult(
                name=name,
                removed_features=removed,
                pr_auc=pr_auc,
                pr_auc_change=pr_auc - baseline,
                operating_point=_choose_operating_point(
                    validation.labels,
                    scores,
                    recall_goal=config.selection.provisional_phishing_recall_goal,
                    fpr_goal=config.selection.provisional_benign_fpr_goal,
                ),
            )
        )
    return tuple(results)


def _row_random_diagnostic(
    *,
    selected: FittedModel,
    train: PartitionArrays,
    validation: PartitionArrays,
    config: EmpiricalExperimentConfig,
) -> dict[str, Any]:
    values = np.vstack((train.values, validation.values))
    labels = np.concatenate((train.labels, validation.labels))
    train_values, diagnostic_values, train_labels, diagnostic_labels = train_test_split(
        values,
        labels,
        test_size=0.20,
        random_state=config.seed,
        stratify=labels,
        shuffle=True,
    )
    fitted, _ = _fit_model(
        family=selected.family,
        class_weight=selected.class_weight,
        parameters=selected.hyperparameters,
        values=cast(FloatMatrix, train_values),
        labels=cast(IntVector, train_labels),
        seed=config.seed,
        feature_indices=selected.feature_indices,
    )
    scores = fitted.scores(cast(FloatMatrix, diagnostic_values))
    return {
        "label": ROW_RANDOM_DIAGNOSTIC_LABEL,
        "uses_final_test": False,
        "ignores_duplicate_domain_near_duplicate_groups": True,
        "pr_auc": float(average_precision_score(diagnostic_labels, scores)),
        "roc_auc": float(roc_auc_score(diagnostic_labels, scores)),
        "operating_point": asdict(
            _choose_operating_point(
                cast(IntVector, diagnostic_labels),
                scores,
                recall_goal=config.selection.provisional_phishing_recall_goal,
                fpr_goal=config.selection.provisional_benign_fpr_goal,
            )
        ),
    }


def _proposed_gates(
    point: MetricPoint,
    uncertainty: GroupUncertainty,
    *,
    source_shortcut_blocked: bool,
) -> dict[str, Any]:
    recall_floor = max(0.90, math.floor(max(0.0, point.recall - 0.02) * 100) / 100)
    fpr_ceiling = min(
        0.05,
        max(
            0.01,
            math.ceil(min(1.0, point.false_positive_rate + 0.005) * 100) / 100,
        ),
    )
    return {
        "status": "PROPOSED_NOT_FROZEN_REQUIRES_HUMAN_APPROVAL",
        "proposed_minimum_phishing_recall": recall_floor,
        "proposed_maximum_legitimate_false_positive_rate": fpr_ceiling,
        "proposed_statistical_method": "95% group-bootstrap percentile intervals",
        "proposed_require_recall_interval_lower_bound_at_least": max(
            0.85, recall_floor - 0.02
        ),
        "proposed_require_fpr_interval_upper_bound_at_most": min(
            0.08, fpr_ceiling + 0.01
        ),
        "validation_observed_recall": point.recall,
        "validation_observed_fpr": point.false_positive_rate,
        "validation_group_uncertainty": asdict(uncertainty),
        "source_shortcut_must_be_resolved_before_artifact_approval": (
            source_shortcut_blocked
        ),
        "final_test_not_consulted": True,
    }


def _latency_estimate(fitted: FittedModel, values: FloatMatrix) -> float:
    sample = values[: min(len(values), 10_000)]
    measurements = []
    for _ in range(3):
        started = time.perf_counter()
        fitted.scores(sample)
        elapsed = time.perf_counter() - started
        measurements.append(elapsed * 1000 * (1000 / len(sample)))
    return median(measurements)


def _safe_model_parameters(fitted: FittedModel) -> dict[str, Any]:
    value: dict[str, Any] = {
        "family": fitted.family,
        "class_weight": fitted.class_weight,
        "hyperparameters": fitted.hyperparameters,
        "feature_names": [URL_FEATURE_NAMES[index] for index in fitted.feature_indices],
    }
    estimator = fitted.estimator
    if isinstance(estimator, LogisticRegression):
        if fitted.scaler is None:
            raise EmpiricalTrainingError("Logistic model lacks its scaler")
        value.update(
            {
                "means": fitted.scaler.mean_.tolist(),
                "scales": fitted.scaler.scale_.tolist(),
                "coefficients": estimator.coef_[0].tolist(),
                "intercept": float(estimator.intercept_[0]),
            }
        )
    elif isinstance(estimator, DecisionTreeClassifier):
        value["trees"] = [_safe_tree(estimator)]
    elif isinstance(estimator, RandomForestClassifier):
        value["trees"] = [_safe_tree(tree) for tree in estimator.estimators_]
    else:
        raise EmpiricalTrainingError("Unapproved estimator type")
    return value


def _safe_tree(tree: DecisionTreeClassifier) -> dict[str, Any]:
    return {
        "children_left": tree.tree_.children_left.tolist(),
        "children_right": tree.tree_.children_right.tolist(),
        "feature": tree.tree_.feature.tolist(),
        "threshold": tree.tree_.threshold.tolist(),
        "value": tree.tree_.value[:, 0, :].tolist(),
    }


def _safe_research_artifact(
    fitted: FittedModel,
    calibrator: LogisticRegression,
    config: EmpiricalExperimentConfig,
    split_summary: dict[str, Any],
) -> dict[str, Any]:
    return {
        "artifact_schema_version": "empirical-url-research-candidate-1.0.0",
        "approval_state": "research_only_pre_final_test",
        "experiment_id": config.experiment_id,
        "config_digest": config.digest,
        "split_digest": split_summary["split_digest"],
        "feature_schema_version": config.feature_schema_version,
        "model": _safe_model_parameters(fitted),
        "calibration": {
            "method": config.calibration.default_method,
            "coefficient": float(calibrator.coef_[0, 0]),
            "intercept": float(calibrator.intercept_[0]),
        },
        "final_test_consumed": False,
        "production_approved": False,
        "product_confidence": False,
    }


def _scientific_report_payload(report: EmpiricalTrainingReport) -> bytes:
    value = asdict(report)
    value.pop("total_training_seconds")
    for candidate in value["candidate_reports"]:
        candidate.pop("training_seconds")
        candidate.pop("median_inference_ms_per_1000")
    policy = value["development_policy_report"]
    policy.pop("training_seconds")
    policy.pop("median_inference_ms_per_1000")
    return canonical_json_bytes(value)


def _candidate_id(
    family: CandidateFamily,
    weight: ClassWeightName,
    parameters: dict[str, str | int | float],
) -> str:
    serialized = ",".join(f"{key}={parameters[key]}" for key in sorted(parameters))
    return f"{family}:{weight}:{serialized}"


def _ratio(numerator: float, denominator: float) -> float:
    return numerator / denominator if denominator else 0.0


def main() -> None:  # pragma: no cover - thin CLI exercised by checkpoint commands
    parser = argparse.ArgumentParser(
        description=(
            "Run empirical URL validation and calibration without final-test access."
        )
    )
    parser.add_argument("--repository-root", type=Path, default=Path.cwd())
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("ml/configs/empirical_phiusiil.toml"),
    )
    args = parser.parse_args()
    root = args.repository_root.resolve(strict=True)
    config_path = args.config if args.config.is_absolute() else root / args.config
    report = run_pre_final_training(repository_root=root, config_path=config_path)
    print(
        "pre_final_training_complete "
        f"recommended={report.recommended_candidate_id} "
        "final_test_sealed=true"
    )


if __name__ == "__main__":  # pragma: no cover - module entrypoint
    main()

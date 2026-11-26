"""Shortcut-controlled empirical URL diagnostics with sealed final tests."""

import argparse
import hashlib
import json
import os
import random
import sqlite3
import struct
import time
from collections import Counter, defaultdict
from contextlib import closing
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, cast

import numpy as np
from numpy.typing import NDArray
from security_analyzer_v1.analysis.url.vector import URL_FEATURE_NAMES
from security_analyzer_v1.modeling.json_io import canonical_json_bytes
from sklearn.metrics import average_precision_score, roc_auc_score

from security_analyzer_v1_ml.empirical_config import (
    EmpiricalExperimentConfig,
    load_empirical_config,
    repository_path,
)
from security_analyzer_v1_ml.empirical_remediation import (
    SCHEME_CONTROLLED_FEATURES,
    SCHEME_CONTROLLED_RESEARCH_VIEW,
    prepare_https_control_corpus,
)
from security_analyzer_v1_ml.empirical_splits import (
    EmpiricalSplitName,
    create_leakage_safe_splits,
)
from security_analyzer_v1_ml.empirical_training import (
    AblationResult,
    CalibrationReport,
    CandidateFamily,
    CandidateReport,
    ClassWeightName,
    FittedModel,
    GroupUncertainty,
    MetricPoint,
    PartitionArrays,
    _apply_platt,
    _calibration_quality,
    _candidate_id,
    _candidate_report,
    _candidate_specifications,
    _choose_operating_point,
    _development_policy_report,
    _fit_model,
    _fit_platt,
    _group_bootstrap_uncertainty,
    _groups_per_class,
    _materialize_partition,
    _metric_point,
    _operating_curve,
    _validate_partition,
)
from security_analyzer_v1_ml.network_guard import block_destination_network

FloatVector = NDArray[np.float64]
IntVector = NDArray[np.int64]

HTTPS_FULL_RESEARCH_VIEW = "url-lexical-1.0.0-https-only-control-full-view"
REFERENCE_CANDIDATE_ID = "constrained_tree:ordinary:max_depth=8,min_samples_leaf=500"
SOURCE_PROXY_LABEL = "WITHIN-SOURCE FORMAT-COHORT PROXY — NOT SOURCE GENERALIZATION"
MODEL_SELECTION_STATUS = "SUSPENDED_SOURCE_SHORTCUT_REMEDIATION"
NUMERICAL_GATES_STATUS = "UNFROZEN_PROVISIONAL_GOALS_ONLY"


class EmpiricalRemediationTrainingError(RuntimeError):
    """Raised when shortcut remediation could touch sealed or incompatible data."""


@dataclass(frozen=True, slots=True)
class FeatureViewEvaluation:
    view_id: str
    input_experiment_id: str
    removed_features: tuple[str, ...]
    feature_names: tuple[str, ...]
    candidate_reports: tuple[CandidateReport, ...]
    development_policy_report: CandidateReport
    development_policy_uses_full_product_contract: bool
    fixed_reference_candidate_id: str
    fixed_reference_status: str
    reference_raw_operating_point: MetricPoint
    calibrated_validation_operating_point: MetricPoint
    calibrated_validation_curve: tuple[MetricPoint, ...]
    calibration: CalibrationReport
    group_uncertainty: GroupUncertainty
    shortcut_controlled_ablations: tuple[AblationResult, ...]
    final_test_consulted: bool


@dataclass(frozen=True, slots=True)
class SourcePredictionDiagnostic:
    label: str
    actual_dataset_source_count: int
    actual_source_prediction_supported: bool
    reason: str
    proxy_target: str
    proxy_positive_rate_train: float
    proxy_positive_rate_validation: float
    excluded_direct_features: tuple[str, ...]
    candidate_metrics: tuple[dict[str, Any], ...]
    top_remaining_feature_signals: tuple[dict[str, Any], ...]
    proxy_tld_total_variation: float
    proxy_domain_top_one_concentration: dict[str, float]
    product_performance_claim_allowed: bool
    final_test_consulted: bool


@dataclass(frozen=True, slots=True)
class DomainConcentrationDiagnostic:
    top_registered_domains_by_class: dict[str, tuple[dict[str, Any], ...]]
    effective_registered_domains_by_class: dict[str, float]
    effective_independent_groups_by_class: dict[str, float]
    validation_top_phishing_domain_share: float
    validation_top_phishing_true_positive_share: float
    dominance_rule: str
    concentrated_families_dominate: bool
    reference_threshold: float
    validation_all: dict[str, Any]
    validation_without_top_phishing_domains: dict[str, Any]
    validation_frequent_domains: dict[str, Any]
    validation_rare_domains: dict[str, Any]
    frequent_domain_definition: str
    privacy_safe_rank_labels_only: bool
    final_test_consulted: bool


@dataclass(frozen=True, slots=True)
class ShortcutRemediationReport:
    report_version: str
    base_experiment_id: str
    control_experiment_id: str
    base_config_digest: str
    control_config_digest: str
    base_split_digest: str
    control_split_digest: str
    https_control_corpus: dict[str, Any]
    https_control_split_summary: dict[str, Any]
    scheme_controlled_original: FeatureViewEvaluation
    https_only_control: FeatureViewEvaluation
    source_prediction_diagnostic: SourcePredictionDiagnostic
    domain_concentration_diagnostic: DomainConcentrationDiagnostic
    original_candidate_comparison: tuple[dict[str, Any], ...]
    model_selection_status: str
    numerical_gates_status: str
    original_final_test_sealed: bool
    control_final_test_sealed: bool
    final_test_metrics_present: bool
    product_predictor_changed: bool
    limitations: tuple[str, ...]
    total_runtime_seconds: float


def run_source_shortcut_remediation(
    *,
    repository_root: Path,
    base_config_path: Path,
    control_config_path: Path,
) -> ShortcutRemediationReport:
    """Run only pre-final, research-only shortcut remediation diagnostics."""

    with block_destination_network():
        return _run_source_shortcut_remediation(
            repository_root=repository_root,
            base_config_path=base_config_path,
            control_config_path=control_config_path,
        )


def _run_source_shortcut_remediation(
    *,
    repository_root: Path,
    base_config_path: Path,
    control_config_path: Path,
) -> ShortcutRemediationReport:
    """Execute the remediation while destination networking is denied."""

    base = load_empirical_config(base_config_path)
    control = load_empirical_config(control_config_path)
    _configure_reproducibility(base, control)
    started = time.perf_counter()
    corpus = prepare_https_control_corpus(
        repository_root=repository_root,
        base_config_path=base_config_path,
        control_config_path=control_config_path,
    )
    control_split = create_leakage_safe_splits(
        repository_root=repository_root,
        config_path=control_config_path,
    )
    base_work = repository_path(repository_root, base.work_directory)
    control_work = repository_path(repository_root, control.work_directory)
    base_split = _load_split_summary(base_work, base)
    if not control_split.final_test_sealed or control_split.unseal_event is not None:
        raise EmpiricalRemediationTrainingError("Control final test is not sealed")
    _require_absent_unseal_state(repository_root, base, control)

    base_partitions = base_work / "supervised-partitions.sqlite3"
    control_partitions = control_work / "supervised-partitions.sqlite3"
    base_arrays = _load_arrays(base_partitions, base_work / "remediation-arrays")
    control_arrays = _load_arrays(
        control_partitions, control_work / "remediation-arrays"
    )
    scheme_controlled = _evaluate_feature_view(
        config=base,
        experiment_id=base.experiment_id,
        partitions=base_arrays,
        view_id=SCHEME_CONTROLLED_RESEARCH_VIEW,
        removed_features=SCHEME_CONTROLLED_FEATURES,
        include_controlled_ablations=True,
    )
    https_only = _evaluate_feature_view(
        config=control,
        experiment_id=control.experiment_id,
        partitions=control_arrays,
        view_id=HTTPS_FULL_RESEARCH_VIEW,
        removed_features=(),
        include_controlled_ablations=False,
    )
    source_prediction = _source_prediction_diagnostic(
        partitions=base_arrays,
        partition_path=base_partitions,
        config=base,
    )
    domain_concentration = _domain_concentration_diagnostic(
        partition_path=control_partitions,
        partitions=control_arrays,
        config=control,
        threshold=https_only.reference_raw_operating_point.threshold,
    )
    comparison = _original_candidate_comparison(
        repository_root=repository_root,
        base=base,
        scheme_controlled=scheme_controlled,
        https_only=https_only,
    )
    report = ShortcutRemediationReport(
        report_version="empirical-url-shortcut-remediation-report-1.0.0",
        base_experiment_id=base.experiment_id,
        control_experiment_id=control.experiment_id,
        base_config_digest=base.digest,
        control_config_digest=control.digest,
        base_split_digest=str(base_split["split_digest"]),
        control_split_digest=control_split.split_digest,
        https_control_corpus=asdict(corpus),
        https_control_split_summary=asdict(control_split),
        scheme_controlled_original=scheme_controlled,
        https_only_control=https_only,
        source_prediction_diagnostic=source_prediction,
        domain_concentration_diagnostic=domain_concentration,
        original_candidate_comparison=comparison,
        model_selection_status=MODEL_SELECTION_STATUS,
        numerical_gates_status=NUMERICAL_GATES_STATUS,
        original_final_test_sealed=True,
        control_final_test_sealed=True,
        final_test_metrics_present=False,
        product_predictor_changed=False,
        limitations=(
            "Temporal generalization was not empirically established from PhiUSIIL.",
            "Actual dataset-source prediction is impossible with one dataset source.",
            (
                "The source-format cohort proxy is a shortcut diagnostic, not a "
                "source-generalization or phishing-performance claim."
            ),
            (
                "Domain frequency diagnostics use validation labels post hoc and "
                "cannot select a model or operating threshold."
            ),
            "No final-test row, independent source, or product runtime was used.",
        ),
        total_runtime_seconds=time.perf_counter() - started,
    )
    _write_report(repository_root, control, report)
    return report


def _load_arrays(
    partition_path: Path, arrays_root: Path
) -> dict[EmpiricalSplitName, PartitionArrays]:
    if not partition_path.is_file() or partition_path.is_symlink():
        raise EmpiricalRemediationTrainingError("Supervised partitions are missing")
    values = {
        split: _materialize_partition(
            partition_path, split, arrays_root, len(URL_FEATURE_NAMES)
        )
        for split in (
            EmpiricalSplitName.TRAIN,
            EmpiricalSplitName.VALIDATION,
            EmpiricalSplitName.CALIBRATION,
        )
    }
    for split, partition in values.items():
        _validate_partition(split.value, partition)
    return values


def _evaluate_feature_view(
    *,
    config: EmpiricalExperimentConfig,
    experiment_id: str,
    partitions: dict[EmpiricalSplitName, PartitionArrays],
    view_id: str,
    removed_features: tuple[str, ...],
    include_controlled_ablations: bool,
) -> FeatureViewEvaluation:
    train = partitions[EmpiricalSplitName.TRAIN]
    validation = partitions[EmpiricalSplitName.VALIDATION]
    calibration = partitions[EmpiricalSplitName.CALIBRATION]
    retained = _retained_indices(removed_features)
    candidate_reports: list[CandidateReport] = []
    reference: FittedModel | None = None
    reference_report: CandidateReport | None = None
    for specification in _candidate_specifications(config):
        fitted, training_seconds = _fit_model(
            family=specification[0],
            class_weight=specification[1],
            parameters=specification[2],
            values=train.values,
            labels=train.labels,
            seed=config.seed,
            feature_indices=retained,
        )
        report = _candidate_report(
            fitted=fitted,
            scores=fitted.scores(validation.values),
            expected=validation.labels,
            config=config,
            training_seconds=training_seconds,
            latency_values=validation.values,
        )
        candidate_reports.append(report)
        if report.candidate_id == REFERENCE_CANDIDATE_ID:
            reference = fitted
            reference_report = report
    if reference is None or reference_report is None:
        raise EmpiricalRemediationTrainingError(
            "Fixed diagnostic reference candidate is unavailable"
        )
    calibration_scores = reference.scores(calibration.values)
    calibrator = _fit_platt(calibration_scores, calibration.labels, seed=config.seed)
    calibrated_calibration = _apply_platt(calibrator, calibration_scores)
    raw_validation_scores = reference.scores(validation.values)
    calibrated_validation = _apply_platt(calibrator, raw_validation_scores)
    point = _choose_operating_point(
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
            count >= config.calibration.isotonic_minimum_independent_groups_per_class
            for count in group_counts.values()
        ),
        isotonic_used=False,
    )
    ablations = (
        _controlled_ablations(
            reference=reference,
            baseline_report=reference_report,
            train=train,
            validation=validation,
            config=config,
            base_removed=removed_features,
        )
        if include_controlled_ablations
        else ()
    )
    return FeatureViewEvaluation(
        view_id=view_id,
        input_experiment_id=experiment_id,
        removed_features=removed_features,
        feature_names=tuple(URL_FEATURE_NAMES[index] for index in retained),
        candidate_reports=tuple(candidate_reports),
        development_policy_report=_development_policy_report(validation, config),
        development_policy_uses_full_product_contract=True,
        fixed_reference_candidate_id=REFERENCE_CANDIDATE_ID,
        fixed_reference_status="PRIOR_COMPARISON_REFERENCE_ONLY_NOT_SELECTION",
        reference_raw_operating_point=reference_report.provisional_operating_point,
        calibrated_validation_operating_point=point,
        calibrated_validation_curve=_operating_curve(
            calibration=calibrated_validation, expected=validation.labels
        ),
        calibration=calibration_report,
        group_uncertainty=_group_bootstrap_uncertainty(
            validation.labels,
            calibrated_validation,
            validation.group_ids,
            threshold=point.threshold,
            seed=config.seed,
        ),
        shortcut_controlled_ablations=ablations,
        final_test_consulted=False,
    )


def _controlled_ablations(
    *,
    reference: FittedModel,
    baseline_report: CandidateReport,
    train: PartitionArrays,
    validation: PartitionArrays,
    config: EmpiricalExperimentConfig,
    base_removed: tuple[str, ...],
) -> tuple[AblationResult, ...]:
    groups = {
        "url_length_structure": ("url_length", "hostname_length", "has_long_url"),
        "hostname_structure": (
            "hostname_label_count",
            "subdomain_count",
            "digit_count_hostname",
            "hyphen_count_hostname",
            "has_excessive_subdomains",
        ),
        "path_query_structure": (
            "path_length",
            "query_length",
            "path_segment_count",
            "query_parameter_count",
            "has_unusual_path_separator",
        ),
        "encoded_unicode": (
            "encoded_character_count",
            "punycode_label_count",
            "uses_idn",
        ),
        "shortener": ("is_known_shortener",),
        "suspicious_tokens": ("suspicious_token_count",),
        "brand_mapping": ("mismatched_brand_count",),
    }
    baseline = cast(float, baseline_report.pr_auc)
    results = []
    for name, additionally_removed in groups.items():
        removed = tuple(dict.fromkeys((*base_removed, *additionally_removed)))
        fitted, _ = _fit_model(
            family=reference.family,
            class_weight=reference.class_weight,
            parameters=reference.hyperparameters,
            values=train.values,
            labels=train.labels,
            seed=config.seed,
            feature_indices=_retained_indices(removed),
        )
        scores = fitted.scores(validation.values)
        pr_auc = float(average_precision_score(validation.labels, scores))
        results.append(
            AblationResult(
                name=name,
                removed_features=additionally_removed,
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


def _source_prediction_diagnostic(
    *,
    partitions: dict[EmpiricalSplitName, PartitionArrays],
    partition_path: Path,
    config: EmpiricalExperimentConfig,
) -> SourcePredictionDiagnostic:
    train = partitions[EmpiricalSplitName.TRAIN]
    validation = partitions[EmpiricalSplitName.VALIDATION]
    scheme_index = URL_FEATURE_NAMES.index("scheme_is_https")
    train_targets = np.asarray(train.values[:, scheme_index], dtype=np.int64)
    validation_targets = np.asarray(validation.values[:, scheme_index], dtype=np.int64)
    if set(train_targets.tolist()) != {0, 1} or set(validation_targets.tolist()) != {
        0,
        1,
    }:
        raise EmpiricalRemediationTrainingError(
            "Source-format proxy requires both format cohorts"
        )
    retained = _retained_indices(SCHEME_CONTROLLED_FEATURES)
    specifications: tuple[
        tuple[CandidateFamily, ClassWeightName, dict[str, str | int | float]], ...
    ] = (
        ("standardized_logistic", "ordinary", {"c": 1.0}),
        (
            "constrained_tree",
            "ordinary",
            {"max_depth": 8, "min_samples_leaf": 500},
        ),
        (
            "bounded_random_forest",
            "ordinary",
            {
                "n_estimators": 100,
                "max_depth": 8,
                "min_samples_leaf": 200,
                "max_features": "sqrt",
            },
        ),
    )
    reports: list[dict[str, Any]] = []
    importance: dict[str, float] = defaultdict(float)
    for family, weight, parameters in specifications:
        fitted, _ = _fit_model(
            family=family,
            class_weight=weight,
            parameters=parameters,
            values=train.values,
            labels=train_targets,
            seed=config.seed,
            feature_indices=retained,
        )
        scores = fitted.scores(validation.values)
        point = _metric_point(validation_targets, scores, 0.5)
        reports.append(
            {
                "candidate_id": _candidate_id(family, weight, parameters),
                "target": "observed_https_format_cohort",
                "pr_auc": float(average_precision_score(validation_targets, scores)),
                "roc_auc": float(roc_auc_score(validation_targets, scores)),
                "threshold": 0.5,
                "accuracy": float(np.mean((scores >= 0.5) == validation_targets)),
                "balanced_accuracy": (
                    point.recall
                    + _ratio(
                        point.true_negative,
                        point.true_negative + point.false_positive,
                    )
                )
                / 2,
            }
        )
        for name, value in _model_signal_strengths(fitted).items():
            importance[name] = max(importance[name], value)
    tld_tv, domain_concentration = _format_cohort_structure(partition_path)
    top_signals = tuple(
        {
            "rank": rank,
            "feature": name,
            "maximum_normalized_signal": value,
        }
        for rank, (name, value) in enumerate(
            sorted(importance.items(), key=lambda item: (-item[1], item[0]))[:10],
            start=1,
        )
    )
    return SourcePredictionDiagnostic(
        label=SOURCE_PROXY_LABEL,
        actual_dataset_source_count=1,
        actual_source_prediction_supported=False,
        reason=(
            "PhiUSIIL supplies only one dataset identity. The diagnostic predicts "
            "observed scheme-format cohort after removing direct scheme features."
        ),
        proxy_target="observed_https_format_cohort",
        proxy_positive_rate_train=float(np.mean(train_targets)),
        proxy_positive_rate_validation=float(np.mean(validation_targets)),
        excluded_direct_features=SCHEME_CONTROLLED_FEATURES,
        candidate_metrics=tuple(reports),
        top_remaining_feature_signals=top_signals,
        proxy_tld_total_variation=tld_tv,
        proxy_domain_top_one_concentration=domain_concentration,
        product_performance_claim_allowed=False,
        final_test_consulted=False,
    )


def _model_signal_strengths(fitted: FittedModel) -> dict[str, float]:
    estimator = cast(Any, fitted.estimator)
    if fitted.scaler is not None:
        raw = np.abs(np.asarray(estimator.coef_[0], dtype=np.float64))
    else:
        raw = np.asarray(estimator.feature_importances_, dtype=np.float64)
    total = float(np.sum(raw))
    normalized = raw if total == 0 else raw / total
    return {
        URL_FEATURE_NAMES[int(index)]: float(value)
        for index, value in zip(fitted.feature_indices, normalized, strict=True)
    }


def _format_cohort_structure(
    partition_path: Path,
) -> tuple[float, dict[str, float]]:
    scheme_index = URL_FEATURE_NAMES.index("scheme_is_https")
    tlds: dict[int, Counter[str]] = {0: Counter(), 1: Counter()}
    domains: dict[int, Counter[str]] = {0: Counter(), 1: Counter()}
    counts = Counter[int]()
    with closing(sqlite3.connect(partition_path)) as database:
        for features, tld, domain in database.execute(
            "SELECT features, tld, registered_domain_digest FROM records"
        ):
            cohort = int(struct.unpack_from("<d", bytes(features), scheme_index * 8)[0])
            counts[cohort] += 1
            tlds[cohort][str(tld)] += 1
            domains[cohort][str(domain)] += 1
    if not counts[0] or not counts[1]:
        raise EmpiricalRemediationTrainingError("Format cohorts lack support")
    all_tlds = set(tlds[0]) | set(tlds[1])
    total_variation = 0.5 * sum(
        abs(tlds[0][value] / counts[0] - tlds[1][value] / counts[1])
        for value in all_tlds
    )
    return total_variation, {
        "non_https_format": max(domains[0].values(), default=0) / counts[0],
        "https_format": max(domains[1].values(), default=0) / counts[1],
    }


def _domain_concentration_diagnostic(
    *,
    partition_path: Path,
    partitions: dict[EmpiricalSplitName, PartitionArrays],
    config: EmpiricalExperimentConfig,
    threshold: float,
) -> DomainConcentrationDiagnostic:
    counts: dict[int, Counter[str]] = {0: Counter(), 1: Counter()}
    group_counts: dict[int, Counter[str]] = {0: Counter(), 1: Counter()}
    with closing(sqlite3.connect(partition_path)) as database:
        for label, domain, group_id in database.execute(
            "SELECT label, registered_domain_digest, group_id FROM records"
        ):
            label_value = int(label)
            counts[label_value][str(domain)] += 1
            group_counts[label_value][str(group_id)] += 1
        validation_rows = list(
            database.execute(
                """SELECT record_id, label, registered_domain_digest
                   FROM records WHERE split = ? ORDER BY record_id""",
                (EmpiricalSplitName.VALIDATION.value,),
            )
        )
    validation = partitions[EmpiricalSplitName.VALIDATION]
    if [str(row[0]) for row in validation_rows] != validation.record_ids:
        raise EmpiricalRemediationTrainingError(
            "Validation domain metadata is misaligned"
        )
    reference, _ = _fit_model(
        family="constrained_tree",
        class_weight="ordinary",
        parameters={"max_depth": 8, "min_samples_leaf": 500},
        values=partitions[EmpiricalSplitName.TRAIN].values,
        labels=partitions[EmpiricalSplitName.TRAIN].labels,
        seed=config.seed,
        feature_indices=np.arange(len(URL_FEATURE_NAMES), dtype=np.int64),
    )
    scores = reference.scores(validation.values)
    domains = [str(row[2]) for row in validation_rows]
    phishing_domains = Counter(
        domain
        for domain, label in zip(domains, validation.labels, strict=True)
        if int(label) == 1
    )
    top_phishing = {value for value, _ in phishing_domains.most_common(10)}
    all_mask = np.ones(len(validation.labels), dtype=np.bool_)
    without_top = np.asarray(
        [domain not in top_phishing for domain in domains], dtype=np.bool_
    )
    all_domain_frequency = Counter(domains)
    frequent = np.asarray(
        [all_domain_frequency[domain] >= 5 for domain in domains], dtype=np.bool_
    )
    rare = np.asarray(
        [all_domain_frequency[domain] == 1 for domain in domains], dtype=np.bool_
    )
    predicted_positive = scores >= threshold
    phishing_mask = validation.labels == 1
    top_mask = np.asarray(
        [domain in top_phishing for domain in domains], dtype=np.bool_
    )
    top_phishing_share = _ratio(
        int(np.sum(top_mask & phishing_mask)), int(np.sum(phishing_mask))
    )
    top_true_positive_share = _ratio(
        int(np.sum(top_mask & phishing_mask & predicted_positive)),
        int(np.sum(phishing_mask & predicted_positive)),
    )
    all_metrics = _subset_metrics(validation.labels, scores, all_mask, threshold)
    without_metrics = _subset_metrics(validation.labels, scores, without_top, threshold)
    recall_change = abs(
        float(all_metrics["operating_point"]["recall"])
        - float(without_metrics["operating_point"]["recall"])
    )
    dominance = top_phishing_share >= 0.20 or recall_change >= 0.05
    return DomainConcentrationDiagnostic(
        top_registered_domains_by_class={
            "legitimate_reference": _safe_domain_ranks(counts[0], "legitimate"),
            "phishing_verified": _safe_domain_ranks(counts[1], "phishing"),
        },
        effective_registered_domains_by_class={
            "legitimate_reference": _effective_count(counts[0]),
            "phishing_verified": _effective_count(counts[1]),
        },
        effective_independent_groups_by_class={
            "legitimate_reference": _effective_count(group_counts[0]),
            "phishing_verified": _effective_count(group_counts[1]),
        },
        validation_top_phishing_domain_share=top_phishing_share,
        validation_top_phishing_true_positive_share=top_true_positive_share,
        dominance_rule=(
            "Top ten phishing-labelled validation domains account for at least "
            "20% of phishing rows, or their exclusion changes recall by at least 0.05."
        ),
        concentrated_families_dominate=dominance,
        reference_threshold=threshold,
        validation_all=all_metrics,
        validation_without_top_phishing_domains=without_metrics,
        validation_frequent_domains=_subset_metrics(
            validation.labels, scores, frequent, threshold
        ),
        validation_rare_domains=_subset_metrics(
            validation.labels, scores, rare, threshold
        ),
        frequent_domain_definition=(
            "Frequent means at least five rows in the HTTPS-only validation split; "
            "rare means exactly one. This is post-hoc diagnostic stratification."
        ),
        privacy_safe_rank_labels_only=True,
        final_test_consulted=False,
    )


def _safe_domain_ranks(
    counts: Counter[str], label: str, *, limit: int = 15
) -> tuple[dict[str, Any], ...]:
    total = sum(counts.values())
    return tuple(
        {
            "aggregate_label": f"{label}-domain-rank-{rank}",
            "rank": rank,
            "rows": count,
            "share": _ratio(count, total),
        }
        for rank, (_domain, count) in enumerate(counts.most_common(limit), start=1)
    )


def _effective_count(counts: Counter[str]) -> float:
    total = sum(counts.values())
    if total == 0:
        return 0.0
    concentration = sum((count / total) ** 2 for count in counts.values())
    return 1 / concentration


def _subset_metrics(
    labels: IntVector,
    scores: FloatVector,
    mask: NDArray[np.bool_],
    threshold: float,
) -> dict[str, Any]:
    selected_labels = labels[mask]
    selected_scores = scores[mask]
    classes = set(selected_labels.tolist())
    return {
        "rows": len(selected_labels),
        "phishing_verified": int(np.sum(selected_labels == 1)),
        "legitimate_reference": int(np.sum(selected_labels == 0)),
        "pr_auc": (
            float(average_precision_score(selected_labels, selected_scores))
            if classes == {0, 1}
            else None
        ),
        "roc_auc": (
            float(roc_auc_score(selected_labels, selected_scores))
            if classes == {0, 1}
            else None
        ),
        "operating_point": asdict(
            _metric_point(selected_labels, selected_scores, threshold)
        ),
    }


def _original_candidate_comparison(
    *,
    repository_root: Path,
    base: EmpiricalExperimentConfig,
    scheme_controlled: FeatureViewEvaluation,
    https_only: FeatureViewEvaluation,
) -> tuple[dict[str, Any], ...]:
    original_path = repository_path(repository_root, base.run_directory) / (
        "pre-final-report.json"
    )
    original = _load_json_object(original_path)
    if (
        original.get("experiment_id") != base.experiment_id
        or original.get("config_digest") != base.digest
        or original.get("final_test_metrics_present") is not False
        or original.get("final_test_sealed") is not True
    ):
        raise EmpiricalRemediationTrainingError(
            "Original validation report is incompatible"
        )
    original_candidates = {
        str(item["candidate_id"]): item for item in original["candidate_reports"]
    }
    scheme_candidates = {
        item.candidate_id: item for item in scheme_controlled.candidate_reports
    }
    https_candidates = {
        item.candidate_id: item for item in https_only.candidate_reports
    }
    if set(original_candidates) != set(scheme_candidates) or set(
        original_candidates
    ) != set(https_candidates):
        raise EmpiricalRemediationTrainingError("Candidate matrices do not align")
    return tuple(
        {
            "candidate_id": candidate_id,
            "original_validation": _compact_candidate_json(
                original_candidates[candidate_id]
            ),
            "scheme_controlled_original": _compact_candidate(
                scheme_candidates[candidate_id]
            ),
            "https_only_control": _compact_candidate(https_candidates[candidate_id]),
        }
        for candidate_id in sorted(original_candidates)
    )


def _compact_candidate(report: CandidateReport) -> dict[str, Any]:
    return {
        "pr_auc": report.pr_auc,
        "roc_auc": report.roc_auc,
        "recall": report.provisional_operating_point.recall,
        "false_positive_rate": (report.provisional_operating_point.false_positive_rate),
    }


def _compact_candidate_json(report: dict[str, Any]) -> dict[str, Any]:
    point = report["provisional_operating_point"]
    return {
        "pr_auc": report["pr_auc"],
        "roc_auc": report["roc_auc"],
        "recall": point["recall"],
        "false_positive_rate": point["false_positive_rate"],
    }


def _retained_indices(removed: tuple[str, ...]) -> NDArray[np.int64]:
    unknown = set(removed) - set(URL_FEATURE_NAMES)
    if unknown:
        raise EmpiricalRemediationTrainingError(
            "Research view removed unknown features"
        )
    retained = np.asarray(
        [index for index, name in enumerate(URL_FEATURE_NAMES) if name not in removed],
        dtype=np.int64,
    )
    if not len(retained):
        raise EmpiricalRemediationTrainingError("Research view removed every feature")
    return retained


def _load_split_summary(
    work: Path, config: EmpiricalExperimentConfig
) -> dict[str, Any]:
    summary = _load_json_object(work / "split-summary.json")
    if (
        summary.get("config_digest") != config.digest
        or summary.get("final_test_sealed") is not True
        or summary.get("unseal_event") is not None
    ):
        raise EmpiricalRemediationTrainingError("Original final test is not sealed")
    return summary


def _require_absent_unseal_state(
    repository_root: Path,
    base: EmpiricalExperimentConfig,
    control: EmpiricalExperimentConfig,
) -> None:
    for config in (base, control):
        approval = repository_path(repository_root, config.final_test.approval_record)
        registry = repository_path(repository_root, config.final_test.global_registry)
        if approval.exists() or registry.exists():
            raise EmpiricalRemediationTrainingError(
                "Final-test approval or unseal state must remain absent"
            )


def _configure_reproducibility(
    base: EmpiricalExperimentConfig, control: EmpiricalExperimentConfig
) -> None:
    if base.thread_count != 1 or control.thread_count != 1:
        raise EmpiricalRemediationTrainingError("Research thread count must be one")
    random.seed(control.seed)
    np.random.seed(control.seed)
    for name in (
        "OMP_NUM_THREADS",
        "OPENBLAS_NUM_THREADS",
        "MKL_NUM_THREADS",
        "NUMEXPR_NUM_THREADS",
    ):
        os.environ[name] = "1"


def _write_report(
    repository_root: Path,
    config: EmpiricalExperimentConfig,
    report: ShortcutRemediationReport,
) -> None:
    run_directory = repository_path(repository_root, config.run_directory)
    run_directory.mkdir(parents=True, exist_ok=True)
    payload = canonical_json_bytes(asdict(report))
    scientific = _scientific_payload(report)
    (run_directory / "remediation-report.json").write_bytes(payload)
    (run_directory / "remediation-reproducibility.json").write_bytes(
        canonical_json_bytes(
            {
                "scientific_report_sha256": hashlib.sha256(scientific).hexdigest(),
                "operational_report_sha256": hashlib.sha256(payload).hexdigest(),
                "base_config_digest": report.base_config_digest,
                "control_config_digest": report.control_config_digest,
                "base_split_digest": report.base_split_digest,
                "control_split_digest": report.control_split_digest,
                "original_final_test_unseal_event": None,
                "control_final_test_unseal_event": None,
                "operational_fields_excluded_from_scientific_digest": [
                    "candidate_reports[].training_seconds",
                    "candidate_reports[].median_inference_ms_per_1000",
                    "development_policy_report.training_seconds",
                    "development_policy_report.median_inference_ms_per_1000",
                    "total_runtime_seconds",
                ],
            }
        )
    )


def _scientific_payload(report: ShortcutRemediationReport) -> bytes:
    value = asdict(report)
    value.pop("total_runtime_seconds", None)
    _remove_operational_fields(value)
    return canonical_json_bytes(value)


def _remove_operational_fields(value: Any) -> None:
    if isinstance(value, dict):
        value.pop("training_seconds", None)
        value.pop("median_inference_ms_per_1000", None)
        for nested in value.values():
            _remove_operational_fields(nested)
    elif isinstance(value, (list, tuple)):
        for nested in value:
            _remove_operational_fields(nested)


def _load_json_object(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="ascii"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise EmpiricalRemediationTrainingError("Research report is invalid") from error
    if not isinstance(value, dict):
        raise EmpiricalRemediationTrainingError("Research report must be an object")
    return value


def _ratio(numerator: float, denominator: float) -> float:
    return 0.0 if denominator == 0 else numerator / denominator


def main() -> None:  # pragma: no cover - thin CLI exercised by checkpoint commands
    parser = argparse.ArgumentParser(
        description="Run sealed PhiUSIIL source-shortcut remediation diagnostics."
    )
    parser.add_argument("--repository-root", type=Path, default=Path.cwd())
    parser.add_argument(
        "--base-config",
        type=Path,
        default=Path("ml/configs/empirical_phiusiil.toml"),
    )
    parser.add_argument(
        "--control-config",
        type=Path,
        default=Path("ml/configs/empirical_phiusiil_https_control.toml"),
    )
    args = parser.parse_args()
    root = args.repository_root.resolve(strict=True)
    base_config = (
        args.base_config if args.base_config.is_absolute() else root / args.base_config
    )
    control_config = (
        args.control_config
        if args.control_config.is_absolute()
        else root / args.control_config
    )
    report = run_source_shortcut_remediation(
        repository_root=root,
        base_config_path=base_config,
        control_config_path=control_config,
    )
    print(json.dumps(asdict(report), indent=2, sort_keys=True))


if __name__ == "__main__":  # pragma: no cover
    main()

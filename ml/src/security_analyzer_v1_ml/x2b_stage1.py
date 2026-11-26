"""Frozen Stage 1 phishing-candidate matrix for X2B URL research."""

from __future__ import annotations

import json
import math
import time
from collections.abc import Mapping
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final, cast

import numpy as np
from numpy.typing import NDArray
from scipy.sparse import csr_matrix, hstack
from security_analyzer_v1.modeling.json_io import canonical_json_bytes
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.metrics import average_precision_score, roc_auc_score, roc_curve
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from threadpoolctl import threadpool_limits

from security_analyzer_v1_ml.character_hashing import hash_url_texts
from security_analyzer_v1_ml.x2b_protocol import (
    load_x2b_protocol,
    protocol_digest,
    verify_input_digests,
)
from security_analyzer_v1_ml.x2b_source_gate import (
    SOURCE_PHI,
    SOURCE_PHRESH,
    ResourceMonitor,
    SystemResourceProbe,
    X2BSourceGateError,
    _batches,
    _mapping,
    _open_database,
    _require_within,
    _verify_database,
)

REPORT_VERSION: Final = "x2b-stage-1-report-1.0.0"
POLICIES: Final = ("natural-pooled", "phiusiil-only", "phreshphish-only")
MASKED_CANDIDATES: Final = frozenset(("B2", "B4", "C2", "C4"))

FloatArray = NDArray[np.float64]
IntArray = NDArray[np.int64]
type Estimator = (
    LogisticRegression | DecisionTreeClassifier | RandomForestClassifier | SGDClassifier
)


@dataclass(frozen=True, slots=True)
class DensePartition:
    features: FloatArray
    labels: IntArray
    sources: IntArray
    groups: tuple[str, ...]


@dataclass(slots=True)
class FittedCandidate:
    candidate_id: str
    policy: str
    representation: str
    estimator: Estimator
    scaler: StandardScaler
    training_seconds: float


def run_stage_1(
    *,
    repository_root: Path,
    protocol_path: Path,
    source_gate_path: Path,
    output_path: Path,
) -> dict[str, Any]:
    """Run all frozen Stage 1 candidate/policy combinations and persist aggregates."""

    root = repository_root.resolve(strict=True)
    protocol = load_x2b_protocol(protocol_path)
    verify_input_digests(protocol, root)
    source_gate = _load_source_gate(source_gate_path, protocol)
    output = output_path.resolve(strict=False)
    _require_within(output, root)
    if output.exists() or output.is_symlink():
        raise X2BSourceGateError("X2B Stage 1 output already exists")
    output.parent.mkdir(parents=True, exist_ok=True)
    monitor = _resource_monitor(protocol, output.parent)
    monitor.preflight()
    started = time.perf_counter()
    inputs = _mapping(protocol, "inputs")
    database_path = root / str(inputs["database_path"])
    with closing(_open_database(database_path)) as database:
        _verify_database(database, protocol)
        train = _load_dense_partition(database, "train", monitor)
        validation = _load_dense_partition(database, "validation", monitor)
        scalers = _fit_scalers(train)
        fitted = _fit_engineered_candidates(train, scalers, protocol, monitor)
        fitted.extend(_fit_streaming_candidates(database, scalers, protocol, monitor))
        score_started = time.perf_counter()
        scores = _score_candidates(database, validation, fitted, protocol, monitor)
        scoring_seconds = time.perf_counter() - score_started
    reports = _candidate_reports(fitted, validation, scores)
    advancement = _advancement_decision(reports, source_gate, protocol)
    total_seconds = time.perf_counter() - started
    report: dict[str, Any] = {
        "report_version": REPORT_VERSION,
        "experiment_id": protocol["experiment_id"],
        "protocol_digest": protocol_digest(protocol),
        "source_gate_status": _mapping(source_gate, "source_stop_gate")["status"],
        "candidate_reports": reports,
        "advancement": advancement,
        "timings": {
            "scoring_seconds": scoring_seconds,
            "total_seconds": total_seconds,
        },
        "resources": monitor.report(),
        "boundaries": {
            "final_test_consulted": False,
            "phreshphish_test_consulted": False,
            "calibration_partition_consulted": False,
            "new_external_data_used": False,
            "product_changed": False,
        },
        "privacy": {
            "aggregate_report_only": True,
            "raw_urls_persisted": False,
            "row_predictions_persisted": False,
            "model_binaries_persisted": False,
            "coefficients_or_feature_importances_persisted": False,
        },
    }
    output.write_bytes(canonical_json_bytes(report))
    return report


def _resource_monitor(
    protocol: Mapping[str, Any], output_root: Path
) -> ResourceMonitor:
    execution = _mapping(protocol, "execution")
    return ResourceMonitor(
        probe=SystemResourceProbe(),
        output_root=output_root,
        start_minimum=int(execution["minimum_start_available_ram_bytes"]),
        sustained_minimum=int(execution["sustained_stop_available_ram_bytes"]),
        sustained_measurements=int(execution["sustained_stop_measurements"]),
        sustained_seconds=int(execution["sustained_stop_minimum_seconds"]),
        rss_ceiling=int(execution["maximum_process_rss_bytes"]),
        disk_minimum=int(execution["minimum_free_disk_bytes"]),
    )


def _load_source_gate(path: Path, protocol: dict[str, Any]) -> dict[str, Any]:
    if not path.is_file() or path.is_symlink():
        raise X2BSourceGateError("X2B source-gate report is unavailable")
    try:
        report = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise X2BSourceGateError("X2B source-gate report is invalid") from error
    if not isinstance(report, dict):
        raise X2BSourceGateError("X2B source-gate report is invalid")
    if report.get("protocol_digest") != protocol_digest(protocol):
        raise X2BSourceGateError("X2B source-gate protocol digest changed")
    gate = _mapping(report, "source_stop_gate")
    if (
        gate.get("status") != "PASS_CONTINUE_X2B"
        or gate.get("stop_before_phishing_matrix") is not False
    ):
        raise X2BSourceGateError("X2B source gate does not authorize Stage 1")
    return report


def _load_dense_partition(
    database: Any, partition: str, monitor: ResourceMonitor
) -> DensePartition:
    feature_rows: list[FloatArray] = []
    labels: list[int] = []
    sources: list[int] = []
    groups: list[str] = []
    for batch in _batches(database, partition=partition, batch_rows=2048):
        feature_rows.append(batch.features)
        labels.extend(batch.phishing_labels.tolist())
        sources.extend(batch.source_targets.tolist())
        groups.extend(batch.hard_components)
        monitor.checkpoint()
    if not feature_rows:
        raise X2BSourceGateError(f"X2B {partition} partition is empty")
    return DensePartition(
        features=np.concatenate(feature_rows),
        labels=np.asarray(labels, dtype=np.int64),
        sources=np.asarray(sources, dtype=np.int64),
        groups=tuple(groups),
    )


def _policy_mask(sources: IntArray, policy: str) -> NDArray[np.bool_]:
    if policy == "natural-pooled":
        return np.ones(len(sources), dtype=np.bool_)
    if policy == "phiusiil-only":
        return cast(NDArray[np.bool_], sources == 0)
    if policy == "phreshphish-only":
        return cast(NDArray[np.bool_], sources == 1)
    raise X2BSourceGateError("X2B Stage 1 received an unknown training policy")


def _fit_scalers(train: DensePartition) -> dict[str, StandardScaler]:
    scalers: dict[str, StandardScaler] = {}
    for policy in POLICIES:
        mask = _policy_mask(train.sources, policy)
        scaler = StandardScaler(with_mean=False, with_std=True, copy=True)
        scaler.fit(train.features[mask])
        scalers[policy] = scaler
    return scalers


def _fit_engineered_candidates(
    train: DensePartition,
    scalers: Mapping[str, StandardScaler],
    protocol: Mapping[str, Any],
    monitor: ResourceMonitor,
) -> list[FittedCandidate]:
    definitions = {
        str(item["candidate_id"]): item
        for item in cast(list[dict[str, Any]], protocol["candidates"])
        if str(item["candidate_id"]).startswith("A")
    }
    seed = int(protocol["seed"])
    fitted: list[FittedCandidate] = []
    with threadpool_limits(limits=int(_mapping(protocol, "execution")["thread_count"])):
        for candidate_id in ("A1", "A2", "A3"):
            parameters = _mapping(definitions[candidate_id], "parameters")
            for policy in POLICIES:
                mask = _policy_mask(train.sources, policy)
                values = cast(
                    FloatArray, scalers[policy].transform(train.features[mask])
                )
                estimator = _engineered_estimator(candidate_id, parameters, seed)
                started = time.perf_counter()
                estimator.fit(values, train.labels[mask])
                fitted.append(
                    FittedCandidate(
                        candidate_id=candidate_id,
                        policy=policy,
                        representation="A",
                        estimator=estimator,
                        scaler=scalers[policy],
                        training_seconds=time.perf_counter() - started,
                    )
                )
                monitor.checkpoint()
    return fitted


def _engineered_estimator(
    candidate_id: str, parameters: Mapping[str, Any], seed: int
) -> LogisticRegression | DecisionTreeClassifier | RandomForestClassifier:
    if candidate_id == "A1":
        return LogisticRegression(
            C=float(parameters["C"]),
            max_iter=int(parameters["max_iter"]),
            solver=str(parameters["solver"]),
            random_state=seed,
        )
    if candidate_id == "A2":
        return DecisionTreeClassifier(
            criterion=str(parameters["criterion"]),
            max_depth=int(parameters["max_depth"]),
            min_samples_leaf=int(parameters["min_samples_leaf"]),
            random_state=seed,
        )
    if candidate_id == "A3":
        return RandomForestClassifier(
            n_estimators=int(parameters["n_estimators"]),
            max_depth=int(parameters["max_depth"]),
            min_samples_leaf=int(parameters["min_samples_leaf"]),
            max_features=str(parameters["max_features"]),
            n_jobs=int(parameters["n_jobs"]),
            random_state=seed,
        )
    raise X2BSourceGateError("X2B engineered candidate is unknown")


def _fit_streaming_candidates(
    database: Any,
    scalers: Mapping[str, StandardScaler],
    protocol: Mapping[str, Any],
    monitor: ResourceMonitor,
) -> list[FittedCandidate]:
    definitions = {
        str(item["candidate_id"]): item
        for item in cast(list[dict[str, Any]], protocol["candidates"])
        if not str(item["candidate_id"]).startswith("A")
    }
    execution = _mapping(protocol, "execution")
    dimension = int(_mapping(protocol, "representations")["primary_hash_dimension"])
    models: dict[tuple[str, str], SGDClassifier] = {}
    first_fit: dict[tuple[str, str], bool] = {}
    started: dict[tuple[str, str], float] = {}
    for candidate_id in sorted(definitions):
        loss = "log_loss" if candidate_id in {"B1", "B2", "C1", "C2"} else "hinge"
        for policy in POLICIES:
            key = (candidate_id, policy)
            models[key] = _linear_estimator(protocol, loss)
            first_fit[key] = True
            started[key] = time.perf_counter()
    classes = np.asarray((0, 1), dtype=np.int64)
    with threadpool_limits(limits=int(execution["thread_count"])):
        for _epoch in range(int(execution["linear_epochs"])):
            for batch in _batches(
                database, partition="train", batch_rows=int(execution["batch_rows"])
            ):
                preserving = hash_url_texts(batch.preserving_text, dimension=dimension)
                resistant = hash_url_texts(batch.resistant_text, dimension=dimension)
                for candidate_id in sorted(definitions):
                    character = (
                        resistant if candidate_id in MASKED_CANDIDATES else preserving
                    )
                    combined = candidate_id.startswith("C")
                    for policy in POLICIES:
                        key = (candidate_id, policy)
                        mask = _policy_mask(batch.source_targets, policy)
                        labels = batch.phishing_labels[mask]
                        values: Any = character[mask]
                        if combined:
                            scaled = scalers[policy].transform(batch.features[mask])
                            values = hstack(
                                (csr_matrix(scaled, dtype=np.float32), values),
                                format="csr",
                            )
                        if first_fit[key]:
                            models[key].partial_fit(values, labels, classes=classes)
                            first_fit[key] = False
                        else:
                            models[key].partial_fit(values, labels)
                del preserving, resistant
                monitor.checkpoint()
    fitted = []
    for (candidate_id, policy), estimator in models.items():
        representation = _candidate_representation(candidate_id)
        fitted.append(
            FittedCandidate(
                candidate_id=candidate_id,
                policy=policy,
                representation=representation,
                estimator=estimator,
                scaler=scalers[policy],
                training_seconds=time.perf_counter() - started[(candidate_id, policy)],
            )
        )
    return fitted


def _linear_estimator(protocol: Mapping[str, Any], loss: str) -> SGDClassifier:
    optimizer = _mapping(_mapping(protocol, "execution"), "linear_optimizer")
    return SGDClassifier(
        loss=loss,
        penalty=str(optimizer["penalty"]),
        alpha=float(optimizer["alpha"]),
        learning_rate=str(optimizer["learning_rate"]),
        average=bool(optimizer["average"]),
        fit_intercept=bool(optimizer["fit_intercept"]),
        shuffle=bool(optimizer["shuffle"]),
        random_state=int(protocol["seed"]),
    )


def _candidate_representation(candidate_id: str) -> str:
    if candidate_id.startswith("A"):
        return "A"
    suffix = "D" if candidate_id in MASKED_CANDIDATES else "B"
    return suffix if candidate_id.startswith("B") else f"A+{suffix}"


def _score_candidates(
    database: Any,
    validation: DensePartition,
    fitted: list[FittedCandidate],
    protocol: Mapping[str, Any],
    monitor: ResourceMonitor,
) -> dict[tuple[str, str], FloatArray]:
    score_chunks: dict[tuple[str, str], list[FloatArray]] = {
        (item.candidate_id, item.policy): [] for item in fitted
    }
    engineered = [item for item in fitted if item.candidate_id.startswith("A")]
    streaming = [item for item in fitted if not item.candidate_id.startswith("A")]
    for item in engineered:
        engineered_values = item.scaler.transform(validation.features)
        score_chunks[(item.candidate_id, item.policy)].append(
            _scores(item.estimator, engineered_values)
        )
        monitor.checkpoint()
    execution = _mapping(protocol, "execution")
    dimension = int(_mapping(protocol, "representations")["primary_hash_dimension"])
    with threadpool_limits(limits=int(execution["thread_count"])):
        for batch in _batches(
            database, partition="validation", batch_rows=int(execution["batch_rows"])
        ):
            preserving = hash_url_texts(batch.preserving_text, dimension=dimension)
            resistant = hash_url_texts(batch.resistant_text, dimension=dimension)
            for item in streaming:
                character = (
                    resistant if item.candidate_id in MASKED_CANDIDATES else preserving
                )
                streaming_values: Any = character
                if item.candidate_id.startswith("C"):
                    scaled = item.scaler.transform(batch.features)
                    streaming_values = hstack(
                        (csr_matrix(scaled, dtype=np.float32), character),
                        format="csr",
                    )
                score_chunks[(item.candidate_id, item.policy)].append(
                    _scores(item.estimator, streaming_values)
                )
            del preserving, resistant
            monitor.checkpoint()
    return {key: np.concatenate(chunks) for key, chunks in score_chunks.items()}


def _scores(estimator: Estimator, values: Any) -> FloatArray:
    model = cast(Any, estimator)
    if hasattr(model, "predict_proba"):
        return np.asarray(model.predict_proba(values)[:, 1], dtype=np.float64)
    return np.asarray(model.decision_function(values), dtype=np.float64)


def _candidate_reports(
    fitted: list[FittedCandidate],
    validation: DensePartition,
    scores: Mapping[tuple[str, str], FloatArray],
) -> list[dict[str, Any]]:
    reports = []
    for item in sorted(fitted, key=lambda value: (value.candidate_id, value.policy)):
        candidate_scores = scores[(item.candidate_id, item.policy)]
        selection_mask = _threshold_selection_mask(validation.sources, item.policy)
        threshold = _choose_threshold(
            validation.labels[selection_mask], candidate_scores[selection_mask]
        )
        pooled = _metrics(validation.labels, candidate_scores, threshold)
        per_source = {
            SOURCE_PHI: _metrics(
                validation.labels[validation.sources == 0],
                candidate_scores[validation.sources == 0],
                threshold,
            ),
            SOURCE_PHRESH: _metrics(
                validation.labels[validation.sources == 1],
                candidate_scores[validation.sources == 1],
                threshold,
            ),
        }
        held_source = None
        if item.policy == "phiusiil-only":
            held_source = per_source[SOURCE_PHRESH]
        elif item.policy == "phreshphish-only":
            held_source = per_source[SOURCE_PHI]
        reports.append(
            {
                "candidate_id": item.candidate_id,
                "training_policy": item.policy,
                "representation": item.representation,
                "domain_masked": item.candidate_id in MASKED_CANDIDATES,
                "threshold": threshold,
                "threshold_selected_on": _threshold_partition(item.policy),
                "pooled_validation": pooled,
                "per_source_validation": per_source,
                "held_source_validation": held_source,
                "training_seconds": item.training_seconds,
                "model_size_estimate_bytes": _model_size_estimate(item.estimator),
            }
        )
    return reports


def _threshold_selection_mask(sources: IntArray, policy: str) -> NDArray[np.bool_]:
    if policy == "phiusiil-only":
        return cast(NDArray[np.bool_], sources == 0)
    if policy == "phreshphish-only":
        return cast(NDArray[np.bool_], sources == 1)
    return np.ones(len(sources), dtype=np.bool_)


def _threshold_partition(policy: str) -> str:
    return {
        "natural-pooled": "pooled validation",
        "phiusiil-only": "PhiUSIIL validation only",
        "phreshphish-only": "PhreshPhish TRAIN validation only",
    }[policy]


def _choose_threshold(labels: IntArray, scores: FloatArray) -> float:
    fprs, recalls, thresholds = roc_curve(labels, scores)
    points = [
        (_metrics(labels, scores, float(threshold)), float(threshold))
        for _fpr, _recall, threshold in zip(fprs, recalls, thresholds, strict=True)
        if math.isfinite(float(threshold))
    ]
    feasible = [
        (metrics, threshold)
        for metrics, threshold in points
        if float(metrics["recall"]) >= 0.90 and float(metrics["fpr"]) <= 0.05
    ]
    if feasible:
        return max(feasible, key=lambda item: (item[1], float(item[0]["f1"])))[1]
    return max(
        points,
        key=lambda item: (
            float(item[0]["recall"]) - max(0.0, float(item[0]["fpr"]) - 0.05),
            float(item[0]["f1"]),
            item[1],
        ),
    )[1]


def _metrics(labels: IntArray, scores: FloatArray, threshold: float) -> dict[str, Any]:
    predicted = scores >= threshold
    positive = labels == 1
    tp = int(np.sum(predicted & positive))
    fp = int(np.sum(predicted & ~positive))
    tn = int(np.sum(~predicted & ~positive))
    fn = int(np.sum(~predicted & positive))
    support = len(labels)
    both = support > 0 and set(labels.tolist()) == {0, 1}
    precision = _ratio(tp, tp + fp)
    recall = _ratio(tp, tp + fn)
    return {
        "support": support,
        "prevalence": _ratio(int(np.sum(positive)), support),
        "threshold": threshold,
        "confusion_matrix": {"tn": tn, "fp": fp, "fn": fn, "tp": tp},
        "precision": precision,
        "recall": recall,
        "f1": _ratio(2 * precision * recall, precision + recall),
        "specificity": _ratio(tn, tn + fp),
        "fpr": _ratio(fp, fp + tn),
        "fnr": _ratio(fn, fn + tp),
        "pr_auc": float(average_precision_score(labels, scores)) if both else None,
        "roc_auc": float(roc_auc_score(labels, scores)) if both else None,
    }


def _advancement_decision(
    reports: list[dict[str, Any]],
    source_gate: Mapping[str, Any],
    protocol: Mapping[str, Any],
) -> dict[str, Any]:
    advancement = _mapping(_mapping(protocol, "stage_design"), "advancement")
    by_key = {
        (str(item["candidate_id"]), str(item["training_policy"])): item
        for item in reports
    }
    source_metrics = _mapping(source_gate, "representations")
    assessments: list[dict[str, Any]] = []
    eligible: list[dict[str, Any]] = []
    for candidate_id in [str(item["candidate_id"]) for item in protocol["candidates"]]:
        directions = (
            _mapping(by_key[(candidate_id, "phiusiil-only")], "held_source_validation"),
            _mapping(
                by_key[(candidate_id, "phreshphish-only")], "held_source_validation"
            ),
        )
        passed = all(_passes_floor(metrics, advancement) for metrics in directions)
        representation = _candidate_representation(candidate_id)
        source_roc, source_pr = _source_susceptibility(representation, source_metrics)
        assessment = {
            "candidate_id": candidate_id,
            "passed_reduction_floors": passed,
            "minimum_held_source_pr_auc": min(
                float(item["pr_auc"]) for item in directions
            ),
            "minimum_held_source_roc_auc": min(
                float(item["roc_auc"]) for item in directions
            ),
            "minimum_held_source_recall": min(
                float(item["recall"]) for item in directions
            ),
            "maximum_held_source_fpr": max(float(item["fpr"]) for item in directions),
            "source_susceptibility_roc_auc": source_roc,
            "source_susceptibility_pr_auc": source_pr,
            "domain_masked": candidate_id in MASKED_CANDIDATES,
            "natural_pooled_training_seconds": float(
                by_key[(candidate_id, "natural-pooled")]["training_seconds"]
            ),
            "model_size_estimate_bytes": int(
                by_key[(candidate_id, "natural-pooled")]["model_size_estimate_bytes"]
            ),
        }
        assessments.append(assessment)
        if passed:
            eligible.append(assessment)
    nondominated = [
        item
        for item in eligible
        if not any(_dominates(other, item) for other in eligible if other is not item)
    ]
    candidate_order = {
        str(item["candidate_id"]): index
        for index, item in enumerate(cast(list[dict[str, Any]], protocol["candidates"]))
    }
    ranked = sorted(
        nondominated,
        key=lambda item: (
            -float(item["minimum_held_source_recall"]),
            float(item["maximum_held_source_fpr"]),
            -float(item["minimum_held_source_roc_auc"]),
            -float(item["minimum_held_source_pr_auc"]),
            not bool(item["domain_masked"]),
            float(item["source_susceptibility_roc_auc"]),
            int(item["model_size_estimate_bytes"]),
            float(item["natural_pooled_training_seconds"]),
            candidate_order[str(item["candidate_id"])],
        ),
    )
    maximum = int(advancement["maximum_families"])
    advanced = [str(item["candidate_id"]) for item in ranked[:maximum]]
    return {
        "floor_assessments": assessments,
        "eligible_candidate_ids": [str(item["candidate_id"]) for item in eligible],
        "nondominated_candidate_ids": [
            str(item["candidate_id"]) for item in nondominated
        ],
        "advanced_candidate_ids": advanced,
        "maximum_advance": maximum,
        "met_floor_is_not_artifact_or_product_approval": True,
    }


def _passes_floor(metrics: Mapping[str, Any], advancement: Mapping[str, Any]) -> bool:
    return bool(
        float(metrics["pr_auc"])
        >= float(metrics["prevalence"])
        + float(advancement["minimum_held_source_pr_auc_above_prevalence"])
        and float(metrics["roc_auc"])
        >= float(advancement["minimum_held_source_roc_auc"])
        and float(metrics["recall"]) >= float(advancement["minimum_recall"])
        and float(metrics["fpr"]) <= float(advancement["maximum_fpr"])
    )


def _source_susceptibility(
    representation: str, source_metrics: Mapping[str, Any]
) -> tuple[float, float]:
    names = representation.split("+")
    values = [_mapping(_mapping(source_metrics, name), "overall") for name in names]
    return (
        max(float(item["roc_auc"]) for item in values),
        max(float(item["pr_auc"]) for item in values),
    )


def _dominates(left: Mapping[str, Any], right: Mapping[str, Any]) -> bool:
    maximize = (
        "minimum_held_source_pr_auc",
        "minimum_held_source_roc_auc",
        "minimum_held_source_recall",
    )
    minimize = (
        "maximum_held_source_fpr",
        "source_susceptibility_roc_auc",
        "natural_pooled_training_seconds",
        "model_size_estimate_bytes",
    )
    no_worse = all(float(left[key]) >= float(right[key]) for key in maximize) and all(
        float(left[key]) <= float(right[key]) for key in minimize
    )
    strictly_better = any(
        float(left[key]) > float(right[key]) for key in maximize
    ) or any(float(left[key]) < float(right[key]) for key in minimize)
    return no_worse and strictly_better


def _model_size_estimate(estimator: Estimator) -> int:
    total = 0
    for value in vars(estimator).values():
        if isinstance(value, np.ndarray):
            total += value.nbytes
    if isinstance(estimator, RandomForestClassifier):
        total += sum(
            tree.tree_.capacity
            * (
                tree.tree_.children_left.itemsize * 2
                + tree.tree_.feature.itemsize
                + tree.tree_.threshold.itemsize
                + tree.tree_.value.itemsize * tree.tree_.value.shape[-1]
            )
            for tree in estimator.estimators_
        )
    if isinstance(estimator, DecisionTreeClassifier):
        total += estimator.tree_.capacity * 40
    return int(total)


def _ratio(numerator: float, denominator: float) -> float:
    return numerator / denominator if denominator else 0.0

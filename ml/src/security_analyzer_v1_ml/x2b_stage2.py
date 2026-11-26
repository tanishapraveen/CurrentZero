"""Stage 2 weighting, subgroup, calibration, and selection for frozen X2B."""

from __future__ import annotations

import hashlib
import json
import math
import time
from collections import Counter, defaultdict
from collections.abc import Mapping
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final, cast

import numpy as np
from numpy.typing import NDArray
from scipy.sparse import csr_matrix, hstack
from security_analyzer_v1.modeling.json_io import canonical_json_bytes
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.metrics import roc_curve
from sklearn.preprocessing import StandardScaler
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
    X2BSourceGateError,
    _batches,
    _domain_bucket,
    _mapping,
    _open_database,
    _require_within,
    _training_domain_counts,
    _verify_database,
)
from security_analyzer_v1_ml.x2b_stage1 import (
    MASKED_CANDIDATES,
    DensePartition,
    FittedCandidate,
    _candidate_representation,
    _choose_threshold,
    _engineered_estimator,
    _linear_estimator,
    _load_dense_partition,
    _metrics,
    _model_size_estimate,
    _resource_monitor,
    _score_candidates,
    _scores,
)

REPORT_VERSION: Final = "x2b-stage-2-report-1.0.0"
STAGE2_POLICIES: Final = (
    "phiusiil-only",
    "phreshphish-only",
    "natural-pooled",
    "source-balanced",
    "source-class-balanced",
    "group-capped-source-balanced",
)
MIXED_POLICIES: Final = STAGE2_POLICIES[2:]

FloatArray = NDArray[np.float64]
IntArray = NDArray[np.int64]
BoolArray = NDArray[np.bool_]


@dataclass(frozen=True, slots=True)
class PolicyPlan:
    mask: BoolArray
    weights: FloatArray


@dataclass(frozen=True, slots=True)
class EvaluationMetadata:
    domains: tuple[str, ...]
    targets: tuple[str | None, ...]


def run_stage_2(
    *,
    repository_root: Path,
    protocol_path: Path,
    source_gate_path: Path,
    stage_1_path: Path,
    output_path: Path,
) -> dict[str, Any]:
    """Run only Stage 1 survivors under all frozen Stage 2 policies."""

    root = repository_root.resolve(strict=True)
    protocol = load_x2b_protocol(protocol_path)
    verify_input_digests(protocol, root)
    source_gate = _load_bound_report(
        source_gate_path, protocol, "PASS_CONTINUE_X2B", "source_stop_gate"
    )
    stage_1 = _load_bound_report(stage_1_path, protocol, None, None)
    advanced = _advanced_candidates(stage_1, protocol)
    output = output_path.resolve(strict=False)
    _require_within(output, root)
    if output.exists() or output.is_symlink():
        raise X2BSourceGateError("X2B Stage 2 output already exists")
    output.parent.mkdir(parents=True, exist_ok=True)
    monitor = _resource_monitor(protocol, output.parent)
    monitor.preflight()
    started = time.perf_counter()
    database_path = root / str(_mapping(protocol, "inputs")["database_path"])
    with closing(_open_database(database_path)) as database:
        _verify_database(database, protocol)
        train = _load_dense_partition(database, "train", monitor)
        validation = _load_dense_partition(database, "validation", monitor)
        plans = _policy_plans(train, protocol)
        scalers = _fit_policy_scalers(train, plans)
        fitted = _fit_survivors(
            database, train, plans, scalers, advanced, protocol, monitor
        )
        scoring_started = time.perf_counter()
        scores = _score_candidates(database, validation, fitted, protocol, monitor)
        scoring_seconds = time.perf_counter() - scoring_started
        metadata = _evaluation_metadata(database, "validation")
        domain_counts = _training_domain_counts(database, monitor)
        target_ranks = _training_target_ranks(database)
        reports = _stage2_reports(
            fitted,
            validation,
            metadata,
            scores,
            domain_counts,
            target_ranks,
            protocol,
        )
        selection = _select_candidate(reports, stage_1, source_gate, protocol)
        selected = _find_fitted(fitted, selection)
        calibration = _calibrate_selected(database, selected, protocol, monitor)
        ablations = _existing_comparison_ablations(
            selection, reports, cast(list[dict[str, Any]], stage_1["candidate_reports"])
        )
    report: dict[str, Any] = {
        "report_version": REPORT_VERSION,
        "experiment_id": protocol["experiment_id"],
        "protocol_digest": protocol_digest(protocol),
        "source_gate_sha256": _file_digest(source_gate_path),
        "stage_1_sha256": _file_digest(stage_1_path),
        "advanced_candidate_ids": advanced,
        "training_policy_counts": _policy_count_report(train, plans),
        "candidate_reports": reports,
        "selection": selection,
        "calibration": calibration,
        "ablations_from_frozen_comparisons": ablations,
        "timings": {
            "scoring_seconds": scoring_seconds,
            "total_seconds": time.perf_counter() - started,
        },
        "resources": monitor.report(),
        "boundaries": {
            "final_test_consulted": False,
            "phreshphish_test_consulted": False,
            "new_external_data_used": False,
            "product_changed": False,
            "sprint_3c_started": False,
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


def _load_bound_report(
    path: Path,
    protocol: dict[str, Any],
    expected_status: str | None,
    status_section: str | None,
) -> dict[str, Any]:
    if not path.is_file() or path.is_symlink():
        raise X2BSourceGateError("X2B prerequisite report is unavailable")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise X2BSourceGateError("X2B prerequisite report is invalid") from error
    if not isinstance(value, dict) or value.get("protocol_digest") != protocol_digest(
        protocol
    ):
        raise X2BSourceGateError("X2B prerequisite protocol binding is invalid")
    report = cast(dict[str, Any], value)
    if (
        status_section is not None
        and _mapping(report, status_section).get("status") != expected_status
    ):
        raise X2BSourceGateError("X2B prerequisite status blocks Stage 2")
    return report


def _advanced_candidates(
    stage_1: Mapping[str, Any], protocol: Mapping[str, Any]
) -> list[str]:
    advancement = _mapping(stage_1, "advancement")
    value = advancement.get("advanced_candidate_ids")
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise X2BSourceGateError("X2B Stage 1 advancement is invalid")
    approved = {str(item["candidate_id"]) for item in protocol["candidates"]}
    advanced = cast(list[str], value)
    if not advanced:
        raise X2BSourceGateError("X2B Stage 1 advanced no scientifically viable family")
    if (
        len(advanced) > 3
        or len(set(advanced)) != len(advanced)
        or not set(advanced) <= approved
    ):
        raise X2BSourceGateError("X2B Stage 1 advancement exceeds the frozen rule")
    return advanced


def _policy_plans(
    train: DensePartition, protocol: Mapping[str, Any]
) -> dict[str, PolicyPlan]:
    count = len(train.labels)
    all_rows = np.ones(count, dtype=np.bool_)
    phi = cast(BoolArray, train.sources == 0)
    phresh = cast(BoolArray, train.sources == 1)
    natural = np.ones(count, dtype=np.float64)
    source_weights = _balanced_weights(train.sources, all_rows)
    cell_ids = train.sources * 2 + train.labels
    cell_weights = _balanced_weights(cell_ids, all_rows)
    cap = int(_mapping(protocol, "stage_design")["group_cap_rows_per_hard_component"])
    capped = _group_cap_mask(train.groups, cap)
    capped_source_weights = _balanced_weights(train.sources, capped)
    return {
        "phiusiil-only": PolicyPlan(phi, natural),
        "phreshphish-only": PolicyPlan(phresh, natural),
        "natural-pooled": PolicyPlan(all_rows, natural),
        "source-balanced": PolicyPlan(all_rows, source_weights),
        "source-class-balanced": PolicyPlan(all_rows, cell_weights),
        "group-capped-source-balanced": PolicyPlan(capped, capped_source_weights),
    }


def _balanced_weights(values: IntArray, mask: BoolArray) -> FloatArray:
    selected = values[mask]
    counts = Counter(int(value) for value in selected)
    if not counts or any(count <= 0 for count in counts.values()):
        raise X2BSourceGateError("X2B balancing policy has empty cells")
    total = len(selected)
    cell_count = len(counts)
    weights = np.ones(len(values), dtype=np.float64)
    for value, count in counts.items():
        weights[(values == value) & mask] = total / (cell_count * count)
    return weights


def _group_cap_mask(groups: tuple[str, ...], cap: int) -> BoolArray:
    if cap <= 0:
        raise X2BSourceGateError("X2B group cap is invalid")
    counts: Counter[str] = Counter()
    selected = np.zeros(len(groups), dtype=np.bool_)
    for index, group in enumerate(groups):
        if counts[group] < cap:
            selected[index] = True
            counts[group] += 1
    return selected


def _fit_policy_scalers(
    train: DensePartition, plans: Mapping[str, PolicyPlan]
) -> dict[str, StandardScaler]:
    output: dict[str, StandardScaler] = {}
    for policy, plan in plans.items():
        scaler = StandardScaler(with_mean=False, with_std=True, copy=True)
        scaler.fit(
            train.features[plan.mask],
            sample_weight=plan.weights[plan.mask],
        )
        output[policy] = scaler
    return output


def _fit_survivors(
    database: Any,
    train: DensePartition,
    plans: Mapping[str, PolicyPlan],
    scalers: Mapping[str, StandardScaler],
    advanced: list[str],
    protocol: Mapping[str, Any],
    monitor: ResourceMonitor,
) -> list[FittedCandidate]:
    definitions = {
        str(item["candidate_id"]): item
        for item in cast(list[dict[str, Any]], protocol["candidates"])
    }
    fitted = _fit_dense_survivors(
        train,
        plans,
        scalers,
        [item for item in advanced if item.startswith("A")],
        definitions,
        protocol,
        monitor,
    )
    fitted.extend(
        _fit_linear_survivors(
            database,
            train,
            plans,
            scalers,
            [item for item in advanced if not item.startswith("A")],
            protocol,
            monitor,
        )
    )
    return fitted


def _fit_dense_survivors(
    train: DensePartition,
    plans: Mapping[str, PolicyPlan],
    scalers: Mapping[str, StandardScaler],
    candidates: list[str],
    definitions: Mapping[str, dict[str, Any]],
    protocol: Mapping[str, Any],
    monitor: ResourceMonitor,
) -> list[FittedCandidate]:
    fitted = []
    with threadpool_limits(limits=int(_mapping(protocol, "execution")["thread_count"])):
        for candidate_id in candidates:
            parameters = _mapping(definitions[candidate_id], "parameters")
            for policy in STAGE2_POLICIES:
                plan = plans[policy]
                values = scalers[policy].transform(train.features[plan.mask])
                estimator = _engineered_estimator(
                    candidate_id, parameters, int(protocol["seed"])
                )
                started = time.perf_counter()
                estimator.fit(
                    values,
                    train.labels[plan.mask],
                    sample_weight=plan.weights[plan.mask],
                )
                fitted.append(
                    FittedCandidate(
                        candidate_id,
                        policy,
                        "A",
                        estimator,
                        scalers[policy],
                        time.perf_counter() - started,
                    )
                )
                monitor.checkpoint()
    return fitted


def _fit_linear_survivors(
    database: Any,
    train: DensePartition,
    plans: Mapping[str, PolicyPlan],
    scalers: Mapping[str, StandardScaler],
    candidates: list[str],
    protocol: Mapping[str, Any],
    monitor: ResourceMonitor,
) -> list[FittedCandidate]:
    if not candidates:
        return []
    execution = _mapping(protocol, "execution")
    dimension = int(_mapping(protocol, "representations")["primary_hash_dimension"])
    models: dict[tuple[str, str], SGDClassifier] = {}
    first: dict[tuple[str, str], bool] = {}
    elapsed: dict[tuple[str, str], float] = defaultdict(float)
    for candidate_id in candidates:
        loss = "log_loss" if candidate_id in {"B1", "B2", "C1", "C2"} else "hinge"
        for policy in STAGE2_POLICIES:
            key = (candidate_id, policy)
            models[key] = _linear_estimator(protocol, loss)
            first[key] = True
    classes = np.asarray((0, 1), dtype=np.int64)
    with threadpool_limits(limits=int(execution["thread_count"])):
        for _epoch in range(int(execution["linear_epochs"])):
            offset = 0
            for batch in _batches(
                database, partition="train", batch_rows=int(execution["batch_rows"])
            ):
                length = len(batch.phishing_labels)
                preserve_needed = any(
                    item not in MASKED_CANDIDATES for item in candidates
                )
                resistant_needed = any(item in MASKED_CANDIDATES for item in candidates)
                preserving = (
                    hash_url_texts(batch.preserving_text, dimension=dimension)
                    if preserve_needed
                    else None
                )
                resistant = (
                    hash_url_texts(batch.resistant_text, dimension=dimension)
                    if resistant_needed
                    else None
                )
                for candidate_id in candidates:
                    character = (
                        resistant if candidate_id in MASKED_CANDIDATES else preserving
                    )
                    if character is None:
                        raise X2BSourceGateError(
                            "X2B character representation is missing"
                        )
                    combined = candidate_id.startswith("C")
                    for policy in STAGE2_POLICIES:
                        key = (candidate_id, policy)
                        plan = plans[policy]
                        mask = plan.mask[offset : offset + length]
                        weights = plan.weights[offset : offset + length][mask]
                        values: Any = character[mask]
                        if combined:
                            scaled = scalers[policy].transform(batch.features[mask])
                            values = hstack(
                                (csr_matrix(scaled, dtype=np.float32), values),
                                format="csr",
                            )
                        fit_started = time.perf_counter()
                        if first[key]:
                            models[key].partial_fit(
                                values,
                                batch.phishing_labels[mask],
                                classes=classes,
                                sample_weight=weights,
                            )
                            first[key] = False
                        else:
                            models[key].partial_fit(
                                values,
                                batch.phishing_labels[mask],
                                sample_weight=weights,
                            )
                        elapsed[key] += time.perf_counter() - fit_started
                offset += length
                monitor.checkpoint()
            if offset != len(train.labels):
                raise X2BSourceGateError("X2B Stage 2 row order changed")
    return [
        FittedCandidate(
            candidate_id,
            policy,
            _candidate_representation(candidate_id),
            estimator,
            scalers[policy],
            elapsed[(candidate_id, policy)],
        )
        for (candidate_id, policy), estimator in models.items()
    ]


def _evaluation_metadata(database: Any, partition: str) -> EvaluationMetadata:
    rows = database.execute(
        "SELECT registered_domain_digest, target_digest FROM records "
        "WHERE partition_name = ? ORDER BY record_id",
        (partition,),
    ).fetchall()
    if not rows:
        raise X2BSourceGateError("X2B subgroup metadata is unavailable")
    return EvaluationMetadata(
        domains=tuple(str(row[0]) for row in rows),
        targets=tuple(None if row[1] is None else str(row[1]) for row in rows),
    )


def _training_target_ranks(database: Any) -> dict[str, int]:
    rows = database.execute(
        "SELECT target_digest, COUNT(*) FROM records "
        "WHERE partition_name = 'train' AND target_digest IS NOT NULL "
        "GROUP BY target_digest ORDER BY COUNT(*) DESC, target_digest"
    ).fetchall()
    return {str(target): rank for rank, (target, _count) in enumerate(rows, start=1)}


def _stage2_reports(
    fitted: list[FittedCandidate],
    validation: DensePartition,
    metadata: EvaluationMetadata,
    scores: Mapping[tuple[str, str], FloatArray],
    domain_counts: Mapping[str, int],
    target_ranks: Mapping[str, int],
    protocol: Mapping[str, Any],
) -> list[dict[str, Any]]:
    if len(metadata.domains) != len(validation.labels):
        raise X2BSourceGateError("X2B subgroup row order changed")
    domain_buckets = np.asarray(
        [_domain_bucket(domain_counts.get(domain, 1)) for domain in metadata.domains]
    )
    target_buckets = np.asarray(
        [_target_bucket(target, target_ranks) for target in metadata.targets]
    )
    reports = []
    for item in sorted(fitted, key=lambda value: (value.candidate_id, value.policy)):
        candidate_scores = scores[(item.candidate_id, item.policy)]
        selection_mask = _policy_threshold_mask(validation.sources, item.policy)
        threshold = _choose_threshold(
            validation.labels[selection_mask], candidate_scores[selection_mask]
        )
        pooled = _metrics(validation.labels, candidate_scores, threshold)
        report = {
            "candidate_id": item.candidate_id,
            "training_policy": item.policy,
            "representation": item.representation,
            "domain_masked": item.candidate_id in MASKED_CANDIDATES,
            "threshold": threshold,
            "threshold_selected_on": _threshold_label(item.policy),
            "pooled_validation": pooled,
            "per_source_validation": {
                SOURCE_PHI: _masked_metrics(
                    validation.labels,
                    candidate_scores,
                    validation.sources == 0,
                    threshold,
                    validation.groups,
                ),
                SOURCE_PHRESH: _masked_metrics(
                    validation.labels,
                    candidate_scores,
                    validation.sources == 1,
                    threshold,
                    validation.groups,
                ),
            },
            "by_domain_frequency": {
                name: _masked_metrics(
                    validation.labels,
                    candidate_scores,
                    domain_buckets == name,
                    threshold,
                    validation.groups,
                )
                for name in (
                    "singleton",
                    "rare",
                    "common",
                    "frequent",
                    "highest_concentration",
                )
            },
            "by_target_concentration": {
                name: _masked_metrics(
                    validation.labels,
                    candidate_scores,
                    target_buckets == name,
                    threshold,
                    validation.groups,
                )
                for name in ("target-null", "rank-1", "ranks-2-10", "rank-11+")
            },
            "group_bootstrap_interval": _group_bootstrap_interval(
                validation.labels,
                candidate_scores,
                threshold,
                validation.groups,
                protocol,
            ),
            "operating_curve": _operating_curve(validation.labels, candidate_scores),
            "training_seconds": item.training_seconds,
            "model_size_estimate_bytes": _model_size_estimate(item.estimator),
        }
        reports.append(report)
    return reports


def _policy_threshold_mask(sources: IntArray, policy: str) -> BoolArray:
    if policy == "phiusiil-only":
        return cast(BoolArray, sources == 0)
    if policy == "phreshphish-only":
        return cast(BoolArray, sources == 1)
    return np.ones(len(sources), dtype=np.bool_)


def _threshold_label(policy: str) -> str:
    if policy == "phiusiil-only":
        return "PhiUSIIL validation only"
    if policy == "phreshphish-only":
        return "PhreshPhish TRAIN validation only"
    return "pooled validation"


def _target_bucket(target: str | None, ranks: Mapping[str, int]) -> str:
    if target is None:
        return "target-null"
    rank = ranks.get(target, 11)
    if rank == 1:
        return "rank-1"
    if rank <= 10:
        return "ranks-2-10"
    return "rank-11+"


def _masked_metrics(
    labels: IntArray,
    scores: FloatArray,
    mask: NDArray[np.bool_],
    threshold: float,
    groups: tuple[str, ...],
) -> dict[str, Any]:
    selected = np.flatnonzero(mask)
    if len(selected) == 0:
        return {"support": 0, "limitation": "no eligible validation rows"}
    metrics = _metrics(labels[selected], scores[selected], threshold)
    group_count = len({groups[int(index)] for index in selected})
    metrics["independent_group_count"] = group_count
    metrics["effective_group_support"] = _effective_support(
        [groups[int(index)] for index in selected]
    )
    return metrics


def _effective_support(groups: list[str]) -> float:
    counts = Counter(groups)
    total = len(groups)
    return (
        1.0 / sum((count / total) ** 2 for count in counts.values()) if total else 0.0
    )


def _group_bootstrap_interval(
    labels: IntArray,
    scores: FloatArray,
    threshold: float,
    groups: tuple[str, ...],
    protocol: Mapping[str, Any],
) -> dict[str, Any]:
    settings = _mapping(_mapping(protocol, "evaluation"), "confidence_intervals")
    grouped: dict[str, list[int]] = defaultdict(list)
    for index, group in enumerate(groups):
        grouped[group].append(index)
    ordered = sorted(grouped)
    if len(ordered) < int(settings["minimum_groups"]) or len(labels) < int(
        settings["minimum_rows"]
    ):
        return {
            "available": False,
            "limitation": "support below frozen hard-component bootstrap minimum",
        }
    predicted = scores >= threshold
    group_values = np.zeros((len(ordered), 4), dtype=np.int64)
    for group_index, group in enumerate(ordered):
        indices = np.asarray(grouped[group], dtype=np.int64)
        positive = labels[indices] == 1
        selected = predicted[indices]
        group_values[group_index] = (
            np.sum(selected & positive),
            np.sum(~selected & positive),
            np.sum(selected & ~positive),
            np.sum(~selected & ~positive),
        )
    generator = np.random.default_rng(int(protocol["seed"]))
    recalls = []
    fprs = []
    for _ in range(int(settings["replicates"])):
        chosen = generator.integers(0, len(ordered), size=len(ordered))
        tp, fn, fp, tn = np.sum(group_values[chosen], axis=0).tolist()
        recalls.append(_ratio(tp, tp + fn))
        fprs.append(_ratio(fp, fp + tn))
    return {
        "available": True,
        "method": settings["method"],
        "replicates": int(settings["replicates"]),
        "confidence": float(settings["confidence"]),
        "recall_interval": _percentile_interval(recalls),
        "fpr_interval": _percentile_interval(fprs),
    }


def _percentile_interval(values: list[float]) -> list[float]:
    return [float(np.quantile(values, 0.025)), float(np.quantile(values, 0.975))]


def _operating_curve(labels: IntArray, scores: FloatArray) -> list[dict[str, Any]]:
    _fprs, _recalls, thresholds = roc_curve(labels, scores)
    finite = np.asarray(
        [float(value) for value in thresholds if math.isfinite(float(value))],
        dtype=np.float64,
    )
    if len(finite) == 0:
        raise X2BSourceGateError("X2B operating curve has no finite threshold")
    indices = np.unique(
        np.linspace(0, len(finite) - 1, num=min(25, len(finite)), dtype=np.int64)
    )
    return [_metrics(labels, scores, float(finite[index])) for index in indices]


def _select_candidate(
    reports: list[dict[str, Any]],
    stage_1: Mapping[str, Any],
    source_gate: Mapping[str, Any],
    protocol: Mapping[str, Any],
) -> dict[str, Any]:
    floor_assessments = {
        str(item["candidate_id"]): item
        for item in _mapping(stage_1, "advancement")["floor_assessments"]
    }
    source_metrics = _mapping(source_gate, "representations")
    candidates = [
        item for item in reports if str(item["training_policy"]) in MIXED_POLICIES
    ]
    order = {
        str(item["candidate_id"]): index
        for index, item in enumerate(cast(list[dict[str, Any]], protocol["candidates"]))
    }

    def rank(item: Mapping[str, Any]) -> tuple[Any, ...]:
        metrics = _mapping(item, "pooled_validation")
        candidate_id = str(item["candidate_id"])
        held = floor_assessments[candidate_id]
        representation = _candidate_representation(candidate_id).split("+")
        susceptibility = max(
            float(_mapping(_mapping(source_metrics, name), "overall")["roc_auc"])
            for name in representation
        )
        feasible = float(metrics["recall"]) >= 0.90 and float(metrics["fpr"]) <= 0.05
        return (
            not feasible,
            -float(metrics["recall"]),
            float(metrics["fpr"]),
            -float(held["minimum_held_source_recall"]),
            float(held["maximum_held_source_fpr"]),
            -float(metrics["pr_auc"]),
            not bool(item["domain_masked"]),
            susceptibility,
            int(item["model_size_estimate_bytes"]),
            float(item["training_seconds"]),
            order[candidate_id],
            STAGE2_POLICIES.index(str(item["training_policy"])),
        )

    selected = min(candidates, key=rank)
    return {
        "candidate_id": selected["candidate_id"],
        "training_policy": selected["training_policy"],
        "representation": selected["representation"],
        "threshold": selected["threshold"],
        "rationale": (
            "Frozen safety-priority ordering over validation only: provisional "
            "operating feasibility, recall/FNR, FPR, held-source stability, PR-AUC, "
            "domain masking, source susceptibility, size, runtime, and simplicity."
        ),
        "artifact_approved": False,
        "product_role_approved": False,
    }


def _find_fitted(
    fitted: list[FittedCandidate], selection: Mapping[str, Any]
) -> FittedCandidate:
    for item in fitted:
        if (
            item.candidate_id == selection["candidate_id"]
            and item.policy == selection["training_policy"]
        ):
            return item
    raise X2BSourceGateError("X2B selected fitted model is unavailable")


def _calibrate_selected(
    database: Any,
    selected: FittedCandidate,
    protocol: Mapping[str, Any],
    monitor: ResourceMonitor,
) -> dict[str, Any]:
    calibration = _load_dense_partition(database, "calibration", monitor)
    scores = _score_one_partition(
        database, "calibration", calibration, selected, protocol, monitor
    )
    calibrator = LogisticRegression(
        solver="lbfgs", random_state=int(protocol["seed"]), max_iter=1000
    )
    calibrator.fit(scores.reshape(-1, 1), calibration.labels)
    probabilities = np.asarray(
        calibrator.predict_proba(scores.reshape(-1, 1))[:, 1], dtype=np.float64
    )
    bins = int(_mapping(protocol, "calibration")["reliability_bins"])
    return {
        "method": "single global Platt/sigmoid logistic fit",
        "fit_partition": "calibration",
        "separate_source_calibrators": False,
        "overall": _calibration_quality(calibration.labels, probabilities, bins),
        "per_source": {
            SOURCE_PHI: _calibration_quality(
                calibration.labels[calibration.sources == 0],
                probabilities[calibration.sources == 0],
                bins,
            ),
            SOURCE_PHRESH: _calibration_quality(
                calibration.labels[calibration.sources == 1],
                probabilities[calibration.sources == 1],
                bins,
            ),
        },
        "class_conditional": {
            "benign": _calibration_quality(
                calibration.labels[calibration.labels == 0],
                probabilities[calibration.labels == 0],
                bins,
            ),
            "phishing": _calibration_quality(
                calibration.labels[calibration.labels == 1],
                probabilities[calibration.labels == 1],
                bins,
            ),
        },
        "calibrator_size_estimate_bytes": _model_size_estimate(calibrator),
    }


def _score_one_partition(
    database: Any,
    partition: str,
    dense: DensePartition,
    selected: FittedCandidate,
    protocol: Mapping[str, Any],
    monitor: ResourceMonitor,
) -> FloatArray:
    if selected.candidate_id.startswith("A"):
        return _scores(selected.estimator, selected.scaler.transform(dense.features))
    dimension = int(_mapping(protocol, "representations")["primary_hash_dimension"])
    chunks = []
    for batch in _batches(
        database,
        partition=partition,
        batch_rows=int(_mapping(protocol, "execution")["batch_rows"]),
    ):
        character = hash_url_texts(
            batch.resistant_text
            if selected.candidate_id in MASKED_CANDIDATES
            else batch.preserving_text,
            dimension=dimension,
        )
        values: Any = character
        if selected.candidate_id.startswith("C"):
            scaled = selected.scaler.transform(batch.features)
            values = hstack(
                (csr_matrix(scaled, dtype=np.float32), character), format="csr"
            )
        chunks.append(_scores(selected.estimator, values))
        monitor.checkpoint()
    return np.concatenate(chunks)


def _calibration_quality(
    labels: IntArray, probabilities: FloatArray, bins: int
) -> dict[str, Any]:
    clipped = np.clip(probabilities, 1e-15, 1 - 1e-15)
    float_labels = labels.astype(np.float64)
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
        observed_rate = float(np.mean(float_labels[selected])) if count else None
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
    return {
        "support": len(labels),
        "brier_score": float(np.mean((probabilities - float_labels) ** 2)),
        "log_loss": float(
            -np.mean(
                float_labels * np.log(clipped)
                + (1 - float_labels) * np.log(1 - clipped)
            )
        ),
        "expected_calibration_error": ece,
        "reliability_bins": reliability,
    }


def _existing_comparison_ablations(
    selection: Mapping[str, Any],
    stage2_reports: list[dict[str, Any]],
    stage1_reports: list[dict[str, Any]],
) -> dict[str, Any]:
    candidate_id = str(selection["candidate_id"])
    policy = str(selection["training_policy"])
    selected = _report_lookup(stage2_reports, candidate_id, policy)
    natural = _report_lookup(stage2_reports, candidate_id, "natural-pooled")
    source_balanced = _report_lookup(stage2_reports, candidate_id, "source-balanced")
    pair = {
        "B1": "B2",
        "B2": "B1",
        "B3": "B4",
        "B4": "B3",
        "C1": "C2",
        "C2": "C1",
        "C3": "C4",
        "C4": "C3",
    }.get(candidate_id)
    domain_comparison = None
    if pair is not None:
        domain_comparison = {
            "selected": _report_lookup(stage1_reports, candidate_id, "natural-pooled")[
                "pooled_validation"
            ],
            "paired_domain_control": _report_lookup(
                stage1_reports, pair, "natural-pooled"
            )["pooled_validation"],
        }
    return {
        "selected_validation": selected["pooled_validation"],
        "registered_domain_masking_and_suffix_removal": domain_comparison,
        "source_balancing_off_on": {
            "natural_pooled": natural["pooled_validation"],
            "source_balanced": source_balanced["pooled_validation"],
        },
        "feature_group_retraining": (
            "reported by the bounded post-selection ablation stage"
        ),
        "user_facing_feature_weights_exposed": False,
    }


def _report_lookup(
    reports: list[dict[str, Any]], candidate_id: str, policy: str
) -> dict[str, Any]:
    for report in reports:
        if (
            report["candidate_id"] == candidate_id
            and report["training_policy"] == policy
        ):
            return report
    raise X2BSourceGateError("X2B comparison report is unavailable")


def _policy_count_report(
    train: DensePartition, plans: Mapping[str, PolicyPlan]
) -> dict[str, Any]:
    component_count = len(set(train.groups))
    output = {}
    for policy, plan in plans.items():
        mask = plan.mask
        output[policy] = {
            "rows_before_policy": len(train.labels),
            "rows_after_policy": int(np.sum(mask)),
            "components_before_policy": component_count,
            "components_after_policy": len(
                {train.groups[index] for index in np.flatnonzero(mask)}
            ),
            "class_counts": {
                "benign": int(np.sum((train.labels == 0) & mask)),
                "phishing": int(np.sum((train.labels == 1) & mask)),
            },
            "source_counts": {
                SOURCE_PHI: int(np.sum((train.sources == 0) & mask)),
                SOURCE_PHRESH: int(np.sum((train.sources == 1) & mask)),
            },
            "mean_selected_weight": float(np.mean(plan.weights[mask])),
        }
    return output


def _file_digest(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _ratio(numerator: int, denominator: int) -> float:
    return numerator / denominator if denominator else 0.0

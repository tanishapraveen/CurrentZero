"""Frozen bounded hash-size diagnostic for X2B Representation D."""

from __future__ import annotations

import hashlib
import json
import time
from collections import defaultdict
from collections.abc import Mapping
from contextlib import closing
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Final, cast

import numpy as np
from numpy.typing import NDArray
from security_analyzer_v1.modeling.json_io import canonical_json_bytes
from sklearn.linear_model import SGDClassifier
from threadpoolctl import threadpool_limits

from security_analyzer_v1_ml.character_hashing import (
    analyze_hash_capacity,
    hash_url_texts,
)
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
    _binary_metrics,
    _mapping,
    _open_database,
    _require_within,
    _verify_database,
)
from security_analyzer_v1_ml.x2b_stage1 import (
    _choose_threshold,
    _linear_estimator,
    _metrics,
    _model_size_estimate,
    _resource_monitor,
)
from security_analyzer_v1_ml.x2b_stage2 import _balanced_weights

REPORT_VERSION: Final = "x2b-hash-diagnostic-report-1.0.0"

FloatArray = NDArray[np.float64]
IntArray = NDArray[np.int64]


@dataclass(frozen=True, slots=True)
class DiagnosticSample:
    texts: tuple[str, ...]
    labels: IntArray
    sources: IntArray
    groups: tuple[str, ...]


def run_hash_diagnostic(
    *,
    repository_root: Path,
    protocol_path: Path,
    source_gate_path: Path,
    stage_1_path: Path,
    output_path: Path,
) -> dict[str, Any]:
    """Compare only 2^18, 2^19, and 2^20 on frozen whole-group samples."""

    root = repository_root.resolve(strict=True)
    protocol = load_x2b_protocol(protocol_path)
    verify_input_digests(protocol, root)
    _verify_prerequisite(source_gate_path, protocol, source_gate=True)
    _verify_prerequisite(stage_1_path, protocol, source_gate=False)
    output = output_path.resolve(strict=False)
    _require_within(output, root)
    if output.exists() or output.is_symlink():
        raise X2BSourceGateError("X2B hash-diagnostic output already exists")
    output.parent.mkdir(parents=True, exist_ok=True)
    monitor = _resource_monitor(protocol, output.parent)
    monitor.preflight()
    started = time.perf_counter()
    database_path = root / str(_mapping(protocol, "inputs")["database_path"])
    hashing = _mapping(protocol, "hash_diagnostic")
    with closing(_open_database(database_path)) as database:
        _verify_database(database, protocol)
        training_groups = _select_whole_groups(
            database,
            partition="train",
            row_cap=int(hashing["training_row_cap"]),
            seed=int(protocol["seed"]),
        )
        validation_groups = _select_whole_groups(
            database,
            partition="validation",
            row_cap=int(hashing["validation_row_cap"]),
            seed=int(protocol["seed"]),
        )
        train = _load_sample(database, "train", training_groups, monitor)
        validation = _load_sample(database, "validation", validation_groups, monitor)
    capacity = analyze_hash_capacity(
        list(validation.texts), estimated_total_rows=len(validation.texts)
    )
    capacity_by_dimension = {item.dimension: item for item in capacity.capacities}
    results = []
    for dimension in cast(list[int], hashing["dimensions"]):
        dimension_started = time.perf_counter()
        phishing_model, source_model = _fit_models(train, dimension, protocol, monitor)
        phishing_scores, source_scores, preprocessing_seconds = _score_models(
            validation, phishing_model, source_model, dimension, protocol, monitor
        )
        threshold = _choose_threshold(validation.labels, phishing_scores)
        results.append(
            {
                "dimension": dimension,
                "collision_capacity": asdict(capacity_by_dimension[dimension]),
                "phishing_metrics": _metrics(
                    validation.labels, phishing_scores, threshold
                ),
                "source_metrics": _binary_metrics(validation.sources, source_scores),
                "phishing_model_size_estimate_bytes": _model_size_estimate(
                    phishing_model
                ),
                "source_model_size_estimate_bytes": _model_size_estimate(source_model),
                "preprocessing_seconds": preprocessing_seconds,
                "total_dimension_seconds": time.perf_counter() - dimension_started,
                "resources_after_dimension": monitor.report(),
            }
        )
    report: dict[str, Any] = {
        "report_version": REPORT_VERSION,
        "experiment_id": protocol["experiment_id"],
        "protocol_digest": protocol_digest(protocol),
        "selection": {
            "unit": "whole frozen hard component",
            "training": _sample_summary(train),
            "validation": _sample_summary(validation),
            "resampled_after_results": False,
        },
        "collision_analysis": {
            "document_count": capacity.document_count,
            "sampled_ngram_occurrences": capacity.sampled_ngram_occurrences,
            "distinct_ngram_count": capacity.distinct_ngram_count,
            "truncated": capacity.truncated,
            "elapsed_seconds": capacity.elapsed_seconds,
            "vocabulary_persisted": capacity.vocabulary_persisted,
        },
        "dimensions": results,
        "timings": {"total_seconds": time.perf_counter() - started},
        "resources": monitor.report(),
        "boundaries": {
            "final_test_consulted": False,
            "phreshphish_test_consulted": False,
            "calibration_partition_consulted": False,
            "new_external_data_used": False,
        },
        "privacy": {
            "aggregate_report_only": True,
            "raw_urls_persisted": False,
            "row_predictions_persisted": False,
            "raw_ngrams_or_vocabulary_persisted": False,
            "model_binaries_persisted": False,
        },
    }
    output.write_bytes(canonical_json_bytes(report))
    return report


def _verify_prerequisite(
    path: Path, protocol: dict[str, Any], *, source_gate: bool
) -> None:
    if not path.is_file() or path.is_symlink():
        raise X2BSourceGateError("X2B hash prerequisite is unavailable")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise X2BSourceGateError("X2B hash prerequisite is invalid") from error
    if not isinstance(value, dict) or value.get("protocol_digest") != protocol_digest(
        protocol
    ):
        raise X2BSourceGateError("X2B hash prerequisite binding is invalid")
    if source_gate and _mapping(value, "source_stop_gate").get("status") != (
        "PASS_CONTINUE_X2B"
    ):
        raise X2BSourceGateError("X2B source gate blocks the hash diagnostic")


def _select_whole_groups(
    database: Any, *, partition: str, row_cap: int, seed: int
) -> set[str]:
    if row_cap <= 0:
        raise X2BSourceGateError("X2B hash sample cap is invalid")
    grouped: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0, 0])
    for group, source, label, count in database.execute(
        "SELECT hard_component_id, source, label, COUNT(*) FROM records "
        "WHERE partition_name = ? GROUP BY hard_component_id, source, label",
        (partition,),
    ):
        if group is None:
            raise X2BSourceGateError("X2B hash sample has a missing hard component")
        source_index = 0 if str(source) == SOURCE_PHI else 1
        grouped[str(group)][source_index * 2 + int(label)] = int(count)
    queues: list[list[tuple[str, str]]] = [[], [], [], []]
    for group, cells in grouped.items():
        for cell, count in enumerate(cells):
            if count:
                source = SOURCE_PHI if cell < 2 else SOURCE_PHRESH
                label = cell % 2
                key = f"{seed}|{partition}|{source}|{label}|{group}"
                queues[cell].append((hashlib.sha256(key.encode()).hexdigest(), group))
    for queue in queues:
        queue.sort()
    positions = [0, 0, 0, 0]
    cell_totals = [0, 0, 0, 0]
    selected: set[str] = set()
    selected_rows = 0
    blocked: set[str] = set()
    while selected_rows < row_cap:
        candidate_cells = [
            cell for cell in range(4) if positions[cell] < len(queues[cell])
        ]
        if not candidate_cells:
            break
        cell = min(candidate_cells, key=lambda item: (cell_totals[item], item))
        _digest, group = queues[cell][positions[cell]]
        positions[cell] += 1
        if group in selected or group in blocked:
            continue
        size = sum(grouped[group])
        if selected_rows + size > row_cap:
            blocked.add(group)
            continue
        selected.add(group)
        selected_rows += size
        for index, count in enumerate(grouped[group]):
            cell_totals[index] += count
    if not selected:
        raise X2BSourceGateError("X2B hash sample selection is empty")
    return selected


def _load_sample(
    database: Any,
    partition: str,
    selected_groups: set[str],
    monitor: ResourceMonitor,
) -> DiagnosticSample:
    texts: list[str] = []
    labels: list[int] = []
    sources: list[int] = []
    groups: list[str] = []
    for batch in _batches(database, partition=partition, batch_rows=2048):
        for index, group in enumerate(batch.hard_components):
            if group in selected_groups:
                texts.append(batch.resistant_text[index])
                labels.append(int(batch.phishing_labels[index]))
                sources.append(int(batch.source_targets[index]))
                groups.append(group)
        monitor.checkpoint()
    if not texts or set(labels) != {0, 1} or set(sources) != {0, 1}:
        raise X2BSourceGateError("X2B hash sample lacks a source or class")
    return DiagnosticSample(
        texts=tuple(texts),
        labels=np.asarray(labels, dtype=np.int64),
        sources=np.asarray(sources, dtype=np.int64),
        groups=tuple(groups),
    )


def _fit_models(
    sample: DiagnosticSample,
    dimension: int,
    protocol: Mapping[str, Any],
    monitor: ResourceMonitor,
) -> tuple[SGDClassifier, SGDClassifier]:
    phishing = _linear_estimator(protocol, "log_loss")
    source = _linear_estimator(protocol, "log_loss")
    classes = np.asarray((0, 1), dtype=np.int64)
    source_weights = _balanced_weights(
        sample.sources, np.ones(len(sample.sources), dtype=np.bool_)
    )
    execution = _mapping(protocol, "execution")
    batch_rows = int(execution["batch_rows"])
    first = True
    with threadpool_limits(limits=int(execution["thread_count"])):
        for _epoch in range(int(execution["linear_epochs"])):
            for start in range(0, len(sample.labels), batch_rows):
                stop = min(start + batch_rows, len(sample.labels))
                matrix = hash_url_texts(sample.texts[start:stop], dimension=dimension)
                if first:
                    phishing.partial_fit(
                        matrix, sample.labels[start:stop], classes=classes
                    )
                    source.partial_fit(
                        matrix,
                        sample.sources[start:stop],
                        classes=classes,
                        sample_weight=source_weights[start:stop],
                    )
                    first = False
                else:
                    phishing.partial_fit(matrix, sample.labels[start:stop])
                    source.partial_fit(
                        matrix,
                        sample.sources[start:stop],
                        sample_weight=source_weights[start:stop],
                    )
                monitor.checkpoint()
    return phishing, source


def _score_models(
    sample: DiagnosticSample,
    phishing: SGDClassifier,
    source: SGDClassifier,
    dimension: int,
    protocol: Mapping[str, Any],
    monitor: ResourceMonitor,
) -> tuple[FloatArray, FloatArray, float]:
    phishing_chunks = []
    source_chunks = []
    started = time.perf_counter()
    batch_rows = int(_mapping(protocol, "execution")["batch_rows"])
    for start in range(0, len(sample.labels), batch_rows):
        stop = min(start + batch_rows, len(sample.labels))
        matrix = hash_url_texts(sample.texts[start:stop], dimension=dimension)
        phishing_chunks.append(
            np.asarray(phishing.predict_proba(matrix)[:, 1], dtype=np.float64)
        )
        source_chunks.append(
            np.asarray(source.predict_proba(matrix)[:, 1], dtype=np.float64)
        )
        monitor.checkpoint()
    return (
        np.concatenate(phishing_chunks),
        np.concatenate(source_chunks),
        time.perf_counter() - started,
    )


def _sample_summary(sample: DiagnosticSample) -> dict[str, Any]:
    return {
        "rows": len(sample.labels),
        "hard_components": len(set(sample.groups)),
        "class_counts": {
            "benign": int(np.sum(sample.labels == 0)),
            "phishing": int(np.sum(sample.labels == 1)),
        },
        "source_counts": {
            SOURCE_PHI: int(np.sum(sample.sources == 0)),
            SOURCE_PHRESH: int(np.sum(sample.sources == 1)),
        },
    }

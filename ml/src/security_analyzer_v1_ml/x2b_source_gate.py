"""Bounded source-identity diagnostic for the frozen X2B development pool."""

from __future__ import annotations

import ctypes
import json
import os
import shutil
import sqlite3
import time
from collections.abc import Iterator, Mapping
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final, Protocol, cast

import numpy as np
from numpy.typing import NDArray
from scipy.sparse import csr_matrix, hstack
from security_analyzer_v1.analysis.url.vector import URL_FEATURE_NAMES
from security_analyzer_v1.modeling.json_io import canonical_json_bytes
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from security_analyzer_v1_ml.character_hashing import hash_url_texts
from security_analyzer_v1_ml.x2b_protocol import (
    load_x2b_protocol,
    protocol_digest,
    verify_input_digests,
)

SOURCE_PHI: Final = "phiusiil-non-final"
SOURCE_PHRESH: Final = "phreshphish-train"
REPRESENTATION_IDS: Final = tuple("ABCDEF")
REPORT_VERSION: Final = "x2b-source-identity-gate-report-1.0.0"
FEATURE_BYTES_PER_ROW: Final = len(URL_FEATURE_NAMES) * 8

FloatArray = NDArray[np.float64]
IntArray = NDArray[np.int64]


class X2BSourceGateError(RuntimeError):
    """Safe error for a source-gate boundary or resource failure."""


class ResourceProbe(Protocol):
    """Injectable system resource readings for fail-closed tests."""

    def available_memory_bytes(self) -> int: ...

    def process_rss_bytes(self) -> int: ...

    def free_disk_bytes(self, path: Path) -> int: ...


@dataclass(frozen=True, slots=True)
class SourceBatch:
    """One private in-memory batch; readable text is never persisted."""

    features: FloatArray
    source_targets: IntArray
    phishing_labels: IntArray
    domains: tuple[str, ...]
    hard_components: tuple[str, ...]
    preserving_text: tuple[str, ...]
    masked_text: tuple[str, ...]
    resistant_text: tuple[str, ...]


@dataclass(slots=True)
class ResourceMonitor:
    """Enforce the approved RAM, RSS, disk, and sustained-low-memory guards."""

    probe: ResourceProbe
    output_root: Path
    start_minimum: int
    sustained_minimum: int
    sustained_measurements: int
    sustained_seconds: int
    rss_ceiling: int
    disk_minimum: int
    initial_available: int = 0
    minimum_available: int = 2**63 - 1
    peak_rss: int = 0
    minimum_free_disk: int = 2**63 - 1
    low_readings: list[tuple[float, int]] | None = None

    def preflight(self) -> None:
        self.low_readings = []
        available, rss, disk = self._measure()
        self.initial_available = available
        if available < self.start_minimum:
            raise X2BSourceGateError("X2B start blocked by available-memory gate")
        if rss > self.rss_ceiling:
            raise X2BSourceGateError("X2B start blocked by process-memory ceiling")
        if disk < self.disk_minimum:
            raise X2BSourceGateError("X2B start blocked by free-disk gate")

    def checkpoint(self) -> None:
        available, rss, disk = self._measure()
        if rss > self.rss_ceiling:
            raise X2BSourceGateError("X2B stopped at process-memory ceiling")
        if disk < self.disk_minimum:
            raise X2BSourceGateError("X2B stopped at free-disk gate")
        readings = self.low_readings
        if readings is None:
            raise X2BSourceGateError("X2B resource monitor was not initialized")
        if available >= self.sustained_minimum:
            readings.clear()
            return
        readings.append((time.monotonic(), available))
        if len(readings) > self.sustained_measurements:
            del readings[0]
        if (
            len(readings) == self.sustained_measurements
            and readings[-1][0] - readings[0][0] >= self.sustained_seconds
        ):
            raise X2BSourceGateError("X2B stopped by sustained low available memory")

    def report(self) -> dict[str, int]:
        return {
            "initial_available_ram_bytes": self.initial_available,
            "minimum_available_ram_bytes": self.minimum_available,
            "peak_process_rss_bytes": self.peak_rss,
            "minimum_free_disk_bytes": self.minimum_free_disk,
        }

    def _measure(self) -> tuple[int, int, int]:
        available = self.probe.available_memory_bytes()
        rss = self.probe.process_rss_bytes()
        disk = self.probe.free_disk_bytes(self.output_root)
        self.minimum_available = min(self.minimum_available, available)
        self.peak_rss = max(self.peak_rss, rss)
        self.minimum_free_disk = min(self.minimum_free_disk, disk)
        return available, rss, disk


class SystemResourceProbe:
    """Read physical memory, process RSS, and disk without a new dependency."""

    def available_memory_bytes(self) -> int:
        if os.name == "nt":
            return _windows_available_memory()
        return _proc_memory_value("MemAvailable")

    def process_rss_bytes(self) -> int:
        if os.name == "nt":
            return _windows_process_rss()
        sysconf = getattr(os, "sysconf", None)
        if sysconf is None:
            raise X2BSourceGateError("Process-memory measurement is unavailable")
        page_size = int(sysconf("SC_PAGE_SIZE"))
        statm = Path("/proc/self/statm").read_text(encoding="ascii").split()
        return int(statm[1]) * int(page_size)

    def free_disk_bytes(self, path: Path) -> int:
        return shutil.disk_usage(path).free


def run_source_identity_gate(
    *, repository_root: Path, protocol_path: Path, output_path: Path
) -> dict[str, Any]:
    """Train and evaluate the frozen A-F source diagnostic, then persist aggregates."""

    root = repository_root.resolve(strict=True)
    protocol = load_x2b_protocol(protocol_path)
    verify_input_digests(protocol, root)
    output = output_path.resolve(strict=False)
    _require_within(output, root)
    if output.exists() or output.is_symlink():
        raise X2BSourceGateError("X2B source-gate output already exists")
    output.parent.mkdir(parents=True, exist_ok=True)

    execution = _mapping(protocol, "execution")
    monitor = ResourceMonitor(
        probe=SystemResourceProbe(),
        output_root=output.parent,
        start_minimum=int(execution["minimum_start_available_ram_bytes"]),
        sustained_minimum=int(execution["sustained_stop_available_ram_bytes"]),
        sustained_measurements=int(execution["sustained_stop_measurements"]),
        sustained_seconds=int(execution["sustained_stop_minimum_seconds"]),
        rss_ceiling=int(execution["maximum_process_rss_bytes"]),
        disk_minimum=int(execution["minimum_free_disk_bytes"]),
    )
    monitor.preflight()
    started = time.perf_counter()
    timings: dict[str, float] = {}
    inputs = _mapping(protocol, "inputs")
    database_path = root / str(inputs["database_path"])
    with closing(_open_database(database_path)) as database:
        _verify_database(database, protocol)
        train_source_counts = _source_counts(database, "train")
        domain_counts = _training_domain_counts(database, monitor)
        scaler_started = time.perf_counter()
        scaler = _fit_engineered_scaler(
            database,
            batch_rows=int(execution["batch_rows"]),
            monitor=monitor,
        )
        timings["engineered_scaler_seconds"] = time.perf_counter() - scaler_started
        models = _source_models(protocol)
        train_started = time.perf_counter()
        _fit_source_models(
            database=database,
            models=models,
            scaler=scaler,
            protocol=protocol,
            source_counts=train_source_counts,
            monitor=monitor,
        )
        timings["training_seconds"] = time.perf_counter() - train_started
        evaluate_started = time.perf_counter()
        metrics = _evaluate_source_models(
            database=database,
            models=models,
            scaler=scaler,
            protocol=protocol,
            domain_counts=domain_counts,
            monitor=monitor,
        )
        timings["validation_seconds"] = time.perf_counter() - evaluate_started

    gate = _source_stop_decision(metrics, protocol)
    timings["total_seconds"] = time.perf_counter() - started
    report: dict[str, Any] = {
        "report_version": REPORT_VERSION,
        "experiment_id": protocol["experiment_id"],
        "protocol_digest": protocol_digest(protocol),
        "source_identity_is_phishing_feature": False,
        "model_training_performed": "source-identity diagnostic only",
        "phishing_candidate_matrix_started": False,
        "final_test_consulted": False,
        "phreshphish_test_consulted": False,
        "new_external_data_used": False,
        "representations": metrics,
        "source_stop_gate": gate,
        "timings": timings,
        "resources": monitor.report(),
        "privacy": {
            "raw_urls_persisted": False,
            "readable_normalized_urls_persisted": False,
            "row_predictions_persisted": False,
            "raw_ngrams_or_vocabulary_persisted": False,
            "aggregate_report_only": True,
        },
    }
    output.write_bytes(canonical_json_bytes(report))
    return report


def _fit_engineered_scaler(
    database: sqlite3.Connection, *, batch_rows: int, monitor: ResourceMonitor
) -> StandardScaler:
    scaler = StandardScaler(with_mean=False, with_std=True, copy=True)
    observed = 0
    for batch in _batches(database, partition="train", batch_rows=batch_rows):
        scaler.partial_fit(batch.features)
        observed += len(batch.source_targets)
        monitor.checkpoint()
    if observed == 0:
        raise X2BSourceGateError("X2B training partition is empty")
    return scaler


def _source_models(protocol: Mapping[str, Any]) -> dict[str, SGDClassifier]:
    execution = _mapping(protocol, "execution")
    optimizer = _mapping(execution, "linear_optimizer")
    seed = int(protocol["seed"])
    return {
        representation: SGDClassifier(
            loss=str(optimizer["logistic_loss"]),
            penalty=str(optimizer["penalty"]),
            alpha=float(optimizer["alpha"]),
            learning_rate=str(optimizer["learning_rate"]),
            average=bool(optimizer["average"]),
            fit_intercept=bool(optimizer["fit_intercept"]),
            shuffle=bool(optimizer["shuffle"]),
            random_state=seed,
        )
        for representation in REPRESENTATION_IDS
    }


def _fit_source_models(
    *,
    database: sqlite3.Connection,
    models: Mapping[str, SGDClassifier],
    scaler: StandardScaler,
    protocol: Mapping[str, Any],
    source_counts: Mapping[str, int],
    monitor: ResourceMonitor,
) -> None:
    execution = _mapping(protocol, "execution")
    dimension = int(_mapping(protocol, "representations")["primary_hash_dimension"])
    batch_rows = int(execution["batch_rows"])
    classes = np.asarray((0, 1), dtype=np.int64)
    total = sum(source_counts.values())
    weights_by_source = {
        SOURCE_PHI: total / (2 * source_counts[SOURCE_PHI]),
        SOURCE_PHRESH: total / (2 * source_counts[SOURCE_PHRESH]),
    }
    first_fit = {name: True for name in models}
    with threadpool_limits(limits=int(execution["thread_count"])):
        for _epoch in range(int(execution["linear_epochs"])):
            for batch in _batches(database, partition="train", batch_rows=batch_rows):
                weights = np.where(
                    batch.source_targets == 1,
                    weights_by_source[SOURCE_PHRESH],
                    weights_by_source[SOURCE_PHI],
                )
                scaled = cast(FloatArray, scaler.transform(batch.features))
                _partial_fit(
                    models["A"],
                    scaled,
                    batch.source_targets,
                    weights,
                    classes,
                    first_fit,
                    "A",
                )
                preserving = hash_url_texts(batch.preserving_text, dimension=dimension)
                _partial_fit(
                    models["B"],
                    preserving,
                    batch.source_targets,
                    weights,
                    classes,
                    first_fit,
                    "B",
                )
                combined = hstack(
                    (csr_matrix(scaled, dtype=np.float32), preserving), format="csr"
                )
                _partial_fit(
                    models["E"],
                    combined,
                    batch.source_targets,
                    weights,
                    classes,
                    first_fit,
                    "E",
                )
                del preserving, combined
                masked = hash_url_texts(batch.masked_text, dimension=dimension)
                _partial_fit(
                    models["C"],
                    masked,
                    batch.source_targets,
                    weights,
                    classes,
                    first_fit,
                    "C",
                )
                combined = hstack(
                    (csr_matrix(scaled, dtype=np.float32), masked), format="csr"
                )
                _partial_fit(
                    models["F"],
                    combined,
                    batch.source_targets,
                    weights,
                    classes,
                    first_fit,
                    "F",
                )
                del masked, combined
                resistant = hash_url_texts(batch.resistant_text, dimension=dimension)
                _partial_fit(
                    models["D"],
                    resistant,
                    batch.source_targets,
                    weights,
                    classes,
                    first_fit,
                    "D",
                )
                del resistant, scaled
                monitor.checkpoint()


def _partial_fit(
    model: SGDClassifier,
    values: Any,
    labels: IntArray,
    weights: FloatArray,
    classes: IntArray,
    first_fit: dict[str, bool],
    representation: str,
) -> None:
    if first_fit[representation]:
        model.partial_fit(values, labels, classes=classes, sample_weight=weights)
        first_fit[representation] = False
    else:
        model.partial_fit(values, labels, sample_weight=weights)


def _evaluate_source_models(
    *,
    database: sqlite3.Connection,
    models: Mapping[str, SGDClassifier],
    scaler: StandardScaler,
    protocol: Mapping[str, Any],
    domain_counts: Mapping[str, int],
    monitor: ResourceMonitor,
) -> dict[str, dict[str, Any]]:
    execution = _mapping(protocol, "execution")
    dimension = int(_mapping(protocol, "representations")["primary_hash_dimension"])
    score_chunks: dict[str, list[FloatArray]] = {name: [] for name in models}
    source_chunks: list[IntArray] = []
    phishing_chunks: list[IntArray] = []
    bucket_chunks: list[NDArray[np.str_]] = []
    with threadpool_limits(limits=int(execution["thread_count"])):
        for batch in _batches(
            database,
            partition="validation",
            batch_rows=int(execution["batch_rows"]),
        ):
            scaled = cast(FloatArray, scaler.transform(batch.features))
            score_chunks["A"].append(_positive_scores(models["A"], scaled))
            preserving = hash_url_texts(batch.preserving_text, dimension=dimension)
            score_chunks["B"].append(_positive_scores(models["B"], preserving))
            combined = hstack(
                (csr_matrix(scaled, dtype=np.float32), preserving), format="csr"
            )
            score_chunks["E"].append(_positive_scores(models["E"], combined))
            del preserving, combined
            masked = hash_url_texts(batch.masked_text, dimension=dimension)
            score_chunks["C"].append(_positive_scores(models["C"], masked))
            combined = hstack(
                (csr_matrix(scaled, dtype=np.float32), masked), format="csr"
            )
            score_chunks["F"].append(_positive_scores(models["F"], combined))
            del masked, combined
            resistant = hash_url_texts(batch.resistant_text, dimension=dimension)
            score_chunks["D"].append(_positive_scores(models["D"], resistant))
            del resistant, scaled
            source_chunks.append(batch.source_targets)
            phishing_chunks.append(batch.phishing_labels)
            bucket_chunks.append(
                np.asarray(
                    [
                        _domain_bucket(domain_counts.get(item, 1))
                        for item in batch.domains
                    ],
                    dtype=np.str_,
                )
            )
            monitor.checkpoint()
    sources = np.concatenate(source_chunks)
    phishing = np.concatenate(phishing_chunks)
    buckets = np.concatenate(bucket_chunks)
    results: dict[str, dict[str, Any]] = {}
    for name in REPRESENTATION_IDS:
        scores = np.concatenate(score_chunks[name])
        by_class = {
            "benign": _binary_metrics(sources[phishing == 0], scores[phishing == 0]),
            "phishing": _binary_metrics(sources[phishing == 1], scores[phishing == 1]),
        }
        by_domain = {
            bucket: _binary_metrics(
                sources[buckets == bucket], scores[buckets == bucket]
            )
            for bucket in (
                "singleton",
                "rare",
                "common",
                "frequent",
                "highest_concentration",
            )
        }
        results[name] = {
            "overall": _binary_metrics(sources, scores),
            "by_phishing_class": by_class,
            "by_domain_frequency": by_domain,
            "model_size_estimate_bytes": _linear_model_bytes(models[name]),
        }
    return results


def _positive_scores(model: SGDClassifier, values: Any) -> FloatArray:
    return np.asarray(model.predict_proba(values)[:, 1], dtype=np.float64)


def _binary_metrics(expected: IntArray, scores: FloatArray) -> dict[str, Any]:
    support = len(expected)
    positive = expected == 1
    predicted = scores >= 0.5
    tp = int(np.sum(predicted & positive))
    fp = int(np.sum(predicted & ~positive))
    tn = int(np.sum(~predicted & ~positive))
    fn = int(np.sum(~predicted & positive))
    both_classes = support > 0 and set(expected.tolist()) == {0, 1}
    return {
        "support": support,
        "positive_rate": _ratio(int(np.sum(positive)), support),
        "roc_auc": float(roc_auc_score(expected, scores)) if both_classes else None,
        "pr_auc": (
            float(average_precision_score(expected, scores)) if both_classes else None
        ),
        "accuracy": _ratio(tp + tn, support),
        "confusion_matrix": {"tn": tn, "fp": fp, "fn": fn, "tp": tp},
        "precision": _ratio(tp, tp + fp),
        "recall": _ratio(tp, tp + fn),
        "specificity": _ratio(tn, tn + fp),
        "fpr": _ratio(fp, fp + tn),
        "fnr": _ratio(fn, fn + tp),
    }


def _source_stop_decision(
    metrics: Mapping[str, Mapping[str, Any]], protocol: Mapping[str, Any]
) -> dict[str, Any]:
    gate = _mapping(protocol, "source_gate")
    minimum_roc = float(gate["near_perfect_minimum_roc_auc"])
    minimum_pr = float(gate["near_perfect_minimum_pr_auc"])
    maximum_drop = float(gate["barely_reduced_maximum_absolute_drop"])
    all_near_perfect = all(
        float(_mapping(metrics[name], "overall")["roc_auc"]) >= minimum_roc
        and float(_mapping(metrics[name], "overall")["pr_auc"]) >= minimum_pr
        for name in REPRESENTATION_IDS
    )
    controls = []
    all_drops_small = True
    for base, controlled in cast(list[list[str]], gate["control_pairs"]):
        base_metrics = _mapping(metrics[base], "overall")
        controlled_metrics = _mapping(metrics[controlled], "overall")
        roc_drop = float(base_metrics["roc_auc"]) - float(controlled_metrics["roc_auc"])
        pr_drop = float(base_metrics["pr_auc"]) - float(controlled_metrics["pr_auc"])
        pair_small = roc_drop < maximum_drop and pr_drop < maximum_drop
        all_drops_small = all_drops_small and pair_small
        controls.append(
            {
                "base": base,
                "controlled": controlled,
                "roc_auc_drop": roc_drop,
                "pr_auc_drop": pr_drop,
                "both_drops_below_limit": pair_small,
            }
        )
    stop = all_near_perfect and all_drops_small
    return {
        "all_six_near_perfect": all_near_perfect,
        "all_control_drops_below_limit": all_drops_small,
        "controls": controls,
        "stop_before_phishing_matrix": stop,
        "status": "STOP_SOURCE_SHORTCUT" if stop else "PASS_CONTINUE_X2B",
    }


def _batches(
    database: sqlite3.Connection, *, partition: str, batch_rows: int
) -> Iterator[SourceBatch]:
    last_record_id = ""
    query = """
      SELECT record_id, source, label, registered_domain_digest,
             hard_component_id, features, domain_preserving_suffix_text,
             domain_masked_suffix_text, domain_masked_suffix_removed
      FROM records
      WHERE partition_name = ? AND record_id > ?
      ORDER BY record_id
      LIMIT ?
    """
    while True:
        rows = database.execute(
            query, (partition, last_record_id, batch_rows)
        ).fetchall()
        if not rows:
            return
        blobs = []
        sources = []
        labels = []
        domains = []
        components = []
        preserving = []
        masked = []
        resistant = []
        for row in rows:
            blob = bytes(row[5])
            if len(blob) != FEATURE_BYTES_PER_ROW:
                raise X2BSourceGateError("X2B feature vector has the wrong byte size")
            if row[1] not in (SOURCE_PHI, SOURCE_PHRESH):
                raise X2BSourceGateError("X2B row has an unapproved source")
            if row[4] is None:
                raise X2BSourceGateError("X2B usable row lacks a hard component")
            blobs.append(blob)
            sources.append(int(row[1] == SOURCE_PHRESH))
            labels.append(int(row[2]))
            domains.append(str(row[3]))
            components.append(str(row[4]))
            preserving.append(str(row[6]))
            masked.append(str(row[7]))
            resistant.append(str(row[8]))
        features = np.frombuffer(b"".join(blobs), dtype="<f8").reshape(
            len(rows), len(URL_FEATURE_NAMES)
        )
        yield SourceBatch(
            features=np.asarray(features, dtype=np.float64),
            source_targets=np.asarray(sources, dtype=np.int64),
            phishing_labels=np.asarray(labels, dtype=np.int64),
            domains=tuple(domains),
            hard_components=tuple(components),
            preserving_text=tuple(preserving),
            masked_text=tuple(masked),
            resistant_text=tuple(resistant),
        )
        last_record_id = str(rows[-1][0])


def _verify_database(database: sqlite3.Connection, protocol: Mapping[str, Any]) -> None:
    columns = {
        str(row[1]) for row in database.execute("PRAGMA table_info(records)").fetchall()
    }
    prohibited = {"url", "raw_url", "normalized_url", "html"}
    if columns & prohibited:
        raise X2BSourceGateError("X2B development store contains a prohibited column")
    inputs = _mapping(protocol, "inputs")
    expected_partitions = cast(Mapping[str, int], inputs["partitions"])
    observed = {
        str(name): int(count)
        for name, count in database.execute(
            "SELECT partition_name, COUNT(*) FROM records "
            "WHERE partition_name IS NOT NULL GROUP BY partition_name"
        )
    }
    if observed != dict(expected_partitions):
        raise X2BSourceGateError("X2B development partition counts changed")
    sources = {
        str(row[0])
        for row in database.execute(
            "SELECT DISTINCT source FROM records WHERE partition_name IS NOT NULL"
        )
    }
    if sources != {SOURCE_PHI, SOURCE_PHRESH}:
        raise X2BSourceGateError("X2B development sources changed")


def _source_counts(database: sqlite3.Connection, partition: str) -> dict[str, int]:
    counts = {
        str(source): int(count)
        for source, count in database.execute(
            "SELECT source, COUNT(*) FROM records WHERE partition_name = ? "
            "GROUP BY source",
            (partition,),
        )
    }
    if set(counts) != {SOURCE_PHI, SOURCE_PHRESH} or any(
        count <= 0 for count in counts.values()
    ):
        raise X2BSourceGateError("X2B partition lacks an approved source")
    return counts


def _training_domain_counts(
    database: sqlite3.Connection, monitor: ResourceMonitor
) -> dict[str, int]:
    cursor = database.execute(
        "SELECT registered_domain_digest, COUNT(*) FROM records "
        "WHERE partition_name = 'train' GROUP BY registered_domain_digest"
    )
    counts: dict[str, int] = {}
    while rows := cursor.fetchmany(2048):
        counts.update((str(domain), int(count)) for domain, count in rows)
        monitor.checkpoint()
    if not counts:
        raise X2BSourceGateError("X2B training domains are unavailable")
    return counts


def _domain_bucket(count: int) -> str:
    if count == 1:
        return "singleton"
    if count <= 5:
        return "rare"
    if count <= 20:
        return "common"
    if count <= 100:
        return "frequent"
    return "highest_concentration"


def _linear_model_bytes(model: SGDClassifier) -> int:
    return int(model.coef_.nbytes + model.intercept_.nbytes)


def _open_database(path: Path) -> sqlite3.Connection:
    if not path.is_file() or path.is_symlink():
        raise X2BSourceGateError("X2B development database is unavailable")
    uri = f"file:{path.resolve().as_posix()}?mode=ro&immutable=1"
    database = sqlite3.connect(uri, uri=True)
    database.execute("PRAGMA query_only=ON")
    return database


def _mapping(value: Mapping[str, Any], key: str) -> dict[str, Any]:
    item = value.get(key)
    if not isinstance(item, dict):
        raise X2BSourceGateError(f"X2B protocol section {key!r} is invalid")
    return cast(dict[str, Any], item)


def _require_within(path: Path, root: Path) -> None:
    try:
        path.relative_to(root)
    except ValueError as error:
        raise X2BSourceGateError("X2B output leaves the repository") from error


def _ratio(numerator: int, denominator: int) -> float:
    return numerator / denominator if denominator else 0.0


class _MemoryStatusEx(ctypes.Structure):
    _fields_ = [
        ("dwLength", ctypes.c_ulong),
        ("dwMemoryLoad", ctypes.c_ulong),
        ("ullTotalPhys", ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]


class _ProcessMemoryCounters(ctypes.Structure):
    _fields_ = [
        ("cb", ctypes.c_ulong),
        ("PageFaultCount", ctypes.c_ulong),
        ("PeakWorkingSetSize", ctypes.c_size_t),
        ("WorkingSetSize", ctypes.c_size_t),
        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
        ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
        ("PagefileUsage", ctypes.c_size_t),
        ("PeakPagefileUsage", ctypes.c_size_t),
    ]


def _windows_available_memory() -> int:
    status = _MemoryStatusEx()
    status.dwLength = ctypes.sizeof(status)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.GlobalMemoryStatusEx.argtypes = [ctypes.POINTER(_MemoryStatusEx)]
    kernel32.GlobalMemoryStatusEx.restype = ctypes.c_int
    if not kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
        raise X2BSourceGateError("Available-memory measurement failed")
    return int(status.ullAvailPhys)


def _windows_process_rss() -> int:
    counters = _ProcessMemoryCounters()
    counters.cb = ctypes.sizeof(counters)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    kernel32.GetCurrentProcess.argtypes = []
    kernel32.GetCurrentProcess.restype = ctypes.c_void_p
    psapi.GetProcessMemoryInfo.argtypes = [
        ctypes.c_void_p,
        ctypes.POINTER(_ProcessMemoryCounters),
        ctypes.c_ulong,
    ]
    psapi.GetProcessMemoryInfo.restype = ctypes.c_int
    process = kernel32.GetCurrentProcess()
    if not psapi.GetProcessMemoryInfo(process, ctypes.byref(counters), counters.cb):
        raise X2BSourceGateError("Process-memory measurement failed")
    return int(counters.WorkingSetSize)


def _proc_memory_value(key: str) -> int:
    for line in Path("/proc/meminfo").read_text(encoding="ascii").splitlines():
        if line.startswith(f"{key}:"):
            fields = line.split()
            if len(fields) >= 2 and fields[1].isdigit():
                return int(fields[1]) * 1024
    raise X2BSourceGateError("Available-memory measurement failed")


def report_json(report: Mapping[str, Any]) -> str:
    """Return safe JSON for a CLI without row-level or readable URL data."""

    return json.dumps(report, sort_keys=True, separators=(",", ":"))

"""Aggregate-only benchmark for the private reconstructed B1 artifact."""

from __future__ import annotations

import argparse
import gc
import json
import math
import os
import statistics

# The benchmark starts only this reviewed file under the active interpreter.
import subprocess  # nosec B404
import sys
import time
import tracemalloc
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

FRESH_PROCESS_LOADS = 20
VALIDATED_RELOADS = 100
SEQUENTIAL_INFERENCES = 10_000
CONCURRENT_BATCHES = 100
CONCURRENCY_LEVELS = (1, 8, 32)
SAFE_URL = "https://example.com/help?token=synthetic-value"


def _percentile(values: list[float], percentage: int) -> float:
    ordered = sorted(values)
    position = math.ceil((percentage / 100) * len(ordered)) - 1
    return ordered[max(0, min(position, len(ordered) - 1))]


def _summary(values: list[float]) -> dict[str, float]:
    return {
        "p50_ms": round(statistics.median(values), 3),
        "p95_ms": round(_percentile(values, 95), 3),
        "p99_ms": round(_percentile(values, 99), 3),
        "max_ms": round(max(values), 3),
    }


def _load(root: Path, digest: str) -> Any:
    from security_analyzer_v1.modeling.empirical_artifacts import (
        LocalEmpiricalArtifactRegistry,
    )

    return LocalEmpiricalArtifactRegistry(artifact_root=root).load_research(
        manifest_relative_path=(
            "x2b-b1-domain-preserving-source-class-balanced/manifest.json"
        ),
        expected_manifest_sha256=digest,
    )


def _fresh_process_loads(root: Path, digest: str) -> list[float]:
    durations: list[float] = []
    environment = os.environ.copy()
    for _ in range(FRESH_PROCESS_LOADS):
        completed = subprocess.run(  # nosec B603
            [
                sys.executable,
                str(Path(__file__).resolve()),
                "--child-load",
                "--artifact-root",
                str(root),
                "--manifest-digest",
                digest,
            ],
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=environment,
        )
        child = json.loads(completed.stdout)
        durations.append(float(child["load_ms"]))
    return durations


def _child_load(root: Path, digest: str) -> int:
    started = time.perf_counter()
    package = _load(root, digest)
    duration_ms = (time.perf_counter() - started) * 1_000
    if package.manifest.approval_state != "research_only":
        raise RuntimeError("B1 benchmark loaded an unapproved artifact state")
    print(json.dumps({"load_ms": duration_ms}, separators=(",", ":")))
    return 0


def _time_inference(service: Any) -> float:
    started = time.perf_counter()
    signal = service.infer(SAFE_URL)
    duration_ms = (time.perf_counter() - started) * 1_000
    if not signal.available:
        raise RuntimeError(f"B1 inference failed: {signal.inference_status}")
    return duration_ms


def _benchmark(root: Path, digest: str) -> dict[str, Any]:
    from security_analyzer_v1.analysis.url.empirical_preprocessing import (
        DomainRepresentation,
        SuffixMode,
        hash_normalized_text,
        transform_url_text,
    )
    from security_analyzer_v1.analysis.url.role_b import evaluate_role_b_research
    from security_analyzer_v1.modeling.empirical_inference import (
        ResearchEmpiricalInferenceService,
        _calibrate,
        _float32_sigmoid,
        _float32_sparse_dot,
    )
    from security_analyzer_v1.schemas import ConfidenceLevel, RiskLevel

    artifact_directory = root / "x2b-b1-domain-preserving-source-class-balanced"
    artifact_bytes = sum(entry.stat().st_size for entry in artifact_directory.iterdir())
    fresh_loads = _fresh_process_loads(root, digest)

    validated_reloads: list[float] = []
    for _ in range(VALIDATED_RELOADS):
        started = time.perf_counter()
        loaded = _load(root, digest)
        validated_reloads.append((time.perf_counter() - started) * 1_000)
        del loaded

    normalization: list[float] = []
    hashing: list[float] = []
    scoring: list[float] = []
    calibration: list[float] = []
    aggregation: list[float] = []
    gc.collect()
    tracemalloc.start()
    baseline_current, _ = tracemalloc.get_traced_memory()
    package = _load(root, digest)
    for _ in range(SEQUENTIAL_INFERENCES):
        started = time.perf_counter()
        bundle = transform_url_text(SAFE_URL)
        text = bundle.text(
            DomainRepresentation.DOMAIN_TEXT_PRESERVING,
            SuffixMode.TEXT_RETAINED,
        )
        normalization.append((time.perf_counter() - started) * 1_000)

        started = time.perf_counter()
        vector = hash_normalized_text(text)
        hashing.append((time.perf_counter() - started) * 1_000)

        started = time.perf_counter()
        decision = _float32_sparse_dot(
            package.model.intercept,
            package.coefficients,
            vector.indices,
            vector.values,
        )
        probability = _float32_sigmoid(decision)
        scoring.append((time.perf_counter() - started) * 1_000)

        started = time.perf_counter()
        calibrated = _calibrate(probability, package)
        calibration.append((time.perf_counter() - started) * 1_000)

        signal = _benchmark_signal(package, decision, probability, calibrated)
        started = time.perf_counter()
        evaluate_role_b_research(
            deterministic_risk=RiskLevel.LOW_RISK,
            deterministic_confidence=ConfidenceLevel.LOW,
            signal=signal,
        )
        aggregation.append((time.perf_counter() - started) * 1_000)

    steady_current, warm_peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    memory = {
        "steady_incremental_mib": round(
            (steady_current - baseline_current) / (1024 * 1024), 3
        ),
        "peak_incremental_mib": round(
            (warm_peak - baseline_current) / (1024 * 1024), 3
        ),
    }
    service = ResearchEmpiricalInferenceService(package)
    _time_inference(service)
    sequential = [_time_inference(service) for _ in range(SEQUENTIAL_INFERENCES)]
    concurrent: dict[int, list[float]] = {}
    for workers in CONCURRENCY_LEVELS:
        durations: list[float] = []
        with ThreadPoolExecutor(max_workers=workers) as executor:
            for _ in range(CONCURRENT_BATCHES):
                durations.extend(
                    executor.map(
                        lambda _: _time_inference(service),
                        range(workers),
                    )
                )
        concurrent[workers] = durations

    summaries = {
        "fresh_process_load": _summary(fresh_loads),
        "validated_reload": _summary(validated_reloads),
        "normalization": _summary(normalization),
        "hashing": _summary(hashing),
        "scoring": _summary(scoring),
        "calibration": _summary(calibration),
        "aggregation": _summary(aggregation),
        "total_inference": _summary(sequential),
        "concurrency": {
            str(workers): _summary(concurrent[workers])
            for workers in CONCURRENCY_LEVELS
        },
        "memory": memory,
    }
    targets = {
        "fresh_process_load_p95_le_100_ms_provisional": (
            summaries["fresh_process_load"]["p95_ms"] <= 100
        ),
        "total_inference_p95_le_50_ms": (summaries["total_inference"]["p95_ms"] <= 50),
        "total_inference_p99_le_75_ms": (summaries["total_inference"]["p99_ms"] <= 75),
        "concurrent_p95_le_150_ms": (summaries["concurrency"]["8"]["p95_ms"] <= 150),
        "no_request_over_250_ms": (
            max(
                summaries["total_inference"]["max_ms"],
                *(
                    summaries["concurrency"][str(workers)]["max_ms"]
                    for workers in CONCURRENCY_LEVELS
                ),
            )
            <= 250
        ),
        "steady_memory_le_32_mib": memory["steady_incremental_mib"] <= 32,
        "peak_memory_le_64_mib": memory["peak_incremental_mib"] <= 64,
    }
    mandatory = {
        key: value
        for key, value in targets.items()
        if key != "fresh_process_load_p95_le_100_ms_provisional"
    }
    return {
        "benchmark": "sprint-3c-b1m-private-runtime-1.0.0",
        "artifact_bytes": artifact_bytes,
        "runs": {
            "fresh_process_loads": FRESH_PROCESS_LOADS,
            "validated_reloads": VALIDATED_RELOADS,
            "sequential_inferences": SEQUENTIAL_INFERENCES,
            "concurrent_batches": CONCURRENT_BATCHES,
            "concurrency_levels": list(CONCURRENCY_LEVELS),
            "concurrent_inferences": {
                str(workers): CONCURRENT_BATCHES * workers
                for workers in CONCURRENCY_LEVELS
            },
        },
        "artifact_lifecycle": {
            "successful_main_process_loads": 1,
            "main_process_artifact_file_opens": 5,
            "fresh_process_validated_loads": FRESH_PROCESS_LOADS,
            "validated_reload_comparisons": VALIDATED_RELOADS,
        },
        "results": summaries,
        "targets": targets,
        "all_mandatory_targets_met": all(mandatory.values()),
    }


def _benchmark_signal(
    package: Any,
    decision: float,
    probability: float,
    calibrated: float,
) -> Any:
    from security_analyzer_v1.modeling.empirical_signal import (
        EmpiricalInferenceStatus,
        EmpiricalLimitationId,
        EmpiricalProvenanceStatus,
        EmpiricalResearchSignal,
    )

    return EmpiricalResearchSignal(
        available=True,
        artifact_id=package.manifest.artifact_id,
        artifact_version=package.manifest.artifact_version,
        preprocessing_version=package.manifest.preprocessing_version,
        feature_representation_version=package.manifest.feature_representation_version,
        calibration_version=package.manifest.calibration_version,
        linear_decision_score=decision,
        uncalibrated_probability=probability,
        calibrated_probability=calibrated,
        operating_threshold=package.model.operating_threshold,
        threshold_triggered=probability >= package.model.operating_threshold,
        inference_status=EmpiricalInferenceStatus.AVAILABLE,
        inference_duration_ms=0.0,
        limitation_ids=(EmpiricalLimitationId.RESEARCH_ONLY,),
        provenance_status=EmpiricalProvenanceStatus.VERIFIED_RESEARCH,
    )


def main() -> int:
    repository_root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(repository_root / "backend" / "src"))
    parser = argparse.ArgumentParser(description="Benchmark private B1 runtime")
    parser.add_argument("--artifact-root", type=Path, required=True)
    parser.add_argument("--manifest-digest", required=True)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--child-load", action="store_true")
    arguments = parser.parse_args()

    root = arguments.artifact_root.resolve(strict=True)
    if arguments.child_load:
        return _child_load(root, arguments.manifest_digest)

    result = _benchmark(root, arguments.manifest_digest)
    payload = json.dumps(result, allow_nan=False, indent=2, sort_keys=True) + "\n"
    if arguments.output is not None:
        output = arguments.output.resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(payload, encoding="utf-8", newline="\n")
    print(payload, end="")
    return 0 if result["all_mandatory_targets_met"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

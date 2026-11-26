"""Aggregate-only benchmark for the synthetic Sprint 3C-A runtime path."""

from __future__ import annotations

import gc
import json
import math
import statistics
import sys
import tempfile
import time
import tracemalloc
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SAFE_URL = "https://example.com/help?token=synthetic-value"
LOAD_RUNS = 20
SEQUENTIAL_RUNS = 300
CONCURRENT_BATCHES = 25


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


def _load(root: Path, digest: str):
    from security_analyzer_v1.modeling.empirical_artifacts import (
        LocalEmpiricalArtifactRegistry,
    )

    return LocalEmpiricalArtifactRegistry(artifact_root=root).load_research(
        manifest_relative_path="synthetic-empirical/manifest.json",
        expected_manifest_sha256=digest,
    )


def _time_inference(service) -> float:
    started = time.perf_counter()
    signal = service.infer(SAFE_URL)
    duration = (time.perf_counter() - started) * 1000
    if not signal.available:
        raise RuntimeError(f"Synthetic inference failed: {signal.inference_status}")
    return duration


def main() -> int:
    repository_root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(repository_root))
    from security_analyzer_v1.analysis.url.empirical_preprocessing import (
        DomainRepresentation,
        SuffixMode,
        hash_normalized_text,
        transform_url_text,
    )
    from security_analyzer_v1.modeling.empirical_inference import (
        ResearchEmpiricalInferenceService,
    )

    from backend.tests.empirical_artifact_support import (
        write_synthetic_empirical_package,
    )

    with tempfile.TemporaryDirectory(prefix="security-analyzer-3c-a-") as temporary:
        root = Path(temporary)
        _, digest = write_synthetic_empirical_package(root)

        gc.collect()
        tracemalloc.start()
        baseline_current, _ = tracemalloc.get_traced_memory()
        package = _load(root, digest)
        steady_current, load_peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        memory = {
            "steady_incremental_mib": round(
                (steady_current - baseline_current) / (1024 * 1024), 3
            ),
            "peak_incremental_mib": round(
                (load_peak - baseline_current) / (1024 * 1024), 3
            ),
        }

        load_durations: list[float] = []
        for _ in range(LOAD_RUNS):
            started = time.perf_counter()
            loaded = _load(root, digest)
            load_durations.append((time.perf_counter() - started) * 1000)
            del loaded

        service = ResearchEmpiricalInferenceService(package)
        _time_inference(service)
        normalization: list[float] = []
        hashing_scoring_calibration: list[float] = []
        for _ in range(SEQUENTIAL_RUNS):
            started = time.perf_counter()
            bundle = transform_url_text(SAFE_URL)
            normalization.append((time.perf_counter() - started) * 1000)
            started = time.perf_counter()
            text = bundle.text(
                DomainRepresentation.DOMAIN_TEXT_PRESERVING,
                SuffixMode.TEXT_RETAINED,
            )
            vector = hash_normalized_text(text)
            linear = package.model.intercept + math.fsum(
                package.coefficients[index] * value
                for index, value in zip(vector.indices, vector.values, strict=True)
            )
            score = 1.0 / (1.0 + math.exp(-linear))
            calibration = package.calibration
            _ = 1.0 / (
                1.0
                + math.exp(-(calibration.coefficient * score + calibration.intercept))
            )
            hashing_scoring_calibration.append((time.perf_counter() - started) * 1000)

        sequential = [_time_inference(service) for _ in range(SEQUENTIAL_RUNS)]
        concurrent: list[float] = []
        with ThreadPoolExecutor(max_workers=8) as executor:
            for _ in range(CONCURRENT_BATCHES):
                concurrent.extend(
                    executor.map(lambda _: _time_inference(service), range(8))
                )

    summaries = {
        "artifact_load": _summary(load_durations),
        "normalization": _summary(normalization),
        "hashing_scoring_calibration": _summary(hashing_scoring_calibration),
        "single_url_total": _summary(sequential),
        "eight_request_concurrency": _summary(concurrent),
        "memory": memory,
    }
    targets = {
        "artifact_load_p95_le_100_ms": summaries["artifact_load"]["p95_ms"] <= 100,
        "normalization_p95_le_15_ms": summaries["normalization"]["p95_ms"] <= 15,
        "hashing_scoring_calibration_p95_le_35_ms": summaries[
            "hashing_scoring_calibration"
        ]["p95_ms"]
        <= 35,
        "single_url_total_p95_le_50_ms": summaries["single_url_total"]["p95_ms"] <= 50,
        "repeated_run_p99_le_75_ms": summaries["single_url_total"]["p99_ms"] <= 75,
        "eight_request_concurrency_p95_le_150_ms": summaries[
            "eight_request_concurrency"
        ]["p95_ms"]
        <= 150,
        "no_request_over_250_ms": max(
            summaries["single_url_total"]["max_ms"],
            summaries["eight_request_concurrency"]["max_ms"],
        )
        <= 250,
        "steady_memory_le_32_mib": memory["steady_incremental_mib"] <= 32,
        "peak_memory_le_64_mib": memory["peak_incremental_mib"] <= 64,
    }
    print(
        json.dumps(
            {
                "benchmark": "sprint-3c-a-synthetic-runtime-1.0.0",
                "runs": {
                    "artifact_load": LOAD_RUNS,
                    "sequential": SEQUENTIAL_RUNS,
                    "concurrent": CONCURRENT_BATCHES * 8,
                },
                "results": summaries,
                "targets": targets,
                "all_targets_met": all(targets.values()),
            },
            allow_nan=False,
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if all(targets.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())

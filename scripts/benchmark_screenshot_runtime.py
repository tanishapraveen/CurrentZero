"""Measure the governed one-shot screenshot pipeline with safe authored fixtures."""

from __future__ import annotations

import argparse
import asyncio
import json
import math
import time
from pathlib import Path
from typing import Protocol, cast

from security_analyzer_v1.analysis.screenshot.executor import (
    LocalOcrBrokerClient,
    OcrExecutionResult,
    OcrExecutor,
)
from security_analyzer_v1.analysis.screenshot.image_processing import (
    ProcessedScreenshot,
    ScreenshotImageProcessor,
)
from security_analyzer_v1.analysis.screenshot.ocr_broker import BrokerConfiguration
from security_analyzer_v1.analysis.screenshot.qr_extraction import (
    ScreenshotQrExtraction,
    ScreenshotQrExtractor,
)
from security_analyzer_v1.analysis.screenshot.service import ScreenshotAnalysisService
from security_analyzer_v1.analysis.url.service import PassiveUrlAnalysisService
from security_analyzer_v1.schemas import AnalysisResult, UrlAnalysisRequest

from spikes.sprint_4a_ocr.ocr_spike import build_evaluation_cases

EXPECTED_IMAGE_DIGEST = (
    "sha256:7bddd0d9f417f6de4ee8066235de27bd6ee51d334a4c8d0628b7284ac7aee49a"
)


class _UrlProvider(Protocol):
    def analyze(self, request: UrlAnalysisRequest) -> AnalysisResult: ...


class _TimedImageProcessor:
    def __init__(self) -> None:
        self.delegate = ScreenshotImageProcessor()
        self.seconds: list[float] = []

    def process(self, raw: bytes, content_type: str | None) -> ProcessedScreenshot:
        started = time.perf_counter()
        result = self.delegate.process(raw, content_type)
        self.seconds.append(time.perf_counter() - started)
        return result


class _TimedQrExtractor:
    def __init__(self) -> None:
        self.delegate = ScreenshotQrExtractor()
        self.seconds: list[float] = []

    def extract(self, image: object) -> ScreenshotQrExtraction:
        started = time.perf_counter()
        result = self.delegate.extract(image)  # type: ignore[arg-type]
        self.seconds.append(time.perf_counter() - started)
        return result


class _TimedOcrExecutor:
    def __init__(self) -> None:
        self.delegate = LocalOcrBrokerClient()
        self.seconds: list[float] = []

    async def recognize(self, pgm_bytes: bytes) -> OcrExecutionResult:
        started = time.perf_counter()
        result = await self.delegate.recognize(pgm_bytes)
        self.seconds.append(time.perf_counter() - started)
        return result


class _TimedUrlProvider:
    def __init__(self) -> None:
        self.delegate = PassiveUrlAnalysisService()
        self.seconds: list[float] = []

    def analyze(self, request: UrlAnalysisRequest) -> AnalysisResult:
        started = time.perf_counter()
        result = self.delegate.analyze(request)
        self.seconds.append(time.perf_counter() - started)
        return result


def _nearest_rank_p95(values: list[float]) -> float:
    ordered = sorted(values)
    return ordered[max(0, math.ceil(len(ordered) * 0.95) - 1)]


def _milliseconds(values: list[float]) -> dict[str, float]:
    return {
        "p95": round(_nearest_rank_p95(values) * 1_000, 3),
        "maximum": round(max(values) * 1_000, 3),
    }


async def _measure_case(
    raw: bytes,
    *,
    warmups: int,
    iterations: int,
) -> dict[str, object]:
    image = _TimedImageProcessor()
    qr = _TimedQrExtractor()
    ocr = _TimedOcrExecutor()
    urls = _TimedUrlProvider()
    service = ScreenshotAnalysisService(
        url_provider=cast(_UrlProvider, urls),
        ocr_executor=cast(OcrExecutor, ocr),
        image_processor=cast(ScreenshotImageProcessor, image),
        qr_extractor=cast(ScreenshotQrExtractor, qr),
    )
    full_seconds: list[float] = []
    residual_seconds: list[float] = []
    statuses: set[str] = set()
    for index in range(warmups + iterations):
        url_before = len(urls.seconds)
        started = time.perf_counter()
        result = await service.analyze(raw, "image/png", None)
        elapsed = time.perf_counter() - started
        if index < warmups:
            image.seconds.clear()
            qr.seconds.clear()
            ocr.seconds.clear()
            urls.seconds.clear()
            continue
        statuses.add(result.status.value)
        url_elapsed = sum(urls.seconds[url_before:])
        residual_seconds.append(
            max(
                0.0,
                elapsed
                - image.seconds[-1]
                - qr.seconds[-1]
                - ocr.seconds[-1]
                - url_elapsed,
            )
        )
        full_seconds.append(elapsed)
    return {
        "statuses": sorted(statuses),
        "preprocessing_ms": _milliseconds(image.seconds),
        "qr_ms": _milliseconds(qr.seconds),
        "one_shot_worker_and_ocr_ms": _milliseconds(ocr.seconds),
        "url_text_aggregation_residual_ms": _milliseconds(residual_seconds),
        "full_request_ms": _milliseconds(full_seconds),
    }


async def _run(warmups: int, iterations: int) -> dict[str, object]:
    configuration = BrokerConfiguration.from_environment()
    if configuration.image_digest != EXPECTED_IMAGE_DIGEST:
        raise RuntimeError("The OCR benchmark requires the approved image digest")
    cases = {case.name: case for case in build_evaluation_cases(Path.cwd())}
    normal = await _measure_case(
        cases["clear_message"].image_bytes,
        warmups=warmups,
        iterations=iterations,
    )
    large = await _measure_case(
        cases["high_resolution_mobile"].image_bytes,
        warmups=warmups,
        iterations=iterations,
    )
    docker = await asyncio.create_subprocess_exec(
        str(configuration.docker_executable),
        "ps",
        "--quiet",
        "--filter",
        "name=security-analyzer-ocr-",
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.DEVNULL,
    )
    remaining, _ = await asyncio.wait_for(docker.communicate(), timeout=5)
    if docker.returncode != 0:
        raise RuntimeError("The OCR worker cleanup check failed")
    normal_full = cast(dict[str, float], normal["full_request_ms"])
    large_full = cast(dict[str, float], large["full_request_ms"])
    return {
        "schema_version": "screenshot-runtime-benchmark-1.0.0",
        "warmups": warmups,
        "iterations": iterations,
        "normal": normal,
        "bounded_large": large,
        "mandatory_gates": {
            "normal_p95_under_5_seconds": normal_full["p95"] <= 5_000,
            "bounded_large_p95_under_8_seconds": large_full["p95"] <= 8_000,
            "all_requests_under_8_seconds": max(
                normal_full["maximum"], large_full["maximum"]
            )
            <= 8_000,
            "no_worker_remained": not remaining.strip(),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--warmups", type=int, default=2)
    parser.add_argument("--iterations", type=int, default=10)
    args = parser.parse_args()
    if args.warmups < 0 or args.iterations < 2:
        raise ValueError("Use at least two measured iterations")
    report = asyncio.run(_run(args.warmups, args.iterations))
    print(json.dumps(report, indent=2, sort_keys=True))
    gates = cast(dict[str, bool], report["mandatory_gates"])
    return 0 if all(gates.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())

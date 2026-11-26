"""Benchmark the deterministic Investigator V2 API with reserved-domain inputs."""

from __future__ import annotations

import json
import logging
import math
import platform
from dataclasses import asdict, dataclass
from time import perf_counter
from typing import Any, cast

from fastapi.testclient import TestClient
from httpx import Response
from security_analyzer_v1.config import AppEnvironment, Settings
from security_analyzer_v1.education.references import TEMPORARY_SESSION_HEADER
from security_analyzer_v1.main import create_app

WARMUPS = 3
ITERATIONS = 20
BUDGET_MS = 250.0


@dataclass(frozen=True, slots=True)
class InvestigatorBenchmarkResult:
    warmups: int
    iterations: int
    minimum_ms: float
    median_ms: float
    p95_ms: float
    maximum_ms: float
    budget_ms: float
    within_budget: bool


def _payload(response: Response) -> dict[str, Any]:
    return cast(dict[str, Any], response.json())


def _percentile(values: list[float], fraction: float) -> float:
    ordered = sorted(values)
    return ordered[max(0, math.ceil(fraction * len(ordered)) - 1)]


def main() -> int:
    settings = Settings(
        app_environment=AppEnvironment.TESTING,
        cors_allowed_origins=["http://127.0.0.1:7357"],
        enable_investigator_v2=True,
        use_development_predictor=True,
    )
    logging.getLogger("security_analyzer_v1").setLevel(logging.ERROR)
    durations: list[float] = []
    with TestClient(create_app(settings=settings)) as client:
        paths: list[str] = []
        headers: dict[str, str] = {}
        for index in range(WARMUPS + ITERATIONS):
            analysis = client.post(
                "/api/v1/analyses/url",
                headers=headers,
                json={"url": f"https://example.com/review/{index}"},
            )
            if analysis.status_code != 200:
                raise RuntimeError("Reserved-domain setup analysis failed")
            if not headers:
                headers = {
                    TEMPORARY_SESSION_HEADER: analysis.headers[TEMPORARY_SESSION_HEADER]
                }
            paths.append(
                "/api/v2/analyses/"
                f"{_payload(analysis)['analysis_id']}/investigator/respond"
            )

        for index, path in enumerate(paths):
            started = perf_counter()
            response = client.post(
                path,
                headers=headers,
                json={"question_intent": "why_flagged", "depth": "simple"},
            )
            elapsed_ms = (perf_counter() - started) * 1_000
            if response.status_code != 200:
                raise RuntimeError("Investigator benchmark request failed")
            if index >= WARMUPS:
                durations.append(elapsed_ms)

    p95 = _percentile(durations, 0.95)
    result = InvestigatorBenchmarkResult(
        warmups=WARMUPS,
        iterations=ITERATIONS,
        minimum_ms=round(min(durations), 3),
        median_ms=round(_percentile(durations, 0.5), 3),
        p95_ms=round(p95, 3),
        maximum_ms=round(max(durations), 3),
        budget_ms=BUDGET_MS,
        within_budget=p95 <= BUDGET_MS,
    )
    report = {
        "benchmark_schema_version": "investigator-v2-benchmark-1.0.0",
        "fixture_policy": "reserved-domain passive analyses only",
        "response_mode": "deterministic_only",
        "external_network": "not_used",
        "platform": platform.platform(),
        "result": asdict(result),
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if result.within_budget else 1


if __name__ == "__main__":
    raise SystemExit(main())

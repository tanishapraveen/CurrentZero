"""Run bounded local V1 regression benchmarks against synthetic inputs only."""

from __future__ import annotations

import argparse
import base64
import ctypes
import hashlib
import json
import logging
import math
import os
import platform
import secrets
import subprocess  # nosec B404
import sys
from collections.abc import Callable
from ctypes import wintypes
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from time import perf_counter
from typing import Any, cast
from urllib.parse import quote
from uuid import uuid4

import psycopg
from argon2 import PasswordHasher
from fastapi.testclient import TestClient
from httpx import Response
from psycopg import sql
from security_analyzer_v1.accounts.mailer import AccountMail
from security_analyzer_v1.config import AppEnvironment, Settings
from security_analyzer_v1.education.references import TEMPORARY_SESSION_HEADER
from security_analyzer_v1.main import create_app
from security_analyzer_v1.modeling.artifacts import LocalArtifactRegistry
from security_analyzer_v1.ownership.access import NATIVE_ANONYMOUS_HEADER
from security_analyzer_v1.persistence.database import Database
from security_analyzer_v1.persistence.models import RateLimitWindowRecord
from security_analyzer_v1.persistence.repositories import RetentionRepository

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = REPOSITORY_ROOT / "backend"
COMPOSE_ENV = REPOSITORY_ROOT / ".env.compose"
QR_FIXTURE = REPOSITORY_ROOT / "shared" / "fixtures" / "qr_url_example_com.png"


@dataclass(frozen=True, slots=True)
class BenchmarkResult:
    name: str
    budget_ms: float
    warmups: int
    iterations: int
    minimum_ms: float
    median_ms: float
    p95_ms: float
    maximum_ms: float
    within_budget: bool


@dataclass(frozen=True, slots=True)
class ResourceResult:
    name: str
    budget_mib: float
    observed_mib: float
    measurement: str
    within_budget: bool


@dataclass(slots=True)
class RecordingMailProvider:
    messages: list[AccountMail] = field(default_factory=list)

    def send(self, message: AccountMail) -> None:
        self.messages.append(message)


def _percentile(values: list[float], percentile: float) -> float:
    ordered = sorted(values)
    index = max(0, math.ceil(percentile * len(ordered)) - 1)
    return ordered[index]


def _measure(
    name: str,
    *,
    budget_ms: float,
    warmups: int,
    iterations: int,
    operation: Callable[[], None],
) -> BenchmarkResult:
    if iterations < 1 or warmups < 0:
        raise ValueError("Benchmark counts must be bounded positive values")
    for _ in range(warmups):
        operation()
    durations: list[float] = []
    for _ in range(iterations):
        started = perf_counter()
        operation()
        durations.append((perf_counter() - started) * 1_000)
    median = _percentile(durations, 0.5)
    p95 = _percentile(durations, 0.95)
    return BenchmarkResult(
        name=name,
        budget_ms=budget_ms,
        warmups=warmups,
        iterations=iterations,
        minimum_ms=round(min(durations), 3),
        median_ms=round(median, 3),
        p95_ms=round(p95, 3),
        maximum_ms=round(max(durations), 3),
        within_budget=p95 <= budget_ms,
    )


def _json_object(response: Response) -> dict[str, Any]:
    return cast(dict[str, Any], response.json())


def _expect(response: Response, status_code: int) -> None:
    if response.status_code != status_code:
        raise RuntimeError(
            f"Synthetic benchmark request failed with HTTP {response.status_code}"
        )


def _process_memory_bytes() -> tuple[int, int] | None:
    if os.name != "nt":
        return None

    class ProcessMemoryCounters(ctypes.Structure):
        _fields_ = [
            ("cb", wintypes.DWORD),
            ("page_fault_count", wintypes.DWORD),
            ("peak_working_set_size", ctypes.c_size_t),
            ("working_set_size", ctypes.c_size_t),
            ("quota_peak_paged_pool_usage", ctypes.c_size_t),
            ("quota_paged_pool_usage", ctypes.c_size_t),
            ("quota_peak_non_paged_pool_usage", ctypes.c_size_t),
            ("quota_non_paged_pool_usage", ctypes.c_size_t),
            ("pagefile_usage", ctypes.c_size_t),
            ("peak_pagefile_usage", ctypes.c_size_t),
        ]

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    get_current_process = kernel32.GetCurrentProcess
    get_current_process.restype = wintypes.HANDLE
    get_process_memory_info = psapi.GetProcessMemoryInfo
    get_process_memory_info.argtypes = [
        wintypes.HANDLE,
        ctypes.POINTER(ProcessMemoryCounters),
        wintypes.DWORD,
    ]
    get_process_memory_info.restype = wintypes.BOOL
    counters = ProcessMemoryCounters()
    counters.cb = ctypes.sizeof(counters)
    if not get_process_memory_info(
        get_current_process(), ctypes.byref(counters), counters.cb
    ):
        raise ctypes.WinError(ctypes.get_last_error())
    return int(counters.working_set_size), int(counters.peak_working_set_size)


def _api_benchmarks() -> tuple[list[BenchmarkResult], list[ResourceResult]]:
    settings = Settings(
        app_environment=AppEnvironment.TESTING,
        cors_allowed_origins=["http://localhost:7357"],
        use_development_predictor=True,
    )
    results: list[BenchmarkResult] = []
    qr_payload = {
        "filename": "reserved-example.png",
        "declared_media_type": "image/png",
        "image_base64": base64.b64encode(QR_FIXTURE.read_bytes()).decode("ascii"),
    }
    message_payload = {
        "message_type": "sms",
        "body": (
            "Review https://example.com/account, https://example.org/help, and "
            "https://example.net/verify using a separately opened official app."
        ),
    }
    app = create_app(settings=settings)
    logging.getLogger("security_analyzer_v1").setLevel(logging.ERROR)
    with TestClient(app) as client:
        initial = client.post(
            "/api/v1/analyses/url",
            json={"url": "https://www.example.com/account?source=benchmark"},
        )
        _expect(initial, 200)
        temporary_session = initial.headers[TEMPORARY_SESSION_HEADER]
        initial_id = _json_object(initial)["analysis_id"]
        private_headers = {TEMPORARY_SESSION_HEADER: temporary_session}

        def analyze_url() -> None:
            response = client.post(
                "/api/v1/analyses/url",
                headers=private_headers,
                json={"url": "https://www.example.com/path?q=synthetic"},
            )
            _expect(response, 200)

        def analyze_message() -> None:
            response = client.post(
                "/api/v1/analyses/message",
                headers=private_headers,
                json=message_payload,
            )
            _expect(response, 200)

        def analyze_qr() -> None:
            response = client.post(
                "/api/v1/analyses/qr",
                headers=private_headers,
                json=qr_payload,
            )
            _expect(response, 200)

        def investigate() -> None:
            response = client.post(
                f"/api/v1/analyses/{initial_id}/investigator",
                headers=private_headers,
            )
            _expect(response, 200)

        results.append(
            _measure(
                "passive_url_api",
                budget_ms=250,
                warmups=3,
                iterations=20,
                operation=analyze_url,
            )
        )
        results.append(
            _measure(
                "message_three_urls_api",
                budget_ms=500,
                warmups=2,
                iterations=12,
                operation=analyze_message,
            )
        )
        memory_before = _process_memory_bytes()
        results.append(
            _measure(
                "qr_decode_and_analysis_api",
                budget_ms=2_000,
                warmups=1,
                iterations=8,
                operation=analyze_qr,
            )
        )
        memory_after = _process_memory_bytes()
        resource_results: list[ResourceResult] = []
        if memory_before is not None and memory_after is not None:
            peak_delta_mib = max(0, memory_after[1] - memory_before[1]) / (1024**2)
            resource_results.append(
                ResourceResult(
                    name="qr_process_peak_working_set_delta",
                    budget_mib=192,
                    observed_mib=round(peak_delta_mib, 3),
                    measurement="Windows process peak working-set increase",
                    within_budget=peak_delta_mib <= 192,
                )
            )
        results.append(
            _measure(
                "deterministic_investigator_api",
                budget_ms=250,
                warmups=3,
                iterations=20,
                operation=investigate,
            )
        )
    return results, resource_results


def _read_compose_environment() -> dict[str, str]:
    values: dict[str, str] = {}
    for raw_line in COMPOSE_ENV.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        key, separator, value = line.partition("=")
        if not separator:
            raise RuntimeError("Malformed local Compose environment")
        values[key] = value
    required = {"POSTGRES_USER", "POSTGRES_PASSWORD", "POSTGRES_PORT"}
    if not required.issubset(values):
        raise RuntimeError("Local Compose environment is incomplete")
    return values


def _database_benchmarks() -> list[BenchmarkResult]:
    compose = _read_compose_environment()
    database_name = f"quishguard_benchmark_{uuid4().hex[:12]}"

    def admin_connection() -> psycopg.Connection[tuple[object, ...]]:
        return psycopg.connect(
            host="127.0.0.1",
            port=int(compose["POSTGRES_PORT"]),
            user=compose["POSTGRES_USER"],
            password=compose["POSTGRES_PASSWORD"],
            dbname="postgres",
            autocommit=True,
        )

    with admin_connection() as admin:
        admin.execute(
            sql.SQL("CREATE DATABASE {}").format(sql.Identifier(database_name))
        )
    encoded_user = quote(compose["POSTGRES_USER"], safe="")
    encoded_password = quote(compose["POSTGRES_PASSWORD"], safe="")
    database_url = (
        f"postgresql+psycopg://{encoded_user}:{encoded_password}"
        f"@127.0.0.1:{compose['POSTGRES_PORT']}/{database_name}"
    )
    child_environment = os.environ.copy()
    child_environment["DATABASE_URL"] = database_url
    database: Database | None = None
    try:
        migration = subprocess.run(  # nosec B603
            [
                sys.executable,
                "-m",
                "alembic",
                "-c",
                "alembic.ini",
                "upgrade",
                "head",
            ],
            cwd=BACKEND_ROOT,
            env=child_environment,
            check=False,
        )
        if migration.returncode != 0:
            raise RuntimeError("Synthetic benchmark migration failed")

        database = Database(database_url)
        mailer = RecordingMailProvider()
        settings = Settings.model_validate(
            {
                "app_environment": AppEnvironment.TESTING,
                "cors_allowed_origins": ["http://localhost:7357"],
                "enable_account_system": True,
                "database_url": database_url,
                "auth_session_secret": secrets.token_urlsafe(48),
                "rate_limit_secret": secrets.token_urlsafe(48),
            }
        )
        password = secrets.token_urlsafe(24)
        email = f"benchmark-{uuid4().hex[:12]}@example.test"
        results: list[BenchmarkResult] = []
        app = create_app(settings=settings, database=database, mail_provider=mailer)
        logging.getLogger("security_analyzer_v1").setLevel(logging.ERROR)
        with TestClient(app) as client:
            registration = client.post(
                "/api/v1/auth/register",
                json={"email": email, "password": password},
            )
            _expect(registration, 202)
            login_state: dict[str, str] = {}

            def login() -> None:
                response = client.post(
                    "/api/v1/auth/native/login",
                    headers={"Origin": "http://localhost:7357"},
                    json={"email": email, "password": password},
                )
                _expect(response, 200)
                login_state["token"] = str(_json_object(response)["access_token"])

            results.append(
                _measure(
                    "native_login_argon2id",
                    budget_ms=1_500,
                    warmups=1,
                    iterations=6,
                    operation=login,
                )
            )
            authenticated_headers = {"Authorization": f"Bearer {login_state['token']}"}
            analysis = client.post(
                "/api/v1/analyses/url",
                headers=authenticated_headers,
                json={"url": "https://example.com/saved-benchmark"},
            )
            _expect(analysis, 200)
            analysis_id = str(_json_object(analysis)["analysis_id"])
            saved = client.post(
                f"/api/v1/analyses/{analysis_id}/save",
                headers=authenticated_headers,
            )
            _expect(saved, 200)

            def history_list() -> None:
                response = client.get("/api/v1/history", headers=authenticated_headers)
                _expect(response, 200)

            def history_detail() -> None:
                response = client.get(
                    f"/api/v1/history/{analysis_id}",
                    headers=authenticated_headers,
                )
                _expect(response, 200)

            results.extend(
                [
                    _measure(
                        "saved_history_list_api",
                        budget_ms=300,
                        warmups=3,
                        iterations=20,
                        operation=history_list,
                    ),
                    _measure(
                        "saved_history_detail_api",
                        budget_ms=300,
                        warmups=3,
                        iterations=20,
                        operation=history_detail,
                    ),
                ]
            )

            anonymous = client.post(
                "/api/v1/anonymous/native",
                headers={"Origin": "http://localhost:7357"},
            )
            _expect(anonymous, 200)
            anonymous_token = str(_json_object(anonymous)["access_token"])
            anonymous_headers = {"Authorization": f"Bearer {anonymous_token}"}
            transfer_ids: list[str] = []
            for _ in range(100):
                response = client.post(
                    "/api/v1/analyses/url",
                    headers=anonymous_headers,
                    json={"url": "https://example.org/transfer-benchmark"},
                )
                _expect(response, 200)
                transfer_ids.append(str(_json_object(response)["analysis_id"]))
            transfer_headers = {
                **authenticated_headers,
                NATIVE_ANONYMOUS_HEADER: f"Bearer {anonymous_token}",
                "Idempotency-Key": f"benchmark-{uuid4().hex}",
            }

            def transfer_one_hundred() -> None:
                response = client.post(
                    "/api/v1/transfer",
                    headers=transfer_headers,
                    json={"analysis_ids": transfer_ids},
                )
                _expect(response, 200)
                if len(_json_object(response)["transferred_analysis_ids"]) != 100:
                    raise RuntimeError("Synthetic transfer count did not match")

            results.append(
                _measure(
                    "transfer_100_analyses_api",
                    budget_ms=1_500,
                    warmups=0,
                    iterations=1,
                    operation=transfer_one_hundred,
                )
            )

        expired_at = datetime.now(UTC) - timedelta(minutes=1)
        window_started_at = expired_at - timedelta(minutes=5)
        with database.session() as session:
            session.add_all(
                [
                    RateLimitWindowRecord(
                        purpose="benchmark_cleanup",
                        subject_digest=hashlib.sha256(str(index).encode()).digest(),
                        window_started_at=window_started_at,
                        request_count=1,
                        expires_at=expired_at,
                    )
                    for index in range(1_000)
                ]
            )

        def cleanup_one_thousand() -> None:
            with database.session() as session:
                deleted = RetentionRepository(session).cleanup()
                if deleted["rate_limit_windows"] != 1_000:
                    raise RuntimeError("Synthetic cleanup count did not match")

        results.append(
            _measure(
                "retention_cleanup_1000_rows",
                budget_ms=5_000,
                warmups=0,
                iterations=1,
                operation=cleanup_one_thousand,
            )
        )
        return results
    finally:
        if database is not None:
            database.dispose()
        with admin_connection() as admin:
            admin.execute(
                "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                "WHERE datname = %s AND pid <> pg_backend_pid()",
                (database_name,),
            )
            admin.execute(
                sql.SQL("DROP DATABASE IF EXISTS {}").format(
                    sql.Identifier(database_name)
                )
            )


def _artifact_benchmark(artifact_root: Path) -> BenchmarkResult:
    root = artifact_root.resolve(strict=True)
    manifest = root / "artifact" / "manifest.json"
    expected_digest = hashlib.sha256(manifest.read_bytes()).hexdigest()
    registry = LocalArtifactRegistry(artifact_root=root)

    def load_artifact() -> None:
        package = registry.load_research(
            manifest_relative_path="artifact/manifest.json",
            expected_manifest_sha256=expected_digest,
        )
        if package.manifest_sha256 != expected_digest:
            raise RuntimeError("Artifact digest changed during benchmark")

    return _measure(
        "research_artifact_validation_and_load",
        budget_ms=100,
        warmups=3,
        iterations=20,
        operation=load_artifact,
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run bounded synthetic release regression benchmarks."
    )
    parser.add_argument("--artifact-root", type=Path)
    parser.add_argument("--artifact-only", action="store_true")
    arguments = parser.parse_args()
    if arguments.artifact_only and arguments.artifact_root is None:
        parser.error("--artifact-only requires --artifact-root")
    started = datetime.now(UTC)
    password_hasher = PasswordHasher()
    resource_results: list[ResourceResult] = []
    if arguments.artifact_only:
        results: list[BenchmarkResult] = []
    else:
        api_results, resource_results = _api_benchmarks()
        results = [*api_results, *_database_benchmarks()]
    if arguments.artifact_root is not None:
        results.append(_artifact_benchmark(arguments.artifact_root))
    report = {
        "benchmark_schema_version": "release-benchmark-1.0.0",
        "started_at": started.isoformat(),
        "completed_at": datetime.now(UTC).isoformat(),
        "fixture_policy": "reserved domains and synthetic records only",
        "platform": platform.platform(),
        "processor": platform.processor() or "not reported by platform",
        "logical_cpu_count": os.cpu_count(),
        "argon2id": {
            "time_cost": password_hasher.time_cost,
            "memory_cost_kib": password_hasher.memory_cost,
            "parallelism": password_hasher.parallelism,
            "hash_len": password_hasher.hash_len,
            "salt_len": password_hasher.salt_len,
        },
        "results": [asdict(result) for result in results],
        "resource_results": [asdict(result) for result in resource_results],
        "all_within_budget": all(result.within_budget for result in results)
        and all(result.within_budget for result in resource_results),
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["all_within_budget"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

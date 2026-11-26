"""Run real Flutter Web-to-FastAPI analysis, education, and Learn flows."""

from __future__ import annotations

import base64
import json
import os
import secrets
import socket

# Commands use fixed argument arrays and never enable a shell.
import subprocess  # nosec B404
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import quote, urlsplit
from uuid import uuid4

import psycopg
from psycopg import sql

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIRECTORY = REPOSITORY_ROOT / "backend"
FRONTEND_DIRECTORY = REPOSITORY_ROOT / "frontend"
QR_FIXTURE_PATH = REPOSITORY_ROOT / "shared" / "fixtures" / "qr_url_example_com.png"
COMPOSE_ENV = REPOSITORY_ROOT / ".env.compose"
WEB_HOST = "127.0.0.1"
WEB_PORT = 7457
API_HOST = WEB_HOST
API_PORT = 8124
WEB_ORIGIN = f"http://{WEB_HOST}:{WEB_PORT}"
API_BASE_URL = f"http://{API_HOST}:{API_PORT}"
OCR_IMAGE_DIGEST = (
    "sha256:7bddd0d9f417f6de4ee8066235de27bd6ee51d334a4c8d0628b7284ac7aee49a"
)


def validate_web_runtime_hosts(frontend_origin: str, api_base_url: str) -> None:
    """Fail before launch when Web cookies would cross localhost site names."""
    frontend = urlsplit(frontend_origin)
    api = urlsplit(api_base_url)
    if frontend.scheme != "http" or api.scheme != "http":
        raise ValueError("The local Web E2E flow requires loopback HTTP URLs")
    if frontend.hostname != api.hostname:
        raise ValueError(
            "Flutter Web and FastAPI must use the same hostname for cookie sessions"
        )


def read_compose_environment() -> dict[str, str]:
    values: dict[str, str] = {}
    for raw_line in COMPOSE_ENV.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        key, separator, value = line.partition("=")
        if separator:
            values[key] = value
    required = {"POSTGRES_USER", "POSTGRES_PASSWORD", "POSTGRES_PORT"}
    if not required.issubset(values):
        raise RuntimeError("Local Compose environment is incomplete")
    return values


def emit_process_output(output: bytes) -> None:
    sys.stdout.buffer.write(output)
    sys.stdout.buffer.flush()


def verified_test_exit_code(returncode: int, output: bytes) -> int:
    """Require the integration driver's success receipt, not just tool exit."""
    if returncode != 0:
        return returncode
    if b"Failure Details:" in output or b"All tests passed." not in output:
        return 1
    return 0


def wait_for_local_service(url: str, process: subprocess.Popen[bytes]) -> None:
    for _ in range(80):
        if process.poll() is not None:
            raise RuntimeError(f"Local service exited before becoming ready: {url}")
        try:
            # Callers pass only fixed loopback HTTP health endpoints.
            with urllib.request.urlopen(url, timeout=0.5) as response:  # nosec B310
                if response.status == 200:
                    return
        except (OSError, urllib.error.URLError):
            time.sleep(0.25)
    raise TimeoutError(f"Local service did not become ready: {url}")


def stop_process(process: subprocess.Popen[bytes]) -> None:
    if process.poll() is not None:
        return
    if os.name == "nt":
        taskkill = Path(os.environ["SYSTEMROOT"]) / "System32" / "taskkill.exe"
        subprocess.run(  # nosec B603
            [str(taskkill), "/PID", str(process.pid), "/T", "/F"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
        return
    process.terminate()
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=5)


def main() -> int:
    validate_web_runtime_hosts(WEB_ORIGIN, API_BASE_URL)
    # Never attach to or stop the user's existing review services.
    for port in (WEB_PORT, API_PORT, 4444):
        with socket.socket() as probe:
            probe.bind((WEB_HOST, port))
    flutter = os.environ.get("FLUTTER_EXECUTABLE", "flutter")
    chromedriver = os.environ.get("CHROMEDRIVER_EXECUTABLE", "chromedriver")
    ocr_docker = Path(os.environ.get("SCREENSHOT_OCR_DOCKER_EXECUTABLE", ""))
    if not ocr_docker.is_absolute() or not ocr_docker.is_file():
        raise RuntimeError(
            "SCREENSHOT_OCR_DOCKER_EXECUTABLE must name the reviewed Docker client"
        )
    encoded_qr_fixture = base64.b64encode(QR_FIXTURE_PATH.read_bytes()).decode("ascii")
    compose = read_compose_environment()
    database_name = f"quishguard_e2e_{uuid4().hex[:12]}"

    def admin_connection() -> psycopg.Connection[tuple[object, ...]]:
        return psycopg.connect(
            host="127.0.0.1",
            port=int(compose["POSTGRES_PORT"]),
            user=compose["POSTGRES_USER"],
            password=compose["POSTGRES_PASSWORD"],
            dbname="postgres",
            autocommit=True,
        )

    def drop_database() -> None:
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
    backend_environment = os.environ.copy()
    backend_environment.update(
        {
            "APP_ENVIRONMENT": "testing",
            "ENABLE_ACCOUNT_SYSTEM": "true",
            "ENABLE_INVESTIGATOR_V2": "true",
            "ENABLE_V2_LEARNING_STUDIO": "true",
            "ENABLE_EXTERNAL_AI_PROVIDER": "false",
            "ENABLE_ACTIVE_INSPECTION": "false",
            "ENABLE_EMPIRICAL_PREDICTOR": "false",
            "ENABLE_SCREENSHOT_ANALYSIS": "true",
            "SCREENSHOT_OCR_DOCKER_EXECUTABLE": str(ocr_docker),
            "SCREENSHOT_OCR_IMAGE_DIGEST": OCR_IMAGE_DIGEST,
            "DATABASE_URL": database_url,
            "AUTH_SESSION_SECRET": secrets.token_urlsafe(48),
            "RATE_LIMIT_SECRET": secrets.token_urlsafe(48),
            "CORS_ALLOWED_ORIGINS": json.dumps([WEB_ORIGIN]),
        }
    )
    migration = subprocess.run(  # nosec B603
        [sys.executable, "-m", "alembic", "-c", "alembic.ini", "upgrade", "head"],
        cwd=BACKEND_DIRECTORY,
        env=backend_environment,
        check=False,
    )
    if migration.returncode != 0:
        drop_database()
        return migration.returncode

    backend_process = subprocess.Popen(  # nosec B603
        [
            sys.executable,
            "-m",
            "uvicorn",
            "security_analyzer_v1.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(API_PORT),
            "--no-access-log",
        ],
        cwd=BACKEND_DIRECTORY,
        env=backend_environment,
    )
    driver_process: subprocess.Popen[bytes] | None = None
    try:
        wait_for_local_service(f"{API_BASE_URL}/api/v1/health", backend_process)
        driver_process = subprocess.Popen(  # nosec B603
            [chromedriver, "--port=4444"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.STDOUT,
        )
        wait_for_local_service("http://127.0.0.1:4444/status", driver_process)
        flutter_process = subprocess.Popen(  # nosec B603
            [
                flutter,
                "drive",
                "--no-pub",
                "--driver=test_driver/integration_test.dart",
                "--target=integration_test/url_flow_test.dart",
                "-d",
                "web-server",
                f"--web-hostname={WEB_HOST}",
                f"--web-port={WEB_PORT}",
                f"--dart-define=API_BASE_URL={API_BASE_URL}",
                "--dart-define=ENABLE_ACCOUNT_SYSTEM=true",
                "--dart-define=ENABLE_INVESTIGATOR_V2=true",
                "--dart-define=ENABLE_V2_LEARNING_STUDIO=true",
                "--dart-define=ENABLE_SCREENSHOT_ANALYSIS=true",
                f"--dart-define=E2E_QR_BASE64={encoded_qr_fixture}",
            ],
            cwd=FRONTEND_DIRECTORY,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
        try:
            # Includes compilation; individual UI waits remain bounded in Dart.
            output, _ = flutter_process.communicate(timeout=720)
        except subprocess.TimeoutExpired:
            stop_process(flutter_process)
            remaining, _ = flutter_process.communicate()
            output = remaining
            emit_process_output(output)
            print("Flutter Web integration flow timed out.", flush=True)
            return 124
        emit_process_output(output)
        return verified_test_exit_code(flutter_process.returncode, output)
    finally:
        if driver_process is not None:
            stop_process(driver_process)
        stop_process(backend_process)
        drop_database()


if __name__ == "__main__":
    raise SystemExit(main())

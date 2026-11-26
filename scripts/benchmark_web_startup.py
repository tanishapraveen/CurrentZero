"""Measure a bounded Flutter Web release cold first-frame proxy on localhost."""

from __future__ import annotations

import argparse
import json
import math
import subprocess  # nosec B404
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, cast

HOST = "127.0.0.1"
WEB_PORT = 7358
DRIVER_PORT = 4444
WARMUPS = 1
ITERATIONS = 5
BUDGET_MS = 3_000.0


def _request_json(
    url: str,
    *,
    method: str = "GET",
    payload: dict[str, object] | None = None,
    timeout: float = 10,
) -> dict[str, Any]:
    body = None
    headers: dict[str, str] = {}
    if payload is not None:
        body = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(  # nosec B310
        url,
        data=body,
        headers=headers,
        method=method,
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:  # nosec B310
        return cast(dict[str, Any], json.loads(response.read().decode("utf-8")))


def _wait_ready(url: str, process: subprocess.Popen[bytes]) -> None:
    for _ in range(100):
        if process.poll() is not None:
            raise RuntimeError("Local benchmark process exited before readiness")
        try:
            with urllib.request.urlopen(url, timeout=0.5):  # nosec B310
                return
        except (OSError, urllib.error.URLError):
            time.sleep(0.1)
    raise TimeoutError("Local benchmark process did not become ready")


def _stop(process: subprocess.Popen[bytes]) -> None:
    if process.poll() is not None:
        return
    process.terminate()
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=5)


def _session() -> str:
    response = _request_json(
        f"http://{HOST}:{DRIVER_PORT}/session",
        method="POST",
        payload={
            "capabilities": {
                "alwaysMatch": {
                    "browserName": "chrome",
                    "pageLoadStrategy": "eager",
                    "goog:chromeOptions": {
                        "args": [
                            "--headless=new",
                            "--disable-gpu",
                            "--incognito",
                            "--window-size=1280,900",
                        ]
                    },
                }
            }
        },
        timeout=30,
    )
    value = cast(dict[str, Any], response["value"])
    return str(value["sessionId"])


def _delete_session(session_id: str) -> None:
    _request_json(
        f"http://{HOST}:{DRIVER_PORT}/session/{session_id}",
        method="DELETE",
    )


def _first_frame_ms() -> float:
    session_id = _session()
    try:
        started = time.perf_counter()
        _request_json(
            f"http://{HOST}:{DRIVER_PORT}/session/{session_id}/url",
            method="POST",
            payload={"url": f"http://{HOST}:{WEB_PORT}/"},
            timeout=30,
        )
        script = (
            "const pane=document.querySelector('flt-glass-pane');"
            "if(!pane){return false;}"
            "const root=pane.shadowRoot;"
            "return !!(pane.children.length || (root && "
            "(root.querySelector('canvas') || root.children.length)));"
        )
        for _ in range(200):
            result = _request_json(
                f"http://{HOST}:{DRIVER_PORT}/session/{session_id}/execute/sync",
                method="POST",
                payload={"script": script, "args": []},
            )
            if result.get("value") is True:
                screenshot = _request_json(
                    f"http://{HOST}:{DRIVER_PORT}/session/{session_id}/screenshot"
                )
                if len(str(screenshot.get("value", ""))) > 5_000:
                    return (time.perf_counter() - started) * 1_000
            time.sleep(0.025)
        raise TimeoutError("Flutter first-frame proxy did not become ready")
    finally:
        _delete_session(session_id)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Benchmark a local Flutter Web release first-frame proxy."
    )
    parser.add_argument("--chromedriver", type=Path, required=True)
    parser.add_argument("--web-root", type=Path, required=True)
    arguments = parser.parse_args()
    driver = arguments.chromedriver.resolve(strict=True)
    web_root = arguments.web_root.resolve(strict=True)
    if not (web_root / "index.html").is_file():
        raise RuntimeError("Flutter Web release index is missing")

    server_process = subprocess.Popen(  # nosec B603
        [
            sys.executable,
            "-m",
            "http.server",
            str(WEB_PORT),
            "--bind",
            HOST,
            "--directory",
            str(web_root),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    driver_process: subprocess.Popen[bytes] | None = None
    try:
        _wait_ready(f"http://{HOST}:{WEB_PORT}/", server_process)
        driver_process = subprocess.Popen(  # nosec B603
            [str(driver), f"--port={DRIVER_PORT}", f"--allowed-ips={HOST}"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        _wait_ready(f"http://{HOST}:{DRIVER_PORT}/status", driver_process)
        for _ in range(WARMUPS):
            _first_frame_ms()
        durations = [_first_frame_ms() for _ in range(ITERATIONS)]
        ordered = sorted(durations)
        p95 = ordered[max(0, math.ceil(0.95 * len(ordered)) - 1)]
        report = {
            "benchmark_schema_version": "web-startup-benchmark-1.0.0",
            "measurement": (
                "fresh headless Chrome navigation until Flutter glass pane and "
                "non-empty screenshot"
            ),
            "warmups": WARMUPS,
            "iterations": ITERATIONS,
            "budget_ms": BUDGET_MS,
            "minimum_ms": round(min(durations), 3),
            "median_ms": round(ordered[len(ordered) // 2], 3),
            "p95_ms": round(p95, 3),
            "maximum_ms": round(max(durations), 3),
            "within_budget": p95 <= BUDGET_MS,
        }
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0 if report["within_budget"] else 1
    finally:
        if driver_process is not None:
            _stop(driver_process)
        _stop(server_process)


if __name__ == "__main__":
    raise SystemExit(main())

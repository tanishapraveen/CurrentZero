"""Governed container regression harness for Sprint 4A-D3 only."""

from __future__ import annotations

import argparse
import json
import re
import statistics

# D3 explicitly tests a fixed subprocess boundary.
import subprocess  # nosec B404
import time
import uuid
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Final, cast

from spikes.sprint_4a_ocr.ocr_spike import (
    EvaluationCase,
    build_evaluation_cases,
    character_accuracy,
    normalized_text,
    validate_image_bytes,
)
from spikes.sprint_4a_tesseract.tesseract_spike import parse_tsv

DEADLINE_SECONDS: Final = 8.0
MAX_STDOUT_BYTES: Final = 2 * 1024 * 1024
MAX_STDERR_BYTES: Final = 16 * 1024
MEMORY_LIMIT: Final = "384m"
CPU_LIMIT: Final = "2"
PID_LIMIT: Final = "32"
TESSDATA_DIR: Final = "/usr/local/share/tessdata"
CONTAINER_TMPFS: Final = f"{PurePosixPath('/') / 'tmp'}:size=1m,noexec,nosuid,nodev"


@dataclass(frozen=True, slots=True)
class Invocation:
    return_code: int
    stdout: bytes
    stderr: bytes
    elapsed_seconds: float
    maximum_resident_kib: int | None


class ContainerTimeout(RuntimeError):
    """Raised after a timed-out container has been force-removed."""

    def __init__(self, cleanup_seconds: float, container_absent: bool) -> None:
        super().__init__("OCR container exceeded its deadline")
        self.cleanup_seconds = cleanup_seconds
        self.container_absent = container_absent


def fixed_container_command(
    docker: Path,
    image: str,
    container_name: str,
) -> tuple[str, ...]:
    """Return the fixed, network-denied, resource-bounded OCR invocation."""
    return (
        str(docker),
        "run",
        "--rm",
        "--name",
        container_name,
        "--network",
        "none",
        "--read-only",
        "--pids-limit",
        PID_LIMIT,
        "--memory",
        MEMORY_LIMIT,
        "--cpus",
        CPU_LIMIT,
        "--security-opt",
        "no-new-privileges",
        "--cap-drop",
        "ALL",
        "--tmpfs",
        CONTAINER_TMPFS,
        "-i",
        image,
        "stdin",
        "stdout",
        "--tessdata-dir",
        TESSDATA_DIR,
        "-l",
        "eng",
        "--oem",
        "1",
        "--psm",
        "3",
        "tsv",
    )


def _docker_cleanup(docker: Path, container_name: str) -> tuple[float, bool]:
    started = time.perf_counter()
    # Fixed Docker command and generated container name; no shell.
    subprocess.run(  # nosec B603
        (str(docker), "rm", "--force", container_name),
        check=False,
        capture_output=True,
        timeout=2.0,
    )
    # Fixed Docker inspection command; no shell.
    inspect = subprocess.run(  # nosec B603
        (str(docker), "container", "inspect", container_name),
        check=False,
        capture_output=True,
        timeout=2.0,
    )
    return time.perf_counter() - started, inspect.returncode != 0


def _parse_maximum_resident_kib(stderr: bytes) -> int | None:
    match = re.search(rb"Maximum resident set size \(kbytes\):\s*(\d+)", stderr)
    return int(match.group(1)) if match else None


def run_container_ocr(
    case: EvaluationCase,
    *,
    docker: Path,
    image: str,
    timeout: float = DEADLINE_SECONDS,
) -> Invocation:
    validate_image_bytes(case.image_bytes)
    container_name = f"qg-d3-{uuid.uuid4().hex}"
    command = fixed_container_command(docker, image, container_name)
    started = time.perf_counter()
    try:
        # Fixed command tuple; no shell or user-controlled OCR arguments.
        result = subprocess.run(  # nosec B603
            command,
            input=case.image_bytes,
            capture_output=True,
            check=False,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as error:
        cleanup_seconds, absent = _docker_cleanup(docker, container_name)
        raise ContainerTimeout(cleanup_seconds, absent) from error
    elapsed = time.perf_counter() - started
    if len(result.stdout) > MAX_STDOUT_BYTES:
        raise RuntimeError("OCR stdout exceeded its retained boundary")
    if len(result.stderr) > MAX_STDERR_BYTES:
        raise RuntimeError("OCR stderr exceeded its retained boundary")
    return Invocation(
        return_code=result.returncode,
        stdout=result.stdout,
        stderr=result.stderr,
        elapsed_seconds=elapsed,
        maximum_resident_kib=_parse_maximum_resident_kib(result.stderr),
    )


def evaluate_case(
    case: EvaluationCase,
    *,
    docker: Path,
    image: str,
) -> dict[str, object]:
    invocation = run_container_ocr(case, docker=docker, image=image)
    words = parse_tsv(invocation.stdout) if invocation.return_code == 0 else []
    actual_text = " ".join(str(word["text"]) for word in words)
    expected_urls = re.findall(
        r"(?:https?://)?(?:[a-z0-9-]+\.)+[a-z]{2,}(?:/[^\s]*)?",
        case.expected_text.casefold(),
    )
    return {
        "name": case.name,
        "completed": invocation.return_code == 0 and bool(words),
        "return_code": invocation.return_code,
        "seconds": invocation.elapsed_seconds,
        "character_accuracy": character_accuracy(case.expected_text, actual_text),
        "url_case": bool(expected_urls),
        "url_tokens_readable": all(
            token in normalized_text(actual_text) for token in expected_urls
        ),
        "encoded_bytes": len(case.image_bytes),
        "word_count": len(words),
        "stdout_bytes": len(invocation.stdout),
        "stderr_bytes": len(invocation.stderr),
        "maximum_resident_kib": invocation.maximum_resident_kib,
    }


def run_regression(
    repository_root: Path,
    docker: Path,
    image: str,
) -> dict[str, object]:
    cases = build_evaluation_cases(repository_root)
    results = [evaluate_case(case, docker=docker, image=image) for case in cases]
    url_results = [result for result in results if result["url_case"]]
    completed = [result for result in results if result["completed"]]
    by_name = {str(result["name"]): result for result in results}

    try:
        run_container_ocr(cases[-1], docker=docker, image=image, timeout=0.001)
    except ContainerTimeout as error:
        timeout_proof = {
            "forced_deadline_seconds": 0.001,
            "cleanup_seconds": error.cleanup_seconds,
            "container_absent_after_cleanup": error.container_absent,
        }
    else:
        raise AssertionError("forced OCR timeout unexpectedly completed")

    return {
        "schema_version": "sprint-4a-d3-container-regression-1.0.0",
        "case_count": len(results),
        "completed_count": len(completed),
        "mean_character_accuracy": statistics.fmean(
            cast(float, result["character_accuracy"]) for result in completed
        ),
        "url_case_count": len(url_results),
        "url_readable_case_count": sum(
            bool(result["url_tokens_readable"]) for result in url_results
        ),
        "normal_seconds": by_name["clear_message"]["seconds"],
        "large_seconds": by_name["high_resolution_mobile"]["seconds"],
        "near_bound_seconds": by_name["near_bound"]["seconds"],
        "peak_resident_kib": max(
            (
                cast(int, result["maximum_resident_kib"])
                for result in completed
                if result["maximum_resident_kib"] is not None
            ),
            default=None,
        ),
        "cases": results,
        "timeout_proof": timeout_proof,
        "limits": {
            "deadline_seconds": DEADLINE_SECONDS,
            "stdout_bytes": MAX_STDOUT_BYTES,
            "stderr_bytes": MAX_STDERR_BYTES,
            "memory": MEMORY_LIMIT,
            "cpus": CPU_LIMIT,
            "pids": PID_LIMIT,
            "network": "none",
            "filesystem": "read-only with 1 MiB noexec /tmp",
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--docker", required=True, type=Path)
    parser.add_argument("--image", required=True)
    parser.add_argument(
        "--repository-root",
        type=Path,
        default=Path(__file__).resolve().parents[2],
    )
    args = parser.parse_args()
    print(
        json.dumps(
            run_regression(
                args.repository_root.resolve(),
                args.docker.resolve(strict=True),
                args.image,
            ),
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

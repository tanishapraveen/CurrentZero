"""Local no-listener broker for the fixed governed OCR container."""

from __future__ import annotations

import os
import re
import subprocess  # nosec B404 - fixed allowlisted local executor boundary
import sys
import threading
from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO

from security_analyzer_v1.analysis.screenshot.executor_protocol import (
    MAX_EXECUTOR_HEADER_BYTES,
    OcrExecutorProtocolError,
    decode_request,
)
from security_analyzer_v1.analysis.screenshot.limits import (
    MAX_OCR_DIAGNOSTIC_BYTES,
    MAX_OCR_PGM_BYTES,
    MAX_OCR_TSV_BYTES,
    NORMAL_PROCESSING_DEADLINE_SECONDS,
)

_DIGEST = re.compile(r"\Asha256:[a-f0-9]{64}\Z")
_BROKER_INPUT_LIMIT = 4 + MAX_EXECUTOR_HEADER_BYTES + MAX_OCR_PGM_BYTES


@dataclass(frozen=True, slots=True)
class BrokerConfiguration:
    docker_executable: Path
    image_digest: str

    @classmethod
    def from_environment(cls) -> BrokerConfiguration:
        executable_value = os.environ.get("SCREENSHOT_OCR_DOCKER_EXECUTABLE", "")
        digest = os.environ.get("SCREENSHOT_OCR_IMAGE_DIGEST", "")
        executable = Path(executable_value)
        if not executable.is_absolute() or not executable.is_file():
            raise RuntimeError("The governed OCR executor is not configured.")
        if not _DIGEST.fullmatch(digest):
            raise RuntimeError("The governed OCR image digest is not configured.")
        return cls(docker_executable=executable, image_digest=digest)


@dataclass(frozen=True, slots=True)
class _CappedOutput:
    data: bytes
    exceeded: bool


def _read_capped(stream: BinaryIO, limit: int, result: list[_CappedOutput]) -> None:
    retained = bytearray()
    exceeded = False
    while chunk := stream.read(65_536):
        remaining = limit - len(retained)
        if remaining > 0:
            retained.extend(chunk[:remaining])
        if len(chunk) > remaining:
            exceeded = True
    result.append(_CappedOutput(bytes(retained), exceeded))


def _write_input(stream: BinaryIO, payload: bytes) -> None:
    try:
        stream.write(payload)
        stream.flush()
    except BrokenPipeError:
        pass
    finally:
        stream.close()


def _run_worker_bounded(
    command: tuple[str, ...],
    pgm_bytes: bytes,
    *,
    timeout: float,
) -> tuple[int, _CappedOutput, _CappedOutput]:
    process = subprocess.Popen(  # nosec B603 - fixed command built by caller
        command,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if process.stdin is None or process.stdout is None or process.stderr is None:
        process.kill()
        raise RuntimeError("The governed OCR worker pipes were unavailable.")

    stdout_result: list[_CappedOutput] = []
    stderr_result: list[_CappedOutput] = []
    threads = (
        threading.Thread(
            target=_write_input,
            args=(process.stdin, pgm_bytes),
            daemon=True,
        ),
        threading.Thread(
            target=_read_capped,
            args=(process.stdout, MAX_OCR_TSV_BYTES, stdout_result),
            daemon=True,
        ),
        threading.Thread(
            target=_read_capped,
            args=(process.stderr, MAX_OCR_DIAGNOSTIC_BYTES, stderr_result),
            daemon=True,
        ),
    )
    for thread in threads:
        thread.start()
    try:
        return_code = process.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        process.kill()
        with suppress(subprocess.TimeoutExpired):
            process.wait(timeout=2.0)
        raise
    finally:
        for thread in threads:
            thread.join(timeout=2.0)

    if not stdout_result or not stderr_result:
        raise RuntimeError("The governed OCR worker output was unavailable.")
    return return_code, stdout_result[0], stderr_result[0]


def docker_command(
    configuration: BrokerConfiguration, request_token: str
) -> tuple[str, ...]:
    """Return the fixed worker command; only a validated opaque token varies."""
    if not re.fullmatch(r"[a-f0-9]{32}", request_token):
        raise ValueError("Invalid broker request token.")
    return (
        str(configuration.docker_executable),
        "run",
        "--name",
        f"security-analyzer-ocr-{request_token}",
        "--rm",
        "--interactive",
        "--pull",
        "never",
        "--network",
        "none",
        "--read-only",
        "--cap-drop",
        "ALL",
        "--security-opt",
        "no-new-privileges=true",
        "--memory",
        "384m",
        "--cpus",
        "2",
        "--pids-limit",
        "32",
        "--user",
        "65532:65532",
        "--tmpfs",
        "/tmp:rw,noexec,nosuid,nodev,size=16m",  # nosec B108
        configuration.image_digest,
    )


def cleanup_command(
    configuration: BrokerConfiguration, request_token: str
) -> tuple[str, ...]:
    if not re.fullmatch(r"[a-f0-9]{32}", request_token):
        raise ValueError("Invalid broker request token.")
    return (
        str(configuration.docker_executable),
        "rm",
        "--force",
        f"security-analyzer-ocr-{request_token}",
    )


def run_broker(
    payload: bytes, configuration: BrokerConfiguration
) -> tuple[bytes, bytes]:
    request = decode_request(payload)
    command = docker_command(configuration, request.request_token)
    try:
        return_code, stdout, stderr = _run_worker_bounded(
            command,
            request.pgm_bytes,
            timeout=NORMAL_PROCESSING_DEADLINE_SECONDS,
        )
    except subprocess.TimeoutExpired as error:
        subprocess.run(  # nosec B603 - fixed cleanup command, output discarded
            cleanup_command(configuration, request.request_token),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
            timeout=2.0,
        )
        raise RuntimeError("The governed OCR worker exceeded its deadline.") from error
    if return_code != 0:
        raise RuntimeError("The governed OCR worker failed.")
    if stdout.exceeded:
        raise RuntimeError("The governed OCR output exceeded its boundary.")
    return stdout.data, stderr.data


def main() -> int:
    try:
        payload = sys.stdin.buffer.read(_BROKER_INPUT_LIMIT + 1)
        if len(payload) > _BROKER_INPUT_LIMIT:
            raise OcrExecutorProtocolError("OCR executor message exceeds its boundary.")
        stdout, diagnostic = run_broker(payload, BrokerConfiguration.from_environment())
    except (OcrExecutorProtocolError, RuntimeError, ValueError):
        sys.stderr.write("The governed OCR request could not be completed.\n")
        return 70
    sys.stdout.buffer.write(stdout)
    sys.stderr.buffer.write(diagnostic)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

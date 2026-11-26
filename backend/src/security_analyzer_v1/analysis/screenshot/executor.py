"""App-side client for the fixed, local, one-shot OCR broker."""

from __future__ import annotations

import asyncio
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol
from uuid import uuid4

from security_analyzer_v1.analysis.screenshot.executor_protocol import encode_request
from security_analyzer_v1.analysis.screenshot.limits import (
    HARD_CLEANUP_DEADLINE_SECONDS,
    MAX_OCR_DIAGNOSTIC_BYTES,
    MAX_OCR_TSV_BYTES,
)


class OcrExecutionError(RuntimeError):
    """Safe OCR execution failure without worker-controlled output."""


@dataclass(frozen=True, slots=True)
class OcrExecutionResult:
    tsv: bytes
    diagnostic_truncated: bool


class OcrExecutor(Protocol):
    async def recognize(self, pgm_bytes: bytes) -> OcrExecutionResult: ...


class LocalOcrBrokerClient:
    """Invoke only the packaged broker module over inherited stdin/stdout.

    The caller supplies no executable, image, command, mount, environment,
    network, or resource parameter. The child has no network listener.
    """

    def __init__(
        self,
        *,
        python_executable: Path | None = None,
        broker_executable: Path | None = None,
    ) -> None:
        self._python_executable = python_executable or Path(sys.executable)
        self._broker_executable = broker_executable

    async def recognize(self, pgm_bytes: bytes) -> OcrExecutionResult:
        request = encode_request(pgm_bytes, uuid4().hex)
        command = (
            (str(self._broker_executable),)
            if self._broker_executable is not None
            else (
                str(self._python_executable),
                "-I",
                "-m",
                "security_analyzer_v1.analysis.screenshot.ocr_broker",
            )
        )
        process = await asyncio.create_subprocess_exec(
            *command,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        try:
            stdout, stderr = await asyncio.wait_for(
                process.communicate(request),
                timeout=HARD_CLEANUP_DEADLINE_SECONDS,
            )
        except TimeoutError as error:
            process.kill()
            await process.wait()
            raise OcrExecutionError("The OCR worker exceeded its deadline.") from error
        if len(stdout) > MAX_OCR_TSV_BYTES:
            raise OcrExecutionError("The OCR worker response exceeded its boundary.")
        diagnostic_truncated = len(stderr) > MAX_OCR_DIAGNOSTIC_BYTES
        if process.returncode != 0:
            raise OcrExecutionError("The OCR worker could not analyze this image.")
        return OcrExecutionResult(
            tsv=stdout,
            diagnostic_truncated=diagnostic_truncated,
        )

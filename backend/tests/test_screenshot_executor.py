"""App-side OCR broker client failure and cleanup behavior."""

import asyncio
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest

from security_analyzer_v1.analysis.screenshot.executor import (
    LocalOcrBrokerClient,
    OcrExecutionError,
    OcrExecutionResult,
)
from security_analyzer_v1.analysis.screenshot.limits import (
    MAX_OCR_DIAGNOSTIC_BYTES,
    MAX_OCR_TSV_BYTES,
)


class _Process:
    def __init__(self, *, stdout: bytes = b"tsv", stderr: bytes = b"", code: int = 0):
        self.stdout = stdout
        self.stderr = stderr
        self.returncode = code
        self.killed = False
        self.waited = False
        self.request = b""

    async def communicate(self, request: bytes) -> tuple[bytes, bytes]:
        self.request = request
        return self.stdout, self.stderr

    def kill(self) -> None:
        self.killed = True

    async def wait(self) -> int:
        self.waited = True
        return self.returncode


def _recognize(process: _Process) -> tuple[OcrExecutionResult, AsyncMock]:
    create = AsyncMock(return_value=process)

    async def run() -> tuple[OcrExecutionResult, AsyncMock]:
        with patch(
            "security_analyzer_v1.analysis.screenshot.executor."
            "asyncio.create_subprocess_exec",
            create,
        ):
            result = await LocalOcrBrokerClient(
                python_executable=Path("C:/Python/python.exe")
            ).recognize(b"P5\n1 1\n255\n\xff")
        return result, create

    return asyncio.run(run())


def test_client_invokes_only_the_isolated_fixed_broker_module() -> None:
    process = _Process(stderr=b"d" * (MAX_OCR_DIAGNOSTIC_BYTES + 1))

    result, create = _recognize(process)

    assert result.tsv == b"tsv"
    assert result.diagnostic_truncated is True
    assert process.request.endswith(b"P5\n1 1\n255\n\xff")
    assert create.call_args.args[:4] == (
        "C:\\Python\\python.exe",
        "-I",
        "-m",
        "security_analyzer_v1.analysis.screenshot.ocr_broker",
    )
    assert "--volume" not in create.call_args.args


@pytest.mark.parametrize(
    ("process", "message"),
    [
        (_Process(stdout=b"x" * (MAX_OCR_TSV_BYTES + 1)), "exceeded"),
        (_Process(code=70, stderr=b"private worker output"), "could not analyze"),
    ],
)
def test_client_rejects_oversized_or_failed_broker_output(
    process: _Process, message: str
) -> None:
    with pytest.raises(OcrExecutionError, match=message) as raised:
        _recognize(process)
    assert "private" not in str(raised.value)


def test_client_timeout_kills_and_waits_for_broker() -> None:
    process = _Process()
    create = AsyncMock(return_value=process)

    async def timeout(*_args: object, **_kwargs: object) -> tuple[bytes, bytes]:
        close = getattr(_args[0], "close", None)
        if close is not None:
            close()
        raise TimeoutError

    async def run() -> None:
        with (
            patch(
                "security_analyzer_v1.analysis.screenshot.executor."
                "asyncio.create_subprocess_exec",
                create,
            ),
            patch(
                "security_analyzer_v1.analysis.screenshot.executor.asyncio.wait_for",
                timeout,
            ),
            pytest.raises(OcrExecutionError, match="deadline"),
        ):
            await LocalOcrBrokerClient().recognize(b"P5\n1 1\n255\n\xff")

    asyncio.run(run())
    assert process.killed is True
    assert process.waited is True

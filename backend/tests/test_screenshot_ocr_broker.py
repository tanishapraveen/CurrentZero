"""Fixed-configuration and cleanup tests for the local OCR broker."""

import io
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest

from security_analyzer_v1.analysis.screenshot.executor_protocol import encode_request
from security_analyzer_v1.analysis.screenshot.limits import MAX_OCR_TSV_BYTES
from security_analyzer_v1.analysis.screenshot.ocr_broker import (
    BrokerConfiguration,
    _CappedOutput,
    _read_capped,
    _run_worker_bounded,
    cleanup_command,
    docker_command,
    main,
    run_broker,
)

IMAGE = "sha256:" + "a" * 64


def _configuration() -> BrokerConfiguration:
    return BrokerConfiguration(
        docker_executable=Path(
            "C:/Program Files/Docker/Docker/resources/bin/docker.exe"
        ),
        image_digest=IMAGE,
    )


def _pgm() -> bytes:
    return b"P5\n1 1\n255\n\xff"


def test_worker_command_is_fixed_and_contains_no_mount_or_environment() -> None:
    command = docker_command(_configuration(), "b" * 32)

    assert command[0].endswith("docker.exe")
    assert command[-1] == IMAGE
    assert command.count(IMAGE) == 1
    assert "--network" in command and command[command.index("--network") + 1] == "none"
    assert "--read-only" in command
    assert command[command.index("--cap-drop") + 1] == "ALL"
    assert command[command.index("--memory") + 1] == "384m"
    assert command[command.index("--cpus") + 1] == "2"
    assert command[command.index("--pids-limit") + 1] == "32"
    assert "--volume" not in command
    assert "--mount" not in command
    assert "--env" not in command
    assert "--entrypoint" not in command


def test_worker_command_rejects_container_name_injection() -> None:
    with pytest.raises(ValueError, match="token"):
        docker_command(_configuration(), "bad --volume C:/host:/host")
    with pytest.raises(ValueError, match="token"):
        cleanup_command(_configuration(), "../other-container")


def test_broker_forwards_only_pgm_and_returns_bounded_worker_output() -> None:
    with patch(
        "security_analyzer_v1.analysis.screenshot.ocr_broker._run_worker_bounded",
        return_value=(
            0,
            _CappedOutput(b"tsv", False),
            _CappedOutput(b"diagnostic", False),
        ),
    ) as run:
        stdout, stderr = run_broker(encode_request(_pgm(), "c" * 32), _configuration())

    assert stdout == b"tsv"
    assert stderr == b"diagnostic"
    assert run.call_args.args[1] == _pgm()
    command = run.call_args.args[0]
    assert command[-1] == IMAGE


def test_broker_timeout_runs_only_fixed_container_cleanup() -> None:
    timeout = subprocess.TimeoutExpired(cmd=("docker",), timeout=8)
    cleanup = subprocess.CompletedProcess(args=(), returncode=0)
    cleanup_run = Mock(return_value=cleanup)
    with (
        patch(
            "security_analyzer_v1.analysis.screenshot.ocr_broker._run_worker_bounded",
            side_effect=timeout,
        ),
        patch(
            "security_analyzer_v1.analysis.screenshot.ocr_broker.subprocess.run",
            cleanup_run,
        ),
        pytest.raises(RuntimeError, match="deadline"),
    ):
        run_broker(encode_request(_pgm(), "d" * 32), _configuration())

    cleanup_args = cleanup_run.call_args.args[0]
    assert cleanup_args == cleanup_command(_configuration(), "d" * 32)
    assert "--force" in cleanup_args


def test_broker_does_not_expose_worker_diagnostic_on_failure() -> None:
    with (
        patch(
            "security_analyzer_v1.analysis.screenshot.ocr_broker._run_worker_bounded",
            return_value=(
                70,
                _CappedOutput(b"", False),
                _CappedOutput(b"attacker-controlled diagnostic", False),
            ),
        ),
        pytest.raises(RuntimeError, match="worker failed") as raised,
    ):
        run_broker(encode_request(_pgm(), "e" * 32), _configuration())
    assert "attacker" not in str(raised.value)


def test_worker_stdout_reader_retains_only_the_approved_cap() -> None:
    result: list[_CappedOutput] = []

    _read_capped(io.BytesIO(b"x" * (MAX_OCR_TSV_BYTES + 17)), MAX_OCR_TSV_BYTES, result)

    assert result == [_CappedOutput(b"x" * MAX_OCR_TSV_BYTES, True)]


def test_broker_rejects_a_worker_stream_that_crossed_the_cap() -> None:
    with (
        patch(
            "security_analyzer_v1.analysis.screenshot.ocr_broker._run_worker_bounded",
            return_value=(
                0,
                _CappedOutput(b"bounded prefix", True),
                _CappedOutput(b"", False),
            ),
        ),
        pytest.raises(RuntimeError, match="output exceeded"),
    ):
        run_broker(encode_request(_pgm(), "f" * 32), _configuration())


def test_bounded_worker_runner_streams_input_output_and_exit_code() -> None:
    command = (
        sys.executable,
        "-c",
        "import sys; data=sys.stdin.buffer.read(); "
        "sys.stdout.buffer.write(data); sys.stderr.buffer.write(b'diagnostic')",
    )

    code, stdout, stderr = _run_worker_bounded(command, _pgm(), timeout=3)

    assert code == 0
    assert stdout == _CappedOutput(_pgm(), False)
    assert stderr == _CappedOutput(b"diagnostic", False)


def test_bounded_worker_runner_kills_a_timed_out_process() -> None:
    command = (sys.executable, "-c", "import time; time.sleep(5)")

    with pytest.raises(subprocess.TimeoutExpired):
        _run_worker_bounded(command, _pgm(), timeout=0.05)


def test_broker_configuration_requires_absolute_executable_and_digest(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    executable = tmp_path / "docker.exe"
    executable.write_bytes(b"fixture")
    monkeypatch.setenv("SCREENSHOT_OCR_DOCKER_EXECUTABLE", str(executable))
    monkeypatch.setenv("SCREENSHOT_OCR_IMAGE_DIGEST", IMAGE)

    configured = BrokerConfiguration.from_environment()

    assert configured == BrokerConfiguration(executable, IMAGE)
    monkeypatch.setenv("SCREENSHOT_OCR_IMAGE_DIGEST", "latest")
    with pytest.raises(RuntimeError, match="digest"):
        BrokerConfiguration.from_environment()
    monkeypatch.setenv("SCREENSHOT_OCR_DOCKER_EXECUTABLE", "docker")
    with pytest.raises(RuntimeError, match="executor"):
        BrokerConfiguration.from_environment()


class _CombinedStream:
    def __init__(self, initial: bytes = b"") -> None:
        self.buffer = io.BytesIO(initial)
        self.text = ""

    def write(self, value: str) -> None:
        self.text += value


def test_broker_main_writes_only_bounded_results(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    stdin = _CombinedStream(encode_request(_pgm(), "1" * 32))
    stdout = _CombinedStream()
    stderr = _CombinedStream()
    fake_sys = SimpleNamespace(stdin=stdin, stdout=stdout, stderr=stderr)
    monkeypatch.setattr(
        "security_analyzer_v1.analysis.screenshot.ocr_broker.sys", fake_sys
    )
    monkeypatch.setattr(
        "security_analyzer_v1.analysis.screenshot.ocr_broker."
        "BrokerConfiguration.from_environment",
        lambda: _configuration(),
    )
    monkeypatch.setattr(
        "security_analyzer_v1.analysis.screenshot.ocr_broker.run_broker",
        lambda _payload, _configuration: (b"tsv", b"diagnostic"),
    )

    assert main() == 0
    assert stdout.buffer.getvalue() == b"tsv"
    assert stderr.buffer.getvalue() == b"diagnostic"


def test_broker_main_reports_only_a_generic_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    stdin = _CombinedStream(b"malformed")
    stdout = _CombinedStream()
    stderr = _CombinedStream()
    monkeypatch.setattr(
        "security_analyzer_v1.analysis.screenshot.ocr_broker.sys",
        SimpleNamespace(stdin=stdin, stdout=stdout, stderr=stderr),
    )

    assert main() == 70
    assert "could not be completed" in stderr.text
    assert stdout.buffer.getvalue() == b""

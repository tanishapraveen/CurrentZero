from __future__ import annotations

import subprocess
from pathlib import Path
from unittest.mock import call, patch

import pytest

from spikes.sprint_4a_ocr.ocr_spike import EvaluationCase
from spikes.sprint_4a_tesseract_d3.container_regression import (
    ContainerTimeout,
    _parse_maximum_resident_kib,
    fixed_container_command,
    run_container_ocr,
)


def test_fixed_command_enforces_isolation_and_fixed_ocr_arguments() -> None:
    command = fixed_container_command(Path("docker"), "image@sha256:abc", "case")

    assert command[:5] == ("docker", "run", "--rm", "--name", "case")
    assert ("--network", "none") == command[5:7]
    assert "--read-only" in command
    assert command[command.index("--security-opt") + 1] == "no-new-privileges"
    assert command[command.index("--cap-drop") + 1] == "ALL"
    assert command[-11:] == (
        "stdin",
        "stdout",
        "--tessdata-dir",
        "/usr/local/share/tessdata",
        "-l",
        "eng",
        "--oem",
        "1",
        "--psm",
        "3",
        "tsv",
    )


def test_memory_parser_accepts_time_v_output() -> None:
    assert (
        _parse_maximum_resident_kib(b"Maximum resident set size (kbytes): 31415\n")
        == 31415
    )
    assert _parse_maximum_resident_kib(b"ordinary diagnostic") is None


def test_timeout_force_removes_and_verifies_container_absence() -> None:
    case = EvaluationCase("timeout", b"not-used", "safe text")
    timeout = subprocess.TimeoutExpired(("docker", "run"), 0.001)
    removed = subprocess.CompletedProcess(("docker", "rm"), 0, b"", b"")
    absent = subprocess.CompletedProcess(
        ("docker", "container", "inspect"), 1, b"", b"not found"
    )

    with (
        patch(
            "spikes.sprint_4a_tesseract_d3.container_regression.validate_image_bytes"
        ),
        patch("spikes.sprint_4a_tesseract_d3.container_regression.uuid.uuid4") as uuid4,
        patch(
            "spikes.sprint_4a_tesseract_d3.container_regression.subprocess.run",
            side_effect=[timeout, removed, absent],
        ) as run,
        pytest.raises(ContainerTimeout) as raised,
    ):
        uuid4.return_value.hex = "fixed"
        run_container_ocr(case, docker=Path("docker"), image="image", timeout=0.001)

    assert raised.value.container_absent is True
    assert run.call_args_list[1] == call(
        ("docker", "rm", "--force", "qg-d3-fixed"),
        check=False,
        capture_output=True,
        timeout=2.0,
    )

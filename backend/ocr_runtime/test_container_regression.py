from __future__ import annotations

import subprocess
from pathlib import Path
from unittest.mock import call, patch

import pytest
from backend.ocr_runtime.container_regression import (
    ContainerTimeout,
    _maximum_resident_kib,
    canonical_pgm,
    fixed_container_command,
    run_boundary_probes,
    run_container_ocr,
)
from PIL import Image
from spikes.sprint_4a_ocr.ocr_spike import EvaluationCase


def test_canonical_pgm_is_deterministic_and_pixel_bounded() -> None:
    image = Image.new("RGB", (3_000, 2_000), "white")
    from io import BytesIO

    encoded = BytesIO()
    image.save(encoded, format="PNG")

    first = canonical_pgm(encoded.getvalue())
    second = canonical_pgm(encoded.getvalue())

    assert first == second
    header, width_height, depth, payload = first.split(b"\n", 3)
    width, height = (int(value) for value in width_height.split())
    assert header == b"P5"
    assert depth == b"255"
    assert width * height <= 4_000_000
    assert len(payload) == width * height


def test_fixed_command_applies_isolation_without_ocr_arguments() -> None:
    command = fixed_container_command(Path("docker"), "image@sha256:abc", "case")

    assert command[:5] == ("docker", "run", "--rm", "--name", "case")
    assert command[command.index("--network") + 1] == "none"
    assert "--read-only" in command
    assert command[command.index("--security-opt") + 1] == "no-new-privileges"
    assert command[command.index("--cap-drop") + 1] == "ALL"
    assert command[-2:] == ("-i", "image@sha256:abc")


def test_probe_memory_parser_is_optional() -> None:
    assert (
        _maximum_resident_kib(b"Maximum resident set size (kbytes): 31415\n") == 31415
    )
    assert _maximum_resident_kib(b"ordinary OCR diagnostic") is None


def test_timeout_force_removes_and_verifies_container_absence() -> None:
    case = EvaluationCase("timeout", b"not-used", "safe text")
    timeout = subprocess.TimeoutExpired(("docker", "run"), 0.001)
    removed = subprocess.CompletedProcess(("docker", "rm"), 0, b"", b"")
    absent = subprocess.CompletedProcess(
        ("docker", "container", "inspect"), 1, b"", b"not found"
    )

    with (
        patch(
            "backend.ocr_runtime.container_regression.canonical_pgm",
            return_value=b"P5\n1 1\n255\n\x00",
        ),
        patch("backend.ocr_runtime.container_regression.uuid.uuid4") as uuid4,
        patch(
            "backend.ocr_runtime.container_regression.subprocess.run",
            side_effect=[timeout, removed, absent],
        ) as run,
        pytest.raises(ContainerTimeout) as raised,
    ):
        uuid4.return_value.hex = "fixed"
        run_container_ocr(case, docker=Path("docker"), image="image", timeout=0.001)

    assert raised.value.container_absent is True
    assert run.call_args_list[1] == call(
        ("docker", "rm", "--force", "qg-4a-fixed"),
        check=False,
        capture_output=True,
        timeout=2.0,
    )


def test_boundary_probes_require_worker_owned_rejection() -> None:
    rejected = subprocess.CompletedProcess(
        ("docker", "run"), 64, b"", b"bounded rejection\n"
    )
    with patch(
        "backend.ocr_runtime.container_regression.subprocess.run",
        return_value=rejected,
    ) as run:
        result = run_boundary_probes(Path("docker"), "image")

    assert result["all_rejected"] is True
    assert len(result["probes"]) == 4
    assert run.call_count == 4
    assert all(item["stderr"] == "bounded rejection" for item in result["probes"])

"""End-to-end synthetic pipeline and reproducibility tests."""

import json
import shutil
import socket
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

import pytest

from security_analyzer_v1_ml.evaluation import SYNTHETIC_DISCLAIMER_REQUIRED
from security_analyzer_v1_ml.pipeline import PipelineRunError, run_pipeline
from security_analyzer_v1_ml.pipeline import main as pipeline_main

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = REPOSITORY_ROOT / "ml" / "configs" / "synthetic_pipeline.toml"


@contextmanager
def clean_run_directory(name: str) -> Iterator[Path]:
    path = REPOSITORY_ROOT / "ml" / "runs" / name
    try:
        yield path
    finally:
        if path.exists():
            shutil.rmtree(path)


def test_pipeline_requires_explicit_final_test_use(tmp_path: Path) -> None:
    with clean_run_directory(tmp_path.name) as output_root:
        with pytest.raises(PipelineRunError, match="explicit"):
            run_pipeline(
                repository_root=REPOSITORY_ROOT,
                config_path=CONFIG_PATH,
                output_root=output_root,
                allow_final_test=False,
            )
        assert not output_root.exists()


def test_two_clean_pipeline_runs_are_reproducible_and_offline(
    tmp_path: Path,
) -> None:
    with (
        clean_run_directory(f"{tmp_path.name}-first") as first_root,
        clean_run_directory(f"{tmp_path.name}-second") as second_root,
    ):
        with (
            patch.object(socket, "create_connection", side_effect=AssertionError),
            patch.object(socket, "getaddrinfo", side_effect=AssertionError),
        ):
            first = run_pipeline(
                repository_root=REPOSITORY_ROOT,
                config_path=CONFIG_PATH,
                output_root=first_root,
                allow_final_test=True,
            )
            second = run_pipeline(
                repository_root=REPOSITORY_ROOT,
                config_path=CONFIG_PATH,
                output_root=second_root,
                allow_final_test=True,
            )

        assert first.manifest_sha256 == second.manifest_sha256
        assert first.reproducibility_manifest_sha256 == (
            second.reproducibility_manifest_sha256
        )
        assert first.split_digest == second.split_digest
        for relative in (
            "artifact/manifest.json",
            "artifact/model.json",
            "artifact/calibration.json",
            "artifact/evaluation.json",
            "scientific/environment.json",
            "scientific/split-manifest.json",
            "scientific/selection.json",
            "scientific/evaluation-report.json",
            "scientific/reproducibility-manifest.json",
        ):
            assert (first_root / relative).read_bytes() == (
                second_root / relative
            ).read_bytes()

        report = json.loads(
            (first_root / "scientific" / "evaluation-report.json").read_text(
                encoding="ascii"
            )
        )
        manifest = json.loads(
            (first_root / "artifact" / "manifest.json").read_text(encoding="ascii")
        )
        reproducibility = json.loads(
            (first_root / "scientific" / "reproducibility-manifest.json").read_text(
                encoding="ascii"
            )
        )
        assert report["disclaimer"] == SYNTHETIC_DISCLAIMER_REQUIRED
        assert manifest["approval_state"] == "research_only"
        assert reproducibility["operational_outputs_excluded"] == [
            "operational/final-test-state.json"
        ]
        assert (first_root / "operational" / "final-test-state.json").exists()


def test_pipeline_requires_new_output_inside_repository(tmp_path: Path) -> None:
    with clean_run_directory(f"{tmp_path.name}-existing") as existing:
        existing.mkdir(parents=True)
        with pytest.raises(PipelineRunError, match="new, clean"):
            run_pipeline(
                repository_root=REPOSITORY_ROOT,
                config_path=CONFIG_PATH,
                output_root=existing,
                allow_final_test=True,
            )
    (tmp_path / "isolated-repository").mkdir()
    with pytest.raises(PipelineRunError, match="inside the repository"):
        run_pipeline(
            repository_root=tmp_path / "isolated-repository",
            config_path=CONFIG_PATH,
            output_root=tmp_path / "outside",
            allow_final_test=True,
        )


def test_pipeline_cli_has_no_production_approval_switch() -> None:
    source = (
        REPOSITORY_ROOT / "ml" / "src" / "security_analyzer_v1_ml" / "pipeline.py"
    ).read_text(encoding="utf-8")

    assert "--approve" not in source
    assert "approved_for_production" not in source


def test_pipeline_cli_runs_only_with_explicit_synthetic_test_permission(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    with clean_run_directory(f"{tmp_path.name}-cli") as output_root:
        arguments = [
            "security-analyzer-research-pipeline",
            "--repository-root",
            str(REPOSITORY_ROOT),
            "--config",
            str(CONFIG_PATH),
            "--output",
            str(output_root),
            "--allow-final-test",
        ]
        with (
            patch.object(sys, "argv", arguments),
            patch.object(socket, "create_connection", side_effect=AssertionError),
            patch.object(socket, "getaddrinfo", side_effect=AssertionError),
        ):
            pipeline_main()

        output = capsys.readouterr().out
        assert output.startswith("research_only manifest_sha256=")
        assert (output_root / "artifact" / "manifest.json").exists()

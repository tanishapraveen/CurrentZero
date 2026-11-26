from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPOSITORY_ROOT = ROOT.parents[1]


def test_provenance_freezes_authoritative_inputs() -> None:
    provenance = json.loads((ROOT / "provenance.json").read_text(encoding="utf-8"))

    assert provenance["tesseract"] == {
        "version": "5.5.3",
        "commit": "db0ec62f81b0737fbbe184d8fea40af5738f8eef",
        "archive_sha256": (
            "9218e62793116d42a9f6d14cd9348518b27f382096eea3d0f2d1a24616bb5884"
        ),
        "license": "Apache-2.0",
    }
    assert provenance["trained_data"]["revision"] == (
        "87416418657359cb625c412a48b6e1d6d41c29bd"
    )
    assert provenance["trained_data"]["sha256"] == (
        "7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2"
    )


def test_build_recipe_text_is_canonical_lf_on_windows_checkouts() -> None:
    attributes = (REPOSITORY_ROOT / ".gitattributes").read_text(encoding="utf-8")

    assert "/spikes/sprint_4a_tesseract_d3/** text eol=lf" in attributes


def test_runtime_is_scratch_nonroot_and_has_no_download_step() -> None:
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    runtime = dockerfile.split("FROM scratch AS runtime", maxsplit=1)[1]

    assert dockerfile.startswith(
        "# syntax=docker/dockerfile:1.7@sha256:"
        "a57df69d0ea827fb7266491f2813635de6f17269be881f696fbfdf2d83dda33e"
    )
    assert "USER 65532:65532" in runtime
    assert 'ENTRYPOINT ["/usr/local/bin/tesseract"]' in runtime
    assert "apt-get" not in runtime
    assert "curl " not in runtime
    assert "wget " not in runtime
    assert "http://" not in runtime
    assert "https://" not in runtime


def test_build_disables_unneeded_network_capable_features() -> None:
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")

    assert "-DDISABLE_ARCHIVE=ON" in dockerfile
    assert "-DDISABLE_CURL=ON" in dockerfile
    assert "-DBUILD_TRAINING_TOOLS=OFF" in dockerfile
    assert "-DENABLE_NATIVE=OFF" in dockerfile
    assert "-DOPENMP_BUILD=OFF" in dockerfile


def test_debian_sources_use_only_frozen_snapshot() -> None:
    sources = (ROOT / "debian.sources").read_text(encoding="utf-8")

    assert sources.count("20260803T000000Z") == 2
    assert "deb.debian.org" not in sources
    assert "Check-Valid-Until: no" in sources

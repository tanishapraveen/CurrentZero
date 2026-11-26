from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPOSITORY_ROOT = ROOT.parents[1]


def test_provenance_freezes_approved_inputs_and_pgm_boundary() -> None:
    provenance = json.loads((ROOT / "provenance.json").read_text(encoding="utf-8"))

    assert provenance["tesseract"]["commit"] == (
        "db0ec62f81b0737fbbe184d8fea40af5738f8eef"
    )
    assert provenance["trained_data"]["sha256"] == (
        "7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2"
    )
    assert provenance["worker_input"] == {
        "format": "binary-pgm-p5",
        "maximum_axis": 8192,
        "maximum_pixels": 4_000_000,
        "maximum_bytes": 4_000_128,
    }
    assert not any(
        value
        for name, value in provenance["build_policy"].items()
        if name.startswith("worker_side_")
    )


def test_runtime_is_scratch_nonroot_and_fixed_entrypoint() -> None:
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    runtime = dockerfile.split("FROM scratch AS runtime", maxsplit=1)[1]

    assert "USER 65532:65532" in runtime
    assert 'ENTRYPOINT ["/usr/local/libexec/ocr-entrypoint"]' in runtime
    assert "apt-get" not in runtime
    assert "curl " not in runtime
    assert "wget " not in runtime
    assert "http://" not in runtime
    assert "https://" not in runtime
    assert (
        'org.opencontainers.image.licenses="LicenseRef-See-Packaged-Notices"' in runtime
    )


def test_worker_build_disables_all_external_image_codecs() -> None:
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")

    for option in (
        "ENABLE_ZLIB",
        "ENABLE_PNG",
        "ENABLE_GIF",
        "ENABLE_JPEG",
        "ENABLE_TIFF",
        "ENABLE_WEBP",
        "ENABLE_OPENJPEG",
    ):
        assert f"-D{option}=OFF" in dockerfile
    assert "-DDISABLE_ARCHIVE=ON" in dockerfile
    assert "-DDISABLE_CURL=ON" in dockerfile


def test_entrypoint_accepts_no_runtime_parameters() -> None:
    source = (ROOT / "ocr_entrypoint.c").read_text(encoding="utf-8")

    assert "argc != 1" in source
    assert "OCR worker accepts no arguments." in source
    assert '"/usr/local/libexec/tesseract-engine"' in source
    assert '"--tessdata-dir"' in source
    assert '"eng"' in source


def test_runtime_copies_only_the_fixed_tsv_configuration() -> None:
    assembler = (ROOT / "assemble_runtime.sh").read_text(encoding="utf-8")

    assert 'install -m 0644 "$tessdata/configs/tsv"' in assembler
    assert 'cp -R "$tessdata/."' not in assembler


def test_build_files_are_forced_to_lf() -> None:
    attributes = (REPOSITORY_ROOT / ".gitattributes").read_text(encoding="utf-8")

    assert "/backend/ocr_runtime/** text eol=lf" in attributes


def test_license_inventory_distinguishes_engineering_and_human_review() -> None:
    inventory = json.loads(
        (ROOT / "license_inventory.json").read_text(encoding="utf-8")
    )

    assert inventory["engineering_status"] == "ENGINEERING_LICENSE_INVENTORY_PASS"
    assert inventory["redistribution_status"] == "HUMAN_LICENSE_REVIEW_REQUIRED"
    assert inventory["public_distribution_allowed"] is False
    assert {item["component"] for item in inventory["components"]} == {
        "ocr-entrypoint",
        "tesseract",
        "tessdata-fast-eng",
        "leptonica",
        "libc6",
        "libgcc-s1",
        "libstdc++6",
    }


def test_expected_runtime_sbom_excludes_d3_codec_dependencies() -> None:
    sbom = (ROOT / "expected_runtime_sbom.tsv").read_text(encoding="utf-8")

    assert sbom.splitlines()[0] == ("component\tversion\tpath\tsha256\tlicense\tsource")
    assert len(sbom.splitlines()) == 11
    for removed in (
        "giflib",
        "jbigkit",
        "libjpeg-turbo",
        "libpng",
        "libwebp",
        "openjpeg",
        "tiff",
        "zlib",
    ):
        assert removed not in sbom

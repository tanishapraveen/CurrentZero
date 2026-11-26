"""The handoff is safe, sourced and honest; these are not player benchmarks."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

import pytest
from scripts.validate_history_pilot import (
    PILOT_ROOT,
    PilotValidationError,
    asset_path,
    validate,
    validate_svg,
)


@pytest.fixture
def package(tmp_path: Path) -> Path:
    target = tmp_path / "pilot"
    shutil.copytree(PILOT_ROOT, target)
    return target


def manifest_change(package: Path, field: str, value: Any) -> None:
    path = package / "pilot.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    owner = manifest
    parts = field.split(".")
    for part in parts[:-1]:
        owner = owner[int(part)] if isinstance(owner, list) else owner[part]
    owner[parts[-1]] = value
    path.write_text(json.dumps(manifest), encoding="utf-8")


def test_real_package_is_sourced_static_and_has_no_export_claim() -> None:
    report = validate()
    assert report["shots"] == 6
    assert report["duration_ms"] == 24_000
    assert report["claims"] == 15
    assert report["sources"] == 3
    assert report["svg_count"] == 13
    assert 0 < report["svg_bytes"] < 250_000
    assert report["real_animation_exports"] == 0
    assert report["web_playback"] == report["android_playback"] == "not_measured"


@pytest.mark.parametrize(
    "field,value",
    [
        ("governance.allow_hypotheticals", True),
        ("governance.allow_choices", True),
        ("governance.allow_quiz", True),
        ("governance.allow_external_ai", True),
        ("governance.allow_user_data", True),
        ("governance.full_incident_implemented", True),
        ("audio", True),
        ("exports.lottie", "pretend.json"),
        ("validation.flutter_playback", "passed"),
        ("scenes.1.start_ms", 3600),
        ("scenes.0.end_ms", 0),
        ("duration_ms", 30001),
        ("scenes.0.claim_ids", ["unknown"]),
        ("scenes.0.claim_ids", ["H12"]),
        ("scenes.0.claim_ids", []),
        ("scenes.0.historical_clock", True),
        ("scenes.0.location_semantics", "first_infection_in_this_city"),
        ("assets.0.runtime_bundled", True),
        ("scenes.0.caption", ""),
    ],
)
def test_scope_evidence_and_timing_fail_closed(
    package: Path,
    field: str,
    value: Any,
) -> None:
    manifest_change(package, field, value)
    with pytest.raises(PilotValidationError):
        validate(package)


@pytest.mark.parametrize(
    "path",
    [
        "../outside.svg",
        "/tmp/asset.svg",
        "https://x.test/a.svg",
        "x\\y.svg",
        "missing.svg",
    ],
)
def test_nonlocal_missing_and_escaped_assets_are_rejected(
    package: Path, path: str
) -> None:
    with pytest.raises(PilotValidationError):
        asset_path(package, path)


@pytest.mark.parametrize(
    "payload",
    [
        "<script>alert(1)</script>",
        '<path onclick="alert(1)"/>',
        '<image href="https://example.com/image.png"/>',
        '<path fill="url(https://example.com/paint)"/>',
        '<path fill="url(#missing)"/>',
        '<g id="duplicate"/><g id="duplicate"/>',
        "<foreignObject/>",
        '<animate attributeName="x"/>',
    ],
)
def test_svg_has_no_execution_network_motion_or_broken_layers(payload: str) -> None:
    with pytest.raises(PilotValidationError):
        validate_svg(
            '<svg xmlns="http://www.w3.org/2000/svg"><desc>Inert</desc>'
            + payload
            + "</svg>"
        )


def test_xml_entities_are_rejected_before_parsing() -> None:
    with pytest.raises(PilotValidationError, match="entities"):
        validate_svg('<!DOCTYPE svg [<!ENTITY x SYSTEM "file:///x">]><svg/>')


def test_review_caption_drift_is_detected(package: Path) -> None:
    manifest_change(package, "scenes.0.caption", "A changed caption.")
    with pytest.raises(PilotValidationError, match="drifted"):
        validate(package)

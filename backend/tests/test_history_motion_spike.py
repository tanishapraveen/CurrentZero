"""Contract and safety regressions for the isolated rendered-media proof."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "frontend/assets/history_lab/spike"
SOURCE = ROOT / "shared/content/history_lab/iloveyou_2000"


def test_runtime_media_is_bounded_and_integrity_checked() -> None:
    manifest = json.loads((ASSETS / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["schema_version"] == "history-motion-spike-1.0.0"
    assert manifest["status"] == "owner_review_pending"
    assert manifest["duration_ms"] == 24_000
    assert (manifest["width"], manifest["height"], manifest["fps"]) == (1920, 1080, 30)
    assert manifest["audio"] is False
    assert manifest["full_incident"] is False
    assert manifest["geography_is_infection_data"] is False
    assert manifest["media_metadata"]["codec"] == "h264"
    assert manifest["media_metadata"]["audioCodec"] is None
    assert len(manifest["sha256"]) == 7
    for name, digest in manifest["sha256"].items():
        assert Path(name).name == name
        artifact = ASSETS / name
        assert not artifact.is_symlink()
        assert hashlib.sha256(artifact.read_bytes()).hexdigest() == digest
    assert sum(item.stat().st_size for item in ASSETS.iterdir()) < 10 * 1024**2


@pytest.mark.parametrize("index", range(6))
def test_captions_retain_source_ledger_bindings(index: int) -> None:
    manifest = json.loads((ASSETS / "manifest.json").read_text(encoding="utf-8"))
    pilot = json.loads((SOURCE / "pilot.json").read_text(encoding="utf-8"))
    cue = manifest["cues"][index]
    original = pilot["scenes"][index]
    for key in ("start_ms", "end_ms", "claim_ids"):
        assert cue[key] == original[key]
    assert manifest["content_revision"] == "engaging-copy-map-burst-r2"
    captions = (
        "You've got mail.",
        "The trouble was in the email's file.",
        "More copies. More inboxes.",
        "The emails kept coming.",
        "How did one email get so far?",
        "Let's look inside.",
    )
    assert cue["caption"] == captions[index]
    assert len((cue["caption"] + " " + cue["on_screen_line"]).split()) <= 20
    if index == 1:
        assert "Opening and running" in cue["description"]
        assert "receiving the email was not enough" in cue["description"]
    if index == 3:
        assert "not exact places, numbers or the order" in cue["description"]


def test_source_assets_and_jitter_handoff_remain_separate() -> None:
    manifest = json.loads((ASSETS / "manifest.json").read_text(encoding="utf-8"))
    for name, digest in manifest["source_sha256"].items():
        assert Path(name).name == name
        assert (
            hashlib.sha256((SOURCE / "source/svg" / name).read_bytes()).hexdigest()
            == digest
        )
    pilot = json.loads((SOURCE / "pilot.json").read_text(encoding="utf-8"))
    assert all(value is None for value in pilot["exports"].values())
    assert (ROOT / "docs/history_lab/JITTER_HANDOFF.md").is_file()
    entry = (ROOT / "frontend/lib/history_motion_preview.dart").read_text(
        encoding="utf-8"
    )
    assert "api_client" not in entry
    assert "HistoryMotionPreviewApp" in entry


def test_local_fonts_have_licenses_and_pinned_integrity() -> None:
    fonts = ASSETS.parent / "fonts"
    provenance = json.loads((fonts / "provenance.json").read_text(encoding="utf-8"))
    assert provenance["modified"] is False
    assert len(provenance["sha256"]) == 6
    for name, digest in provenance["sha256"].items():
        assert Path(name).name == name
        assert hashlib.sha256((fonts / name).read_bytes()).hexdigest() == digest
    assert "Apache License" in (fonts / "roboto_license.txt").read_text()
    assert "SIL OPEN FONT LICENSE" in (fonts / "noto_symbols_license.txt").read_text()
    entry = (ROOT / "frontend/lib/history_motion_preview.dart").read_text(
        encoding="utf-8"
    )
    assert "fontFamilyFallback: const ['HistorySymbols']" in entry

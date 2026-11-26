"""Artwork integrity and reproducibility, not motion-quality acceptance."""

from __future__ import annotations

import hashlib
import math
import re
from pathlib import Path

import pytest
from defusedxml import ElementTree as ET  # type: ignore[import-untyped]
from scripts.build_history_artwork import (
    LAND_SHA256,
    NAMESPACE,
    PACKAGE,
    component,
    line,
    outputs,
    project,
    simplify,
    world,
)
from scripts.validate_history_pilot import PilotValidationError, validate, validate_svg


def test_every_generated_frame_is_reproducible_safe_and_within_existing_budget() -> (
    None
):
    for path, expected in outputs().items():
        assert path.read_text(encoding="utf-8") == expected, path.name
        validate_svg(expected)
    assert validate()["svg_bytes"] < 250_000


def test_geography_is_pinned_publisher_data_not_hand_drawn_blobs() -> None:
    data = (PACKAGE / "source/reference/ne_110m_land.geojson").read_bytes()
    assert hashlib.sha256(data).hexdigest() == LAND_SHA256
    tree = ET.fromstring(world(PACKAGE))
    land = tree.find(f".//{{{NAMESPACE}}}g[@id='world-land']")
    assert land is not None
    assert len(land) == 127
    assert tree.find(f".//{{{NAMESPACE}}}g[@id='geographic-graticule']") is not None
    assert "No country borders, infection markers or transmission routes" in world(
        PACKAGE
    )


def test_altered_geographic_source_cannot_silently_rebuild(tmp_path: Path) -> None:
    reference = tmp_path / "source/reference"
    reference.mkdir(parents=True)
    (reference / "ne_110m_land.geojson").write_text('{"features": []}')
    with pytest.raises(ValueError, match="reviewed revision"):
        world(tmp_path)


def test_projection_preserves_center_axes_hemispheres_and_world_bounds() -> None:
    assert project(0, 0) == (500, 300)
    west = project(-180, 0)
    east = project(180, 0)
    # Closed-form equator result, independently of the latitude polynomial.
    assert west[0] == pytest.approx(500 - 169 * math.pi * 0.8707, abs=1e-10)
    assert east[0] == pytest.approx(500 + 169 * math.pi * 0.8707, abs=1e-10)
    assert west[1] == east[1] == 300
    assert project(-60, -30)[0] < 500 < project(60, 30)[0]
    assert project(-60, -30)[1] > 300 > project(60, 30)[1]
    for lon in range(-180, 181, 15):
        for lat in range(-90, 91, 15):
            x, y = project(lon, lat)
            assert 0 <= x <= 1000
            assert 0 <= y <= 600


@pytest.mark.parametrize(
    "lon,lat",
    [(181, 0), (-181, 0), (0, 91), (0, -91), (float("nan"), 0), (0, float("inf"))],
)
def test_projection_rejects_invalid_geography(lon: float, lat: float) -> None:
    with pytest.raises(ValueError, match="coordinate"):
        project(lon, lat)


def test_subpixel_simplification_preserves_real_bends_and_closed_islands() -> None:
    assert simplify([(0, 0), (1, 0.1), (2, 0)]) == [(0, 0), (2, 0)]
    bend = [(0, 0), (1, 1), (2, 0)]
    assert simplify(bend) == bend
    island = [(0, 0), (0, 2), (2, 2), (2, 0), (0, 0)]
    assert simplify(island) == island
    assert simplify([(0, 0)]) == [(0, 0)]


def test_relative_path_encoding_does_not_accumulate_coordinate_drift() -> None:
    coordinates = [(-40.0, -30.0), (20.0, 30.0), (110.0, -10.0)]
    path = line(coordinates, closed=True)
    assert path.startswith("M") and path.endswith("Z")
    numbers = [float(value) for value in re.findall(r"-?\d+(?:\.\d+)?", path)]
    x, y = numbers[:2]
    decoded = [(x, y)]
    for index in range(2, len(numbers), 2):
        x += numbers[index]
        y += numbers[index + 1]
        decoded.append((x, y))
    for actual, coordinate in zip(decoded, coordinates, strict=True):
        expected = project(*coordinate)
        assert actual == pytest.approx(expected, abs=0.051)


def test_repeated_inboxes_keep_source_geometry_and_have_unique_paint_ids() -> None:
    near = component(PACKAGE, "inbox", "near-")
    distant = component(PACKAGE, "inbox", "distant-", distant=True)
    assert "New message" in near and "New message" not in distant
    assert 'id="near-unread-row"' in near
    assert 'id="distant-unread-row"' in distant
    assert 'x="140" y="141" width="451" height="44"' in near
    assert 'x="140" y="141" width="451" height="44"' in distant
    tree = ET.fromstring((PACKAGE / "source/storyboard/shot_02.svg").read_text())
    ids = [element.get("id", "") for element in tree.iter()]
    assert len([value for value in ids if value.startswith("inbox-")]) == 10
    assert len([value for value in ids if value.endswith("unread-row")]) == 10


def test_computer_keeps_named_editable_physical_parts() -> None:
    tree = ET.fromstring((PACKAGE / "source/svg/monitor.svg").read_text())
    ids = {element.get("id") for element in tree.iter()}
    assert {
        "monitor-housing",
        "monitor-support",
        "desktop-system",
        "keyboard",
        "keyboard-keys",
        "side-ventilation",
        "mouse",
        "screen-recess",
    } <= ids


@pytest.mark.parametrize(
    "text",
    [
        '<text href="https://example.com/font">Bad</text>',
        '<text onclick="alert(1)">Bad</text>',
        '<text style="font-family:url(https://example.com/font)">Bad</text>',
    ],
)
def test_readable_svg_text_cannot_add_links_scripts_or_remote_fonts(text: str) -> None:
    with pytest.raises(PilotValidationError):
        validate_svg(f'<svg xmlns="{NAMESPACE}"><desc>Test</desc>{text}</svg>')


def test_static_text_is_allowed_without_weakening_active_content_controls() -> None:
    validate_svg(
        f'<svg xmlns="{NAMESPACE}"><desc>Accessible text</desc>'
        '<text font-family="Arial, sans-serif">Inbox<tspan>Unread</tspan></text></svg>'
    )


def test_review_deep_links_do_not_turn_storyboard_into_a_fake_movie() -> None:
    review = (PACKAGE / "review.html").read_text(encoding="utf-8")
    assert "requestedIndex>=0" in review
    assert "?artwork=r2" in review
    assert "Static storyboard" in review
    assert (
        "setInterval" not in review and "autoplay" not in review.split("<script>")[-1]
    )

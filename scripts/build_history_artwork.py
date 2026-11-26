"""Reproducible offline composition of History Lab source artwork, not animation.

The Natural Earth 1 projection formula is adapted from d3-geo (Mike Bostock).
Its license is retained beside the pinned public-domain land data. Only local,
reviewed vector inputs are read. No runtime application code imports this file.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from collections.abc import Sequence
from pathlib import Path

# Only serialization uses stdlib XML; all parsing uses defusedxml.
from xml.etree.ElementTree import (  # nosec B405
    register_namespace,
    tostring,
)

from defusedxml import ElementTree as ET  # type: ignore[import-untyped]

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "shared/content/history_lab/iloveyou_2000"
LAND_SHA256 = "9e0729ee253ca7d7a5c4ae9395fb1902264c5377c52e224d13dd85010e2835d9"
NAMESPACE = "http://www.w3.org/2000/svg"
register_namespace("", NAMESPACE)


def project(longitude: float, latitude: float) -> tuple[float, float]:
    """Natural Earth 1, centered on Greenwich; no disease/event data is mapped."""
    if not (
        math.isfinite(longitude)
        and math.isfinite(latitude)
        and -180 <= longitude <= 180
        and -90 <= latitude <= 90
    ):
        raise ValueError("Invalid geographic coordinate")
    lam, phi = math.radians(longitude), math.radians(latitude)
    phi2 = phi * phi
    phi4 = phi2 * phi2
    x = lam * (
        0.8707
        - 0.131979 * phi2
        + phi4 * (-0.013791 + phi4 * (0.003971 * phi2 - 0.001529 * phi4))
    )
    y = phi * (
        1.007226
        + phi2 * (0.015085 + phi4 * (-0.044475 + 0.028874 * phi2 - 0.005916 * phi4))
    )
    return 500 + 169 * x, 300 - 169 * y


def simplify(
    points: list[tuple[float, float]], tolerance: float = 0.2
) -> list[tuple[float, float]]:
    """Remove only subpixel deviations from the source's projected coastlines.

    Iterative Ramer-Douglas-Peucker; max 0.2 source pixels before 0.1px rounding.
    The unmodified, checksum-pinned geographic input is retained for auditing.
    """
    if len(points) < 3:
        return points
    keep = {0, len(points) - 1}
    pending = [(0, len(points) - 1)]
    while pending:
        first, last = pending.pop()
        ax, ay = points[first]
        bx, by = points[last]
        dx, dy = bx - ax, by - ay
        denominator = dx * dx + dy * dy
        distance, furthest = 0.0, first
        for index in range(first + 1, last):
            px, py = points[index]
            t = (
                max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / denominator))
                if denominator
                else 0.0
            )
            deviation = math.hypot(px - ax - t * dx, py - ay - t * dy)
            if deviation > distance:
                distance, furthest = deviation, index
        if distance > tolerance:
            keep.add(furthest)
            pending.extend([(first, furthest), (furthest, last)])
    return [points[index] for index in sorted(keep)]


def line(coordinates: Sequence[tuple[float, float]], *, closed: bool = False) -> str:
    points = simplify([project(lon, lat) for lon, lat in coordinates])
    # Quantize absolute points first; relative encoding cannot accumulate drift.
    quantized = [(round(x * 10), round(y * 10)) for x, y in points]
    start_x, start_y = quantized[0]
    value = f"M{start_x / 10:g},{start_y / 10:g}l"
    previous_x, previous_y = start_x, start_y
    for x, y in quantized[1:]:
        value += f"{(x - previous_x) / 10:g},{(y - previous_y) / 10:g} "
        previous_x, previous_y = x, y
    return value + ("Z" if closed else "")


def svg(
    body: str, title: str, description: str, width: int = 1600, height: int = 900
) -> str:
    return (
        f'<svg xmlns="{NAMESPACE}" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">\n'
        f'<title id="title">{title}</title><desc id="desc">{description}</desc>\n'
        + body
        + "\n</svg>\n"
    )


def component(root: Path, name: str, prefix: str, *, distant: bool = False) -> str:
    """Inline source components; namespace IDs/paint references per instance."""
    tree = ET.fromstring(
        (root / "source/svg" / f"{name}.svg").read_text(encoding="utf-8")
    )
    if distant:
        # Text cannot be read at this scale. Keep the exact source geometry,
        # selected row and palette, not a separate inconsistent inbox design.
        for parent in tree.iter():
            for child in list(parent):
                if child.tag == f"{{{NAMESPACE}}}text":
                    parent.remove(child)
    for element in tree.iter():
        if identifier := element.get("id"):
            element.set("id", prefix + identifier)
        for key, value in list(element.attrib.items()):
            element.set(key, re.sub(r"url\(#([^)]*)\)", rf"url(#{prefix}\1)", value))
    return "\n".join(
        tostring(child, encoding="unicode")
        for child in tree
        if child.tag not in {f"{{{NAMESPACE}}}title", f"{{{NAMESPACE}}}desc"}
    )


def world(root: Path) -> str:
    source = root / "source/reference/ne_110m_land.geojson"
    if source.is_symlink():
        raise ValueError("Geographic source cannot be a symlink")
    data = source.read_bytes()
    if hashlib.sha256(data).hexdigest() != LAND_SHA256:
        raise ValueError("Geographic source differs from the reviewed revision")
    features = json.loads(data)["features"]
    shapes = []
    for index, feature in enumerate(features):
        geometry = feature["geometry"]
        if geometry["type"] != "Polygon":
            raise ValueError("Unexpected geographic geometry")
        path = "".join(line(ring, closed=True) for ring in geometry["coordinates"])
        shapes.append(f'<path id="land-{index:03d}" d="{path}"/>')
    grid = []
    for longitude in range(-150, 180, 30):
        grid.append(line([(longitude, latitude) for latitude in range(-90, 91, 3)]))
    for latitude in range(-60, 90, 30):
        grid.append(line([(longitude, latitude) for longitude in range(-180, 181, 3)]))
    outline = line(
        [(-180, lat) for lat in range(-90, 91, 3)]
        + [(lon, 90) for lon in range(-177, 181, 3)]
        + [(180, lat) for lat in range(87, -91, -3)]
        + [(lon, -90) for lon in range(177, -181, -3)],
        closed=True,
    )
    body = (
        '<defs><radialGradient id="ocean-light" cx=".43" cy=".38" r=".7">'
        '<stop stop-color="#254551"/><stop offset="1" stop-color="#0a1c27"/>'
        '</radialGradient><linearGradient id="land-tone" x1="0" y1="0" x2=".7" y2="1">'
        '<stop stop-color="#e1debd"/><stop offset=".45" stop-color="#b9c6b0"/>'
        '<stop offset="1" stop-color="#668f8a"/></linearGradient></defs>\n'
        f'<path id="map-ocean" d="{outline}" fill="url(#ocean-light)" '
        'stroke="#42646c" stroke-width=".8"/>\n'
        '<g id="geographic-graticule" fill="none" stroke="#6b9498" '
        'stroke-opacity=".2" stroke-width=".6">'
        + "\n".join(f'<path d="{path}"/>' for path in grid)
        + '</g>\n<g id="world-land" fill="url(#land-tone)" fill-rule="evenodd" '
        'stroke="#dae2c9" stroke-opacity=".65" stroke-width=".4" '
        'stroke-linejoin="round">' + "\n".join(shapes) + "</g>"
    )
    return svg(
        body,
        "World geography, not an outbreak map",
        "Natural Earth public-domain 1:110m land polygons, "
        "including major islands and Antarctica. "
        "Natural Earth 1 projection. Coastlines are generalized, not invented. "
        "No country borders, infection markers or transmission routes are shown.",
        1000,
        600,
    )


BACKDROP = """<defs><radialGradient id="room-light" cx=".5" cy=".4" r=".65">
<stop stop-color="#284b57"/><stop offset=".55" stop-color="#102936"/>
<stop offset="1" stop-color="#060f19"/></radialGradient>
<linearGradient id="desk-surface" x2="0" y2="1">
<stop stop-color="#304044"/><stop offset=".4" stop-color="#142931"/>
<stop offset="1" stop-color="#07121d"/></linearGradient></defs>
<rect width="1600" height="900" fill="url(#room-light)"/>"""


def outputs(root: Path = PACKAGE) -> dict[Path, str]:
    """Only approved artwork/derived static frames, never app/runtime files."""
    monitor = component(root, "monitor", "s1-")
    inbox = component(root, "inbox", "s1-mail-")
    desk = """<g id="desk"><path d="M0 624Q800 598 1600 624V900H0Z"
fill="url(#desk-surface)"/>
<path d="M0 624Q800 598 1600 624" stroke="#6c8a88" stroke-opacity=".3"/>
<path d="M100 735 455 681M1370 747 1220 707M300 844 510 774M902 820 1230 864"
fill="none" stroke="#99aca1" stroke-opacity=".05"/></g>"""
    glass = """<defs><linearGradient id="screen-reflection" x2="1" y2="1">
<stop stop-color="#fffbe6" stop-opacity=".17"/>
<stop offset=".45" stop-color="#fffbe6" stop-opacity="0"/>
</linearGradient></defs>
<path id="screen-glass-reflection" d="M147 97H615V195L147 369Z"
fill="url(#screen-reflection)"/>"""
    shot1 = svg(
        BACKDROP
        + desk
        + '<g id="computer-at-home" transform="translate(319 34) scale(1.05)">'
        + monitor
        + '<g id="screen-inbox" transform="translate(147 97) scale(.78)">'
        + inbox
        + "</g>"
        + glass
        + "</g>",
        "Shot 1, revised computer close-up",
        "A period-inspired desktop computer on a desk. One unopened email "
        "appears in its inbox. Original reconstruction, not an actual recipient's "
        "computer. Static artwork, not animation.",
    )
    inboxes = []
    for index in range(10):
        x, y = 130 + 275 * (index % 5), 170 + 285 * (index // 5)
        inboxes.append(
            f'<g id="inbox-{index:02d}" transform="translate({x} {y}) scale(.40)">'
            + component(root, "inbox", f"s2-{index:02d}-", distant=True)
            + "</g>"
        )
    shot2 = svg(
        BACKDROP + "\n".join(inboxes),
        "Shot 2, ten consistent reconstructed inboxes",
        "The same inbox repeats at a smaller visual scale. Ten is illustrative, "
        "not a measured historical count. Fine interface lettering is omitted "
        "at this distance; the full historical caption remains outside the artwork.",
    )
    world_svg = world(root)
    # Parse the newly generated component in memory; no intermediate output required.
    tree = ET.fromstring(world_svg)
    world_body = "\n".join(
        tostring(child, encoding="unicode")
        for child in tree
        if child.tag not in {f"{{{NAMESPACE}}}title", f"{{{NAMESPACE}}}desc"}
    )
    world_scene = (
        '<g id="map" transform="translate(70 5) scale(1.46)">' + world_body + "</g>"
    )
    shot4 = svg(
        BACKDROP + world_scene,
        "Shot 4, geographic world map",
        "Real, generalized coastlines frame the international scale of the story. "
        "Land colors are decorative, not intensity data. "
        "No outbreak locations or routes are inferred.",
    )
    shot5 = svg(
        BACKDROP + '<g opacity=".43">' + world_scene + "</g>",
        "Shot 5, geographic world map at rest",
        "The same map dims for the documentary question. "
        "No location dot is placed over the map. "
        "The question remains accessible outside the artwork.",
    )
    shot6 = svg(
        BACKDROP
        + '<g id="return-inbox" transform="translate(290 104) scale(1.70)">'
        + component(root, "inbox", "s6-")
        + "</g>",
        "Shot 6, return to the same reconstructed inbox",
        "The same unopened email is shown more closely. "
        "Generic interface wording is illustrative. "
        "No real private message, sender or malware content is shown.",
    )
    return {
        root / "source/svg/world.svg": world_svg,
        root / "source/storyboard/shot_01.svg": shot1,
        root / "source/storyboard/shot_02.svg": shot2,
        root / "source/storyboard/shot_04.svg": shot4,
        root / "source/storyboard/shot_05.svg": shot5,
        root / "source/storyboard/shot_06.svg": shot6,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for path, content in outputs().items():
        if path.is_symlink():
            raise ValueError("Generated source target cannot be a symlink")
        if args.check:
            if path.read_text(encoding="utf-8") != content:
                raise ValueError(f"Artwork is not reproducible: {path.name}")
        else:
            path.write_text(content, encoding="utf-8", newline="\n")
    print("Source artwork reproducible; not a Jitter export or media acceptance.")


if __name__ == "__main__":
    main()

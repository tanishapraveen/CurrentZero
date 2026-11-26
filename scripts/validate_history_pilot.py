"""Offline audit of the documentary handoff; never claims Jitter/media acceptance."""

from __future__ import annotations

import json
import re
from pathlib import Path, PurePosixPath
from typing import Any

from defusedxml import ElementTree as ET  # type: ignore[import-untyped]

REPOSITORY = Path(__file__).resolve().parents[1]
PILOT_ROOT = REPOSITORY / "shared/content/history_lab/iloveyou_2000"
SVG_NAMESPACE = "http://www.w3.org/2000/svg"


class PilotValidationError(ValueError):
    """A source-package invariant failed, not a media-player failure."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise PilotValidationError(message)


def asset_path(root: Path, value: str) -> Path:
    relative = PurePosixPath(value)
    require(
        bool(value)
        and not relative.is_absolute()
        and ".." not in relative.parts
        and "\\" not in value
        and ":" not in value,
        "Asset path must be a local relative path",
    )
    candidate = root
    for part in relative.parts:
        candidate = candidate / part
        require(not candidate.is_symlink(), "Symlink assets are not permitted")
    require(candidate.resolve().is_relative_to(root.resolve()), "Asset escaped root")
    require(candidate.is_file(), "Declared asset is missing")
    return candidate


def validate_svg(text: str) -> None:
    require(len(text.encode("utf-8")) <= 250_000, "SVG exceeds source budget")
    require(
        "<!DOCTYPE" not in text.upper() and "<!ENTITY" not in text.upper(),
        "XML declarations with entities are forbidden",
    )
    try:
        tree = ET.fromstring(text)
    except ET.ParseError as error:
        raise PilotValidationError("Malformed SVG") from error
    require(tree.tag == f"{{{SVG_NAMESPACE}}}svg", "Expected SVG root")
    require(tree.find(f"{{{SVG_NAMESPACE}}}desc") is not None, "Missing description")
    ids: set[str] = set()
    allowed = {
        "svg",
        "title",
        "desc",
        "g",
        "defs",
        "rect",
        "path",
        "circle",
        "ellipse",
        "linearGradient",
        "radialGradient",
        "stop",
        "text",
        "tspan",
    }
    for element in tree.iter():
        require(
            element.tag.removeprefix(f"{{{SVG_NAMESPACE}}}") in allowed,
            "Unsupported or active SVG element",
        )
        for name, value in element.attrib.items():
            local_name = name.split("}")[-1].lower()
            require(
                not local_name.startswith("on") and local_name not in {"href", "style"},
                "Active SVG attributes or linked resources are forbidden",
            )
            require(
                not re.search(r"https?:|data:|javascript:", value, re.IGNORECASE),
                "External or embedded resource reference",
            )
            for reference in re.findall(r"url\((.*?)\)", value):
                require(reference.startswith("#"), "Nonlocal paint resource")
        identifier = element.get("id")
        if identifier:
            require(identifier not in ids, "Duplicate SVG layer ID")
            ids.add(identifier)
    for element in tree.iter():
        for value in element.attrib.values():
            for reference in re.findall(r"url\(#(.*?)\)", value):
                require(reference in ids, "Unresolved local paint resource")


def validate(root: Path = PILOT_ROOT) -> dict[str, Any]:
    manifest = json.loads((root / "pilot.json").read_text(encoding="utf-8"))
    ledger = json.loads((root / "claims.json").read_text(encoding="utf-8"))
    require(
        manifest["schema_version"] == "history-documentary-pilot-1.0.0",
        "Unexpected pilot schema",
    )
    require(manifest["incident_id"] == "iloveyou_2000", "Wrong incident")
    require(
        manifest["status"] == "handoff_ready_export_pending", "Wrong handoff status"
    )
    require(manifest["audio"] is False, "This pilot is silent")
    governance = manifest["governance"]
    require(governance["historical_only"] is True, "Historical-only rule required")
    for field in (
        "allow_hypotheticals",
        "allow_choices",
        "allow_quiz",
        "allow_external_ai",
        "allow_user_data",
        "full_incident_implemented",
    ):
        require(governance[field] is False, "Scope restriction changed")
    require(
        all(item is None for item in manifest["exports"].values()),
        "Export admission requires a separate real-media review",
    )
    require(
        manifest["validation"]["flutter_playback"] == "blocked_missing_real_export",
        "Unperformed playback must not be marked passed",
    )
    sources = {item["id"]: item for item in ledger["sources"]}
    require(len(sources) == len(ledger["sources"]), "Duplicate source ID")
    for source in sources.values():
        for field in ("url", "source_type", "publication_date", "access_date"):
            require(bool(source[field]), "Incomplete source provenance")
    claims = {item["claim_id"]: item for item in ledger["claims"]}
    require(len(claims) == len(ledger["claims"]), "Duplicate claim ID")
    for claim in claims.values():
        require(
            bool(claim["wording"]) and bool(claim["uncertainty"]),
            "Claim wording and uncertainty are required",
        )
        require(bool(claim["source_refs"]), "Unsourced historical claim")
        for reference in claim["source_refs"]:
            require(
                reference["source_id"] in sources and bool(reference["locator"]),
                "Unknown source or missing locator",
            )
    scenes = manifest["scenes"]
    require(len(scenes) == 6, "The spike has exactly six shots")
    require(
        [scene["shot_id"] for scene in scenes] == [f"S{i}" for i in range(1, 7)],
        "Shot order or identity changed",
    )
    cursor = 0
    for scene in scenes:
        require(
            scene["start_ms"] == cursor and scene["end_ms"] > cursor,
            "Shot timing must be contiguous and positive",
        )
        cursor = scene["end_ms"]
        require(
            bool(scene["caption"]) and bool(scene["description"]),
            "Accessible caption and description are required",
        )
        require(
            scene["count_semantics"] == "illustrative_not_measurement"
            and scene["historical_clock"] is False,
            "Do not imply a measured outbreak curve",
        )
        require(
            scene["location_semantics"] == "no_geographic_assertions",
            "No unreviewed outbreak map locations",
        )
        for claim_id in scene["claim_ids"]:
            require(claim_id in claims, "Unknown scene claim")
            require(
                claims[claim_id]["status"] == "supported"
                and claims[claim_id]["pilot_use"] is True,
                "Held or unapproved claim in pilot",
            )
        require(
            bool(scene["claim_ids"]) or scene["caption_kind"] == "editorial_transition",
            "Historical captions need supported claims",
        )
        asset_path(root, scene["keyframe"])
    require(
        cursor == manifest["duration_ms"] and 15_000 <= cursor <= 30_000,
        "Duration must match the 15-30 second spike",
    )
    paths = [asset["path"] for asset in manifest["assets"]]
    require(len(paths) == len(set(paths)), "Duplicate declared asset")
    for scene in scenes:
        require(scene["keyframe"] in paths, "Keyframe missing from asset manifest")
    sizes: dict[str, int] = {}
    for asset in manifest["assets"]:
        require(
            asset["runtime_bundled"] is False, "Source assets are not runtime exports"
        )
        path = asset_path(root, asset["path"])
        require(
            path.suffix == ".svg", "Only SVG sources are admitted at this checkpoint"
        )
        validate_svg(path.read_text(encoding="utf-8"))
        sizes[asset["path"]] = path.stat().st_size
    require(sum(sizes.values()) < 250_000, "SVG package exceeds existing source budget")
    review = (root / "review.html").read_text(encoding="utf-8")
    embedded = re.search(
        r'<script id="pilot-data" type="application/json">(.*?)</script>',
        review,
        re.DOTALL,
    )
    if embedded is None:
        raise PilotValidationError("Storyboard is missing its transcript data")
    require(
        json.loads(embedded.group(1))["scenes"] == scenes,
        "Storyboard and native-text timeline have drifted",
    )
    require(
        "connect-src 'none'" in review and "Static storyboard" in review,
        "Review must remain offline and explicitly static",
    )
    return {
        "status": "SOURCE_HANDOFF_CHECKS_PASS_NOT_MEDIA_ACCEPTANCE",
        "shots": len(scenes),
        "duration_ms": cursor,
        "claims": len(claims),
        "sources": len(sources),
        "svg_count": len(sizes),
        "svg_bytes": sum(sizes.values()),
        "asset_sizes": sizes,
        "real_animation_exports": 0,
        "web_playback": "not_measured",
        "android_playback": "not_measured",
    }


if __name__ == "__main__":
    print(json.dumps(validate(), indent=2))

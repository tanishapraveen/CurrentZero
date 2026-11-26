"""Validate and synchronize the checked-in Learning Studio catalog snapshots."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
BACKEND_SOURCE = REPOSITORY_ROOT / "backend" / "src"
sys.path.insert(0, str(BACKEND_SOURCE))

SOURCE = REPOSITORY_ROOT / "shared" / "content" / "learning" / "v2" / "catalog.json"
DIGEST_FILE = SOURCE.with_name("catalog.sha256")
SNAPSHOTS = (
    BACKEND_SOURCE
    / "security_analyzer_v1"
    / "education"
    / "studio"
    / "catalog.v2.snapshot.json",
    REPOSITORY_ROOT
    / "frontend"
    / "assets"
    / "learning"
    / "v2"
    / "catalog.v2.snapshot.json",
)
GAME_SOURCE = SOURCE.with_name("games.json")
GAME_DIGEST_FILE = SOURCE.with_name("games.sha256")
GAME_SNAPSHOTS = (
    BACKEND_SOURCE
    / "security_analyzer_v1"
    / "education"
    / "studio"
    / "games.v1.snapshot.json",
    REPOSITORY_ROOT
    / "frontend"
    / "assets"
    / "learning"
    / "v2"
    / "games.v1.snapshot.json",
)


def _render() -> tuple[str, str]:
    from security_analyzer_v1.education.studio.catalog import (
        load_learning_catalog,
        snapshot_from_catalog_data,
    )

    source_data = json.loads(SOURCE.read_text(encoding="utf-8"))
    snapshot = snapshot_from_catalog_data(source_data)
    load_learning_catalog(snapshot)
    rendered = (
        json.dumps(
            snapshot,
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        )
        + "\n"
    )
    return rendered, str(snapshot["catalog_digest"]) + "\n"


def _render_games() -> tuple[str, str]:
    from security_analyzer_v1.education.studio.game_catalog import (
        load_learning_game_catalog,
        snapshot_from_game_catalog_data,
    )

    source_data = json.loads(GAME_SOURCE.read_text(encoding="utf-8"))
    snapshot = snapshot_from_game_catalog_data(source_data)
    load_learning_game_catalog(snapshot)
    rendered = json.dumps(snapshot, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    return rendered, str(snapshot["catalog_digest"]) + "\n"


def _stale_files(
    rendered: str,
    digest: str,
    *,
    digest_file: Path,
    snapshots: tuple[Path, ...],
) -> list[Path]:
    stale = []
    if not digest_file.exists() or digest_file.read_text(encoding="ascii") != digest:
        stale.append(digest_file.relative_to(REPOSITORY_ROOT))
    for destination in snapshots:
        if (
            not destination.exists()
            or destination.read_text(encoding="utf-8") != rendered
        ):
            stale.append(destination.relative_to(REPOSITORY_ROOT))
    return stale


def _check(
    rendered: str,
    digest: str,
    game_rendered: str,
    game_digest: str,
) -> int:
    stale = _stale_files(
        rendered,
        digest,
        digest_file=DIGEST_FILE,
        snapshots=SNAPSHOTS,
    )
    stale.extend(
        _stale_files(
            game_rendered,
            game_digest,
            digest_file=GAME_DIGEST_FILE,
            snapshots=GAME_SNAPSHOTS,
        )
    )
    if stale:
        joined = ", ".join(str(path) for path in stale)
        print(f"Learning catalog snapshots are stale: {joined}")
        return 1
    print(
        "Learning catalog digest parity PASS "
        f"(lessons={digest.strip()}, games={game_digest.strip()})"
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--check",
        action="store_true",
        help="fail instead of updating stale generated snapshots",
    )
    args = parser.parse_args()
    rendered, digest = _render()
    game_rendered, game_digest = _render_games()
    if args.check:
        return _check(rendered, digest, game_rendered, game_digest)
    DIGEST_FILE.parent.mkdir(parents=True, exist_ok=True)
    DIGEST_FILE.write_text(digest, encoding="ascii")
    for destination in SNAPSHOTS:
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rendered, encoding="utf-8")
    GAME_DIGEST_FILE.write_text(game_digest, encoding="ascii")
    for destination in GAME_SNAPSHOTS:
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(game_rendered, encoding="utf-8")
    return _check(rendered, digest, game_rendered, game_digest)


if __name__ == "__main__":
    raise SystemExit(main())

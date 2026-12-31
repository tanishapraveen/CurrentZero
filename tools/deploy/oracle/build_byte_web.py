"""Check Byte and build CurrentZero's guest frontend. Never publish from here.

Run python tools/deploy/oracle/build_byte_web.py in the checkout containing the
two approved local films. --check-only runs tests and compiles in a temporary
directory without requiring the local films or producing a release archive.
"""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile


FRONTEND = Path(__file__).resolve().parents[3] / "frontend"
FILMS = Path("assets/history_lab/narrated")
FLAGS = (
    "--dart-define=API_BASE_URL=https://currentzero.org",
    "--dart-define=ENABLE_ACCOUNT_SYSTEM=false",
    "--dart-define=ENABLE_V2_LEARNING_STUDIO=true",
    "--dart-define=ENABLE_BYTE_LESSONS=true",
    "--dart-define=ENABLE_INVESTIGATOR_V2=true",
    "--dart-define=ENABLE_SCREENSHOT_ANALYSIS=false",
)


def verify_films(folder):
    manifest = json.loads((FRONTEND / FILMS / "manifest.json").read_text(encoding="utf-8"))
    videos = manifest["videos"]
    if len(videos) != 2 or {v["filename"] for v in videos} != {
        "iloveyou-narrated-web.mp4", "iloveyou-narrated-reduced.mp4"
    }:
        raise SystemExit("Unexpected History Lab manifest. Check the film bundle.")
    for video in videos:
        path = folder / FILMS / video["filename"]
        if not path.is_file() or path.stat().st_size != video["bytes"]:
            raise SystemExit(f"Missing or incomplete History Lab film at {path}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != video["sha256"]:
            raise SystemExit(f"History Lab film differs from the approved version at {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    if not args.check_only:
        verify_films(FRONTEND)
    flutter = shutil.which("flutter")
    if not flutter:
        raise SystemExit("Use the Flutter SDK described in docs/SETUP.md.")

    def run(*command):
        subprocess.run([flutter, *command], cwd=FRONTEND, check=True)

    run("pub", "get", "--enforce-lockfile")
    run("analyze", "--no-pub", "lib/features/learning_studio", "test/case_lesson_player_test.dart")
    run("test", "--no-pub", "test/case_lesson_player_test.dart",
        "test/learning_studio_test.dart", "test/closure_lessons_test.dart")
    build = FRONTEND / "build"
    build.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="byte-", dir=build) as scratch:
        output = Path(scratch) / "web-competition"
        run("build", "web", "--no-pub", "--release", "--no-web-resources-cdn",
            "--no-wasm-dry-run", f"--output={output}", *FLAGS)
        for name in ("index.html", "main.dart.js", "flutter_bootstrap.js"):
            if not (output / name).is_file() or not (output / name).stat().st_size:
                raise SystemExit(f"Missing build output {name}")
        if args.check_only:
            print("Checks complete. No release archive created.")
            return
        verify_films(output / "assets")
        archive = Path(scratch) / "web.tar.gz"
        with tarfile.open(archive, "w:gz") as bundle:
            bundle.add(output, arcname=".")
        destination = build / "web-competition"
        destination.mkdir(exist_ok=True)
        archive = archive.replace(destination / "byte-web.tar.gz")
        print(f"Guest release archive at {archive}")
        print(f"SHA-256 {hashlib.sha256(archive.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()

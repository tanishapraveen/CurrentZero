"""Check Byte and build CurrentZero's guest frontend. Never publish from here.

Run python tools/deploy/oracle/build_byte_web.py in the checkout containing the
two approved local films. --check-only runs tests and compiles in a temporary
directory without requiring the local films or producing a release archive.
--proxy-output DIR builds only the browser client and matching icon font.
The existing Oracle server continues to supply all content, videos and APIs.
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
ORIGIN = "https://currentzero.144-24-18-73.sslip.io"
FLAGS = (
    f"--dart-define=API_BASE_URL={ORIGIN}",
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


def proxy_bundle(output, destination):
    # The production proxy substitutes this exact quoted URL on every request.
    # Apply the identical edit once so no serverless function is needed.
    js = (output / "main.dart.js").read_text(encoding="utf-8")
    literal = json.dumps(ORIGIN)
    if js.count(literal) != 1:
        raise SystemExit("Unexpected API base in compiled client. Check proxy compatibility.")
    js = js.replace(literal, "window.location.origin")
    if ORIGIN in js or "Maya" not in js or "Byte the Cyber Cat" not in js:
        raise SystemExit("Unexpected guest bundle. Check Byte and the API base.")
    public = destination / "public"
    public.mkdir(parents=True, exist_ok=False)
    (public / "main.dart.js").write_text(js, encoding="utf-8")
    names = ["main.dart.js", "flutter_bootstrap.js", "assets/fonts/MaterialIcons-Regular.otf"]
    names.extend(["assets/assets/home/byte-moods.webp", "assets/assets/home/chapters.webp", "assets/assets/home/byte.webp", "assets/assets/home/activities.webp"])
    if (output / "flutter_service_worker.js").is_file():
        names.append("flutter_service_worker.js")
    for name in names[1:]:
        target = public / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(output / name, target)
    # Keep the HTML, Flutter asset manifests, videos and API on the current host.
    # Only the files emitted above are served directly by Vercel.
    exceptions = "|".join(name.replace(".", r"\.") + "$" for name in names)
    config = {
        "framework": None, "outputDirectory": "public", "buildCommand": "npm run build",
        "headers": [
            {"source": "/:path*", "headers": [
                {"key": "Cache-Control", "value": "private, no-store"},
                {"key": "Vercel-CDN-Cache-Control", "value": "no-store"},
                {"key": "x-vercel-enable-rewrite-caching", "value": "0"}
            ]},
            {"source": "/main.dart.js", "headers": [
                {"key": "X-Content-Type-Options", "value": "nosniff"}
            ]}
        ],
        "rewrites": [
            {"source": "/api/currentzero-client", "destination": "/main.dart.js"},
            {"source": f"/((?!{exceptions}|api/currentzero-client$).*)",
             "destination": ORIGIN + "/$1"}
        ]
    }
    package = {
        "name": "currentzero-web-proxy", "version": "1.1.0", "private": True,
        "scripts": {"build": "node --check public/main.dart.js && node --check public/flutter_bootstrap.js"}
    }
    for name, data in (("vercel.json", config), ("package.json", package)):
        (destination / name).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    subprocess.run(["npm", "run", "build"], cwd=destination, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check-only", action="store_true")
    mode.add_argument("--proxy-output", type=Path)
    args = parser.parse_args()
    if not (args.check_only or args.proxy_output):
        verify_films(FRONTEND)
    flutter = shutil.which("flutter")
    if not flutter:
        raise SystemExit("Use the Flutter SDK described in docs/SETUP.md.")

    def run(*command):
        subprocess.run([flutter, *command], cwd=FRONTEND, check=True)

    run("pub", "get", "--enforce-lockfile")
    run("analyze", "--no-pub", "lib/features/learning_studio", "lib/features/home",
        "lib/core/navigation", "test/case_lesson_player_test.dart", "test/byte_home_test.dart")
    run("test", "--no-pub", "test/byte_home_test.dart", "test/case_lesson_player_test.dart",
        "test/home_page_test.dart", "test/home_preview_test.dart",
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
        if args.proxy_output:
            proxy_bundle(output, args.proxy_output.resolve())
            print("Proxy bundle built. No videos or server files copied.")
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

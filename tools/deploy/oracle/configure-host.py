"""Install the approved guest services; do not open ports or start the web server."""

import argparse
import grp
import json
import os
import re
import secrets
import subprocess
from pathlib import Path


def command(*arguments: str) -> None:
    subprocess.run(arguments, check=True)


def install(source: Path, destination: str, mode: int = 0o644) -> None:
    target = Path(destination)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.parent.chmod(0o755)
    target.write_bytes(source.read_bytes().replace(b"\r\n", b"\n"))
    target.chmod(mode)
    os.chown(target, 0, 0)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", required=True)
    parser.add_argument("--ocr-digest", required=True)
    args = parser.parse_args()
    if os.geteuid() != 0:
        raise SystemExit("Run as root.")
    if not re.fullmatch(r"[a-z0-9]+(?:[.-][a-z0-9]+)+", args.host):
        raise SystemExit("Invalid public hostname.")
    if not re.fullmatch(r"sha256:[a-f0-9]{64}", args.ocr_digest):
        raise SystemExit("An immutable OCR image digest is required.")

    source = Path(__file__).resolve().parent
    # Generate only the new, purpose-specific public-admission key on this host.
    # Never use or transfer local account, provider, research, or SMTP secrets.
    env_path = Path("/etc/currentzero/app.env")
    admission_key = secrets.token_urlsafe(48)
    if env_path.exists():
        for line in env_path.read_text("utf-8").splitlines():
            if line.startswith("RATE_LIMIT_SECRET="):
                candidate = line.split("=", 1)[1]
                if re.fullmatch(r"[A-Za-z0-9_-]{32,}", candidate):
                    admission_key = candidate
    settings = {
        "APP_ENVIRONMENT": "competition",
        "DEBUG": "false",
        "CORS_ALLOWED_ORIGINS": json.dumps([f"https://{args.host}"]),
        "RATE_LIMIT_SECRET": admission_key,
        "USE_DEVELOPMENT_PREDICTOR": "true",
        "ENABLE_ACCOUNT_SYSTEM": "false",
        "ENABLE_AI_INVESTIGATOR": "false",
        "ENABLE_EXTERNAL_AI_PROVIDER": "false",
        "ENABLE_ACTIVE_INSPECTION": "false",
        "ENABLE_EMPIRICAL_PREDICTOR": "false",
        "ENABLE_INVESTIGATOR_V2": "true",
        "ENABLE_V2_LEARNING_STUDIO": "true",
        "ENABLE_SCREENSHOT_ANALYSIS": "true",
        "SCREENSHOT_OCR_IMAGE_DIGEST": args.ocr_digest,
        "SCREENSHOT_OCR_DOCKER_EXECUTABLE": "/usr/bin/docker",
        "SCREENSHOT_OCR_BROKER_EXECUTABLE": (
            "/usr/local/libexec/currentzero-ocr-client"
        ),
    }
    # Restrictive umask applies before the first byte of the secret is written.
    os.umask(0o077)
    env_path.write_text(
        "\n".join(f"{key}={value}" for key, value in settings.items()) + "\n",
        encoding="utf-8",
    )
    env_path.chmod(0o640)
    os.chown(env_path, 0, grp.getgrnam("currentzero").gr_gid)
    ocr_path = Path("/etc/currentzero/ocr.json")
    ocr_path.write_text(json.dumps({"image_digest": args.ocr_digest}) + "\n")
    ocr_path.chmod(0o600)
    for name in (
        "currentzero-api.service",
        "currentzero-ocr.socket",
        "currentzero-ocr@.service",
    ):
        install(source / name, f"/etc/systemd/system/{name}")
    install(source / "ocr-client", "/usr/local/libexec/currentzero-ocr-client", 0o755)
    install(source / "ocr_entry.py", "/opt/currentzero/deployment/ocr_entry.py")
    install(source / "Caddyfile", "/etc/caddy/Caddyfile")
    dropin = Path("/etc/systemd/system/caddy.service.d")
    dropin.mkdir(parents=True, exist_ok=True)
    dropin.chmod(0o755)
    (dropin / "currentzero.conf").write_text(
        f"[Service]\nEnvironment=CURRENTZERO_HOST={args.host}\n"
    )
    (dropin / "currentzero.conf").chmod(0o644)
    # Files under /opt/currentzero remain root owned. The API cannot replace the
    # privileged broker, its config, its interpreter, or application modules.
    command("systemctl", "daemon-reload")
    command("systemctl", "enable", "--now", "currentzero-ocr.socket")
    command("systemctl", "enable", "--now", "currentzero-api.service")
    print("Guest API and restricted screenshot socket installed. Web remains stopped.")


if __name__ == "__main__":
    main()

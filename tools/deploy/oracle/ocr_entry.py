"""Root-owned one-request broker; caller controls only the bounded PGM request."""

import json
import os
from pathlib import Path

from security_analyzer_v1.analysis.screenshot.ocr_broker import main


def run() -> int:
    # Never inherit API database credentials or caller-controlled Docker settings.
    os.environ.clear()
    config = json.loads(Path("/etc/currentzero/ocr.json").read_text("utf-8"))
    if set(config) != {"image_digest"} or not isinstance(config["image_digest"], str):
        raise RuntimeError("Invalid OCR configuration")
    os.environ.update(
        {
            "PATH": "/usr/bin:/bin",
            "HOME": "/root",
            "SCREENSHOT_OCR_DOCKER_EXECUTABLE": "/usr/bin/docker",
            "SCREENSHOT_OCR_IMAGE_DIGEST": config["image_digest"],
        }
    )
    return main()


if __name__ == "__main__":
    raise SystemExit(run())

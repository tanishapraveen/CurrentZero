"""Synthetic-only deployed guest checks. No submitted destination is visited."""

import argparse
import base64
import json
from io import BytesIO
from pathlib import Path
from time import perf_counter
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import zxingcpp
from PIL import Image, ImageDraw, ImageFont

SESSION = "X-QuishGuard-Temporary-Session"
checks: list[dict[str, object]] = []


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="http://127.0.0.1:8000")
    args = parser.parse_args()
    if args.base not in {
        "http://127.0.0.1:8000",
        "https://currentzero.144-24-18-73.sslip.io",
    }:
        raise SystemExit("Unapproved smoke-test destination.")

    def call(name, path, *, body=None, raw=None, headers=None, expected=200):
        request_headers = dict(headers or {})
        data = raw
        if body is not None:
            data = json.dumps(body).encode()
            request_headers["Content-Type"] = "application/json"
        request = Request(args.base + path, data=data, headers=request_headers)
        started = perf_counter()
        try:
            response = urlopen(request, timeout=35)
        except HTTPError as error:
            response = error
        with response:
            content = response.read()
            status = response.status
            response_headers = dict(response.headers)
        checks.append(
            {
                "check": name,
                "status": status,
                "milliseconds": round((perf_counter() - started) * 1000),
            }
        )
        assert status == expected, f"{name}: HTTP {status}, expected {expected}"
        return json.loads(content), response_headers

    call("health", "/api/v1/health")
    result, headers = call(
        "url_analysis",
        "/api/v1/analyses/url",
        body={
            "url": "https://paypal-login.example.com/verify?token=PUBLIC_SMOKE_PRIVATE_MARKER"
        },
    )
    assert result["risk"]["level"] != "low_risk"
    assert "no-store" in headers.get("Cache-Control", headers.get("cache-control", ""))
    session = next(
        value for key, value in headers.items() if key.lower() == SESSION.lower()
    )
    owned = {SESSION: session}
    analysis_id = result["analysis_id"]
    call(
        "result_experience",
        f"/api/v2/analyses/{analysis_id}/result-experience",
        raw=b"",
        headers=owned,
    )
    quiz, _ = call(
        "knowledge_check",
        f"/api/v1/analyses/{analysis_id}/knowledge-check",
        headers=owned,
    )
    assert quiz["status"] == "available" and len(quiz["options"]) >= 3
    call(
        "answer_feedback",
        f"/api/v1/analyses/{analysis_id}/knowledge-check/answer",
        headers=owned,
        body={
            "check_id": quiz["check_id"],
            "selected_answer_id": quiz["options"][0]["answer_id"],
        },
    )
    call("takeaway", f"/api/v1/analyses/{analysis_id}/today-you-learned", headers=owned)
    call(
        "investigator_options",
        f"/api/v2/analyses/{analysis_id}/investigator/session",
        headers=owned,
    )
    answer, _ = call(
        "investigator_answer",
        f"/api/v2/analyses/{analysis_id}/investigator/respond",
        headers=owned,
        body={"question_intent": "how_to_verify_safely", "depth": "simple"},
    )
    assert answer["response_mode"] == "deterministic_only"
    call(
        "cross_session_denied",
        f"/api/v1/analyses/{analysis_id}/knowledge-check",
        expected=404,
    )
    for kind in ("sms", "email"):
        result, _ = call(
            kind + "_analysis",
            "/api/v1/analyses/message",
            body={
                "message_type": kind,
                "body": "Send your verification code now so we can stop a payment.",
            },
        )
        assert result["risk"]["level"] == "high_risk"
    barcode = zxingcpp.create_barcode(
        "https://example.com/help", zxingcpp.BarcodeFormat.QRCode
    )
    qr = Image.fromarray(barcode.to_image(scale=5))
    output = BytesIO()
    qr.save(output, format="PNG")
    result, _ = call(
        "qr_analysis",
        "/api/v1/analyses/qr",
        body={
            "filename": "synthetic-qr.png",
            "declared_media_type": "image/png",
            "image_base64": base64.b64encode(output.getvalue()).decode("ascii"),
        },
    )
    assert result["content"]["content_type"] == "url"
    assert result["url_analysis"]["risk"]["level"] == "low_risk"
    font = ImageFont.truetype(
        str(
            Path(
                "/srv/currentzero/web/assets/assets/history_lab/fonts/roboto-regular.ttf"
            )
        ),
        38,
    )
    image = Image.new("RGB", (1200, 350), "white")
    draw = ImageDraw.Draw(image)
    draw.multiline_text(
        (45, 55),
        "Your account will close today.\nSend your password and verification code now.\nAct immediately to stop a payment.",
        font=font,
        fill="black",
        spacing=20,
    )
    png = BytesIO()
    image.save(png, format="PNG")
    result, headers = call(
        "screenshot_real_ocr",
        "/api/v2/analyses/screenshot",
        raw=png.getvalue(),
        headers={"Content-Type": "image/png"},
    )
    checks[-1]["result_status"] = result["status"]
    checks[-1]["risk"] = result["risk"]
    checks[-1]["stages"] = result["stage_outcomes"]
    assert result["ocr"] is not None and result["risk"]["level"] == "high_risk", (
        "Real OCR did not identify the synthetic credential pressure"
    )
    screen_session = next(
        value for key, value in headers.items() if key.lower() == SESSION.lower()
    )
    call(
        "screenshot_learning",
        f"/api/v2/analyses/{result['analysis_id']}/result-experience",
        raw=b"",
        headers={SESSION: screen_session},
    )
    call(
        "screenshot_bad_format",
        "/api/v2/analyses/screenshot",
        raw=b"not an image",
        headers={"Content-Type": "text/plain"},
        expected=415,
    )
    call("lessons_catalog", "/api/v2/learning/catalog")
    call("lesson_content", "/api/v2/learning/content/url_encoding")
    call("games_catalog", "/api/v2/learning/games/catalog")
    for game in ("phish_or_legit", "spot_the_red_flags", "what_would_you_do"):
        call(game, f"/api/v2/learning/games/{game}")
    print(json.dumps({"status": "PASS", "checks": checks}, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (
        AssertionError,
        OSError,
        ValueError,
        KeyError,
        TypeError,
        StopIteration,
    ) as error:
        print(
            json.dumps(
                {
                    "status": "FAIL",
                    "error_type": type(error).__name__,
                    "checks": checks,
                },
                indent=2,
            )
        )
        raise SystemExit(1) from None

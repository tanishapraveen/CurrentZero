"""FastAPI URL endpoint and safe error behavior tests."""

import base64
import json
from importlib import import_module
from io import BytesIO
from typing import Any
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from security_analyzer_v1.schemas import (
    MAX_MESSAGE_REQUEST_BODY_BYTES,
    MAX_QR_BASE64_LENGTH,
    MAX_QR_REQUEST_BODY_BYTES,
)

zxingcpp: Any = import_module("zxingcpp")


def _qr_request_json(text: str) -> dict[str, object]:
    barcode = zxingcpp.create_barcode(text, zxingcpp.BarcodeFormat.QRCode)
    image = Image.fromarray(barcode.to_image(scale=4))
    output = BytesIO()
    image.save(output, format="PNG")
    image.close()
    return {
        "filename": "safe-fixture.png",
        "declared_media_type": "image/png",
        "image_base64": base64.b64encode(output.getvalue()).decode("ascii"),
    }


def test_health(client: TestClient) -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert response.headers["x-request-id"]


def test_valid_url_request_returns_real_passive_contract(client: TestClient) -> None:
    with patch("socket.socket.connect", side_effect=AssertionError("network used")):
        response = client.post(
            "/api/v1/analyses/url",
            json={"url": "https://example.com/security-check"},
        )

    assert response.status_code == 200
    assert response.headers["cache-control"] == "private, no-store, max-age=0"
    assert response.headers["pragma"] == "no-cache"
    payload = response.json()
    assert payload["input_type"] == "url"
    assert payload["status"] == "complete"
    assert payload["stage"] == "passive_analysis"
    assert payload["risk"] == {"level": "low_risk"}
    assert payload["confidence"]["level"] == "low"
    assert payload["suspicious_evidence"] == []
    assert {item["evidence_id"] for item in payload["protective_evidence"]} == {
        "https_transport",
        "registered_domain_identified",
    }
    assert payload["unavailable_checks"][0]["check_id"] == (
        "active_destination_inspection"
    )
    assert payload["model_version"] == "development-rule-predictor-1.0.0"
    assert "https://example.com" not in json.dumps(payload)


def test_high_risk_and_confidence_remain_separate(client: TestClient) -> None:
    response = client.post(
        "/api/v1/analyses/url",
        json={"url": "https://user@paypal-login.example.com/verify"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["risk"] == {"level": "high_risk"}
    assert payload["confidence"]["level"] == "moderate"
    assert {item["evidence_id"] for item in payload["suspicious_evidence"]} >= {
        "url_userinfo_deception",
        "brand_domain_mismatch",
    }


def test_shortener_is_caution_without_redirect_resolution(client: TestClient) -> None:
    with patch("socket.socket.connect", side_effect=AssertionError("network used")):
        response = client.post(
            "/api/v1/analyses/url",
            json={"url": "https://bit.ly/security-check"},
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["risk"] == {"level": "caution"}
    assert payload["confidence"]["level"] == "moderate"
    assert payload["suspicious_evidence"][0]["evidence_id"] == ("known_url_shortener")
    assert any(
        item["check_id"] == "redirect_chain" for item in payload["unavailable_checks"]
    )


@pytest.mark.parametrize(
    "request_json",
    [
        {},
        {"url": ""},
        {"url": "not a url"},
        {"url": "ftp://example.com/file"},
        {"url": "https://bad_host.example"},
    ],
)
def test_invalid_url_returns_typed_error_without_scores(
    client: TestClient, request_json: dict[str, object]
) -> None:
    response = client.post("/api/v1/analyses/url", json=request_json)

    assert response.status_code == 422
    payload = response.json()
    assert payload["schema_version"] == "1.1.0"
    assert payload["error"]["code"] == "validation_error"
    assert payload["error"]["message"] == "Check the submitted fields and try again."
    assert payload["error"]["request_id"] == response.headers["x-request-id"]
    assert payload["error"]["details"]
    assert "risk" not in payload
    assert "confidence" not in payload


def test_normalization_error_is_typed_and_does_not_echo_input(
    client: TestClient,
) -> None:
    private_value = "https://bad_host.example/private?token=secret"

    response = client.post("/api/v1/analyses/url", json={"url": private_value})

    assert response.status_code == 422
    payload = response.json()
    assert payload["error"]["details"] == [
        {
            "field": "url",
            "message": "Enter a URL with a valid hostname",
            "error_type": "url_normalization_error",
        }
    ]
    assert private_value not in response.text


def test_validation_error_does_not_echo_submitted_url(client: TestClient) -> None:
    private_value = "https://example.com/private path?token=secret"

    response = client.post("/api/v1/analyses/url", json={"url": private_value})

    assert response.status_code == 422
    assert private_value not in response.text


def test_cors_allows_only_configured_development_origin(client: TestClient) -> None:
    allowed = client.options(
        "/api/v1/analyses/url",
        headers={
            "Origin": "http://localhost:7357",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    denied = client.options(
        "/api/v1/analyses/url",
        headers={
            "Origin": "https://unapproved.invalid",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert allowed.status_code == 200
    assert allowed.headers["access-control-allow-origin"] == "http://localhost:7357"
    assert "access-control-allow-origin" not in denied.headers


def test_qr_url_uses_real_passive_pipeline_without_destination_contact(
    client: TestClient,
) -> None:
    with patch("socket.socket.connect", side_effect=AssertionError("network used")):
        response = client.post(
            "/api/v1/analyses/qr",
            json=_qr_request_json("www.example.com/path"),
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["input_type"] == "qr"
    assert payload["content"]["content_type"] == "url"
    assert payload["content"]["scheme_assumed"] is True
    assert payload["url_analysis"]["risk"] == {"level": "low_risk"}
    assert "www.example.com/path" not in response.text


def test_qr_plain_text_has_classification_without_url_score(
    client: TestClient,
) -> None:
    private_text = "An ordinary private note."
    response = client.post("/api/v1/analyses/qr", json=_qr_request_json(private_text))

    assert response.status_code == 200
    payload = response.json()
    assert payload["content"]["content_type"] == "plain_text"
    assert payload["url_analysis"] is None
    assert private_text not in response.text
    assert "risk" not in payload


def test_qr_decode_error_is_typed_and_does_not_echo_image(
    client: TestClient,
) -> None:
    private_encoding = "!!!!"
    response = client.post(
        "/api/v1/analyses/qr",
        json={
            "filename": "private.png",
            "declared_media_type": "image/png",
            "image_base64": private_encoding,
        },
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_image_encoding"
    assert response.json()["error"]["request_id"] == response.headers["x-request-id"]
    assert private_encoding not in response.text


def test_qr_early_total_body_limit_returns_typed_413(client: TestClient) -> None:
    response = client.post(
        "/api/v1/analyses/qr",
        content=b"{}",
        headers={
            "Content-Type": "application/json",
            "Content-Length": str(MAX_QR_REQUEST_BODY_BYTES + 1),
        },
    )

    assert response.status_code == 413
    assert response.json()["error"]["code"] == "payload_too_large"
    assert response.json()["error"]["request_id"] == response.headers["x-request-id"]


def test_qr_encoded_field_limit_returns_typed_413(client: TestClient) -> None:
    response = client.post(
        "/api/v1/analyses/qr",
        json={
            "filename": "large.png",
            "declared_media_type": "image/png",
            "image_base64": "A" * (MAX_QR_BASE64_LENGTH + 1),
        },
    )

    assert response.status_code == 413
    assert response.json()["error"]["code"] == "payload_too_large"
    assert "A" * 100 not in response.text


def test_message_analysis_returns_structured_result_without_raw_body(
    client: TestClient,
) -> None:
    private_body = (
        "Act now and enter your password at "
        "https://user@paypal-login.example.com/verify?token=private"
    )
    with patch("socket.socket.connect", side_effect=AssertionError("network used")):
        response = client.post(
            "/api/v1/analyses/message",
            json={"message_type": "sms", "body": private_body},
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["input_type"] == "sms"
    assert payload["risk"] == {"level": "high_risk"}
    assert payload["confidence"]["level"] == "moderate"
    assert payload["url_processing"]["analyzed_count"] == 1
    assert {item["evidence_id"] for item in payload["suspicious_evidence"]} >= {
        "message_urgency",
        "message_credential_request",
        "message_high_risk_url",
    }
    assert private_body not in response.text
    assert "token=private" not in response.text


def test_unknown_sender_address_request_is_caution_with_separate_context(
    client: TestClient,
) -> None:
    private_body = "I need your address. Review https://example.com/help"
    response = client.post(
        "/api/v1/analyses/message",
        json={
            "message_type": "sms",
            "body": private_body,
            "user_context": {
                "sender_recognition": "unknown",
                "expected": False,
            },
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["risk"] == {"level": "caution"}
    assert payload["confidence"]["level"] == "moderate"
    assert "message_address_request" in {
        item["evidence_id"] for item in payload["suspicious_evidence"]
    }
    caution = payload["contextual_caution"]
    assert "user_context_sender_unknown" in caution["concern_ids"]
    assert caution["user_provided"] is True
    assert caution["affects_technical_risk"] is False
    assert private_body not in response.text


def test_invalid_message_is_a_typed_error_without_echo(client: TestClient) -> None:
    private_body = "private message"
    response = client.post(
        "/api/v1/analyses/message",
        json={
            "message_type": "sms",
            "body": private_body,
            "subject": "SMS subjects are unsupported",
        },
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"
    assert private_body not in response.text


def test_overlong_message_field_is_rejected_without_echo(client: TestClient) -> None:
    private_body = "s" * 20_001

    response = client.post(
        "/api/v1/analyses/message",
        json={"message_type": "email", "body": private_body},
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"
    assert "s" * 100 not in response.text


def test_message_early_total_body_limit_returns_typed_413(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/analyses/message",
        content=b"{}",
        headers={
            "Content-Type": "application/json",
            "Content-Length": str(MAX_MESSAGE_REQUEST_BODY_BYTES + 1),
        },
    )

    assert response.status_code == 413
    payload = response.json()
    assert payload["error"]["code"] == "payload_too_large"
    assert payload["error"]["details"][0]["field"] == "body"
    assert payload["error"]["request_id"] == response.headers["x-request-id"]

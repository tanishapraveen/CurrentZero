"""Private V2 result-experience route, retries, errors, and cache policy."""

from collections.abc import Iterator
from contextlib import contextmanager
from typing import NoReturn, cast
from uuid import UUID, uuid4

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from httpx import Response

from security_analyzer_v1.config import AppEnvironment, Settings
from security_analyzer_v1.education.api import PRIVATE_EDUCATION_CACHE_CONTROL
from security_analyzer_v1.education.references import (
    TEMPORARY_SESSION_HEADER,
    AnalysisReferenceStore,
    TrustedAnalysisSnapshot,
)
from security_analyzer_v1.experience.governance import (
    ResultExperienceGroundingError,
    ResultExperienceMalformedError,
    ResultExperienceUnavailableError,
)
from security_analyzer_v1.main import create_app
from security_analyzer_v1.schemas import AnalysisStatus


def _headers(session: str) -> dict[str, str]:
    return {TEMPORARY_SESSION_HEADER: session}


def _analyze(
    client: TestClient, url: str = "https://example.com/help"
) -> tuple[str, str]:
    response = client.post("/api/v1/analyses/url", json={"url": url})
    assert response.status_code == 200
    return cast(str, response.json()["analysis_id"]), response.headers[
        TEMPORARY_SESSION_HEADER
    ]


def _analyze_message(client: TestClient) -> tuple[str, str]:
    response = client.post(
        "/api/v1/analyses/message",
        json={
            "message_type": "sms",
            "body": "I need your address. Review https://example.com/help",
            "user_context": {
                "sender_recognition": "unknown",
                "expected": False,
            },
        },
    )
    assert response.status_code == 200
    return cast(str, response.json()["analysis_id"]), response.headers[
        TEMPORARY_SESSION_HEADER
    ]


def _analyze_low_risk_message(
    client: TestClient,
    message_type: str,
) -> tuple[str, str]:
    response = client.post(
        "/api/v1/analyses/message",
        json={
            "message_type": message_type,
            "body": "The team meeting starts at 3 PM.",
        },
    )
    assert response.status_code == 200
    assert response.json()["risk"]["level"] == "low_risk"
    return cast(str, response.json()["analysis_id"]), response.headers[
        TEMPORARY_SESSION_HEADER
    ]


def _compose(client: TestClient, analysis_id: str, session: str) -> Response:
    return cast(
        Response,
        client.post(
            f"/api/v2/analyses/{analysis_id}/result-experience",
            headers=_headers(session),
        ),
    )


def _safe_error(response: Response) -> tuple[int, str, str, list[object]]:
    payload = response.json()["error"]
    return (
        response.status_code,
        cast(str, payload["code"]),
        cast(str, payload["message"]),
        cast(list[object], payload["details"]),
    )


def _assert_private(response: Response) -> None:
    assert response.headers["cache-control"] == PRIVATE_EDUCATION_CACHE_CONTROL
    assert response.headers["pragma"] == "no-cache"
    assert TEMPORARY_SESSION_HEADER.lower() in response.headers["vary"].lower()


@contextmanager
def _custom_client(store: AnalysisReferenceStore) -> Iterator[TestClient]:
    settings = Settings(
        app_environment=AppEnvironment.TESTING,
        cors_allowed_origins=["http://localhost:7357"],
    )
    with TestClient(
        create_app(settings=settings, reference_store=store)
    ) as test_client:
        yield test_client


def test_result_experience_is_private_idempotent_and_reference_free(
    client: TestClient,
) -> None:
    analysis_id, session = _analyze(client)

    first = _compose(client, analysis_id, session)
    second = _compose(client, analysis_id, session)

    assert first.status_code == 200
    assert second.status_code == 200
    _assert_private(first)
    assert first.json() == second.json()
    assert "analysis_id" not in first.json()
    assert first.json()["input_type"] == "url"
    assert first.json()["risk"] == "low_risk"
    assert first.json()["recommended_action"]["summary"]
    strategy = first.json()["strategy"]
    assert strategy["title"] == "Pattern to Notice"
    assert strategy["insights"][0]["title"] == "Why it didn't match here"
    assert strategy["insights"][0]["evidence_ids"] == ["registered_domain_identified"]
    assert "does not verify" in strategy["insights"][0]["explanation"]


@pytest.mark.parametrize(
    ("url", "expected_evidence_id"),
    [
        (
            "https://paypal.example.com.security-check.invalid/login",
            "brand_domain_mismatch",
        ),
        (
            "https://paypal.example.com@192.0.2.10/verify-account",
            "url_userinfo_deception",
        ),
    ],
)
def test_deceptive_url_gets_grounded_link_attack_anatomy(
    client: TestClient,
    url: str,
    expected_evidence_id: str,
) -> None:
    analysis_id, session = _analyze(client, url)

    response = _compose(client, analysis_id, session)

    assert response.status_code == 200
    anatomy = response.json()["attack_anatomy"]
    assert anatomy["status"] == "available"
    assert [item["title"] for item in anatomy["items"]] == [
        "Opening Move",
        "Possible Goal",
        "If It Worked",
    ]
    assert [item["category"] for item in anatomy["items"]] == [
        "hook",
        "likely_goal",
        "potential_outcome",
    ]
    assert {item["basis"] for item in anatomy["items"]} == {"inferred"}
    assert all(item["source_action_id"] is None for item in anatomy["items"])
    assert all(
        item["evidence_ids"] == [expected_evidence_id] for item in anatomy["items"]
    )
    assert url not in response.text


@pytest.mark.parametrize("message_type", ["email", "sms"])
def test_low_risk_message_pattern_explains_missing_combined_pattern(
    client: TestClient,
    message_type: str,
) -> None:
    analysis_id, session = _analyze_low_risk_message(client, message_type)

    response = _compose(client, analysis_id, session)

    assert response.status_code == 200
    strategy = response.json()["strategy"]
    assert strategy["title"] == "Pattern to Notice"
    assert strategy["insights"][0]["title"] == "Why it didn't match here"
    assert strategy["insights"][0]["evidence_ids"] == [
        "message_no_sensitive_action_detected",
        "message_no_manipulation_detected",
    ]
    explanation = strategy["insights"][0]["explanation"]
    assert "did not match" in explanation
    assert "does not prove" in explanation
    assert "The team meeting" not in response.text


def test_sms_result_experience_teaches_grounded_attacker_psychology(
    client: TestClient,
) -> None:
    analysis_id, session = _analyze_message(client)

    response = _compose(client, analysis_id, session)

    assert response.status_code == 200
    _assert_private(response)
    payload = response.json()
    anatomy = payload["attack_anatomy"]
    assert anatomy["status"] == "available"
    assert [item["title"] for item in anatomy["items"]][-3:] == [
        "Opening Move",
        "Possible Goal",
        "If It Worked",
    ]
    psychology = anatomy["items"][-3:]
    assert [item["category"] for item in psychology] == [
        "requested_action",
        "likely_goal",
        "potential_outcome",
    ]
    assert {item["basis"] for item in psychology} == {"inferred"}
    assert len({item["source_action_id"] for item in psychology}) == 1
    assert all(item["evidence_ids"] for item in psychology)
    assert "I need your address" not in response.text


def test_sms_result_experience_deduplicates_identical_teaching_cards(
    client: TestClient,
) -> None:
    analysis = client.post(
        "/api/v1/analyses/message",
        json={
            "message_type": "sms",
            "body": (
                "FINAL NOTICE: Your bank account will be locked today. Reply with "
                "your password and verification code immediately."
            ),
        },
    )
    assert analysis.status_code == 200

    response = _compose(
        client,
        cast(str, analysis.json()["analysis_id"]),
        analysis.headers[TEMPORARY_SESSION_HEADER],
    )

    assert response.status_code == 200
    cards = response.json()["teaching_cards"]
    concept_ids = [card["educational_concept"] for card in cards]
    assert len(concept_ids) == len(set(concept_ids))
    credential_cards = [
        card for card in cards if card["educational_concept"] == "credential_requests"
    ]
    assert len(credential_cards) == 1
    assert credential_cards[0]["evidence_ids"] == [
        "message_credential_request",
        "message_verification_code_request",
    ]
    assert "FINAL NOTICE" not in response.text


def test_missing_expired_and_cross_session_references_are_indistinguishable(
    client: TestClient,
) -> None:
    owner_id, _owner_session = _analyze(client)
    _other_id, other_session = _analyze(
        client,
        "https://example.org/another",
    )
    missing = _compose(client, str(uuid4()), other_session)
    cross_session = _compose(client, owner_id, other_session)

    assert _safe_error(missing) == _safe_error(cross_session)
    assert missing.status_code == 404
    _assert_private(missing)
    _assert_private(cross_session)

    now = [20.0]
    store = AnalysisReferenceStore(ttl_seconds=1, clock=lambda: now[0])
    with _custom_client(store) as expiring_client:
        expired_id, session = _analyze(expiring_client)
        now[0] = 21.0
        expired = _compose(expiring_client, expired_id, session)
        unknown = _compose(expiring_client, str(uuid4()), session)

    assert _safe_error(expired) == _safe_error(unknown)
    assert _safe_error(expired) == _safe_error(missing)


def test_unsupported_analysis_state_has_typed_private_error() -> None:
    store = AnalysisReferenceStore()
    with _custom_client(store) as client:
        analysis_id, session = _analyze(client)
        snapshot = store.get(session, UUID(analysis_id))
        assert snapshot is not None
        failed_id = uuid4()
        store.put(
            session,
            snapshot.model_copy(
                update={
                    "analysis_id": failed_id,
                    "status": AnalysisStatus.FAILED,
                    "risk": None,
                    "confidence": None,
                }
            ),
        )
        response = _compose(client, str(failed_id), session)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == ("result_experience_unsupported_state")
    _assert_private(response)


@pytest.mark.parametrize(
    ("error", "expected_code"),
    [
        (
            ResultExperienceGroundingError("test"),
            "result_experience_grounding_failed",
        ),
        (
            ResultExperienceMalformedError("test"),
            "result_experience_malformed",
        ),
        (
            ResultExperienceUnavailableError("test"),
            "result_experience_unavailable",
        ),
    ],
)
def test_composition_failures_are_safe_typed_and_retryable(
    client: TestClient,
    error: RuntimeError,
    expected_code: str,
) -> None:
    analysis_id, session = _analyze(client)

    class FailingService:
        def compose(self, _snapshot: TrustedAnalysisSnapshot) -> NoReturn:
            raise error

    cast(FastAPI, client.app).state.result_experience_service = FailingService()
    response = _compose(client, analysis_id, session)

    assert response.status_code == 503
    assert response.json()["error"]["code"] == expected_code
    assert "test" not in response.text
    _assert_private(response)


def test_analysis_reference_and_session_are_redacted_from_v2_logs(
    client: TestClient,
    caplog: pytest.LogCaptureFixture,
) -> None:
    analysis_id, session = _analyze(client)
    response = _compose(client, analysis_id, session)

    assert response.status_code == 200
    assert analysis_id not in caplog.text
    assert session not in caplog.text
    assert any(
        getattr(record, "path", None)
        == "/api/v2/analyses/{resource_id}/result-experience"
        for record in caplog.records
    )

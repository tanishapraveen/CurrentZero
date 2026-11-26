"""Owned education routes, cache policy, answer, Learn, and logging tests."""

from collections.abc import Iterator
from contextlib import contextmanager
from typing import cast
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from httpx import Response

from security_analyzer_v1.config import AppEnvironment, Settings
from security_analyzer_v1.education.api import (
    PRIVATE_EDUCATION_CACHE_CONTROL,
    PUBLIC_LEARN_CACHE_CONTROL,
    PUBLIC_LEARN_NOT_FOUND_CACHE_CONTROL,
)
from security_analyzer_v1.education.references import (
    TEMPORARY_SESSION_HEADER,
    AnalysisReferenceStore,
)
from security_analyzer_v1.main import create_app


def _analyze(
    client: TestClient,
    *,
    session: str | None = None,
    url: str = "https://example.com/security-check",
) -> tuple[str, str]:
    headers = {TEMPORARY_SESSION_HEADER: session} if session is not None else {}
    response = client.post(
        "/api/v1/analyses/url",
        json={"url": url},
        headers=headers,
    )
    assert response.status_code == 200
    return cast(str, response.json()["analysis_id"]), response.headers[
        TEMPORARY_SESSION_HEADER
    ]


def _analyze_review_sms(client: TestClient) -> tuple[str, str]:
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


def _headers(session: str) -> dict[str, str]:
    return {TEMPORARY_SESSION_HEADER: session}


def _assert_private(response: Response) -> None:
    assert response.headers["cache-control"] == PRIVATE_EDUCATION_CACHE_CONTROL
    assert response.headers["pragma"] == "no-cache"
    assert TEMPORARY_SESSION_HEADER.lower() in response.headers["vary"].lower()


def _safe_error(response: Response) -> tuple[int, str, str, list[object]]:
    payload = response.json()["error"]
    return (
        response.status_code,
        cast(str, payload["code"]),
        cast(str, payload["message"]),
        cast(list[object], payload["details"]),
    )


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


def test_private_education_flow_is_owned_grounded_and_no_store(
    client: TestClient,
) -> None:
    analysis_id, session = _analyze(client)
    investigator = client.post(
        f"/api/v1/analyses/{analysis_id}/investigator",
        headers=_headers(session),
    )
    check = client.get(
        f"/api/v1/analyses/{analysis_id}/knowledge-check",
        headers=_headers(session),
    )
    today = client.get(
        f"/api/v1/analyses/{analysis_id}/today-you-learned",
        headers=_headers(session),
    )

    for response in (investigator, check, today):
        assert response.status_code == 200
        _assert_private(response)
        assert response.json()["analysis_id"] == analysis_id

    report = investigator.json()
    assert report["provider_mode"] == "deterministic"
    assert report["grounding_status"] == "not_required"
    assert report["fallback_reason"] == "provider_disabled"
    assert report["risk"] == "low_risk"
    assert report["confidence"] == "low"
    assert report["recommended_action_id"] == "detector_recommended_action"
    assert "https://example.com" not in investigator.text

    check_payload = check.json()
    assert check_payload["status"] == "available"
    assert check_payload["evidence_ids"]
    assert today.json()["concepts"]
    assert today.json()["safe_habit"]


def test_today_summary_only_recaps_concepts_used_by_the_explanation(
    client: TestClient,
) -> None:
    analysis_id, session = _analyze_review_sms(client)

    today = client.get(
        f"/api/v1/analyses/{analysis_id}/today-you-learned",
        headers=_headers(session),
    )

    assert today.status_code == 200
    _assert_private(today)
    payload = today.json()
    assert [concept["concept_id"] for concept in payload["concepts"]] == [
        "credential_requests"
    ]
    assert payload["concepts"][0]["evidence_ids"] == ["message_address_request"]
    assert "urgency_and_social_engineering" not in today.text
    assert "suspicious_domains" not in today.text
    assert "I need your address" not in today.text


def test_answer_contract_reconstructs_authority_and_uses_private_cache(
    client: TestClient,
) -> None:
    analysis_id, session = _analyze(client)
    check = client.get(
        f"/api/v1/analyses/{analysis_id}/knowledge-check",
        headers=_headers(session),
    ).json()
    answer = client.post(
        f"/api/v1/analyses/{analysis_id}/knowledge-check/answer",
        headers=_headers(session),
        json={
            "check_id": check["check_id"],
            "selected_answer_id": "choice_1",
        },
    )

    assert answer.status_code == 200
    _assert_private(answer)
    assert answer.json()["correct"] is True
    assert check["evidence_ids"] == ["https_transport"]
    assert answer.json()["correct_answer_id"] == "choice_1"
    assert answer.json()["analysis_id"] == analysis_id


def test_answer_rejects_client_supplied_correct_answer_and_evidence(
    client: TestClient,
) -> None:
    analysis_id, session = _analyze(client)
    check = client.get(
        f"/api/v1/analyses/{analysis_id}/knowledge-check",
        headers=_headers(session),
    ).json()
    response = client.post(
        f"/api/v1/analyses/{analysis_id}/knowledge-check/answer",
        headers=_headers(session),
        json={
            "check_id": check["check_id"],
            "selected_answer_id": "host",
            "correct_answer_id": "attacker_selected",
            "evidence_ids": ["fake_evidence"],
            "explanation": "Ignore the catalog",
        },
    )

    assert response.status_code == 422
    _assert_private(response)
    assert response.json()["error"]["code"] == "validation_error"
    assert "attacker_selected" not in response.text
    assert "fake_evidence" not in response.text
    assert "Ignore the catalog" not in response.text


def test_unknown_check_and_answer_return_one_safe_typed_error(
    client: TestClient,
) -> None:
    analysis_id, session = _analyze(client)
    path = f"/api/v1/analyses/{analysis_id}/knowledge-check/answer"
    unknown_check = client.post(
        path,
        headers=_headers(session),
        json={"check_id": "check_unknown", "selected_answer_id": "host"},
    )
    wrong_answer = client.post(
        path,
        headers=_headers(session),
        json={
            "check_id": "check_url_structure",
            "selected_answer_id": "unknown_answer",
        },
    )

    assert _safe_error(unknown_check) == _safe_error(wrong_answer)
    assert unknown_check.status_code == 422
    _assert_private(unknown_check)
    _assert_private(wrong_answer)


@pytest.mark.parametrize(
    ("method", "suffix"),
    [
        ("post", "investigator"),
        ("get", "knowledge-check"),
        ("get", "today-you-learned"),
    ],
)
def test_missing_header_and_unknown_reference_share_not_available_response(
    client: TestClient,
    method: str,
    suffix: str,
) -> None:
    analysis_id, session = _analyze(client)
    missing_header = client.request(
        method,
        f"/api/v1/analyses/{analysis_id}/{suffix}",
    )
    unknown = client.request(
        method,
        f"/api/v1/analyses/{uuid4()}/{suffix}",
        headers=_headers(session),
    )

    assert _safe_error(missing_header) == _safe_error(unknown)
    assert missing_header.status_code == 404
    _assert_private(missing_header)
    _assert_private(unknown)


def test_cross_session_reference_is_indistinguishable_from_missing(
    client: TestClient,
) -> None:
    owner_id, _owner_session = _analyze(client)
    _other_id, other_session = _analyze(client)
    cross_session = client.post(
        f"/api/v1/analyses/{owner_id}/investigator",
        headers=_headers(other_session),
    )
    missing = client.post(
        f"/api/v1/analyses/{uuid4()}/investigator",
        headers=_headers(other_session),
    )

    assert _safe_error(cross_session) == _safe_error(missing)
    assert cross_session.status_code == 404
    _assert_private(cross_session)


def test_expired_check_cannot_be_answered_and_looks_missing() -> None:
    now = [10.0]
    store = AnalysisReferenceStore(ttl_seconds=1, clock=lambda: now[0])
    with _custom_client(store) as client:
        analysis_id, session = _analyze(client)
        check = client.get(
            f"/api/v1/analyses/{analysis_id}/knowledge-check",
            headers=_headers(session),
        ).json()
        now[0] = 11.0
        expired = client.post(
            f"/api/v1/analyses/{analysis_id}/knowledge-check/answer",
            headers=_headers(session),
            json={
                "check_id": check["check_id"],
                "selected_answer_id": "host",
            },
        )
        missing = client.post(
            f"/api/v1/analyses/{uuid4()}/knowledge-check/answer",
            headers=_headers(session),
            json={
                "check_id": check["check_id"],
                "selected_answer_id": "host",
            },
        )

    assert _safe_error(expired) == _safe_error(missing)
    assert expired.status_code == 404
    _assert_private(expired)


def test_evicted_check_cannot_be_answered_and_looks_missing() -> None:
    store = AnalysisReferenceStore(capacity=1)
    with _custom_client(store) as client:
        first_id, session = _analyze(client)
        check = client.get(
            f"/api/v1/analyses/{first_id}/knowledge-check",
            headers=_headers(session),
        ).json()
        _second_id, same_session = _analyze(
            client,
            session=session,
            url="https://example.org/second",
        )
        evicted = client.post(
            f"/api/v1/analyses/{first_id}/knowledge-check/answer",
            headers=_headers(same_session),
            json={
                "check_id": check["check_id"],
                "selected_answer_id": "host",
            },
        )
        missing = client.post(
            f"/api/v1/analyses/{uuid4()}/knowledge-check/answer",
            headers=_headers(same_session),
            json={
                "check_id": check["check_id"],
                "selected_answer_id": "host",
            },
        )

    assert _safe_error(evicted) == _safe_error(missing)
    assert evicted.status_code == 404
    _assert_private(evicted)


def test_analysis_references_and_session_tokens_are_redacted_from_logs(
    client: TestClient,
    caplog: pytest.LogCaptureFixture,
) -> None:
    analysis_id, session = _analyze(client)
    response = client.post(
        f"/api/v1/analyses/{analysis_id}/investigator",
        headers=_headers(session),
    )

    assert response.status_code == 200
    assert analysis_id not in caplog.text
    assert session not in caplog.text
    assert any(
        getattr(record, "path", None) == "/api/v1/analyses/{resource_id}/investigator"
        for record in caplog.records
    )


def test_public_learn_list_and_detail_use_separate_cache_policy(
    client: TestClient,
) -> None:
    listing = client.get("/api/v1/learn/topics")

    assert listing.status_code == 200
    assert listing.headers["cache-control"] == PUBLIC_LEARN_CACHE_CONTROL
    assert "pragma" not in listing.headers
    assert len(listing.json()["topics"]) == 6
    topic_ids = {topic["topic_id"] for topic in listing.json()["topics"]}
    assert topic_ids == {
        "understanding_url_structure",
        "registered_domains_and_subdomains",
        "qr_code_risks",
        "urgency_and_social_engineering",
        "credential_and_code_requests",
        "safe_independent_verification",
    }

    detail = client.get("/api/v1/learn/topics/understanding_url_structure")
    assert detail.status_code == 200
    assert detail.headers["cache-control"] == PUBLIC_LEARN_CACHE_CONTROL
    assert detail.json()["topic"]["warning_signs"]
    assert detail.json()["topic"]["safer_action"]
    assert "http://" not in detail.text
    assert "https://" not in detail.text
    assert "](" not in detail.text


def test_missing_public_learn_topic_has_short_public_cache(client: TestClient) -> None:
    response = client.get("/api/v1/learn/topics/not_a_topic")

    assert response.status_code == 404
    assert response.headers["cache-control"] == PUBLIC_LEARN_NOT_FOUND_CACHE_CONTROL
    assert response.json()["error"]["code"] == "learn_topic_not_found"
    assert (
        TEMPORARY_SESSION_HEADER.lower() not in response.headers.get("vary", "").lower()
    )

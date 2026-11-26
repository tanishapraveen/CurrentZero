"""Human-review regressions: teach the actual clue, never a broader unrelated topic."""

import pytest
from fastapi.testclient import TestClient

from security_analyzer_v1.education.evidence_questions import evidence_question
from security_analyzer_v1.education.references import TEMPORARY_SESSION_HEADER


@pytest.mark.parametrize("kind", ["email", "sms"])
@pytest.mark.parametrize(
    "body,key,correct",
    [
        ("Please send your password.", "message_credential_request", "choice_1"),
        (
            "Send me the verification code.",
            "message_verification_code_request",
            "choice_3",
        ),
    ],
)
def test_actual_request_selects_taught_question_and_server_grades_it(
    client: TestClient,
    kind: str,
    body: str,
    key: str,
    correct: str,
) -> None:
    response = client.post(
        "/api/v1/analyses/message", json={"message_type": kind, "body": body}
    )
    assert response.status_code == 200
    headers = {TEMPORARY_SESSION_HEADER: response.headers[TEMPORARY_SESSION_HEADER]}
    analysis_id = response.json()["analysis_id"]
    check = client.get(
        f"/api/v1/analyses/{analysis_id}/knowledge-check", headers=headers
    ).json()
    assert check["check_id"] == f"check_v2_{key}"
    assert check["evidence_ids"] == [key]
    if key == "message_credential_request":
        assert "code" not in check["question"]
    for option in check["options"]:
        answered = client.post(
            f"/api/v1/analyses/{analysis_id}/knowledge-check/answer",
            headers=headers,
            json={
                "check_id": check["check_id"],
                "selected_answer_id": option["answer_id"],
            },
        )
        assert answered.status_code == 200
        assert answered.json()["correct"] is (option["answer_id"] == correct)
        assert answered.json()["correct_answer_id"] == correct
    # Original analysis is unaffected by education requests.
    assert response.json()["model_version"].startswith("development-")


@pytest.mark.parametrize(
    "key",
    [
        "https_transport",
        "encoded_characters",
        "url_userinfo_deception",
        "many_subdomains",
        "brand_domain_mismatch",
        "registered_domain_identified",
        "known_url_shortener",
        "qr_content_classified",
        "message_credential_request",
        "message_verification_code_request",
        "message_urgency",
        "message_threat",
        "message_impersonation",
        "message_payment_request",
        "message_personal_information_request",
        "message_no_sensitive_action_detected",
        "message_no_manipulation_detected",
    ],
)
def test_reviewed_question_options_are_unique_and_have_one_authoritative_answer(
    key: str,
) -> None:
    question = evidence_question(key)
    assert question is not None
    name, template = question
    assert name == key
    assert len(set(option.text for option in template.options)) == 3
    assert (
        sum(
            option.answer_id == template.correct_answer_id
            for option in template.options
        )
        == 1
    )
    assert template.answer_explanation


def test_screenshot_reuses_concept_and_unknown_evidence_has_no_quiz() -> None:
    assert evidence_question("screenshot_credential_request") == evidence_question(
        "message_credential_request"
    )
    assert evidence_question("unreviewed_new_rule") is None

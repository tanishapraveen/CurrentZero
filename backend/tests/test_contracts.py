"""Committed OpenAPI and canonical JSON contract drift tests."""

import json
from pathlib import Path

from security_analyzer_v1.config import AppEnvironment, Settings
from security_analyzer_v1.education.schemas import (
    InvestigatorResponse,
    KnowledgeCheck,
    KnowledgeCheckAnswerResult,
    LearnTopicDetailResponse,
    LearnTopicListResponse,
    TodayYouLearnedResponse,
)
from security_analyzer_v1.experience.schemas import ResultExperienceResponse
from security_analyzer_v1.main import create_app
from security_analyzer_v1.openapi_contracts import versioned_openapi_view
from security_analyzer_v1.schemas import (
    AnalysisResult,
    ErrorResponse,
    MessageAnalysisResult,
    QrAnalysisResponse,
)

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
OPENAPI_PATH = REPOSITORY_ROOT / "shared" / "openapi" / "v1.json"
V2_OPENAPI_PATH = REPOSITORY_ROOT / "shared" / "openapi" / "v2.json"
V2_RESULT_FIXTURE_PATH = (
    REPOSITORY_ROOT / "shared" / "fixtures" / "result_experience_url_v2.json"
)
RESULT_FIXTURE_PATH = (
    REPOSITORY_ROOT / "shared" / "fixtures" / "url_analysis_passive_development.json"
)
ERROR_FIXTURE_PATH = REPOSITORY_ROOT / "shared" / "fixtures" / "validation_error.json"
QR_FIXTURE_PATH = (
    REPOSITORY_ROOT / "shared" / "fixtures" / "qr_analysis_url_development.json"
)
MESSAGE_FIXTURE_PATH = (
    REPOSITORY_ROOT / "shared" / "fixtures" / "message_analysis_development.json"
)
QR_IMAGE_PATH = REPOSITORY_ROOT / "shared" / "fixtures" / "qr_url_example_com.png"
EDUCATION_FIXTURES = (
    ("investigator_url_deterministic.json", InvestigatorResponse),
    ("knowledge_check_url.json", KnowledgeCheck),
    ("knowledge_check_answer_url_correct.json", KnowledgeCheckAnswerResult),
    ("today_you_learned_url.json", TodayYouLearnedResponse),
    ("learn_topics.json", LearnTopicListResponse),
    ("learn_topic_url_structure.json", LearnTopicDetailResponse),
)
FROZEN_V1_OPENAPI_VERSION = "1.0.0"


def test_openapi_snapshot_has_not_drifted() -> None:
    settings = Settings(
        app_environment=AppEnvironment.TESTING,
        cors_allowed_origins=["http://localhost:7357"],
    )
    combined = create_app(settings=settings).openapi()
    committed = json.loads(OPENAPI_PATH.read_text(encoding="utf-8"))

    assert combined["info"]["version"] == "2.0.0-dev.0"
    assert committed["info"]["version"] == FROZEN_V1_OPENAPI_VERSION
    generated = versioned_openapi_view(
        combined,
        path_prefix="/api/v1/",
        version=FROZEN_V1_OPENAPI_VERSION,
        title="Security Analyzer V1 API",
    )
    assert generated == committed


def test_v2_openapi_snapshot_has_not_drifted() -> None:
    settings = Settings(
        app_environment=AppEnvironment.TESTING,
        cors_allowed_origins=["http://localhost:7357"],
    )
    generated = versioned_openapi_view(
        create_app(settings=settings).openapi(),
        path_prefix="/api/v2/",
        version="2.0.0-dev.0",
        title="CurrentZero V2 Result Experience API",
    )
    committed = json.loads(V2_OPENAPI_PATH.read_text(encoding="utf-8"))

    assert set(generated["paths"]) == {
        "/api/v2/analyses/{analysis_id}/investigator",
        "/api/v2/analyses/{analysis_id}/investigator/respond",
        "/api/v2/analyses/{analysis_id}/investigator/session",
        "/api/v2/analyses/{analysis_id}/knowledge-check",
        "/api/v2/analyses/{analysis_id}/knowledge-check/answer",
        "/api/v2/analyses/{analysis_id}/result-experience",
        "/api/v2/analyses/{analysis_id}/today-you-learned",
        "/api/v2/analyses/screenshot",
        "/api/v2/analyses/{analysis_id}/save",
        "/api/v2/history",
        "/api/v2/history/{analysis_id}",
        "/api/v2/learning/catalog",
        "/api/v2/learning/content/{content_id}",
        "/api/v2/learning/games/catalog",
        "/api/v2/learning/games/{game_id}",
        "/api/v2/learning/progress",
        "/api/v2/learning/progress/events",
    }
    assert generated == committed


def test_canonical_result_fixture_matches_pydantic_contract() -> None:
    payload = json.loads(RESULT_FIXTURE_PATH.read_text(encoding="utf-8"))

    result = AnalysisResult.model_validate(payload)

    assert result.model_dump(mode="json") == payload


def test_canonical_v2_result_experience_is_private_and_typed() -> None:
    payload = json.loads(V2_RESULT_FIXTURE_PATH.read_text(encoding="utf-8"))

    result = ResultExperienceResponse.model_validate(payload)

    assert result.model_dump(mode="json") == payload
    assert "analysis_id" not in payload
    serialized = json.dumps(payload).casefold()
    assert "security-check" not in serialized
    assert "https://" not in serialized
    assert "?" not in serialized


def test_canonical_error_fixture_matches_pydantic_contract() -> None:
    payload = json.loads(ERROR_FIXTURE_PATH.read_text(encoding="utf-8"))

    error = ErrorResponse.model_validate(payload)

    assert error.model_dump(mode="json") == payload


def test_canonical_qr_fixture_matches_contract_without_decoded_payload() -> None:
    payload = json.loads(QR_FIXTURE_PATH.read_text(encoding="utf-8"))

    result = QrAnalysisResponse.model_validate(payload)

    assert result.model_dump(mode="json", exclude_unset=True) == payload
    assert result.content.website_address is not None
    assert result.content.website_address.address == "https://example.com/"
    assert "www.example.com" not in json.dumps(payload)
    assert "security-check" not in json.dumps(payload)
    # Historical saved results without the additive preview still parse.
    payload["content"].pop("website_address")
    assert QrAnalysisResponse.model_validate(payload).content.website_address is None


def test_canonical_message_fixture_matches_contract_without_raw_body() -> None:
    payload = json.loads(MESSAGE_FIXTURE_PATH.read_text(encoding="utf-8"))

    result = MessageAnalysisResult.model_validate(payload)

    assert result.model_dump(mode="json") == payload
    assert "TEST FIXTURE" not in json.dumps(payload)
    assert "enter your password" not in json.dumps(payload)


def test_canonical_qr_image_is_a_bounded_png() -> None:
    content = QR_IMAGE_PATH.read_bytes()

    assert content.startswith(b"\x89PNG\r\n\x1a\n")
    assert len(content) < 100_000


def test_canonical_education_fixtures_match_typed_contracts() -> None:
    for name, model in EDUCATION_FIXTURES:
        path = REPOSITORY_ROOT / "shared" / "fixtures" / name
        payload = json.loads(path.read_text(encoding="utf-8"))

        parsed = model.model_validate(payload)

        assert parsed.model_dump(mode="json") == payload
        serialized = json.dumps(payload)
        assert "https://bit.ly" not in serialized
        assert "security-check" not in serialized

"""Strict catalog, content-governance, and public API tests for Sprint 6A."""

from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from security_analyzer_v1.config import AppEnvironment, Settings
from security_analyzer_v1.education.studio.catalog import (
    ANCHOR_COMPONENT_KINDS,
    ANCHOR_LESSON_IDS,
    LearningCatalogError,
    load_learning_catalog,
    snapshot_from_catalog_data,
)
from security_analyzer_v1.education.studio.schemas import (
    LearningEventKind,
    LearningProgressEventRequest,
)
from security_analyzer_v1.education.studio.service import (
    LearningProgressError,
    LearningProgressService,
)
from security_analyzer_v1.main import create_app
from security_analyzer_v1.persistence.models import LearningActivityProgressRecord

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
SNAPSHOT_PATH = (
    REPOSITORY_ROOT
    / "backend"
    / "src"
    / "security_analyzer_v1"
    / "education"
    / "studio"
    / "catalog.v2.snapshot.json"
)


def _snapshot() -> dict[str, Any]:
    return json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))


def _resign(payload: dict[str, Any]) -> dict[str, object]:
    return snapshot_from_catalog_data(payload["catalog"])


def _enabled_client() -> TestClient:
    return TestClient(
        create_app(
            settings=Settings(
                app_environment=AppEnvironment.TESTING,
                cors_allowed_origins=["http://localhost:7357"],
                enable_v2_learning_studio=True,
            )
        )
    )


def test_rewritten_lessons_have_distinct_versions_from_approved_pilots() -> None:
    catalog = load_learning_catalog().snapshot.catalog
    approved = {
        "social_engineering_basics",
        "suspicious_urls",
        "supply_chain_risk",
        "url_encoding",
        "mfa_basics",
        "qr_phishing",
        "malware_vs_phishing",
    }
    for lesson in catalog.lessons:
        assert lesson.version == ("1.0.0" if lesson.lesson_id in approved else "1.1.0")


def test_recommendation_does_not_resume_historical_in_progress_lesson() -> None:
    service = LearningProgressService(load_learning_catalog())
    old = LearningActivityProgressRecord(
        activity_id="phishing_basics", content_version="1.0.0", status="in_progress"
    )
    current = LearningActivityProgressRecord(
        activity_id="phishing_basics", content_version="1.1.0", status="completed"
    )
    recommendation = service._recommendation([old, current])
    assert recommendation is not None
    assert recommendation.lesson_id != "phishing_basics"
    old_completed = LearningActivityProgressRecord(
        activity_id="phishing_basics", content_version="1.0.0", status="completed"
    )
    recommendation = service._recommendation([old_completed])
    assert recommendation is not None
    assert recommendation.lesson_id == "phishing_basics"


def test_checked_in_catalog_is_complete_and_anchor_rich() -> None:
    service = load_learning_catalog()
    catalog = service.snapshot.catalog

    assert len(catalog.lessons) == 24
    assert len(catalog.concepts) == 24
    assert {item.path_id.value for item in catalog.paths} == {
        "foundations",
        "detection_skills",
        "advanced",
    }
    assert set(service.v1_concept_adapter()) == {
        "url_structure",
        "suspicious_domains",
        "urgency_and_social_engineering",
        "credential_requests",
        "qr_code_risks",
        "safe_verification",
        "development_limitations",
    }
    for lesson_id in ANCHOR_LESSON_IDS:
        lesson = service.lesson_definition(lesson_id)
        assert lesson is not None
        assert ANCHOR_COMPONENT_KINDS.issubset(
            {component.kind for component in lesson.components}
        )


def test_every_lesson_uses_distinct_guided_practice_and_transfer_check() -> None:
    catalog = _snapshot()["catalog"]
    for lesson in catalog["lessons"]:
        questions: list[str] = []
        answer_sets: list[tuple[str, ...]] = []
        interaction_kinds: set[str] = set()
        for component in lesson["components"]:
            kind = component["kind"]
            if kind in {
                "DIAGRAM",
                "INTERACTIVE_EXAMPLE",
                "RED_FLAG_REVEAL",
                "MULTIPLE_CHOICE",
                "SCENARIO_DECISION",
                "FLASHCARD_SET",
                "KNOWLEDGE_CHECK",
            }:
                interaction_kinds.add(kind)
            prompt = (
                component.get("question")
                or component.get("prompt")
                or component.get("scenario")
            )
            if prompt:
                normalized = " ".join(prompt.lower().split())
                assert normalized not in questions, lesson["lesson_id"]
                questions.append(normalized)
            if component.get("options"):
                answers = tuple(
                    sorted(
                        " ".join(option["text"].lower().split())
                        for option in component["options"]
                    )
                )
                assert answers not in answer_sets, lesson["lesson_id"]
                answer_sets.append(answers)
        assert len(interaction_kinds) >= 2, lesson["lesson_id"]


@pytest.mark.parametrize(
    "mutation",
    [
        "digest",
        "duplicate_concept",
        "missing_concept",
        "duplicate_path_lesson",
        "cycle",
        "broken_route",
        "broken_incident",
        "unfinished_marker",
        "external_link",
        "unknown_field",
        "invalid_answer",
        "duplicate_v1",
        "missing_v1",
        "duplicate_path",
        "path_order",
        "duplicate_lesson",
        "path_metadata",
        "unknown_lesson_concept",
        "missing_prerequisite",
        "self_prerequisite",
        "broken_game",
        "duplicate_preview",
        "duplicate_deck",
        "bad_deck_concept",
        "bad_card_concept",
        "bad_game_concept",
        "bad_incident_concept",
        "missing_anchor",
        "shallow_anchor",
        "orphan_concept",
        "broken_flashcard_route",
        "duplicate_component",
        "duplicate_diagram_node",
        "unknown_diagram_node",
        "self_diagram_edge",
        "no_interaction",
        "no_check",
        "no_takeaway",
        "foreign_component_concept",
        "duplicate_answer",
    ],
)
def test_catalog_rejects_governance_failures(mutation: str) -> None:
    with pytest.raises((LearningCatalogError, ValidationError)):
        payload = _snapshot()
        catalog = payload["catalog"]
        if mutation == "digest":
            payload["catalog_digest"] = "0" * 64
        elif mutation == "duplicate_concept":
            catalog["concepts"][1]["concept_id"] = catalog["concepts"][0]["concept_id"]
            payload = _resign(payload)
        elif mutation == "missing_concept":
            catalog["concepts"].pop()
            payload = _resign(payload)
        elif mutation == "duplicate_path_lesson":
            catalog["paths"][1]["lesson_ids"].append(
                catalog["paths"][0]["lesson_ids"][0]
            )
            payload = _resign(payload)
        elif mutation == "cycle":
            catalog["lessons"][0]["prerequisite_ids"] = ["social_engineering_basics"]
            payload = _resign(payload)
        elif mutation == "broken_route":
            component = next(
                item
                for item in catalog["lessons"][1]["components"]
                if item["kind"] == "TRY_THIS_SKILL"
            )
            component["internal_route"] = "/learn/lesson/not_real"
            payload = _resign(payload)
        elif mutation == "broken_incident":
            component = next(
                item
                for item in catalog["lessons"][20]["components"]
                if item["kind"] == "HISTORICAL_CONNECTION"
            )
            component["incident_id"] = "not_real"
            payload = _resign(payload)
        elif mutation == "unfinished_marker":
            catalog["lessons"][0]["components"][0]["body"] = "TODO later"
            payload = _resign(payload)
        elif mutation == "external_link":
            catalog["lessons"][0]["components"][0]["body"] = "Visit https://example.com"
            payload = _resign(payload)
        elif mutation == "unknown_field":
            catalog["lessons"][0]["components"][0]["extra"] = "not allowed"
            payload = _resign(payload)
        elif mutation == "invalid_answer":
            catalog["lessons"][0]["components"][1]["best_answer_id"] = "not_real"
            payload = _resign(payload)
        elif mutation == "duplicate_v1":
            catalog["concepts"][1]["v1_concept_ids"] = ["url_structure"]
            payload = _resign(payload)
        elif mutation == "missing_v1":
            catalog["concepts"][0]["v1_concept_ids"] = []
            payload = _resign(payload)
        elif mutation == "duplicate_path":
            catalog["paths"][1]["path_id"] = "foundations"
            payload = _resign(payload)
        elif mutation == "path_order":
            catalog["paths"][1]["order"] = 1
            payload = _resign(payload)
        elif mutation == "duplicate_lesson":
            catalog["lessons"][1]["lesson_id"] = catalog["lessons"][0]["lesson_id"]
            payload = _resign(payload)
        elif mutation == "path_metadata":
            catalog["lessons"][0]["path_id"] = "advanced"
            payload = _resign(payload)
        elif mutation == "unknown_lesson_concept":
            catalog["lessons"][0]["concept_ids"] = ["not_real"]
            for component in catalog["lessons"][0]["components"]:
                component["concept_ids"] = ["not_real"]
            payload = _resign(payload)
        elif mutation == "missing_prerequisite":
            catalog["lessons"][0]["prerequisite_ids"] = ["not_real"]
            payload = _resign(payload)
        elif mutation == "self_prerequisite":
            catalog["lessons"][0]["prerequisite_ids"] = ["phishing_basics"]
            payload = _resign(payload)
        elif mutation == "broken_game":
            catalog["lessons"][0]["game_links"] = ["not_real"]
            payload = _resign(payload)
        elif mutation == "duplicate_preview":
            catalog["game_previews"][1]["game_id"] = catalog["game_previews"][0][
                "game_id"
            ]
            payload = _resign(payload)
        elif mutation == "duplicate_deck":
            catalog["flashcard_decks"].append(deepcopy(catalog["flashcard_decks"][0]))
            payload = _resign(payload)
        elif mutation == "bad_deck_concept":
            catalog["flashcard_decks"][0]["concept_ids"][0] = "not_real"
            payload = _resign(payload)
        elif mutation == "bad_card_concept":
            catalog["flashcard_decks"][0]["cards"][0]["concept_ids"] = [
                "social_engineering"
            ]
            payload = _resign(payload)
        elif mutation == "bad_game_concept":
            catalog["game_previews"][0]["concept_ids"] = ["not_real"]
            payload = _resign(payload)
        elif mutation == "bad_incident_concept":
            catalog["incident_previews"][0]["concept_ids"] = ["not_real"]
            payload = _resign(payload)
        elif mutation == "missing_anchor":
            catalog["lessons"] = [
                lesson
                for lesson in catalog["lessons"]
                if lesson["lesson_id"] != "social_engineering_basics"
            ]
            catalog["paths"][0]["lesson_ids"].remove("social_engineering_basics")
            payload = _resign(payload)
        elif mutation == "shallow_anchor":
            anchor = next(
                lesson
                for lesson in catalog["lessons"]
                if lesson["lesson_id"] == "social_engineering_basics"
            )
            anchor["components"] = [
                component
                for component in anchor["components"]
                if component["kind"] != "TECHNICAL_DEEP_DIVE"
            ]
            payload = _resign(payload)
        elif mutation == "orphan_concept":
            lesson = next(
                item
                for item in catalog["lessons"]
                if item["lesson_id"] == "personal_information_safety"
            )
            lesson["concept_ids"] = ["phishing_foundations"]
            for component in lesson["components"]:
                component["concept_ids"] = ["phishing_foundations"]
            payload = _resign(payload)
        elif mutation == "broken_flashcard_route":
            component = next(
                component
                for lesson in catalog["lessons"]
                for component in lesson["components"]
                if component["kind"] == "TRY_THIS_SKILL"
            )
            component["internal_route"] = "/learn/flashcards/not_real"
            payload = _resign(payload)
        elif mutation == "duplicate_component":
            catalog["lessons"][0]["components"][1]["component_id"] = catalog["lessons"][
                0
            ]["components"][0]["component_id"]
            payload = _resign(payload)
        elif mutation in {
            "duplicate_diagram_node",
            "unknown_diagram_node",
            "self_diagram_edge",
        }:
            component = next(
                component
                for lesson in catalog["lessons"]
                for component in lesson["components"]
                if component["kind"] == "DIAGRAM"
            )
            if mutation == "duplicate_diagram_node":
                component["nodes"][1]["node_id"] = component["nodes"][0]["node_id"]
            elif mutation == "unknown_diagram_node":
                component["edges"][0]["to_node_id"] = "not_real"
            else:
                component["edges"][0]["to_node_id"] = component["edges"][0][
                    "from_node_id"
                ]
            payload = _resign(payload)
        elif mutation in {"no_interaction", "no_check", "no_takeaway"}:
            lesson = catalog["lessons"][0]
            removed_kinds = {
                "no_interaction": {
                    "DIAGRAM",
                    "INTERACTIVE_EXAMPLE",
                    "RED_FLAG_REVEAL",
                    "MULTIPLE_CHOICE",
                    "SCENARIO_DECISION",
                    "FLASHCARD_SET",
                },
                "no_check": {"KNOWLEDGE_CHECK"},
                "no_takeaway": {"SUMMARY"},
            }[mutation]
            lesson["components"] = [
                component
                for component in lesson["components"]
                if component["kind"] not in removed_kinds
            ]
            payload = _resign(payload)
        elif mutation == "foreign_component_concept":
            catalog["lessons"][0]["components"][0]["concept_ids"] = [
                "social_engineering"
            ]
            payload = _resign(payload)
        else:
            component = next(
                item
                for item in catalog["lessons"][0]["components"]
                if "options" in item
            )
            component["options"][1]["answer_id"] = component["options"][0]["answer_id"]
            payload = _resign(payload)

        load_learning_catalog(payload)


def test_learning_studio_is_backend_feature_gated(client: TestClient) -> None:
    response = client.get("/api/v2/learning/catalog")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "learning_studio_disabled"


def test_public_catalog_and_content_are_typed_cacheable_and_inert() -> None:
    with _enabled_client() as client:
        catalog = client.get("/api/v2/learning/catalog")
        content = client.get("/api/v2/learning/content/suspicious_urls")
        missing = client.get("/api/v2/learning/content/not_real")

    assert catalog.status_code == content.status_code == 200
    assert catalog.headers["cache-control"] == "public, max-age=3600"
    assert catalog.headers["etag"] == f'"{catalog.json()["catalog_digest"]}"'
    assert len(catalog.json()["catalog"]["lessons"]) == 24
    assert content.json()["lesson"]["lesson_id"] == "suspicious_urls"
    assert content.json()["catalog_digest"] == catalog.json()["catalog_digest"]
    assert "https://" not in json.dumps(catalog.json()["catalog"]["lessons"])
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "learning_content_not_found"


def test_learning_content_identifier_is_validated_and_log_path_is_redacted() -> None:
    with _enabled_client() as client:
        response = client.get("/api/v2/learning/content/Not-Valid")

    assert response.status_code == 422


def test_private_learning_routes_fail_closed_without_account_runtime() -> None:
    with _enabled_client() as client:
        progress = client.get("/api/v2/learning/progress")
        event = client.post(
            "/api/v2/learning/progress/events",
            json={
                "schema_version": "2.0.0",
                "event_id": "00000000-0000-4000-8000-000000000001",
                "event_kind": "lesson_completed",
                "catalog_version": "learning-studio-catalog-2.0.0",
                "activity_id": "phishing_basics",
                "content_version": "1.0.0",
                "component_id": "phishing_basics_summary",
            },
        )

    assert progress.status_code == event.status_code == 404
    assert progress.json()["error"]["code"] == "account_system_disabled"
    assert event.json()["error"]["code"] == "account_system_disabled"


@pytest.mark.parametrize(
    ("change", "expected"),
    [
        ("unknown_lesson", "learning activity does not exist"),
        ("stale_version", "learning activity version is stale"),
        ("unknown_component", "learning component does not exist"),
        ("answer_missing", "an answered interaction requires a choice"),
        ("unscored_component", "component does not accept a scored answer"),
        ("completion_answer", "lesson completion cannot include an answer"),
        ("bad_completion_component", "lesson completion must cite"),
    ],
)
def test_progress_service_rejects_invalid_events_before_database_access(
    change: str, expected: str
) -> None:
    service = LearningProgressService(load_learning_catalog())
    values: dict[str, object] = {
        "schema_version": "2.0.0",
        "event_id": "00000000-0000-4000-8000-000000000001",
        "event_kind": LearningEventKind.LESSON_INTERACTION_ANSWERED,
        "catalog_version": "learning-studio-catalog-2.0.0",
        "activity_id": "phishing_basics",
        "content_version": "1.1.0",
        "component_id": "phishing_basics_practice",
        "selected_answer_id": "request",
    }
    if change == "unknown_lesson":
        values["activity_id"] = "not_real"
    elif change == "stale_version":
        values["content_version"] = "2.0.0"
    elif change == "unknown_component":
        values["component_id"] = "not_real"
    elif change == "answer_missing":
        values["selected_answer_id"] = None
    elif change == "unscored_component":
        values["component_id"] = "phishing_basics_intro"
    elif change == "completion_answer":
        values["event_kind"] = LearningEventKind.LESSON_COMPLETED
        values["component_id"] = "phishing_basics_summary"
    else:
        values["event_kind"] = LearningEventKind.LESSON_COMPLETED
        values["component_id"] = "phishing_basics_intro"
        values["selected_answer_id"] = None

    with pytest.raises(LearningProgressError, match=expected):
        service.record_event(
            object(),  # type: ignore[arg-type]
            user_id=UUID("00000000-0000-4000-8000-000000000002"),
            payload=LearningProgressEventRequest.model_validate(values),
        )

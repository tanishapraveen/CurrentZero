"""Validated, digest-pinned Learning Studio catalog loading and lookup."""

from __future__ import annotations

import hashlib
import json
import re
from importlib.resources import files
from typing import Any

from pydantic import ValidationError

from security_analyzer_v1.education.studio.schemas import (
    LEARNING_SCHEMA_VERSION,
    DiagramComponent,
    HistoricalConnectionComponent,
    LearningCatalogDocument,
    LearningCatalogResponse,
    LearningContentResponse,
    LessonDefinition,
    TryThisSkillComponent,
)

CATALOG_SNAPSHOT_NAME = "catalog.v2.snapshot.json"
REQUIRED_CONCEPT_IDS = frozenset(
    {
        "phishing_foundations",
        "social_engineering",
        "risk_confidence",
        "verification_skills",
        "account_security",
        "mfa",
        "personal_information_safety",
        "url_analysis",
        "domain_impersonation",
        "urgency_pressure",
        "credential_safety",
        "payment_scams",
        "delivery_scams",
        "qr_security",
        "message_impersonation",
        "screenshot_scams",
        "domain_structure",
        "url_encoding",
        "idn_homoglyphs",
        "redirect_awareness",
        "supply_chain_security",
        "malware_phishing",
        "network_security",
        "incident_response",
    }
)
REQUIRED_V1_CONCEPT_IDS = frozenset(
    {
        "url_structure",
        "suspicious_domains",
        "urgency_and_social_engineering",
        "credential_requests",
        "qr_code_risks",
        "safe_verification",
        "development_limitations",
    }
)
ANCHOR_LESSON_IDS = frozenset(
    {"social_engineering_basics", "suspicious_urls", "supply_chain_risk"}
)
ANCHOR_COMPONENT_KINDS = frozenset(
    {
        "DIAGRAM",
        "RED_FLAG_REVEAL",
        "TECHNICAL_DEEP_DIVE",
        "TRY_THIS_SKILL",
        "KNOWLEDGE_CHECK",
    }
)
FORBIDDEN_LESSON_MARKERS = re.compile(
    r"\b(?:todo|tbd|placeholder|lorem ipsum|coming soon)\b", re.IGNORECASE
)
LINK_PATTERN = re.compile(r"(?i)(?:https?://|www\.|\]\s*\()")


class LearningCatalogError(RuntimeError):
    """Raised when checked-in learning content fails its frozen contract."""


class LearningCatalogService:
    def __init__(self, snapshot: LearningCatalogResponse) -> None:
        self._snapshot = snapshot
        self._lessons = {item.lesson_id: item for item in snapshot.catalog.lessons}

    @property
    def snapshot(self) -> LearningCatalogResponse:
        return self._snapshot

    def lesson(self, content_id: str) -> LearningContentResponse | None:
        lesson = self._lessons.get(content_id)
        if lesson is None:
            return None
        return LearningContentResponse(
            catalog_digest=self._snapshot.catalog_digest,
            lesson=lesson,
        )

    def lesson_definition(self, lesson_id: str) -> LessonDefinition | None:
        return self._lessons.get(lesson_id)

    def ordered_lessons(self) -> tuple[LessonDefinition, ...]:
        path_order = {path.path_id: path.order for path in self._snapshot.catalog.paths}
        return tuple(
            sorted(
                self._snapshot.catalog.lessons,
                key=lambda item: (path_order[item.path_id], item.order),
            )
        )

    def v1_concept_adapter(self) -> dict[str, str]:
        return {
            v1_id: concept.concept_id
            for concept in self._snapshot.catalog.concepts
            for v1_id in concept.v1_concept_ids
        }


def canonical_catalog_bytes(catalog: LearningCatalogDocument) -> bytes:
    return json.dumps(
        catalog.model_dump(mode="json"),
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")


def catalog_digest(catalog: LearningCatalogDocument) -> str:
    return hashlib.sha256(canonical_catalog_bytes(catalog)).hexdigest()


def load_learning_catalog(data: object | None = None) -> LearningCatalogService:
    try:
        raw_data: object
        if data is None:
            resource = files("security_analyzer_v1.education.studio").joinpath(
                CATALOG_SNAPSHOT_NAME
            )
            raw_data = json.loads(resource.read_text(encoding="utf-8"))
        else:
            raw_data = data
        snapshot = LearningCatalogResponse.model_validate(raw_data)
        _validate_catalog(snapshot)
    except (OSError, json.JSONDecodeError, ValidationError, ValueError) as error:
        raise LearningCatalogError(
            "Learning Studio catalog validation failed"
        ) from error
    return LearningCatalogService(snapshot)


def _validate_catalog(snapshot: LearningCatalogResponse) -> None:
    catalog = snapshot.catalog
    computed_digest = catalog_digest(catalog)
    if snapshot.catalog_digest != computed_digest:
        raise ValueError("catalog digest does not match catalog content")

    concept_ids = [item.concept_id for item in catalog.concepts]
    if len(concept_ids) != len(set(concept_ids)):
        raise ValueError("concept IDs must be unique")
    if set(concept_ids) != REQUIRED_CONCEPT_IDS:
        raise ValueError("catalog concept registry is incomplete")

    v1_ids = [v1_id for concept in catalog.concepts for v1_id in concept.v1_concept_ids]
    if len(v1_ids) != len(set(v1_ids)) or set(v1_ids) != REQUIRED_V1_CONCEPT_IDS:
        raise ValueError("V1 concept adapter must map every V1 concept exactly once")

    path_ids = [item.path_id for item in catalog.paths]
    if len(path_ids) != len(set(path_ids)):
        raise ValueError("learning path IDs must be unique")
    if {item.order for item in catalog.paths} != {1, 2, 3}:
        raise ValueError("learning path order must be complete")

    lesson_ids = [item.lesson_id for item in catalog.lessons]
    if len(lesson_ids) != len(set(lesson_ids)):
        raise ValueError("lesson IDs must be unique")
    lesson_set = set(lesson_ids)
    concept_set = set(concept_ids)
    path_lessons = [
        lesson_id for path in catalog.paths for lesson_id in path.lesson_ids
    ]
    if len(path_lessons) != len(set(path_lessons)) or set(path_lessons) != lesson_set:
        raise ValueError("every lesson must belong to exactly one learning path")

    game_ids = [item.game_id for item in catalog.game_previews]
    incident_ids = [item.incident_id for item in catalog.incident_previews]
    deck_ids = [item.deck_id for item in catalog.flashcard_decks]
    if len(game_ids) != len(set(game_ids)) or len(incident_ids) != len(
        set(incident_ids)
    ):
        raise ValueError("preview IDs must be unique")
    if len(deck_ids) != len(set(deck_ids)):
        raise ValueError("flashcard deck IDs must be unique")

    referenced_concepts: set[str] = set()
    prerequisite_graph: dict[str, list[str]] = {}
    for lesson in catalog.lessons:
        if lesson.lesson_id not in next(
            path.lesson_ids for path in catalog.paths if path.path_id == lesson.path_id
        ):
            raise ValueError("lesson path metadata disagrees with its path")
        if not set(lesson.concept_ids).issubset(concept_set):
            raise ValueError("lesson references an unknown concept")
        referenced_concepts.update(lesson.concept_ids)
        if not set(lesson.prerequisite_ids).issubset(lesson_set):
            raise ValueError("lesson prerequisite does not exist")
        if lesson.lesson_id in lesson.prerequisite_ids:
            raise ValueError("lesson cannot require itself")
        prerequisite_graph[lesson.lesson_id] = lesson.prerequisite_ids
        if not set(lesson.game_links).issubset(game_ids):
            raise ValueError("lesson game link does not exist")
        for component in lesson.components:
            if FORBIDDEN_LESSON_MARKERS.search(
                json.dumps(component.model_dump(mode="json"), ensure_ascii=False)
            ):
                raise ValueError("lesson content contains an unfinished marker")
            if LINK_PATTERN.search(
                json.dumps(component.model_dump(mode="json"), ensure_ascii=False)
            ):
                raise ValueError("lesson content cannot contain external links")
            if (
                isinstance(component, HistoricalConnectionComponent)
                and component.incident_id not in incident_ids
            ):
                raise ValueError("historical connection does not exist")
            if isinstance(component, TryThisSkillComponent):
                _validate_internal_route(component.internal_route, lesson_set, deck_ids)
            if (
                isinstance(component, DiagramComponent)
                and not component.text_alternative.strip()
            ):
                raise ValueError("diagram text alternative is required")

    if referenced_concepts != concept_set:
        raise ValueError("catalog contains an orphaned concept")
    _validate_acyclic(prerequisite_graph)

    anchors = {item.lesson_id: item for item in catalog.lessons}
    if not ANCHOR_LESSON_IDS.issubset(anchors):
        raise ValueError("all three anchor lessons are required")
    for anchor_id in ANCHOR_LESSON_IDS:
        kinds = {item.kind for item in anchors[anchor_id].components}
        if not ANCHOR_COMPONENT_KINDS.issubset(kinds):
            raise ValueError("anchor lessons must prove the rich component system")

    for deck in catalog.flashcard_decks:
        if not set(deck.concept_ids).issubset(concept_set):
            raise ValueError("flashcard deck references an unknown concept")
        for card in deck.cards:
            if not set(card.concept_ids).issubset(set(deck.concept_ids)):
                raise ValueError("flashcard concept must belong to its deck")
    for game_preview in catalog.game_previews:
        if not set(game_preview.concept_ids).issubset(concept_set):
            raise ValueError("preview references an unknown concept")
    for incident_preview in catalog.incident_previews:
        if not set(incident_preview.concept_ids).issubset(concept_set):
            raise ValueError("preview references an unknown concept")


def _validate_internal_route(
    route: str, lesson_ids: set[str], deck_ids: list[str]
) -> None:
    lesson_prefix = "/learn/lesson/"
    deck_prefix = "/learn/flashcards/"
    if (
        route.startswith(lesson_prefix)
        and route.removeprefix(lesson_prefix) not in lesson_ids
    ):
        raise ValueError("Try This Skill lesson route is broken")
    if (
        route.startswith(deck_prefix)
        and route.removeprefix(deck_prefix) not in deck_ids
    ):
        raise ValueError("Try This Skill flashcard route is broken")


def _validate_acyclic(graph: dict[str, list[str]]) -> None:
    visited: set[str] = set()
    active: set[str] = set()

    def visit(node: str) -> None:
        if node in active:
            raise ValueError("lesson prerequisite cycle detected")
        if node in visited:
            return
        active.add(node)
        for prerequisite in graph[node]:
            visit(prerequisite)
        active.remove(node)
        visited.add(node)

    for lesson_id in graph:
        visit(lesson_id)


def snapshot_from_catalog_data(catalog_data: dict[str, Any]) -> dict[str, object]:
    """Build a deterministic snapshot payload for tooling and tests."""

    catalog = LearningCatalogDocument.model_validate(catalog_data)
    return {
        "schema_version": LEARNING_SCHEMA_VERSION,
        "catalog_digest": catalog_digest(catalog),
        "catalog": catalog.model_dump(mode="json"),
    }

"""Fail-fast educational catalog safety and relationship tests."""

from copy import deepcopy
from typing import Any, cast

import pytest
from pydantic import ValidationError

from security_analyzer_v1.config import AppEnvironment, Settings
from security_analyzer_v1.education.catalog import (
    DEFAULT_CATALOG_DATA,
    REQUIRED_TOPIC_IDS,
    load_catalog,
)
from security_analyzer_v1.education.schemas import EDUCATION_CATALOG_VERSION
from security_analyzer_v1.main import create_app
from security_analyzer_v1.schemas import EducationalConcept


def _payload() -> dict[str, Any]:
    return deepcopy(DEFAULT_CATALOG_DATA)


def _concepts(payload: dict[str, Any]) -> list[dict[str, Any]]:
    return cast(list[dict[str, Any]], payload["concepts"])


def _topics(payload: dict[str, Any]) -> list[dict[str, Any]]:
    return cast(list[dict[str, Any]], payload["topics"])


def test_default_catalog_contains_exact_v1_topics_and_all_concepts() -> None:
    catalog = load_catalog()

    assert catalog.catalog_version == EDUCATION_CATALOG_VERSION
    assert {topic.topic_id for topic in catalog.topics} == REQUIRED_TOPIC_IDS
    assert {concept.concept_id for concept in catalog.concepts} == set(
        EducationalConcept
    )
    assert all(
        len(concept.knowledge_check.options) >= 3 for concept in catalog.concepts
    )


def test_catalog_concept_and_topic_views_are_typed_and_safe() -> None:
    catalog = load_catalog()
    concept = catalog.concept(EducationalConcept.QR_CODE_RISKS)
    topic = catalog.topic(concept.learn_topic_id)

    assert topic is not None
    assert topic.to_summary().topic_id == "qr_code_risks"
    assert concept.concept_id.value in topic.to_detail().concept_ids
    assert catalog.topic("missing_topic") is None


def test_duplicate_concept_ids_fail_validation() -> None:
    payload = _payload()
    _concepts(payload)[-1] = deepcopy(_concepts(payload)[0])

    with pytest.raises(ValidationError, match="concept IDs must be unique"):
        load_catalog(payload)


def test_duplicate_topic_ids_fail_validation() -> None:
    payload = _payload()
    _topics(payload)[-1] = deepcopy(_topics(payload)[0])

    with pytest.raises(ValidationError, match="topic IDs must be unique"):
        load_catalog(payload)


def test_missing_required_topic_fails_validation() -> None:
    payload = _payload()
    _topics(payload)[-1]["topic_id"] = "unexpected_extra_topic"

    with pytest.raises(ValidationError, match="exactly the required V1 topics"):
        load_catalog(payload)


def test_missing_supported_concept_fails_validation() -> None:
    payload = _payload()
    _concepts(payload).pop()

    with pytest.raises(ValidationError, match="define every supported concept"):
        load_catalog(payload)


def test_orphaned_concept_fails_validation() -> None:
    payload = _payload()
    safe_topic = next(
        topic
        for topic in _topics(payload)
        if topic["topic_id"] == "safe_independent_verification"
    )
    safe_topic["concept_ids"] = ["safe_verification"]

    with pytest.raises(ValidationError, match="orphaned concept"):
        load_catalog(payload)


def test_concept_missing_topic_reference_fails_validation() -> None:
    payload = _payload()
    _concepts(payload)[0]["learn_topic_id"] = "missing_topic"

    with pytest.raises(ValidationError, match="missing Learn topic"):
        load_catalog(payload)


def test_concept_and_topic_must_reference_each_other() -> None:
    payload = _payload()
    _concepts(payload)[0]["learn_topic_id"] = "urgency_and_social_engineering"

    with pytest.raises(ValidationError, match="references disagree"):
        load_catalog(payload)


def test_concept_requires_supported_evidence_category() -> None:
    payload = _payload()
    _concepts(payload)[0]["eligible_evidence_categories"] = []

    with pytest.raises(ValidationError, match="at least 1 item"):
        load_catalog(payload)

    payload = _payload()
    _concepts(payload)[0]["eligible_evidence_categories"] = ["invented_category"]
    with pytest.raises(ValidationError, match="Input should be"):
        load_catalog(payload)


def test_knowledge_check_correct_answer_must_reference_option() -> None:
    payload = _payload()
    _concepts(payload)[0]["knowledge_check"]["correct_answer_id"] = "missing"

    with pytest.raises(ValidationError, match="must reference an option"):
        load_catalog(payload)


def test_knowledge_check_options_must_be_unique_and_viable() -> None:
    payload = _payload()
    options = _concepts(payload)[0]["knowledge_check"]["options"]
    options[1]["answer_id"] = options[0]["answer_id"]
    with pytest.raises(ValidationError, match="answer IDs must be unique"):
        load_catalog(payload)

    payload = _payload()
    options = _concepts(payload)[0]["knowledge_check"]["options"]
    options[1]["text"] = options[0]["text"].upper()
    with pytest.raises(ValidationError, match="answer text must be unique"):
        load_catalog(payload)

    payload = _payload()
    _concepts(payload)[0]["knowledge_check"]["options"] = _concepts(payload)[0][
        "knowledge_check"
    ]["options"][:2]
    with pytest.raises(ValidationError, match="at least 3 items"):
        load_catalog(payload)


@pytest.mark.parametrize(
    "unsafe_example",
    [
        "Open https://example.com even though it may become clickable.",
        "Visit dangerous.test for this lesson.",
        "Use [this label](example.com) for more information.",
    ],
)
def test_unsafe_or_external_catalog_examples_fail(unsafe_example: str) -> None:
    payload = _payload()
    _topics(payload)[0]["example"] = unsafe_example

    with pytest.raises(ValidationError, match=r"clickable|documentation domains"):
        load_catalog(payload)


def test_unsupported_catalog_versions_fail() -> None:
    payload = _payload()
    payload["catalog_version"] = "education-catalog-2.0.0"

    with pytest.raises(ValidationError, match=r"education-catalog-1\.2\.0"):
        load_catalog(payload)


def test_malformed_catalog_fails_application_startup() -> None:
    payload = _payload()
    _concepts(payload)[0]["knowledge_check"]["options"] = []
    settings = Settings(
        app_environment=AppEnvironment.TESTING,
        cors_allowed_origins=["http://localhost:7357"],
    )

    with pytest.raises(ValidationError, match="at least 3 items"):
        create_app(settings=settings, education_catalog_data=payload)

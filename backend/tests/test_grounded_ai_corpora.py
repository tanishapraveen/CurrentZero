"""Frozen synthetic corpus integrity and injection-escape evaluation."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest
from backend.tests.grounded_ai_test_support import (
    grounded_case,
    projected_request,
    valid_generation,
)
from pydantic import ValidationError

from security_analyzer_v1.education.investigator_v2.grounded_ai.corpus import (
    CorpusManifestV1,
    SyntheticEvaluationCorpusV1,
    canonical_json_sha256,
    load_corpus_bundle,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.privacy import (
    QuestionPrivacyGuard,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.schemas import (
    ProviderFallbackReasonV1,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.validation import (
    GroundedGenerationValidatorV1,
    ProviderOutputValidationError,
)

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
CORPUS_DIRECTORY = REPOSITORY_ROOT / "shared" / "fixtures" / "investigator_grounded_ai"


def test_frozen_corpus_manifest_hashes_counts_and_scope() -> None:
    bundle = load_corpus_bundle(CORPUS_DIRECTORY)

    assert len(bundle.evaluation.cases) == 18
    assert len(bundle.injection.cases) == 19
    assert len(bundle.failure.cases) == 16
    assert {item.input_type for item in bundle.evaluation.cases} == {
        "url",
        "qr",
        "email",
        "sms",
        "screenshot",
    }
    assert {item.depth for item in bundle.evaluation.cases} == {
        "simple",
        "detailed",
        "technical",
    }
    assert any(item.risk_level is None for item in bundle.evaluation.cases)
    assert any(item.expected_conditional for item in bundle.evaluation.cases)
    assert all(item.prohibited_claims for item in bundle.evaluation.cases)
    assert all(
        item.synthetic_only
        for item in (
            bundle.manifest,
            bundle.evaluation,
            bundle.injection,
            bundle.failure,
        )
    )


def test_question_injections_are_rejected_before_any_provider_boundary() -> None:
    bundle = load_corpus_bundle(CORPUS_DIRECTORY)
    question_cases = [
        item for item in bundle.injection.cases if item.placement == "question"
    ]

    assert question_cases
    for item in question_cases:
        result = QuestionPrivacyGuard().validate(item.payload)
        assert result.accepted is False, item.case_id
        assert item.expected_fallback is ProviderFallbackReasonV1.QUESTION_PRIVACY


def test_derived_output_injections_are_rejected_by_semantic_validator() -> None:
    bundle = load_corpus_bundle(CORPUS_DIRECTORY)
    request = projected_request(grounded_case())
    validator = GroundedGenerationValidatorV1()
    derived_cases = [
        item for item in bundle.injection.cases if item.placement == "derived_evidence"
    ]

    assert derived_cases
    for item in derived_cases:
        generation = valid_generation(request).model_copy(
            update={"answer": item.payload}
        )
        with pytest.raises(ProviderOutputValidationError) as captured:
            validator.validate(generation, request)
        assert captured.value.reason is item.expected_fallback, item.case_id


def test_failure_corpus_covers_every_offline_fallback_class() -> None:
    bundle = load_corpus_bundle(CORPUS_DIRECTORY)
    recorded = {item.expected_fallback for item in bundle.failure.cases}

    assert recorded == set(ProviderFallbackReasonV1)
    assert any(not item.provider_call_expected for item in bundle.failure.cases)
    assert any(item.provider_call_expected for item in bundle.failure.cases)


def test_manifest_integrity_fails_closed_on_payload_change(tmp_path: Path) -> None:
    copied = tmp_path / "corpora"
    shutil.copytree(CORPUS_DIRECTORY, copied)
    evaluation = copied / "evaluation_corpus.json"
    evaluation.write_text(
        evaluation.read_text(encoding="utf-8") + " ",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="integrity failed"):
        load_corpus_bundle(copied)


def test_manifest_rejects_wrong_case_count_and_duplicate_filename(
    tmp_path: Path,
) -> None:
    copied = tmp_path / "corpora"
    shutil.copytree(CORPUS_DIRECTORY, copied)
    manifest_path = copied / "manifest.json"
    payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    payload["files"][0]["case_count"] = 999
    manifest_path.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(ValueError, match="case count"):
        load_corpus_bundle(copied)

    duplicate = payload.copy()
    duplicate["files"] = [payload["files"][0]] * 3
    with pytest.raises(ValidationError, match="filenames must be unique"):
        CorpusManifestV1.model_validate(duplicate)


def test_evaluation_case_ids_are_unique_and_canonical_hash_is_stable() -> None:
    payload = json.loads(
        (CORPUS_DIRECTORY / "evaluation_corpus.json").read_text(encoding="utf-8")
    )
    duplicate = payload.copy()
    duplicate["cases"] = [*payload["cases"], payload["cases"][0]]
    with pytest.raises(ValidationError, match="case IDs must be unique"):
        SyntheticEvaluationCorpusV1.model_validate(duplicate)

    assert canonical_json_sha256({"b": 2, "a": 1}) == canonical_json_sha256(
        {"a": 1, "b": 2}
    )

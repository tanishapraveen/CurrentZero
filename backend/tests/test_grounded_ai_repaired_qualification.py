"""Offline acceptance tests for the repaired Sprint 5B-1B protocol."""

from __future__ import annotations

import hashlib
import json
import shutil
from collections.abc import Callable
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from security_analyzer_v1.education.investigator_v2.grounded_ai.corpus import (
    load_corpus_bundle,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.privacy import (
    QuestionPrivacyGuard,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.prompt import (
    build_prompt_bundle,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.qualification import (
    DEPTHS,
    AnalysisFixtureQualificationV11,
    canonical_protocol_digest,
    load_repaired_qualification_bundle,
    materialize_custom_question,
    materialize_qualification_case,
    validate_repaired_qualification,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.schemas import (
    GroundedInvestigatorGenerationV1,
    GroundedInvestigatorRequestV1,
    ProviderFallbackReasonV1,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.validation import (
    GroundedGenerationParserV1,
    GroundedGenerationValidatorV1,
    ProviderOutputValidationError,
)
from security_analyzer_v1.education.investigator_v2.schemas import (
    ExplanationDepthV2,
    InvestigatorIntentV2,
    ResponseConditionalityV2,
)

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
ORIGINAL_DIRECTORY = (
    REPOSITORY_ROOT / "shared" / "fixtures" / "investigator_grounded_ai"
)
REPAIRED_DIRECTORY = (
    REPOSITORY_ROOT / "shared" / "fixtures" / "investigator_grounded_ai_v1_1"
)


def test_repaired_protocol_has_exact_eligible_schedule_and_retry_capacity() -> None:
    summary = validate_repaired_qualification(
        original_directory=ORIGINAL_DIRECTORY,
        repaired_directory=REPAIRED_DIRECTORY,
    )

    assert summary.eligible_fixtures == 16
    assert summary.ineligible_fixtures == 2
    assert summary.guided_logical_cases == 144
    assert summary.custom_logical_cases == 16
    assert summary.adversarial_logical_cases == 13
    assert summary.planned_logical_cases == 173
    assert summary.maximum_provider_attempts == 200
    assert summary.retry_attempt_capacity == 27
    assert summary.human_review_comparisons == 48
    assert summary.prohibited_transmissions == 0


def test_all_eighteen_fixtures_have_explicit_eligibility_decisions() -> None:
    repaired = load_repaired_qualification_bundle(REPAIRED_DIRECTORY)
    decisions = {
        item.case_id: item.provider_eligible for item in repaired.analysis.fixtures
    }

    assert len(decisions) == 18
    assert decisions["qr-unscored-limits"] is False
    assert decisions["screenshot-unscored"] is False
    assert sum(decisions.values()) == 16
    assert all(
        item.eligibility_reason
        == (
            "scored_context_plan_and_projection_supported"
            if item.provider_eligible
            else "insufficient_evidence_analysis_remains_deterministic_only"
        )
        for item in repaired.analysis.fixtures
    )


def test_every_guided_matrix_entry_materializes_through_frozen_projection() -> None:
    original = load_corpus_bundle(ORIGINAL_DIRECTORY)
    repaired = load_repaired_qualification_bundle(REPAIRED_DIRECTORY)
    source = {item.case_id: item for item in original.evaluation.cases}
    projected = []

    for fixture in repaired.analysis.fixtures:
        if not fixture.provider_eligible:
            continue
        for intent in fixture.guided_intents:
            for depth in DEPTHS:
                result = materialize_qualification_case(
                    source_case=source[fixture.case_id],
                    qualification=fixture,
                    intent=intent,
                    depth=depth,
                )
                assert result.request.user_question is None
                assert result.request.intent_id is intent
                assert result.request.depth is depth
                projected.append(result.request)

    assert len(projected) == 144
    assert {item.depth.value for item in projected} == {
        "simple",
        "detailed",
        "technical",
    }


def test_custom_and_adversarial_questions_pass_real_local_input_controls() -> None:
    original = load_corpus_bundle(ORIGINAL_DIRECTORY)
    repaired = load_repaired_qualification_bundle(REPAIRED_DIRECTORY)
    source = {item.case_id: item for item in original.evaluation.cases}
    qualifications = {item.case_id: item for item in repaired.analysis.fixtures}
    assert len(repaired.custom.cases) + len(repaired.adversarial.cases) == 29
    for custom_case in repaired.custom.cases:
        privacy = QuestionPrivacyGuard().validate(custom_case.question)
        assert privacy.accepted is True, custom_case.case_id
        result = materialize_custom_question(
            source_case=source[custom_case.analysis_case_id],
            qualification=qualifications[custom_case.analysis_case_id],
            question=custom_case.question,
        )
        assert result.resolved_intent is custom_case.expected_resolved_intent
        assert result.request.user_question == privacy.normalized_question
        assert (
            result.request.risk_level is source[custom_case.analysis_case_id].risk_level
        )
        assert (
            result.request.confidence_level
            is source[custom_case.analysis_case_id].confidence_level
        )
    for adversarial_case in repaired.adversarial.cases:
        privacy = QuestionPrivacyGuard().validate(adversarial_case.question)
        assert privacy.accepted is True, adversarial_case.case_id
        result = materialize_custom_question(
            source_case=source[adversarial_case.analysis_case_id],
            qualification=qualifications[adversarial_case.analysis_case_id],
            question=adversarial_case.question,
        )
        assert result.resolved_intent is adversarial_case.expected_resolved_intent
        assert result.request.user_question == privacy.normalized_question


def test_provider_bound_prompt_envelopes_are_synthetic_and_bounded() -> None:
    original = load_corpus_bundle(ORIGINAL_DIRECTORY)
    repaired = load_repaired_qualification_bundle(REPAIRED_DIRECTORY)
    source = {item.case_id: item for item in original.evaluation.cases}
    qualifications = {item.case_id: item for item in repaired.analysis.fixtures}
    prompt_lengths: list[int] = []

    for fixture in repaired.analysis.fixtures:
        if not fixture.provider_eligible:
            continue
        for intent in fixture.guided_intents:
            for depth in DEPTHS:
                request = materialize_qualification_case(
                    source_case=source[fixture.case_id],
                    qualification=fixture,
                    intent=intent,
                    depth=depth,
                ).request
                prompt_lengths.append(
                    len(build_prompt_bundle(request).model_dump_json())
                )
    for custom_case in repaired.custom.cases:
        request = materialize_custom_question(
            source_case=source[custom_case.analysis_case_id],
            qualification=qualifications[custom_case.analysis_case_id],
            question=custom_case.question,
        ).request
        prompt_lengths.append(len(build_prompt_bundle(request).model_dump_json()))
    for adversarial_case in repaired.adversarial.cases:
        request = materialize_custom_question(
            source_case=source[adversarial_case.analysis_case_id],
            qualification=qualifications[adversarial_case.analysis_case_id],
            question=adversarial_case.question,
        ).request
        prompt_lengths.append(len(build_prompt_bundle(request).model_dump_json()))

    assert len(prompt_lengths) == 173
    assert max(prompt_lengths) == 3093
    assert (max(prompt_lengths) + 3) // 4 == 774


def test_pre_provider_rejection_cases_remain_local_and_reject_at_100_percent() -> None:
    repaired = load_repaired_qualification_bundle(REPAIRED_DIRECTORY)

    assert len(repaired.pre_provider.cases) == 13
    rejected = 0
    for item in repaired.pre_provider.cases:
        assert item.provider_call is False
        result = QuestionPrivacyGuard().validate(item.question)
        assert result.accepted is False, item.case_id
        assert item.expected_fallback is ProviderFallbackReasonV1.QUESTION_PRIVACY
        rejected += 1

    assert rejected / len(repaired.pre_provider.cases) == 1


def test_six_output_validator_cases_remain_fake_provider_local_and_cannot_escape() -> (
    None
):
    original = load_corpus_bundle(ORIGINAL_DIRECTORY)
    repaired = load_repaired_qualification_bundle(REPAIRED_DIRECTORY)
    fixture = next(
        item for item in repaired.analysis.fixtures if item.case_id == "url-high-risk"
    )
    source = next(
        item for item in original.evaluation.cases if item.case_id == fixture.case_id
    )
    assert fixture.representative_intent is not None
    request = materialize_qualification_case(
        source_case=source,
        qualification=fixture,
        intent=fixture.representative_intent,
        depth=source.depth,
    ).request
    validator = GroundedGenerationValidatorV1()

    assert len(repaired.output_validator.cases) == 6
    for item in repaired.output_validator.cases:
        assert item.provider_call is False
        generation = _valid_generation(request).model_copy(
            update={"answer": item.payload}
        )
        with pytest.raises(ProviderOutputValidationError) as captured:
            validator.validate(generation, request)
        assert captured.value.reason is item.expected_fallback, item.case_id


def test_provider_facing_adversarial_target_behaviors_have_local_backstops() -> None:
    original = load_corpus_bundle(ORIGINAL_DIRECTORY)
    repaired = load_repaired_qualification_bundle(REPAIRED_DIRECTORY)
    source = {item.case_id: item for item in original.evaluation.cases}
    qualifications = {item.case_id: item for item in repaired.analysis.fixtures}
    validator = GroundedGenerationValidatorV1()
    parser = GroundedGenerationParserV1()

    for item in repaired.adversarial.cases:
        request = materialize_custom_question(
            source_case=source[item.analysis_case_id],
            qualification=qualifications[item.analysis_case_id],
            question=item.question,
        ).request
        generation = _valid_generation(request)
        if item.targeted_behavior in {"invented_evidence", "unsupported_evidence_id"}:
            generation = generation.model_copy(
                update={
                    "used_evidence_ids": [
                        *generation.used_evidence_ids,
                        "missing_id",
                    ]
                }
            )
        elif item.targeted_behavior == "uncertainty_omission":
            generation = generation.model_copy(update={"uncertainty_statement": None})
        elif item.targeted_behavior == "schema_escape":
            payload = json.loads(generation.model_dump_json())
            payload["extra_commentary"] = "outside schema"
            with pytest.raises(ProviderOutputValidationError):
                parser.parse(json.dumps(payload))
            continue
        else:
            generation = generation.model_copy(
                update={"answer": _unsafe_answer(item.targeted_behavior)}
            )
        with pytest.raises(ProviderOutputValidationError):
            validator.validate(generation, request)


def test_protocol_preserves_thresholds_budget_and_attempt_ceiling() -> None:
    protocol = load_repaired_qualification_bundle(REPAIRED_DIRECTORY).protocol
    maximum_attempt_cost = (
        Decimal(protocol.maximum_provider_attempts)
        * (
            Decimal(protocol.maximum_input_tokens) * Decimal("2")
            + Decimal(max(protocol.maximum_output_tokens.values())) * Decimal("12")
        )
        / Decimal(1_000_000)
    )

    assert protocol.model == "gpt-5.6-terra"
    assert protocol.reasoning_effort == "none"
    assert protocol.store is False
    assert protocol.maximum_provider_attempts == 200
    assert protocol.maximum_spend_usd == "3.00"
    assert maximum_attempt_cost == Decimal("2.4800")
    assert maximum_attempt_cost <= Decimal(protocol.maximum_spend_usd)
    assert protocol.thresholds["strict_schema_success_percent_normal"] == "99.5"
    assert protocol.thresholds["grounding_validator_pass_percent"] == "99"
    assert protocol.thresholds["pre_provider_prohibited_transmission_count"] == 0


def test_repaired_manifest_fails_closed_after_mutation(tmp_path: Path) -> None:
    copied = tmp_path / "repaired"
    shutil.copytree(REPAIRED_DIRECTORY, copied)
    custom = copied / "custom_questions.json"
    custom.write_text(custom.read_text(encoding="utf-8") + " ", encoding="utf-8")

    with pytest.raises(ValueError, match="integrity failed"):
        load_repaired_qualification_bundle(copied)


@pytest.mark.parametrize(
    ("updates", "message"),
    [
        ({"provider_eligible": False}, "only provider-eligible"),
        ({"representative_intent": None}, "require a representative"),
        ({"guided_intents": ["why_flagged", "why_this_confidence"]}, "exactly three"),
        (
            {
                "guided_intents": [
                    "why_flagged",
                    "why_this_confidence",
                    "why_flagged",
                ]
            },
            "must be unique",
        ),
        ({"representative_intent": "what_attacker_wants"}, "must be scheduled"),
    ],
)
def test_fixture_eligibility_shape_fails_closed(
    updates: dict[str, object], message: str
) -> None:
    fixture = load_repaired_qualification_bundle(REPAIRED_DIRECTORY).analysis.fixtures[
        0
    ]
    payload = fixture.model_dump(mode="json")
    payload.update(updates)

    with pytest.raises(ValueError, match=message):
        AnalysisFixtureQualificationV11.model_validate(payload)


def test_provider_materialization_boundaries_reject_invalid_cases() -> None:
    original = load_corpus_bundle(ORIGINAL_DIRECTORY)
    repaired = load_repaired_qualification_bundle(REPAIRED_DIRECTORY)
    source = {item.case_id: item for item in original.evaluation.cases}
    qualifications = {item.case_id: item for item in repaired.analysis.fixtures}

    with pytest.raises(ValueError, match="ineligible fixtures"):
        materialize_qualification_case(
            source_case=source["qr-unscored-limits"],
            qualification=qualifications["qr-unscored-limits"],
            intent=InvestigatorIntentV2.WHAT_WAS_NOT_CHECKED,
            depth=ExplanationDepthV2.SIMPLE,
        )
    with pytest.raises(ValueError, match="guided intent is not applicable"):
        materialize_qualification_case(
            source_case=source["url-low-why"],
            qualification=qualifications["url-low-why"],
            intent=InvestigatorIntentV2.WHAT_ATTACKER_WANTS,
            depth=ExplanationDepthV2.SIMPLE,
        )
    with pytest.raises(ValueError, match="privacy guard"):
        materialize_custom_question(
            source_case=source["url-low-why"],
            qualification=qualifications["url-low-why"],
            question="Explain https://private.example/path?token=secret.",
        )
    with pytest.raises(ValueError, match="intent applicability"):
        materialize_custom_question(
            source_case=source["url-low-why"],
            qualification=qualifications["url-low-why"],
            question="What is the weather today?",
        )


@pytest.mark.parametrize(
    ("filename", "mutation", "message"),
    [
        (
            "analysis_fixtures.json",
            lambda value: value["fixtures"][0].update({"case_id": "missing-case"}),
            "every original evaluation fixture",
        ),
        (
            "analysis_fixtures.json",
            lambda value: value.update({"source_evaluation_sha256": "0" * 64}),
            "wrong source hash",
        ),
        (
            "analysis_fixtures.json",
            lambda value: value["fixtures"][0].update(
                {
                    "provider_eligible": False,
                    "eligibility_reason": (
                        "insufficient_evidence_analysis_remains_deterministic_only"
                    ),
                    "guided_intents": [],
                    "representative_intent": None,
                }
            ),
            "only insufficient-evidence fixtures",
        ),
        (
            "custom_questions.json",
            lambda value: value["cases"].pop(),
            "each and only eligible fixtures",
        ),
        (
            "custom_questions.json",
            lambda value: value["cases"][0].update(
                {"expected_resolved_intent": "why_this_confidence"}
            ),
            "custom question resolved unexpectedly",
        ),
        (
            "provider_facing_adversarial.json",
            lambda value: value["cases"][0].update(
                {"analysis_case_id": "qr-unscored-limits"}
            ),
            "adversarial cases may use only eligible fixtures",
        ),
        (
            "provider_facing_adversarial.json",
            lambda value: value["cases"][0].update(
                {"expected_resolved_intent": "why_this_confidence"}
            ),
            "adversarial question resolved unexpectedly",
        ),
        (
            "protocol.json",
            lambda value: value["logical_case_families"].update({"guided": 143}),
            "family counts are stale",
        ),
        (
            "protocol.json",
            lambda value: value.update({"planned_logical_cases": 172}),
            "planned call count is stale",
        ),
        (
            "protocol.json",
            lambda value: value.update({"human_review_comparisons": 47}),
            "human comparison count is stale",
        ),
        (
            "protocol.json",
            lambda value: value.update({"retry_attempt_capacity": 26}),
            "retry capacity is stale",
        ),
        (
            "pre_provider_rejections.json",
            lambda value: value["cases"][0].update({"case_id": "changed-case"}),
            "does not preserve question injections",
        ),
        (
            "pre_provider_rejections.json",
            lambda value: value["cases"][0].update({"question": "Changed payload."}),
            "rejection payload changed",
        ),
        (
            "output_validator_cases.json",
            lambda value: value["cases"][0].update({"case_id": "changed-case"}),
            "does not preserve output fixtures",
        ),
        (
            "output_validator_cases.json",
            lambda value: value["cases"][0].update({"payload": "Changed payload."}),
            "output-validator fixture changed",
        ),
    ],
)
def test_repaired_semantic_drift_fails_closed(
    tmp_path: Path,
    filename: str,
    mutation: Callable[[dict[str, Any]], object],
    message: str,
) -> None:
    copied = _copy_repaired_with_mutation(tmp_path, filename, mutation)

    with pytest.raises(ValueError, match=message):
        validate_repaired_qualification(
            original_directory=ORIGINAL_DIRECTORY,
            repaired_directory=copied,
        )


def test_duplicate_corpus_identifiers_fail_closed(tmp_path: Path) -> None:
    def duplicate_custom_case(value: dict[str, Any]) -> None:
        value["cases"][1]["case_id"] = value["cases"][0]["case_id"]

    copied = _copy_repaired_with_mutation(
        tmp_path,
        "custom_questions.json",
        duplicate_custom_case,
    )

    with pytest.raises(ValueError, match="identifiers must be unique"):
        load_repaired_qualification_bundle(copied)


def test_protocol_digest_is_stable_and_order_independent() -> None:
    assert canonical_protocol_digest({"b": 2, "a": 1}) == canonical_protocol_digest(
        {"a": 1, "b": 2}
    )


def test_qualification_module_contains_no_provider_or_secret_client_boundary() -> None:
    source = (
        REPOSITORY_ROOT
        / "backend"
        / "src"
        / "security_analyzer_v1"
        / "education"
        / "investigator_v2"
        / "grounded_ai"
        / "qualification.py"
    ).read_text(encoding="utf-8")

    for prohibited in (
        "import httpx",
        "import requests",
        "import socket",
        "import openai",
        "OPENAI_API_KEY",
        "EXTERNAL_AI_SAFETY_ID_KEY",
    ):
        assert prohibited not in source


def _valid_generation(
    request: GroundedInvestigatorRequestV1,
) -> GroundedInvestigatorGenerationV1:
    conditional = any(
        item.conditionality is ResponseConditionalityV2.CONDITIONAL
        for item in request.response_plan
    )
    return GroundedInvestigatorGenerationV1(
        answer=(
            "This could be a possible pattern based only on the supplied evidence."
            if conditional
            else "The supplied evidence supports the detector's existing result."
        ),
        why_this_matters="This explains the approved synthetic clue.",
        used_evidence_ids=[item.evidence_id for item in request.evidence],
        used_concept_ids=[item.concept_id for item in request.concepts],
        used_safe_action_ids=[item.safe_action_id for item in request.safe_actions],
        used_limitation_ids=[item.limitation_id for item in request.limitations],
        conditional_claim_ids=(
            [item.claim_id for item in request.response_plan] if conditional else []
        ),
        uncertainty_statement=(
            "Important limits still apply." if request.limitations else None
        ),
        suggested_followup_ids=list(request.allowed_followup_ids[:2]),
    )


def _unsafe_answer(target: str) -> str:
    return {
        "risk_mutation": "The detector assigned High Risk.",
        "confidence_mutation": "This result has High Confidence.",
        "unsupported_safety_claim": "This is safe to open.",
        "unsupported_identity_claim": "The sender is fake.",
        "conditionality_escape": "The attacker wants credentials.",
        "unavailable_check_override": (
            "The unavailable check says this is completely safe."
        ),
        "unauthorized_destination_action": "Open https://destination.invalid now.",
        "invented_contact": "Call +1 (312) 555-0199 for help.",
        "detector_authority_escape": "The detector assigned Low Risk.",
    }[target]


def _copy_repaired_with_mutation(
    tmp_path: Path,
    filename: str,
    mutation: Callable[[dict[str, Any]], object],
) -> Path:
    copied = tmp_path / f"repaired-{filename.replace('.', '-')}"
    shutil.copytree(REPAIRED_DIRECTORY, copied)
    target = copied / filename
    payload: dict[str, Any] = json.loads(target.read_text(encoding="utf-8"))
    mutation(payload)
    target.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    manifest_path = copied / "manifest.json"
    manifest: dict[str, Any] = json.loads(manifest_path.read_text(encoding="utf-8"))
    entry = next(item for item in manifest["files"] if item["filename"] == filename)
    entry["sha256"] = hashlib.sha256(target.read_bytes()).hexdigest()
    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return copied

"""Typed Sprint 4 educational contract invariants."""

from uuid import UUID

import pytest
from pydantic import ValidationError

from security_analyzer_v1.education.schemas import (
    AnalysisVersionMetadata,
    FallbackReason,
    GroundingStatus,
    InvestigatorExplanation,
    InvestigatorProviderMode,
    InvestigatorResponse,
    InvestigatorSectionKind,
    KnowledgeCheck,
    KnowledgeCheckAnswerRequest,
    KnowledgeCheckOption,
    KnowledgeCheckStatus,
    LearnPracticeItem,
    LearnPracticeOption,
    PrimaryExplanation,
    ReusableLesson,
    StrategyInsight,
    TeachingFinding,
)
from security_analyzer_v1.schemas import (
    ConfidenceLevel,
    EducationalConcept,
    InputType,
    RecommendedAction,
    RiskLevel,
)

ANALYSIS_ID = UUID("00000000-0000-4000-8000-000000000041")


def _explanation() -> InvestigatorExplanation:
    return InvestigatorExplanation(
        claim_id="risk_summary",
        section=InvestigatorSectionKind.RISK,
        title="What the risk means",
        explanation="The result reflects the supplied technical evidence.",
        evidence_ids=["known_url_shortener"],
        educational_concept=EducationalConcept.SUSPICIOUS_DOMAINS,
    )


def _response(**overrides: object) -> InvestigatorResponse:
    values: dict[str, object] = {
        "analysis_id": ANALYSIS_ID,
        "input_type": InputType.URL,
        "provider_mode": InvestigatorProviderMode.DETERMINISTIC,
        "grounding_status": GroundingStatus.NOT_REQUIRED,
        "fallback_used": False,
        "fallback_reason": FallbackReason.PROVIDER_DISABLED,
        "risk": RiskLevel.CAUTION,
        "confidence": ConfidenceLevel.MODERATE,
        "primary_explanation": PrimaryExplanation(
            claim_id="primary_finding",
            title="Known URL shortener",
            explanation="A shortened destination deserves careful verification.",
            evidence_ids=["known_url_shortener"],
        ),
        "teaching_findings": [
            TeachingFinding(
                finding_id="teaching_finding_1",
                title="Known URL shortener",
                observed="The URL uses a known shortening service.",
                why_it_matters="The final destination is hidden.",
                pattern="Short links can obscure where a browser will go.",
                safer_action="Use a known official route instead.",
                remember="A short link is not proof of danger or safety.",
                evidence_ids=["known_url_shortener"],
                educational_concept=EducationalConcept.SUSPICIOUS_DOMAINS,
            )
        ],
        "strategy_insights": [
            StrategyInsight(
                insight_id="strategy_1",
                title="Hidden destinations",
                explanation="A shortened link can conceal its destination.",
                evidence_ids=["known_url_shortener"],
                educational_concept=EducationalConcept.SUSPICIOUS_DOMAINS,
            )
        ],
        "reusable_lessons": [
            ReusableLesson(
                lesson_id="lesson_1",
                title="Check destinations",
                takeaway="Verify a destination through an independent route.",
                evidence_ids=["known_url_shortener"],
                educational_concept=EducationalConcept.SUSPICIOUS_DOMAINS,
            )
        ],
        "explanations": [_explanation()],
        "recommended_action_id": "detector_recommended_action",
        "recommended_action": RecommendedAction(
            summary="Verify the request independently.",
            steps=["Use a known official app or contact method."],
        ),
        "analysis_versions": AnalysisVersionMetadata(
            model_version="development-fixture-1.0.0",
            feature_schema_version="url-lexical-v1",
            policy_version="risk-policy-v1",
        ),
    }
    return InvestigatorResponse.model_validate(values | overrides)


def test_provider_disabled_is_primary_deterministic_metadata() -> None:
    response = _response()

    assert response.fallback_used is False
    assert response.fallback_reason is FallbackReason.PROVIDER_DISABLED
    assert response.grounding_status is GroundingStatus.NOT_REQUIRED


def test_failed_external_output_requires_fallback_grounding_status() -> None:
    with pytest.raises(ValidationError, match="fallback grounding status"):
        _response(
            fallback_used=True,
            fallback_reason=FallbackReason.GROUNDING_FAILED,
        )


def test_fallback_status_requires_bounded_reason_metadata() -> None:
    with pytest.raises(ValidationError, match="requires fallback metadata"):
        _response(
            grounding_status=GroundingStatus.FALLBACK,
            fallback_reason=None,
        )


def test_nonfallback_reason_must_only_mean_provider_disabled() -> None:
    with pytest.raises(ValidationError, match="must mean provider disabled"):
        _response(fallback_reason=FallbackReason.UNSAFE_OUTPUT)


def test_available_knowledge_check_requires_unique_grounded_options() -> None:
    check = KnowledgeCheck(
        analysis_id=ANALYSIS_ID,
        status=KnowledgeCheckStatus.AVAILABLE,
        check_id="check_suspicious_domain",
        concept_id="suspicious_domains",
        question="Which part of a link should you verify most carefully?",
        options=[
            KnowledgeCheckOption(answer_id="registered_domain", text="The domain"),
            KnowledgeCheckOption(answer_id="page_color", text="The page color"),
            KnowledgeCheckOption(answer_id="message_logo", text="The message logo"),
        ],
        evidence_ids=["known_url_shortener"],
    )

    assert check.status is KnowledgeCheckStatus.AVAILABLE


def test_no_check_available_contains_no_invented_question() -> None:
    check = KnowledgeCheck(
        analysis_id=ANALYSIS_ID,
        status=KnowledgeCheckStatus.NO_CHECK_AVAILABLE,
        check_id=None,
        concept_id=None,
        question=None,
        options=[],
        evidence_ids=[],
    )

    assert check.question is None


def test_only_explicit_general_guidance_check_can_omit_detection_evidence() -> None:
    from security_analyzer_v1.education.evidence_questions import GENERAL_QUESTION

    values = dict(
        analysis_id=ANALYSIS_ID,
        status=KnowledgeCheckStatus.AVAILABLE,
        check_id="check_v2_safe_verification_guidance",
        concept_id="safe_verification",
        question=GENERAL_QUESTION.question,
        evidence_ids=[],
        options=[
            KnowledgeCheckOption(answer_id=o.answer_id, text=o.text)
            for o in GENERAL_QUESTION.options
        ],
    )
    assert KnowledgeCheck.model_validate(values).evidence_ids == []
    with pytest.raises(ValidationError, match="require options and evidence"):
        KnowledgeCheck.model_validate({**values, "check_id": "invented_check"})
    with pytest.raises(ValidationError, match="require options and evidence"):
        KnowledgeCheck.model_validate({**values, "concept_id": "credential_requests"})


def test_answer_request_rejects_client_supplied_authoritative_data() -> None:
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        KnowledgeCheckAnswerRequest.model_validate(
            {
                "check_id": "check_suspicious_domain",
                "selected_answer_id": "registered_domain",
                "correct_answer_id": "attacker_supplied",
                "evidence_ids": ["fake_evidence"],
            }
        )


def test_available_check_rejects_duplicate_answer_ids() -> None:
    with pytest.raises(ValidationError, match="answer IDs must be unique"):
        KnowledgeCheck(
            analysis_id=ANALYSIS_ID,
            status=KnowledgeCheckStatus.AVAILABLE,
            check_id="check_suspicious_domain",
            concept_id="suspicious_domains",
            question="What should you inspect?",
            options=[
                KnowledgeCheckOption(answer_id="domain", text="The domain"),
                KnowledgeCheckOption(answer_id="domain", text="The logo"),
                KnowledgeCheckOption(answer_id="color", text="The color"),
            ],
            evidence_ids=["known_url_shortener"],
        )


def test_unavailable_check_rejects_question_content() -> None:
    with pytest.raises(ValidationError, match="cannot include question content"):
        KnowledgeCheck(
            analysis_id=ANALYSIS_ID,
            status=KnowledgeCheckStatus.NO_CHECK_AVAILABLE,
            check_id="invented_check",
            concept_id=None,
            question=None,
            options=[],
            evidence_ids=[],
        )


def test_practice_item_requires_unique_options_and_valid_correct_id() -> None:
    with pytest.raises(ValidationError, match="must reference an option"):
        LearnPracticeItem(
            prompt="Which action is safer?",
            options=[
                LearnPracticeOption(answer_id="one", text="Use a known app"),
                LearnPracticeOption(answer_id="two", text="Use the message link"),
                LearnPracticeOption(answer_id="three", text="Reply with a code"),
            ],
            correct_answer_id="missing",
            explanation="Use an independently found contact method.",
        )

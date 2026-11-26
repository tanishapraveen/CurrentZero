"""Strict contract tests for additive V2 result-experience schemas."""

from copy import deepcopy

import pytest
from pydantic import ValidationError

from security_analyzer_v1.education.schemas import (
    AnalysisVersionMetadata,
    FallbackReason,
    GroundingStatus,
    InvestigatorProviderMode,
    PrimaryExplanation,
)
from security_analyzer_v1.experience.schemas import (
    AnatomyAvailability,
    AnatomyBasis,
    AnatomyCategory,
    AttackAnatomy,
    AttackAnatomyItem,
    ImmediateSafeAction,
    ResultExperienceResponse,
)
from security_analyzer_v1.schemas import (
    ConfidenceLevel,
    EducationalConcept,
    InputType,
    RecommendedAction,
    RiskLevel,
)


def _payload() -> dict[str, object]:
    action = RecommendedAction(
        summary="Pause and verify the request independently.",
        steps=[
            "Do not use the supplied destination.",
            "Open a known official app independently.",
        ],
    )
    return ResultExperienceResponse(
        input_type=InputType.SMS,
        provider_mode=InvestigatorProviderMode.DETERMINISTIC,
        grounding_status=GroundingStatus.NOT_REQUIRED,
        fallback_used=False,
        fallback_reason=FallbackReason.PROVIDER_DISABLED,
        risk=RiskLevel.CAUTION,
        confidence=ConfidenceLevel.MODERATE,
        primary_explanation=PrimaryExplanation(
            claim_id="primary_finding",
            title="Sensitive information request",
            explanation="The message requested information that deserves a pause.",
            evidence_ids=["message_credential_request"],
        ),
        immediate_safe_action=ImmediateSafeAction(
            action_id="immediate_safe_action",
            summary="Pause and verify the request independently.",
            source_action_id="detector_recommended_action",
        ),
        teaching_cards=[],
        next_steps=[],
        attack_anatomy=AttackAnatomy(
            status=AnatomyAvailability.AVAILABLE,
            items=[
                AttackAnatomyItem(
                    item_id="anatomy_requested_action",
                    category=AnatomyCategory.REQUESTED_ACTION,
                    title="Requested Action",
                    summary="The message requested sensitive information.",
                    basis=AnatomyBasis.OBSERVED,
                    evidence_ids=["message_credential_request"],
                    educational_concepts=[EducationalConcept.CREDENTIAL_REQUESTS],
                )
            ],
        ),
        strategy=None,
        reusable_lessons=[],
        safer_example=None,
        recommended_action_id="detector_recommended_action",
        recommended_action=action,
        analysis_versions=AnalysisVersionMetadata(
            model_version="development-rule-predictor-1.0.0",
            feature_schema_version="message-indicators-1.1.0",
            policy_version="message-policy-1.0.0",
        ),
    ).model_dump(mode="json")


def test_result_experience_contract_omits_analysis_reference() -> None:
    payload = _payload()

    assert "analysis_id" not in payload
    assert payload["schema_version"] == "result-experience-2.2.0"
    assert payload["composition_policy_version"] == ("result-composition-policy-2.2.2")


def test_attack_anatomy_requires_unique_grounded_categories() -> None:
    payload = _payload()
    anatomy = deepcopy(payload["attack_anatomy"])
    assert isinstance(anatomy, dict)
    items = anatomy["items"]
    assert isinstance(items, list)
    items.append(deepcopy(items[0]))

    with pytest.raises(ValidationError, match="categories must be unique"):
        AttackAnatomy.model_validate(anatomy)


@pytest.mark.parametrize(
    "payload",
    [
        {"status": "available", "items": [], "empty_reason": None},
        {
            "status": "empty",
            "items": [
                {
                    "item_id": "anatomy_pressure",
                    "category": "pressure",
                    "title": "Pressure",
                    "summary": "Pressure was observed.",
                    "basis": "observed",
                    "evidence_ids": ["message_urgency"],
                    "educational_concepts": ["urgency_and_social_engineering"],
                    "source_action_id": None,
                }
            ],
            "empty_reason": None,
        },
    ],
)
def test_attack_anatomy_availability_is_honest(payload: dict[str, object]) -> None:
    with pytest.raises(ValidationError):
        AttackAnatomy.model_validate(payload)


def test_action_provenance_rejects_unknown_detector_action() -> None:
    payload = _payload()
    immediate = payload["immediate_safe_action"]
    assert isinstance(immediate, dict)
    immediate["source_action_id"] = "client_created_action"

    with pytest.raises(ValidationError, match="must cite the detector action"):
        ResultExperienceResponse.model_validate(payload)

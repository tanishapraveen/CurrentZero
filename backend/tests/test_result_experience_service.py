"""V2 composition grounding, privacy, optional-section, and language tests."""

import json
from pathlib import Path

import pytest

from security_analyzer_v1.analysis.message.service import MessageAnalysisService
from security_analyzer_v1.analysis.url.service import PassiveUrlAnalysisService
from security_analyzer_v1.education.catalog import load_catalog
from security_analyzer_v1.education.investigator import DeterministicInvestigator
from security_analyzer_v1.education.references import (
    TrustedAnalysisSnapshot,
    TrustedRequestedAction,
    minimize_analysis_result,
)
from security_analyzer_v1.experience.governance import (
    ResultExperienceGroundingError,
    ResultExperienceMalformedError,
    ResultExperienceUnsupportedStateError,
    validate_grounding,
    validate_no_obvious_duplication,
)
from security_analyzer_v1.experience.schemas import (
    AnatomyAvailability,
    AnatomyBasis,
    AnatomyCategory,
)
from security_analyzer_v1.experience.service import ResultExperienceService
from security_analyzer_v1.schemas import (
    AnalysisResult,
    AnalysisStatus,
    ConfidenceLevel,
    EducationalConcept,
    EvidenceCategory,
    EvidenceSource,
    InputType,
    MessageAnalysisRequest,
    MessageAnalysisResult,
    MessageType,
    QrAnalysisResponse,
    RequestedActionType,
    RiskLevel,
    UrlAnalysisRequest,
)

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
FIXTURE_DIRECTORY = REPOSITORY_ROOT / "shared" / "fixtures"


def _fixture(name: str) -> dict[str, object]:
    payload = json.loads((FIXTURE_DIRECTORY / name).read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise TypeError("fixture must contain a JSON object")
    return payload


def _url_snapshot() -> TrustedAnalysisSnapshot:
    return minimize_analysis_result(
        AnalysisResult.model_validate(_fixture("url_analysis_passive_development.json"))
    )


def _qr_url_snapshot() -> TrustedAnalysisSnapshot:
    return minimize_analysis_result(
        QrAnalysisResponse.model_validate(_fixture("qr_analysis_url_development.json"))
    )


def _qr_text_snapshot() -> TrustedAnalysisSnapshot:
    payload = _fixture("qr_analysis_url_development.json")
    payload["content"] = {
        "content_type": "plain_text",
        "summary": "Plain text was decoded without returning its private payload.",
        "payload_length": 24,
        "scheme_assumed": False,
    }
    payload["url_analysis"] = None
    return minimize_analysis_result(QrAnalysisResponse.model_validate(payload))


def _message_snapshot(*, email: bool = False) -> TrustedAnalysisSnapshot:
    payload = _fixture("message_analysis_development.json")
    if email:
        payload["input_type"] = "email"
        payload["message_type"] = "email"
    return minimize_analysis_result(MessageAnalysisResult.model_validate(payload))


def _service() -> ResultExperienceService:
    catalog = load_catalog()
    return ResultExperienceService(
        catalog=catalog,
        investigator=DeterministicInvestigator(catalog=catalog),
    )


def test_lookalike_evidence_has_grounded_anatomy_and_safer_example() -> None:
    analysis = PassiveUrlAnalysisService().analyze(
        UrlAnalysisRequest(url="https://micr0soft-login.example.com/")
    )
    snapshot = minimize_analysis_result(analysis)
    result = _service().compose(snapshot)
    validate_grounding(result, snapshot)
    assert result.safer_example is not None
    assert "brand_lookalike_domain" in result.model_dump_json()
    assert result.risk == snapshot.risk


@pytest.mark.parametrize("kind", [MessageType.SMS, MessageType.EMAIL])
@pytest.mark.parametrize(
    "body,scenario,word",
    [
        (
            "USPS Notice: Your package cannot be delivered due to an incomplete "
            "address. Update info here: bit.ly",
            "delivery",
            "delivery",
        ),
        ("Send your password to keep your account open.", "password", "password"),
        ("Send me your verification code now.", "sign_in_code", "code"),
        ("Payment required. Pay now.", "payment", "payment"),
        ("Send your home address now.", "personal_details", "personal details"),
    ],
)
def test_safer_examples_match_the_detected_request_without_changing_analysis(
    kind: MessageType, body: str, scenario: str, word: str
) -> None:
    analysis = MessageAnalysisService(url_provider=PassiveUrlAnalysisService()).analyze(
        MessageAnalysisRequest(message_type=kind, body=body)
    )
    snapshot = minimize_analysis_result(analysis)
    before = snapshot.model_dump_json()
    result = _service().compose(snapshot)
    example = result.safer_example
    assert example is not None
    assert example.example_id == f"safer_example_{scenario}"
    assert word in example.example_text.lower()
    assert body not in example.example_text
    assert example.synthetic is True
    assert set(example.evidence_ids) <= {
        item.evidence_id for item in snapshot.suspicious_evidence
    }
    assert result.risk == snapshot.risk
    assert result.confidence == snapshot.confidence
    assert result.recommended_action == snapshot.recommended_action
    assert snapshot.model_dump_json() == before


def test_screenshot_delivery_and_user_context_keep_evidence_boundaries() -> None:
    original = _message_snapshot().suspicious_evidence[0]
    clue = original.model_copy(update={"evidence_id": "screenshot_delivery_problem"})
    example = _service()._safer_example([clue])
    assert example is not None
    assert example.example_id == "safer_example_delivery"
    assert example.evidence_ids == ["screenshot_delivery_problem"]
    user_clue = clue.model_copy(update={"user_provided": True})
    assert _service()._ranked([user_clue]) == []


@pytest.mark.parametrize(
    ("snapshot", "expected_type"),
    [
        (_url_snapshot(), InputType.URL),
        (_qr_url_snapshot(), InputType.QR),
        (_qr_text_snapshot(), InputType.QR),
        (_message_snapshot(), InputType.SMS),
        (_message_snapshot(email=True), InputType.EMAIL),
    ],
)
def test_shared_composition_supports_every_input_without_reference_in_body(
    snapshot: TrustedAnalysisSnapshot,
    expected_type: InputType,
) -> None:
    result = _service().compose(snapshot)

    assert result.input_type is expected_type
    assert result.risk is snapshot.risk
    assert result.confidence is snapshot.confidence
    assert result.recommended_action == snapshot.recommended_action
    assert "analysis_id" not in result.model_dump(mode="json")
    assert 1 <= len(result.next_steps) <= 4


@pytest.mark.parametrize("risk", list(RiskLevel))
@pytest.mark.parametrize("confidence", list(ConfidenceLevel))
def test_detector_labels_are_never_recalculated(
    risk: RiskLevel,
    confidence: ConfidenceLevel,
) -> None:
    snapshot = _message_snapshot().model_copy(
        update={"risk": risk, "confidence": confidence}
    )

    result = _service().compose(snapshot)

    assert result.risk is risk
    assert result.confidence is confidence


def test_partial_result_is_supported_and_other_states_are_typed_failures() -> None:
    partial = _url_snapshot().model_copy(update={"status": AnalysisStatus.PARTIAL})
    failed = _url_snapshot().model_copy(update={"status": AnalysisStatus.FAILED})

    assert _service().compose(partial).risk is partial.risk
    with pytest.raises(ResultExperienceUnsupportedStateError, match="failed"):
        _service().compose(failed)


def test_low_risk_url_and_non_url_qr_use_honest_empty_attack_anatomy() -> None:
    for snapshot in (_url_snapshot(), _qr_text_snapshot()):
        anatomy = _service().compose(snapshot).attack_anatomy

        assert anatomy.status is AnatomyAvailability.EMPTY
        assert anatomy.items == []
        assert "does not support" in (anatomy.empty_reason or "")


@pytest.mark.parametrize("input_type", [InputType.URL, InputType.QR])
def test_caution_deceptive_link_supports_anatomy_but_numeric_address_alone_does_not(
    input_type: InputType,
) -> None:
    for url, expected in [
        ("https://paypal.example.com", AnatomyAvailability.AVAILABLE),
        ("https://192.0.2.1/help", AnatomyAvailability.EMPTY),
    ]:
        result = PassiveUrlAnalysisService().analyze(UrlAnalysisRequest(url=url))
        assert result.risk is not None and result.risk.level is RiskLevel.CAUTION
        snapshot = minimize_analysis_result(result).model_copy(
            update={"input_type": input_type}
        )
        anatomy = _service().compose(snapshot).attack_anatomy
        assert anatomy.status is expected
        trusted_ids = {e.evidence_id for e in snapshot.suspicious_evidence}
        assert all(set(item.evidence_ids) <= trusted_ids for item in anatomy.items)
        assert snapshot.risk is RiskLevel.CAUTION


def test_message_attack_anatomy_is_grounded_without_repeating_next_steps() -> None:
    snapshot = _message_snapshot()
    anatomy = _service().compose(snapshot).attack_anatomy
    trusted_ids = {item.evidence_id for item in snapshot.suspicious_evidence}
    categories = [item.category for item in anatomy.items]
    psychology = [
        item
        for item in anatomy.items
        if item.category
        in {
            AnatomyCategory.REQUESTED_ACTION,
            AnatomyCategory.LIKELY_GOAL,
            AnatomyCategory.POTENTIAL_OUTCOME,
        }
    ]

    assert anatomy.status is AnatomyAvailability.AVAILABLE
    assert AnatomyCategory.PRESSURE in categories
    assert AnatomyCategory.REQUESTED_ACTION in categories
    assert AnatomyCategory.LIKELY_GOAL in categories
    assert AnatomyCategory.POTENTIAL_OUTCOME in categories
    assert AnatomyCategory.DEFENSE not in categories
    assert [item.title for item in psychology] == [
        "Opening Move",
        "Possible Goal",
        "If It Worked",
    ]
    assert all(item.basis is AnatomyBasis.INFERRED for item in psychology)
    assert all(
        item.source_action_id == snapshot.requested_actions[0].action_id
        for item in psychology
    )
    assert all(set(item.evidence_ids) <= trusted_ids for item in anatomy.items)
    assert snapshot.recommended_action.steps


@pytest.mark.parametrize("action_type", list(RequestedActionType))
def test_every_action_type_has_three_grounded_psychology_inferences(
    action_type: RequestedActionType,
) -> None:
    snapshot = _message_snapshot()
    supporting_id = snapshot.requested_actions[0].supporting_evidence_ids[0]
    inferred = snapshot.model_copy(
        update={
            "requested_actions": (
                TrustedRequestedAction(
                    action_id="action_psychology_fixture",
                    action_type=action_type,
                    summary="Private fixture summary must not be repeated.",
                    supporting_evidence_ids=(supporting_id,),
                ),
            )
        }
    )

    psychology = [
        item
        for item in _service().compose(inferred).attack_anatomy.items
        if item.category
        in {
            AnatomyCategory.REQUESTED_ACTION,
            AnatomyCategory.LIKELY_GOAL,
            AnatomyCategory.POTENTIAL_OUTCOME,
        }
    ]

    assert [item.title for item in psychology] == [
        "Opening Move",
        "Possible Goal",
        "If It Worked",
    ]
    assert all(item.basis is AnatomyBasis.INFERRED for item in psychology)
    assert all(
        item.source_action_id == "action_psychology_fixture" for item in psychology
    )
    assert all(item.evidence_ids == [supporting_id] for item in psychology)
    assert "Private fixture summary" not in " ".join(
        item.summary for item in psychology
    )


def test_strategy_title_matches_strength_and_strategy_can_be_omitted() -> None:
    high = _service().compose(_message_snapshot())
    caution = _service().compose(
        _message_snapshot().model_copy(update={"risk": RiskLevel.CAUTION})
    )
    low = _service().compose(
        _message_snapshot().model_copy(update={"risk": RiskLevel.LOW_RISK})
    )
    url = _service().compose(_url_snapshot())

    assert high.strategy is not None
    assert high.strategy.title == "Inside the Scammer's Strategy"
    assert caution.strategy is not None
    assert caution.strategy.title == "Pattern to Notice"
    assert low.strategy is not None
    assert low.strategy.title == "Pattern to Notice"
    assert url.strategy is None


@pytest.mark.parametrize("snapshot", [_url_snapshot(), _qr_url_snapshot()])
def test_low_risk_url_pattern_explains_why_it_did_not_match(
    snapshot: TrustedAnalysisSnapshot,
) -> None:
    low_risk = snapshot.model_copy(
        update={
            "risk": RiskLevel.LOW_RISK,
            "suspicious_evidence": (),
        }
    )

    result = _service().compose(low_risk)

    assert result.strategy is not None
    assert result.strategy.title == "Pattern to Notice"
    assert len(result.strategy.insights) == 1
    insight = result.strategy.insights[0]
    assert insight.title == "Why it didn't match here"
    assert "did not match" in insight.explanation
    assert "does not verify" in insight.explanation
    assert insight.evidence_ids == ["registered_domain_identified"]
    assert set(insight.evidence_ids) <= {
        item.evidence_id for item in low_risk.protective_evidence
    }


def test_safer_example_is_catalog_authored_grounded_and_never_claims_legitimacy() -> (
    None
):
    snapshot = _message_snapshot()
    example = _service().compose(snapshot).safer_example

    assert example is not None
    assert example.synthetic is True
    assert example.evidence_ids
    assert example.disclaimer == (
        "This example shows clearer communication patterns, but clear wording alone "
        "does not prove that a message is legitimate."
    )
    assert "safe" not in example.example_text.casefold()
    assert "verified" not in example.example_text.casefold()
    assert "http" not in example.model_dump_json().casefold()


def test_safer_example_is_omitted_without_a_reviewed_template() -> None:
    snapshot = _url_snapshot()
    evidence = snapshot.suspicious_evidence[0].model_copy(
        update={
            "category": EvidenceCategory.DEVELOPMENT_FIXTURE,
            "source": EvidenceSource.DEVELOPMENT_FIXTURE,
            "educational_concept": EducationalConcept.DEVELOPMENT_LIMITATIONS,
        }
    )
    limited = snapshot.model_copy(update={"suspicious_evidence": (evidence,)})

    assert _service().compose(limited).safer_example is None


def test_primary_reason_uses_priority_and_stable_evidence_id_tie_breaking() -> None:
    snapshot = _message_snapshot()
    source = snapshot.suspicious_evidence[0]
    first = source.model_copy(update={"evidence_id": "message_z_tie"})
    second = source.model_copy(update={"evidence_id": "message_a_tie"})
    tied = snapshot.model_copy(update={"suspicious_evidence": (first, second)})

    result = _service().compose(tied)

    assert result.primary_explanation.evidence_ids == ["message_a_tie"]


def test_teaching_cards_merge_evidence_for_the_same_concept() -> None:
    snapshot = _message_snapshot()
    credential = next(
        item
        for item in snapshot.suspicious_evidence
        if item.evidence_id == "message_credential_request"
    )
    verification_code = credential.model_copy(
        update={"evidence_id": "message_verification_code_request"}
    )
    repeated_concept = snapshot.model_copy(
        update={"suspicious_evidence": (credential, verification_code)}
    )

    result = _service().compose(repeated_concept)

    assert len(result.teaching_cards) == 1
    assert result.teaching_cards[0].educational_concept is (
        EducationalConcept.CREDENTIAL_REQUESTS
    )
    assert result.teaching_cards[0].evidence_ids == [
        "message_credential_request",
        "message_verification_code_request",
    ]


def test_user_context_alone_cannot_become_primary_reason() -> None:
    snapshot = _url_snapshot()
    context = snapshot.suspicious_evidence[0].model_copy(
        update={
            "evidence_id": "user_context_only",
            "category": EvidenceCategory.USER_CONTEXT,
            "source": EvidenceSource.USER_CONTEXT,
            "user_provided": True,
            "educational_concept": EducationalConcept.SAFE_VERIFICATION,
        }
    )
    contextual = snapshot.model_copy(update={"suspicious_evidence": (context,)})

    result = _service().compose(contextual)

    assert result.primary_explanation.claim_id == "primary_limited_findings"
    assert "user_context_only" not in result.primary_explanation.evidence_ids


def test_immediate_action_and_next_steps_preserve_detector_provenance() -> None:
    snapshot = _message_snapshot()
    result = _service().compose(snapshot)

    assert result.immediate_safe_action.summary == snapshot.recommended_action.summary
    assert result.immediate_safe_action.source_action_id == result.recommended_action_id
    assert [item.text for item in result.next_steps] == (
        snapshot.recommended_action.steps[:4]
    )
    assert [item.source_step_index for item in result.next_steps] == list(
        range(len(result.next_steps))
    )


def test_response_does_not_reproduce_private_evidence_values() -> None:
    snapshot = _message_snapshot()
    evidence = snapshot.suspicious_evidence[0].model_copy(
        update={
            "title": "Private jane@example.com value",
            "explanation": (
                "Private input included 123 Main Street, 312-555-0100, code 928441, "
                "and https://private.example/path?token=secret#fragment."
            ),
        }
    )
    private = snapshot.model_copy(update={"suspicious_evidence": (evidence,)})

    serialized = _service().compose(private).model_dump_json()

    for prohibited in (
        "jane@example.com",
        "123 Main Street",
        "312-555-0100",
        "928441",
        "private.example",
        "token=secret",
        "#fragment",
    ):
        assert prohibited not in serialized


def test_composition_is_deterministically_repeatable() -> None:
    snapshot = _message_snapshot()

    first = _service().compose(snapshot).model_dump_json()
    second = _service().compose(snapshot).model_dump_json()

    assert first == second


def test_grounding_rejects_changed_labels_and_unknown_evidence() -> None:
    snapshot = _message_snapshot()
    response = _service().compose(snapshot)
    changed_risk = response.model_copy(update={"risk": RiskLevel.LOW_RISK})
    changed_primary = response.primary_explanation.model_copy(
        update={"evidence_ids": ["unknown_evidence"]}
    )

    with pytest.raises(ResultExperienceGroundingError, match="labels changed"):
        validate_grounding(changed_risk, snapshot)
    with pytest.raises(ResultExperienceGroundingError, match="unknown evidence"):
        validate_grounding(
            response.model_copy(update={"primary_explanation": changed_primary}),
            snapshot,
        )


def test_grounding_rejects_unknown_anatomy_action_reference() -> None:
    snapshot = _message_snapshot()
    response = _service().compose(snapshot)
    changed_item = response.attack_anatomy.items[-1].model_copy(
        update={"source_action_id": "unknown_action"}
    )
    changed_anatomy = response.attack_anatomy.model_copy(
        update={"items": [*response.attack_anatomy.items[:-1], changed_item]}
    )

    with pytest.raises(ResultExperienceGroundingError, match="unknown requested"):
        validate_grounding(
            response.model_copy(update={"attack_anatomy": changed_anatomy}),
            snapshot,
        )


def test_duplication_governance_rejects_cross_section_sentence_copy() -> None:
    response = _service().compose(_message_snapshot())
    duplicated = response.reusable_lessons[0].model_copy(
        update={"takeaway": response.teaching_cards[0].observed}
    )

    with pytest.raises(ResultExperienceMalformedError, match="duplicate"):
        validate_no_obvious_duplication(
            response.model_copy(update={"reusable_lessons": [duplicated]})
        )


def test_duplication_governance_rejects_repeated_teaching_concepts() -> None:
    response = _service().compose(_message_snapshot())
    duplicate = response.teaching_cards[0].model_copy(
        update={"finding_id": "duplicate_teaching_finding"}
    )

    with pytest.raises(ResultExperienceMalformedError, match="duplicate"):
        validate_no_obvious_duplication(
            response.model_copy(
                update={"teaching_cards": [*response.teaching_cards, duplicate]}
            )
        )

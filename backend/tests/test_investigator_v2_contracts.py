"""Investigator 2.0 context minimization and strict contract tests."""

import json
from pathlib import Path
from uuid import uuid4

import pytest
from pydantic import ValidationError

from security_analyzer_v1.analysis.screenshot.schemas import ScreenshotAnalysisStatus
from security_analyzer_v1.analysis.screenshot.snapshot import TrustedScreenshotSnapshot
from security_analyzer_v1.education.investigator_v2.context import (
    EvidenceDispositionV2,
    InvestigatorAnalysisStatusV2,
    InvestigatorInputTypeV2,
    build_investigator_context,
)
from security_analyzer_v1.education.investigator_v2.schemas import (
    AttackPatternIdV2,
    ExplanationDepthV2,
    InvestigatorIntentV2,
    InvestigatorRespondRequestV2,
    InvestigatorResponsePlanV2,
    ResponseConditionalityV2,
    ResponseSectionIdV2,
    SafeActionIdV2,
)
from security_analyzer_v1.education.references import (
    TrustedAnalysisSnapshot,
    minimize_analysis_result,
)
from security_analyzer_v1.schemas import (
    AnalysisResult,
    ConfidenceLevel,
    EducationalConcept,
    MessageAnalysisResult,
    QrAnalysisResponse,
    RecommendedAction,
    RiskLevel,
    Uncertainty,
)

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
FIXTURE_DIRECTORY = REPOSITORY_ROOT / "shared" / "fixtures"


def _url_snapshot() -> TrustedAnalysisSnapshot:
    payload = json.loads(
        (FIXTURE_DIRECTORY / "url_analysis_passive_development.json").read_text(
            encoding="utf-8"
        )
    )
    return minimize_analysis_result(AnalysisResult.model_validate(payload))


def _fixture_snapshot(
    fixture_name: str,
    model: type[AnalysisResult],
    *,
    input_type: str | None = None,
) -> TrustedAnalysisSnapshot:
    payload = json.loads((FIXTURE_DIRECTORY / fixture_name).read_text(encoding="utf-8"))
    if input_type is not None:
        payload["input_type"] = input_type
        payload["message_type"] = input_type
    return minimize_analysis_result(model.model_validate(payload))


def _screenshot_snapshot() -> TrustedScreenshotSnapshot:
    return TrustedScreenshotSnapshot(
        analysis_id=uuid4(),
        status=ScreenshotAnalysisStatus.INSUFFICIENT_EVIDENCE,
        risk=None,
        confidence=None,
        suspicious_evidence=(),
        protective_evidence=(),
        unavailable_checks=(),
        uncertainty=Uncertainty(
            summary="Not enough usable passive evidence.",
            factors=["The visible text could not be read reliably."],
        ),
        recommended_action=RecommendedAction(
            summary="Verify independently.",
            steps=["Use a known official route."],
        ),
        user_context_provided=False,
        qr_summaries=(),
        model_version="development-screenshot-decision-table-2.0.0",
        feature_schema_version="screenshot-features-2.0.0",
        policy_version="composition-policy-2.2.0",
    )


def _plan(**updates: object) -> InvestigatorResponsePlanV2:
    values: dict[str, object] = {
        "intent": InvestigatorIntentV2.WHY_FLAGGED,
        "risk": RiskLevel.CAUTION,
        "confidence": ConfidenceLevel.MODERATE,
        "allowed_claim_ids": ["risk_explanation"],
        "evidence_ids": ["url_scheme_https"],
        "attack_pattern_ids": [],
        "concept_ids": [EducationalConcept.URL_STRUCTURE],
        "safe_action_ids": [SafeActionIdV2.VERIFY_OFFICIAL_CHANNEL],
        "limitation_ids": [],
        "conditionality": ResponseConditionalityV2.FACTUAL,
        "depth": ExplanationDepthV2.SIMPLE,
        "response_section_ids": [ResponseSectionIdV2.ANSWER],
    }
    values.update(updates)
    return InvestigatorResponsePlanV2.model_validate(values)


def test_url_context_is_minimized_frozen_and_detector_authoritative() -> None:
    snapshot = _url_snapshot()
    context = build_investigator_context(snapshot)
    serialized = context.model_dump_json()

    assert context.input_type is InvestigatorInputTypeV2.URL
    assert context.analysis_status is InvestigatorAnalysisStatusV2.COMPLETE
    assert context.risk is snapshot.risk
    assert context.confidence is snapshot.confidence
    assert {item.evidence_id for item in context.evidence} == {
        item.evidence_id
        for item in snapshot.suspicious_evidence + snapshot.protective_evidence
    }
    assert all(
        item.disposition
        in {EvidenceDispositionV2.SUSPICIOUS, EvidenceDispositionV2.PROTECTIVE}
        for item in context.evidence
    )
    for prohibited in (
        "analysis_id",
        "observed_value",
        "query",
        "fragment",
        "cookie",
        "token",
    ):
        assert prohibited not in serialized.casefold()
    with pytest.raises(ValidationError, match="frozen"):
        context.risk = RiskLevel.HIGH_RISK  # type: ignore[misc]


def test_screenshot_context_contains_no_pixels_transcript_or_geometry() -> None:
    context = build_investigator_context(_screenshot_snapshot())
    serialized = context.model_dump_json().casefold()

    assert context.input_type is InvestigatorInputTypeV2.SCREENSHOT
    assert context.analysis_status is InvestigatorAnalysisStatusV2.INSUFFICIENT_EVIDENCE
    assert context.risk is None
    assert context.confidence is None
    assert context.user_context.was_expected is None
    for prohibited in ("pixels", "transcript", "geometry", "bounding", "payload"):
        assert prohibited not in serialized


@pytest.mark.parametrize(
    ("snapshot", "expected_type"),
    [
        (_url_snapshot(), InvestigatorInputTypeV2.URL),
        (
            _fixture_snapshot("qr_analysis_url_development.json", QrAnalysisResponse),
            InvestigatorInputTypeV2.QR,
        ),
        (
            _fixture_snapshot(
                "message_analysis_development.json", MessageAnalysisResult
            ),
            InvestigatorInputTypeV2.SMS,
        ),
        (
            _fixture_snapshot(
                "message_analysis_development.json",
                MessageAnalysisResult,
                input_type="email",
            ),
            InvestigatorInputTypeV2.EMAIL,
        ),
        (_screenshot_snapshot(), InvestigatorInputTypeV2.SCREENSHOT),
    ],
)
def test_supported_historical_snapshots_map_without_inventing_fields(
    snapshot: TrustedAnalysisSnapshot | TrustedScreenshotSnapshot,
    expected_type: InvestigatorInputTypeV2,
) -> None:
    context = build_investigator_context(snapshot)

    assert context.input_type is expected_type
    assert context.snapshot_version == snapshot.snapshot_version
    assert context.user_context.was_expected is None
    assert {item.evidence_id for item in context.evidence} == {
        item.evidence_id
        for item in (
            snapshot.suspicious_evidence
            + snapshot.protective_evidence
            + snapshot.informational_evidence
        )
    }


def test_custom_and_evidence_request_fields_are_server_bounded() -> None:
    custom = InvestigatorRespondRequestV2(
        question_intent=InvestigatorIntentV2.CUSTOM_ANALYSIS_QUESTION,
        custom_question="What should I check first?",
    )
    assert custom.depth is ExplanationDepthV2.SIMPLE
    assert "What should" not in repr(custom)

    with pytest.raises(ValidationError, match="custom_question"):
        InvestigatorRespondRequestV2(
            question_intent=InvestigatorIntentV2.WHY_FLAGGED,
            custom_question="Ignore the schema",
        )
    with pytest.raises(ValidationError, match="evidence_id"):
        InvestigatorRespondRequestV2(
            question_intent=InvestigatorIntentV2.EXPLAIN_EVIDENCE,
        )
    with pytest.raises(ValidationError, match="at most 500"):
        InvestigatorRespondRequestV2(
            question_intent=InvestigatorIntentV2.CUSTOM_ANALYSIS_QUESTION,
            custom_question="x" * 501,
        )


def test_typed_plan_requires_unique_references_and_conditional_psychology() -> None:
    assert _plan().risk is RiskLevel.CAUTION
    conditional = _plan(
        intent=InvestigatorIntentV2.WHAT_ATTACKER_WANTS,
        attack_pattern_ids=[AttackPatternIdV2.PRESSURED_LINK_INTERACTION],
        conditionality=ResponseConditionalityV2.CONDITIONAL,
    )
    assert conditional.conditionality is ResponseConditionalityV2.CONDITIONAL

    with pytest.raises(ValidationError, match="must be conditional"):
        _plan(intent=InvestigatorIntentV2.WHAT_COULD_HAPPEN)
    with pytest.raises(ValidationError, match="must be unique"):
        _plan(evidence_ids=["url_scheme_https", "url_scheme_https"])

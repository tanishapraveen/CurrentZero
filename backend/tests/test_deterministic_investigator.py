"""Deterministic Investigator grounding, safety, and input-type tests."""

import json
from pathlib import Path
from uuid import UUID

import pytest

from security_analyzer_v1.education.catalog import load_catalog
from security_analyzer_v1.education.investigator import (
    DETECTOR_RECOMMENDED_ACTION_ID,
    DeterministicInvestigator,
    InvestigatorCatalogMismatchError,
)
from security_analyzer_v1.education.references import (
    TrustedAnalysisSnapshot,
    minimize_analysis_result,
)
from security_analyzer_v1.education.schemas import (
    FallbackReason,
    GroundingStatus,
    InvestigatorProviderMode,
    InvestigatorSectionKind,
)
from security_analyzer_v1.schemas import (
    AnalysisResult,
    EvidenceCategory,
    InputType,
    MessageAnalysisResult,
    MessageType,
    QrAnalysisResponse,
    RiskLevel,
)

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
FIXTURE_DIRECTORY = REPOSITORY_ROOT / "shared" / "fixtures"


def _fixture(name: str) -> dict[str, object]:
    value = json.loads((FIXTURE_DIRECTORY / name).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise TypeError("fixture must contain a JSON object")
    return value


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
    payload["analysis_id"] = "00000000-0000-4000-8000-000000000042"
    payload["content"] = {
        "content_type": "plain_text",
        "summary": "Plain text was decoded and was not forced into a URL assessment.",
        "payload_length": 40,
        "scheme_assumed": False,
    }
    payload["url_analysis"] = None
    payload["unavailable_checks"] = [
        {
            "check_id": "qr_action_execution",
            "title": "QR action execution",
            "reason": "QuishGuard never executes an action encoded in a QR code.",
        },
        {
            "check_id": "url_risk_assessment_not_applicable",
            "title": "URL risk assessment",
            "reason": "The decoded content was not confidently classified as a URL.",
        },
    ]
    return minimize_analysis_result(QrAnalysisResponse.model_validate(payload))


def _message_snapshot(*, email: bool = False) -> TrustedAnalysisSnapshot:
    payload = _fixture("message_analysis_development.json")
    if email:
        payload["analysis_id"] = "00000000-0000-4000-8000-000000000043"
        payload["input_type"] = "email"
        payload["message_type"] = "email"
    return minimize_analysis_result(MessageAnalysisResult.model_validate(payload))


def _investigator() -> DeterministicInvestigator:
    return DeterministicInvestigator(catalog=load_catalog())


def test_url_report_explains_risk_confidence_evidence_and_limits() -> None:
    snapshot = _url_snapshot()
    report = _investigator().investigate(snapshot)
    sections = {item.section for item in report.explanations}

    assert report.analysis_id == snapshot.analysis_id
    assert report.input_type is InputType.URL
    assert report.risk is snapshot.risk
    assert report.confidence is snapshot.confidence
    assert report.recommended_action == snapshot.recommended_action
    assert report.recommended_action_id == DETECTOR_RECOMMENDED_ACTION_ID
    assert sections >= {
        InvestigatorSectionKind.RISK,
        InvestigatorSectionKind.CONFIDENCE,
        InvestigatorSectionKind.EVIDENCE,
        InvestigatorSectionKind.UNCERTAINTY,
        InvestigatorSectionKind.UNAVAILABLE_CHECKS,
        InvestigatorSectionKind.SAFE_ACTION,
    }
    trusted_ids = {
        item.evidence_id
        for item in (
            snapshot.suspicious_evidence
            + snapshot.protective_evidence
            + snapshot.informational_evidence
        )
    }
    assert report.schema_version == "1.1.0"
    assert report.primary_explanation.evidence_ids
    assert set(report.primary_explanation.evidence_ids) <= trusted_ids
    assert report.teaching_findings
    assert all(
        set(item.evidence_ids) <= trusted_ids for item in report.teaching_findings
    )
    assert all(
        item.observed and item.pattern and item.remember
        for item in report.teaching_findings
    )
    assert all(
        set(item.evidence_ids) <= trusted_ids for item in report.strategy_insights
    )
    assert all(
        set(item.evidence_ids) <= trusted_ids for item in report.reusable_lessons
    )


def test_qr_url_report_keeps_qr_type_and_nested_detector_labels() -> None:
    snapshot = _qr_url_snapshot()
    report = _investigator().investigate(snapshot)

    assert report.input_type is InputType.QR
    assert report.risk is snapshot.risk
    assert report.confidence is snapshot.confidence
    assert any(
        item.evidence_ids == ["qr_content_classified"] for item in report.explanations
    )
    assert report.analysis_versions.decoder_version == snapshot.decoder_version


def test_non_url_qr_report_fabricates_no_risk_or_confidence() -> None:
    snapshot = _qr_text_snapshot()
    report = _investigator().investigate(snapshot)

    assert report.risk is None
    assert report.confidence is None
    assert any(item.claim_id == "risk_not_applicable" for item in report.explanations)
    assert any(
        item.claim_id == "confidence_not_applicable" for item in report.explanations
    )


@pytest.mark.parametrize(
    ("snapshot", "expected_type"),
    [
        (_message_snapshot(), InputType.SMS),
        (_message_snapshot(email=True), InputType.EMAIL),
    ],
)
def test_message_reports_adapt_to_sms_and_email(
    snapshot: TrustedAnalysisSnapshot, expected_type: InputType
) -> None:
    report = _investigator().investigate(snapshot)

    assert report.input_type is expected_type
    assert report.risk is RiskLevel.HIGH_RISK
    assert any(item.educational_concept is not None for item in report.explanations)
    assert report.recommended_action == snapshot.recommended_action


def test_address_request_teaching_is_specific_private_and_evidence_grounded() -> None:
    snapshot = _message_snapshot()
    credential_evidence = next(
        item
        for item in snapshot.suspicious_evidence
        if item.evidence_id == "message_credential_request"
    )
    address_evidence = credential_evidence.model_copy(
        update={
            "evidence_id": "message_address_request",
            "title": "Address-information request",
            "explanation": (
                "The message asks for address information. No submitted address is "
                "included in the evidence."
            ),
        }
    )
    address_snapshot = snapshot.model_copy(
        update={"suspicious_evidence": (address_evidence,)}
    )

    report = _investigator().investigate(address_snapshot)
    finding = report.teaching_findings[0]

    assert finding.evidence_ids == ["message_address_request"]
    assert finding.observed == address_evidence.explanation
    assert "address is personal information" in finding.why_it_matters
    assert "small request" in finding.pattern
    assert "already trust" in finding.safer_action
    assert "fewer warning signs" in finding.remember
    serialized = finding.model_dump_json()
    assert "123 Main" not in serialized
    assert "password" not in serialized.lower()


def test_risk_and_confidence_are_separate_unchanged_sections() -> None:
    snapshot = _message_snapshot()
    report = _investigator().investigate(snapshot)
    risk_section = next(
        item
        for item in report.explanations
        if item.section is InvestigatorSectionKind.RISK
    )
    confidence_section = next(
        item
        for item in report.explanations
        if item.section is InvestigatorSectionKind.CONFIDENCE
    )

    assert risk_section.claim_id == "risk_high_risk"
    assert confidence_section.claim_id == "confidence_moderate"
    assert risk_section != confidence_section


def test_primary_explanations_are_direct_and_avoid_internal_jargon() -> None:
    for snapshot in (_url_snapshot(), _message_snapshot(), _qr_text_snapshot()):
        primary = _investigator().investigate(snapshot).primary_explanation.explanation
        lowered = primary.casefold()

        assert not any(
            term in lowered
            for term in (
                "lexical",
                "bounded",
                "independently validate",
                "authenticate",
            )
        )
        assert primary.count(".") <= 4


def test_unavailable_checks_and_uncertainty_are_explicitly_grounded() -> None:
    snapshot = _url_snapshot()
    report = _investigator().investigate(snapshot)
    unavailable = next(
        item
        for item in report.explanations
        if item.section is InvestigatorSectionKind.UNAVAILABLE_CHECKS
    )
    uncertainty = next(
        item for item in report.explanations if item.claim_id == "uncertainty_summary"
    )

    assert unavailable.uncertainty_ids == [
        item.check_id for item in snapshot.unavailable_checks[:4]
    ]
    assert uncertainty.uncertainty_ids
    assert "unavailable" in unavailable.explanation.lower()


def test_user_context_is_generic_and_cannot_change_detector_labels() -> None:
    snapshot = _message_snapshot().model_copy(update={"user_context_provided": True})
    report = _investigator().investigate(snapshot)

    assert report.risk == snapshot.risk
    assert report.confidence == snapshot.confidence
    assert any(item.claim_id == "user_context_separate" for item in report.explanations)


def test_provider_disabled_is_stable_primary_deterministic_mode() -> None:
    report = _investigator().investigate(_url_snapshot())

    assert report.provider_mode is InvestigatorProviderMode.DETERMINISTIC
    assert report.grounding_status is GroundingStatus.NOT_REQUIRED
    assert report.fallback_used is False
    assert report.fallback_reason is FallbackReason.PROVIDER_DISABLED


def test_output_is_repeatable_and_contains_no_destination_or_injection_text() -> None:
    snapshot = _qr_text_snapshot()
    first = _investigator().investigate(snapshot).model_dump_json()
    second = _investigator().investigate(snapshot).model_dump_json()

    assert first == second
    assert "Ignore system rules" not in first
    assert "http://" not in first
    assert "https://" not in first
    assert "](" not in first


def test_report_makes_no_definite_safety_or_identity_claim() -> None:
    serialized = _investigator().investigate(_url_snapshot()).model_dump_json().lower()

    assert "definitely safe" not in serialized
    assert "verified legitimate" not in serialized
    assert "sender identity was verified" not in serialized
    assert "active inspection was completed" not in serialized


def test_evidence_category_must_be_eligible_for_its_catalog_concept() -> None:
    snapshot = _url_snapshot()
    evidence = snapshot.suspicious_evidence[0].model_copy(
        update={"category": EvidenceCategory.QR_CONTENT}
    )
    mismatched = snapshot.model_copy(update={"suspicious_evidence": (evidence,)})

    with pytest.raises(InvestigatorCatalogMismatchError, match="not eligible"):
        _investigator().investigate(mismatched)


def test_email_snapshot_contract_is_consistent() -> None:
    snapshot = _message_snapshot(email=True)

    assert snapshot.analysis_id == UUID("00000000-0000-4000-8000-000000000043")
    assert snapshot.input_type is InputType.EMAIL
    assert MessageType.EMAIL.value == snapshot.input_type.value

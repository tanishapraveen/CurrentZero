"""Passive URL service orchestration and result-building tests."""

import json
from datetime import UTC, datetime
from unittest.mock import patch
from uuid import UUID

from security_analyzer_v1.analysis.url.result_builder import PassiveUrlResultBuilder
from security_analyzer_v1.analysis.url.service import PassiveUrlAnalysisService
from security_analyzer_v1.schemas import (
    AnalysisStage,
    AnalysisStatus,
    ConfidenceLevel,
    RiskLevel,
    UrlAnalysisRequest,
    UserContext,
)

FIXED_ID = UUID("00000000-0000-4000-8000-000000000002")
FIXED_TIME = datetime(2026, 2, 1, tzinfo=UTC)


def _service() -> PassiveUrlAnalysisService:
    return PassiveUrlAnalysisService(
        result_builder=PassiveUrlResultBuilder(
            id_factory=lambda: FIXED_ID,
            clock=lambda: FIXED_TIME,
        )
    )


def test_complete_passive_result_contains_separate_risk_and_confidence() -> None:
    result = _service().analyze(
        UrlAnalysisRequest(url="https://paypal-login.example.com/verify")
    )

    assert result.analysis_id == FIXED_ID
    assert result.status is AnalysisStatus.COMPLETE
    assert result.stage is AnalysisStage.PASSIVE_ANALYSIS
    assert result.preliminary is False
    assert result.risk is not None
    assert result.risk.level is RiskLevel.HIGH_RISK
    assert result.confidence is not None
    assert result.confidence.level is ConfidenceLevel.MODERATE
    assert result.model_version == "development-rule-predictor-1.0.0"
    assert result.feature_schema_version == "url-lexical-1.1.0"
    assert result.policy_version == "passive-url-policy-1.0.0"
    assert result.created_at == result.updated_at == FIXED_TIME


def test_low_risk_result_never_claims_safe() -> None:
    result = _service().analyze(UrlAnalysisRequest(url="https://example.com/"))

    assert result.risk is not None
    assert result.risk.level is RiskLevel.LOW_RISK
    assert result.risk.level.value != "safe"
    assert "does not prove safety" in result.recommended_action.summary.lower()


def test_primary_result_language_avoids_release_jargon() -> None:
    result = _service().analyze(
        UrlAnalysisRequest(url="https://paypal-login.example.com/verify")
    )
    assert result.confidence is not None
    primary_copy = " ".join(
        [
            result.confidence.rationale,
            result.uncertainty.summary,
            *result.uncertainty.factors,
            result.recommended_action.summary,
            *result.recommended_action.steps,
            *(item.explanation for item in result.suspicious_evidence),
            *(item.explanation for item in result.protective_evidence),
        ]
    ).lower()

    for jargon in ("lexical", "bounded", "authenticate", "independently"):
        assert jargon not in primary_copy


def test_context_is_separate_and_cannot_downgrade_risk() -> None:
    private_context = "user-context-secret"
    request_without_context = UrlAnalysisRequest(
        url="https://user@paypal-login.example.com/verify"
    )
    request_with_context = UrlAnalysisRequest(
        url=request_without_context.url,
        user_context=UserContext(
            expected=True,
            source_description=private_context,
        ),
    )

    without_context = _service().analyze(request_without_context)
    with_context = _service().analyze(request_with_context)

    assert without_context.risk == with_context.risk
    assert with_context.risk is not None
    assert with_context.risk.level is RiskLevel.HIGH_RISK
    assert with_context.user_context_summary is not None
    assert "did not alter" in with_context.user_context_summary.summary
    assert private_context not in with_context.model_dump_json()


def test_result_discloses_every_unavailable_active_check() -> None:
    result = _service().analyze(UrlAnalysisRequest(url="https://example.com/"))

    assert {item.check_id for item in result.unavailable_checks} == {
        "active_destination_inspection",
        "dns_and_network_location",
        "redirect_chain",
        "certificate_and_reputation",
    }
    assert "did not contact" in result.uncertainty.factors[0]


def test_pipeline_does_not_connect_or_echo_private_query_values() -> None:
    private_value = "private-query-value"
    with patch("socket.socket.connect", side_effect=AssertionError("network used")):
        result = _service().analyze(
            UrlAnalysisRequest(
                url=f"https://example.com/login?ordinary={private_value}"
            )
        )

    assert private_value not in json.dumps(result.model_dump(mode="json"))

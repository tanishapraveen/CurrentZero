"""Schema serialization and invariant tests."""

from datetime import UTC, datetime
from uuid import UUID

import pytest
from pydantic import ValidationError

from security_analyzer_v1.schemas import (
    AnalysisResult,
    AnalysisStage,
    AnalysisStatus,
    ConfidenceAssessment,
    ConfidenceLevel,
    ContextualCaution,
    InputType,
    MessageAnalysisRequest,
    MessageAnalysisResult,
    MessageType,
    MessageUrlAnalysis,
    QrAnalysisRequest,
    QrAnalysisResponse,
    QrContentSummary,
    QrContentType,
    QrImageMediaType,
    RecommendedAction,
    RequestedAction,
    RequestedActionType,
    RiskAssessment,
    RiskLevel,
    Uncertainty,
    UrlAnalysisRequest,
    UrlProcessingSummary,
    UrlSubanalysisFailure,
    UserContext,
)
from security_analyzer_v1.services import DevelopmentFixtureProvider

FIXED_ID = UUID("00000000-0000-4000-8000-000000000001")
FIXED_TIME = datetime(2026, 1, 1, tzinfo=UTC)


def fixture_provider() -> DevelopmentFixtureProvider:
    return DevelopmentFixtureProvider(
        id_factory=lambda: FIXED_ID,
        clock=lambda: FIXED_TIME,
    )


def test_development_result_serializes_with_versioned_fields() -> None:
    result = fixture_provider().analyze(UrlAnalysisRequest(url="example.com/path"))
    payload = result.model_dump(mode="json")

    assert payload["schema_version"] == "1.1.0"
    assert payload["risk"] == {"level": "caution"}
    assert payload["confidence"]["level"] == "low"
    assert payload["preliminary"] is False
    assert payload["status"] == "complete"
    assert payload["model_version"] == "development-fixture-1.0.0"


def test_optional_context_is_summarized_without_echoing_content() -> None:
    secret_context = "private source details"
    result = fixture_provider().analyze(
        UrlAnalysisRequest(
            url="https://example.com",
            user_context=UserContext(source_description=secret_context),
        )
    )
    payload = result.model_dump_json()

    assert result.user_context_summary is not None
    assert secret_context not in payload


def test_failed_result_cannot_fabricate_risk_or_confidence() -> None:
    with pytest.raises(ValidationError, match="failed analyses cannot include"):
        AnalysisResult(
            analysis_id=FIXED_ID,
            input_type=InputType.URL,
            status=AnalysisStatus.FAILED,
            stage=AnalysisStage.VALIDATION,
            preliminary=False,
            risk=RiskAssessment(level=RiskLevel.CAUTION),
            confidence=ConfidenceAssessment(
                level=ConfidenceLevel.LOW, rationale="Not meaningful."
            ),
            suspicious_evidence=[],
            protective_evidence=[],
            unavailable_checks=[],
            uncertainty=Uncertainty(
                summary="Validation failed.", factors=["No valid input."]
            ),
            recommended_action=RecommendedAction(
                summary="Correct the input.", steps=["Enter a valid URL."]
            ),
            user_context_summary=None,
            model_version="none",
            feature_schema_version="none",
            policy_version="fixture-policy-1.0.0",
            created_at=FIXED_TIME,
            updated_at=FIXED_TIME,
        )


def test_failed_result_with_null_assessments_is_valid() -> None:
    result = AnalysisResult(
        analysis_id=FIXED_ID,
        input_type=InputType.URL,
        status=AnalysisStatus.FAILED,
        stage=AnalysisStage.VALIDATION,
        preliminary=False,
        risk=None,
        confidence=None,
        suspicious_evidence=[],
        protective_evidence=[],
        unavailable_checks=[],
        uncertainty=Uncertainty(
            summary="Validation failed.", factors=["No valid input."]
        ),
        recommended_action=RecommendedAction(
            summary="Correct the input.", steps=["Enter a valid URL."]
        ),
        user_context_summary=None,
        model_version="none",
        feature_schema_version="none",
        policy_version="fixture-policy-1.0.0",
        created_at=FIXED_TIME,
        updated_at=FIXED_TIME,
    )

    assert result.risk is None
    assert result.confidence is None


@pytest.mark.parametrize(
    "value",
    ["", "   ", "not a url", "mailto:user@example.com", "http://", "https://x:bad"],
)
def test_url_request_rejects_blank_or_malformed_input(value: str) -> None:
    with pytest.raises(ValidationError):
        UrlAnalysisRequest(url=value)


def test_schemeless_input_is_accepted_without_mutation() -> None:
    request = UrlAnalysisRequest(url="example.com/path")

    assert request.url == "example.com/path"


def test_qr_request_hides_raw_content_and_accepts_supported_metadata() -> None:
    request = QrAnalysisRequest(
        filename="sample.png",
        declared_media_type=QrImageMediaType.PNG,
        image_base64="AAAA",
    )

    assert "AAAA" not in repr(request)
    assert request.filename == "sample.png"


@pytest.mark.parametrize("filename", ["sample.gif", "../sample.png", "x", ".."])
def test_qr_request_rejects_unsupported_or_unsafe_filename(filename: str) -> None:
    with pytest.raises(ValidationError):
        QrAnalysisRequest(
            filename=filename,
            declared_media_type=QrImageMediaType.PNG,
            image_base64="AAAA",
        )


def test_message_requires_explicit_type_and_hides_body() -> None:
    request = MessageAnalysisRequest(
        message_type=MessageType.EMAIL,
        body="A bounded message body",
        subject="A subject",
    )

    assert request.message_type is MessageType.EMAIL
    assert request.body not in repr(request)


def test_sms_rejects_email_subject_metadata() -> None:
    with pytest.raises(ValidationError, match="subject is supported only"):
        MessageAnalysisRequest(
            message_type=MessageType.SMS,
            body="A text message",
            subject="Not valid for SMS",
        )


def _common_qr_fields() -> dict[str, object]:
    return {
        "analysis_id": FIXED_ID,
        "status": AnalysisStatus.COMPLETE,
        "stage": AnalysisStage.RESULT,
        "preliminary": False,
        "unavailable_checks": [],
        "uncertainty": Uncertainty(
            summary="Only the decoded content was classified.",
            factors=["No QR action was executed."],
        ),
        "recommended_action": RecommendedAction(
            summary="Review the content without executing it.",
            steps=["Verify the source separately."],
        ),
        "user_context_summary": None,
        "decoder_version": "decoder-1.0.0",
        "policy_version": "qr-policy-1.0.0",
        "created_at": FIXED_TIME,
        "updated_at": FIXED_TIME,
    }


def _qr_result(**overrides: object) -> QrAnalysisResponse:
    data = _common_qr_fields()
    data.update(overrides)
    return QrAnalysisResponse.model_validate(data)


def test_non_url_qr_contract_has_no_url_risk_assessment() -> None:
    result = _qr_result(
        content=QrContentSummary(
            content_type=QrContentType.PLAIN_TEXT,
            summary="Plain text was decoded.",
            payload_length=12,
        ),
        url_analysis=None,
    )

    assert result.url_analysis is None
    assert "risk" not in result.model_dump(mode="json")


def test_qr_url_contract_requires_url_analysis() -> None:
    with pytest.raises(ValidationError, match="URL content must include"):
        _qr_result(
            content=QrContentSummary(
                content_type=QrContentType.URL,
                summary="A URL was decoded.",
                payload_length=20,
            ),
            url_analysis=None,
        )


def test_qr_contract_rejects_url_analysis_for_plain_text() -> None:
    url_result = fixture_provider().analyze(UrlAnalysisRequest(url="example.com"))
    with pytest.raises(ValidationError, match="URL content must include"):
        _qr_result(
            content=QrContentSummary(
                content_type=QrContentType.PLAIN_TEXT,
                summary="Plain text was decoded.",
                payload_length=12,
            ),
            url_analysis=url_result,
        )


def test_qr_contract_rejects_assumed_scheme_for_non_url() -> None:
    with pytest.raises(ValidationError, match="scheme_assumed"):
        QrContentSummary(
            content_type=QrContentType.PLAIN_TEXT,
            summary="Plain text was decoded.",
            payload_length=12,
            scheme_assumed=True,
        )


def test_qr_contract_rejects_wrong_nested_type_status_and_time() -> None:
    url_result = fixture_provider().analyze(UrlAnalysisRequest(url="example.com"))
    wrong_type = url_result.model_copy(update={"input_type": InputType.QR})
    common = _common_qr_fields()
    content = QrContentSummary(
        content_type=QrContentType.URL,
        summary="A URL was decoded.",
        payload_length=12,
    )
    with pytest.raises(ValidationError, match="retain URL input type"):
        _qr_result(**common, content=content, url_analysis=wrong_type)
    with pytest.raises(ValidationError, match="complete or partial"):
        _qr_result(
            **(common | {"status": AnalysisStatus.FAILED}),
            content=content,
            url_analysis=url_result,
        )
    with pytest.raises(ValidationError, match="updated_at cannot precede"):
        _qr_result(
            **(common | {"updated_at": datetime(2025, 1, 1, tzinfo=UTC)}),
            content=content,
            url_analysis=url_result,
        )


def _message_result_data() -> dict[str, object]:
    result = fixture_provider().analyze(UrlAnalysisRequest(url="example.com"))
    data = result.model_dump()
    data["input_type"] = InputType.EMAIL
    return data


def _message_result(**overrides: object) -> MessageAnalysisResult:
    data = _message_result_data()
    data.update(overrides)
    return MessageAnalysisResult.model_validate(data)


def test_message_result_contract_accepts_bounded_empty_url_summary() -> None:
    result = _message_result(
        message_type=MessageType.EMAIL,
        requested_actions=[],
        url_processing=UrlProcessingSummary(
            detected_count=0,
            unique_count=0,
            analyzed_count=0,
            skipped_count=0,
            failed_count=0,
        ),
        url_analyses=[],
        contextual_caution=ContextualCaution(
            summary="User context warrants separate verification.",
            verification_steps=["Verify through a known channel."],
        ),
    )

    assert result.contextual_caution is not None
    assert result.contextual_caution.affects_technical_risk is False


def test_message_url_subanalysis_supports_result_or_safe_failure() -> None:
    url_result = fixture_provider().analyze(UrlAnalysisRequest(url="example.com"))
    success = MessageUrlAnalysis(occurrence_index=4, analysis=url_result, failure=None)
    failure = MessageUrlAnalysis(
        occurrence_index=9,
        analysis=None,
        failure=UrlSubanalysisFailure(
            code="invalid_url", summary="One extracted URL was invalid."
        ),
    )

    assert success.analysis is not None
    assert failure.failure is not None
    with pytest.raises(ValidationError, match="one result or one failure"):
        MessageUrlAnalysis(occurrence_index=0, analysis=None, failure=None)
    with pytest.raises(ValidationError, match="one result or one failure"):
        MessageUrlAnalysis(
            occurrence_index=0,
            analysis=url_result,
            failure=UrlSubanalysisFailure(code="invalid_url", summary="Invalid URL."),
        )
    wrong_type = url_result.model_copy(update={"input_type": InputType.SMS})
    with pytest.raises(ValidationError, match="retain URL input type"):
        MessageUrlAnalysis(occurrence_index=0, analysis=wrong_type, failure=None)


@pytest.mark.parametrize(
    ("values", "message"),
    [
        (
            {
                "detected_count": 1,
                "unique_count": 2,
                "analyzed_count": 0,
                "skipped_count": 0,
                "failed_count": 0,
            },
            "unique_count",
        ),
        (
            {
                "detected_count": 1,
                "unique_count": 1,
                "analyzed_count": 1,
                "skipped_count": 0,
                "failed_count": 1,
            },
            "processed URL counts",
        ),
        (
            {
                "detected_count": 11,
                "unique_count": 11,
                "analyzed_count": 10,
                "skipped_count": 0,
                "failed_count": 0,
            },
            "skipped_count",
        ),
    ],
)
def test_url_processing_summary_enforces_consistent_counts(
    values: dict[str, int], message: str
) -> None:
    with pytest.raises(ValidationError, match=message):
        UrlProcessingSummary.model_validate(values)


def test_message_result_rejects_type_count_and_evidence_mismatches() -> None:
    data = _message_result_data()
    empty_summary = UrlProcessingSummary(
        detected_count=0,
        unique_count=0,
        analyzed_count=0,
        skipped_count=0,
        failed_count=0,
    )
    with pytest.raises(ValidationError, match="message_type must match"):
        _message_result(
            **data,
            message_type=MessageType.SMS,
            requested_actions=[],
            url_processing=empty_summary,
            url_analyses=[],
            contextual_caution=None,
        )

    url_result = fixture_provider().analyze(UrlAnalysisRequest(url="example.com"))
    subanalysis = MessageUrlAnalysis(
        occurrence_index=0, analysis=url_result, failure=None
    )
    with pytest.raises(ValidationError, match="analyzed_count"):
        _message_result(
            **data,
            message_type=MessageType.EMAIL,
            requested_actions=[],
            url_processing=empty_summary,
            url_analyses=[subanalysis],
            contextual_caution=None,
        )

    evidence_id = (
        fixture_provider()
        .analyze(UrlAnalysisRequest(url="example.com"))
        .suspicious_evidence[0]
        .evidence_id
    )
    action = RequestedAction(
        action_id="verify_account",
        action_type=RequestedActionType.VERIFY_ACCOUNT,
        summary="The message asks for account verification.",
        supporting_evidence_ids=[evidence_id],
    )
    valid = _message_result(
        **data,
        message_type=MessageType.EMAIL,
        requested_actions=[action],
        url_processing=empty_summary,
        url_analyses=[],
        contextual_caution=None,
    )
    assert valid.requested_actions == [action]
    invalid_action = action.model_copy(
        update={"supporting_evidence_ids": ["missing_evidence"]}
    )
    with pytest.raises(ValidationError, match="cite returned evidence"):
        _message_result(
            **data,
            message_type=MessageType.EMAIL,
            requested_actions=[invalid_action],
            url_processing=empty_summary,
            url_analyses=[],
            contextual_caution=None,
        )

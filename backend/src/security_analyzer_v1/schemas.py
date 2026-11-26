"""Versioned API request, result, evidence, and error schemas."""

import re
from datetime import datetime
from enum import StrEnum
from typing import Annotated, Literal, Self
from urllib.parse import urlsplit
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)

SCHEMA_VERSION = "1.1.0"
MAX_QR_IMAGE_BYTES = 5 * 1024 * 1024
MAX_QR_BASE64_LENGTH = ((MAX_QR_IMAGE_BYTES + 2) // 3) * 4
MAX_QR_REQUEST_BODY_BYTES = MAX_QR_BASE64_LENGTH + 32_768
MAX_MESSAGE_BODY_LENGTH = 20_000
MAX_MESSAGE_URLS = 10
# Allows the bounded message fields even when every character is represented by
# a JSON Unicode escape, while still rejecting unbounded request envelopes early.
MAX_MESSAGE_REQUEST_BODY_BYTES = 300_000

NonBlankText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class InputType(StrEnum):
    URL = "url"
    QR = "qr"
    EMAIL = "email"
    SMS = "sms"


class AnalysisStatus(StrEnum):
    CREATED = "created"
    QUEUED = "queued"
    PROCESSING = "processing"
    PARTIAL = "partial"
    COMPLETE = "complete"
    FAILED = "failed"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


class AnalysisStage(StrEnum):
    VALIDATION = "validation"
    DEVELOPMENT_FIXTURE = "development_fixture"
    PASSIVE_ANALYSIS = "passive_analysis"
    QR_VALIDATION = "qr_validation"
    QR_DECODING = "qr_decoding"
    CONTENT_CLASSIFICATION = "content_classification"
    MESSAGE_ANALYSIS = "message_analysis"
    AGGREGATION = "aggregation"
    RESULT = "result"


class RiskLevel(StrEnum):
    LOW_RISK = "low_risk"
    CAUTION = "caution"
    HIGH_RISK = "high_risk"


class ConfidenceLevel(StrEnum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"


class EvidenceCategory(StrEnum):
    DEVELOPMENT_FIXTURE = "development_fixture"
    URL_STRUCTURE = "url_structure"
    DOMAIN = "domain"
    SOCIAL_ENGINEERING = "social_engineering"
    MESSAGE_CONTENT = "message_content"
    REQUESTED_ACTION = "requested_action"
    URL_FINDING = "url_finding"
    QR_CONTENT = "qr_content"
    USER_CONTEXT = "user_context"


class EvidenceImportance(StrEnum):
    INFORMATIONAL = "informational"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class EvidenceSource(StrEnum):
    DEVELOPMENT_FIXTURE = "development_fixture"
    PASSIVE_ANALYSIS = "passive_analysis"
    QR_ANALYSIS = "qr_analysis"
    MESSAGE_ANALYSIS = "message_analysis"
    URL_SUB_ANALYSIS = "url_sub_analysis"
    USER_METADATA = "user_metadata"
    USER_CONTEXT = "user_context"


class EducationalConcept(StrEnum):
    URL_STRUCTURE = "url_structure"
    SUSPICIOUS_DOMAINS = "suspicious_domains"
    URGENCY_AND_SOCIAL_ENGINEERING = "urgency_and_social_engineering"
    CREDENTIAL_REQUESTS = "credential_requests"
    QR_CODE_RISKS = "qr_code_risks"
    SAFE_VERIFICATION = "safe_verification"
    DEVELOPMENT_LIMITATIONS = "development_limitations"


class QrImageMediaType(StrEnum):
    PNG = "image/png"
    JPEG = "image/jpeg"


class QrContentType(StrEnum):
    URL = "url"
    PLAIN_TEXT = "plain_text"
    EMAIL_ACTION = "email_action"
    TELEPHONE_ACTION = "telephone_action"
    SMS_ACTION = "sms_action"
    WIFI_CONFIGURATION = "wifi_configuration"
    UNSUPPORTED = "unsupported"


class MessageType(StrEnum):
    EMAIL = "email"
    SMS = "sms"


class SenderRecognition(StrEnum):
    RECOGNIZED = "recognized"
    UNKNOWN = "unknown"
    UNSURE = "unsure"


class RequestedActionType(StrEnum):
    OPEN_LINK = "open_link"
    PROVIDE_CREDENTIALS = "provide_credentials"
    PROVIDE_VERIFICATION_CODE = "provide_verification_code"
    MAKE_PAYMENT = "make_payment"
    PROVIDE_PERSONAL_INFORMATION = "provide_personal_information"
    DOWNLOAD_OR_OPEN = "download_or_open"
    CONTACT_ALTERNATE = "contact_alternate"
    DISABLE_SECURITY = "disable_security"
    VERIFY_ACCOUNT = "verify_account"


class UserContext(StrictModel):
    source_description: Annotated[
        str | None, StringConstraints(strip_whitespace=True, max_length=280)
    ] = None
    expected: bool | None = None
    sender_claim: Annotated[
        str | None, StringConstraints(strip_whitespace=True, max_length=280)
    ] = None
    requested_action: Annotated[
        str | None, StringConstraints(strip_whitespace=True, max_length=280)
    ] = None
    sender_recognition: SenderRecognition | None = None

    @model_validator(mode="after")
    def reject_empty_context(self) -> Self:
        if not any(
            value is not None
            for value in (
                self.source_description,
                self.expected,
                self.sender_claim,
                self.requested_action,
                self.sender_recognition,
            )
        ):
            raise ValueError("user_context must include at least one value")
        return self


class UrlAnalysisRequest(StrictModel):
    url: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2048)
    ]
    user_context: UserContext | None = None

    @field_validator("url")
    @classmethod
    def validate_url_structure(cls, value: str) -> str:
        if any(character.isspace() or ord(character) < 32 for character in value):
            raise ValueError("Enter a URL without spaces or control characters")

        scheme_match = re.match(r"^([A-Za-z][A-Za-z0-9+.-]*):", value)
        if (
            scheme_match is not None
            and "://" not in value
            and "." not in scheme_match.group(1)
            and scheme_match.group(1).lower() != "localhost"
        ):
            raise ValueError("Only HTTP and HTTPS URLs are supported")

        candidate = value if "://" in value else f"https://{value}"
        try:
            parsed = urlsplit(candidate)
            _ = parsed.port
        except ValueError as error:
            raise ValueError("Enter a URL with a valid host and port") from error

        if parsed.scheme.lower() not in {"http", "https"}:
            raise ValueError("Only HTTP and HTTPS URLs are supported")
        if not parsed.hostname:
            raise ValueError("Enter a URL with a valid hostname")
        return value


class QrAnalysisRequest(StrictModel):
    filename: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=5, max_length=255)
    ]
    declared_media_type: QrImageMediaType
    image_base64: Annotated[
        str,
        StringConstraints(
            strip_whitespace=False,
            min_length=4,
            max_length=MAX_QR_BASE64_LENGTH,
        ),
    ] = Field(repr=False)
    user_context: UserContext | None = None

    @field_validator("filename")
    @classmethod
    def validate_filename(cls, value: str) -> str:
        if "/" in value or "\\" in value or value in {".", ".."}:
            raise ValueError("Use a filename without a directory path")
        extension = value.rsplit(".", maxsplit=1)[-1].lower()
        if extension not in {"png", "jpg", "jpeg"}:
            raise ValueError("Only PNG and JPEG filenames are supported")
        return value


class MessageAnalysisRequest(StrictModel):
    message_type: MessageType
    body: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
            max_length=MAX_MESSAGE_BODY_LENGTH,
        ),
    ] = Field(repr=False)
    displayed_sender: Annotated[
        str | None, StringConstraints(strip_whitespace=True, max_length=320)
    ] = Field(default=None, repr=False)
    subject: Annotated[
        str | None, StringConstraints(strip_whitespace=True, max_length=300)
    ] = Field(default=None, repr=False)
    claimed_organization: Annotated[
        str | None, StringConstraints(strip_whitespace=True, max_length=280)
    ] = Field(default=None, repr=False)
    user_context: UserContext | None = None

    @model_validator(mode="after")
    def validate_type_specific_metadata(self) -> Self:
        if self.message_type is MessageType.SMS and self.subject is not None:
            raise ValueError("subject is supported only for email analysis")
        return self


class RiskAssessment(StrictModel):
    level: RiskLevel


class ConfidenceAssessment(StrictModel):
    level: ConfidenceLevel
    rationale: NonBlankText


class Evidence(StrictModel):
    evidence_id: Annotated[str, StringConstraints(pattern=r"^[a-z0-9_]+$")]
    category: EvidenceCategory
    title: NonBlankText
    explanation: NonBlankText
    observed_value: str | None = None
    importance: EvidenceImportance
    source: EvidenceSource
    reliability: ConfidenceLevel
    user_provided: bool = False
    educational_concept: EducationalConcept

    @model_validator(mode="after")
    def validate_evidence_source(self) -> Self:
        user_sources = {EvidenceSource.USER_CONTEXT, EvidenceSource.USER_METADATA}
        if self.user_provided != (self.source in user_sources):
            raise ValueError("user_provided must match the evidence source")
        return self


class UnavailableCheck(StrictModel):
    check_id: Annotated[str, StringConstraints(pattern=r"^[a-z0-9_]+$")]
    title: NonBlankText
    reason: NonBlankText


class Uncertainty(StrictModel):
    summary: NonBlankText
    factors: list[NonBlankText] = Field(min_length=1)


class RecommendedAction(StrictModel):
    summary: NonBlankText
    steps: list[NonBlankText] = Field(min_length=1)


class UserContextSummary(StrictModel):
    provided: bool = True
    summary: NonBlankText
    user_provided: bool = True


class AnalysisResult(StrictModel):
    schema_version: Literal["1.1.0"] = "1.1.0"
    analysis_id: UUID
    input_type: InputType
    status: AnalysisStatus
    stage: AnalysisStage
    preliminary: bool
    risk: RiskAssessment | None
    confidence: ConfidenceAssessment | None
    suspicious_evidence: list[Evidence]
    protective_evidence: list[Evidence]
    unavailable_checks: list[UnavailableCheck]
    uncertainty: Uncertainty
    recommended_action: RecommendedAction
    user_context_summary: UserContextSummary | None
    model_version: NonBlankText
    feature_schema_version: NonBlankText
    policy_version: NonBlankText
    created_at: datetime
    updated_at: datetime

    @model_validator(mode="after")
    def validate_result_invariants(self) -> Self:
        if self.status is AnalysisStatus.FAILED:
            if self.risk is not None or self.confidence is not None:
                raise ValueError("failed analyses cannot include risk or confidence")
        elif self.status in {
            AnalysisStatus.COMPLETE,
            AnalysisStatus.PARTIAL,
        } and (self.risk is None or self.confidence is None):
            raise ValueError(
                "complete and partial analyses require risk and confidence"
            )

        evidence_ids = [
            evidence.evidence_id
            for evidence in self.suspicious_evidence + self.protective_evidence
        ]
        if len(evidence_ids) != len(set(evidence_ids)):
            raise ValueError("evidence IDs must be unique within a result")
        if self.updated_at < self.created_at:
            raise ValueError("updated_at cannot precede created_at")
        return self


class QrWebsiteAddress(StrictModel):
    """Request-lifetime learning preview, not the full decoded destination."""

    schema_version: Literal["qr-website-address-1.0.0"] = "qr-website-address-1.0.0"
    address: Annotated[str, StringConstraints(min_length=1, max_length=300)]

    @field_validator("address")
    @classmethod
    def validate_address_only(cls, value: str) -> str:
        parsed = urlsplit(value)
        if (
            parsed.scheme not in {"http", "https"}
            or not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
            or parsed.path not in {"", "/"}
            or "?" in value
            or "#" in value
            or any(character.isspace() for character in value)
        ):
            raise ValueError("QR website preview must contain only a website address")
        return value


class QrContentSummary(StrictModel):
    content_type: QrContentType
    summary: NonBlankText
    payload_length: int = Field(ge=0, le=4096)
    scheme_assumed: bool = False
    website_address: QrWebsiteAddress | None = None

    @model_validator(mode="after")
    def validate_scheme_assumption(self) -> Self:
        if self.scheme_assumed and self.content_type is not QrContentType.URL:
            raise ValueError("scheme_assumed is valid only for URL content")
        if (
            self.website_address is not None
            and self.content_type is not QrContentType.URL
        ):
            raise ValueError("website_address is valid only for URL content")
        return self


class QrAnalysisResponse(StrictModel):
    schema_version: Literal["1.1.0"] = "1.1.0"
    analysis_id: UUID
    input_type: Literal[InputType.QR] = InputType.QR
    status: AnalysisStatus
    stage: AnalysisStage
    preliminary: bool
    content: QrContentSummary
    url_analysis: AnalysisResult | None
    unavailable_checks: list[UnavailableCheck]
    uncertainty: Uncertainty
    recommended_action: RecommendedAction
    user_context_summary: UserContextSummary | None
    decoder_version: NonBlankText
    policy_version: NonBlankText
    created_at: datetime
    updated_at: datetime

    @model_validator(mode="after")
    def validate_qr_result(self) -> Self:
        is_url = self.content.content_type is QrContentType.URL
        if is_url != (self.url_analysis is not None):
            raise ValueError("URL content must include exactly one URL analysis")
        if self.url_analysis is not None and (
            self.url_analysis.input_type is not InputType.URL
        ):
            raise ValueError("QR URL analysis must retain URL input type")
        if self.status not in {AnalysisStatus.COMPLETE, AnalysisStatus.PARTIAL}:
            raise ValueError("successful QR responses must be complete or partial")
        if self.updated_at < self.created_at:
            raise ValueError("updated_at cannot precede created_at")
        return self


class RequestedAction(StrictModel):
    action_id: Annotated[str, StringConstraints(pattern=r"^[a-z0-9_]+$")]
    action_type: RequestedActionType
    summary: NonBlankText
    supporting_evidence_ids: list[
        Annotated[str, StringConstraints(pattern=r"^[a-z0-9_]+$")]
    ] = Field(min_length=1)
    inferred: Literal[True] = True


class UrlSubanalysisFailure(StrictModel):
    code: Annotated[str, StringConstraints(pattern=r"^[a-z0-9_]+$")]
    summary: NonBlankText


class MessageUrlAnalysis(StrictModel):
    occurrence_index: int = Field(ge=0)
    analysis: AnalysisResult | None
    failure: UrlSubanalysisFailure | None

    @model_validator(mode="after")
    def validate_outcome(self) -> Self:
        if (self.analysis is None) == (self.failure is None):
            raise ValueError("URL sub-analysis requires one result or one failure")
        if self.analysis is not None and self.analysis.input_type is not InputType.URL:
            raise ValueError("message URL sub-analysis must retain URL input type")
        return self


class UrlProcessingSummary(StrictModel):
    detected_count: int = Field(ge=0)
    unique_count: int = Field(ge=0)
    analyzed_count: int = Field(ge=0, le=MAX_MESSAGE_URLS)
    skipped_count: int = Field(ge=0)
    failed_count: int = Field(ge=0, le=MAX_MESSAGE_URLS)
    limit: Literal[10] = 10

    @model_validator(mode="after")
    def validate_counts(self) -> Self:
        if self.unique_count > self.detected_count:
            raise ValueError("unique_count cannot exceed detected_count")
        if self.analyzed_count + self.failed_count > min(
            self.unique_count, MAX_MESSAGE_URLS
        ):
            raise ValueError("processed URL counts exceed the bounded selection")
        if self.skipped_count != max(self.unique_count - MAX_MESSAGE_URLS, 0):
            raise ValueError("skipped_count must reflect the ten-URL limit")
        return self


class ContextualCaution(StrictModel):
    summary: NonBlankText
    concern_ids: list[Annotated[str, StringConstraints(pattern=r"^[a-z0-9_]+$")]] = (
        Field(default_factory=list, max_length=10)
    )
    verification_steps: list[NonBlankText] = Field(min_length=1)
    user_provided: Literal[True] = True
    affects_technical_risk: Literal[False] = False


class MessageAnalysisResult(AnalysisResult):
    schema_version: Literal["1.1.0"] = "1.1.0"
    message_type: MessageType
    requested_actions: list[RequestedAction]
    url_processing: UrlProcessingSummary
    url_analyses: list[MessageUrlAnalysis]
    contextual_caution: ContextualCaution | None

    @model_validator(mode="after")
    def validate_message_result(self) -> Self:
        expected_input = (
            InputType.EMAIL if self.message_type is MessageType.EMAIL else InputType.SMS
        )
        if self.input_type is not expected_input:
            raise ValueError("message_type must match input_type")
        if len(self.url_analyses) > MAX_MESSAGE_URLS:
            raise ValueError("url_analyses exceeds the ten-URL limit")
        processed = sum(item.analysis is not None for item in self.url_analyses)
        failed = sum(item.failure is not None for item in self.url_analyses)
        if processed != self.url_processing.analyzed_count:
            raise ValueError("analyzed_count does not match URL results")
        if failed != self.url_processing.failed_count:
            raise ValueError("failed_count does not match URL failures")
        evidence_ids = {
            evidence.evidence_id
            for evidence in self.suspicious_evidence + self.protective_evidence
        }
        if any(
            not set(action.supporting_evidence_ids).issubset(evidence_ids)
            for action in self.requested_actions
        ):
            raise ValueError("requested actions must cite returned evidence")
        return self


class ErrorDetail(StrictModel):
    field: str
    message: str
    error_type: str


class ErrorBody(StrictModel):
    code: str
    message: str
    request_id: str
    details: list[ErrorDetail] = Field(default_factory=list)


class ErrorResponse(StrictModel):
    schema_version: Literal["1.1.0"] = "1.1.0"
    error: ErrorBody

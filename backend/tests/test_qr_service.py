"""QR classification, URL reuse, result building, and context tests."""

import json
from datetime import UTC, datetime
from unittest.mock import patch
from uuid import UUID

import pytest

from security_analyzer_v1.analysis.qr.classifier import PassiveQrContentClassifier
from security_analyzer_v1.analysis.qr.decoder import DecodedQrPayload
from security_analyzer_v1.analysis.qr.result_builder import PassiveQrResultBuilder
from security_analyzer_v1.analysis.qr.service import QrAnalysisService
from security_analyzer_v1.analysis.url.result_builder import PassiveUrlResultBuilder
from security_analyzer_v1.analysis.url.service import PassiveUrlAnalysisService
from security_analyzer_v1.education.references import minimize_analysis_result
from security_analyzer_v1.schemas import (
    AnalysisStatus,
    QrAnalysisRequest,
    QrContentType,
    QrImageMediaType,
    QrWebsiteAddress,
    RiskLevel,
    UrlAnalysisRequest,
    UserContext,
)
from security_analyzer_v1.services import UrlAnalysisProvider

FIXED_QR_ID = UUID("00000000-0000-4000-8000-000000000003")
FIXED_URL_ID = UUID("00000000-0000-4000-8000-000000000004")
FIXED_TIME = datetime(2026, 3, 1, tzinfo=UTC)


class StubDecoder:
    def __init__(self, text: str) -> None:
        self._text = text

    def decode(self, request: QrAnalysisRequest) -> DecodedQrPayload:
        return DecodedQrPayload(text=self._text)


class RecordingUrlProvider:
    def __init__(self, delegate: UrlAnalysisProvider) -> None:
        self.delegate = delegate
        self.requests: list[UrlAnalysisRequest] = []

    def analyze(self, request: UrlAnalysisRequest):  # type: ignore[no-untyped-def]
        self.requests.append(request)
        return self.delegate.analyze(request)


def _request(*, context: UserContext | None = None) -> QrAnalysisRequest:
    return QrAnalysisRequest(
        filename="fixture.png",
        declared_media_type=QrImageMediaType.PNG,
        image_base64="AAAA",
        user_context=context,
    )


def _url_provider() -> PassiveUrlAnalysisService:
    return PassiveUrlAnalysisService(
        result_builder=PassiveUrlResultBuilder(
            id_factory=lambda: FIXED_URL_ID,
            clock=lambda: FIXED_TIME,
        )
    )


def _service(text: str, *, provider: UrlAnalysisProvider | None = None):  # type: ignore[no-untyped-def]
    return QrAnalysisService(
        url_provider=provider or _url_provider(),
        decoder=StubDecoder(text),
        result_builder=PassiveQrResultBuilder(
            id_factory=lambda: FIXED_QR_ID,
            clock=lambda: FIXED_TIME,
        ),
    )


def test_qr_lookalike_uses_general_url_rule() -> None:
    with patch("socket.socket.connect", side_effect=AssertionError("network used")):
        result = _service("https://paypa1-verify.example.com/").analyze(_request())
    assert result.url_analysis is not None
    assert result.url_analysis.risk.level is RiskLevel.HIGH_RISK
    assert "brand_lookalike_domain" in {
        clue.evidence_id for clue in result.url_analysis.suspicious_evidence
    }


@pytest.mark.parametrize(
    ("text", "content_type", "assumed"),
    [
        ("http://example.com/path", QrContentType.URL, False),
        ("https://example.com/path", QrContentType.URL, False),
        ("www.example.com/path", QrContentType.URL, True),
        ("example.com/path", QrContentType.URL, True),
        ("192.0.2.10/path", QrContentType.URL, True),
    ],
)
def test_url_classification_delegates_to_existing_normalizer(
    text: str, content_type: QrContentType, assumed: bool
) -> None:
    classified = PassiveQrContentClassifier().classify(text)

    assert classified.content_type is content_type
    assert classified.scheme_assumed is assumed


@pytest.mark.parametrize(
    "text",
    [
        "Please visit example.com today",
        "person@example.com",
        "This sentence has punctuation.",
        "localhost/path",
    ],
)
def test_ambiguous_or_prose_content_is_not_forced_into_url_analysis(
    text: str,
) -> None:
    assert (
        PassiveQrContentClassifier().classify(text).content_type
        is QrContentType.PLAIN_TEXT
    )


@pytest.mark.parametrize(
    ("text", "content_type"),
    [
        ("mailto:person@example.com", QrContentType.EMAIL_ACTION),
        ("tel:+15555550100", QrContentType.TELEPHONE_ACTION),
        ("sms:+15555550100", QrContentType.SMS_ACTION),
        ("SMSTO:+15555550100:hello", QrContentType.SMS_ACTION),
        ("WIFI:T:WPA;S:Private;P:secret;;", QrContentType.WIFI_CONFIGURATION),
        ("geo:1,2", QrContentType.UNSUPPORTED),
        ("https://bad_host.example", QrContentType.UNSUPPORTED),
    ],
)
def test_structured_content_is_classified_without_execution(
    text: str, content_type: QrContentType
) -> None:
    classified = PassiveQrContentClassifier().classify(text)

    assert classified.content_type is content_type
    assert text not in repr(classified)


def test_decoded_url_reuses_passive_url_provider_and_records_assumed_scheme() -> None:
    provider = RecordingUrlProvider(_url_provider())
    with patch("socket.socket.connect", side_effect=AssertionError("network used")):
        result = _service("example.com/path", provider=provider).analyze(_request())

    assert len(provider.requests) == 1
    assert provider.requests[0].url == "example.com/path"
    assert provider.requests[0].user_context is None
    assert result.content.content_type is QrContentType.URL
    assert result.content.scheme_assumed is True
    assert "HTTPS was assumed" in result.content.summary
    assert result.url_analysis is not None
    assert result.url_analysis.analysis_id == FIXED_URL_ID
    assert result.analysis_id == FIXED_QR_ID
    assert result.created_at == result.updated_at == FIXED_TIME


def test_non_url_qr_has_no_invented_risk_or_confidence() -> None:
    result = _service("ordinary private text").analyze(_request())
    payload = result.model_dump(mode="json")

    assert result.content.content_type is QrContentType.PLAIN_TEXT
    assert result.url_analysis is None
    assert result.content.website_address is None
    assert "risk" not in payload
    assert "confidence" not in payload
    assert "ordinary private text" not in json.dumps(payload)


@pytest.mark.parametrize(
    "url,expected",
    [
        (
            "https://person:secret@private.example.com/private?token=qr_query_canary#fragment",
            "https://example.com/",
        ),
        (
            "http://192.0.2.1:8080/private?token=qr_query_canary",
            "http://192.0.2.1:8080/",
        ),
        (
            "https://[2001:db8::1]/private?token=qr_query_canary",
            "https://[2001:db8::1]/",
        ),
        ("example.com/private?token=qr_query_canary", "https://example.com/"),
        ("https://bücher.de/private", "https://xn--bcher-kva.de/"),
    ],
)
def test_qr_website_exercise_preview_discards_private_parts_and_is_not_retained(
    url: str,
    expected: str,
) -> None:
    with patch("socket.socket.connect", side_effect=AssertionError("network used")):
        result = _service(url).analyze(_request())
    assert result.content.website_address is not None
    assert result.content.website_address.address == expected
    assert result.content.website_address.schema_version == "qr-website-address-1.0.0"
    payload = result.model_dump_json()
    assert all(
        private not in payload
        for private in (
            "person",
            "secret",
            "private.example",
            "token=",
            "qr_query_canary",
            "fragment",
        )
    )
    assert "website_address" not in minimize_analysis_result(result).model_dump_json()


@pytest.mark.parametrize(
    "address",
    [
        "https://example.com/private",
        "https://person@example.com/",
        "https://example.com/?secret=value",
        "https://example.com/#secret",
        "https://example.com/?",
        "javascript:example.com",
        "https://example.com/ bad",
    ],
)
def test_qr_preview_schema_rejects_non_address_or_private_parts(address: str) -> None:
    with pytest.raises(ValueError):
        QrWebsiteAddress(address=address)


def test_qr_context_stays_separate_from_url_classification() -> None:
    private_context = "private QR context"
    without_context = _service("https://example.com").analyze(_request())
    with_context = _service("https://example.com").analyze(
        _request(context=UserContext(source_description=private_context))
    )

    assert without_context.url_analysis is not None
    assert with_context.url_analysis is not None
    assert without_context.url_analysis.risk == with_context.url_analysis.risk
    assert with_context.user_context_summary is not None
    assert "did not override" in with_context.user_context_summary.summary
    assert private_context not in with_context.model_dump_json()


def test_qr_wrapper_preserves_partial_url_status() -> None:
    base_provider = _url_provider()

    class PartialProvider:
        def analyze(self, request: UrlAnalysisRequest):  # type: ignore[no-untyped-def]
            return base_provider.analyze(request).model_copy(
                update={"status": AnalysisStatus.PARTIAL}
            )

    result = _service("https://example.com", provider=PartialProvider()).analyze(
        _request()
    )

    assert result.status is AnalysisStatus.PARTIAL

"""Orchestrate QR decoding, classification, URL reuse, and result building."""

from typing import Protocol

from security_analyzer_v1.analysis.qr.classifier import (
    PassiveQrContentClassifier,
    QrContentClassifier,
)
from security_analyzer_v1.analysis.qr.decoder import DecodedQrPayload, QrImageDecoder
from security_analyzer_v1.analysis.qr.result_builder import (
    PassiveQrResultBuilder,
    QrResultBuilder,
)
from security_analyzer_v1.schemas import (
    QrAnalysisRequest,
    QrAnalysisResponse,
    QrContentType,
    UrlAnalysisRequest,
)
from security_analyzer_v1.services import UrlAnalysisProvider


class QrDecoder(Protocol):
    def decode(self, request: QrAnalysisRequest) -> DecodedQrPayload:
        """Decode one QR request under bounded image limits."""


class QrAnalysisService:
    def __init__(
        self,
        *,
        url_provider: UrlAnalysisProvider,
        decoder: QrDecoder | None = None,
        classifier: QrContentClassifier | None = None,
        result_builder: QrResultBuilder | None = None,
    ) -> None:
        self._url_provider = url_provider
        self._decoder = decoder or QrImageDecoder()
        self._classifier = classifier or PassiveQrContentClassifier()
        self._result_builder = result_builder or PassiveQrResultBuilder()

    def analyze(self, request: QrAnalysisRequest) -> QrAnalysisResponse:
        decoded = self._decoder.decode(request)
        content = self._classifier.classify(decoded.text)
        url_analysis = None
        if content.content_type is QrContentType.URL:
            url_analysis = self._url_provider.analyze(
                UrlAnalysisRequest(url=content.text, user_context=None)
            )
        return self._result_builder.build(
            content=content,
            url_analysis=url_analysis,
            user_context=request.user_context,
        )

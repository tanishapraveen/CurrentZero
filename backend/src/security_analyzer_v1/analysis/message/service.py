"""Orchestrate bounded technical message analysis and separate user context."""

from security_analyzer_v1.analysis.message.evidence import (
    DeterministicMessageEvidenceGenerator,
    TechnicalMessageInput,
)
from security_analyzer_v1.analysis.message.policy import (
    DevelopmentMessageRiskClassifier,
    MessageConfidenceCalculator,
)
from security_analyzer_v1.analysis.message.result_builder import MessageResultBuilder
from security_analyzer_v1.analysis.message.url_analysis import (
    MessageUrlBatchAnalyzer,
)
from security_analyzer_v1.analysis.message.url_extraction import MessageUrlExtractor
from security_analyzer_v1.schemas import MessageAnalysisRequest, MessageAnalysisResult
from security_analyzer_v1.services import UrlAnalysisProvider


class MessageAnalysisService:
    def __init__(
        self,
        *,
        url_provider: UrlAnalysisProvider,
        result_builder: MessageResultBuilder | None = None,
    ) -> None:
        self._extractor = MessageUrlExtractor()
        self._url_analyzer = MessageUrlBatchAnalyzer(url_provider=url_provider)
        self._evidence_generator = DeterministicMessageEvidenceGenerator()
        self._risk_classifier = DevelopmentMessageRiskClassifier()
        self._confidence_calculator = MessageConfidenceCalculator()
        self._result_builder = result_builder or MessageResultBuilder()

    def analyze(self, request: MessageAnalysisRequest) -> MessageAnalysisResult:
        technical_input = TechnicalMessageInput(
            message_type=request.message_type,
            body=request.body,
            displayed_sender=request.displayed_sender,
            subject=request.subject,
            claimed_organization=request.claimed_organization,
        )
        extraction = self._extractor.extract(technical_input.body)
        url_batch = self._url_analyzer.analyze(extraction)
        evidence = self._evidence_generator.generate(technical_input, url_batch)
        risk = self._risk_classifier.classify(evidence)
        confidence = self._confidence_calculator.calculate(evidence, url_batch)
        return self._result_builder.build(
            technical_input=technical_input,
            url_batch=url_batch,
            evidence=evidence,
            risk=risk,
            confidence=confidence,
            user_context=request.user_context,
        )

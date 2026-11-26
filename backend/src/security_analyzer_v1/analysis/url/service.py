"""Passive URL pipeline orchestration."""

from security_analyzer_v1.analysis.url.calibration import (
    DevelopmentOrdinalCalibrator,
    UrlRiskCalibrator,
)
from security_analyzer_v1.analysis.url.confidence import (
    PassiveUrlConfidenceCalculator,
    UrlConfidenceCalculator,
)
from security_analyzer_v1.analysis.url.evidence import (
    DeterministicUrlEvidenceGenerator,
    UrlEvidenceGenerator,
)
from security_analyzer_v1.analysis.url.features import (
    LexicalUrlFeatureExtractor,
    UrlFeatureExtractor,
)
from security_analyzer_v1.analysis.url.normalization import (
    PassiveUrlNormalizer,
    UrlNormalizer,
)
from security_analyzer_v1.analysis.url.predictor import (
    DevelopmentRulePredictor,
    UrlPredictor,
)
from security_analyzer_v1.analysis.url.result_builder import (
    PassiveUrlResultBuilder,
    UrlResultBuilder,
)
from security_analyzer_v1.analysis.url.vector import (
    LexicalUrlFeatureVectorBuilder,
    UrlFeatureVectorBuilder,
)
from security_analyzer_v1.schemas import AnalysisResult, UrlAnalysisRequest


class PassiveUrlAnalysisService:
    """Run each passive pipeline component once and retain no request data."""

    def __init__(
        self,
        *,
        normalizer: UrlNormalizer | None = None,
        feature_extractor: UrlFeatureExtractor | None = None,
        vector_builder: UrlFeatureVectorBuilder | None = None,
        predictor: UrlPredictor | None = None,
        calibrator: UrlRiskCalibrator | None = None,
        evidence_generator: UrlEvidenceGenerator | None = None,
        confidence_calculator: UrlConfidenceCalculator | None = None,
        result_builder: UrlResultBuilder | None = None,
    ) -> None:
        self._normalizer = normalizer or PassiveUrlNormalizer()
        self._feature_extractor = feature_extractor or LexicalUrlFeatureExtractor()
        self._vector_builder = vector_builder or LexicalUrlFeatureVectorBuilder()
        self._predictor = predictor or DevelopmentRulePredictor()
        self._calibrator = calibrator or DevelopmentOrdinalCalibrator()
        self._evidence_generator = (
            evidence_generator or DeterministicUrlEvidenceGenerator()
        )
        self._confidence_calculator = (
            confidence_calculator or PassiveUrlConfidenceCalculator()
        )
        self._result_builder = result_builder or PassiveUrlResultBuilder()

    def analyze(self, request: UrlAnalysisRequest) -> AnalysisResult:
        normalized = self._normalizer.normalize(request.url)
        features = self._feature_extractor.extract(normalized)
        vector = self._vector_builder.build(features)
        prediction = self._predictor.predict(vector)
        risk = self._calibrator.calibrate(prediction)
        evidence = self._evidence_generator.generate(normalized, features)
        confidence = self._confidence_calculator.calculate(features, evidence)
        return self._result_builder.build(
            prediction=prediction,
            risk=risk,
            confidence=confidence,
            evidence=evidence,
            user_context=request.user_context,
        )

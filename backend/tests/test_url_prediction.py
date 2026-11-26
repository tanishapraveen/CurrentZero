"""Feature-vector, predictor, calibration, and confidence tests."""

import pytest

from security_analyzer_v1.analysis.url.calibration import (
    DEVELOPMENT_CALIBRATION_VERSION,
    DevelopmentOrdinalCalibrator,
)
from security_analyzer_v1.analysis.url.confidence import (
    PassiveUrlConfidenceCalculator,
)
from security_analyzer_v1.analysis.url.evidence import (
    DeterministicUrlEvidenceGenerator,
)
from security_analyzer_v1.analysis.url.features import (
    FEATURE_SCHEMA_VERSION,
    LexicalUrlFeatureExtractor,
)
from security_analyzer_v1.analysis.url.normalization import PassiveUrlNormalizer
from security_analyzer_v1.analysis.url.predictor import (
    DEVELOPMENT_PREDICTOR_VERSION,
    DevelopmentRiskBand,
    DevelopmentRulePredictor,
)
from security_analyzer_v1.analysis.url.vector import (
    URL_FEATURE_CONTRACT,
    URL_FEATURE_NAMES,
    URL_PREPROCESSING_VERSION,
    FeatureLogicalType,
    LexicalUrlFeatureVectorBuilder,
    UrlFeatureVector,
)
from security_analyzer_v1.schemas import ConfidenceLevel, RiskLevel


def _artifacts(url: str):  # type: ignore[no-untyped-def]
    normalized = PassiveUrlNormalizer().normalize(url)
    features = LexicalUrlFeatureExtractor().extract(normalized)
    vector = LexicalUrlFeatureVectorBuilder().build(features)
    evidence = DeterministicUrlEvidenceGenerator().generate(normalized, features)
    return features, vector, evidence


def test_vector_has_stable_order_and_only_numeric_values() -> None:
    _, vector, _ = _artifacts("https://example.com/login?private=secret")

    assert vector.schema_version == FEATURE_SCHEMA_VERSION
    assert vector.preprocessing_version == URL_PREPROCESSING_VERSION
    assert vector.names == URL_FEATURE_NAMES
    assert len(vector.values) == len(URL_FEATURE_NAMES)
    assert all(isinstance(value, float) for value in vector.values)
    assert "private" not in vector.as_mapping()
    assert "secret" not in vector.as_mapping()


@pytest.mark.parametrize(
    ("url", "expected_band", "expected_rule"),
    [
        (
            "https://user@example.com/",
            DevelopmentRiskBand.HIGH,
            "userinfo_before_hostname",
        ),
        (
            "https://paypal-login.example.com/verify",
            DevelopmentRiskBand.HIGH,
            "brand_mismatch_with_action_token",
        ),
        (
            "http://192.0.2.10/login/verify",
            DevelopmentRiskBand.HIGH,
            "ip_hostname_with_multiple_action_tokens",
        ),
        (
            "https://bit.ly/example",
            DevelopmentRiskBand.CAUTION,
            "known_shortener",
        ),
        (
            "http://example.com:8080/",
            DevelopmentRiskBand.CAUTION,
            "non_default_port",
        ),
        ("https://example.com/", DevelopmentRiskBand.LOW, None),
    ],
)
def test_development_predictor_uses_named_decision_rules(
    url: str,
    expected_band: DevelopmentRiskBand,
    expected_rule: str | None,
) -> None:
    _, vector, _ = _artifacts(url)
    predictor = DevelopmentRulePredictor()

    prediction = predictor.predict(vector)

    assert prediction.band is expected_band
    assert prediction.predictor_version == DEVELOPMENT_PREDICTOR_VERSION
    assert prediction.placeholder is True
    if expected_rule is None:
        assert prediction.triggered_rules == ()
    else:
        assert expected_rule in prediction.triggered_rules


@pytest.mark.parametrize(
    ("url", "expected_level"),
    [
        ("https://example.com/", RiskLevel.LOW_RISK),
        ("https://bit.ly/example", RiskLevel.CAUTION),
        ("https://user@example.com/", RiskLevel.HIGH_RISK),
    ],
)
def test_calibration_is_a_separate_disclosed_ordinal_mapping(
    url: str,
    expected_level: RiskLevel,
) -> None:
    _, vector, _ = _artifacts(url)
    prediction = DevelopmentRulePredictor().predict(vector)

    calibrated = DevelopmentOrdinalCalibrator().calibrate(prediction)

    assert calibrated.level is expected_level
    assert calibrated.calibration_version == DEVELOPMENT_CALIBRATION_VERSION
    assert calibrated.placeholder is True


def test_confidence_does_not_receive_or_mirror_risk() -> None:
    strong_features, _, strong_evidence = _artifacts("https://user@example.com/")
    clean_features, _, clean_evidence = _artifacts("https://example.com/")
    calculator = PassiveUrlConfidenceCalculator()

    strong = calculator.calculate(strong_features, strong_evidence)
    clean = calculator.calculate(clean_features, clean_evidence)

    assert strong.level is ConfidenceLevel.MODERATE
    assert clean.level is ConfidenceLevel.LOW
    assert "did not open" in strong.rationale
    assert "cannot prove" in clean.rationale


def test_shortener_confidence_reflects_unavailable_destination() -> None:
    features, _, evidence = _artifacts("https://bit.ly/example")

    confidence = PassiveUrlConfidenceCalculator().calculate(features, evidence)

    assert confidence.level is ConfidenceLevel.MODERATE
    assert "unverified" in confidence.rationale


def test_feature_vector_rejects_invalid_structure() -> None:
    valid_values = tuple(0.0 for _ in URL_FEATURE_NAMES)
    with pytest.raises(ValueError, match="names and order"):
        UrlFeatureVector(
            schema_version=FEATURE_SCHEMA_VERSION,
            preprocessing_version=URL_PREPROCESSING_VERSION,
            names=URL_FEATURE_NAMES[:-1],
            values=valid_values[:-1],
        )
    with pytest.raises(ValueError, match="count"):
        UrlFeatureVector(
            schema_version=FEATURE_SCHEMA_VERSION,
            preprocessing_version=URL_PREPROCESSING_VERSION,
            names=URL_FEATURE_NAMES,
            values=valid_values[:-1],
        )
    with pytest.raises(ValueError, match="finite"):
        UrlFeatureVector(
            schema_version=FEATURE_SCHEMA_VERSION,
            preprocessing_version=URL_PREPROCESSING_VERSION,
            names=URL_FEATURE_NAMES,
            values=(float("inf"), *valid_values[1:]),
        )
    with pytest.raises(ValueError, match="schema"):
        UrlFeatureVector(
            schema_version="wrong",
            preprocessing_version=URL_PREPROCESSING_VERSION,
            names=URL_FEATURE_NAMES,
            values=valid_values,
        )
    with pytest.raises(ValueError, match="preprocessing"):
        UrlFeatureVector(
            schema_version=FEATURE_SCHEMA_VERSION,
            preprocessing_version="wrong",
            names=URL_FEATURE_NAMES,
            values=valid_values,
        )


@pytest.mark.parametrize(
    ("feature_name", "invalid_value", "message"),
    [
        ("scheme_is_https", 2.0, "0.0 or 1.0"),
        ("scheme_is_https", 1, "float encoding"),
        ("url_length", -1.0, "non-negative integer"),
        ("url_length", 1.5, "non-negative integer"),
        ("url_length", 100_001.0, "safe limit"),
    ],
)
def test_feature_vector_rejects_invalid_logical_values(
    feature_name: str,
    invalid_value: float,
    message: str,
) -> None:
    values = [0.0 for _ in URL_FEATURE_NAMES]
    values[URL_FEATURE_NAMES.index(feature_name)] = invalid_value

    with pytest.raises(ValueError, match=message):
        UrlFeatureVector(
            schema_version=FEATURE_SCHEMA_VERSION,
            preprocessing_version=URL_PREPROCESSING_VERSION,
            names=URL_FEATURE_NAMES,
            values=tuple(values),
        )


def test_feature_contract_has_stable_logical_types() -> None:
    assert tuple(definition.name for definition in URL_FEATURE_CONTRACT) == (
        URL_FEATURE_NAMES
    )
    assert len(URL_FEATURE_CONTRACT) == 26
    assert URL_FEATURE_CONTRACT[0].logical_type is FeatureLogicalType.BOOLEAN
    assert URL_FEATURE_CONTRACT[2].logical_type is FeatureLogicalType.NON_NEGATIVE_COUNT

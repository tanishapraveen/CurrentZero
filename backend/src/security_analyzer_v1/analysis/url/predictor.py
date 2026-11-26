"""Replaceable predictor interface and disclosed development implementation."""

import math
from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol

from security_analyzer_v1.analysis.url.vector import UrlFeatureVector

DEVELOPMENT_PREDICTOR_VERSION = "development-rule-predictor-1.0.0"


class DevelopmentRiskBand(StrEnum):
    LOW = "low"
    CAUTION = "caution"
    HIGH = "high"


class PredictorProviderMode(StrEnum):
    DEVELOPMENT = "development"
    RESEARCH = "research"
    PRODUCTION = "production"


@dataclass(frozen=True, slots=True)
class RawUrlPrediction:
    band: DevelopmentRiskBand | None
    raw_likelihood: float | None
    triggered_rules: tuple[str, ...]
    predictor_version: str
    placeholder: bool
    provider_mode: PredictorProviderMode

    def __post_init__(self) -> None:
        if self.provider_mode is PredictorProviderMode.DEVELOPMENT:
            if (
                self.band is None
                or self.raw_likelihood is not None
                or not self.placeholder
            ):
                raise ValueError("Development prediction shape is invalid")
            return
        if self.band is not None or self.raw_likelihood is None or self.placeholder:
            raise ValueError("Learned prediction shape is invalid")
        if not math.isfinite(self.raw_likelihood) or not 0 <= self.raw_likelihood <= 1:
            raise ValueError("Learned likelihood must be finite and bounded")


class UrlPredictor(Protocol):
    @property
    def version(self) -> str:
        """Return the immutable predictor version."""

    @property
    def placeholder(self) -> bool:
        """Report whether production must reject this implementation."""

    def predict(self, vector: UrlFeatureVector) -> RawUrlPrediction:
        """Predict an ordinal band from only the versioned feature vector."""


class DevelopmentRulePredictor:
    """Deterministic decision table; not a trained or probabilistic model."""

    @property
    def version(self) -> str:
        return DEVELOPMENT_PREDICTOR_VERSION

    @property
    def placeholder(self) -> bool:
        return True

    def predict(self, vector: UrlFeatureVector) -> RawUrlPrediction:
        values = vector.as_mapping()
        high_rules: list[str] = []
        caution_rules: list[str] = []

        has_userinfo = _enabled(values, "has_userinfo")
        is_ip_hostname = _enabled(values, "is_ip_hostname")
        has_brand_mismatch = values["mismatched_brand_count"] > 0
        suspicious_token_count = values["suspicious_token_count"]

        if has_userinfo:
            high_rules.append("userinfo_before_hostname")
        if has_brand_mismatch and suspicious_token_count > 0:
            high_rules.append("brand_mismatch_with_action_token")
        if is_ip_hostname and suspicious_token_count >= 2:
            high_rules.append("ip_hostname_with_multiple_action_tokens")
        if sum((has_userinfo, is_ip_hostname, has_brand_mismatch)) >= 2:
            high_rules.append("multiple_high_signal_indicators")

        if high_rules:
            return self._prediction(DevelopmentRiskBand.HIGH, high_rules)

        if is_ip_hostname:
            caution_rules.append("ip_hostname")
        if has_brand_mismatch:
            caution_rules.append("brand_domain_mismatch")
        if _enabled(values, "is_known_shortener"):
            caution_rules.append("known_shortener")

        medium_signals = {
            "http_scheme": not _enabled(values, "scheme_is_https"),
            "non_default_port": _enabled(values, "has_non_default_port"),
            "many_subdomains": _enabled(values, "has_excessive_subdomains"),
            "internationalized_domain": _enabled(values, "uses_idn"),
            "long_url": _enabled(values, "has_long_url"),
            "unusual_path_separator": _enabled(values, "has_unusual_path_separator"),
            "multiple_action_tokens": suspicious_token_count >= 2,
        }
        caution_rules.extend(
            name for name, triggered in medium_signals.items() if triggered
        )
        if (
            is_ip_hostname
            or has_brand_mismatch
            or _enabled(values, "is_known_shortener")
            or len(caution_rules) >= 2
        ):
            return self._prediction(DevelopmentRiskBand.CAUTION, caution_rules)
        return self._prediction(DevelopmentRiskBand.LOW, ())

    def _prediction(
        self,
        band: DevelopmentRiskBand,
        rules: list[str] | tuple[()],
    ) -> RawUrlPrediction:
        return RawUrlPrediction(
            band=band,
            raw_likelihood=None,
            triggered_rules=tuple(rules),
            predictor_version=self.version,
            placeholder=self.placeholder,
            provider_mode=PredictorProviderMode.DEVELOPMENT,
        )


def _enabled(values: dict[str, float], name: str) -> bool:
    return values[name] == 1.0

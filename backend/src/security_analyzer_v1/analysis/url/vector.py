"""Versioned lexical feature-vector construction."""

import math
from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol

from security_analyzer_v1.analysis.url.features import (
    FEATURE_SCHEMA_VERSION,
    UrlLexicalFeatures,
)

URL_PREPROCESSING_VERSION = "url-numeric-identity-1.0.0"
MAX_FEATURE_COUNT_VALUE = 100_000


class FeatureLogicalType(StrEnum):
    BOOLEAN = "boolean"
    NON_NEGATIVE_COUNT = "non_negative_count"


@dataclass(frozen=True, slots=True)
class UrlFeatureDefinition:
    name: str
    logical_type: FeatureLogicalType


URL_FEATURE_CONTRACT: tuple[UrlFeatureDefinition, ...] = (
    UrlFeatureDefinition("scheme_is_https", FeatureLogicalType.BOOLEAN),
    UrlFeatureDefinition("used_assumed_scheme", FeatureLogicalType.BOOLEAN),
    UrlFeatureDefinition("url_length", FeatureLogicalType.NON_NEGATIVE_COUNT),
    UrlFeatureDefinition("hostname_length", FeatureLogicalType.NON_NEGATIVE_COUNT),
    UrlFeatureDefinition("path_length", FeatureLogicalType.NON_NEGATIVE_COUNT),
    UrlFeatureDefinition("query_length", FeatureLogicalType.NON_NEGATIVE_COUNT),
    UrlFeatureDefinition("hostname_label_count", FeatureLogicalType.NON_NEGATIVE_COUNT),
    UrlFeatureDefinition("subdomain_count", FeatureLogicalType.NON_NEGATIVE_COUNT),
    UrlFeatureDefinition("path_segment_count", FeatureLogicalType.NON_NEGATIVE_COUNT),
    UrlFeatureDefinition(
        "query_parameter_count", FeatureLogicalType.NON_NEGATIVE_COUNT
    ),
    UrlFeatureDefinition("digit_count_hostname", FeatureLogicalType.NON_NEGATIVE_COUNT),
    UrlFeatureDefinition(
        "hyphen_count_hostname", FeatureLogicalType.NON_NEGATIVE_COUNT
    ),
    UrlFeatureDefinition(
        "encoded_character_count", FeatureLogicalType.NON_NEGATIVE_COUNT
    ),
    UrlFeatureDefinition(
        "suspicious_character_count", FeatureLogicalType.NON_NEGATIVE_COUNT
    ),
    UrlFeatureDefinition("punycode_label_count", FeatureLogicalType.NON_NEGATIVE_COUNT),
    UrlFeatureDefinition("has_userinfo", FeatureLogicalType.BOOLEAN),
    UrlFeatureDefinition("has_password", FeatureLogicalType.BOOLEAN),
    UrlFeatureDefinition("is_ip_hostname", FeatureLogicalType.BOOLEAN),
    UrlFeatureDefinition("uses_idn", FeatureLogicalType.BOOLEAN),
    UrlFeatureDefinition("has_non_default_port", FeatureLogicalType.BOOLEAN),
    UrlFeatureDefinition("has_excessive_subdomains", FeatureLogicalType.BOOLEAN),
    UrlFeatureDefinition("has_long_url", FeatureLogicalType.BOOLEAN),
    UrlFeatureDefinition("has_unusual_path_separator", FeatureLogicalType.BOOLEAN),
    UrlFeatureDefinition("is_known_shortener", FeatureLogicalType.BOOLEAN),
    UrlFeatureDefinition(
        "suspicious_token_count", FeatureLogicalType.NON_NEGATIVE_COUNT
    ),
    UrlFeatureDefinition(
        "mismatched_brand_count", FeatureLogicalType.NON_NEGATIVE_COUNT
    ),
)
URL_FEATURE_NAMES: tuple[str, ...] = tuple(
    definition.name for definition in URL_FEATURE_CONTRACT
)


@dataclass(frozen=True, slots=True)
class UrlFeatureVector:
    schema_version: str
    preprocessing_version: str
    names: tuple[str, ...]
    values: tuple[float, ...]

    def __post_init__(self) -> None:
        if self.schema_version != FEATURE_SCHEMA_VERSION:
            raise ValueError("Feature vector schema version does not match extractor")
        if self.preprocessing_version != URL_PREPROCESSING_VERSION:
            raise ValueError("Feature vector preprocessing version is incompatible")
        if self.names != URL_FEATURE_NAMES:
            raise ValueError("Feature vector names and order do not match the contract")
        if len(self.values) != len(URL_FEATURE_CONTRACT):
            raise ValueError("Feature vector count does not match the contract")
        for definition, value in zip(URL_FEATURE_CONTRACT, self.values, strict=True):
            _validate_feature_value(definition, value)

    def as_mapping(self) -> dict[str, float]:
        return dict(zip(self.names, self.values, strict=True))


class UrlFeatureVectorBuilder(Protocol):
    def build(self, features: UrlLexicalFeatures) -> UrlFeatureVector:
        """Convert named extracted features into a stable numeric vector."""


class LexicalUrlFeatureVectorBuilder:
    def build(self, features: UrlLexicalFeatures) -> UrlFeatureVector:
        values = (
            float(features.scheme_is_https),
            float(features.used_assumed_scheme),
            float(features.url_length),
            float(features.hostname_length),
            float(features.path_length),
            float(features.query_length),
            float(features.hostname_label_count),
            float(features.subdomain_count),
            float(features.path_segment_count),
            float(features.query_parameter_count),
            float(features.digit_count_hostname),
            float(features.hyphen_count_hostname),
            float(features.encoded_character_count),
            float(features.suspicious_character_count),
            float(features.punycode_label_count),
            float(features.has_userinfo),
            float(features.has_password),
            float(features.is_ip_hostname),
            float(features.uses_idn),
            float(features.has_non_default_port),
            float(features.has_excessive_subdomains),
            float(features.has_long_url),
            float(features.has_unusual_path_separator),
            float(features.is_known_shortener),
            float(len(features.suspicious_tokens)),
            float(len(features.mismatched_brands)),
        )
        return UrlFeatureVector(
            schema_version=FEATURE_SCHEMA_VERSION,
            preprocessing_version=URL_PREPROCESSING_VERSION,
            names=URL_FEATURE_NAMES,
            values=values,
        )


def _validate_feature_value(
    definition: UrlFeatureDefinition,
    value: float,
) -> None:
    if type(value) is not float:
        raise ValueError(f"Feature {definition.name} must use float encoding")
    if not math.isfinite(value):
        raise ValueError(f"Feature {definition.name} must be finite")
    if definition.logical_type is FeatureLogicalType.BOOLEAN:
        if value not in {0.0, 1.0}:
            raise ValueError(f"Boolean feature {definition.name} must be 0.0 or 1.0")
        return
    if value < 0 or not value.is_integer():
        raise ValueError(
            f"Count feature {definition.name} must be a non-negative integer"
        )
    if value > MAX_FEATURE_COUNT_VALUE:
        raise ValueError(f"Count feature {definition.name} exceeds the safe limit")

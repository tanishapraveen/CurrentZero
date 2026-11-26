"""Versioned, privacy-minimized lexical URL feature extraction."""

import re
from dataclasses import dataclass
from typing import ClassVar, Protocol
from urllib.parse import parse_qsl

from security_analyzer_v1.analysis.url.brand_matching import match_hostname_brands
from security_analyzer_v1.analysis.url.normalization import NormalizedUrl
from security_analyzer_v1.analysis.url.rules import (
    KNOWN_SHORTENER_DOMAINS,
    SUSPICIOUS_URL_TOKENS,
)

FEATURE_SCHEMA_VERSION = "url-lexical-1.1.0"
_TOKEN_SEPARATOR = re.compile(r"[^a-z0-9]+")
_PERCENT_ESCAPE = re.compile(r"%[0-9A-Fa-f]{2}")


@dataclass(frozen=True, slots=True)
class UrlLexicalFeatures:
    """Structured lexical features containing no raw query values."""

    schema_version: ClassVar[str] = FEATURE_SCHEMA_VERSION

    scheme_is_https: bool
    used_assumed_scheme: bool
    url_length: int
    hostname_length: int
    path_length: int
    query_length: int
    hostname_label_count: int
    subdomain_count: int
    path_segment_count: int
    query_parameter_count: int
    digit_count_hostname: int
    hyphen_count_hostname: int
    encoded_character_count: int
    suspicious_character_count: int
    punycode_label_count: int
    has_userinfo: bool
    has_password: bool
    is_ip_hostname: bool
    ip_version: int | None
    uses_idn: bool
    has_non_default_port: bool
    has_excessive_subdomains: bool
    has_long_url: bool
    has_double_slash_path: bool
    has_unusual_path_separator: bool
    is_known_shortener: bool
    suspicious_tokens: tuple[str, ...]
    claimed_brands: tuple[str, ...]
    mismatched_brands: tuple[str, ...]
    aligned_brands: tuple[str, ...]
    lookalike_brands: tuple[str, ...] = ()


class UrlFeatureExtractor(Protocol):
    def extract(self, normalized: NormalizedUrl) -> UrlLexicalFeatures:
        """Extract versioned lexical features from a normalized URL."""


class LexicalUrlFeatureExtractor:
    """Extract deterministic lexical features without destination access."""

    def extract(self, normalized: NormalizedUrl) -> UrlLexicalFeatures:
        hostname_tokens = _tokenize(normalized.hostname_ascii)
        path_tokens = _tokenize(normalized.path)
        query_key_tokens = _query_key_tokens(normalized.query)
        (
            claimed_brands,
            mismatched_brands,
            aligned_brands,
            lookalike_brands,
            compound_actions,
        ) = match_hostname_brands(
            normalized.hostname_unicode,
            normalized.registered_domain,
        )
        suspicious_tokens = tuple(
            sorted(
                (hostname_tokens | path_tokens | query_key_tokens | compound_actions)
                & SUSPICIOUS_URL_TOKENS
            )
        )

        encoded_character_count = sum(
            len(_PERCENT_ESCAPE.findall(component))
            for component in (normalized.path, normalized.query, normalized.fragment)
        )
        has_double_slash_path = "//" in normalized.path
        has_unusual_path_separator = has_double_slash_path or any(
            "\\" in component for component in (normalized.path, normalized.query)
        )
        suspicious_character_count = (
            encoded_character_count
            + int(normalized.has_userinfo)
            + normalized.path.count("\\")
            + normalized.query.count("\\")
            + int(has_double_slash_path)
        )
        subdomain_count = (
            len(normalized.subdomain.split(".")) if normalized.subdomain else 0
        )
        hostname_labels = normalized.hostname_ascii.split(".")
        port = normalized.port
        has_non_default_port = port is not None and not (
            (normalized.scheme == "http" and port == 80)
            or (normalized.scheme == "https" and port == 443)
        )

        return UrlLexicalFeatures(
            scheme_is_https=normalized.scheme == "https",
            used_assumed_scheme=normalized.used_assumed_scheme,
            url_length=len(normalized.normalized_url),
            hostname_length=len(normalized.hostname_ascii),
            path_length=len(normalized.path),
            query_length=len(normalized.query),
            hostname_label_count=len(hostname_labels),
            subdomain_count=subdomain_count,
            path_segment_count=len(
                [segment for segment in normalized.path.split("/") if segment]
            ),
            query_parameter_count=len(
                parse_qsl(normalized.query, keep_blank_values=True)
            ),
            digit_count_hostname=sum(
                character.isdigit() for character in normalized.hostname_ascii
            ),
            hyphen_count_hostname=normalized.hostname_ascii.count("-"),
            encoded_character_count=encoded_character_count,
            suspicious_character_count=suspicious_character_count,
            punycode_label_count=sum(
                label.startswith("xn--") for label in hostname_labels
            ),
            has_userinfo=normalized.has_userinfo,
            has_password=normalized.has_password,
            is_ip_hostname=normalized.is_ip_address,
            ip_version=normalized.ip_version,
            uses_idn=normalized.uses_idn,
            has_non_default_port=has_non_default_port,
            has_excessive_subdomains=subdomain_count >= 3,
            has_long_url=len(normalized.normalized_url) > 120,
            has_double_slash_path=has_double_slash_path,
            has_unusual_path_separator=has_unusual_path_separator,
            is_known_shortener=(
                normalized.registered_domain in KNOWN_SHORTENER_DOMAINS
            ),
            suspicious_tokens=suspicious_tokens,
            claimed_brands=claimed_brands,
            mismatched_brands=mismatched_brands,
            aligned_brands=aligned_brands,
            lookalike_brands=lookalike_brands,
        )


def _tokenize(value: str) -> set[str]:
    return {token for token in _TOKEN_SEPARATOR.split(value.casefold()) if token}


def _query_key_tokens(query: str) -> set[str]:
    tokens: set[str] = set()
    for key, _ in parse_qsl(query, keep_blank_values=True):
        tokens.update(_tokenize(key))
    return tokens

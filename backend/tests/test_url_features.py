"""Versioned lexical feature and reviewed rule registry tests."""

from security_analyzer_v1.analysis.url.features import (
    FEATURE_SCHEMA_VERSION,
    LexicalUrlFeatureExtractor,
)
from security_analyzer_v1.analysis.url.normalization import PassiveUrlNormalizer
from security_analyzer_v1.analysis.url.rules import BRAND_RULES


def _features(url: str):  # type: ignore[no-untyped-def]
    normalized = PassiveUrlNormalizer().normalize(url)
    return LexicalUrlFeatureExtractor().extract(normalized)


def test_feature_schema_and_structured_lexical_counts() -> None:
    features = _features(
        "http://microsoft-login.example.com:8080/verify/account%2Flogin"
        "?confirm=private-value&private=do-not-store"
    )

    assert features.schema_version == FEATURE_SCHEMA_VERSION
    assert features.scheme_is_https is False
    assert features.has_non_default_port is True
    assert features.hostname_label_count == 3
    assert features.subdomain_count == 1
    assert features.path_segment_count == 2
    assert features.query_parameter_count == 2
    assert features.encoded_character_count == 1
    assert features.suspicious_character_count == 1
    assert features.suspicious_tokens == (
        "account",
        "confirm",
        "login",
        "verify",
    )
    assert features.claimed_brands == ("Microsoft",)
    assert features.mismatched_brands == ("Microsoft",)
    assert features.aligned_brands == ()


def test_brand_alignment_requires_exact_hostname_token() -> None:
    aligned = _features("https://accounts.google.com/login")
    no_claim = _features("https://notgoogle.example.com/")

    assert aligned.claimed_brands == ("Google",)
    assert aligned.aligned_brands == ("Google",)
    assert aligned.mismatched_brands == ()
    assert no_claim.claimed_brands == ()


def test_shortener_ip_idn_and_subdomain_features() -> None:
    shortener = _features("https://bit.ly/example")
    ip_host = _features("http://192.0.2.10/login")
    idn = _features("https://bücher.de/")
    nested = _features("https://one.two.three.accounts.example.com/")

    assert shortener.is_known_shortener is True
    assert ip_host.is_ip_hostname is True
    assert ip_host.ip_version == 4
    assert idn.uses_idn is True
    assert idn.punycode_label_count == 1
    assert nested.subdomain_count == 4
    assert nested.has_excessive_subdomains is True


def test_long_and_unusual_character_features() -> None:
    features = _features(
        "https://example.com//" + ("a" * 110) + "?next=one%2Ftwo\\three"
    )

    assert features.has_long_url is True
    assert features.has_double_slash_path is True
    assert features.has_unusual_path_separator is True
    assert features.encoded_character_count == 1
    assert features.suspicious_character_count == 3


def test_brand_registry_has_unique_reviewable_ids_and_domains() -> None:
    brand_ids = [rule.brand_id for rule in BRAND_RULES]

    assert len(brand_ids) == len(set(brand_ids))
    assert all(rule.hostname_tokens for rule in BRAND_RULES)
    assert all(rule.official_registered_domains for rule in BRAND_RULES)
    assert all(
        domain == domain.lower() and "." in domain
        for rule in BRAND_RULES
        for domain in rule.official_registered_domains
    )


def test_query_values_do_not_become_tokens() -> None:
    features = _features(
        "https://example.com/path?ordinary=private-password-urgent&login=value"
    )

    assert features.suspicious_tokens == ("login",)

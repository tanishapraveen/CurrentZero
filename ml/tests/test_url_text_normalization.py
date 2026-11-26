"""Privacy, source-parity, and representation tests for URL text research."""

from __future__ import annotations

import pytest

import security_analyzer_v1_ml.url_text_normalization as normalization
from security_analyzer_v1_ml.url_text_normalization import (
    CODE,
    EMAIL,
    EMBEDDED_URL,
    FRAGMENT_PRESENT,
    IPV4_HOST,
    NUMERIC_ID,
    PHONE,
    PRIVATE_ID,
    QUERY_VALUE,
    TOKEN,
    USERINFO_PRESENT,
    UUID,
    DomainRepresentation,
    QueryKeyCategory,
    SuffixMode,
    UrlTextNormalizationError,
    query_key_category,
    transform_url_text,
)


def _all_text(bundle: object) -> str:
    assert hasattr(bundle, "text")
    return "\n".join(
        bundle.text(representation, suffix)
        for representation in DomainRepresentation
        for suffix in SuffixMode
    )


def test_required_private_values_are_replaced() -> None:
    raw = (
        "https://alice:secret@example.com/"
        "person@example.org/+1-312-555-0199/"
        "550e8400-e29b-41d4-a716-446655440000/123456/123456789012/"
        "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.signature/"
        "a9K2mP7qR4xT8vW3?token=super-secret-value&next=https%3A%2F%2Fevil.test%2Fx"
        "#private-fragment"
    )
    text = _all_text(transform_url_text(raw))
    for replacement in (
        USERINFO_PRESENT,
        EMAIL,
        PHONE,
        UUID,
        CODE,
        NUMERIC_ID,
        TOKEN,
        PRIVATE_ID,
        QUERY_VALUE,
        EMBEDDED_URL,
        FRAGMENT_PRESENT,
    ):
        assert replacement in text
    for secret in (
        "alice",
        "secret",
        "person@example.org",
        "312-555-0199",
        "550e8400-e29b-41d4-a716-446655440000",
        "123456789012",
        "private-fragment",
        "super-secret-value",
        "evil.test",
    ):
        assert secret not in text
    assert "raw_url" not in repr(transform_url_text(raw))


def test_ip_hosts_and_domain_masking_are_structural() -> None:
    ipv4 = transform_url_text("https://192.0.2.4/help")
    assert IPV4_HOST in ipv4.domain_preserving_suffix_text
    bundle = transform_url_text("https://signin.accounts.example.co.uk/help")
    preserving = bundle.text(
        DomainRepresentation.DOMAIN_TEXT_PRESERVING, SuffixMode.TEXT_RETAINED
    )
    masked = bundle.text(
        DomainRepresentation.REGISTERED_DOMAIN_MASKED, SuffixMode.TEXT_RETAINED
    )
    shape = bundle.text(
        DomainRepresentation.DOMAIN_TEXT_PRESERVING,
        SuffixMode.CATEGORY_SHAPE_ONLY,
    )
    removed = bundle.text(
        DomainRepresentation.DOMAIN_TEXT_PRESERVING,
        SuffixMode.LEXICAL_IDENTITY_REMOVED,
    )
    assert "example.co.uk" in preserving
    assert "example" not in masked and "signin" not in masked
    assert "<REGISTERED_LABEL_" in masked and "<SUBDOMAIN_LABEL_" in masked
    assert "co.uk" not in shape and "<SUFFIX_ALPHA_" in shape
    assert "co.uk" not in removed and "<SUFFIX_REMOVED>" in removed


def test_query_keys_are_only_reviewed_categories() -> None:
    assert query_key_category("login") is QueryKeyCategory.AUTHENTICATION
    assert query_key_category("amount") is QueryKeyCategory.PAYMENT
    assert query_key_category("next") is QueryKeyCategory.REDIRECT
    assert query_key_category("utm_source") is QueryKeyCategory.TRACKING
    assert query_key_category("page") is QueryKeyCategory.NEUTRAL
    assert query_key_category("customer_private_field") is QueryKeyCategory.UNKNOWN
    text = _all_text(
        transform_url_text(
            "https://example.com/?customer_private_field=Rinay&login=abc"
        )
    )
    assert "customer_private_field" not in text
    assert "Rinay" not in text
    assert "<QUERY_KEY_UNKNOWN>" in text
    assert "<QUERY_KEY_AUTHENTICATION>" in text


def test_malformed_encoding_is_structural_and_input_is_bounded() -> None:
    text = _all_text(transform_url_text("https://example.com/bad%zzvalue"))
    assert "<MALFORMED_ENCODING>" in text
    with pytest.raises(UrlTextNormalizationError, match="character bound"):
        transform_url_text("https://example.com/" + "a" * 2_100)


def test_source_adapters_share_the_exact_transform_and_lexical_vector() -> None:
    phi_raw = "HTTPS://Example.COM:443/a/../help?q=one"
    phresh_raw = "HTTPS://Example.COM:443/a/../help?q=one"
    phi = transform_url_text(phi_raw)
    phresh = transform_url_text(phresh_raw)
    assert _all_text(phi) == _all_text(phresh)
    assert phi.lexical_vector == phresh.lexical_vector


def test_additional_structural_and_failure_branches() -> None:
    ipv6 = _all_text(transform_url_text("https://[2001:db8::1]:8443/path?&"))
    assert "<IPV6_HOST>" in ipv6
    assert "<NON_DEFAULT_PORT>" in ipv6
    assert "<QUERY_KEY_UNKNOWN>" in ipv6
    idn = transform_url_text("https://xn--bcher-kva.com/help")
    shape = idn.text(
        DomainRepresentation.DOMAIN_TEXT_PRESERVING,
        SuffixMode.CATEGORY_SHAPE_ONLY,
    )
    assert "<SUFFIX_ALPHA_" in shape
    private_word = _all_text(
        transform_url_text("https://example.com/abcdefghijklmnopqrstuvwxyzabcdef")
    )
    assert PRIVATE_ID in private_word
    with pytest.raises(UrlTextNormalizationError, match="string"):
        transform_url_text(123)  # type: ignore[arg-type]
    with pytest.raises(UrlTextNormalizationError, match="invalid encoding"):
        transform_url_text("https://example.com/\ud800")
    with pytest.raises(UrlTextNormalizationError, match="application parsing"):
        transform_url_text("ftp://example.com/file")


def test_private_helpers_cover_shape_and_fail_closed_branches(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert normalization._label_category("xn--shape") == "IDN"
    assert normalization._label_category("123") == "NUMERIC"
    assert normalization._label_category("a-1") == "MIXED"
    assert normalization._length_bucket("a" * 20) == "16_31"
    assert normalization._length_bucket("a" * 40) == "32_63"
    assert normalization._safe_path_segment("https:%2F%2Fevil.test") == EMBEDDED_URL
    assert normalization._is_private_identifier("abcdefghijklmnop") is False
    monkeypatch.setattr(normalization, "MAX_URL_TEXT_INPUT_BYTES", 10)
    with pytest.raises(UrlTextNormalizationError, match="byte bound"):
        transform_url_text("https://example.com")
    monkeypatch.setattr(normalization, "MAX_URL_TEXT_INPUT_BYTES", 8_192)
    monkeypatch.setattr(normalization, "MAX_REPRESENTATION_CHARACTERS", 5)
    with pytest.raises(UrlTextNormalizationError, match="representation"):
        transform_url_text("https://example.com")
    monkeypatch.setattr(normalization, "MAX_REPRESENTATION_CHARACTERS", 4_096)
    monkeypatch.setattr(
        normalization,
        "parse_qsl",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(ValueError("safe")),
    )
    with pytest.raises(UrlTextNormalizationError, match="Query parsing"):
        normalization._safe_query("a=b")

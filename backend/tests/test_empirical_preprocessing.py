"""Canonical privacy transform and dependency-light hash runtime tests."""

from __future__ import annotations

import math

import pytest

from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    HASH_DIMENSION,
    PRIVATE_ID,
    QUERY_VALUE,
    DomainRepresentation,
    QueryKeyCategory,
    SparseHashedVector,
    SuffixMode,
    UrlTextNormalizationError,
    _character_ngrams,
    _is_private_identifier,
    _label_category,
    _length_bucket,
    _murmurhash3_signed,
    _safe_path,
    _safe_query,
    _safe_suffix,
    hash_normalized_text,
    query_key_category,
    transform_url_text,
)


def test_runtime_preprocessing_is_private_deterministic_and_bounded() -> None:
    raw = (
        "https://example.com/a9K2mP7qR4xT8vW3"
        "?token=do-not-retain&next=https%3A%2F%2Fevil.test#private"
    )
    first = transform_url_text(raw)
    second = transform_url_text(raw)

    assert first.domain_preserving_suffix_text == second.domain_preserving_suffix_text
    assert PRIVATE_ID in first.domain_preserving_suffix_text
    assert QUERY_VALUE in first.domain_preserving_suffix_text
    assert "do-not-retain" not in repr(first)
    assert "do-not-retain" not in first.domain_preserving_suffix_text
    assert "evil.test" not in first.domain_preserving_suffix_text

    with pytest.raises(UrlTextNormalizationError, match="character bound"):
        transform_url_text("https://example.com/" + "a" * 2_048)


def test_runtime_character_analyzer_matches_frozen_boundary_behavior() -> None:
    assert _character_ngrams("ab") == ()
    assert _character_ngrams("abc") == ("abc",)
    assert _character_ngrams("a\tb  c") == (
        "a\tb",
        "\tb ",
        "b c",
        "a\tb ",
        "\tb c",
        "a\tb c",
    )


def test_runtime_murmurhash_and_sparse_output_are_frozen() -> None:
    assert _murmurhash3_signed(b"foo", 0) == -156_908_512
    vector = hash_normalized_text("foofoo")

    assert vector.dimension == HASH_DIMENSION
    assert vector.indices == tuple(sorted(vector.indices))
    assert len(vector.indices) == len(vector.values)
    assert math.isclose(
        math.fsum(value * value for value in vector.values),
        1.0,
        abs_tol=1e-6,
    )


def test_runtime_hash_handles_zero_and_rejects_invalid_shapes() -> None:
    assert hash_normalized_text("ab") == SparseHashedVector(HASH_DIMENSION, (), ())
    with pytest.raises(UrlTextNormalizationError, match="string"):
        hash_normalized_text(1)  # type: ignore[arg-type]
    with pytest.raises(UrlTextNormalizationError, match="exceeds"):
        hash_normalized_text("x" * 4_097)
    with pytest.raises(UrlTextNormalizationError, match="encoding"):
        hash_normalized_text("\ud800abc")
    with pytest.raises(ValueError, match="dimension"):
        SparseHashedVector(8, (), ())
    with pytest.raises(ValueError, match="lengths"):
        SparseHashedVector(HASH_DIMENSION, (1,), ())
    with pytest.raises(ValueError, match="sorted"):
        SparseHashedVector(HASH_DIMENSION, (2, 1), (0.5, 0.5))
    with pytest.raises(ValueError, match="outside"):
        SparseHashedVector(HASH_DIMENSION, (HASH_DIMENSION,), (1.0,))
    with pytest.raises(ValueError, match="finite"):
        SparseHashedVector(HASH_DIMENSION, (1,), (float("nan"),))


def test_transform_bounds_userinfo_ports_and_encoding_fail_safely(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with pytest.raises(UrlTextNormalizationError, match="must be a string"):
        transform_url_text(1)  # type: ignore[arg-type]
    with pytest.raises(UrlTextNormalizationError, match="invalid encoding"):
        transform_url_text("https://example.com/\ud800")

    monkeypatch.setattr(
        "security_analyzer_v1.analysis.url.empirical_preprocessing."
        "MAX_URL_TEXT_INPUT_BYTES",
        10,
    )
    with pytest.raises(UrlTextNormalizationError, match="byte bound"):
        transform_url_text("https://example.com")

    monkeypatch.setattr(
        "security_analyzer_v1.analysis.url.empirical_preprocessing."
        "MAX_URL_TEXT_INPUT_BYTES",
        8_192,
    )
    bundle = transform_url_text("https://user:password@example.com:8443/help")
    text = bundle.text(
        DomainRepresentation.DOMAIN_TEXT_PRESERVING,
        SuffixMode.TEXT_RETAINED,
    )
    assert "<USERINFO_PRESENT>@" in text
    assert ":<NON_DEFAULT_PORT>" in text
    assert "password" not in text


def test_representation_bound_and_privacy_helpers_cover_shape_categories(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        "security_analyzer_v1.analysis.url.empirical_preprocessing."
        "MAX_REPRESENTATION_CHARACTERS",
        4,
    )
    with pytest.raises(UrlTextNormalizationError, match="representation exceeds"):
        transform_url_text("https://example.com")

    assert query_key_category("token") is QueryKeyCategory.AUTHENTICATION
    assert query_key_category("not-reviewed") is QueryKeyCategory.UNKNOWN
    assert _safe_suffix([], SuffixMode.TEXT_RETAINED) == ["<SUFFIX_NONE>"]
    assert _label_category("xn--p1ai") == "IDN"
    assert _label_category("123") == "NUMERIC"
    assert _label_category("a-1") == "MIXED"
    assert [_length_bucket("x" * length) for length in (2, 5, 10, 20, 40)] == [
        "2",
        "4_7",
        "8_15",
        "16_31",
        "32_63",
    ]


def test_path_query_and_identifier_privacy_edges(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert _safe_path("redirect/https%3A%2F%2Fexample.com") == (
        "/redirect/<EMBEDDED_URL>"
    )
    assert "<TOKEN>" in _safe_path("/api_token_abcdefghijklmnop1234")
    assert "<TOKEN>" in _safe_path("/0123456789abcdef0123456789abcdef")
    assert _is_private_identifier("0123456789abcdef0123456789abcdef") is True
    assert _is_private_identifier("abcdefghijklmnop") is False
    assert _safe_query("&&") == "?<QUERY_KEY_UNKNOWN>=<QUERY_VALUE>"
    assert "<EMBEDDED_URL>" in _safe_query("next=https://example.com")

    def reject_query(*args: object, **kwargs: object) -> object:
        raise ValueError("synthetic parser failure")

    monkeypatch.setattr(
        "security_analyzer_v1.analysis.url.empirical_preprocessing.parse_qsl",
        reject_query,
    )
    with pytest.raises(UrlTextNormalizationError, match="Query parsing failed"):
        _safe_query("key=value")


def test_ip_representations_cover_ipv4_and_ipv6() -> None:
    ipv4 = transform_url_text("http://192.0.2.1/help")
    ipv6 = transform_url_text("http://[2001:db8::1]/help")

    for bundle, marker in ((ipv4, "<IPV4_HOST>"), (ipv6, "<IPV6_HOST>")):
        assert marker in bundle.text(
            DomainRepresentation.DOMAIN_TEXT_PRESERVING,
            SuffixMode.TEXT_RETAINED,
        )

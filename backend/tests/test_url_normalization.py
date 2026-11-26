"""Offline URL normalization and registered-domain extraction tests."""

from unittest.mock import patch

import pytest

from security_analyzer_v1.analysis.url.normalization import (
    PassiveUrlNormalizer,
    UrlNormalizationError,
)


@pytest.fixture
def normalizer() -> PassiveUrlNormalizer:
    return PassiveUrlNormalizer()


def test_schemeless_url_assumes_https_and_normalizes_host_and_port(
    normalizer: PassiveUrlNormalizer,
) -> None:
    result = normalizer.normalize("Example.COM.:443/a%62?x=%7e#f%6f%6f")

    assert result.normalized_url == "https://example.com/ab?x=~#foo"
    assert result.scheme == "https"
    assert result.hostname_ascii == "example.com"
    assert result.hostname_unicode == "example.com"
    assert result.port == 443
    assert result.has_explicit_port is True
    assert result.used_assumed_scheme is True


def test_registered_domain_uses_public_suffix_list(
    normalizer: PassiveUrlNormalizer,
) -> None:
    result = normalizer.normalize("https://shop.accounts.example.co.uk/login")

    assert result.registered_domain == "example.co.uk"
    assert result.public_suffix == "co.uk"
    assert result.subdomain == "shop.accounts"


@pytest.mark.parametrize("hostname", ["bücher.de", "xn--bcher-kva.de"])
def test_unicode_and_punycode_hosts_share_safe_idn_normalization(
    normalizer: PassiveUrlNormalizer,
    hostname: str,
) -> None:
    result = normalizer.normalize(f"https://{hostname}/")

    assert result.hostname_ascii == "xn--bcher-kva.de"
    assert result.hostname_unicode == "bücher.de"
    assert result.registered_domain == "xn--bcher-kva.de"
    assert result.uses_idn is True


@pytest.mark.parametrize(
    ("url", "canonical_host", "version", "normalized_url"),
    [
        ("http://192.0.2.10/path", "192.0.2.10", 4, "http://192.0.2.10/path"),
        (
            "https://[2001:db8:0:0::1]:443/",
            "2001:db8::1",
            6,
            "https://[2001:db8::1]/",
        ),
    ],
)
def test_ip_hosts_are_canonicalized_without_registered_domain(
    normalizer: PassiveUrlNormalizer,
    url: str,
    canonical_host: str,
    version: int,
    normalized_url: str,
) -> None:
    result = normalizer.normalize(url)

    assert result.hostname_ascii == canonical_host
    assert result.ip_version == version
    assert result.is_ip_address is True
    assert result.registered_domain is None
    assert result.public_suffix is None
    assert result.subdomain is None
    assert result.normalized_url == normalized_url


def test_userinfo_values_are_discarded_from_normalized_output_and_repr(
    normalizer: PassiveUrlNormalizer,
) -> None:
    result = normalizer.normalize("https://private-user:private-pass@example.com/a")

    assert result.has_userinfo is True
    assert result.has_password is True
    assert result.normalized_url == "https://example.com/a"
    assert "private-user" not in repr(result)
    assert "private-pass" not in repr(result)


def test_normalization_does_not_open_a_network_connection(
    normalizer: PassiveUrlNormalizer,
) -> None:
    with patch("socket.socket.connect", side_effect=AssertionError("network used")):
        result = normalizer.normalize("https://docs.example.com/path")

    assert result.registered_domain == "example.com"


@pytest.mark.parametrize(
    "value",
    [
        "",
        "https://example.com/private path",
        "ftp://example.com/file",
        "https://example.com..",
        "https://bad_host.example",
        "https://example.com:bad",
        "https:///missing-host",
    ],
)
def test_invalid_urls_raise_safe_normalization_error(
    normalizer: PassiveUrlNormalizer,
    value: str,
) -> None:
    with pytest.raises(UrlNormalizationError, match=r"URL|url|host"):
        normalizer.normalize(value)


def test_single_label_host_has_no_claimed_registered_domain(
    normalizer: PassiveUrlNormalizer,
) -> None:
    result = normalizer.normalize("http://localhost:8080/")

    assert result.registered_domain is None
    assert result.public_suffix is None
    assert result.subdomain is None
    assert result.normalized_url == "http://localhost:8080/"

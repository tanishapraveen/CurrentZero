"""Deterministic, privacy-safe URL evidence tests."""

import json

from security_analyzer_v1.analysis.url.evidence import (
    DeterministicUrlEvidenceGenerator,
)
from security_analyzer_v1.analysis.url.features import LexicalUrlFeatureExtractor
from security_analyzer_v1.analysis.url.normalization import PassiveUrlNormalizer


def _evidence(url: str):  # type: ignore[no-untyped-def]
    normalized = PassiveUrlNormalizer().normalize(url)
    features = LexicalUrlFeatureExtractor().extract(normalized)
    return normalized, DeterministicUrlEvidenceGenerator().generate(
        normalized,
        features,
    )


def test_high_signal_evidence_is_deterministic_and_ordered() -> None:
    url = "http://user:pass@paypal-login.example.com:8080/verify/account"
    _, first = _evidence(url)
    _, second = _evidence(url)

    assert first == second
    assert [item.evidence_id for item in first.suspicious] == [
        "url_userinfo_deception",
        "brand_domain_mismatch",
        "unencrypted_http_scheme",
        "non_default_port",
        "suspicious_url_tokens",
    ]
    assert [item.evidence_id for item in first.protective] == [
        "registered_domain_identified"
    ]


def test_common_passive_indicators_generate_uncertainty_aware_evidence() -> None:
    _, evidence = _evidence("https://192.0.2.20//" + ("a" * 110) + "/login%2Fverify")
    evidence_ids = {item.evidence_id for item in evidence.suspicious}

    assert evidence_ids == {
        "ip_address_hostname",
        "long_url",
        "encoded_characters",
        "unusual_path_separators",
        "suspicious_url_tokens",
    }
    assert {item.evidence_id for item in evidence.protective} == {"https_transport"}


def test_shortener_idn_and_many_subdomains_generate_domain_evidence() -> None:
    _, shortener = _evidence("https://bit.ly/example")
    _, idn = _evidence("https://one.two.three.bücher.de/")

    assert "known_url_shortener" in {item.evidence_id for item in shortener.suspicious}
    assert {item.evidence_id for item in idn.suspicious} == {
        "many_subdomains",
        "internationalized_domain",
    }


def test_aligned_brand_and_https_are_limited_protective_evidence() -> None:
    _, evidence = _evidence("https://accounts.google.com/login")

    assert {item.evidence_id for item in evidence.protective} == {
        "https_transport",
        "registered_domain_identified",
        "brand_domain_alignment",
    }
    alignment = next(
        item
        for item in evidence.protective
        if item.evidence_id == "brand_domain_alignment"
    )
    assert "does not rule out" in alignment.explanation


def test_evidence_never_contains_private_userinfo_or_query_values() -> None:
    private_user = "private-user"
    private_password = "private-password"
    private_query = "private-query-value"
    _, evidence = _evidence(
        f"https://{private_user}:{private_password}@example.com/"
        f"?ordinary={private_query}"
    )
    serialized = json.dumps(
        [item.model_dump(mode="json") for item in evidence.suspicious]
        + [item.model_dump(mode="json") for item in evidence.protective]
    )

    assert private_user not in serialized
    assert private_password not in serialized
    assert private_query not in serialized

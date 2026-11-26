"""Synthetic offline regressions for generalized hostname lookalikes."""

import socket

import pytest

from security_analyzer_v1.analysis.url.features import LexicalUrlFeatureExtractor
from security_analyzer_v1.analysis.url.normalization import PassiveUrlNormalizer
from security_analyzer_v1.analysis.url.service import PassiveUrlAnalysisService
from security_analyzer_v1.schemas import RiskLevel, UrlAnalysisRequest


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def fail(*args, **kwargs):
        raise AssertionError("Lexical checks must not connect to a destination")

    monkeypatch.setattr(socket, "create_connection", fail)
    monkeypatch.setattr(socket, "getaddrinfo", fail)


@pytest.mark.parametrize(
    "hostname,brand",
    [
        ("micr0soft-secure-login.example.com", "Microsoft"),
        ("micros0ft-login.example.com", "Microsoft"),
        ("MICR0S0FT-LOGIN.example.com", "Microsoft"),
        ("paypa1-verify.example.com", "PayPal"),
        ("g00gle-account.example.com", "Google"),
        ("app1e-login.example.com", "Apple"),
        ("outl00k-signin.example.com", "Microsoft"),
        ("securemicr0softlogin.example.com", "Microsoft"),
        ("micr0softsecurelogin.example.com", "Microsoft"),
        ("m\u0456crosoft-login.example.com", "Microsoft"),  # Cyrillic i
        ("g\u03bf\u03bfgle-login.example.com", "Google"),  # Greek omicron
    ],
)
def test_visual_brand_substitutions_with_actions_escalate(hostname, brand):
    result = PassiveUrlAnalysisService().analyze(UrlAnalysisRequest(url=hostname))
    assert result.risk.level is RiskLevel.HIGH_RISK
    clue = next(
        e
        for e in result.suspicious_evidence
        if e.evidence_id == "brand_lookalike_domain"
    )
    assert brand in clue.observed_value
    assert "0" in clue.explanation
    assert result.feature_schema_version == "url-lexical-1.1.0"


@pytest.mark.parametrize(
    "url",
    [
        "micr0soft-secure-login.com",  # Owner report, processed only as text.
        "https://micr0soft-secure-login.com",
        "http://micr0soft-secure-login.com",
    ],
)
def test_owner_report_is_not_hidden_by_assumed_scheme_or_https(url):
    assert (
        PassiveUrlAnalysisService().analyze(UrlAnalysisRequest(url=url)).risk.level
        is RiskLevel.HIGH_RISK
    )


@pytest.mark.parametrize(
    "url",
    [
        "https://micr0soft.example.com/",
        "https://paypa1.example.com/",
        "https://g00gle.example.com/",
    ],
)
def test_lookalike_without_action_word_is_caution_not_automatically_high(url):
    assert (
        PassiveUrlAnalysisService().analyze(UrlAnalysisRequest(url=url)).risk.level
        is RiskLevel.CAUTION
    )


@pytest.mark.parametrize(
    "url",
    [
        "https://login.microsoft.com/",
        "https://accounts.google.com/",
        "https://micr0soft.microsoft.com/login",
        "https://support.apple.com/",
        "https://www.paypal.com/login",
        "https://bücher.de/",
        "https://microsoftonline.com/login",
        "https://notgoogle.example.com/",
        "https://appleton.example.com/",
        "https://2026-login.example.com/",
        "https://example.com/micr0soft/login?brand=paypa1#google",
        "https://micr0softness.example.com/",
        "https://pineapple.example.com/",
    ],
)
def test_official_domains_unrelated_names_and_non_hostname_text_are_not_lookalikes(url):
    features = LexicalUrlFeatureExtractor().extract(
        PassiveUrlNormalizer().normalize(url)
    )
    assert not features.lookalike_brands
    assert not features.mismatched_brands
    assert (
        PassiveUrlAnalysisService().analyze(UrlAnalysisRequest(url=url)).risk.level
        is RiskLevel.LOW_RISK
    )


def test_punycode_and_unicode_have_same_evidence_without_rewriting_destination():
    normalized = PassiveUrlNormalizer().normalize(
        "https://m\u0456crosoft-login.example.com/"
    )
    unicode_result = PassiveUrlAnalysisService().analyze(
        UrlAnalysisRequest(url="https://m\u0456crosoft-login.example.com/")
    )
    ascii_result = PassiveUrlAnalysisService().analyze(
        UrlAnalysisRequest(url="https://" + normalized.hostname_ascii)
    )
    assert ascii_result.risk == unicode_result.risk
    assert ascii_result.suspicious_evidence == unicode_result.suspicious_evidence
    assert normalized.hostname_ascii != "microsoft-login.example.com"

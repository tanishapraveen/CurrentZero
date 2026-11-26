"""URL clue combinations teach a possible interaction without inventing evidence."""

from itertools import combinations

import pytest
from fastapi.testclient import TestClient

from security_analyzer_v1.analysis.url.service import PassiveUrlAnalysisService
from security_analyzer_v1.education.catalog import load_catalog
from security_analyzer_v1.education.investigator import DeterministicInvestigator
from security_analyzer_v1.education.references import (
    TEMPORARY_SESSION_HEADER,
    minimize_analysis_result,
)
from security_analyzer_v1.experience.governance import validate_grounding
from security_analyzer_v1.experience.schemas import AnatomyAvailability, AnatomyBasis
from security_analyzer_v1.experience.service import ResultExperienceService
from security_analyzer_v1.schemas import InputType, RiskLevel, UrlAnalysisRequest


def _snapshot(url: str, kind: InputType = InputType.URL):
    result = PassiveUrlAnalysisService().analyze(UrlAnalysisRequest(url=url))
    return minimize_analysis_result(result).model_copy(update={"input_type": kind})


def _service() -> ResultExperienceService:
    catalog = load_catalog()
    return ResultExperienceService(
        catalog=catalog, investigator=DeterministicInvestigator(catalog=catalog)
    )


CASES = [
    (
        "http://203.0.113.42/secure-login/verify-account",
        "ip_address_hostname",
        "numeric",
    ),
    ("https://192.0.2.19/login", "ip_address_hostname", "numeric"),
    ("https://[2001:db8::17]/payment/confirm", "ip_address_hostname", "numeric"),
    ("https://bit.ly/verify-account", "known_url_shortener", "shortened"),
    ("https://tinyurl.com/payment-update", "known_url_shortener", "shortened"),
    ("http://example.com/login/verify", "unencrypted_http_scheme", "HTTP"),
    ("http://example.org/payment/confirm", "unencrypted_http_scheme", "HTTP"),
    ("https://a.b.c.example.com/login/verify", "many_subdomains", "name parts"),
    ("https://example.com/login/verify/" + "a" * 230, "long_url", "length"),
    ("https://example.com//login//verify", "unusual_path_separators", "slashes"),
]


@pytest.mark.parametrize("kind", [InputType.URL, InputType.QR])
@pytest.mark.parametrize("url,clue,word", CASES)
def test_action_and_structure_combinations_are_grounded(url, clue, word, kind):
    snapshot = _snapshot(url, kind)
    before = snapshot.model_dump_json()
    response = _service().compose(snapshot)
    anatomy = response.attack_anatomy
    assert snapshot.risk in {RiskLevel.CAUTION, RiskLevel.HIGH_RISK}
    assert anatomy.status is AnatomyAvailability.AVAILABLE
    assert len(anatomy.items) == 3
    assert word in anatomy.items[0].summary
    for item in anatomy.items:
        assert {clue, "suspicious_url_tokens"} <= set(item.evidence_ids)
        assert item.basis is AnatomyBasis.INFERRED
        assert item.source_action_id is None  # No observed request from an unseen page.
    validate_grounding(response, snapshot)
    assert snapshot.model_dump_json() == before
    assert response.risk is snapshot.risk
    assert response.confidence is snapshot.confidence
    assert response.recommended_action == snapshot.recommended_action


@pytest.mark.parametrize(
    "url",
    [
        "https://192.0.2.1/help",  # Numeric alone, even with caution risk.
        "http://example.com/help",
        "https://bit.ly/abcd",
        "https://example.com/login/verify",  # Action words alone.
        "https://example.com/my%20photo",
        "https://xn--bcher-kva.example/help",
        "https://xn--bcher-kva.example/login/verify",  # IDN plus words is not disguise.
        "https://example.com:8443/login/verify",  # Port plus words is not disguise.
        "https://a.b.c.example.com/help",
        "https://example.com/" + "a" * 250,
        "https://login.microsoft.com/verify",
    ],
)
def test_ordinary_or_insufficient_clues_do_not_invent_an_attack(url):
    assert (
        _service().compose(_snapshot(url)).attack_anatomy.status
        is AnatomyAvailability.EMPTY
    )


def test_https_does_not_get_http_warning_and_http_cites_its_own_evidence():
    for scheme in ("http", "https"):
        snapshot = _snapshot(f"{scheme}://192.0.2.17/secure-login/verify")
        anatomy = _service().compose(snapshot).attack_anatomy
        outcome = anatomy.items[-1]
        assert ("unencrypted_http_scheme" in outcome.evidence_ids) == (scheme == "http")
        assert ("HTTP connection" in outcome.summary) == (scheme == "http")
        assert all(
            "unencrypted_http_scheme" not in i.evidence_ids for i in anatomy.items[:-1]
        )


@pytest.mark.parametrize("excluded", ["ip_address_hostname", "suspicious_url_tokens"])
def test_user_context_cannot_supply_a_required_clue(excluded):
    snapshot = _snapshot("https://192.0.2.17/login/verify")
    snapshot = snapshot.model_copy(
        update={
            "suspicious_evidence": tuple(
                item.model_copy(update={"user_provided": item.evidence_id == excluded})
                for item in snapshot.suspicious_evidence
            )
        }
    )
    assert (
        _service().compose(snapshot).attack_anatomy.status is AnatomyAvailability.EMPTY
    )


def test_low_risk_override_never_forces_anatomy_from_combinations():
    snapshot = _snapshot(CASES[0][0]).model_copy(update={"risk": RiskLevel.LOW_RISK})
    assert (
        _service().compose(snapshot).attack_anatomy.status is AnatomyAvailability.EMPTY
    )


def test_all_subsets_reference_only_present_non_user_evidence():
    # Includes old deception rules, new combinations, and overlapping HTTP evidence.
    snapshot = _snapshot(
        "http://name@192.0.2.1:8080//secure-login//verify/" + "a" * 240 + "%20"
    )
    all_evidence = snapshot.suspicious_evidence
    service = _service()
    for size in range(len(all_evidence) + 1):
        for subset in combinations(all_evidence, size):
            partial = snapshot.model_copy(update={"suspicious_evidence": subset})
            response = service.compose(partial)
            validate_grounding(response, partial)
            allowed = {item.evidence_id for item in subset}
            for item in response.attack_anatomy.items:
                assert set(item.evidence_ids) <= allowed
            assert len({i.category for i in response.attack_anatomy.items}) == len(
                response.attack_anatomy.items
            )


@pytest.mark.parametrize("url", [CASES[0][0], CASES[3][0], CASES[5][0]])
def test_combination_reaches_private_result_api(client: TestClient, url):
    detected = client.post("/api/v1/analyses/url", json={"url": url})
    assert detected.status_code == 200
    result = detected.json()
    response = client.post(
        f"/api/v2/analyses/{result['analysis_id']}/result-experience",
        headers={TEMPORARY_SESSION_HEADER: detected.headers[TEMPORARY_SESSION_HEADER]},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["attack_anatomy"]["status"] == "available"
    assert payload["composition_policy_version"] == "result-composition-policy-2.2.2"
    assert payload["risk"] == result["risk"]["level"]
    assert url not in response.text
    assert "no-store" in response.headers["cache-control"]

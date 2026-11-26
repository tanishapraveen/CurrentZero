"""Deterministic evidence generation from versioned URL features."""

from dataclasses import dataclass
from typing import Protocol

from security_analyzer_v1.analysis.url.features import UrlLexicalFeatures
from security_analyzer_v1.analysis.url.normalization import NormalizedUrl
from security_analyzer_v1.schemas import (
    ConfidenceLevel,
    EducationalConcept,
    Evidence,
    EvidenceCategory,
    EvidenceImportance,
    EvidenceSource,
)


@dataclass(frozen=True, slots=True)
class UrlEvidenceSet:
    suspicious: tuple[Evidence, ...]
    protective: tuple[Evidence, ...]


class UrlEvidenceGenerator(Protocol):
    def generate(
        self,
        normalized: NormalizedUrl,
        features: UrlLexicalFeatures,
    ) -> UrlEvidenceSet:
        """Generate evidence only from normalized values and extracted features."""


class DeterministicUrlEvidenceGenerator:
    """Build stable, accessible evidence without changing the prediction."""

    def generate(
        self,
        normalized: NormalizedUrl,
        features: UrlLexicalFeatures,
    ) -> UrlEvidenceSet:
        suspicious: list[Evidence] = []
        protective: list[Evidence] = []

        if features.has_userinfo:
            suspicious.append(
                _evidence(
                    evidence_id="url_userinfo_deception",
                    category=EvidenceCategory.URL_STRUCTURE,
                    title="Information appears before an @ symbol",
                    explanation=(
                        "Browsers use the hostname after the @ symbol as the real "
                        "destination. Text before it can be used to disguise that host."
                    ),
                    observed_value=(
                        "User information is present before @; values hidden."
                    ),
                    importance=EvidenceImportance.HIGH,
                    concept=EducationalConcept.URL_STRUCTURE,
                )
            )
        if features.is_ip_hostname:
            suspicious.append(
                _evidence(
                    evidence_id="ip_address_hostname",
                    category=EvidenceCategory.DOMAIN,
                    title="The hostname is an IP address",
                    explanation=(
                        "An IP address gives less recognizable ownership context "
                        "than a registered domain. It can be legitimate, but "
                        "deserves care."
                    ),
                    observed_value=f"IPv{features.ip_version} address",
                    importance=EvidenceImportance.HIGH,
                    concept=EducationalConcept.SUSPICIOUS_DOMAINS,
                )
            )
        if features.lookalike_brands:
            suspicious.append(
                _evidence(
                    evidence_id="brand_lookalike_domain",
                    category=EvidenceCategory.DOMAIN,
                    title="The website name uses a lookalike brand spelling",
                    explanation=(
                        "Letters or numbers imitate a familiar brand, such as 0 "
                        "in place of o. The main website name is not in that "
                        "brand's checked domain list. This is a warning sign, "
                        "not confirmation of who owns the site."
                    ),
                    observed_value="Resembles: " + ", ".join(features.lookalike_brands),
                    importance=EvidenceImportance.HIGH,
                    reliability=ConfidenceLevel.MODERATE,
                    concept=EducationalConcept.SUSPICIOUS_DOMAINS,
                )
            )
        exact_mismatches = tuple(
            brand
            for brand in features.mismatched_brands
            if brand not in features.lookalike_brands
        )
        if exact_mismatches:
            brands = ", ".join(exact_mismatches)
            suspicious.append(
                _evidence(
                    evidence_id="brand_domain_mismatch",
                    category=EvidenceCategory.DOMAIN,
                    title="Brand wording does not match the registered domain",
                    explanation=(
                        "The hostname contains a reviewed brand token, but the "
                        "registered domain is not in that brand's local "
                        "official-domain mapping. This is an indicator, not proof "
                        "of impersonation."
                    ),
                    observed_value=f"Claimed brand token: {brands}",
                    importance=EvidenceImportance.HIGH,
                    reliability=ConfidenceLevel.MODERATE,
                    concept=EducationalConcept.SUSPICIOUS_DOMAINS,
                )
            )
        if features.is_known_shortener:
            suspicious.append(
                _evidence(
                    evidence_id="known_url_shortener",
                    category=EvidenceCategory.DOMAIN,
                    title="The domain is a known link shortener",
                    explanation=(
                        "Short links hide the eventual destination. This passive check "
                        "does not expand or visit the link."
                    ),
                    observed_value=normalized.registered_domain,
                    importance=EvidenceImportance.MEDIUM,
                    concept=EducationalConcept.SAFE_VERIFICATION,
                )
            )
        if features.has_excessive_subdomains:
            suspicious.append(
                _evidence(
                    evidence_id="many_subdomains",
                    category=EvidenceCategory.DOMAIN,
                    title="The hostname has many subdomain levels",
                    explanation=(
                        "Extra words before the registered domain can make the true "
                        "domain harder to spot."
                    ),
                    observed_value=f"{features.subdomain_count} subdomain levels",
                    importance=EvidenceImportance.MEDIUM,
                    concept=EducationalConcept.URL_STRUCTURE,
                )
            )
        if features.uses_idn:
            suspicious.append(
                _evidence(
                    evidence_id="internationalized_domain",
                    category=EvidenceCategory.DOMAIN,
                    title="The hostname uses internationalized characters",
                    explanation=(
                        "Internationalized domains are common and legitimate, but some "
                        "look similar to unrelated Latin-letter names. Compare the "
                        "registered domain carefully."
                    ),
                    observed_value=normalized.hostname_ascii,
                    importance=EvidenceImportance.LOW,
                    concept=EducationalConcept.SUSPICIOUS_DOMAINS,
                )
            )
        if not features.scheme_is_https:
            suspicious.append(
                _evidence(
                    evidence_id="unencrypted_http_scheme",
                    category=EvidenceCategory.URL_STRUCTURE,
                    title="The URL uses HTTP rather than HTTPS",
                    explanation=(
                        "HTTP does not protect traffic in transit. HTTPS would "
                        "still not prove that a destination is trustworthy."
                    ),
                    observed_value="http",
                    importance=EvidenceImportance.MEDIUM,
                    concept=EducationalConcept.SAFE_VERIFICATION,
                )
            )
        if features.has_non_default_port:
            suspicious.append(
                _evidence(
                    evidence_id="non_default_port",
                    category=EvidenceCategory.URL_STRUCTURE,
                    title="The URL uses a non-default port",
                    explanation=(
                        "Unusual ports can be legitimate, but they are less "
                        "typical for public web links and add uncertainty."
                    ),
                    observed_value=f"Port {normalized.port}",
                    importance=EvidenceImportance.MEDIUM,
                    concept=EducationalConcept.URL_STRUCTURE,
                )
            )
        if features.has_long_url:
            suspicious.append(
                _evidence(
                    evidence_id="long_url",
                    category=EvidenceCategory.URL_STRUCTURE,
                    title="The URL is unusually long",
                    explanation=(
                        "Long URLs can hide important components from view. Length "
                        "alone does not establish phishing."
                    ),
                    observed_value=f"{features.url_length} characters",
                    importance=EvidenceImportance.LOW,
                    concept=EducationalConcept.URL_STRUCTURE,
                )
            )
        if features.encoded_character_count:
            suspicious.append(
                _evidence(
                    evidence_id="encoded_characters",
                    category=EvidenceCategory.URL_STRUCTURE,
                    title="The URL contains encoded characters",
                    explanation=(
                        "Percent encoding is normal in many URLs, but it can make the "
                        "visible text harder to interpret."
                    ),
                    observed_value=(
                        f"{features.encoded_character_count} encoded sequence(s)"
                    ),
                    importance=EvidenceImportance.LOW,
                    concept=EducationalConcept.URL_STRUCTURE,
                )
            )
        if features.has_unusual_path_separator:
            suspicious.append(
                _evidence(
                    evidence_id="unusual_path_separators",
                    category=EvidenceCategory.URL_STRUCTURE,
                    title="The URL uses unusual path separators",
                    explanation=(
                        "Repeated slashes or backslashes can make a URL harder to "
                        "read and may be interpreted differently by software. This "
                        "indicator does not establish phishing by itself."
                    ),
                    observed_value="Unusual separator pattern detected; value hidden.",
                    importance=EvidenceImportance.LOW,
                    concept=EducationalConcept.URL_STRUCTURE,
                )
            )
        if features.suspicious_tokens:
            suspicious.append(
                _evidence(
                    evidence_id="suspicious_url_tokens",
                    category=EvidenceCategory.URL_STRUCTURE,
                    title="The URL contains action-oriented wording",
                    explanation=(
                        "Words about signing in, verification, payment, or urgency are "
                        "common in attacks and legitimate services. They are "
                        "supporting context only."
                    ),
                    observed_value=", ".join(features.suspicious_tokens),
                    importance=(
                        EvidenceImportance.MEDIUM
                        if len(features.suspicious_tokens) >= 2
                        else EvidenceImportance.LOW
                    ),
                    reliability=ConfidenceLevel.MODERATE,
                    concept=EducationalConcept.URL_STRUCTURE,
                )
            )

        if features.scheme_is_https:
            protective.append(
                _evidence(
                    evidence_id="https_transport",
                    category=EvidenceCategory.URL_STRUCTURE,
                    title="The URL uses HTTPS",
                    explanation=(
                        "HTTPS can protect traffic in transit. It does not prove who "
                        "operates the destination or that the content is safe."
                    ),
                    observed_value="https",
                    importance=EvidenceImportance.LOW,
                    concept=EducationalConcept.SAFE_VERIFICATION,
                )
            )
        if normalized.registered_domain:
            protective.append(
                _evidence(
                    evidence_id="registered_domain_identified",
                    category=EvidenceCategory.DOMAIN,
                    title="A registered domain was identified",
                    explanation=(
                        "Separating the registered domain from its subdomains makes "
                        "the destination easier to inspect. Identification is not "
                        "a safety guarantee."
                    ),
                    observed_value=normalized.registered_domain,
                    importance=EvidenceImportance.INFORMATIONAL,
                    concept=EducationalConcept.URL_STRUCTURE,
                )
            )
        if features.aligned_brands:
            protective.append(
                _evidence(
                    evidence_id="brand_domain_alignment",
                    category=EvidenceCategory.DOMAIN,
                    title="Brand wording aligns with the local domain mapping",
                    explanation=(
                        "The exact hostname brand token matches a registered domain in "
                        "the reviewed local mapping. This does not rule out a "
                        "compromised page or misleading path."
                    ),
                    observed_value=", ".join(features.aligned_brands),
                    importance=EvidenceImportance.LOW,
                    reliability=ConfidenceLevel.MODERATE,
                    concept=EducationalConcept.SUSPICIOUS_DOMAINS,
                )
            )

        return UrlEvidenceSet(
            suspicious=tuple(suspicious),
            protective=tuple(protective),
        )


def _evidence(
    *,
    evidence_id: str,
    category: EvidenceCategory,
    title: str,
    explanation: str,
    observed_value: str | None,
    importance: EvidenceImportance,
    concept: EducationalConcept,
    reliability: ConfidenceLevel = ConfidenceLevel.HIGH,
) -> Evidence:
    return Evidence(
        evidence_id=evidence_id,
        category=category,
        title=title,
        explanation=explanation,
        observed_value=observed_value,
        importance=importance,
        source=EvidenceSource.PASSIVE_ANALYSIS,
        reliability=reliability,
        educational_concept=concept,
    )

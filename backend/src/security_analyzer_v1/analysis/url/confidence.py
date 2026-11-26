"""Confidence calculation kept independent from risk prediction."""

from typing import Protocol

from security_analyzer_v1.analysis.url.evidence import UrlEvidenceSet
from security_analyzer_v1.analysis.url.features import UrlLexicalFeatures
from security_analyzer_v1.schemas import ConfidenceAssessment, ConfidenceLevel


class UrlConfidenceCalculator(Protocol):
    def calculate(
        self,
        features: UrlLexicalFeatures,
        evidence: UrlEvidenceSet,
    ) -> ConfidenceAssessment:
        """Calculate confidence without receiving or altering a risk result."""


class PassiveUrlConfidenceCalculator:
    """Describe evidence reliability and check coverage, not attack likelihood."""

    def calculate(
        self,
        features: UrlLexicalFeatures,
        evidence: UrlEvidenceSet,
    ) -> ConfidenceAssessment:
        evidence_ids = {item.evidence_id for item in evidence.suspicious}
        directly_observed = evidence_ids & {
            "url_userinfo_deception",
            "ip_address_hostname",
            "brand_domain_mismatch",
            "brand_lookalike_domain",
        }
        if directly_observed:
            return ConfidenceAssessment(
                level=ConfidenceLevel.MODERATE,
                rationale=(
                    "Moderate confidence: the URL itself showed one or more clear "
                    "warning signs. The app did not open the website or check its "
                    "reputation, DNS, redirects, or certificate."
                ),
            )

        observed_count = len(evidence.suspicious) + len(evidence.protective)
        if observed_count and (
            features.is_known_shortener or features.has_excessive_subdomains
        ):
            return ConfidenceAssessment(
                level=ConfidenceLevel.MODERATE,
                rationale=(
                    "Moderate confidence in the reported URL-structure observations; "
                    "the shortened or layered destination remains unverified because "
                    "active checks are disabled."
                ),
            )
        return ConfidenceAssessment(
            level=ConfidenceLevel.LOW,
            rationale=(
                "Low confidence: the app only checked the link's wording and "
                "structure. It did not open the website, so this result cannot prove "
                "the destination is safe."
            ),
        )

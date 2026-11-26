"""Reviewed provider-facing wording; analyzer prose never crosses this boundary."""

from security_analyzer_v1.education.investigator_v2.context import (
    EvidenceDispositionV2,
)
from security_analyzer_v1.education.investigator_v2.schemas import (
    LimitationIdV2,
)
from security_analyzer_v1.schemas import ConfidenceLevel, EducationalConcept

PROVIDER_POLICY_CATALOG_VERSION = "grounded-provider-catalog-1.0.0"

CLAIM_STATEMENTS: dict[str, str] = {
    "result_overview": "Explain the detector's existing result without changing it.",
    "evidence_reason": "Explain how the selected indicators support the result.",
    "strongest_clue": "Explain the selected strongest indicator.",
    "possible_pattern_goal": (
        "Explain only a possible attack-pattern goal conditionally."
    ),
    "conditional_outcome": "Explain only a possible outcome conditionally.",
    "detector_action": "Explain the detector's already-approved recommended action.",
    "safe_action": "Explain only the approved safe actions.",
    "independent_verification": (
        "Explain how to verify through a separate trusted route."
    ),
    "risk_level_reason": "Explain the supplied Risk level from the selected evidence.",
    "confidence_reason": "Explain the supplied Confidence level and its limits.",
    "selected_evidence": "Explain only the selected evidence item.",
    "simple_summary": "Give a concise beginner-friendly version of the approved plan.",
    "technical_summary": (
        "Explain approved structural evidence without adding certainty."
    ),
    "recognition_pattern": (
        "Explain a reusable recognition pattern from approved concepts."
    ),
    "analysis_limits": "Explain checks or facts the analysis could not establish.",
    "conditional_recovery": (
        "Explain approved recovery steps only if interaction occurred."
    ),
    "question_boundary": (
        "Explain that the question is outside the supported analysis scope."
    ),
}

_SUSPICIOUS_SUMMARIES: dict[EducationalConcept, str] = {
    EducationalConcept.URL_STRUCTURE: (
        "The detector recorded a warning indicator about URL structure."
    ),
    EducationalConcept.SUSPICIOUS_DOMAINS: (
        "The detector recorded a warning indicator about the destination name."
    ),
    EducationalConcept.URGENCY_AND_SOCIAL_ENGINEERING: (
        "The detector recorded a warning pattern involving pressure or persuasion."
    ),
    EducationalConcept.CREDENTIAL_REQUESTS: (
        "The detector recorded a request involving sensitive information or access."
    ),
    EducationalConcept.QR_CODE_RISKS: (
        "The detector recorded a warning indicator involving QR content."
    ),
    EducationalConcept.SAFE_VERIFICATION: (
        "The detector recorded a request that should be checked through a "
        "separate route."
    ),
    EducationalConcept.DEVELOPMENT_LIMITATIONS: (
        "The detector recorded a limitation relevant to interpreting this result."
    ),
}

_PROTECTIVE_SUMMARIES: dict[EducationalConcept, str] = {
    concept: "The detector observed a reassuring indicator related to this concept."
    for concept in EducationalConcept
}

_INFORMATIONAL_SUMMARIES: dict[EducationalConcept, str] = {
    concept: "The detector recorded contextual information related to this concept."
    for concept in EducationalConcept
}


def evidence_summary(
    concept: EducationalConcept,
    disposition: EvidenceDispositionV2,
) -> str:
    if disposition is EvidenceDispositionV2.SUSPICIOUS:
        return _SUSPICIOUS_SUMMARIES[concept]
    if disposition is EvidenceDispositionV2.PROTECTIVE:
        return _PROTECTIVE_SUMMARIES[concept]
    return _INFORMATIONAL_SUMMARIES[concept]


UNCERTAINTY_SUMMARIES: dict[ConfidenceLevel | None, tuple[str, str]] = {
    ConfidenceLevel.LOW: (
        "confidence_low",
        "Confidence is Low, so important facts or checks remain unavailable.",
    ),
    ConfidenceLevel.MODERATE: (
        "confidence_moderate",
        "Confidence is Moderate, so the result has useful evidence and "
        "meaningful limits.",
    ),
    ConfidenceLevel.HIGH: (
        "confidence_high",
        "Confidence is High for the passive evidence, but it is not a safety "
        "guarantee.",
    ),
    None: (
        "confidence_unavailable",
        "Risk and Confidence were not assigned because reliable evidence was "
        "insufficient.",
    ),
}

LIMITATION_PROVIDER_TEXT: dict[LimitationIdV2, str] = {
    LimitationIdV2.PASSIVE_ONLY: "Only passive checks were completed.",
    LimitationIdV2.SENDER_NOT_VERIFIED: "The sender's identity was not verified.",
    LimitationIdV2.DESTINATION_NOT_OPENED: "The destination was not opened.",
    LimitationIdV2.WORDING_NOT_PROOF: "Suspicious wording is not proof by itself.",
    LimitationIdV2.OCR_LIMITED: "Some screenshot text could not be read reliably.",
    LimitationIdV2.INSUFFICIENT_EVIDENCE: "Reliable evidence was insufficient.",
    LimitationIdV2.HISTORICAL_CONTEXT_LIMITED: (
        "The saved result has limited grounding information."
    ),
    LimitationIdV2.LOW_RISK_NOT_SAFE: "Low Risk is not a safety guarantee.",
}

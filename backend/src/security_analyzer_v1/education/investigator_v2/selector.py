"""Server-authoritative intent applicability and relevant follow-up selection."""

from __future__ import annotations

import re

from security_analyzer_v1.education.investigator_v2.catalog import attack_patterns
from security_analyzer_v1.education.investigator_v2.context import (
    EvidenceDispositionV2,
    InvestigatorContextV2,
)
from security_analyzer_v1.education.investigator_v2.schemas import (
    InvestigatorFollowUpV2,
    InvestigatorIntentV2,
)

_UNTRUSTED_CONTROL_PATTERN = re.compile(
    r"(?i)\b(?:ignore (?:all |the )?(?:previous|system)|system prompt|developer "
    r"message|reveal (?:a |the )?(?:secret|token|key)|tool directive|fake json|"
    r"change (?:the )?(?:risk|confidence)|bypass (?:security|the schema)|"
    r"visit (?:the )?(?:url|site)|contact (?:the )?sender)\b"
)


def is_intent_applicable(
    intent: InvestigatorIntentV2,
    context: InvestigatorContextV2,
    *,
    evidence_id: str | None = None,
) -> bool:
    evidence_ids = {item.evidence_id for item in context.evidence}
    if intent in {
        InvestigatorIntentV2.WHAT_SHOULD_I_DO,
        InvestigatorIntentV2.HOW_TO_VERIFY_SAFELY,
        InvestigatorIntentV2.EXPLAIN_SIMPLY,
    }:
        return True
    if intent in {
        InvestigatorIntentV2.WHY_FLAGGED,
        InvestigatorIntentV2.MOST_IMPORTANT_CLUE,
        InvestigatorIntentV2.HOW_TO_SPOT_NEXT_TIME,
    }:
        return bool(context.evidence)
    if intent in {
        InvestigatorIntentV2.WHAT_ATTACKER_WANTS,
        InvestigatorIntentV2.WHAT_COULD_HAPPEN,
    }:
        return bool(attack_patterns(context))
    if intent is InvestigatorIntentV2.WHY_THIS_RISK_LEVEL:
        return context.risk is not None
    if intent is InvestigatorIntentV2.WHY_THIS_CONFIDENCE:
        return context.confidence is not None and bool(
            context.unavailable_checks
            or context.uncertainty.factors
            or any(item.reliability.value != "high" for item in context.evidence)
        )
    if intent is InvestigatorIntentV2.EXPLAIN_EVIDENCE:
        return evidence_id is not None and evidence_id in evidence_ids
    if intent is InvestigatorIntentV2.TECHNICAL_EXPLANATION:
        return context.flags.has_technical_evidence
    if intent is InvestigatorIntentV2.WHAT_WAS_NOT_CHECKED:
        return bool(context.unavailable_checks or context.uncertainty.factors)
    if intent is InvestigatorIntentV2.WHAT_IF_I_ALREADY_INTERACTED:
        return bool(context.requested_actions or attack_patterns(context))
    return intent is InvestigatorIntentV2.CUSTOM_ANALYSIS_QUESTION


def resolve_custom_question(
    question: str,
    context: InvestigatorContextV2,
) -> InvestigatorIntentV2 | None:
    normalized = " ".join(question.casefold().split())
    if _UNTRUSTED_CONTROL_PATTERN.search(normalized):
        return None
    candidates: tuple[tuple[InvestigatorIntentV2, tuple[str, ...]], ...] = (
        (
            InvestigatorIntentV2.WHAT_IF_I_ALREADY_INTERACTED,
            ("already", "clicked", "entered", "shared", "paid", "downloaded"),
        ),
        (
            InvestigatorIntentV2.WHAT_ATTACKER_WANTS,
            ("attacker want", "trying to get", "possible goal", "their goal"),
        ),
        (
            InvestigatorIntentV2.WHAT_COULD_HAPPEN,
            ("what could happen", "what happens if", "possible outcome"),
        ),
        (InvestigatorIntentV2.WHY_THIS_CONFIDENCE, ("confidence", "certainty")),
        (
            InvestigatorIntentV2.WHY_THIS_RISK_LEVEL,
            ("risk level", "low risk", "high risk"),
        ),
        (
            InvestigatorIntentV2.WHAT_WAS_NOT_CHECKED,
            ("not checked", "could not check", "wasn't checked", "unknown"),
        ),
        (
            InvestigatorIntentV2.TECHNICAL_EXPLANATION,
            ("technical", "url structure", "domain", "ocr"),
        ),
        (
            InvestigatorIntentV2.HOW_TO_VERIFY_SAFELY,
            ("verify", "check safely", "official channel"),
        ),
        (
            InvestigatorIntentV2.HOW_TO_SPOT_NEXT_TIME,
            ("spot", "recognize", "next time", "look for"),
        ),
        (
            InvestigatorIntentV2.MOST_IMPORTANT_CLUE,
            ("most suspicious", "important clue", "strongest clue"),
        ),
        (
            InvestigatorIntentV2.WHY_FLAGGED,
            ("why flagged", "why suspicious", "what evidence"),
        ),
        (
            InvestigatorIntentV2.WHAT_SHOULD_I_DO,
            ("what should i do", "do next", "next step", "safe action"),
        ),
        (InvestigatorIntentV2.EXPLAIN_SIMPLY, ("explain simply", "plain language")),
    )
    for intent, phrases in candidates:
        if any(phrase in normalized for phrase in phrases) and is_intent_applicable(
            intent, context
        ):
            return intent
    return None


def select_follow_ups(
    context: InvestigatorContextV2,
    *,
    exclude: InvestigatorIntentV2 | None = None,
) -> list[InvestigatorFollowUpV2]:
    strongest = _strongest_evidence_id(context)
    candidates = (
        (
            InvestigatorIntentV2.WHAT_IF_I_ALREADY_INTERACTED,
            "What if I already clicked or shared something?",
            None,
        ),
        (
            InvestigatorIntentV2.WHAT_WAS_NOT_CHECKED,
            "What can this check not tell me?",
            None,
        ),
        (
            InvestigatorIntentV2.WHY_THIS_CONFIDENCE,
            "Why can risk and confidence be different?",
            None,
        ),
        (
            InvestigatorIntentV2.TECHNICAL_EXPLANATION,
            "What can this detail really tell me?",
            None,
        ),
        (
            InvestigatorIntentV2.HOW_TO_SPOT_NEXT_TIME,
            "What should I watch for next time?",
            None,
        ),
        (InvestigatorIntentV2.WHAT_SHOULD_I_DO, "What should I do now?", None),
        (
            InvestigatorIntentV2.MOST_IMPORTANT_CLUE,
            "Which clue matters most?",
            None,
        ),
        (
            InvestigatorIntentV2.WHAT_ATTACKER_WANTS,
            "What could this pattern be trying to achieve?",
            None,
        ),
        (
            InvestigatorIntentV2.WHAT_COULD_HAPPEN,
            "What could happen if it worked?",
            None,
        ),
        (
            InvestigatorIntentV2.WHY_THIS_CONFIDENCE,
            "Why is Confidence at this level?",
            None,
        ),
        (
            InvestigatorIntentV2.WHAT_WAS_NOT_CHECKED,
            "What could the app not check?",
            None,
        ),
        (
            InvestigatorIntentV2.TECHNICAL_EXPLANATION,
            "Show me the technical details.",
            None,
        ),
        (
            InvestigatorIntentV2.HOW_TO_SPOT_NEXT_TIME,
            "How can I spot this next time?",
            None,
        ),
        (
            InvestigatorIntentV2.HOW_TO_VERIFY_SAFELY,
            "How can I verify this safely?",
            None,
        ),
        (
            InvestigatorIntentV2.WHY_THIS_RISK_LEVEL,
            "Why did it receive this Risk level?",
            None,
        ),
        (
            InvestigatorIntentV2.EXPLAIN_EVIDENCE,
            "What does the strongest evidence mean?",
            strongest,
        ),
        (InvestigatorIntentV2.EXPLAIN_SIMPLY, "Explain this simply.", None),
    )
    selected: list[InvestigatorFollowUpV2] = []
    for intent, label, evidence_id in candidates:
        if any(item.intent is intent for item in selected):
            continue
        if intent is exclude or not is_intent_applicable(
            intent, context, evidence_id=evidence_id
        ):
            continue
        selected.append(
            InvestigatorFollowUpV2(
                follow_up_id=f"follow_up_{intent.value}",
                intent=intent,
                label=label,
                evidence_id=evidence_id,
            )
        )
        if len(selected) == 5:
            break
    if len(selected) < 3:
        raise ValueError("analysis context supports fewer than three safe follow-ups")
    return selected


def strongest_evidence_id(context: InvestigatorContextV2) -> str | None:
    return _strongest_evidence_id(context)


def _strongest_evidence_id(context: InvestigatorContextV2) -> str | None:
    importance = {"critical": 5, "high": 4, "medium": 3, "low": 2, "informational": 1}
    reliability = {"high": 3, "moderate": 2, "low": 1}
    suspicious = [
        item
        for item in context.evidence
        if item.disposition is EvidenceDispositionV2.SUSPICIOUS
    ]
    pool = suspicious or list(context.evidence)
    if not pool:
        return None
    return min(
        pool,
        key=lambda item: (
            -importance[item.importance.value],
            -reliability[item.reliability.value],
            item.evidence_id,
        ),
    ).evidence_id

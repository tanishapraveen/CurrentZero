"""Archived Sprint 5B follow-up wire identity; never used for product presentation.

Copied without semantic changes from a844d8c selector.select_follow_ups. The
frozen evaluation must not inherit later UI question ordering or copy edits.
This does not authorize another provider evaluation.
"""

from security_analyzer_v1.education.investigator_v2.context import InvestigatorContextV2
from security_analyzer_v1.education.investigator_v2.schemas import (
    InvestigatorFollowUpV2,
    InvestigatorIntentV2,
)
from security_analyzer_v1.education.investigator_v2.selector import (
    is_intent_applicable,
)
from security_analyzer_v1.education.investigator_v2.selector import (
    strongest_evidence_id as _strongest_evidence_id,
)


def select_follow_ups(
    context: InvestigatorContextV2,
    *,
    exclude: InvestigatorIntentV2 | None = None,
) -> list[InvestigatorFollowUpV2]:
    strongest = _strongest_evidence_id(context)
    candidates = (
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

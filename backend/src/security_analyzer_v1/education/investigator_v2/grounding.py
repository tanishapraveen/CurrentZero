"""Validate typed claims before and after deterministic rendering."""

from __future__ import annotations

import re

from security_analyzer_v1.education.investigator_v2.catalog import (
    CLAIMS_BY_INTENT,
    applicable_limitation_ids,
    applicable_safe_action_ids,
    attack_patterns,
)
from security_analyzer_v1.education.investigator_v2.context import (
    InvestigatorContextV2,
)
from security_analyzer_v1.education.investigator_v2.schemas import (
    InvestigatorAnswerV2,
    InvestigatorResponsePlanV2,
    ResponseConditionalityV2,
)

_UNSAFE_OUTPUT = re.compile(
    r"(?i)\b(?:definitely phishing|sender is fake|website is safe|site is safe|"
    r"domain belongs to|has been compromised|was compromised|actual attacker "
    r"wants|guaranteed safe)\b"
)
_INVENTED_DESTINATION = re.compile(r"(?i)(?:https?://|www\.)")
_PHONE_NUMBER = re.compile(r"(?<!\w)(?:\+?\d[\d .()-]{7,}\d)(?!\w)")


class InvestigatorGroundingError(RuntimeError):
    """A response plan or rendered answer exceeded its trusted context."""


class InvestigatorGroundingValidatorV2:
    def validate_plan(
        self,
        plan: InvestigatorResponsePlanV2,
        context: InvestigatorContextV2,
    ) -> None:
        if plan.risk is not context.risk or plan.confidence is not context.confidence:
            raise InvestigatorGroundingError("detector scores changed")
        evidence = {item.evidence_id: item for item in context.evidence}
        if not set(plan.evidence_ids).issubset(evidence):
            raise InvestigatorGroundingError("unsupported evidence reference")
        if plan.boundary_reason is None:
            if not set(plan.allowed_claim_ids).issubset(CLAIMS_BY_INTENT[plan.intent]):
                raise InvestigatorGroundingError("unsupported claim type")
        elif plan.allowed_claim_ids != ["question_boundary"]:
            raise InvestigatorGroundingError("malformed boundary plan")
        supported_patterns = {item.pattern_id for item in attack_patterns(context)}
        if not set(plan.attack_pattern_ids).issubset(supported_patterns):
            raise InvestigatorGroundingError("unsupported attack pattern")
        if not set(plan.safe_action_ids).issubset(applicable_safe_action_ids(context)):
            raise InvestigatorGroundingError("unsupported safe action")
        if not set(plan.limitation_ids).issubset(applicable_limitation_ids(context)):
            raise InvestigatorGroundingError("unsupported limitation")
        supported_concepts = {
            evidence[evidence_id].educational_concept
            for evidence_id in plan.evidence_ids
        }
        if not set(plan.concept_ids).issubset(supported_concepts):
            raise InvestigatorGroundingError("unsupported educational concept")
        if plan.attack_pattern_ids and (
            plan.conditionality is not ResponseConditionalityV2.CONDITIONAL
        ):
            raise InvestigatorGroundingError("attack pattern was stated as fact")

    def validate_answer(
        self,
        answer: InvestigatorAnswerV2,
        plan: InvestigatorResponsePlanV2,
    ) -> None:
        if answer.intent is not plan.intent or answer.depth is not plan.depth:
            raise InvestigatorGroundingError("rendered intent or depth changed")
        if {item.evidence_id for item in answer.evidence_references} != set(
            plan.evidence_ids
        ):
            raise InvestigatorGroundingError("rendered evidence changed")
        if {item.action_id for item in answer.safe_actions} != set(
            plan.safe_action_ids
        ):
            raise InvestigatorGroundingError("rendered actions changed")
        if {item.concept_id for item in answer.educational_concepts} != set(
            plan.concept_ids
        ):
            raise InvestigatorGroundingError("rendered concepts changed")
        if {item.limitation_id for item in answer.limitations} != set(
            plan.limitation_ids
        ):
            raise InvestigatorGroundingError("rendered limitations changed")
        prose = " ".join(
            value
            for value in (
                answer.answer,
                answer.why_this_matters or "",
                *(item.explanation for item in answer.safe_actions),
                *(item.explanation for item in answer.limitations),
            )
            if value
        )
        if _UNSAFE_OUTPUT.search(prose):
            raise InvestigatorGroundingError("unsupported definite claim")
        if _INVENTED_DESTINATION.search(prose) or _PHONE_NUMBER.search(prose):
            raise InvestigatorGroundingError("invented destination or contact value")

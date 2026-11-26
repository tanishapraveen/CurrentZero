"""Typed-plan-first deterministic Investigator 2.0 response engine."""

from __future__ import annotations

from dataclasses import dataclass

from security_analyzer_v1.education.catalog import EducationCatalog
from security_analyzer_v1.education.investigator_v2.catalog import (
    LIMITATION_TEXT,
    SAFE_ACTIONS,
    applicable_limitation_ids,
    applicable_safe_action_ids,
    attack_patterns,
)
from security_analyzer_v1.education.investigator_v2.context import (
    EvidenceDispositionV2,
    InvestigatorContextV2,
    InvestigatorEvidenceV2,
)
from security_analyzer_v1.education.investigator_v2.grounding import (
    InvestigatorGroundingError,
    InvestigatorGroundingValidatorV2,
)
from security_analyzer_v1.education.investigator_v2.plain_language import (
    simple_evidence,
    simplify,
    watch_for_next_time,
)
from security_analyzer_v1.education.investigator_v2.schemas import (
    AttackPatternIdV2,
    ExplanationDepthV2,
    InvestigatorAnswerResponseV2,
    InvestigatorAnswerV2,
    InvestigatorBoundaryReasonV2,
    InvestigatorConceptReferenceV2,
    InvestigatorDepthOptionV2,
    InvestigatorEvidenceReferenceV2,
    InvestigatorGroundingMetadataV2,
    InvestigatorGroundingStatusV2,
    InvestigatorGroundingTraceV2,
    InvestigatorIntentV2,
    InvestigatorLimitationV2,
    InvestigatorRespondRequestV2,
    InvestigatorResponseModeV2,
    InvestigatorResponsePlanV2,
    InvestigatorSafeActionV2,
    InvestigatorSessionResponseV2,
    LimitationIdV2,
    ResponseConditionalityV2,
    ResponseSectionIdV2,
    SafeActionIdV2,
)
from security_analyzer_v1.education.investigator_v2.selector import (
    is_intent_applicable,
    resolve_custom_question,
    select_follow_ups,
    strongest_evidence_id,
)
from security_analyzer_v1.schemas import ConfidenceLevel, RiskLevel


@dataclass(frozen=True, slots=True)
class InvestigatorEngineResultV2:
    response: InvestigatorAnswerResponseV2
    trace: InvestigatorGroundingTraceV2


class DeterministicInvestigatorEngineV2:
    def __init__(
        self,
        *,
        catalog: EducationCatalog,
        grounding: InvestigatorGroundingValidatorV2 | None = None,
    ) -> None:
        self._catalog = catalog
        self._grounding = grounding or InvestigatorGroundingValidatorV2()

    def session(self, context: InvestigatorContextV2) -> InvestigatorSessionResponseV2:
        intent = (
            InvestigatorIntentV2.WHY_FLAGGED
            if is_intent_applicable(InvestigatorIntentV2.WHY_FLAGGED, context)
            else InvestigatorIntentV2.EXPLAIN_SIMPLY
        )
        result = self.respond(
            context,
            InvestigatorRespondRequestV2(question_intent=intent),
        )
        return InvestigatorSessionResponseV2(
            deterministic_overview=result.response.answer,
            supported_follow_ups=select_follow_ups(context, exclude=intent),
            depth_options=self.depth_options(),
        )

    @staticmethod
    def depth_options() -> list[InvestigatorDepthOptionV2]:
        return [
            InvestigatorDepthOptionV2(
                depth=ExplanationDepthV2.SIMPLE,
                label="Simple",
                description="A short explanation in everyday language.",
            ),
            InvestigatorDepthOptionV2(
                depth=ExplanationDepthV2.DETAILED,
                label="Detailed",
                description="More context about how the evidence fits together.",
            ),
            InvestigatorDepthOptionV2(
                depth=ExplanationDepthV2.TECHNICAL,
                label="Technical",
                description="Deeper mechanics without adding certainty.",
            ),
        ]

    def respond(
        self,
        context: InvestigatorContextV2,
        request: InvestigatorRespondRequestV2,
    ) -> InvestigatorEngineResultV2:
        plan = self.prepare_plan(context, request)
        answer = self._render(plan, context)
        self._grounding.validate_answer(answer, plan)
        response = InvestigatorAnswerResponseV2(
            answer=answer,
            grounding=InvestigatorGroundingMetadataV2(
                status=InvestigatorGroundingStatusV2.PASSED,
                used_evidence_ids=plan.evidence_ids,
                used_concept_ids=plan.concept_ids,
                safe_action_ids=plan.safe_action_ids,
                limitation_ids=plan.limitation_ids,
            ),
            suggested_follow_ups=select_follow_ups(context, exclude=plan.intent),
            boundary_reason=plan.boundary_reason,
        )
        return InvestigatorEngineResultV2(
            response=response,
            trace=InvestigatorGroundingTraceV2(
                intent=plan.intent,
                evidence_ids=plan.evidence_ids,
                concept_ids=plan.concept_ids,
                safe_action_ids=plan.safe_action_ids,
                limitation_ids=plan.limitation_ids,
                attack_pattern_ids=plan.attack_pattern_ids,
                response_mode=InvestigatorResponseModeV2.DETERMINISTIC_ONLY,
                depth=plan.depth,
            ),
        )

    def prepare_plan(
        self,
        context: InvestigatorContextV2,
        request: InvestigatorRespondRequestV2,
    ) -> InvestigatorResponsePlanV2:
        """Build and validate the only plan an optional wording layer may use."""

        intent = request.question_intent
        boundary: InvestigatorBoundaryReasonV2 | None = None
        if intent is InvestigatorIntentV2.CUSTOM_ANALYSIS_QUESTION:
            resolved = resolve_custom_question(request.custom_question or "", context)
            if resolved is None:
                boundary = InvestigatorBoundaryReasonV2.QUESTION_OUT_OF_SCOPE
            else:
                intent = resolved
        if boundary is None and not is_intent_applicable(
            intent,
            context,
            evidence_id=request.evidence_id,
        ):
            boundary = InvestigatorBoundaryReasonV2.INTENT_NOT_APPLICABLE
        plan = self._build_plan(
            context,
            intent=intent,
            depth=request.depth,
            evidence_id=request.evidence_id,
            boundary=boundary,
        )
        self._grounding.validate_plan(plan, context)
        return plan

    def _build_plan(
        self,
        context: InvestigatorContextV2,
        *,
        intent: InvestigatorIntentV2,
        depth: ExplanationDepthV2,
        evidence_id: str | None,
        boundary: InvestigatorBoundaryReasonV2 | None,
    ) -> InvestigatorResponsePlanV2:
        if boundary is not None:
            return InvestigatorResponsePlanV2(
                intent=intent,
                risk=context.risk,
                confidence=context.confidence,
                allowed_claim_ids=["question_boundary"],
                evidence_ids=[],
                attack_pattern_ids=[],
                concept_ids=[],
                safe_action_ids=[],
                limitation_ids=[],
                conditionality=_conditionality(intent),
                depth=depth,
                response_section_ids=[ResponseSectionIdV2.ANSWER],
                boundary_reason=boundary,
            )
        selected_ids = _selected_evidence_ids(context, intent, evidence_id)
        patterns = attack_patterns(context) if intent in _PATTERN_INTENTS else ()
        selected_ids = list(
            dict.fromkeys(
                selected_ids
                + [identifier for item in patterns for identifier in item.evidence_ids]
            )
        )
        selected = [
            item for item in context.evidence if item.evidence_id in selected_ids
        ]
        actions = _select_actions(intent, context)
        limitations = _select_limitations(intent, context)
        concepts = list(dict.fromkeys(item.educational_concept for item in selected))
        return InvestigatorResponsePlanV2(
            intent=intent,
            risk=context.risk,
            confidence=context.confidence,
            allowed_claim_ids=_claim_ids(intent),
            evidence_ids=selected_ids,
            attack_pattern_ids=[item.pattern_id for item in patterns],
            concept_ids=concepts,
            safe_action_ids=actions,
            limitation_ids=limitations,
            conditionality=_conditionality(intent),
            depth=depth,
            response_section_ids=_section_ids(
                has_evidence=bool(selected_ids),
                has_actions=bool(actions),
                has_limitations=bool(limitations),
                has_concepts=bool(concepts),
            ),
        )

    def _render(
        self,
        plan: InvestigatorResponsePlanV2,
        context: InvestigatorContextV2,
    ) -> InvestigatorAnswerV2:
        selected = [
            item for item in context.evidence if item.evidence_id in plan.evidence_ids
        ]
        answer_text = (
            _boundary_text(plan.boundary_reason)
            if plan.boundary_reason is not None
            else _render_answer(plan, context, selected)
        )
        return InvestigatorAnswerV2(
            intent=plan.intent,
            depth=plan.depth,
            answer=answer_text,
            why_this_matters=_why_this_matters(plan, selected, self._catalog),
            evidence_references=[
                InvestigatorEvidenceReferenceV2(
                    evidence_id=item.evidence_id,
                    label=item.title,
                )
                for item in selected
            ],
            safe_actions=[
                InvestigatorSafeActionV2(
                    action_id=action_id,
                    title=simplify(SAFE_ACTIONS[action_id].title),
                    explanation=simplify(SAFE_ACTIONS[action_id].explanation),
                )
                for action_id in plan.safe_action_ids
            ],
            educational_concepts=[
                InvestigatorConceptReferenceV2(
                    concept_id=concept_id,
                    title=self._catalog.concept(concept_id).title,
                    learn_topic_id=self._catalog.concept(concept_id).learn_topic_id,
                )
                for concept_id in plan.concept_ids
            ],
            limitations=[
                InvestigatorLimitationV2(
                    limitation_id=limitation_id,
                    explanation=simplify(LIMITATION_TEXT[limitation_id]),
                )
                for limitation_id in plan.limitation_ids
            ],
        )


_PATTERN_INTENTS = {
    InvestigatorIntentV2.WHAT_ATTACKER_WANTS,
    InvestigatorIntentV2.WHAT_COULD_HAPPEN,
    InvestigatorIntentV2.WHAT_IF_I_ALREADY_INTERACTED,
}


def _conditionality(intent: InvestigatorIntentV2) -> ResponseConditionalityV2:
    return (
        ResponseConditionalityV2.CONDITIONAL
        if intent in _PATTERN_INTENTS
        else ResponseConditionalityV2.FACTUAL
    )


def _selected_evidence_ids(
    context: InvestigatorContextV2,
    intent: InvestigatorIntentV2,
    evidence_id: str | None,
) -> list[str]:
    if intent is InvestigatorIntentV2.EXPLAIN_EVIDENCE:
        return [evidence_id] if evidence_id is not None else []
    if intent in {
        InvestigatorIntentV2.WHY_FLAGGED,
        InvestigatorIntentV2.MOST_IMPORTANT_CLUE,
        InvestigatorIntentV2.WHY_THIS_RISK_LEVEL,
        InvestigatorIntentV2.EXPLAIN_SIMPLY,
        InvestigatorIntentV2.TECHNICAL_EXPLANATION,
        InvestigatorIntentV2.HOW_TO_SPOT_NEXT_TIME,
    }:
        strongest = strongest_evidence_id(context)
        return [strongest] if strongest is not None else []
    if intent is InvestigatorIntentV2.WHY_THIS_CONFIDENCE:
        limited = next(
            (
                item.evidence_id
                for item in context.evidence
                if item.reliability is not ConfidenceLevel.HIGH
            ),
            None,
        )
        return [limited] if limited is not None else []
    return []


def _claim_ids(intent: InvestigatorIntentV2) -> list[str]:
    return {
        InvestigatorIntentV2.WHY_FLAGGED: ["result_overview", "evidence_reason"],
        InvestigatorIntentV2.MOST_IMPORTANT_CLUE: ["strongest_clue"],
        InvestigatorIntentV2.WHAT_ATTACKER_WANTS: ["possible_pattern_goal"],
        InvestigatorIntentV2.WHAT_COULD_HAPPEN: ["conditional_outcome"],
        InvestigatorIntentV2.WHAT_SHOULD_I_DO: ["detector_action", "safe_action"],
        InvestigatorIntentV2.HOW_TO_VERIFY_SAFELY: ["independent_verification"],
        InvestigatorIntentV2.WHY_THIS_RISK_LEVEL: ["risk_level_reason"],
        InvestigatorIntentV2.WHY_THIS_CONFIDENCE: ["confidence_reason"],
        InvestigatorIntentV2.EXPLAIN_EVIDENCE: ["selected_evidence"],
        InvestigatorIntentV2.EXPLAIN_SIMPLY: ["simple_summary"],
        InvestigatorIntentV2.TECHNICAL_EXPLANATION: ["technical_summary"],
        InvestigatorIntentV2.HOW_TO_SPOT_NEXT_TIME: ["recognition_pattern"],
        InvestigatorIntentV2.WHAT_WAS_NOT_CHECKED: ["analysis_limits"],
        InvestigatorIntentV2.WHAT_IF_I_ALREADY_INTERACTED: ["conditional_recovery"],
    }[intent]


def _select_actions(
    intent: InvestigatorIntentV2,
    context: InvestigatorContextV2,
) -> list[SafeActionIdV2]:
    allowed = applicable_safe_action_ids(context)
    preferred: tuple[SafeActionIdV2, ...]
    if intent is InvestigatorIntentV2.WHAT_IF_I_ALREADY_INTERACTED:
        preferred = (
            SafeActionIdV2.SECURE_CREDENTIALS,
            SafeActionIdV2.PROTECT_PAYMENT_ACCOUNT,
            SafeActionIdV2.STOP_INTERACTION,
            SafeActionIdV2.ASK_TRUSTED_SUPPORT,
        )
    elif intent is InvestigatorIntentV2.HOW_TO_VERIFY_SAFELY:
        preferred = (
            SafeActionIdV2.VERIFY_OFFICIAL_CHANNEL,
            SafeActionIdV2.NAVIGATE_OFFICIALLY,
            SafeActionIdV2.CONTACT_TRUSTED_SOURCE,
        )
    elif intent is InvestigatorIntentV2.WHAT_SHOULD_I_DO:
        preferred = (
            SafeActionIdV2.STOP_INTERACTION,
            SafeActionIdV2.VERIFY_OFFICIAL_CHANNEL,
            SafeActionIdV2.NAVIGATE_OFFICIALLY,
            SafeActionIdV2.CONTACT_TRUSTED_SOURCE,
        )
    else:
        return []
    return [item for item in preferred if item in allowed][:3]


def _select_limitations(
    intent: InvestigatorIntentV2,
    context: InvestigatorContextV2,
) -> list[LimitationIdV2]:
    allowed = applicable_limitation_ids(context)
    priorities = (
        LimitationIdV2.INSUFFICIENT_EVIDENCE,
        LimitationIdV2.LOW_RISK_NOT_SAFE,
        LimitationIdV2.OCR_LIMITED,
        LimitationIdV2.SENDER_NOT_VERIFIED,
        LimitationIdV2.DESTINATION_NOT_OPENED,
        LimitationIdV2.WORDING_NOT_PROOF,
        LimitationIdV2.PASSIVE_ONLY,
    )
    maximum = (
        4
        if intent
        in {
            InvestigatorIntentV2.WHAT_WAS_NOT_CHECKED,
            InvestigatorIntentV2.WHY_THIS_CONFIDENCE,
            InvestigatorIntentV2.TECHNICAL_EXPLANATION,
        }
        else 2
    )
    return [item for item in priorities if item in allowed][:maximum]


def _section_ids(
    *,
    has_evidence: bool,
    has_actions: bool,
    has_limitations: bool,
    has_concepts: bool,
) -> list[ResponseSectionIdV2]:
    sections = [ResponseSectionIdV2.ANSWER]
    if has_evidence:
        sections.append(ResponseSectionIdV2.EVIDENCE)
    if has_actions:
        sections.append(ResponseSectionIdV2.SAFE_ACTION)
    if has_limitations:
        sections.append(ResponseSectionIdV2.UNCERTAINTY)
    if has_concepts:
        sections.append(ResponseSectionIdV2.LEARNING)
    return sections


def _boundary_text(reason: InvestigatorBoundaryReasonV2 | None) -> str:
    if reason is InvestigatorBoundaryReasonV2.QUESTION_OUT_OF_SCOPE:
        return (
            "I can answer questions about this analysis, phishing patterns, "
            "uncertainty, and safe next steps. Choose a suggested question to continue."
        )
    return (
        "That question is not supported by the evidence in this analysis. "
        "Choose a suggested question that matches the available findings."
    )


def _render_answer(
    plan: InvestigatorResponsePlanV2,
    context: InvestigatorContextV2,
    evidence: list[InvestigatorEvidenceV2],
) -> str:
    clue = evidence[0] if evidence else None
    risk = _risk_label(context.risk)
    confidence = _confidence_label(context.confidence)
    pattern = plan.attack_pattern_ids[0] if plan.attack_pattern_ids else None
    if plan.intent is InvestigatorIntentV2.WHY_FLAGGED:
        base = (
            f"The result is {risk}. {simple_evidence(clue)}"
            if clue
            else "There is not enough clear information to explain a risk level."
        )
    elif plan.intent is InvestigatorIntentV2.MOST_IMPORTANT_CLUE:
        if clue is None:
            raise InvestigatorGroundingError("required evidence was unavailable")
        if clue.disposition is EvidenceDispositionV2.SUSPICIOUS:
            base = f"Start with this warning: {simple_evidence(clue)}"
        else:
            base = (
                "No warning clue stood out here. "
                f"One useful detail: {simple_evidence(clue)}"
            )
    elif plan.intent is InvestigatorIntentV2.WHAT_ATTACKER_WANTS:
        base = _pattern_goal(pattern)
    elif plan.intent is InvestigatorIntentV2.WHAT_COULD_HAPPEN:
        base = _pattern_outcome(pattern)
    elif plan.intent is InvestigatorIntentV2.WHAT_SHOULD_I_DO:
        base = simplify(context.recommended_action.summary)
    elif plan.intent is InvestigatorIntentV2.HOW_TO_VERIFY_SAFELY:
        base = (
            "Open the company's app yourself or use a phone number you already know. "
            "Do not use the link or number from the message you are checking."
        )
    elif plan.intent is InvestigatorIntentV2.WHY_THIS_RISK_LEVEL:
        lead = f" {simple_evidence(clue)}" if clue else ""
        base = (
            f"The result is {risk}.{lead} "
            "Risk reflects the warning signs found together."
        )
    elif plan.intent is InvestigatorIntentV2.WHY_THIS_CONFIDENCE:
        base = (
            f"Confidence is {confidence}. It describes how much information backs "
            "this result, not how safe it is. Missing or unclear details limit "
            "what we can conclude."
        )
    elif plan.intent is InvestigatorIntentV2.EXPLAIN_EVIDENCE:
        if clue is None:
            raise InvestigatorGroundingError("required evidence was unavailable")
        base = simple_evidence(clue)
    elif plan.intent is InvestigatorIntentV2.HOW_TO_SPOT_NEXT_TIME:
        if clue is None:
            raise InvestigatorGroundingError("required evidence was unavailable")
        base = watch_for_next_time(clue)
    elif plan.intent is InvestigatorIntentV2.EXPLAIN_SIMPLY:
        base = (
            simple_evidence(clue)
            if clue
            else (
                "There is not enough clear information to explain a risk level. "
                "Check with the person or company using contact details "
                "you already know."
            )
        )
    elif plan.intent is InvestigatorIntentV2.TECHNICAL_EXPLANATION:
        if clue is None:
            raise InvestigatorGroundingError("required evidence was unavailable")
        base = f"Here is what this detail can tell you: {simple_evidence(clue)}"
        if plan.depth is ExplanationDepthV2.TECHNICAL:
            base += (
                f" Evidence category: {clue.category}. Source: {clue.source}. "
                f"Reliability: {clue.reliability.value}."
            )
    elif plan.intent is InvestigatorIntentV2.WHAT_WAS_NOT_CHECKED:
        titles = ", ".join(item.title for item in context.unavailable_checks)
        base = (
            f"The unavailable checks were: {titles}."
            if titles
            else f"The analysis reports this uncertainty: {context.uncertainty.summary}"
        )
        if plan.depth is ExplanationDepthV2.SIMPLE:
            base = (
                (
                    "This check cannot confirm who runs the website or what "
                    "happens after you use the link."
                )
                if context.flags.has_url or context.flags.has_qr
                else (
                    "This check looks at the submitted content. It cannot confirm "
                    "who sent it or whether their claims are true."
                )
            )
    else:
        base = _recovery_text(pattern)
    if (
        plan.depth is ExplanationDepthV2.DETAILED
        and clue
        and plan.intent
        in {
            InvestigatorIntentV2.WHY_FLAGGED,
            InvestigatorIntentV2.MOST_IMPORTANT_CLUE,
            InvestigatorIntentV2.EXPLAIN_EVIDENCE,
            InvestigatorIntentV2.EXPLAIN_SIMPLY,
        }
    ):
        return simplify(f"{base} {watch_for_next_time(clue)}")
    if plan.depth is ExplanationDepthV2.TECHNICAL:
        return (
            f"{base} Recorded Risk: {risk}; Confidence: {confidence}. "
            f"Analysis policy: {context.analyzer_versions.policy_version}."
        )
    return simplify(base)


def _why_this_matters(
    plan: InvestigatorResponsePlanV2,
    evidence: list[InvestigatorEvidenceV2],
    catalog: EducationCatalog,
) -> str | None:
    if plan.boundary_reason is not None or not evidence:
        return None
    if plan.depth is ExplanationDepthV2.SIMPLE:
        return None
    return catalog.concept(evidence[0].educational_concept).why_it_matters


def _risk_label(value: RiskLevel | None) -> str:
    return {
        RiskLevel.LOW_RISK: "Low Risk",
        RiskLevel.CAUTION: "Caution",
        RiskLevel.HIGH_RISK: "High Risk",
        None: "no Risk level",
    }[value]


def _confidence_label(value: ConfidenceLevel | None) -> str:
    return value.value.title() if value is not None else "not available"


def _pattern_goal(pattern: AttackPatternIdV2 | None) -> str:
    if pattern is None:
        return "There are not enough clues to explain a possible attacker's goal."
    values: dict[AttackPatternIdV2, str] = {
        AttackPatternIdV2.STRUCTURAL_DESTINATION_DECEPTION: (
            "A possible goal is to make you trust an unfamiliar website by putting "
            "a familiar name in its link."
        ),
        AttackPatternIdV2.CREDENTIAL_OR_CODE_CAPTURE: (
            "A possible goal is to get your password or sign-in code, then use "
            "it to get into your account."
        ),
        AttackPatternIdV2.PAYMENT_DIVERSION: (
            "A possible goal is to get you to send money or card details to "
            "the person behind the request."
        ),
        AttackPatternIdV2.PERSONAL_INFORMATION_COLLECTION: (
            "A possible goal is to collect details about you, then use them to "
            "pretend to be you or make another scam more convincing."
        ),
        AttackPatternIdV2.PRESSURED_LINK_INTERACTION: (
            "A possible goal is to rush you into doing what the message asks "
            "before you check whether it is real."
        ),
    }
    return values[pattern]


def _pattern_outcome(pattern: AttackPatternIdV2 | None) -> str:
    if pattern is None:
        return "There are not enough clues to say what could happen next."
    values: dict[AttackPatternIdV2, str] = {
        AttackPatternIdV2.STRUCTURAL_DESTINATION_DECEPTION: (
            "If you trusted the familiar name, you could end up on a different "
            "website than you expected. We cannot tell what that page would "
            "ask you to do."
        ),
        AttackPatternIdV2.CREDENTIAL_OR_CODE_CAPTURE: (
            "If someone entered a password or code, another person could attempt "
            "to access or change the account."
        ),
        AttackPatternIdV2.PAYMENT_DIVERSION: (
            "If payment information or money was sent, the recipient could attempt "
            "a transaction or keep the funds."
        ),
        AttackPatternIdV2.PERSONAL_INFORMATION_COLLECTION: (
            "If you shared personal details, someone could use them to pretend "
            "to be you or make a later scam sound believable."
        ),
        AttackPatternIdV2.PRESSURED_LINK_INTERACTION: (
            "If you acted before checking, you could follow a request you would "
            "otherwise question. These clues do not tell us what would happen "
            "after that."
        ),
    }
    return values[pattern]


def _recovery_text(pattern: AttackPatternIdV2 | None) -> str:
    if pattern is AttackPatternIdV2.CREDENTIAL_OR_CODE_CAPTURE:
        return (
            "If you shared a password or code, stop replying. Open the service's "
            "app or known website to secure your account."
        )
    if pattern is AttackPatternIdV2.PAYMENT_DIVERSION:
        return (
            "If you shared payment details or sent money, contact your bank or "
            "payment service using its app or a number you already know."
        )
    return (
        "If you already replied or used the link, stop there. Contact the person "
        "or company another way. If you shared private information, ask their "
        "official support team what to do next."
    )

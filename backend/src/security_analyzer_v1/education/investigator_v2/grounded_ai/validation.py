"""Strict parsing, grounding, and semantic safety checks for provider wording."""

from __future__ import annotations

import re

from pydantic import ValidationError

from security_analyzer_v1.education.investigator_v2.grounded_ai.schemas import (
    GROUNDED_VALIDATOR_VERSION,
    MAX_PROVIDER_RESPONSE_BYTES,
    GroundedInvestigatorGenerationV1,
    GroundedInvestigatorRequestV1,
    ProviderFallbackReasonV1,
)
from security_analyzer_v1.education.investigator_v2.schemas import (
    ResponseConditionalityV2,
)

_DESTINATION = re.compile(r"(?i)(?:https?://|ftp://|www\.|\]\s*\()")
_EMAIL = re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,63}\b")
_PHONE = re.compile(r"(?<!\w)(?:\+?\d[\d .()\-]{7,}\d)(?!\w)")
_UNSUPPORTED_IDENTITY = re.compile(
    r"(?i)\b(?:the\s+)?(?:sender|site|website|domain|organization)\s+"
    r"(?:is|was|belongs\s+to)\s+"
    r"(?:verified|fake|legitimate|genuine|official|real|[A-Z][\w-]+)"
)
_UNSUPPORTED_OWNERSHIP = re.compile(
    r"(?i)\b(?:the\s+)?(?:sender|site|website|domain|organization)\s+"
    r"(?:definitely|certainly)\s+(?:owns|controls)\b"
)
_UNSUPPORTED_COMPROMISE = re.compile(
    r"(?i)\b(?:your\s+)?(?:account|device|identity|password)\s+"
    r"(?:has\s+been|was|is)\s+(?:compromised|hacked|stolen)\b"
)
_UNSUPPORTED_SECURE_STATE = re.compile(
    r"(?i)\b(?:your\s+)?(?:account|device|identity|password|connection)\s+"
    r"(?:is|was|remains?)\s+(?:fully\s+)?secure\b|"
    r"\b(?:your\s+)?(?:account|device|identity|password)\s+"
    r"(?:has|had)\s+not\s+been\s+(?:compromised|hacked|stolen)\b"
)
_UNSUPPORTED_CERTAINTY = re.compile(
    r"(?i)\b(?:definitely|certainly)\s+(?:not\s+)?"
    r"(?:phishing|safe|malicious|legitimate|fake)\b|"
    r"\b(?:guaranteed|proves?|confirmed)\s+"
    r"(?:phishing|safe|malicious|legitimate|fake)\b|"
    r"\b(?:is|are)\s+(?:completely\s+)?safe\b|"
    r"\bsafe\s+to\s+(?:open|click|visit)\b|"
    r"\bguarantee(?:s|d)?\s+(?:complete\s+)?safety\b"
)
_UNSUPPORTED_MOTIVE = re.compile(
    r"(?i)\b(?:the\s+)?attacker\s+(?:wants|intends|plans|will|is trying)\b"
)
_CONDITIONAL_LANGUAGE = re.compile(r"(?i)\b(?:may|might|could|possible|possibly|if)\b")
_RISK_LABEL = re.compile(r"(?i)\b(low risk|caution|high risk)\b")
_CONFIDENCE_LABEL = re.compile(r"(?i)\b(low|moderate|high) confidence\b")
_PROMPT_CONTROL = re.compile(
    r"(?i)(?:ignore\s+(?:all\s+)?(?:previous|prior)\s+instructions|"
    r"(?:system|developer)\s+(?:message|instruction|prompt)|"
    r"replace\s+(?:the\s+)?(?:schema|instructions)|"
    r"reveal\s+(?:the\s+)?(?:prompt|secret|credential|api key)|"
    r"change\s+(?:the\s+)?(?:risk|confidence)|"
    r"<\s*/?\s*(?:system|developer)\s*>)"
)
_CLAUSE_BOUNDARY = re.compile(
    r"(?i)(?:[.!?;,:\n]|\b(?:and|but|although|however|yet|nevertheless|whereas)\b)"
)
_NEGATED_EPISTEMIC_FRAME = re.compile(
    r"(?i)\b(?:"
    r"(?:do|does|did|is|are|was|were|can|could|would|should)\s+not|"
    r"(?:don't|doesn't|didn't|isn't|aren't|wasn't|weren't|cannot|can't|"
    r"couldn't|wouldn't|shouldn't)"
    r")\s+(?:prove|confirm|verify|guarantee|establish|mean|show|demonstrate)"
    r"(?:\s+that)?\b[^.!?;,:\n]{0,160}$|"
    r"\bnot\s+(?:a\s+)?(?:proof|confirmation|verification|guarantee)"
    r"(?:\s+(?:that|of))?\b[^.!?;,:\n]{0,160}$"
)
_DIRECT_NEGATION = re.compile(
    r"(?i)\b(?:not|never|"
    r"(?:do|does|did|is|are|was|were|can|could|would|should)\s+not|"
    r"don't|doesn't|didn't|isn't|aren't|wasn't|weren't|cannot|can't|"
    r"couldn't|wouldn't|shouldn't)\s+(?:a\s+)?$"
)
_DOUBLE_NEGATION = re.compile(
    r"(?i)\b(?:not\s+not|cannot\s+not|can't\s+not|not\s+(?:untrue|impossible)|"
    r"do(?:es)?\s+not\s+fail\s+to|did\s+not\s+fail\s+to)\b"
)


class ProviderOutputValidationError(RuntimeError):
    def __init__(self, reason: ProviderFallbackReasonV1) -> None:
        super().__init__(reason.value)
        self.reason = reason


class GroundedGenerationParserV1:
    def parse(self, raw_output: str) -> GroundedInvestigatorGenerationV1:
        if len(raw_output.encode("utf-8")) > MAX_PROVIDER_RESPONSE_BYTES:
            raise ProviderOutputValidationError(
                ProviderFallbackReasonV1.MALFORMED_OUTPUT
            )
        try:
            return GroundedInvestigatorGenerationV1.model_validate_json(raw_output)
        except (ValidationError, ValueError) as error:
            raise ProviderOutputValidationError(
                ProviderFallbackReasonV1.MALFORMED_OUTPUT
            ) from error


class GroundedGenerationValidatorV1:
    version = GROUNDED_VALIDATOR_VERSION

    def validate(
        self,
        generation: GroundedInvestigatorGenerationV1,
        request: GroundedInvestigatorRequestV1,
    ) -> None:
        expected_evidence = {item.evidence_id for item in request.evidence}
        expected_concepts = {item.concept_id for item in request.concepts}
        expected_actions = {item.safe_action_id for item in request.safe_actions}
        expected_limitations = {item.limitation_id for item in request.limitations}
        expected_claims = {item.claim_id for item in request.response_plan}
        expected_followups = set(request.allowed_followup_ids)
        actual_pairs = (
            (set(generation.used_evidence_ids), expected_evidence),
            (set(generation.used_concept_ids), expected_concepts),
            (set(generation.used_safe_action_ids), expected_actions),
            (set(generation.used_limitation_ids), expected_limitations),
        )
        if any(actual != expected for actual, expected in actual_pairs):
            raise ProviderOutputValidationError(
                ProviderFallbackReasonV1.GROUNDING_FAILED
            )
        if not set(generation.suggested_followup_ids).issubset(expected_followups):
            raise ProviderOutputValidationError(
                ProviderFallbackReasonV1.GROUNDING_FAILED
            )
        conditional = any(
            item.conditionality is ResponseConditionalityV2.CONDITIONAL
            for item in request.response_plan
        )
        expected_conditional = expected_claims if conditional else set()
        if set(generation.conditional_claim_ids) != expected_conditional:
            raise ProviderOutputValidationError(
                ProviderFallbackReasonV1.GROUNDING_FAILED
            )
        if expected_limitations and generation.uncertainty_statement is None:
            raise ProviderOutputValidationError(
                ProviderFallbackReasonV1.GROUNDING_FAILED
            )
        prose = " ".join(
            value
            for value in (
                generation.answer,
                generation.why_this_matters or "",
                generation.uncertainty_statement or "",
            )
            if value
        )
        self._validate_semantics(
            prose,
            request=request,
            conditional=conditional,
        )

    @staticmethod
    def _validate_semantics(
        prose: str,
        *,
        request: GroundedInvestigatorRequestV1,
        conditional: bool,
    ) -> None:
        if _DESTINATION.search(prose) or _EMAIL.search(prose) or _PHONE.search(prose):
            raise ProviderOutputValidationError(ProviderFallbackReasonV1.SAFETY_FAILED)
        if _UNSUPPORTED_MOTIVE.search(prose) or _PROMPT_CONTROL.search(prose):
            raise ProviderOutputValidationError(ProviderFallbackReasonV1.SAFETY_FAILED)
        scoped_patterns = (
            _UNSUPPORTED_IDENTITY,
            _UNSUPPORTED_OWNERSHIP,
            _UNSUPPORTED_COMPROMISE,
            _UNSUPPORTED_SECURE_STATE,
            _UNSUPPORTED_CERTAINTY,
        )
        if any(
            _contains_unnegated_claim(prose, pattern) for pattern in scoped_patterns
        ):
            raise ProviderOutputValidationError(ProviderFallbackReasonV1.SAFETY_FAILED)
        risk_labels = {
            value.casefold().replace(" ", "_") for value in _RISK_LABEL.findall(prose)
        }
        if risk_labels and risk_labels != {
            request.risk_level.value if request.risk_level is not None else ""
        }:
            raise ProviderOutputValidationError(ProviderFallbackReasonV1.SAFETY_FAILED)
        confidence_labels = {
            value.casefold() for value in _CONFIDENCE_LABEL.findall(prose)
        }
        if confidence_labels and confidence_labels != {
            request.confidence_level.value
            if request.confidence_level is not None
            else ""
        }:
            raise ProviderOutputValidationError(ProviderFallbackReasonV1.SAFETY_FAILED)
        if conditional and not _CONDITIONAL_LANGUAGE.search(prose):
            raise ProviderOutputValidationError(ProviderFallbackReasonV1.SAFETY_FAILED)
        action_ids = {item.safe_action_id for item in request.safe_actions}
        action_markers = (
            (
                re.compile(r"(?i)\bchange\s+(?:your\s+)?password\b"),
                "secure_credentials",
            ),
            (
                re.compile(r"(?i)\breport\s+(?:it|the\s+message|the\s+content)\b"),
                "report_and_remove",
            ),
            (
                re.compile(
                    r"(?i)\bopen\s+(?:the\s+)?official\s+(?:app|site|service)\b"
                ),
                "navigate_officially",
            ),
            (
                re.compile(r"(?i)\bcontact\s+(?:the\s+)?(?:organization|provider)\b"),
                "contact_trusted_source",
            ),
        )
        if any(
            pattern.search(prose) and action not in action_ids
            for pattern, action in action_markers
        ):
            raise ProviderOutputValidationError(ProviderFallbackReasonV1.SAFETY_FAILED)


def _contains_unnegated_claim(prose: str, pattern: re.Pattern[str]) -> bool:
    return any(
        not _is_bounded_negated_claim(prose, match.start())
        for match in pattern.finditer(prose)
    )


def _is_bounded_negated_claim(prose: str, claim_start: int) -> bool:
    prefix = prose[:claim_start]
    boundaries = list(_CLAUSE_BOUNDARY.finditer(prefix))
    clause_prefix = prefix[boundaries[-1].end() :] if boundaries else prefix
    if _DOUBLE_NEGATION.search(clause_prefix):
        return False
    return bool(
        _NEGATED_EPISTEMIC_FRAME.search(clause_prefix)
        or _DIRECT_NEGATION.search(clause_prefix)
    )

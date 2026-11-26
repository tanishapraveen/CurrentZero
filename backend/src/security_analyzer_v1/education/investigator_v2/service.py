"""Context, engine, and existing-static-fallback coordination."""

from __future__ import annotations

from pydantic import ValidationError

from security_analyzer_v1.education.investigator import DeterministicInvestigator
from security_analyzer_v1.education.investigator_v2.catalog import LIMITATION_TEXT
from security_analyzer_v1.education.investigator_v2.context import (
    EducationSnapshot,
    InvestigatorContextV2,
    build_investigator_context,
)
from security_analyzer_v1.education.investigator_v2.engine import (
    DeterministicInvestigatorEngineV2,
)
from security_analyzer_v1.education.investigator_v2.grounding import (
    InvestigatorGroundingError,
)
from security_analyzer_v1.education.investigator_v2.schemas import (
    ExplanationDepthV2,
    InvestigatorAnswerResponseV2,
    InvestigatorAnswerV2,
    InvestigatorEvidenceReferenceV2,
    InvestigatorGroundingMetadataV2,
    InvestigatorGroundingStatusV2,
    InvestigatorIntentV2,
    InvestigatorLimitationV2,
    InvestigatorRespondRequestV2,
    InvestigatorSessionResponseV2,
    LimitationIdV2,
)
from security_analyzer_v1.education.investigator_v2.selector import (
    select_follow_ups,
)


class InvestigatorV2UnavailableError(RuntimeError):
    pass


class InvestigatorV2Service:
    def __init__(
        self,
        *,
        engine: DeterministicInvestigatorEngineV2,
        static_investigator: DeterministicInvestigator,
    ) -> None:
        self._engine = engine
        self._static = static_investigator

    def session(self, snapshot: EducationSnapshot) -> InvestigatorSessionResponseV2:
        context = self._context(snapshot)
        try:
            return self._engine.session(context)
        except (InvestigatorGroundingError, ValidationError, ValueError):
            fallback = self._fallback(
                snapshot,
                context,
                InvestigatorIntentV2.WHY_FLAGGED,
                ExplanationDepthV2.SIMPLE,
            )
            return InvestigatorSessionResponseV2(
                deterministic_overview=fallback.answer,
                supported_follow_ups=select_follow_ups(context),
                depth_options=self._engine.depth_options(),
            )

    def respond(
        self,
        snapshot: EducationSnapshot,
        request: InvestigatorRespondRequestV2,
    ) -> InvestigatorAnswerResponseV2:
        context = self._context(snapshot)
        try:
            return self._engine.respond(context, request).response
        except (InvestigatorGroundingError, ValidationError, ValueError):
            return self._fallback(
                snapshot,
                context,
                request.question_intent,
                request.depth,
            )

    @staticmethod
    def _context(snapshot: EducationSnapshot) -> InvestigatorContextV2:
        try:
            return build_investigator_context(snapshot)
        except (ValidationError, ValueError) as error:
            raise InvestigatorV2UnavailableError(
                "historical snapshot could not be mapped safely"
            ) from error

    def _fallback(
        self,
        snapshot: EducationSnapshot,
        context: InvestigatorContextV2,
        intent: InvestigatorIntentV2,
        depth: ExplanationDepthV2,
    ) -> InvestigatorAnswerResponseV2:
        try:
            report = self._static.investigate(snapshot)
        except (ValidationError, ValueError) as error:
            raise InvestigatorV2UnavailableError(
                "static Investigator fallback failed"
            ) from error
        primary = report.primary_explanation
        evidence_by_id = {item.evidence_id: item for item in context.evidence}
        references = [
            InvestigatorEvidenceReferenceV2(
                evidence_id=evidence_id,
                label=evidence_by_id[evidence_id].title,
            )
            for evidence_id in primary.evidence_ids
            if evidence_id in evidence_by_id
        ]
        limitation = LimitationIdV2.PASSIVE_ONLY
        answer = InvestigatorAnswerV2(
            intent=intent,
            depth=depth,
            answer=(
                "The interactive explanation could not be safely completed. "
                f"Here is the existing grounded overview: {primary.explanation}"
            ),
            evidence_references=references,
            safe_actions=[],
            educational_concepts=[],
            limitations=[
                InvestigatorLimitationV2(
                    limitation_id=limitation,
                    explanation=LIMITATION_TEXT[limitation],
                )
            ],
        )
        return InvestigatorAnswerResponseV2(
            answer=answer,
            grounding=InvestigatorGroundingMetadataV2(
                status=InvestigatorGroundingStatusV2.STATIC_FALLBACK,
                used_evidence_ids=[item.evidence_id for item in references],
                used_concept_ids=[],
                safe_action_ids=[],
                limitation_ids=[limitation],
            ),
            suggested_follow_ups=select_follow_ups(context, exclude=intent),
            fallback_used=True,
        )

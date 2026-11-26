"""Project a validated typed plan into a catalog-only provider request."""

from __future__ import annotations

from uuid import UUID, uuid4

from security_analyzer_v1.education.catalog import EducationCatalog
from security_analyzer_v1.education.investigator_v2.catalog import SAFE_ACTIONS
from security_analyzer_v1.education.investigator_v2.context import (
    InvestigatorContextV2,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.catalog import (
    CLAIM_STATEMENTS,
    LIMITATION_PROVIDER_TEXT,
    UNCERTAINTY_SUMMARIES,
    evidence_summary,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.schemas import (
    GroundedInvestigatorRequestV1,
    ProviderClaimV1,
    ProviderConceptV1,
    ProviderEvidenceV1,
    ProviderLimitationV1,
    ProviderSafeActionV1,
    ProviderUncertaintyV1,
)
from security_analyzer_v1.education.investigator_v2.schemas import (
    InvestigatorFollowUpV2,
    InvestigatorResponsePlanV2,
)


class ProviderProjectionError(RuntimeError):
    """The typed plan could not be projected without using unreviewed text."""


class ProviderPrivacyProjectorV1:
    def __init__(self, *, catalog: EducationCatalog) -> None:
        self._catalog = catalog

    def project(
        self,
        *,
        context: InvestigatorContextV2,
        plan: InvestigatorResponsePlanV2,
        user_question: str | None,
        follow_ups: list[InvestigatorFollowUpV2],
        request_id: UUID | None = None,
    ) -> GroundedInvestigatorRequestV1:
        evidence_by_id = {item.evidence_id: item for item in context.evidence}
        missing = set(plan.evidence_ids) - set(evidence_by_id)
        if missing:
            raise ProviderProjectionError("typed plan cites missing evidence")
        try:
            claims = tuple(
                ProviderClaimV1(
                    claim_id=claim_id,
                    approved_statement=CLAIM_STATEMENTS[claim_id],
                    conditionality=plan.conditionality,
                    supporting_evidence_ids=tuple(plan.evidence_ids),
                    supporting_concept_ids=tuple(plan.concept_ids),
                    supporting_action_ids=tuple(
                        item.value for item in plan.safe_action_ids
                    ),
                    supporting_limitation_ids=tuple(
                        item.value for item in plan.limitation_ids
                    ),
                )
                for claim_id in plan.allowed_claim_ids
            )
        except KeyError as error:
            raise ProviderProjectionError(
                "typed plan contains an unreviewed claim"
            ) from error

        uncertainty_id, uncertainty_text = UNCERTAINTY_SUMMARIES[context.confidence]
        selected_evidence = tuple(evidence_by_id[item] for item in plan.evidence_ids)
        action_categories = tuple(
            dict.fromkeys(item.action_type for item in context.requested_actions)
        )
        return GroundedInvestigatorRequestV1(
            request_id=request_id or uuid4(),
            input_type=context.input_type,
            depth=plan.depth,
            intent_id=plan.intent,
            risk_level=plan.risk,
            confidence_level=plan.confidence,
            evidence=tuple(
                ProviderEvidenceV1(
                    evidence_id=item.evidence_id,
                    safe_summary=evidence_summary(
                        item.educational_concept,
                        item.disposition,
                    ),
                    basis=item.basis,
                    disposition=item.disposition,
                    reliability=item.reliability,
                    importance=item.importance,
                    concept_id=item.educational_concept,
                )
                for item in selected_evidence
            ),
            requested_action_categories=action_categories,
            concepts=tuple(
                ProviderConceptV1(
                    concept_id=concept_id,
                    safe_summary=self._catalog.concept(
                        concept_id
                    ).plain_language_explanation,
                )
                for concept_id in plan.concept_ids
            ),
            safe_actions=tuple(
                ProviderSafeActionV1(
                    safe_action_id=action_id.value,
                    safe_summary=SAFE_ACTIONS[action_id].explanation,
                )
                for action_id in plan.safe_action_ids
            ),
            limitations=tuple(
                ProviderLimitationV1(
                    limitation_id=limitation_id.value,
                    safe_summary=LIMITATION_PROVIDER_TEXT[limitation_id],
                )
                for limitation_id in plan.limitation_ids
            ),
            uncertainty=ProviderUncertaintyV1(
                uncertainty_id=uncertainty_id,
                safe_summary=uncertainty_text,
            ),
            response_plan=claims,
            was_expected=context.user_context.was_expected,
            user_question=user_question,
            allowed_followup_ids=tuple(item.follow_up_id for item in follow_ups[:5]),
        )

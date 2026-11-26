"""Synthetic-only helpers for the Sprint 5B offline harness tests."""

from __future__ import annotations

import json
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

from pydantic import SecretStr

from security_analyzer_v1.education.catalog import load_catalog
from security_analyzer_v1.education.investigator_v2.context import (
    InvestigatorContextV2,
    build_investigator_context,
)
from security_analyzer_v1.education.investigator_v2.engine import (
    DeterministicInvestigatorEngineV2,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.controls import (
    ExternalProviderAdmissionController,
    ProviderBudgetGuard,
    ProviderCircuitBreaker,
    ProviderPricing,
    ProviderTokenGuard,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.harness import (
    GroundedInvestigatorHarnessV1,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.projection import (
    ProviderPrivacyProjectorV1,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.protocol import (
    FakeGroundedInvestigatorProvider,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.schemas import (
    GroundedInvestigatorGenerationV1,
    GroundedInvestigatorRequestV1,
    ProviderCallResultV1,
    ProviderCallStatusV1,
    ProviderUsageV1,
)
from security_analyzer_v1.education.investigator_v2.schemas import (
    ExplanationDepthV2,
    InvestigatorAnswerResponseV2,
    InvestigatorIntentV2,
    InvestigatorRespondRequestV2,
    InvestigatorResponsePlanV2,
    ResponseConditionalityV2,
)
from security_analyzer_v1.education.references import minimize_analysis_result
from security_analyzer_v1.schemas import AnalysisResult, MessageAnalysisResult

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
FIXTURE_DIRECTORY = REPOSITORY_ROOT / "shared" / "fixtures"
TEST_SAFETY_KEY = SecretStr("test-only-grounded-ai-safety-key-32-bytes-long")


@dataclass(frozen=True, slots=True)
class GroundedCase:
    context: InvestigatorContextV2
    plan: InvestigatorResponsePlanV2
    response: InvestigatorAnswerResponseV2


class QuarterCharacterTokenCounter:
    """Stable test tokenizer approximation; production remains provider-neutral."""

    def count_text(self, value: str) -> int:
        return max(1, (len(value) + 3) // 4)


def context_for(kind: str = "message") -> InvestigatorContextV2:
    fixture = (
        "message_analysis_development.json"
        if kind == "message"
        else "url_analysis_passive_development.json"
    )
    payload = json.loads((FIXTURE_DIRECTORY / fixture).read_text(encoding="utf-8"))
    result = (
        MessageAnalysisResult.model_validate(payload)
        if kind == "message"
        else AnalysisResult.model_validate(payload)
    )
    return build_investigator_context(minimize_analysis_result(result))


def grounded_case(
    *,
    kind: str = "message",
    intent: InvestigatorIntentV2 = InvestigatorIntentV2.WHY_FLAGGED,
    depth: ExplanationDepthV2 = ExplanationDepthV2.SIMPLE,
) -> GroundedCase:
    context = context_for(kind)
    request = InvestigatorRespondRequestV2(question_intent=intent, depth=depth)
    engine = DeterministicInvestigatorEngineV2(catalog=load_catalog())
    plan = engine.prepare_plan(context, request)
    result = engine.respond(context, request)
    return GroundedCase(context=context, plan=plan, response=result.response)


def projected_request(case: GroundedCase) -> GroundedInvestigatorRequestV1:
    return ProviderPrivacyProjectorV1(catalog=load_catalog()).project(
        context=case.context,
        plan=case.plan,
        user_question=None,
        follow_ups=case.response.suggested_follow_ups,
    )


def valid_generation(
    request: GroundedInvestigatorRequestV1,
) -> GroundedInvestigatorGenerationV1:
    conditional = any(
        item.conditionality is ResponseConditionalityV2.CONDITIONAL
        for item in request.response_plan
    )
    answer = (
        "This could be a possible pressure pattern based only on the supplied evidence."
        if conditional
        else "The supplied evidence supports the detector's existing result."
    )
    return GroundedInvestigatorGenerationV1(
        answer=answer,
        why_this_matters=(
            "This helps explain which approved clue influenced the result."
        ),
        used_evidence_ids=[item.evidence_id for item in request.evidence],
        used_concept_ids=[item.concept_id for item in request.concepts],
        used_safe_action_ids=[item.safe_action_id for item in request.safe_actions],
        used_limitation_ids=[item.limitation_id for item in request.limitations],
        conditional_claim_ids=(
            [item.claim_id for item in request.response_plan] if conditional else []
        ),
        uncertainty_statement=(
            "The detector's stated limits still apply." if request.limitations else None
        ),
        suggested_followup_ids=list(request.allowed_followup_ids[:2]),
    )


def successful_result(
    request: GroundedInvestigatorRequestV1,
) -> ProviderCallResultV1:
    return ProviderCallResultV1(
        status=ProviderCallStatusV1.SUCCESS,
        raw_output=valid_generation(request).model_dump_json(),
        returned_model_identifier="offline-fake-v1",
        usage=ProviderUsageV1(
            input_tokens=400,
            output_tokens=120,
            reasoning_tokens=20,
        ),
    )


def harness_for(
    *,
    provider: FakeGroundedInvestigatorProvider | None,
    external_enabled: bool = True,
    budget: Decimal = Decimal("10"),
    maximum_retries: int = 1,
    hard_deadline_seconds: float = 6.0,
    metric_emitter=None,  # type: ignore[no-untyped-def]
    admission: ExternalProviderAdmissionController | None = None,
    circuit: ProviderCircuitBreaker | None = None,
) -> GroundedInvestigatorHarnessV1:
    return GroundedInvestigatorHarnessV1(
        external_enabled=external_enabled,
        provider=provider,
        projector=ProviderPrivacyProjectorV1(catalog=load_catalog()),
        token_guard=ProviderTokenGuard(counter=QuarterCharacterTokenCounter()),
        pricing=ProviderPricing(
            input_per_million_usd=Decimal("2"),
            output_per_million_usd=Decimal("12"),
        ),
        budget_guard=ProviderBudgetGuard(monthly_ceiling_usd=budget),
        admission=admission or ExternalProviderAdmissionController(),
        circuit_breaker=circuit or ProviderCircuitBreaker(),
        safety_id_key=TEST_SAFETY_KEY,
        hard_deadline_seconds=hard_deadline_seconds,
        maximum_retries=maximum_retries,
        metric_emitter=metric_emitter,
    )

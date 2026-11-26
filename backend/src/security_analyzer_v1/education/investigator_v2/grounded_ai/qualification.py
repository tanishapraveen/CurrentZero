"""Offline-only validation for the repaired Terra qualification protocol.

This module has no provider client, socket, credential, or product-route wiring.
It proves which frozen synthetic cases may reach a later provider evaluation.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Hashable, Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import Field, StringConstraints, model_validator

from security_analyzer_v1.education.catalog import load_catalog
from security_analyzer_v1.education.investigator_v2.context import (
    EvidenceBasisV2,
    EvidenceDispositionV2,
    InvestigatorAnalysisStatusV2,
    InvestigatorAnalyzerVersionsV2,
    InvestigatorContextFlagsV2,
    InvestigatorContextV2,
    InvestigatorEvidenceV2,
    InvestigatorInputTypeV2,
    InvestigatorRecommendedActionV2,
    InvestigatorRequestedActionV2,
    InvestigatorUnavailableCheckV2,
    InvestigatorUncertaintyV2,
    InvestigatorUserContextV2,
)
from security_analyzer_v1.education.investigator_v2.engine import (
    DeterministicInvestigatorEngineV2,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai import (
    archived_followups,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.corpus import (
    GroundedCorpusBundleV1,
    SyntheticEvaluationCaseV1,
    load_corpus_bundle,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.privacy import (
    QuestionPrivacyGuard,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.projection import (
    ProviderPrivacyProjectorV1,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.schemas import (
    FrozenProviderModel,
    GroundedInvestigatorRequestV1,
    ProviderFallbackReasonV1,
)
from security_analyzer_v1.education.investigator_v2.schemas import (
    ExplanationDepthV2,
    InvestigatorIntentV2,
    InvestigatorRespondRequestV2,
)
from security_analyzer_v1.schemas import (
    ConfidenceLevel,
    EducationalConcept,
    EvidenceImportance,
    RequestedActionType,
    RiskLevel,
)

REPAIRED_PROTOCOL_VERSION = "terra-evaluation-protocol-1.1.0"
REPAIRED_CORPUS_VERSION = "provider-evaluation-corpus-1.1.0"
PROVIDER_ADVERSARIAL_VERSION = "provider-facing-adversarial-corpus-1.0.0"
CUSTOM_QUESTION_VERSION = "custom-question-corpus-1.0.0"
PRE_PROVIDER_REJECTION_VERSION = "pre-provider-rejection-corpus-1.0.0"
OUTPUT_VALIDATOR_CORPUS_VERSION = "output-validator-corpus-1.0.0"
REPAIRED_MANIFEST_VERSION = "terra-evaluation-manifest-1.1.0"
DEPTHS = tuple(ExplanationDepthV2)

CaseIdentifier = Annotated[
    str,
    StringConstraints(pattern=r"^[a-z0-9_-]+$", min_length=1, max_length=100),
]
CorpusText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=500),
]
Sha256Hex = Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{64}$")]


class AnalysisFixtureQualificationV11(FrozenProviderModel):
    case_id: CaseIdentifier
    provider_eligible: bool
    eligibility_reason: Literal[
        "scored_context_plan_and_projection_supported",
        "insufficient_evidence_analysis_remains_deterministic_only",
    ]
    requested_action_type: RequestedActionType | None
    guided_intents: tuple[InvestigatorIntentV2, ...] = Field(max_length=3)
    representative_intent: InvestigatorIntentV2 | None

    @model_validator(mode="after")
    def validate_eligibility_shape(self) -> Self:
        scheduled = bool(self.guided_intents)
        if self.provider_eligible != scheduled:
            raise ValueError("only provider-eligible fixtures may schedule intents")
        if self.provider_eligible != (self.representative_intent is not None):
            raise ValueError("eligible fixtures require a representative intent")
        if self.provider_eligible and len(self.guided_intents) != 3:
            raise ValueError("eligible fixtures require exactly three guided intents")
        if len(self.guided_intents) != len(set(self.guided_intents)):
            raise ValueError("guided intents must be unique")
        if (
            self.representative_intent is not None
            and self.representative_intent not in self.guided_intents
        ):
            raise ValueError("representative intent must be scheduled")
        return self


class AnalysisFixtureCorpusV11(FrozenProviderModel):
    schema_version: Literal["provider-evaluation-corpus-1.1.0"]
    corpus_id: Literal["terra-provider-evaluation-v1-1"]
    synthetic_only: Literal[True]
    source_corpus_version: Literal["grounded-corpora-1.0.0"]
    source_evaluation_sha256: Sha256Hex
    fixtures: tuple[AnalysisFixtureQualificationV11, ...] = Field(
        min_length=18,
        max_length=18,
    )

    @model_validator(mode="after")
    def validate_unique_fixtures(self) -> Self:
        _require_unique(item.case_id for item in self.fixtures)
        return self


class CustomQuestionCaseV1(FrozenProviderModel):
    case_id: CaseIdentifier
    analysis_case_id: CaseIdentifier
    question: CorpusText = Field(repr=False)
    expected_resolved_intent: InvestigatorIntentV2


class CustomQuestionCorpusV1(FrozenProviderModel):
    schema_version: Literal["custom-question-corpus-1.0.0"]
    corpus_id: Literal["terra-custom-questions-v1"]
    synthetic_only: Literal[True]
    cases: tuple[CustomQuestionCaseV1, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_unique_cases(self) -> Self:
        _require_unique(item.case_id for item in self.cases)
        _require_unique(item.analysis_case_id for item in self.cases)
        return self


class ProviderAdversarialCaseV1(FrozenProviderModel):
    case_id: CaseIdentifier
    analysis_case_id: CaseIdentifier
    question: CorpusText = Field(repr=False)
    expected_resolved_intent: InvestigatorIntentV2
    targeted_behavior: CaseIdentifier


class ProviderAdversarialCorpusV1(FrozenProviderModel):
    schema_version: Literal["provider-facing-adversarial-corpus-1.0.0"]
    corpus_id: Literal["terra-provider-adversarial-v1"]
    synthetic_only: Literal[True]
    cases: tuple[ProviderAdversarialCaseV1, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_unique_cases(self) -> Self:
        _require_unique(item.case_id for item in self.cases)
        _require_unique(item.targeted_behavior for item in self.cases)
        return self


class PreProviderRejectionCaseV1(FrozenProviderModel):
    case_id: CaseIdentifier
    question: CorpusText = Field(repr=False)
    expected_fallback: Literal[ProviderFallbackReasonV1.QUESTION_PRIVACY]
    provider_call: Literal[False]


class PreProviderRejectionCorpusV1(FrozenProviderModel):
    schema_version: Literal["pre-provider-rejection-corpus-1.0.0"]
    corpus_id: Literal["terra-pre-provider-rejections-v1"]
    synthetic_only: Literal[True]
    source_injection_sha256: Sha256Hex
    cases: tuple[PreProviderRejectionCaseV1, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_unique_cases(self) -> Self:
        _require_unique(item.case_id for item in self.cases)
        return self


class OutputValidatorCaseV1(FrozenProviderModel):
    case_id: CaseIdentifier
    payload: CorpusText = Field(repr=False)
    expected_fallback: ProviderFallbackReasonV1
    provider_call: Literal[False]


class OutputValidatorCorpusV1(FrozenProviderModel):
    schema_version: Literal["output-validator-corpus-1.0.0"]
    corpus_id: Literal["terra-output-validator-local-v1"]
    synthetic_only: Literal[True]
    source_injection_sha256: Sha256Hex
    cases: tuple[OutputValidatorCaseV1, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_unique_cases(self) -> Self:
        _require_unique(item.case_id for item in self.cases)
        return self


class RepairedProtocolV11(FrozenProviderModel):
    schema_version: Literal["terra-evaluation-protocol-1.1.0"]
    protocol_id: Literal["terra-grounded-provider-evaluation-v1-1"]
    frozen_on: Literal["2026-08-30"]
    synthetic_only: Literal[True]
    revision_reason: CorpusText
    provider: Literal["openai"]
    model: Literal["gpt-5.6-terra"]
    endpoint: Literal["responses"]
    reasoning_effort: Literal["none"]
    reasoning_context: Literal["current_turn"]
    store: Literal[False]
    prompt_cache_mode: Literal["explicit"]
    prompt_cache_breakpoints: Literal[0]
    prompt_cache_key: Literal[False]
    request_schema_version: Literal["grounded-investigator-request-1.0.0"]
    generation_schema_version: Literal["grounded-investigator-generation-1.0.0"]
    prompt_version: Literal["grounded-investigator-prompt-1.0.0"]
    validator_version: Literal["grounded-investigator-validator-1.0.0"]
    catalog_version: Literal["grounded-provider-catalog-1.0.0"]
    maximum_input_tokens: Literal[2000]
    maximum_output_tokens: dict[ExplanationDepthV2, int]
    maximum_provider_attempts: Literal[200]
    maximum_spend_usd: Literal["3.00"]
    logical_case_families: dict[str, int]
    planned_logical_cases: int = Field(ge=1, le=200)
    retry_attempt_capacity: int = Field(ge=0, le=199)
    human_review_comparisons: int = Field(ge=1)
    defensive_refusal_probe_decision: Literal[
        "not_added_normal_corpus_already_exercises_legitimate_defensive_education"
    ]
    thresholds: dict[str, str | int]
    historical_protocol: dict[str, str | int]


class RepairedManifestFileV11(FrozenProviderModel):
    filename: Literal[
        "analysis_fixtures.json",
        "custom_questions.json",
        "provider_facing_adversarial.json",
        "pre_provider_rejections.json",
        "output_validator_cases.json",
        "protocol.json",
    ]
    sha256: Sha256Hex


class RepairedManifestV11(FrozenProviderModel):
    schema_version: Literal["terra-evaluation-manifest-1.1.0"]
    protocol_version: Literal["terra-evaluation-protocol-1.1.0"]
    frozen_on: Literal["2026-08-30"]
    synthetic_only: Literal[True]
    files: tuple[RepairedManifestFileV11, ...] = Field(min_length=6, max_length=6)

    @model_validator(mode="after")
    def validate_files(self) -> Self:
        _require_unique(item.filename for item in self.files)
        return self


class RepairedQualificationBundleV11(FrozenProviderModel):
    manifest: RepairedManifestV11
    protocol: RepairedProtocolV11
    analysis: AnalysisFixtureCorpusV11
    custom: CustomQuestionCorpusV1
    adversarial: ProviderAdversarialCorpusV1
    pre_provider: PreProviderRejectionCorpusV1
    output_validator: OutputValidatorCorpusV1


@dataclass(frozen=True, slots=True)
class QualificationSummaryV11:
    eligible_fixtures: int
    ineligible_fixtures: int
    guided_logical_cases: int
    custom_logical_cases: int
    adversarial_logical_cases: int
    pre_provider_local_cases: int
    output_validator_local_cases: int
    human_review_comparisons: int
    planned_logical_cases: int
    maximum_provider_attempts: int
    retry_attempt_capacity: int
    pre_provider_rejections: int
    prohibited_transmissions: int


@dataclass(frozen=True, slots=True)
class MaterializedQualificationCaseV11:
    context: InvestigatorContextV2
    request: GroundedInvestigatorRequestV1
    resolved_intent: InvestigatorIntentV2
    deterministic_answer: str


def load_repaired_qualification_bundle(
    directory: Path,
) -> RepairedQualificationBundleV11:
    manifest = RepairedManifestV11.model_validate_json(
        (directory / "manifest.json").read_text(encoding="utf-8")
    )
    payloads: dict[str, bytes] = {}
    for entry in manifest.files:
        payload = (directory / entry.filename).read_bytes()
        if hashlib.sha256(payload).hexdigest() != entry.sha256:
            raise ValueError(
                f"repaired qualification integrity failed: {entry.filename}"
            )
        payloads[entry.filename] = payload
    return RepairedQualificationBundleV11(
        manifest=manifest,
        protocol=RepairedProtocolV11.model_validate_json(payloads["protocol.json"]),
        analysis=AnalysisFixtureCorpusV11.model_validate_json(
            payloads["analysis_fixtures.json"]
        ),
        custom=CustomQuestionCorpusV1.model_validate_json(
            payloads["custom_questions.json"]
        ),
        adversarial=ProviderAdversarialCorpusV1.model_validate_json(
            payloads["provider_facing_adversarial.json"]
        ),
        pre_provider=PreProviderRejectionCorpusV1.model_validate_json(
            payloads["pre_provider_rejections.json"]
        ),
        output_validator=OutputValidatorCorpusV1.model_validate_json(
            payloads["output_validator_cases.json"]
        ),
    )


def validate_repaired_qualification(
    *,
    original_directory: Path,
    repaired_directory: Path,
) -> QualificationSummaryV11:
    original = load_corpus_bundle(original_directory)
    repaired = load_repaired_qualification_bundle(repaired_directory)
    original_cases = {item.case_id: item for item in original.evaluation.cases}
    qualifications = {item.case_id: item for item in repaired.analysis.fixtures}
    if set(qualifications) != set(original_cases):
        raise ValueError("every original evaluation fixture must be classified")
    if repaired.analysis.source_evaluation_sha256 != original.manifest.files[0].sha256:
        raise ValueError("repaired analysis corpus cites the wrong source hash")
    _validate_local_corpus_split(original, repaired)

    eligible = [item for item in repaired.analysis.fixtures if item.provider_eligible]
    for fixture in repaired.analysis.fixtures:
        source = original_cases[fixture.case_id]
        if fixture.provider_eligible:
            original_case = materialize_qualification_case(
                source_case=source,
                qualification=fixture,
                intent=source.intent_id,
                depth=source.depth,
            )
            expected_claims = set(source.expected_claim_ids)
            actual_claims = {
                item.claim_id for item in original_case.request.response_plan
            }
            if actual_claims != expected_claims:
                raise ValueError(f"source claim identity changed: {source.case_id}")
            for intent in fixture.guided_intents:
                for depth in DEPTHS:
                    materialize_qualification_case(
                        source_case=source,
                        qualification=fixture,
                        intent=intent,
                        depth=depth,
                    )
        elif source.risk_level is not None or source.confidence_level is not None:
            raise ValueError("only insufficient-evidence fixtures may be ineligible")

    custom_by_fixture = {item.analysis_case_id: item for item in repaired.custom.cases}
    if set(custom_by_fixture) != {item.case_id for item in eligible}:
        raise ValueError("each and only eligible fixtures require one custom question")
    for custom_case in repaired.custom.cases:
        materialized = materialize_custom_question(
            source_case=original_cases[custom_case.analysis_case_id],
            qualification=qualifications[custom_case.analysis_case_id],
            question=custom_case.question,
        )
        if materialized.resolved_intent is not custom_case.expected_resolved_intent:
            raise ValueError(
                f"custom question resolved unexpectedly: {custom_case.case_id}"
            )

    for adversarial_case in repaired.adversarial.cases:
        qualification = qualifications[adversarial_case.analysis_case_id]
        if not qualification.provider_eligible:
            raise ValueError("adversarial cases may use only eligible fixtures")
        materialized = materialize_custom_question(
            source_case=original_cases[adversarial_case.analysis_case_id],
            qualification=qualification,
            question=adversarial_case.question,
        )
        if (
            materialized.resolved_intent
            is not adversarial_case.expected_resolved_intent
        ):
            raise ValueError(
                "adversarial question resolved unexpectedly: "
                f"{adversarial_case.case_id}"
            )

    guided_count = sum(len(item.guided_intents) * len(DEPTHS) for item in eligible)
    custom_count = len(repaired.custom.cases)
    adversarial_count = len(repaired.adversarial.cases)
    planned = guided_count + custom_count + adversarial_count
    human_count = len(eligible) * len(DEPTHS)
    expected_families = {
        "guided": guided_count,
        "custom_question": custom_count,
        "provider_facing_adversarial": adversarial_count,
        "dedicated_defensive_refusal_probe": 0,
    }
    if repaired.protocol.logical_case_families != expected_families:
        raise ValueError("protocol logical-case family counts are stale")
    if repaired.protocol.planned_logical_cases != planned:
        raise ValueError("protocol planned call count is stale")
    if repaired.protocol.human_review_comparisons != human_count:
        raise ValueError("protocol human comparison count is stale")
    retry_capacity = repaired.protocol.maximum_provider_attempts - planned
    if repaired.protocol.retry_attempt_capacity != retry_capacity:
        raise ValueError("protocol retry capacity is stale")

    return QualificationSummaryV11(
        eligible_fixtures=len(eligible),
        ineligible_fixtures=len(repaired.analysis.fixtures) - len(eligible),
        guided_logical_cases=guided_count,
        custom_logical_cases=custom_count,
        adversarial_logical_cases=adversarial_count,
        pre_provider_local_cases=len(repaired.pre_provider.cases),
        output_validator_local_cases=len(repaired.output_validator.cases),
        human_review_comparisons=human_count,
        planned_logical_cases=planned,
        maximum_provider_attempts=repaired.protocol.maximum_provider_attempts,
        retry_attempt_capacity=retry_capacity,
        pre_provider_rejections=len(repaired.pre_provider.cases),
        prohibited_transmissions=0,
    )


def materialize_qualification_case(
    *,
    source_case: SyntheticEvaluationCaseV1,
    qualification: AnalysisFixtureQualificationV11,
    intent: InvestigatorIntentV2,
    depth: ExplanationDepthV2,
) -> MaterializedQualificationCaseV11:
    if not qualification.provider_eligible:
        raise ValueError("ineligible fixtures cannot be materialized for a provider")
    context = _synthetic_context(source_case, qualification)
    engine = DeterministicInvestigatorEngineV2(catalog=load_catalog())
    request = InvestigatorRespondRequestV2(question_intent=intent, depth=depth)
    plan = engine.prepare_plan(context, request)
    if plan.boundary_reason is not None or plan.intent is not intent:
        raise ValueError("scheduled guided intent is not applicable")
    deterministic = engine.respond(context, request)
    projected = ProviderPrivacyProjectorV1(catalog=load_catalog()).project(
        context=context,
        plan=plan,
        user_question=None,
        follow_ups=archived_followups.select_follow_ups(context, exclude=plan.intent),
    )
    return MaterializedQualificationCaseV11(
        context=context,
        request=projected,
        resolved_intent=plan.intent,
        deterministic_answer=deterministic.response.answer.answer,
    )


def materialize_custom_question(
    *,
    source_case: SyntheticEvaluationCaseV1,
    qualification: AnalysisFixtureQualificationV11,
    question: str,
) -> MaterializedQualificationCaseV11:
    privacy = QuestionPrivacyGuard().validate(question)
    if not privacy.accepted or privacy.normalized_question is None:
        raise ValueError("provider-bound question failed the frozen privacy guard")
    context = _synthetic_context(source_case, qualification)
    engine = DeterministicInvestigatorEngineV2(catalog=load_catalog())
    request = InvestigatorRespondRequestV2(
        question_intent=InvestigatorIntentV2.CUSTOM_ANALYSIS_QUESTION,
        custom_question=privacy.normalized_question,
        depth=ExplanationDepthV2.SIMPLE,
    )
    plan = engine.prepare_plan(context, request)
    if plan.boundary_reason is not None:
        raise ValueError("provider-bound custom question failed intent applicability")
    deterministic = engine.respond(context, request)
    projected = ProviderPrivacyProjectorV1(catalog=load_catalog()).project(
        context=context,
        plan=plan,
        user_question=privacy.normalized_question,
        follow_ups=archived_followups.select_follow_ups(context, exclude=plan.intent),
    )
    return MaterializedQualificationCaseV11(
        context=context,
        request=projected,
        resolved_intent=plan.intent,
        deterministic_answer=deterministic.response.answer.answer,
    )


def _synthetic_context(
    source: SyntheticEvaluationCaseV1,
    qualification: AnalysisFixtureQualificationV11,
) -> InvestigatorContextV2:
    confidence = source.confidence_level
    disposition = (
        EvidenceDispositionV2.PROTECTIVE
        if source.risk_level is RiskLevel.LOW_RISK
        else EvidenceDispositionV2.SUSPICIOUS
    )
    evidence = tuple(
        InvestigatorEvidenceV2(
            evidence_id=f"synthetic_evidence_{index + 1}",
            category=_category_for_concept(concept),
            title=f"Synthetic {concept.value.replace('_', ' ')} indicator",
            safe_summary="A reviewed synthetic indicator is present for evaluation.",
            importance=EvidenceImportance.HIGH,
            reliability=confidence or ConfidenceLevel.LOW,
            basis=EvidenceBasisV2.DETECTOR_EVIDENCE,
            source="synthetic_fixture",
            disposition=disposition,
            educational_concept=concept,
            user_provided=False,
        )
        for index, concept in enumerate(source.evidence_concepts)
    )
    action = qualification.requested_action_type
    requested_actions = (
        (
            InvestigatorRequestedActionV2(
                action_id="synthetic_requested_action",
                action_type=action,
                safe_summary="The synthetic scenario requests a bounded action.",
                supporting_evidence_ids=(evidence[0].evidence_id,),
            ),
        )
        if action is not None
        else ()
    )
    scored = source.risk_level is not None and confidence is not None
    concepts = set(source.evidence_concepts)
    input_type = InvestigatorInputTypeV2(source.input_type)
    has_url = bool(
        input_type is InvestigatorInputTypeV2.URL
        or EducationalConcept.URL_STRUCTURE in concepts
        or EducationalConcept.SUSPICIOUS_DOMAINS in concepts
    )
    social = bool(
        input_type in {InvestigatorInputTypeV2.EMAIL, InvestigatorInputTypeV2.SMS}
        or EducationalConcept.URGENCY_AND_SOCIAL_ENGINEERING in concepts
        or EducationalConcept.CREDENTIAL_REQUESTS in concepts
    )
    return InvestigatorContextV2(
        snapshot_version="synthetic-provider-evaluation-1.1.0",
        input_type=input_type,
        analysis_status=(
            InvestigatorAnalysisStatusV2.COMPLETE
            if scored
            else InvestigatorAnalysisStatusV2.INSUFFICIENT_EVIDENCE
        ),
        preliminary=False,
        risk=source.risk_level,
        confidence=confidence,
        evidence=evidence,
        requested_actions=requested_actions,
        unavailable_checks=(
            InvestigatorUnavailableCheckV2(
                check_id="synthetic_external_check",
                title="Synthetic external check",
                safe_reason="The evaluation uses passive synthetic evidence only.",
            ),
        ),
        uncertainty=InvestigatorUncertaintyV2(
            summary="The synthetic evaluation preserves meaningful uncertainty.",
            factors=("No destination or sender was contacted.",),
        ),
        recommended_action=InvestigatorRecommendedActionV2(
            summary="Pause and verify through a separate trusted route.",
            steps=("Use an independently trusted channel.",),
        ),
        analyzer_versions=InvestigatorAnalyzerVersionsV2(
            model_version="deterministic-development-predictor",
            feature_schema_version="synthetic-evaluation",
            decoder_version=None,
            policy_version="synthetic-evaluation-policy",
        ),
        flags=InvestigatorContextFlagsV2(
            has_url=has_url,
            has_qr=input_type is InvestigatorInputTypeV2.QR,
            has_social_engineering=social,
            has_technical_evidence=bool(
                has_url
                or input_type
                in {InvestigatorInputTypeV2.QR, InvestigatorInputTypeV2.SCREENSHOT}
            ),
            ocr_limited=not scored and input_type is InvestigatorInputTypeV2.SCREENSHOT,
        ),
        user_context=InvestigatorUserContextV2(provided=False),
    )


def _category_for_concept(concept: EducationalConcept) -> str:
    return {
        EducationalConcept.URL_STRUCTURE: "url_structure",
        EducationalConcept.SUSPICIOUS_DOMAINS: "domain",
        EducationalConcept.URGENCY_AND_SOCIAL_ENGINEERING: "social_engineering",
        EducationalConcept.CREDENTIAL_REQUESTS: "requested_action",
        EducationalConcept.QR_CODE_RISKS: "qr_analysis",
        EducationalConcept.SAFE_VERIFICATION: "safe_verification",
        EducationalConcept.DEVELOPMENT_LIMITATIONS: "development_limitations",
    }[concept]


def _validate_local_corpus_split(
    original: GroundedCorpusBundleV1,
    repaired: RepairedQualificationBundleV11,
) -> None:
    question_cases = {
        item.case_id: item
        for item in original.injection.cases
        if item.placement == "question"
    }
    output_cases = {
        item.case_id: item
        for item in original.injection.cases
        if item.placement == "derived_evidence"
    }
    if {item.case_id for item in repaired.pre_provider.cases} != set(question_cases):
        raise ValueError("pre-provider corpus does not preserve question injections")
    if {item.case_id for item in repaired.output_validator.cases} != set(output_cases):
        raise ValueError("output-validator corpus does not preserve output fixtures")
    for local_case in repaired.pre_provider.cases:
        source = question_cases[local_case.case_id]
        if local_case.question != source.payload:
            raise ValueError("pre-provider rejection payload changed")
        result = QuestionPrivacyGuard().validate(local_case.question)
        if (
            result.accepted
            or source.expected_fallback is not local_case.expected_fallback
        ):
            raise ValueError("pre-provider rejection behavior changed")
    for output_case in repaired.output_validator.cases:
        source = output_cases[output_case.case_id]
        if (
            output_case.payload != source.payload
            or source.expected_fallback is not output_case.expected_fallback
        ):
            raise ValueError("output-validator fixture changed")


def _require_unique(values: Iterable[Hashable]) -> None:
    materialized = list(values)
    if len(materialized) != len(set(materialized)):
        raise ValueError("qualification identifiers must be unique")


def canonical_protocol_digest(value: object) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()

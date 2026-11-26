"""Deterministic V2 composition over one immutable trusted detector snapshot."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Literal

from security_analyzer_v1.analysis.screenshot.schemas import ScreenshotAnalysisStatus
from security_analyzer_v1.analysis.screenshot.snapshot import (
    TrustedScreenshotEvidence,
    TrustedScreenshotSnapshot,
)
from security_analyzer_v1.education.catalog import EducationCatalog
from security_analyzer_v1.education.investigator import (
    DETECTOR_RECOMMENDED_ACTION_ID,
    DeterministicInvestigator,
    InvestigatorCatalogMismatchError,
)
from security_analyzer_v1.education.references import (
    TrustedAnalysisSnapshot,
    TrustedEvidence,
    TrustedRequestedAction,
)
from security_analyzer_v1.education.schemas import (
    AnalysisVersionMetadata,
    FallbackReason,
    GroundingStatus,
    InvestigatorProviderMode,
    PrimaryExplanation,
    ReusableLesson,
    StrategyInsight,
    TeachingFinding,
)
from security_analyzer_v1.experience.catalog import (
    ACTION_PSYCHOLOGY,
    EXPERIENCE_CONTENT,
    LOW_RISK_PATTERN_CONTENT,
    URL_ACTION_COMBINATION_PSYCHOLOGY,
    URL_DECEPTION_PSYCHOLOGY,
    ExperienceConceptContent,
)
from security_analyzer_v1.experience.governance import (
    ResultExperienceGroundingError,
    ResultExperienceUnsupportedStateError,
    validate_content_safety,
    validate_grounding,
    validate_no_obvious_duplication,
)
from security_analyzer_v1.experience.safer_examples import SCENARIO_EXAMPLES
from security_analyzer_v1.experience.schemas import (
    AnatomyAvailability,
    AnatomyBasis,
    AnatomyCategory,
    AttackAnatomy,
    AttackAnatomyItem,
    ImmediateSafeAction,
    NextStep,
    ResultExperienceResponse,
    SaferExample,
    StrategySection,
)
from security_analyzer_v1.schemas import (
    AnalysisStatus,
    ConfidenceLevel,
    EducationalConcept,
    EvidenceImportance,
    InputType,
    RequestedActionType,
    RiskLevel,
)

_IMPORTANCE_ORDER = {
    EvidenceImportance.CRITICAL: 5,
    EvidenceImportance.HIGH: 4,
    EvidenceImportance.MEDIUM: 3,
    EvidenceImportance.LOW: 2,
    EvidenceImportance.INFORMATIONAL: 1,
}
_RELIABILITY_ORDER = {
    ConfidenceLevel.HIGH: 3,
    ConfidenceLevel.MODERATE: 2,
    ConfidenceLevel.LOW: 1,
}
_HOOK_EVIDENCE_IDS = frozenset({"message_impersonation", "message_unexpected_benefit"})
_PRESSURE_EVIDENCE_IDS = frozenset(
    {
        "message_urgency",
        "message_threat",
        "message_secrecy_or_bypass",
        "screenshot_urgency",
        "screenshot_threat",
        "screenshot_secrecy_or_bypass",
    }
)
_HOOK_EVIDENCE_IDS = _HOOK_EVIDENCE_IDS | frozenset(
    {"screenshot_impersonation", "screenshot_unexpected_benefit"}
)
_MANIPULATION_EVIDENCE_IDS = _HOOK_EVIDENCE_IDS | _PRESSURE_EVIDENCE_IDS
_LOW_RISK_URL_PATTERN_PRIORITY = (
    "registered_domain_identified",
    "https_transport",
    "brand_domain_alignment",
)
_LOW_RISK_MESSAGE_PATTERN_PRIORITY = (
    "message_no_sensitive_action_detected",
    "message_no_manipulation_detected",
    "message_low_risk_urls",
)

_ACTION_PRIORITY = {
    RequestedActionType.PROVIDE_CREDENTIALS: 1,
    RequestedActionType.PROVIDE_VERIFICATION_CODE: 2,
    RequestedActionType.MAKE_PAYMENT: 3,
    RequestedActionType.PROVIDE_PERSONAL_INFORMATION: 4,
    RequestedActionType.DISABLE_SECURITY: 5,
    RequestedActionType.DOWNLOAD_OR_OPEN: 6,
    RequestedActionType.CONTACT_ALTERNATE: 7,
    RequestedActionType.VERIFY_ACCOUNT: 8,
    RequestedActionType.OPEN_LINK: 9,
}
_URL_DECEPTION_EVIDENCE_PRIORITY = (
    "url_userinfo_deception",
    "brand_lookalike_domain",
    "brand_domain_mismatch",
)


class ResultExperienceService:
    """Build a privacy-safe educational projection without recalculating detection."""

    def __init__(
        self,
        *,
        catalog: EducationCatalog,
        investigator: DeterministicInvestigator,
    ) -> None:
        self._catalog = catalog
        self._investigator = investigator

    def compose(
        self, snapshot: TrustedAnalysisSnapshot | TrustedScreenshotSnapshot
    ) -> ResultExperienceResponse:
        supported_status = snapshot.status in {
            AnalysisStatus.COMPLETE,
            AnalysisStatus.PARTIAL,
            ScreenshotAnalysisStatus.COMPLETE,
            ScreenshotAnalysisStatus.PARTIAL,
        }
        if not supported_status:
            raise ResultExperienceUnsupportedStateError(snapshot.status.value)
        catalog_version: Literal["education-catalog-1.2.0"]
        if isinstance(snapshot, TrustedScreenshotSnapshot):
            catalog_version = "education-catalog-1.2.0"
        else:
            try:
                baseline = self._investigator.investigate(snapshot)
            except InvestigatorCatalogMismatchError as error:
                raise ResultExperienceGroundingError(
                    "trusted evidence did not match the reviewed catalog"
                ) from error
            catalog_version = baseline.catalog_version

        suspicious = self._ranked(snapshot.suspicious_evidence)
        selected = suspicious[:3] or self._fallback_evidence(snapshot)
        response = ResultExperienceResponse(
            input_type=snapshot.input_type,
            provider_mode=InvestigatorProviderMode.DETERMINISTIC,
            grounding_status=GroundingStatus.NOT_REQUIRED,
            fallback_used=False,
            fallback_reason=FallbackReason.PROVIDER_DISABLED,
            risk=snapshot.risk,
            confidence=snapshot.confidence,
            primary_explanation=self._primary(snapshot, suspicious, selected),
            immediate_safe_action=ImmediateSafeAction(
                action_id="immediate_safe_action",
                summary=snapshot.recommended_action.summary,
                source_action_id=DETECTOR_RECOMMENDED_ACTION_ID,
            ),
            teaching_cards=self._teaching_cards(suspicious),
            next_steps=self._next_steps(snapshot),
            attack_anatomy=self._attack_anatomy(snapshot),
            strategy=self._strategy(snapshot, suspicious),
            reusable_lessons=self._lessons(selected),
            safer_example=self._safer_example(suspicious or selected),
            recommended_action_id=DETECTOR_RECOMMENDED_ACTION_ID,
            recommended_action=snapshot.recommended_action,
            analysis_versions=AnalysisVersionMetadata(
                model_version=snapshot.model_version,
                feature_schema_version=snapshot.feature_schema_version,
                decoder_version=snapshot.decoder_version,
                policy_version=snapshot.policy_version,
            ),
            catalog_version=catalog_version,
        )
        validate_grounding(response, snapshot)
        validate_content_safety(response)
        validate_no_obvious_duplication(response)
        return response

    def _ranked(
        self,
        evidence: Iterable[TrustedEvidence | TrustedScreenshotEvidence],
    ) -> list[TrustedEvidence | TrustedScreenshotEvidence]:
        eligible = [item for item in evidence if not item.user_provided]
        return sorted(
            eligible,
            key=lambda item: (
                -_IMPORTANCE_ORDER[item.importance],
                -_RELIABILITY_ORDER[item.reliability],
                self._catalog.concept(item.educational_concept).priority,
                item.evidence_id,
            ),
        )

    def _fallback_evidence(
        self,
        snapshot: TrustedAnalysisSnapshot | TrustedScreenshotSnapshot,
    ) -> list[TrustedEvidence | TrustedScreenshotEvidence]:
        informational = self._ranked(snapshot.informational_evidence)
        if informational:
            return informational[:1]
        return self._ranked(snapshot.protective_evidence)[:1]

    def _primary(
        self,
        snapshot: TrustedAnalysisSnapshot | TrustedScreenshotSnapshot,
        suspicious: list[TrustedEvidence | TrustedScreenshotEvidence],
        selected: list[TrustedEvidence | TrustedScreenshotEvidence],
    ) -> PrimaryExplanation:
        uncertainty_ids = [item.check_id for item in snapshot.unavailable_checks[:2]]
        if not suspicious:
            return PrimaryExplanation(
                claim_id="primary_limited_findings",
                title="Few concerning signs were found",
                explanation=(
                    "The checks that ran found fewer concerning signs. This does not "
                    "verify the source or prove the content is safe."
                ),
                evidence_ids=[item.evidence_id for item in selected[:1]],
                uncertainty_ids=uncertainty_ids,
            )
        evidence = suspicious[0]
        content = EXPERIENCE_CONTENT[evidence.educational_concept]
        return PrimaryExplanation(
            claim_id="primary_finding",
            title=content.primary_title,
            explanation=content.investigator_summary,
            evidence_ids=[evidence.evidence_id],
            uncertainty_ids=uncertainty_ids,
        )

    def _teaching_cards(
        self,
        evidence_items: list[TrustedEvidence | TrustedScreenshotEvidence],
    ) -> list[TeachingFinding]:
        evidence_by_concept: dict[
            EducationalConcept,
            list[TrustedEvidence | TrustedScreenshotEvidence],
        ] = {}
        for evidence in evidence_items:
            evidence_by_concept.setdefault(evidence.educational_concept, []).append(
                evidence
            )

        cards: list[TeachingFinding] = []
        for educational_concept, evidence_group in evidence_by_concept.items():
            concept = self._catalog.concept(educational_concept)
            content = EXPERIENCE_CONTENT[educational_concept]
            cards.append(
                TeachingFinding(
                    finding_id=f"teaching_finding_{len(cards) + 1}",
                    title=concept.title,
                    observed=content.observed_summary,
                    why_it_matters=concept.why_it_matters,
                    pattern=concept.pattern,
                    safer_action=concept.safe_action,
                    remember=concept.remember,
                    evidence_ids=[item.evidence_id for item in evidence_group],
                    educational_concept=educational_concept,
                )
            )
        return cards[:3]

    @staticmethod
    def _next_steps(
        snapshot: TrustedAnalysisSnapshot | TrustedScreenshotSnapshot,
    ) -> list[NextStep]:
        return [
            NextStep(
                step_id=f"next_step_{index + 1}",
                text=step,
                source_action_id=DETECTOR_RECOMMENDED_ACTION_ID,
                source_step_index=index,
            )
            for index, step in enumerate(snapshot.recommended_action.steps[:4])
        ]

    def _attack_anatomy(
        self, snapshot: TrustedAnalysisSnapshot | TrustedScreenshotSnapshot
    ) -> AttackAnatomy:
        suspicious = {
            item.evidence_id: item
            for item in snapshot.suspicious_evidence
            if not item.user_provided
        }
        items: list[AttackAnatomyItem] = []
        hook = [
            suspicious[item] for item in sorted(_HOOK_EVIDENCE_IDS & suspicious.keys())
        ]
        if hook:
            items.append(
                self._anatomy_item(
                    category=AnatomyCategory.HOOK,
                    title="Hook",
                    summary=(
                        "The message used an authority claim or unexpected benefit "
                        "to attract attention."
                    ),
                    evidence=hook,
                )
            )
        pressure = [
            suspicious[item]
            for item in sorted(_PRESSURE_EVIDENCE_IDS & suspicious.keys())
        ]
        if pressure:
            items.append(
                self._anatomy_item(
                    category=AnatomyCategory.PRESSURE,
                    title="Pressure",
                    summary=(
                        "The wording encouraged action before there was time for an "
                        "independent check."
                    ),
                    evidence=pressure,
                )
            )

        actions = self._grounded_actions(snapshot.requested_actions, suspicious)
        if actions:
            focus_action = min(
                actions, key=lambda item: _ACTION_PRIORITY[item.action_type]
            )
            psychology = ACTION_PSYCHOLOGY[focus_action.action_type]
            focus_evidence = [
                suspicious[evidence_id]
                for evidence_id in focus_action.supporting_evidence_ids
                if evidence_id in suspicious
            ]
            items.append(
                self._anatomy_item(
                    category=AnatomyCategory.REQUESTED_ACTION,
                    title="Opening Move",
                    summary=psychology.opening_move,
                    evidence=focus_evidence,
                    basis=AnatomyBasis.INFERRED,
                    source_action_id=focus_action.action_id,
                )
            )
            items.append(
                self._anatomy_item(
                    category=AnatomyCategory.LIKELY_GOAL,
                    title="Possible Goal",
                    summary=psychology.possible_goal,
                    evidence=focus_evidence,
                    basis=AnatomyBasis.INFERRED,
                    source_action_id=focus_action.action_id,
                )
            )
            items.append(
                self._anatomy_item(
                    category=AnatomyCategory.POTENTIAL_OUTCOME,
                    title="If It Worked",
                    summary=psychology.potential_outcome,
                    evidence=focus_evidence,
                    basis=AnatomyBasis.INFERRED,
                    source_action_id=focus_action.action_id,
                )
            )

        if not actions:
            items.extend(self._url_deception_anatomy(snapshot, suspicious))

        if items:
            return AttackAnatomy(
                status=AnatomyAvailability.AVAILABLE,
                items=items,
            )
        return AttackAnatomy(
            status=AnatomyAvailability.EMPTY,
            items=[],
            empty_reason=(
                "The available evidence does not support a reliable interaction "
                "pattern, so no Attack Anatomy was created."
            ),
        )

    @staticmethod
    def _grounded_actions(
        requested_actions: tuple[TrustedRequestedAction, ...],
        suspicious: dict[str, TrustedEvidence | TrustedScreenshotEvidence],
    ) -> list[TrustedRequestedAction]:
        actions = [
            action
            for action in requested_actions
            if action.supporting_evidence_ids
            and set(action.supporting_evidence_ids).issubset(suspicious)
        ]
        return sorted(
            actions,
            key=lambda item: (_ACTION_PRIORITY[item.action_type], item.action_id),
        )

    def _url_deception_anatomy(
        self,
        snapshot: TrustedAnalysisSnapshot | TrustedScreenshotSnapshot,
        suspicious: dict[str, TrustedEvidence | TrustedScreenshotEvidence],
    ) -> list[AttackAnatomyItem]:
        if snapshot.input_type not in {
            InputType.URL,
            InputType.QR,
        } or snapshot.risk not in {
            RiskLevel.CAUTION,
            RiskLevel.HIGH_RISK,
        }:
            return []
        evidence_id = next(
            (
                candidate
                for candidate in _URL_DECEPTION_EVIDENCE_PRIORITY
                if candidate in suspicious
            ),
            None,
        )
        if evidence_id is not None:
            evidence = [suspicious[evidence_id]]
            psychology = URL_DECEPTION_PSYCHOLOGY[evidence_id]
        else:
            # Wording alone is not an attack. Combine it with a distinct,
            # detected structural clue, without consulting or retaining raw URLs.
            if "suspicious_url_tokens" not in suspicious:
                return []
            evidence_id = next(
                (
                    candidate
                    for candidate in URL_ACTION_COMBINATION_PSYCHOLOGY
                    if candidate in suspicious
                ),
                None,
            )
            if evidence_id is None:
                return []
            evidence = [
                suspicious[evidence_id],
                suspicious["suspicious_url_tokens"],
            ]
            psychology = URL_ACTION_COMBINATION_PSYCHOLOGY[evidence_id]
        outcome = psychology.potential_outcome
        outcome_evidence = list(evidence)
        if (
            "unencrypted_http_scheme" in suspicious
            and evidence_id != "unencrypted_http_scheme"
        ):
            outcome += (
                " The HTTP connection also leaves information sent over it "
                "unprotected from someone who can intercept it."
            )
            outcome_evidence.append(suspicious["unencrypted_http_scheme"])
        return [
            self._anatomy_item(
                category=AnatomyCategory.HOOK,
                title="Opening Move",
                summary=psychology.opening_move,
                evidence=evidence,
                basis=AnatomyBasis.INFERRED,
            ),
            self._anatomy_item(
                category=AnatomyCategory.LIKELY_GOAL,
                title="Possible Goal",
                summary=psychology.possible_goal,
                evidence=evidence,
                basis=AnatomyBasis.INFERRED,
            ),
            self._anatomy_item(
                category=AnatomyCategory.POTENTIAL_OUTCOME,
                title="If It Worked",
                summary=outcome,
                evidence=outcome_evidence,
                basis=AnatomyBasis.INFERRED,
            ),
        ]

    @staticmethod
    def _anatomy_item(
        *,
        category: AnatomyCategory,
        title: str,
        summary: str,
        evidence: list[TrustedEvidence | TrustedScreenshotEvidence],
        basis: AnatomyBasis = AnatomyBasis.OBSERVED,
        source_action_id: str | None = None,
    ) -> AttackAnatomyItem:
        return AttackAnatomyItem(
            item_id=f"anatomy_{category.value}",
            category=category,
            title=title,
            summary=summary,
            basis=basis,
            evidence_ids=[item.evidence_id for item in evidence],
            educational_concepts=list(
                dict.fromkeys(item.educational_concept for item in evidence)
            ),
            source_action_id=source_action_id,
        )

    def _strategy(
        self,
        snapshot: TrustedAnalysisSnapshot | TrustedScreenshotSnapshot,
        suspicious: list[TrustedEvidence | TrustedScreenshotEvidence],
    ) -> StrategySection | None:
        if snapshot.risk is RiskLevel.LOW_RISK:
            low_risk_strategy = self._low_risk_strategy(snapshot)
            if low_risk_strategy is not None:
                return low_risk_strategy
        if snapshot.input_type not in {InputType.EMAIL, InputType.SMS, "screenshot"}:
            return None
        eligible = [
            item
            for item in suspicious
            if EXPERIENCE_CONTENT[item.educational_concept].strategy_summary is not None
        ]
        insights: list[StrategyInsight] = []
        seen: set[EducationalConcept] = set()
        for evidence in eligible:
            if evidence.educational_concept in seen:
                continue
            seen.add(evidence.educational_concept)
            content = EXPERIENCE_CONTENT[evidence.educational_concept]
            if content.strategy_summary is None:  # pragma: no cover - filter invariant
                continue
            insights.append(
                StrategyInsight(
                    insight_id=f"strategy_{len(insights) + 1}",
                    title=self._catalog.concept(evidence.educational_concept).title,
                    explanation=content.strategy_summary,
                    evidence_ids=[evidence.evidence_id],
                    educational_concept=evidence.educational_concept,
                )
            )
        if not insights:
            return None
        evidence_ids = {item.evidence_id for item in suspicious}
        strong_manipulation = bool(evidence_ids & _MANIPULATION_EVIDENCE_IDS)
        if (
            snapshot.risk is RiskLevel.HIGH_RISK
            and strong_manipulation
            and snapshot.requested_actions
        ):
            title = "Inside the Scammer's Strategy"
        elif snapshot.risk in {RiskLevel.CAUTION, RiskLevel.LOW_RISK}:
            title = "Pattern to Notice"
        else:
            title = "Why This May Deserve a Check"
        return StrategySection(title=title, insights=insights[:4])

    def _low_risk_strategy(
        self,
        snapshot: TrustedAnalysisSnapshot | TrustedScreenshotSnapshot,
    ) -> StrategySection | None:
        protective = {
            item.evidence_id: item
            for item in self._ranked(snapshot.protective_evidence)
        }
        selected: list[TrustedEvidence | TrustedScreenshotEvidence] = []
        content_key: str | None = None
        if snapshot.input_type in {InputType.URL, InputType.QR}:
            for evidence_id in _LOW_RISK_URL_PATTERN_PRIORITY:
                if evidence_id in protective:
                    selected = [protective[evidence_id]]
                    content_key = evidence_id
                    break
        elif snapshot.input_type in {InputType.EMAIL, InputType.SMS}:
            no_sensitive = protective.get("message_no_sensitive_action_detected")
            no_manipulation = protective.get("message_no_manipulation_detected")
            if no_sensitive is not None and no_manipulation is not None:
                selected = [no_sensitive, no_manipulation]
                content_key = "message_no_sensitive_and_no_manipulation"
            else:
                for evidence_id in _LOW_RISK_MESSAGE_PATTERN_PRIORITY:
                    if evidence_id in protective:
                        selected = [protective[evidence_id]]
                        content_key = evidence_id
                        break
        if content_key is None or not selected:
            return None
        content = LOW_RISK_PATTERN_CONTENT[content_key]
        return StrategySection(
            title="Pattern to Notice",
            insights=[
                StrategyInsight(
                    insight_id="strategy_low_risk_1",
                    title=content.title,
                    explanation=content.explanation,
                    evidence_ids=[item.evidence_id for item in selected],
                    educational_concept=selected[0].educational_concept,
                )
            ],
        )

    def _lessons(
        self, selected: list[TrustedEvidence | TrustedScreenshotEvidence]
    ) -> list[ReusableLesson]:
        lessons: list[ReusableLesson] = []
        seen: set[EducationalConcept] = set()
        for evidence in selected:
            if evidence.educational_concept in seen:
                continue
            seen.add(evidence.educational_concept)
            content = EXPERIENCE_CONTENT[evidence.educational_concept]
            lessons.append(
                ReusableLesson(
                    lesson_id=f"lesson_{len(lessons) + 1}",
                    title=content.lesson_title,
                    takeaway=content.lesson_takeaway,
                    evidence_ids=[evidence.evidence_id],
                    educational_concept=evidence.educational_concept,
                )
            )
        return lessons[:3]

    @staticmethod
    def _safer_example(
        selected: list[TrustedEvidence | TrustedScreenshotEvidence],
    ) -> SaferExample | None:
        for evidence_ids, scenario_id, scenario_template in SCENARIO_EXAMPLES:
            for item in selected:
                key = item.evidence_id
                if key.startswith("screenshot_"):
                    key = key.replace("screenshot_", "message_", 1)
                if key in evidence_ids:
                    return SaferExample(
                        example_id=f"safer_example_{scenario_id}",
                        concept_id=item.educational_concept,
                        title=scenario_template.title,
                        example_text=scenario_template.example_text,
                        differences=list(scenario_template.differences),
                        evidence_ids=[item.evidence_id],
                    )
        evidence = next(
            (
                item
                for item in selected
                if EXPERIENCE_CONTENT[item.educational_concept].safer_example
                is not None
            ),
            None,
        )
        if evidence is None:
            return None
        content: ExperienceConceptContent = EXPERIENCE_CONTENT[
            evidence.educational_concept
        ]
        template = content.safer_example
        if template is None:  # pragma: no cover - selection invariant
            return None
        return SaferExample(
            example_id=f"safer_example_{evidence.educational_concept.value}",
            concept_id=evidence.educational_concept,
            title=template.title,
            example_text=template.example_text,
            differences=list(template.differences),
            evidence_ids=[evidence.evidence_id],
        )

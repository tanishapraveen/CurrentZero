"""Deterministic, evidence-grounded educational report generation."""

from __future__ import annotations

from typing import Literal, Protocol, cast, overload

from security_analyzer_v1.analysis.screenshot.schemas import ScreenshotEvidenceCategory
from security_analyzer_v1.analysis.screenshot.snapshot import (
    TrustedScreenshotEvidence,
    TrustedScreenshotSnapshot,
)
from security_analyzer_v1.education.catalog import ConceptDefinition, EducationCatalog
from security_analyzer_v1.education.references import (
    TrustedAnalysisSnapshot,
    TrustedEvidence,
)
from security_analyzer_v1.education.schemas import (
    AnalysisVersionMetadata,
    FallbackReason,
    GroundingStatus,
    InvestigatorExplanation,
    InvestigatorProviderMode,
    InvestigatorResponse,
    InvestigatorSectionKind,
    PrimaryExplanation,
    ReusableLesson,
    StrategyInsight,
    TeachingFinding,
)
from security_analyzer_v1.education.v2_schemas import ScreenshotInvestigatorResponse
from security_analyzer_v1.schemas import (
    ConfidenceLevel,
    EvidenceCategory,
    EvidenceImportance,
    InputType,
    RiskLevel,
)

EducationSnapshot = TrustedAnalysisSnapshot | TrustedScreenshotSnapshot
EducationEvidence = TrustedEvidence | TrustedScreenshotEvidence
InvestigatorResult = InvestigatorResponse | ScreenshotInvestigatorResponse

DETERMINISTIC_INVESTIGATOR_VERSION = "deterministic-investigator-1.2.0"
DETECTOR_RECOMMENDED_ACTION_ID = "detector_recommended_action"

_IMPORTANCE_ORDER = {
    EvidenceImportance.CRITICAL: 5,
    EvidenceImportance.HIGH: 4,
    EvidenceImportance.MEDIUM: 3,
    EvidenceImportance.LOW: 2,
    EvidenceImportance.INFORMATIONAL: 1,
}

_PERSONAL_INFORMATION_TEACHING: dict[str, tuple[str, str, str, str]] = {
    "message_address_request": (
        "An address is personal information. A real requester should have a clear "
        "reason for needing it that you can confirm.",
        "Some scams start with a small request to see whether you will respond. "
        "They may ask for more later.",
        "Contact the person or organization using a number, app, or website you "
        "already trust.",
        "Pause before sharing personal information, even when the link shows fewer "
        "warning signs.",
    ),
    "message_phone_request": (
        "A phone number is personal contact information and can be used to continue "
        "an unwanted or deceptive conversation on another channel.",
        "A small request can test whether you will respond. It may lead to a later "
        "request for more personal information.",
        "Contact the person or organization using a number, app, or website you "
        "already trust.",
        "Pause before sharing contact details, even when a linked website shows "
        "fewer warning signs.",
    ),
    "message_contact_information_request": (
        "Contact details are personal information. A real requester should have a "
        "clear reason for needing them that you can confirm.",
        "A small request can test whether you will respond or move the conversation "
        "somewhere else.",
        "Contact the person or organization using a number, app, or website you "
        "already trust.",
        "A request for contact details deserves a pause even when other wording "
        "appears reassuring.",
    ),
    "message_personal_information_request": (
        "Personal details can help someone pretend to be you or commit fraud. A real "
        "requester should have a reason you can confirm.",
        "Some scams start with one personal detail. They ask for more after you "
        "respond.",
        "Contact the requester using a number, app, or website you already trust.",
        "Pause before answering an unexpected request for personal information.",
    ),
}


class Investigator(Protocol):
    def investigate(self, snapshot: TrustedAnalysisSnapshot) -> InvestigatorResponse:
        """Explain a trusted detector snapshot without changing it."""


class InvestigatorCatalogMismatchError(RuntimeError):
    """Trusted evidence does not map to an eligible catalog definition."""


class DeterministicInvestigator:
    """Build a calm guided report using only detector and catalog data."""

    def __init__(self, *, catalog: EducationCatalog) -> None:
        self._catalog = catalog

    @overload
    def investigate(
        self, snapshot: TrustedAnalysisSnapshot
    ) -> InvestigatorResponse: ...

    @overload
    def investigate(
        self, snapshot: TrustedScreenshotSnapshot
    ) -> ScreenshotInvestigatorResponse: ...

    def investigate(self, snapshot: EducationSnapshot) -> InvestigatorResult:
        selected_evidence = self._selected_evidence(snapshot)
        explanations = [
            self._risk_explanation(snapshot),
            self._confidence_explanation(snapshot),
            *self._evidence_explanations(snapshot),
            self._uncertainty_explanation(snapshot),
            self._unavailable_checks_explanation(snapshot),
        ]
        if snapshot.user_context_provided:
            explanations.append(self._context_explanation())
        explanations.append(self._action_explanation())
        common: dict[str, object] = {
            "analysis_id": snapshot.analysis_id,
            "provider_mode": InvestigatorProviderMode.DETERMINISTIC,
            "grounding_status": GroundingStatus.NOT_REQUIRED,
            "fallback_used": False,
            "fallback_reason": FallbackReason.PROVIDER_DISABLED,
            "risk": snapshot.risk,
            "confidence": snapshot.confidence,
            "primary_explanation": self._primary_explanation(snapshot),
            "teaching_findings": self._teaching_findings(selected_evidence),
            "strategy_insights": self._strategy_insights(selected_evidence),
            "reusable_lessons": self._reusable_lessons(selected_evidence),
            "explanations": explanations,
            "recommended_action_id": DETECTOR_RECOMMENDED_ACTION_ID,
            "recommended_action": snapshot.recommended_action,
            "analysis_versions": AnalysisVersionMetadata(
                model_version=snapshot.model_version,
                feature_schema_version=snapshot.feature_schema_version,
                decoder_version=snapshot.decoder_version,
                policy_version=snapshot.policy_version,
            ),
        }
        if isinstance(snapshot, TrustedScreenshotSnapshot):
            common["input_type"] = "screenshot"
            return ScreenshotInvestigatorResponse.model_validate(common)
        common["input_type"] = snapshot.input_type
        return InvestigatorResponse.model_validate(common)

    def _primary_explanation(self, snapshot: EducationSnapshot) -> PrimaryExplanation:
        suspicious = self._ranked_suspicious_evidence(snapshot)
        if suspicious:
            primary = suspicious[0]
            risk_guidance = {
                RiskLevel.LOW_RISK: (
                    "The app found fewer other warning signs. This does not prove "
                    "the request is safe."
                ),
                RiskLevel.CAUTION: (
                    "Pause before acting. Check the request through a contact method "
                    "you already trust."
                ),
                RiskLevel.HIGH_RISK: (
                    "Do not follow the request. Contact the person or organization "
                    "through a trusted app, number, or website."
                ),
                None: "Review the decoded content before taking any action.",
            }
            return PrimaryExplanation(
                claim_id="primary_finding",
                title=primary.title,
                explanation=(f"{primary.explanation} {risk_guidance[snapshot.risk]}"),
                evidence_ids=[primary.evidence_id],
                uncertainty_ids=[
                    item.check_id for item in snapshot.unavailable_checks[:2]
                ],
            )

        selected = self._selected_evidence(snapshot)
        evidence_ids = [item.evidence_id for item in selected[:1]]
        if isinstance(snapshot, TrustedScreenshotSnapshot):
            limited_explanation = (
                "The app found fewer warning signs in the usable screenshot "
                "evidence. It did not verify who created the screenshot, the "
                "sender, or any destination. Check sensitive requests through a "
                "contact method you already trust."
            )
        else:
            limited_explanation = (
                "The app found fewer warning signs in the submitted text. It did "
                "not open the website or verify the sender. Check sensitive "
                "requests through a contact method you already trust."
            )
        return PrimaryExplanation(
            claim_id="primary_limited_findings",
            title="No strong warning sign was observed",
            explanation=limited_explanation,
            evidence_ids=evidence_ids,
            uncertainty_ids=[item.check_id for item in snapshot.unavailable_checks[:2]],
        )

    def _ranked_suspicious_evidence(
        self, snapshot: EducationSnapshot
    ) -> list[EducationEvidence]:
        evidence = cast(
            tuple[EducationEvidence, ...],
            snapshot.suspicious_evidence,
        )
        return sorted(
            evidence,
            key=lambda item: _IMPORTANCE_ORDER[item.importance],
            reverse=True,
        )

    def _selected_evidence(
        self, snapshot: EducationSnapshot
    ) -> list[EducationEvidence]:
        suspicious = self._ranked_suspicious_evidence(snapshot)[:3]
        if suspicious:
            return suspicious
        informational = list(
            cast(
                tuple[EducationEvidence, ...],
                snapshot.informational_evidence,
            )[:1]
        )
        if informational:
            return informational
        protective = cast(
            tuple[EducationEvidence, ...],
            snapshot.protective_evidence,
        )
        return sorted(
            protective,
            key=lambda item: _IMPORTANCE_ORDER[item.importance],
            reverse=True,
        )[:1]

    def _teaching_findings(
        self, selected_evidence: list[EducationEvidence]
    ) -> list[TeachingFinding]:
        findings: list[TeachingFinding] = []
        for index, evidence in enumerate(selected_evidence, start=1):
            concept = self._catalog.concept(evidence.educational_concept)
            self._validate_concept_evidence(evidence, concept)
            teaching = _PERSONAL_INFORMATION_TEACHING.get(evidence.evidence_id)
            why_it_matters, pattern, safer_action, remember = teaching or (
                concept.why_it_matters,
                concept.pattern,
                concept.safe_action,
                concept.remember,
            )
            findings.append(
                TeachingFinding(
                    finding_id=f"teaching_finding_{index}",
                    title=evidence.title,
                    observed=evidence.explanation,
                    why_it_matters=why_it_matters,
                    pattern=pattern,
                    safer_action=safer_action,
                    remember=remember,
                    evidence_ids=[evidence.evidence_id],
                    educational_concept=evidence.educational_concept,
                )
            )
        return findings

    def _strategy_insights(
        self, selected_evidence: list[EducationEvidence]
    ) -> list[StrategyInsight]:
        insights: list[StrategyInsight] = []
        seen_concepts = set()
        for evidence in selected_evidence:
            if evidence.educational_concept in seen_concepts:
                continue
            concept = self._catalog.concept(evidence.educational_concept)
            self._validate_concept_evidence(evidence, concept)
            seen_concepts.add(evidence.educational_concept)
            insights.append(
                StrategyInsight(
                    insight_id=f"strategy_{len(insights) + 1}",
                    title=concept.title,
                    explanation=concept.pattern,
                    evidence_ids=[evidence.evidence_id],
                    educational_concept=evidence.educational_concept,
                )
            )
        return insights[:4]

    def _reusable_lessons(
        self, selected_evidence: list[EducationEvidence]
    ) -> list[ReusableLesson]:
        lessons: list[ReusableLesson] = []
        seen_concepts = set()
        for evidence in selected_evidence:
            if evidence.educational_concept in seen_concepts:
                continue
            concept = self._catalog.concept(evidence.educational_concept)
            self._validate_concept_evidence(evidence, concept)
            seen_concepts.add(evidence.educational_concept)
            lessons.append(
                ReusableLesson(
                    lesson_id=f"lesson_{len(lessons) + 1}",
                    title=concept.title,
                    takeaway=concept.remember,
                    evidence_ids=[evidence.evidence_id],
                    educational_concept=evidence.educational_concept,
                )
            )
        return lessons[:3]

    @staticmethod
    def _validate_concept_evidence(
        evidence: EducationEvidence, concept: ConceptDefinition
    ) -> None:
        category = (
            EvidenceCategory.MESSAGE_CONTENT
            if evidence.category is ScreenshotEvidenceCategory.VISIBLE_TEXT
            else EvidenceCategory(evidence.category.value)
        )
        if category not in concept.eligible_evidence_categories:
            raise InvestigatorCatalogMismatchError(
                "trusted evidence is not eligible for its educational concept"
            )

    def _risk_explanation(self, snapshot: EducationSnapshot) -> InvestigatorExplanation:
        label = _input_label(snapshot.input_type)
        evidence_ids = [
            evidence.evidence_id for evidence in snapshot.suspicious_evidence
        ][:20]
        if snapshot.risk is None:
            if isinstance(snapshot, TrustedScreenshotSnapshot):
                title = "Not enough usable evidence for a screenshot risk level"
                explanation = (
                    "The passive screenshot stages did not produce enough reliable "
                    "evidence for a risk classification. This is not a Low Risk "
                    "result and does not verify the screenshot or its source."
                )
            else:
                title = f"No URL risk level applies to this {label} result"
                explanation = (
                    "The QR content was not classified as a URL, so the detector did "
                    "not create a destination risk score. This does not verify the "
                    "content or its source."
                )
            return InvestigatorExplanation(
                claim_id="risk_not_applicable",
                section=InvestigatorSectionKind.RISK,
                title=title,
                explanation=explanation,
                evidence_ids=[
                    evidence.evidence_id for evidence in snapshot.informational_evidence
                ],
            )
        messages = {
            RiskLevel.LOW_RISK: (
                "The app found fewer warning signs in the submitted content. Low "
                "Risk does not prove the request is safe or the sender is real."
            ),
            RiskLevel.CAUTION: (
                "The app found one or more reasons to pause. Check the request using "
                "a number, app, or website you already trust."
            ),
            RiskLevel.HIGH_RISK: (
                "The app found strong warning signs. Do not follow the request. "
                "Contact the person or organization another way."
            ),
        }
        return InvestigatorExplanation(
            claim_id=f"risk_{snapshot.risk.value}",
            section=InvestigatorSectionKind.RISK,
            title=f"Why this {label} result is {snapshot.risk.value.replace('_', ' ')}",
            explanation=messages[snapshot.risk],
            evidence_ids=evidence_ids,
        )

    def _confidence_explanation(
        self, snapshot: EducationSnapshot
    ) -> InvestigatorExplanation:
        if snapshot.confidence is None:
            if isinstance(snapshot, TrustedScreenshotSnapshot):
                explanation = (
                    "No confidence level was assigned because the screenshot did "
                    "not provide enough usable passive evidence. Missing confidence "
                    "is not reassurance."
                )
            else:
                explanation = (
                    "No URL risk classification was made for this non-URL QR content. "
                    "The QR source and encoded meaning still remain unverified."
                )
            return InvestigatorExplanation(
                claim_id="confidence_not_applicable",
                section=InvestigatorSectionKind.CONFIDENCE,
                title="No detector confidence level applies",
                explanation=explanation,
                uncertainty_ids=[item.check_id for item in snapshot.unavailable_checks],
            )
        messages = {
            ConfidenceLevel.LOW: (
                "Confidence is Low because the app had limited information. The risk "
                "label still reflects the warning signs it found."
            ),
            ConfidenceLevel.MODERATE: (
                "Confidence is Moderate because the app found specific warning signs. "
                "It did not confirm the sender or website."
            ),
            ConfidenceLevel.HIGH: (
                "Confidence is High for the checks that ran. This still does not "
                "guarantee that the request is safe or real."
            ),
        }
        return InvestigatorExplanation(
            claim_id=f"confidence_{snapshot.confidence.value}",
            section=InvestigatorSectionKind.CONFIDENCE,
            title=f"Confidence is {snapshot.confidence.value}",
            explanation=messages[snapshot.confidence],
            uncertainty_ids=[item.check_id for item in snapshot.unavailable_checks],
        )

    def _evidence_explanations(
        self, snapshot: EducationSnapshot
    ) -> list[InvestigatorExplanation]:
        suspicious = self._ranked_suspicious_evidence(snapshot)[:3]
        informational = list(
            cast(
                tuple[EducationEvidence, ...],
                snapshot.informational_evidence,
            )[:1]
        )
        protective_evidence = cast(
            tuple[EducationEvidence, ...],
            snapshot.protective_evidence,
        )
        protective = sorted(
            protective_evidence,
            key=lambda item: _IMPORTANCE_ORDER[item.importance],
            reverse=True,
        )[:1]
        selected = [*suspicious, *informational, *protective]
        if not selected:
            return [
                InvestigatorExplanation(
                    claim_id="no_strong_evidence",
                    section=InvestigatorSectionKind.EVIDENCE,
                    title="No strong evidence was available",
                    explanation=(
                        "The submitted data produced no strong evidence item. This is "
                        "not proof that the request or source is safe."
                    ),
                )
            ]
        explanations: list[InvestigatorExplanation] = []
        for index, evidence in enumerate(selected, start=1):
            concept = self._catalog.concept(evidence.educational_concept)
            self._validate_concept_evidence(evidence, concept)
            prefix = (
                "This is a limited protective observation. "
                if evidence in protective
                else ""
            )
            explanations.append(
                InvestigatorExplanation(
                    claim_id=f"finding_{index}",
                    section=InvestigatorSectionKind.EVIDENCE,
                    title=evidence.title,
                    explanation=f"{prefix}{evidence.explanation}",
                    evidence_ids=[evidence.evidence_id],
                    educational_concept=evidence.educational_concept,
                )
            )
        return explanations

    def _uncertainty_explanation(
        self, snapshot: EducationSnapshot
    ) -> InvestigatorExplanation:
        factors = " ".join(snapshot.uncertainty.factors[:3])
        return InvestigatorExplanation(
            claim_id="uncertainty_summary",
            section=InvestigatorSectionKind.UNCERTAINTY,
            title="What remains uncertain",
            explanation=f"{snapshot.uncertainty.summary} {factors}",
            uncertainty_ids=[
                f"uncertainty_factor_{index}"
                for index in range(1, min(len(snapshot.uncertainty.factors), 3) + 1)
            ],
        )

    def _unavailable_checks_explanation(
        self, snapshot: EducationSnapshot
    ) -> InvestigatorExplanation:
        checks = snapshot.unavailable_checks[:4]
        if checks:
            details = " ".join(f"{item.title}: {item.reason}" for item in checks)
            explanation = (
                "These checks were unavailable and were not treated as completed. "
                f"{details}"
            )
        else:
            explanation = (
                "The result did not list an unavailable check. Its stated analysis "
                "scope and uncertainty still apply."
            )
        return InvestigatorExplanation(
            claim_id="unavailable_checks",
            section=InvestigatorSectionKind.UNAVAILABLE_CHECKS,
            title="Checks that did not run",
            explanation=explanation,
            uncertainty_ids=[item.check_id for item in checks],
        )

    @staticmethod
    def _context_explanation() -> InvestigatorExplanation:
        return InvestigatorExplanation(
            claim_id="user_context_separate",
            section=InvestigatorSectionKind.UNCERTAINTY,
            title="Your context stayed separate",
            explanation=(
                "The app kept your context separate from its checks. Your context "
                "did not remove evidence or lower the risk result."
            ),
        )

    @staticmethod
    def _action_explanation() -> InvestigatorExplanation:
        return InvestigatorExplanation(
            claim_id="safe_next_steps",
            section=InvestigatorSectionKind.SAFE_ACTION,
            title="A safer next step",
            explanation=(
                "Follow the recommended steps below. They help you check the request "
                "without opening the questionable website."
            ),
        )


def _input_label(input_type: InputType | Literal["screenshot"]) -> str:
    if input_type == "screenshot":
        return "screenshot"
    return {
        InputType.URL: "URL",
        InputType.QR: "QR",
        InputType.EMAIL: "email",
        InputType.SMS: "SMS",
    }[input_type]

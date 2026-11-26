"""Deterministic Knowledge Check and Today You Learned services."""

from __future__ import annotations

from dataclasses import dataclass
from typing import cast

from security_analyzer_v1.analysis.screenshot.schemas import ScreenshotEvidenceCategory
from security_analyzer_v1.analysis.screenshot.snapshot import (
    TrustedScreenshotEvidence,
    TrustedScreenshotSnapshot,
)
from security_analyzer_v1.education.catalog import (
    ConceptDefinition,
    EducationCatalog,
)
from security_analyzer_v1.education.evidence_questions import (
    GENERAL_CHECK_ID,
    GENERAL_QUESTION,
    evidence_question,
)
from security_analyzer_v1.education.references import (
    TrustedAnalysisSnapshot,
    TrustedEvidence,
)
from security_analyzer_v1.education.schemas import (
    KnowledgeCheck,
    KnowledgeCheckAnswerRequest,
    KnowledgeCheckAnswerResult,
    KnowledgeCheckOption,
    KnowledgeCheckStatus,
    LearnedConcept,
    TodayYouLearnedResponse,
)
from security_analyzer_v1.schemas import (
    ConfidenceLevel,
    EducationalConcept,
    EvidenceCategory,
    EvidenceImportance,
)

EducationSnapshot = TrustedAnalysisSnapshot | TrustedScreenshotSnapshot
EducationEvidence = TrustedEvidence | TrustedScreenshotEvidence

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


class EducationSelectionError(RuntimeError):
    """Base class for safe deterministic education selection failures."""


class EducationalCatalogMismatchError(EducationSelectionError):
    """Trusted evidence is not eligible for its declared concept."""


class KnowledgeCheckReferenceError(EducationSelectionError):
    """A submitted check ID does not match the reconstructed check."""


class KnowledgeCheckAnswerError(EducationSelectionError):
    """A submitted answer ID is not an option in the reconstructed check."""


class NoEducationalSummaryError(EducationSelectionError):
    """No non-user-provided eligible evidence exists for a learning summary."""


@dataclass(frozen=True, slots=True)
class _EvidenceCandidate:
    group: int
    position: int
    evidence: EducationEvidence
    concept: ConceptDefinition


def _eligible_candidates(
    snapshot: EducationSnapshot,
    catalog: EducationCatalog,
) -> tuple[_EvidenceCandidate, ...]:
    groups: tuple[tuple[EducationEvidence, ...], ...] = (
        cast(tuple[EducationEvidence, ...], snapshot.suspicious_evidence),
        cast(tuple[EducationEvidence, ...], snapshot.informational_evidence),
        cast(tuple[EducationEvidence, ...], snapshot.protective_evidence),
    )
    candidates: list[_EvidenceCandidate] = []
    for group, evidence_items in enumerate(groups):
        for position, evidence in enumerate(evidence_items):
            if evidence.user_provided:
                continue
            concept = catalog.concept(evidence.educational_concept)
            category = (
                EvidenceCategory.MESSAGE_CONTENT
                if evidence.category is ScreenshotEvidenceCategory.VISIBLE_TEXT
                else EvidenceCategory(evidence.category.value)
            )
            if category not in concept.eligible_evidence_categories:
                raise EducationalCatalogMismatchError(
                    "trusted evidence is not eligible for its educational concept"
                )
            candidates.append(
                _EvidenceCandidate(
                    group=group,
                    position=position,
                    evidence=evidence,
                    concept=concept,
                )
            )
    return tuple(
        sorted(
            candidates,
            key=lambda candidate: (
                candidate.group,
                candidate.concept.priority,
                candidate.position,
                candidate.evidence.evidence_id,
            ),
        )
    )


def _evidence_ids_for_concept(
    candidates: tuple[_EvidenceCandidate, ...],
    concept_id: EducationalConcept,
) -> list[str]:
    return list(
        dict.fromkeys(
            candidate.evidence.evidence_id
            for candidate in candidates
            if candidate.concept.concept_id is concept_id
        )
    )[:20]


def _explained_candidates(
    candidates: tuple[_EvidenceCandidate, ...],
) -> tuple[_EvidenceCandidate, ...]:
    """Match the evidence tier and limit used by the V2 explanation layer."""

    for group, limit in ((0, 3), (1, 1), (2, 1)):
        available = [candidate for candidate in candidates if candidate.group == group]
        if not available:
            continue
        return tuple(
            sorted(
                available,
                key=lambda candidate: (
                    -_IMPORTANCE_ORDER[candidate.evidence.importance],
                    -_RELIABILITY_ORDER[candidate.evidence.reliability],
                    candidate.concept.priority,
                    candidate.evidence.evidence_id,
                ),
            )[:limit]
        )
    return ()


class KnowledgeCheckService:
    """Create and evaluate one deterministic, evidence-tied question."""

    def __init__(self, *, catalog: EducationCatalog) -> None:
        self._catalog = catalog

    def create(self, snapshot: EducationSnapshot) -> KnowledgeCheck:
        candidates = _explained_candidates(
            _eligible_candidates(snapshot, self._catalog)
        )
        selected_question = next(
            (
                (candidate, question)
                for candidate in candidates
                if (question := evidence_question(candidate.evidence.evidence_id))
                is not None
            ),
            None,
        )
        if selected_question is None:
            return KnowledgeCheck(
                analysis_id=snapshot.analysis_id,
                status=KnowledgeCheckStatus.AVAILABLE,
                check_id=GENERAL_CHECK_ID,
                concept_id=EducationalConcept.SAFE_VERIFICATION.value,
                question=GENERAL_QUESTION.question,
                options=[
                    KnowledgeCheckOption(answer_id=option.answer_id, text=option.text)
                    for option in GENERAL_QUESTION.options
                ],
                evidence_ids=[],
            )

        candidate, (question_id, template) = selected_question
        selected = candidate.concept
        return KnowledgeCheck(
            analysis_id=snapshot.analysis_id,
            status=KnowledgeCheckStatus.AVAILABLE,
            check_id=f"check_v2_{question_id}",
            concept_id=selected.concept_id.value,
            question=template.question,
            options=[
                KnowledgeCheckOption(
                    answer_id=option.answer_id,
                    text=option.text,
                )
                for option in template.options
            ],
            evidence_ids=[candidate.evidence.evidence_id],
        )

    def answer(
        self,
        snapshot: EducationSnapshot,
        request: KnowledgeCheckAnswerRequest,
    ) -> KnowledgeCheckAnswerResult:
        check = self.create(snapshot)
        if (
            check.status is not KnowledgeCheckStatus.AVAILABLE
            or check.check_id != request.check_id
            or check.concept_id is None
        ):
            raise KnowledgeCheckReferenceError("knowledge check is not available")

        option_ids = {option.answer_id for option in check.options}
        if request.selected_answer_id not in option_ids:
            raise KnowledgeCheckAnswerError("selected answer is not available")

        if check.check_id == GENERAL_CHECK_ID:
            template = GENERAL_QUESTION
        else:
            selected_question = evidence_question(check.evidence_ids[0])
            if selected_question is None:
                raise KnowledgeCheckReferenceError("knowledge check is not available")
            _, template = selected_question
        return KnowledgeCheckAnswerResult(
            analysis_id=snapshot.analysis_id,
            check_id=check.check_id,
            concept_id=check.concept_id,
            selected_answer_id=request.selected_answer_id,
            correct_answer_id=template.correct_answer_id,
            correct=request.selected_answer_id == template.correct_answer_id,
            explanation=template.answer_explanation,
        )


class TodayYouLearnedService:
    """Summarize up to three distinct concepts grounded in observed evidence."""

    def __init__(self, *, catalog: EducationCatalog) -> None:
        self._catalog = catalog

    def build(self, snapshot: EducationSnapshot) -> TodayYouLearnedResponse:
        candidates = _explained_candidates(
            _eligible_candidates(snapshot, self._catalog)
        )
        selected: list[ConceptDefinition] = []
        seen: set[EducationalConcept] = set()
        for candidate in candidates:
            if candidate.concept.concept_id in seen:
                continue
            seen.add(candidate.concept.concept_id)
            selected.append(candidate.concept)
            if len(selected) == 3:
                break
        if not selected:
            raise NoEducationalSummaryError(
                "no evidence-grounded learning summary is available"
            )

        return TodayYouLearnedResponse(
            analysis_id=snapshot.analysis_id,
            concepts=[
                LearnedConcept(
                    concept_id=concept.concept_id.value,
                    title=concept.title,
                    takeaway=concept.plain_language_explanation,
                    evidence_ids=_evidence_ids_for_concept(
                        candidates,
                        concept.concept_id,
                    ),
                )
                for concept in selected
            ],
            safe_habit=selected[0].safe_action,
        )

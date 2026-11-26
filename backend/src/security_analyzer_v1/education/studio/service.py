"""Server-authoritative, minimized Learning Studio progress composition."""

from __future__ import annotations

from collections import defaultdict
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy.orm import Session

from security_analyzer_v1.education.studio.catalog import LearningCatalogService
from security_analyzer_v1.education.studio.game_catalog import (
    LearningGameCatalogError,
    LearningGameCatalogService,
)
from security_analyzer_v1.education.studio.game_schemas import GAME_CATALOG_VERSION
from security_analyzer_v1.education.studio.schemas import (
    ActivityStatus,
    InteractiveExampleComponent,
    KnowledgeCheckComponent,
    LearningActivityProgressSummary,
    LearningConceptEvidenceSummary,
    LearningEventKind,
    LearningProgressEventRequest,
    LearningProgressEventResponse,
    LearningProgressResponse,
    LearningRecommendation,
    MultipleChoiceComponent,
    RememberCardComponent,
    ScenarioDecisionComponent,
    SummaryComponent,
)
from security_analyzer_v1.persistence.models import (
    LearningActivityProgressRecord,
    LearningConceptEvidenceRecord,
)
from security_analyzer_v1.persistence.repositories import (
    LearningProgressRepository,
    ProgressRepository,
)


class LearningProgressError(RuntimeError):
    pass


class LearningProgressService:
    def __init__(
        self,
        catalog: LearningCatalogService,
        game_catalog: LearningGameCatalogService | None = None,
    ) -> None:
        self._catalog = catalog
        self._game_catalog = game_catalog

    def record_event(
        self,
        database_session: Session,
        *,
        user_id: UUID,
        payload: LearningProgressEventRequest,
        now: datetime | None = None,
    ) -> LearningProgressEventResponse:
        current = now or datetime.now(UTC)
        if payload.event_kind in {
            LearningEventKind.GAME_CHALLENGE_ANSWERED,
            LearningEventKind.GAME_COMPLETED,
        }:
            return self._record_game_event(
                database_session,
                user_id=user_id,
                payload=payload,
                current=current,
            )
        if payload.catalog_version != "learning-studio-catalog-2.0.0":
            raise LearningProgressError("lesson catalog version is invalid")
        if payload.selected_answer_ids:
            raise LearningProgressError("lesson event cannot use game answers")
        lesson = self._catalog.lesson_definition(payload.activity_id)
        if lesson is None:
            raise LearningProgressError("learning activity does not exist")
        if payload.content_version != lesson.version:
            raise LearningProgressError("learning activity version is stale")
        component = next(
            (
                item
                for item in lesson.components
                if item.component_id == payload.component_id
            ),
            None,
        )
        if component is None:
            raise LearningProgressError("learning component does not exist")

        correct: bool | None = None
        explanation: str | None = None
        evidence_points: tuple[int, int] | None = None
        if payload.event_kind is LearningEventKind.LESSON_INTERACTION_ANSWERED:
            if payload.selected_answer_id is None:
                raise LearningProgressError("an answered interaction requires a choice")
            correct_answer_id, explanation, available = _answer_authority(component)
            correct = payload.selected_answer_id == correct_answer_id
            evidence_points = (available if correct else 0, available)
        elif payload.event_kind is LearningEventKind.LESSON_COMPLETED:
            if payload.selected_answer_id is not None:
                raise LearningProgressError(
                    "lesson completion cannot include an answer"
                )
            if not isinstance(component, (SummaryComponent, RememberCardComponent)):
                raise LearningProgressError(
                    "lesson completion must cite its summary or remember card"
                )

        repository = LearningProgressRepository(database_session)
        repository.serialize_activity(
            user_id=user_id,
            activity_id=lesson.lesson_id,
            content_version=lesson.version,
        )
        activity = repository.activity(
            user_id=user_id,
            activity_id=lesson.lesson_id,
            content_version=lesson.version,
        )
        if activity is None:
            activity = LearningActivityProgressRecord(
                user_id=user_id,
                activity_id=lesson.lesson_id,
                content_version=lesson.version,
                status=ActivityStatus.IN_PROGRESS.value,
                last_component_id=component.component_id,
                earned_points=0,
                available_points=0,
                xp_awarded=0,
                created_at=current,
                updated_at=current,
            )
            database_session.add(activity)
            database_session.flush()

        if evidence_points is not None:
            earned, available = evidence_points
            for concept_id in component.concept_ids:
                current_evidence = repository.evidence(
                    user_id=user_id,
                    activity_id=lesson.lesson_id,
                    content_version=lesson.version,
                    component_id=component.component_id,
                    concept_id=concept_id,
                )
                if current_evidence is None:
                    database_session.add(
                        LearningConceptEvidenceRecord(
                            user_id=user_id,
                            activity_id=lesson.lesson_id,
                            content_version=lesson.version,
                            component_id=component.component_id,
                            concept_id=concept_id,
                            earned_points=earned,
                            available_points=available,
                            updated_at=current,
                        )
                    )
                else:
                    current_evidence.earned_points = max(
                        current_evidence.earned_points, earned
                    )
                    current_evidence.available_points = max(
                        current_evidence.available_points, available
                    )
                    current_evidence.updated_at = current
            database_session.flush()

        evidence_records = repository.evidence_for_activity(
            user_id=user_id,
            activity_id=lesson.lesson_id,
            content_version=lesson.version,
        )
        activity.earned_points = sum(item.earned_points for item in evidence_records)
        activity.available_points = sum(
            item.available_points for item in evidence_records
        )
        activity.last_component_id = component.component_id
        activity.updated_at = current
        if payload.event_kind is LearningEventKind.LESSON_COMPLETED:
            activity.status = ActivityStatus.COMPLETED.value
            activity.xp_awarded = 20

        return LearningProgressEventResponse(
            event_id=payload.event_id,
            correct=correct,
            explanation=explanation,
            activity=_activity_summary(activity),
            concepts=self._concept_summaries(database_session, user_id=user_id),
        )

    def _record_game_event(
        self,
        database_session: Session,
        *,
        user_id: UUID,
        payload: LearningProgressEventRequest,
        current: datetime,
    ) -> LearningProgressEventResponse:
        game_catalog = self._game_catalog
        if game_catalog is None:
            raise LearningProgressError("game catalog is unavailable")
        if payload.catalog_version != GAME_CATALOG_VERSION:
            raise LearningProgressError("game catalog version is invalid")
        if payload.selected_answer_id is not None:
            raise LearningProgressError("game event requires the selection list")
        game = game_catalog.game_definition(payload.activity_id)
        if game is None:
            raise LearningProgressError("learning game does not exist")
        if payload.content_version != game.version:
            raise LearningProgressError("learning game version is stale")

        repository = LearningProgressRepository(database_session)
        repository.serialize_activity(
            user_id=user_id,
            activity_id=game.game_id,
            content_version=game.version,
        )
        activity = repository.activity(
            user_id=user_id,
            activity_id=game.game_id,
            content_version=game.version,
        )
        if activity is None:
            activity = LearningActivityProgressRecord(
                user_id=user_id,
                activity_id=game.game_id,
                content_version=game.version,
                status=ActivityStatus.IN_PROGRESS.value,
                last_component_id=payload.component_id,
                earned_points=0,
                available_points=0,
                xp_awarded=0,
                created_at=current,
                updated_at=current,
            )
            database_session.add(activity)
            database_session.flush()

        correct: bool | None = None
        explanation: str | None = None
        if payload.event_kind is LearningEventKind.GAME_CHALLENGE_ANSWERED:
            if not payload.selected_answer_ids:
                raise LearningProgressError("game answer requires a selection")
            try:
                evaluation = game_catalog.evaluate(
                    game_id=game.game_id,
                    challenge_id=payload.component_id,
                    selected_option_ids=payload.selected_answer_ids,
                )
            except LearningGameCatalogError as error:
                raise LearningProgressError("game answer is invalid") from error
            challenge = game_catalog.challenge(game.game_id, payload.component_id)
            if challenge is None:  # pragma: no cover - evaluator invariant
                raise LearningProgressError("game challenge does not exist")
            correct = evaluation.correct
            explanation = f"{evaluation.feedback} {evaluation.explanation}"
            for concept_id in challenge.concept_ids:
                current_evidence = repository.evidence(
                    user_id=user_id,
                    activity_id=game.game_id,
                    content_version=game.version,
                    component_id=challenge.challenge_id,
                    concept_id=concept_id,
                )
                if current_evidence is None:
                    database_session.add(
                        LearningConceptEvidenceRecord(
                            user_id=user_id,
                            activity_id=game.game_id,
                            content_version=game.version,
                            component_id=challenge.challenge_id,
                            concept_id=concept_id,
                            earned_points=evaluation.earned_points,
                            available_points=evaluation.available_points,
                            updated_at=current,
                        )
                    )
                else:
                    current_evidence.earned_points = max(
                        current_evidence.earned_points,
                        evaluation.earned_points,
                    )
                    current_evidence.available_points = max(
                        current_evidence.available_points,
                        evaluation.available_points,
                    )
                    current_evidence.updated_at = current
            database_session.flush()
        else:
            if payload.component_id != "session_complete":
                raise LearningProgressError("game completion marker is invalid")
            if payload.selected_answer_ids:
                raise LearningProgressError("game completion cannot include answers")

        evidence_records = repository.evidence_for_activity(
            user_id=user_id,
            activity_id=game.game_id,
            content_version=game.version,
        )
        if (
            payload.event_kind is LearningEventKind.GAME_COMPLETED
            and not evidence_records
        ):
            raise LearningProgressError("game completion requires a played challenge")
        activity.earned_points = sum(item.earned_points for item in evidence_records)
        activity.available_points = sum(
            item.available_points for item in evidence_records
        )
        successful_challenges = len(
            {
                item.component_id
                for item in evidence_records
                if item.earned_points == item.available_points
            }
        )
        activity.xp_awarded = min(15, successful_challenges * 2)
        if payload.event_kind is LearningEventKind.GAME_COMPLETED:
            activity.status = ActivityStatus.COMPLETED.value
            activity.xp_awarded = min(20, 5 + successful_challenges * 2)
        activity.last_component_id = payload.component_id
        activity.updated_at = current

        return LearningProgressEventResponse(
            event_id=payload.event_id,
            correct=correct,
            explanation=explanation,
            activity=_activity_summary(activity),
            concepts=self._concept_summaries(database_session, user_id=user_id),
        )

    def progress(
        self, database_session: Session, *, user_id: UUID
    ) -> LearningProgressResponse:
        repository = LearningProgressRepository(database_session)
        activities = repository.activities_for_user(user_id)
        return LearningProgressResponse(
            total_xp=sum(item.xp_awarded for item in activities),
            activities=[_activity_summary(item) for item in activities],
            concepts=self._concept_summaries(database_session, user_id=user_id),
            recommendation=self._recommendation(activities),
        )

    def _concept_summaries(
        self, database_session: Session, *, user_id: UUID
    ) -> list[LearningConceptEvidenceSummary]:
        repository = LearningProgressRepository(database_session)
        totals: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0, 0])
        for evidence_item in repository.evidence_for_user(user_id):
            totals[evidence_item.concept_id][0] += evidence_item.earned_points
            totals[evidence_item.concept_id][1] += evidence_item.available_points

        adapter = self._catalog.v1_concept_adapter()
        for topic in ProgressRepository(database_session).topics_for_user(user_id):
            concept_id = adapter.get(topic.concept)
            if concept_id is None:
                continue
            totals[concept_id][2] += topic.attempts
            totals[concept_id][3] += topic.correct_attempts

        return [
            LearningConceptEvidenceSummary(
                concept_id=concept_id,
                earned_points=values[0],
                available_points=values[1],
                legacy_attempts=values[2],
                legacy_correct_attempts=values[3],
            )
            for concept_id, values in sorted(totals.items())
        ]

    def _recommendation(
        self, activities: list[LearningActivityProgressRecord]
    ) -> LearningRecommendation | None:
        current_by_id: dict[str, LearningActivityProgressRecord] = {}
        for item in activities:
            lesson = self._catalog.lesson_definition(item.activity_id)
            if lesson is not None and lesson.version == item.content_version:
                current_by_id[item.activity_id] = item
        in_progress = next(
            (
                item
                for item in current_by_id.values()
                if item.status == ActivityStatus.IN_PROGRESS.value
                and item.activity_id in current_by_id
            ),
            None,
        )
        if in_progress is not None:
            lesson = self._catalog.lesson_definition(in_progress.activity_id)
            if lesson is not None:
                return LearningRecommendation(
                    lesson_id=lesson.lesson_id,
                    title=lesson.title,
                    reason="Continue the lesson you already started.",
                )

        completed = {
            item.activity_id
            for item in current_by_id.values()
            if item.status == ActivityStatus.COMPLETED.value
        }
        for lesson in self._catalog.ordered_lessons():
            if lesson.lesson_id in completed:
                continue
            if set(lesson.prerequisite_ids).issubset(completed):
                reason = (
                    "Start with this beginner lesson."
                    if not completed
                    else "This is the next lesson whose prerequisites you completed."
                )
                return LearningRecommendation(
                    lesson_id=lesson.lesson_id,
                    title=lesson.title,
                    reason=reason,
                )
        return None


def _answer_authority(component: object) -> tuple[str, str, int]:
    if isinstance(component, InteractiveExampleComponent):
        return component.best_answer_id, component.explanation, 1
    if isinstance(component, MultipleChoiceComponent):
        return component.correct_answer_id, component.explanation, 1
    if isinstance(component, ScenarioDecisionComponent):
        return component.recommended_answer_id, component.explanation, 1
    if isinstance(component, KnowledgeCheckComponent):
        return component.correct_answer_id, component.explanation, 2
    raise LearningProgressError("component does not accept a scored answer")


def _activity_summary(
    item: LearningActivityProgressRecord,
) -> LearningActivityProgressSummary:
    return LearningActivityProgressSummary(
        activity_id=item.activity_id,
        content_version=item.content_version,
        status=ActivityStatus(item.status),
        last_component_id=item.last_component_id,
        earned_points=item.earned_points,
        available_points=item.available_points,
        xp_awarded=item.xp_awarded,
        updated_at=item.updated_at,
    )

"""Strict public and internal contracts for the V2 Learning Studio."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Annotated, Literal, Self
from uuid import UUID

from pydantic import Field, StringConstraints, model_validator

from security_analyzer_v1.schemas import StrictModel

LEARNING_SCHEMA_VERSION: Literal["2.0.0"] = "2.0.0"
LEARNING_CATALOG_VERSION: Literal["learning-studio-catalog-2.0.0"] = (
    "learning-studio-catalog-2.0.0"
)

Identifier = Annotated[
    str,
    StringConstraints(pattern=r"^[a-z0-9_]+$", min_length=1, max_length=80),
]
ContentVersion = Annotated[
    str,
    StringConstraints(pattern=r"^[1-9][0-9]*\.[0-9]+\.[0-9]+$", max_length=32),
]
ShortText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=500),
]
BodyText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=2_500),
]


class LearningPathKind(StrEnum):
    FOUNDATIONS = "foundations"
    DETECTION_SKILLS = "detection_skills"
    ADVANCED = "advanced"


class ReviewStatus(StrEnum):
    IMPLEMENTATION_REVIEWED = "implementation_reviewed"


class Availability(StrEnum):
    AVAILABLE = "available"
    UPCOMING = "upcoming"


class DiagramAccent(StrEnum):
    BLUE = "blue"
    PINK = "pink"
    GREEN = "green"
    YELLOW = "yellow"
    NEUTRAL = "neutral"


class FlashcardDifficulty(StrEnum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    TECHNICAL = "technical"


class ActivityStatus(StrEnum):
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class LearningEventKind(StrEnum):
    LESSON_INTERACTION_ANSWERED = "lesson_interaction_answered"
    LESSON_COMPLETED = "lesson_completed"
    GAME_CHALLENGE_ANSWERED = "game_challenge_answered"
    GAME_COMPLETED = "game_completed"


class ContentProvenance(StrictModel):
    author: ShortText
    reviewer: ShortText
    review_status: ReviewStatus
    human_review_status: Literal["pending"] = "pending"
    source_kind: Literal["original_educational_content"] = (
        "original_educational_content"
    )
    license: Literal["project_owned"] = "project_owned"


class AccessibilityMetadata(StrictModel):
    plain_language_summary: ShortText
    screen_reader_summary: BodyText


class LearningConceptDefinition(StrictModel):
    concept_id: Identifier
    title: ShortText
    summary: BodyText
    v1_concept_ids: list[Identifier] = Field(default_factory=list, max_length=2)


class LearningPathDefinition(StrictModel):
    path_id: LearningPathKind
    title: ShortText
    summary: BodyText
    order: int = Field(ge=1, le=3)
    lesson_ids: list[Identifier] = Field(min_length=1, max_length=12)


class AnswerOption(StrictModel):
    answer_id: Identifier
    text: ShortText
    feedback: ShortText | None = None


class TextBlockComponent(StrictModel):
    component_id: Identifier
    kind: Literal["TEXT_BLOCK"]
    concept_ids: list[Identifier] = Field(min_length=1, max_length=4)
    heading: ShortText
    body: BodyText


class KeyIdeaComponent(StrictModel):
    component_id: Identifier
    kind: Literal["KEY_IDEA"]
    concept_ids: list[Identifier] = Field(min_length=1, max_length=4)
    title: ShortText
    body: BodyText


class RememberCardComponent(StrictModel):
    component_id: Identifier
    kind: Literal["REMEMBER_CARD"]
    concept_ids: list[Identifier] = Field(min_length=1, max_length=4)
    title: ShortText
    takeaway: BodyText


class DiagramNode(StrictModel):
    node_id: Identifier
    label: ShortText
    detail: ShortText
    accent: DiagramAccent


class DiagramEdge(StrictModel):
    from_node_id: Identifier
    to_node_id: Identifier
    label: ShortText


class DiagramComponent(StrictModel):
    component_id: Identifier
    kind: Literal["DIAGRAM"]
    concept_ids: list[Identifier] = Field(min_length=1, max_length=4)
    title: ShortText
    nodes: list[DiagramNode] = Field(min_length=2, max_length=8)
    edges: list[DiagramEdge] = Field(min_length=1, max_length=10)
    text_alternative: BodyText

    @model_validator(mode="after")
    def validate_graph(self) -> Self:
        node_ids = [node.node_id for node in self.nodes]
        if len(node_ids) != len(set(node_ids)):
            raise ValueError("diagram node IDs must be unique")
        node_set = set(node_ids)
        for edge in self.edges:
            if edge.from_node_id not in node_set or edge.to_node_id not in node_set:
                raise ValueError("diagram edges must reference existing nodes")
            if edge.from_node_id == edge.to_node_id:
                raise ValueError("diagram edges cannot point to the same node")
        return self


class InteractiveExampleComponent(StrictModel):
    component_id: Identifier
    kind: Literal["INTERACTIVE_EXAMPLE"]
    concept_ids: list[Identifier] = Field(min_length=1, max_length=4)
    title: ShortText
    prompt: BodyText
    options: list[AnswerOption] = Field(min_length=2, max_length=4)
    best_answer_id: Identifier
    explanation: BodyText

    @model_validator(mode="after")
    def validate_answer(self) -> Self:
        _validate_answer_options(self.options, self.best_answer_id)
        return self


class RedFlagTarget(StrictModel):
    target_id: Identifier
    label: ShortText
    explanation: BodyText
    concept_id: Identifier


class RedFlagRevealComponent(StrictModel):
    component_id: Identifier
    kind: Literal["RED_FLAG_REVEAL"]
    concept_ids: list[Identifier] = Field(min_length=1, max_length=4)
    title: ShortText
    example_text: BodyText
    targets: list[RedFlagTarget] = Field(min_length=1, max_length=6)
    text_alternative: BodyText


class MultipleChoiceComponent(StrictModel):
    component_id: Identifier
    kind: Literal["MULTIPLE_CHOICE"]
    concept_ids: list[Identifier] = Field(min_length=1, max_length=4)
    question: BodyText
    options: list[AnswerOption] = Field(min_length=2, max_length=4)
    correct_answer_id: Identifier
    explanation: BodyText

    @model_validator(mode="after")
    def validate_answer(self) -> Self:
        _validate_answer_options(self.options, self.correct_answer_id)
        return self


class ScenarioDecisionComponent(StrictModel):
    component_id: Identifier
    kind: Literal["SCENARIO_DECISION"]
    concept_ids: list[Identifier] = Field(min_length=1, max_length=4)
    title: ShortText
    scenario: BodyText
    options: list[AnswerOption] = Field(min_length=2, max_length=4)
    recommended_answer_id: Identifier
    explanation: BodyText

    @model_validator(mode="after")
    def validate_answer(self) -> Self:
        _validate_answer_options(self.options, self.recommended_answer_id)
        return self


class FlashcardDefinition(StrictModel):
    card_id: Identifier
    concept_ids: list[Identifier] = Field(min_length=1, max_length=3)
    difficulty: FlashcardDifficulty
    front: ShortText
    back: BodyText
    example: ShortText | None = None
    technical_detail: BodyText | None = None


class FlashcardSetComponent(StrictModel):
    component_id: Identifier
    kind: Literal["FLASHCARD_SET"]
    concept_ids: list[Identifier] = Field(min_length=1, max_length=4)
    title: ShortText
    cards: list[FlashcardDefinition] = Field(min_length=2, max_length=8)


class TechnicalDeepDiveComponent(StrictModel):
    component_id: Identifier
    kind: Literal["TECHNICAL_DEEP_DIVE"]
    concept_ids: list[Identifier] = Field(min_length=1, max_length=4)
    title: ShortText
    body: BodyText


class TryThisSkillComponent(StrictModel):
    component_id: Identifier
    kind: Literal["TRY_THIS_SKILL"]
    concept_ids: list[Identifier] = Field(min_length=1, max_length=4)
    title: ShortText
    description: BodyText
    action_label: ShortText
    internal_route: Annotated[
        str,
        StringConstraints(
            pattern=r"^/(?:analyze(?:/(?:link|qr|email|sms|screenshot))?|learn(?:/[a-z0-9_/]+)?)$",
            max_length=160,
        ),
    ]


class HistoricalConnectionComponent(StrictModel):
    component_id: Identifier
    kind: Literal["HISTORICAL_CONNECTION"]
    concept_ids: list[Identifier] = Field(min_length=1, max_length=4)
    title: ShortText
    body: BodyText
    incident_id: Identifier


class SummaryComponent(StrictModel):
    component_id: Identifier
    kind: Literal["SUMMARY"]
    concept_ids: list[Identifier] = Field(min_length=1, max_length=4)
    title: ShortText
    points: list[ShortText] = Field(min_length=1, max_length=5)


class KnowledgeCheckComponent(StrictModel):
    component_id: Identifier
    kind: Literal["KNOWLEDGE_CHECK"]
    concept_ids: list[Identifier] = Field(min_length=1, max_length=2)
    question: BodyText
    options: list[AnswerOption] = Field(min_length=3, max_length=4)
    correct_answer_id: Identifier
    explanation: BodyText

    @model_validator(mode="after")
    def validate_answer(self) -> Self:
        _validate_answer_options(self.options, self.correct_answer_id)
        return self


LessonComponent = Annotated[
    TextBlockComponent
    | KeyIdeaComponent
    | RememberCardComponent
    | DiagramComponent
    | InteractiveExampleComponent
    | RedFlagRevealComponent
    | MultipleChoiceComponent
    | ScenarioDecisionComponent
    | FlashcardSetComponent
    | TechnicalDeepDiveComponent
    | TryThisSkillComponent
    | HistoricalConnectionComponent
    | SummaryComponent
    | KnowledgeCheckComponent,
    Field(discriminator="kind"),
]


class LessonDefinition(StrictModel):
    lesson_id: Identifier
    version: ContentVersion
    path_id: LearningPathKind
    order: int = Field(ge=1, le=20)
    title: ShortText
    summary: BodyText
    estimated_minutes: int = Field(ge=2, le=8)
    prerequisite_ids: list[Identifier] = Field(default_factory=list, max_length=3)
    concept_ids: list[Identifier] = Field(min_length=1, max_length=4)
    components: list[LessonComponent] = Field(min_length=4, max_length=14)
    game_links: list[Identifier] = Field(default_factory=list, max_length=4)
    accessibility: AccessibilityMetadata
    provenance: ContentProvenance

    @model_validator(mode="after")
    def validate_components(self) -> Self:
        component_ids = [item.component_id for item in self.components]
        if len(component_ids) != len(set(component_ids)):
            raise ValueError("lesson component IDs must be unique")
        kinds = {item.kind for item in self.components}
        interactions = {
            "DIAGRAM",
            "INTERACTIVE_EXAMPLE",
            "RED_FLAG_REVEAL",
            "MULTIPLE_CHOICE",
            "SCENARIO_DECISION",
            "FLASHCARD_SET",
        }
        if not kinds.intersection(interactions):
            raise ValueError("every lesson requires a meaningful interaction")
        if "KNOWLEDGE_CHECK" not in kinds:
            raise ValueError("every lesson requires a Knowledge Check")
        if "SUMMARY" not in kinds and "REMEMBER_CARD" not in kinds:
            raise ValueError("every lesson requires a summary or Remember card")
        if not set(self.concept_ids).issuperset(
            concept
            for component in self.components
            for concept in component.concept_ids
        ):
            raise ValueError("component concepts must belong to the lesson")
        return self


class FlashcardDeckDefinition(StrictModel):
    deck_id: Identifier
    version: ContentVersion
    title: ShortText
    summary: BodyText
    concept_ids: list[Identifier] = Field(min_length=1, max_length=12)
    cards: list[FlashcardDefinition] = Field(min_length=4, max_length=20)
    accessibility: AccessibilityMetadata
    provenance: ContentProvenance


class GameDefinition(StrictModel):
    game_id: Identifier
    version: ContentVersion
    title: ShortText
    summary: BodyText
    concept_ids: list[Identifier] = Field(min_length=1, max_length=8)
    availability: Literal[Availability.AVAILABLE]


class IncidentDefinition(StrictModel):
    incident_id: Identifier
    version: ContentVersion
    year: int = Field(ge=1980, le=2100)
    title: ShortText
    summary: BodyText
    concept_ids: list[Identifier] = Field(min_length=1, max_length=8)
    availability: Literal[Availability.UPCOMING]


class LearningCatalogDocument(StrictModel):
    schema_version: Literal["2.0.0"] = LEARNING_SCHEMA_VERSION
    catalog_version: Literal["learning-studio-catalog-2.0.0"] = LEARNING_CATALOG_VERSION
    locale: Literal["en-US"] = "en-US"
    concepts: list[LearningConceptDefinition] = Field(min_length=24, max_length=40)
    paths: list[LearningPathDefinition] = Field(min_length=3, max_length=3)
    lessons: list[LessonDefinition] = Field(min_length=18, max_length=24)
    flashcard_decks: list[FlashcardDeckDefinition] = Field(min_length=1, max_length=6)
    game_previews: list[GameDefinition] = Field(min_length=4, max_length=4)
    incident_previews: list[IncidentDefinition] = Field(min_length=4, max_length=4)


class LearningCatalogResponse(StrictModel):
    schema_version: Literal["2.0.0"] = LEARNING_SCHEMA_VERSION
    catalog_digest: Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{64}$")]
    catalog: LearningCatalogDocument


class LearningContentResponse(StrictModel):
    schema_version: Literal["2.0.0"] = LEARNING_SCHEMA_VERSION
    catalog_version: Literal["learning-studio-catalog-2.0.0"] = LEARNING_CATALOG_VERSION
    catalog_digest: Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{64}$")]
    lesson: LessonDefinition


class LearningProgressEventRequest(StrictModel):
    schema_version: Literal["2.0.0"] = LEARNING_SCHEMA_VERSION
    event_id: UUID
    event_kind: LearningEventKind
    catalog_version: Literal[
        "learning-studio-catalog-2.0.0", "learning-games-catalog-1.1.0"
    ]
    activity_id: Identifier
    content_version: ContentVersion
    component_id: Identifier
    selected_answer_id: Identifier | None = None
    selected_answer_ids: list[Identifier] = Field(default_factory=list, max_length=8)

    @model_validator(mode="after")
    def validate_answer_shape(self) -> Self:
        if self.selected_answer_id is not None and self.selected_answer_ids:
            raise ValueError("learning event cannot use both answer shapes")
        if len(self.selected_answer_ids) != len(set(self.selected_answer_ids)):
            raise ValueError("selected answer IDs must be unique")
        return self


class LearningConceptEvidenceSummary(StrictModel):
    concept_id: Identifier
    earned_points: int = Field(ge=0)
    available_points: int = Field(ge=0)
    legacy_attempts: int = Field(default=0, ge=0)
    legacy_correct_attempts: int = Field(default=0, ge=0)


class LearningActivityProgressSummary(StrictModel):
    activity_id: Identifier
    content_version: ContentVersion
    status: ActivityStatus
    last_component_id: Identifier
    earned_points: int = Field(ge=0)
    available_points: int = Field(ge=0)
    xp_awarded: int = Field(ge=0, le=20)
    updated_at: datetime


class LearningRecommendation(StrictModel):
    lesson_id: Identifier
    title: ShortText
    reason: ShortText


class LearningProgressResponse(StrictModel):
    schema_version: Literal["2.0.0"] = LEARNING_SCHEMA_VERSION
    catalog_version: Literal["learning-studio-catalog-2.0.0"] = LEARNING_CATALOG_VERSION
    total_xp: int = Field(ge=0)
    activities: list[LearningActivityProgressSummary]
    concepts: list[LearningConceptEvidenceSummary]
    recommendation: LearningRecommendation | None


class LearningProgressEventResponse(StrictModel):
    schema_version: Literal["2.0.0"] = LEARNING_SCHEMA_VERSION
    event_id: UUID
    correct: bool | None
    explanation: BodyText | None
    activity: LearningActivityProgressSummary
    concepts: list[LearningConceptEvidenceSummary]


def _validate_answer_options(
    options: list[AnswerOption], correct_answer_id: str
) -> None:
    answer_ids = [option.answer_id for option in options]
    if len(answer_ids) != len(set(answer_ids)):
        raise ValueError("answer IDs must be unique")
    if correct_answer_id not in answer_ids:
        raise ValueError("answer authority must reference an option")

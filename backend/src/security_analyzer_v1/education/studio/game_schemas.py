"""Strict contracts for the synthetic, offline-capable Sprint 6B games."""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated, Literal, Self

from pydantic import Field, StringConstraints, model_validator

from security_analyzer_v1.schemas import StrictModel

GAME_SCHEMA_VERSION: Literal["1.1.0"] = "1.1.0"
GAME_CATALOG_VERSION: Literal["learning-games-catalog-1.1.0"] = (
    "learning-games-catalog-1.1.0"
)

GameIdentifier = Annotated[
    str,
    StringConstraints(pattern=r"^[a-z0-9_]+$", min_length=1, max_length=80),
]
GameText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=900),
]


class GameKind(StrEnum):
    CLASSIFY = "CLASSIFY"
    FIND_CLUES = "FIND_CLUES"
    URL_PART = "URL_PART"
    DECISION = "DECISION"


class GameDifficulty(StrEnum):
    BEGINNER = "beginner"
    ADVANCED = "advanced"


class GameSurfaceKind(StrEnum):
    SMS = "sms"
    EMAIL = "email"
    URL = "url"
    QR = "qr"
    SCREENSHOT = "screenshot"
    SCENARIO = "scenario"


class GameOption(StrictModel):
    option_id: GameIdentifier
    label: GameText
    detail: GameText


class GameDecisionOutcome(StrictModel):
    option_id: GameIdentifier
    label: GameText
    scene_change: GameText
    outcome: Literal["SUCCESS", "FAIL"]
    explanation: GameText


class GameDecisionBranch(StrictModel):
    choice_id: GameIdentifier
    consequence: GameText
    follow_up_prompt: GameText
    outcomes: list[GameDecisionOutcome] = Field(min_length=2, max_length=2)

    @model_validator(mode="after")
    def validate_outcomes(self) -> Self:
        outcome_ids = [item.option_id for item in self.outcomes]
        if len(outcome_ids) != len(set(outcome_ids)):
            raise ValueError("decision outcome IDs must be unique")
        if {item.outcome for item in self.outcomes} != {"SUCCESS", "FAIL"}:
            raise ValueError("each decision branch requires success and fail outcomes")
        return self


class GameChallenge(StrictModel):
    challenge_id: GameIdentifier
    kind: GameKind
    difficulty: GameDifficulty
    title: GameText
    prompt: GameText
    surface_kind: GameSurfaceKind
    surface_lines: list[GameText] = Field(min_length=1, max_length=8)
    options: list[GameOption] = Field(min_length=2, max_length=12)
    correct_option_ids: list[GameIdentifier] = Field(min_length=1, max_length=8)
    success_feedback: GameText
    retry_feedback: GameText
    explanation: GameText
    safe_habit: GameText
    concept_ids: list[GameIdentifier] = Field(min_length=1, max_length=4)
    technical_detail: GameText | None = None
    decision_branches: list[GameDecisionBranch] = Field(
        default_factory=list, max_length=3
    )

    @model_validator(mode="after")
    def validate_answers(self) -> Self:
        option_ids = [option.option_id for option in self.options]
        if len(option_ids) != len(set(option_ids)):
            raise ValueError("game option IDs must be unique")
        if len(self.correct_option_ids) != len(set(self.correct_option_ids)):
            raise ValueError("correct game option IDs must be unique")
        if self.kind is GameKind.DECISION:
            branch_ids = [branch.choice_id for branch in self.decision_branches]
            if set(branch_ids) != set(option_ids) or len(branch_ids) != len(
                set(branch_ids)
            ):
                raise ValueError("decision branches must cover each opening choice")
            outcome_ids = [
                outcome.option_id
                for branch in self.decision_branches
                for outcome in branch.outcomes
            ]
            if len(outcome_ids) != len(set(outcome_ids)):
                raise ValueError("decision outcome IDs must be globally unique")
            success_ids = {
                outcome.option_id
                for branch in self.decision_branches
                for outcome in branch.outcomes
                if outcome.outcome == "SUCCESS"
            }
            if set(self.correct_option_ids) != success_ids:
                raise ValueError(
                    "decision authority must reference every success outcome"
                )
        elif self.decision_branches:
            raise ValueError("only decision games may define decision branches")
        elif not set(self.correct_option_ids).issubset(option_ids):
            raise ValueError("game answer authority must reference an option")
        if (
            self.kind not in {GameKind.FIND_CLUES, GameKind.DECISION}
            and len(self.correct_option_ids) != 1
        ):
            raise ValueError("single-answer games require one answer authority")
        return self


class LearningGameDefinition(StrictModel):
    game_id: GameIdentifier
    version: Literal["1.0.0", "1.1.0", "1.2.0", "1.2.1", "1.3.0", "1.4.0"]
    title: GameText
    summary: GameText
    instructions: GameText
    minutes: Annotated[str, StringConstraints(pattern=r"^[3-7]\u2013[3-7] min$")]
    motif: GameText
    concept_ids: list[GameIdentifier] = Field(min_length=1, max_length=16)
    difficulty_modes: list[GameDifficulty] = Field(min_length=1, max_length=2)
    session_size: int = Field(ge=4, le=7)
    challenges: list[GameChallenge] = Field(min_length=8, max_length=40)

    @model_validator(mode="after")
    def validate_challenges(self) -> Self:
        challenge_ids = [challenge.challenge_id for challenge in self.challenges]
        if len(challenge_ids) != len(set(challenge_ids)):
            raise ValueError("game challenge IDs must be unique")
        if not all(
            set(challenge.concept_ids).issubset(self.concept_ids)
            for challenge in self.challenges
        ):
            raise ValueError("challenge concepts must belong to the game")
        if not set(self.difficulty_modes).issuperset(
            challenge.difficulty for challenge in self.challenges
        ):
            raise ValueError("challenge difficulty must be enabled by its game")
        return self


class LearningGameCatalog(StrictModel):
    schema_version: Literal["1.1.0"] = GAME_SCHEMA_VERSION
    catalog_version: Literal["learning-games-catalog-1.1.0"] = GAME_CATALOG_VERSION
    locale: Literal["en-US"] = "en-US"
    games: list[LearningGameDefinition] = Field(min_length=4, max_length=4)


class LearningGameCatalogResponse(StrictModel):
    schema_version: Literal["1.1.0"] = GAME_SCHEMA_VERSION
    catalog_digest: Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{64}$")]
    catalog: LearningGameCatalog


class LearningGameResponse(StrictModel):
    schema_version: Literal["1.1.0"] = GAME_SCHEMA_VERSION
    catalog_version: Literal["learning-games-catalog-1.1.0"] = GAME_CATALOG_VERSION
    catalog_digest: Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{64}$")]
    game: LearningGameDefinition


class GameEvaluation(StrictModel):
    correct: bool
    earned_points: int = Field(ge=0)
    available_points: int = Field(ge=1)
    feedback: GameText
    explanation: GameText
    safe_habit: GameText

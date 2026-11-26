"""Digest-pinned game content and shared local/server scoring authority."""

from __future__ import annotations

import hashlib
import json
import re
from importlib.resources import files
from typing import Any

from pydantic import ValidationError

from security_analyzer_v1.education.studio.game_schemas import (
    GAME_SCHEMA_VERSION,
    GameChallenge,
    GameEvaluation,
    GameKind,
    LearningGameCatalog,
    LearningGameCatalogResponse,
    LearningGameDefinition,
    LearningGameResponse,
)

GAME_CATALOG_SNAPSHOT_NAME = "games.v1.snapshot.json"
REQUIRED_GAME_COUNTS = {
    "phish_or_legit": 24,
    "spot_the_red_flags": 12,
    "url_detective": 12,
    "what_would_you_do": 8,
}
FORBIDDEN_MARKERS = re.compile(
    r"\b(?:todo|tbd|placeholder|lorem ipsum|coming soon)\b", re.IGNORECASE
)
URL_LIKE = re.compile(r"(?i)(?:https?://|www\.)[^\s]+")


class LearningGameCatalogError(RuntimeError):
    """Raised when checked-in game content fails its frozen contract."""


class LearningGameCatalogService:
    def __init__(self, snapshot: LearningGameCatalogResponse) -> None:
        self._snapshot = snapshot
        self._games = {game.game_id: game for game in snapshot.catalog.games}

    @property
    def snapshot(self) -> LearningGameCatalogResponse:
        return self._snapshot

    def game(self, game_id: str) -> LearningGameResponse | None:
        game = self._games.get(game_id)
        if game is None:
            return None
        return LearningGameResponse(
            catalog_digest=self._snapshot.catalog_digest,
            game=game,
        )

    def game_definition(self, game_id: str) -> LearningGameDefinition | None:
        return self._games.get(game_id)

    def challenge(self, game_id: str, challenge_id: str) -> GameChallenge | None:
        game = self._games.get(game_id)
        if game is None:
            return None
        return next(
            (
                challenge
                for challenge in game.challenges
                if challenge.challenge_id == challenge_id
            ),
            None,
        )

    def evaluate(
        self,
        *,
        game_id: str,
        challenge_id: str,
        selected_option_ids: list[str],
    ) -> GameEvaluation:
        challenge = self.challenge(game_id, challenge_id)
        if challenge is None:
            raise LearningGameCatalogError("game challenge does not exist")
        selected = set(selected_option_ids)
        option_ids = (
            {
                outcome.option_id
                for branch in challenge.decision_branches
                for outcome in branch.outcomes
            }
            if challenge.kind is GameKind.DECISION
            else {option.option_id for option in challenge.options}
        )
        if not selected or len(selected) != len(selected_option_ids):
            raise LearningGameCatalogError(
                "game selection must be unique and non-empty"
            )
        if not selected.issubset(option_ids):
            raise LearningGameCatalogError("game selection does not exist")
        authority = set(challenge.correct_option_ids)
        correct = (
            len(selected) == 1 and selected.issubset(authority)
            if challenge.kind is GameKind.DECISION
            else selected == authority
        )
        if challenge.kind is GameKind.FIND_CLUES:
            hits = len(selected & authority)
            extras = len(selected - authority)
            earned = max(0, hits - extras)
            available = len(authority)
        else:
            available = 1
            earned = 1 if correct else 0
        return GameEvaluation(
            correct=correct,
            earned_points=earned,
            available_points=available,
            feedback=(
                challenge.success_feedback if correct else challenge.retry_feedback
            ),
            explanation=challenge.explanation,
            safe_habit=challenge.safe_habit,
        )


def canonical_game_catalog_bytes(catalog: LearningGameCatalog) -> bytes:
    return json.dumps(
        catalog.model_dump(mode="json"),
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")


def game_catalog_digest(catalog: LearningGameCatalog) -> str:
    return hashlib.sha256(canonical_game_catalog_bytes(catalog)).hexdigest()


def load_learning_game_catalog(
    data: object | None = None,
) -> LearningGameCatalogService:
    try:
        if data is None:
            resource = files("security_analyzer_v1.education.studio").joinpath(
                GAME_CATALOG_SNAPSHOT_NAME
            )
            raw_data: object = json.loads(resource.read_text(encoding="utf-8"))
        else:
            raw_data = data
        snapshot = LearningGameCatalogResponse.model_validate(raw_data)
        _validate_game_catalog(snapshot)
    except (OSError, json.JSONDecodeError, ValidationError, ValueError) as error:
        raise LearningGameCatalogError(
            "Learning game catalog validation failed"
        ) from error
    return LearningGameCatalogService(snapshot)


def _validate_game_catalog(snapshot: LearningGameCatalogResponse) -> None:
    if snapshot.catalog_digest != game_catalog_digest(snapshot.catalog):
        raise ValueError("game catalog digest does not match content")
    games = {game.game_id: game for game in snapshot.catalog.games}
    if set(games) != set(REQUIRED_GAME_COUNTS):
        raise ValueError("all four Sprint 6B games are required")
    challenge_ids: set[str] = set()
    for game_id, required_count in REQUIRED_GAME_COUNTS.items():
        game = games[game_id]
        if len(game.challenges) < required_count:
            raise ValueError("game has too few reviewed challenges")
        for challenge in game.challenges:
            if challenge.challenge_id in challenge_ids:
                raise ValueError("challenge IDs must be globally unique")
            challenge_ids.add(challenge.challenge_id)
            rendered = json.dumps(challenge.model_dump(mode="json"), ensure_ascii=False)
            if FORBIDDEN_MARKERS.search(rendered):
                raise ValueError("game content contains unfinished markers")
            for match in URL_LIKE.findall(rendered):
                cleaned = match.rstrip('.,);"')
                if cleaned in {"http://", "https://"}:
                    continue
                if ".invalid" not in cleaned and "192.0.2.45" not in cleaned:
                    raise ValueError(
                        "game URLs must use reserved .invalid destinations"
                    )


def snapshot_from_game_catalog_data(
    catalog_data: dict[str, Any],
) -> dict[str, object]:
    catalog = LearningGameCatalog.model_validate(catalog_data)
    return {
        "schema_version": GAME_SCHEMA_VERSION,
        "catalog_digest": game_catalog_digest(catalog),
        "catalog": catalog.model_dump(mode="json"),
    }

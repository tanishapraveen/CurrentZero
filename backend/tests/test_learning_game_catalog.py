"""Governed Sprint 6B game catalog, scoring, and public API tests."""

from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from security_analyzer_v1.config import AppEnvironment, Settings
from security_analyzer_v1.education.studio.game_catalog import (
    LearningGameCatalogError,
    load_learning_game_catalog,
    snapshot_from_game_catalog_data,
)
from security_analyzer_v1.education.studio.game_schemas import (
    GameKind,
    LearningGameDefinition,
)
from security_analyzer_v1.main import create_app

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
SNAPSHOT_PATH = (
    REPOSITORY_ROOT
    / "backend"
    / "src"
    / "security_analyzer_v1"
    / "education"
    / "studio"
    / "games.v1.snapshot.json"
)
EXPECTED_COUNTS = {
    "phish_or_legit": 24,
    "spot_the_red_flags": 12,
    "url_detective": 12,
    "what_would_you_do": 8,
}


def test_game_prompts_do_not_disclose_answers_or_assume_a_child_audience() -> None:
    catalog = load_learning_game_catalog().snapshot.catalog
    rounds = next(g for g in catalog.games if g.game_id == "phish_or_legit").challenges
    assert len({round.prompt for round in rounds}) == 1
    assert rounds[0].prompt == "How would you classify this message?"
    public = catalog.model_dump_json().lower()
    for phrase in ("authored safe reference", "trusted adult", "responsible adult"):
        assert phrase not in public
    comparison = next(
        c
        for g in catalog.games
        for c in g.challenges
        if c.challenge_id == "url_compare_1"
    )
    assert "Your gym uses harbor-fitness.invalid" in comparison.prompt
    assert comparison.correct_option_ids == ["url6_b"]
    assert "A belongs to harbor-fitness.invalid" in comparison.explanation


def _snapshot() -> dict[str, Any]:
    return json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))


def _resign(payload: dict[str, Any]) -> dict[str, object]:
    return snapshot_from_game_catalog_data(payload["catalog"])


def _enabled_client() -> TestClient:
    return TestClient(
        create_app(
            settings=Settings(
                app_environment=AppEnvironment.TESTING,
                cors_allowed_origins=["http://localhost:7357"],
                enable_v2_learning_studio=True,
            )
        )
    )


def test_checked_in_game_catalog_has_all_reviewed_synthetic_content() -> None:
    service = load_learning_game_catalog()
    games = {game.game_id: game for game in service.snapshot.catalog.games}

    assert {game_id: len(game.challenges) for game_id, game in games.items()} == (
        EXPECTED_COUNTS
    )
    assert sum(EXPECTED_COUNTS.values()) == 56
    all_ids = [
        challenge.challenge_id
        for game in games.values()
        for challenge in game.challenges
    ]
    assert len(all_ids) == len(set(all_ids))
    assert set(games["url_detective"].difficulty_modes) == {
        "beginner",
        "advanced",
    }
    assert {challenge.kind for challenge in games["spot_the_red_flags"].challenges} == {
        GameKind.FIND_CLUES
    }

    rendered = json.dumps(service.snapshot.model_dump(mode="json")).casefold()
    assert "todo" not in rendered
    assert "placeholder" not in rendered
    assert "@gmail.com" not in rendered
    assert "@yahoo.com" not in rendered
    assert "user submission" not in rendered


def test_spot_scene_revision_is_explicit_and_other_games_are_preserved() -> None:
    games = load_learning_game_catalog().snapshot.catalog.games
    assert {game.game_id: game.version for game in games} == {
        "phish_or_legit": "1.1.0",
        "spot_the_red_flags": "1.4.0",
        "url_detective": "1.1.0",
        "what_would_you_do": "1.2.1",
    }


@pytest.mark.parametrize(
    "version", ["1.0.0", "1.1.0", "1.2.0", "1.2.1", "1.3.0", "1.4.0"]
)
def test_game_definition_accepts_only_supported_content_revisions(version: str) -> None:
    game = _snapshot()["catalog"]["games"][1]
    game["version"] = version
    parsed = LearningGameDefinition.model_validate(game)
    assert parsed.version == version
    assert len(parsed.challenges) == 12
    game["version"] = "9.9.9"
    with pytest.raises(ValidationError, match="version"):
        LearningGameDefinition.model_validate(game)


def test_url_puzzles_have_varied_addresses_and_literal_answer_reveals() -> None:
    game = next(
        g
        for g in load_learning_game_catalog().snapshot.catalog.games
        if g.game_id == "url_detective"
    )
    assert game.session_size == 5
    assert len({tuple(c.surface_lines) for c in game.challenges}) == 12
    for challenge in game.challenges:
        answer = next(
            o for o in challenge.options if o.option_id in challenge.correct_option_ids
        )
        assert any(answer.label in line for line in challenge.surface_lines)
        assert "example.invalid" not in " ".join(challenge.surface_lines)
    encoded = next(c for c in game.challenges if c.challenge_id == "url_encoding")
    assert "normal, not a warning sign by itself" in encoded.explanation
    redirect = next(c for c in game.challenges if c.challenge_id == "url_redirect_word")
    assert "does not prove a redirect" in redirect.explanation


@pytest.mark.parametrize(
    "mutation",
    [
        "digest",
        "missing_game",
        "too_few_challenges",
        "duplicate_challenge",
        "unfinished_marker",
        "live_url",
        "bad_answer",
        "duplicate_answer",
        "duplicate_option",
        "incomplete_decision_branches",
        "multi_single_answer",
        "unknown_concept",
        "disabled_difficulty",
        "unknown_field",
    ],
)
def test_game_catalog_rejects_governance_failures(mutation: str) -> None:
    payload = _snapshot()
    catalog = payload["catalog"]
    games = catalog["games"]
    with pytest.raises((LearningGameCatalogError, ValidationError)):
        if mutation == "digest":
            payload["catalog_digest"] = "0" * 64
        elif mutation == "missing_game":
            games.pop()
            payload = _resign(payload)
        elif mutation == "too_few_challenges":
            games[0]["challenges"] = games[0]["challenges"][:8]
            payload = _resign(payload)
        elif mutation == "duplicate_challenge":
            games[1]["challenges"][0]["challenge_id"] = games[0]["challenges"][0][
                "challenge_id"
            ]
            payload = _resign(payload)
        elif mutation == "unfinished_marker":
            games[0]["challenges"][0]["prompt"] = "TODO later"
            payload = _resign(payload)
        elif mutation == "live_url":
            games[0]["challenges"][0]["surface_lines"] = [
                "Visit https://example.com now"
            ]
            payload = _resign(payload)
        elif mutation == "bad_answer":
            games[0]["challenges"][0]["correct_option_ids"] = ["not_real"]
            payload = _resign(payload)
        elif mutation == "duplicate_answer":
            games[1]["challenges"][0]["correct_option_ids"] = [
                "rf_delivery_deadline",
                "rf_delivery_deadline",
            ]
            payload = _resign(payload)
        elif mutation == "duplicate_option":
            challenge = games[0]["challenges"][0]
            challenge["options"][1]["option_id"] = challenge["options"][0]["option_id"]
            payload = _resign(payload)
        elif mutation == "incomplete_decision_branches":
            games[3]["challenges"][0]["decision_branches"].pop()
            payload = _resign(payload)
        elif mutation == "multi_single_answer":
            games[0]["challenges"][0]["correct_option_ids"] = [
                "phish",
                "suspicious",
            ]
            payload = _resign(payload)
        elif mutation == "unknown_concept":
            games[0]["challenges"][0]["concept_ids"] = ["not_real"]
            payload = _resign(payload)
        elif mutation == "disabled_difficulty":
            games[2]["difficulty_modes"] = ["beginner"]
            payload = _resign(payload)
        else:
            games[0]["challenges"][0]["extra"] = "not allowed"
            payload = _resign(payload)

        load_learning_game_catalog(payload)


def test_shared_scoring_authority_handles_single_and_multi_answer_games() -> None:
    service = load_learning_game_catalog()

    single = service.evaluate(
        game_id="phish_or_legit",
        challenge_id="pol_delivery_fee",
        selected_option_ids=["phish"],
    )
    wrong = service.evaluate(
        game_id="phish_or_legit",
        challenge_id="pol_delivery_fee",
        selected_option_ids=["suspicious"],
    )
    all_clues = service.evaluate(
        game_id="spot_the_red_flags",
        challenge_id="rf_delivery",
        selected_option_ids=[
            "rf_delivery_deadline",
            "rf_delivery_payment",
            "rf_delivery_domain",
        ],
    )
    partial_with_extra = service.evaluate(
        game_id="spot_the_red_flags",
        challenge_id="rf_delivery",
        selected_option_ids=["rf_delivery_deadline", "rf_delivery_tracking"],
    )

    assert (single.correct, single.earned_points, single.available_points) == (
        True,
        1,
        1,
    )
    assert (wrong.correct, wrong.earned_points, wrong.available_points) == (
        False,
        0,
        1,
    )
    assert (all_clues.correct, all_clues.earned_points, all_clues.available_points) == (
        True,
        3,
        3,
    )
    assert (
        partial_with_extra.correct,
        partial_with_extra.earned_points,
        partial_with_extra.available_points,
    ) == (False, 0, 3)


def test_red_flag_counts_vary_and_zero_flag_controls_are_explicit() -> None:
    game = load_learning_game_catalog().game_definition("spot_the_red_flags")
    assert game is not None
    counts = [len(challenge.correct_option_ids) for challenge in game.challenges]

    assert set(counts).issuperset({1, 2, 3, 4})
    assert counts.count(1) >= 3
    for challenge in game.challenges:
        if challenge.challenge_id.startswith("rf_benign_"):
            assert challenge.correct_option_ids[0].endswith("none")


def test_spot_messages_supply_context_and_unique_nonoverlapping_clue_phrases() -> None:
    game = load_learning_game_catalog().game_definition("spot_the_red_flags")
    assert game is not None
    for challenge in game.challenges:
        assert challenge.technical_detail
        assert len(challenge.technical_detail) > 70
        text = "\n".join(challenge.surface_lines)
        occupied: set[int] = set()
        none = [
            option for option in challenge.options if option.option_id.endswith("_none")
        ]
        assert len(none) == 1  # A zero-clue choice must not reveal the benign rounds.
        for option in challenge.options:
            if option in none:
                continue
            assert text.count(option.label) == 1, option.option_id
            start = text.index(option.label)
            positions = set(range(start, start + len(option.label)))
            assert not positions & occupied, option.option_id
            occupied.update(positions)
        assert any(len(line) > 45 for line in challenge.surface_lines)


def test_spot_answer_keys_do_not_punish_ordinary_context_on_its_own() -> None:
    game = load_learning_game_catalog().game_definition("spot_the_red_flags")
    assert game is not None
    by_id = {item.challenge_id: item for item in game.challenges}
    neutral = {
        "rf_delivery": "rf_delivery_identity",
        "rf_bank": "rf_bank_money",
        "rf_password": "rf_password_keep",
        "rf_verify": "rf_verify_incomplete",
    }
    for challenge_id, option_id in neutral.items():
        challenge = by_id[challenge_id]
        assert option_id not in challenge.correct_option_ids
        assert any(option.option_id == option_id for option in challenge.options)
    assert set(by_id["rf_bank"].correct_option_ids) == {
        "rf_bank_code",
        "rf_bank_reward",
    }
    assert "Do not call your bank" in by_id["rf_bank"].surface_lines[1]
    assert "learn.meadow-school.invalid" in (
        by_id["rf_password"].technical_detail or ""
    )


def test_decision_game_scores_only_terminal_paths() -> None:
    service = load_learning_game_catalog()
    success = service.evaluate(
        game_id="what_would_you_do",
        challenge_id="wwyd_package",
        selected_option_ids=["wwyd_package_link_close"],
    )
    failed = service.evaluate(
        game_id="what_would_you_do",
        challenge_id="wwyd_package",
        selected_option_ids=["wwyd_package_link_pay"],
    )

    assert (success.correct, success.earned_points) == (True, 1)
    assert (failed.correct, failed.earned_points) == (False, 0)
    with pytest.raises(LearningGameCatalogError):
        service.evaluate(
            game_id="what_would_you_do",
            challenge_id="wwyd_package",
            selected_option_ids=["wwyd_package_link"],
        )


@pytest.mark.parametrize(
    "selection",
    [[], ["phish", "phish"], ["not_real"]],
)
def test_scoring_rejects_untrusted_selections(selection: list[str]) -> None:
    with pytest.raises(LearningGameCatalogError):
        load_learning_game_catalog().evaluate(
            game_id="phish_or_legit",
            challenge_id="pol_delivery_fee",
            selected_option_ids=selection,
        )


def test_public_game_endpoints_are_cacheable_typed_and_safe() -> None:
    with _enabled_client() as client:
        catalog = client.get("/api/v2/learning/games/catalog")
        game = client.get("/api/v2/learning/games/url_detective")
        missing = client.get("/api/v2/learning/games/not_real")
        invalid = client.get("/api/v2/learning/games/Not-Valid")

    assert catalog.status_code == game.status_code == 200
    assert catalog.headers["cache-control"] == "public, max-age=3600"
    assert catalog.headers["etag"] == f'"{catalog.json()["catalog_digest"]}"'
    assert len(catalog.json()["catalog"]["games"]) == 4
    assert game.json()["game"]["game_id"] == "url_detective"
    assert game.json()["catalog_digest"] == catalog.json()["catalog_digest"]
    assert "example.com" not in json.dumps(catalog.json())
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "learning_game_not_found"
    assert invalid.status_code == 422


def test_snapshot_helper_is_reproducible_and_does_not_mutate_source() -> None:
    source = deepcopy(_snapshot()["catalog"])
    first = snapshot_from_game_catalog_data(source)
    second = snapshot_from_game_catalog_data(source)

    assert first == second
    assert first["catalog_digest"] == _snapshot()["catalog_digest"]
    assert source == _snapshot()["catalog"]

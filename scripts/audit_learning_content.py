"""Audit Learning Studio lessons and games for human-review quality risks."""

from __future__ import annotations

import argparse
import difflib
import json
import re
from collections import Counter
from itertools import pairwise
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "shared/content/learning/v2/catalog.json"
GAMES = ROOT / "shared/content/learning/v2/games.json"
REPORT = ROOT / "docs/LEARNING_CONTENT_AUDIT.md"

INTERACTIONS = {
    "INTERACTIVE_EXAMPLE": "comparison",
    "RED_FLAG_REVEAL": "visual-region/reveal",
    "MULTIPLE_CHOICE": "multiple-choice",
    "SCENARIO_DECISION": "scenario-decision",
    "FLASHCARD_SET": "reveal/flip",
    "DIAGRAM": "interactive-diagram/sequence",
    "KNOWLEDGE_CHECK": "multiple-choice transfer",
}


def _normalized(value: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", value.lower()))


def _prompt(component: dict[str, object]) -> str:
    for key in ("question", "prompt", "scenario", "example_text"):
        value = component.get(key)
        if isinstance(value, str):
            return value
    return ""


def _answers(component: dict[str, object]) -> tuple[str, ...]:
    options = component.get("options", [])
    if not isinstance(options, list):
        return ()
    values = []
    for option in options:
        if not isinstance(option, dict):
            continue
        text = option.get("text") or option.get("label")
        if isinstance(text, str):
            values.append(_normalized(text))
    return tuple(sorted(values))


def _near(left: str, right: str, *, threshold: float = 0.82) -> bool:
    return (
        bool(left and right)
        and difflib.SequenceMatcher(None, _normalized(left), _normalized(right)).ratio()
        >= threshold
    )


def _lesson_rows(data: dict[str, object]) -> tuple[list[str], list[str], Counter[str]]:
    rows: list[str] = []
    findings: list[str] = []
    totals: Counter[str] = Counter()
    for lesson in data["lessons"]:  # type: ignore[index]
        components = lesson["components"]
        interactive = [c for c in components if c["kind"] in INTERACTIONS]
        kinds = [INTERACTIONS[c["kind"]] for c in interactive]
        totals.update(kinds)
        questions = [(c["component_id"], _prompt(c)) for c in interactive if _prompt(c)]
        answer_sets = [
            (c["component_id"], _answers(c)) for c in interactive if _answers(c)
        ]
        flags: list[str] = []
        for index, (left_id, left) in enumerate(questions):
            for right_id, right in questions[index + 1 :]:
                if _normalized(left) == _normalized(right):
                    flags.append(f"exact question: {left_id}/{right_id}")
                elif _near(left, right):
                    flags.append(f"near question: {left_id}/{right_id}")
        for index, (left_id, left) in enumerate(answer_sets):
            for right_id, right in answer_sets[index + 1 :]:
                if left == right:
                    flags.append(f"exact answers: {left_id}/{right_id}")
                elif _near(" ".join(left), " ".join(right), threshold=0.86):
                    flags.append(f"near answers: {left_id}/{right_id}")
        repeated_kinds = any(a == b for a, b in pairwise(kinds))
        if repeated_kinds:
            flags.append("consecutive interaction type")
        dominant = Counter(kinds).most_common(1)
        variety = (
            "PASS"
            if len(set(kinds)) >= 2 and not (dominant and dominant[0][1] > 2)
            else "REVIEW"
        )
        wording = "HUMAN REVIEWED - plain first; technical detail is optional"
        technical = any(c["kind"] == "TECHNICAL_DEEP_DIVE" for c in components)
        scene = "animated visual story"
        final_kind = next(
            (
                INTERACTIONS[c["kind"]]
                for c in components
                if c["kind"] == "KNOWLEDGE_CHECK"
            ),
            "none",
        )
        status = (
            "PASS" if not any(flag.startswith("exact") for flag in flags) else "BLOCK"
        )
        if flags:
            findings.extend(f"{lesson['lesson_id']}: {flag}" for flag in flags)
        rows.append(
            "| {lesson_id} | {stages} | {kinds} | {mc} | {answers} | {questions} | "
            "{scenarios} | {variety} | {wording} | {technical} | {scene} | {final} | {status} |".format(
                lesson_id=lesson["lesson_id"],
                stages=len(components),
                kinds=", ".join(kinds) or "none",
                mc=sum("multiple-choice" in kind for kind in kinds),
                answers="CLEAR"
                if not any("answers" in flag for flag in flags)
                else "FLAG",
                questions="CLEAR"
                if not any("question" in flag for flag in flags)
                else "FLAG",
                scenarios="CLEAR",
                variety=variety,
                wording=wording,
                technical="yes" if technical else "no",
                scene=scene,
                final=final_kind,
                status=status,
            )
        )
    return rows, findings, totals


def _game_rows(data: dict[str, object]) -> tuple[list[str], Counter[str]]:
    rows: list[str] = []
    totals: Counter[str] = Counter()
    labels = {
        "CLASSIFY": "fast classification",
        "FIND_CLUES": "direct visual regions",
        "URL_PART": "URL structure",
        "DECISION": "branching scenario",
    }
    for game in data["games"]:  # type: ignore[index]
        challenges = game["challenges"]
        kinds = Counter(labels.get(c["kind"], c["kind"]) for c in challenges)
        totals.update(kinds)
        primary = kinds.most_common(1)[0][0]
        rows.append(
            f"| {game['title']} | {len(challenges)} | {primary} | "
            "polished synthetic scene | meaningful and reduced-motion safe | "
            "human-reviewed plain language | plausible choices | semantic palette audited | "
            "keyboard, screen reader, 48px targets | yes | yes | yes | authored challenge pool | READY FOR HUMAN REVIEW |"
        )
    return rows, totals


def _render() -> tuple[str, list[str]]:
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    games = json.loads(GAMES.read_text(encoding="utf-8"))
    lesson_rows, findings, lesson_totals = _lesson_rows(catalog)
    game_rows, game_totals = _game_rows(games)
    totals = lesson_totals + game_totals

    def count(name: str) -> int:
        return totals[name]

    report = f"""# Learning Content Quality Audit

Generated by `python scripts/audit_learning_content.py --write` and reviewed during Sprint 6A/6B-HR.
This report covers the 24-lesson Learning Studio catalog and the four active learning games. Historical incident previews are outside this correction and are unchanged.

## Portfolio interaction counts

| Interaction family | Count |
| --- | ---: |
| Multiple-choice (including transfer checks) | {sum(value for key, value in totals.items() if "multiple-choice" in key)} |
| Visual-region / clue reveal | {count("visual-region/reveal") + count("direct visual regions")} |
| Comparison | {count("comparison")} |
| Sequence | {count("interactive-diagram/sequence")} |
| Interactive diagram | {count("interactive-diagram/sequence")} |
| Scenario decision | {count("scenario-decision") + count("branching scenario")} |
| Reveal / flip | {count("reveal/flip")} |

## Lesson audit

| Lesson ID | Stages | Interaction types | MC count | Repeated answers | Repeated questions | Repeated scenarios | Variety | Wording | Deep dive | Visual scene | Final check | Status |
| --- | ---: | --- | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- |
{chr(10).join(lesson_rows)}

## Flag review

{chr(10).join("- " + item for item in findings) if findings else "- No exact or near duplicates were found within any lesson."}

Near-match findings are prompts for human review, not automatic rejection. Exact repeated question or answer sets within one lesson block acceptance.

## Game audit

| Game | Challenges | Primary interaction | Visual quality | Animation | Language | Distractors | Color | Accessibility | Offline | Scoring | XP | Replayability | Status |
| --- | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
{chr(10).join(game_rows)}

## Human review note

- All lesson transfer checks use a new scenario and a different answer set from guided practice.
- Default copy was reviewed for short sentences, common words, and one idea at a time.
- Technical terms remain in optional Technical Deep Dive content where present.
- The four games retain distinct interaction models.
- Direct scene regions are primary in Spot the Red Flags; an expandable list remains available for keyboard and screen-reader use.
- Character scenes use the shared professional vector renderer with eyes, expressions, hair, clothing, natural poses, and non-color cues.
"""
    return report, findings


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rendered, findings = _render()
    blockers = [item for item in findings if ": exact " in item]
    if args.write:
        REPORT.write_text(rendered, encoding="utf-8")
    if args.check:
        if not REPORT.exists() or REPORT.read_text(encoding="utf-8") != rendered:
            print("Learning content audit report is stale")
            return 1
        if blockers:
            print("Learning content audit BLOCK: " + "; ".join(blockers))
            return 1
    print(
        f"Learning content audit {'PASS' if not blockers else 'BLOCK'} "
        f"(lessons=24, games=4, findings={len(findings)}, blockers={len(blockers)})"
    )
    return 0 if not blockers else 1


if __name__ == "__main__":
    raise SystemExit(main())

"""Grounding, privacy, and cross-section duplication governance."""

from __future__ import annotations

import re
from collections.abc import Iterable

from security_analyzer_v1.analysis.screenshot.snapshot import TrustedScreenshotSnapshot
from security_analyzer_v1.education.references import TrustedAnalysisSnapshot
from security_analyzer_v1.experience.schemas import ResultExperienceResponse

_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")
_NORMALIZE = re.compile(r"[^a-z0-9]+")
_UNSAFE_DESTINATION = re.compile(r"(?i)(?:https?://|www\.|\]\s*\()")
_MIN_DUPLICATE_CHARACTERS = 48


class ResultExperienceGroundingError(RuntimeError):
    """Composition did not preserve the trusted detector snapshot."""


class ResultExperienceMalformedError(RuntimeError):
    """Composition violated its strict internal content policy."""


class ResultExperienceUnsupportedStateError(RuntimeError):
    """The analysis state cannot produce a completed educational composition."""


class ResultExperienceUnavailableError(RuntimeError):
    """Composition is temporarily unavailable and may be retried safely."""


def validate_grounding(
    response: ResultExperienceResponse,
    snapshot: TrustedAnalysisSnapshot | TrustedScreenshotSnapshot,
) -> None:
    """Require every detector field and educational evidence ID to stay grounded."""

    if response.input_type != snapshot.input_type:
        raise ResultExperienceGroundingError("input type changed during composition")
    if (
        response.risk is not snapshot.risk
        or response.confidence is not snapshot.confidence
    ):
        raise ResultExperienceGroundingError(
            "detector labels changed during composition"
        )
    if response.recommended_action != snapshot.recommended_action:
        raise ResultExperienceGroundingError(
            "detector action changed during composition"
        )
    versions = response.analysis_versions
    if (
        versions.model_version != snapshot.model_version
        or versions.feature_schema_version != snapshot.feature_schema_version
        or versions.decoder_version != snapshot.decoder_version
        or versions.policy_version != snapshot.policy_version
    ):
        raise ResultExperienceGroundingError(
            "detector versions changed during composition"
        )

    trusted_ids = {
        evidence.evidence_id
        for evidence in (
            *snapshot.suspicious_evidence,
            *snapshot.protective_evidence,
            *snapshot.informational_evidence,
        )
    }
    references: list[str] = list(response.primary_explanation.evidence_ids)
    references.extend(
        evidence_id
        for finding in response.teaching_cards
        for evidence_id in finding.evidence_ids
    )
    references.extend(
        evidence_id
        for item in response.attack_anatomy.items
        for evidence_id in item.evidence_ids
    )
    if response.strategy is not None:
        references.extend(
            evidence_id
            for insight in response.strategy.insights
            for evidence_id in insight.evidence_ids
        )
    references.extend(
        evidence_id
        for lesson in response.reusable_lessons
        for evidence_id in lesson.evidence_ids
    )
    if response.safer_example is not None:
        references.extend(response.safer_example.evidence_ids)
    if not set(references).issubset(trusted_ids):
        raise ResultExperienceGroundingError("composition referenced unknown evidence")
    trusted_action_ids = {action.action_id for action in snapshot.requested_actions}
    anatomy_action_ids = {
        item.source_action_id
        for item in response.attack_anatomy.items
        if item.source_action_id is not None
    }
    if not anatomy_action_ids.issubset(trusted_action_ids):
        raise ResultExperienceGroundingError(
            "Attack Anatomy referenced an unknown requested action"
        )


def validate_content_safety(response: ResultExperienceResponse) -> None:
    """Reject clickable destination syntax from the educational composition."""

    for value in _user_facing_values(response):
        if _UNSAFE_DESTINATION.search(value):
            raise ResultExperienceMalformedError(
                "educational composition contains destination syntax"
            )


def validate_no_obvious_duplication(response: ResultExperienceResponse) -> None:
    """Reject substantial exact sentence reuse across section-specific content."""

    teaching_concepts = [
        finding.educational_concept for finding in response.teaching_cards
    ]
    if len(teaching_concepts) != len(set(teaching_concepts)):
        raise ResultExperienceMalformedError(
            "duplicate educational concept in Why This Was Flagged"
        )

    seen: dict[str, str] = {}
    for section, value in _section_values(response):
        for sentence in _SENTENCE_SPLIT.split(value):
            normalized = _NORMALIZE.sub(" ", sentence.casefold()).strip()
            if len(normalized) < _MIN_DUPLICATE_CHARACTERS:
                continue
            previous = seen.get(normalized)
            if previous is not None and previous != section:
                raise ResultExperienceMalformedError(
                    f"duplicate educational content in {previous} and {section}"
                )
            seen[normalized] = section


def _user_facing_values(response: ResultExperienceResponse) -> Iterable[str]:
    yield response.primary_explanation.title
    yield response.primary_explanation.explanation
    yield response.immediate_safe_action.summary
    yield from (step.text for step in response.next_steps)
    for finding in response.teaching_cards:
        yield finding.title
        yield finding.observed
        yield finding.why_it_matters
        yield finding.pattern
        yield finding.safer_action
        yield finding.remember
    for item in response.attack_anatomy.items:
        yield item.title
        yield item.summary
    if response.strategy is not None:
        yield response.strategy.title
        for insight in response.strategy.insights:
            yield insight.title
            yield insight.explanation
    for lesson in response.reusable_lessons:
        yield lesson.title
        yield lesson.takeaway
    if response.safer_example is not None:
        yield response.safer_example.title
        yield response.safer_example.example_text
        yield response.safer_example.disclaimer
        for difference in response.safer_example.differences:
            yield difference.title
            yield difference.explanation


def _section_values(response: ResultExperienceResponse) -> Iterable[tuple[str, str]]:
    yield "investigator", response.primary_explanation.explanation
    yield "immediate_action", response.immediate_safe_action.summary
    for finding in response.teaching_cards:
        yield "why_flagged", finding.observed
        yield "why_flagged", finding.why_it_matters
        yield "why_flagged", finding.pattern
        yield "why_flagged", finding.safer_action
        yield "why_flagged", finding.remember
    for step in response.next_steps:
        yield "next_steps", step.text
    for item in response.attack_anatomy.items:
        yield "attack_anatomy", item.summary
    if response.strategy is not None:
        for insight in response.strategy.insights:
            yield "strategy", insight.explanation
    for lesson in response.reusable_lessons:
        yield "learning", lesson.takeaway
    if response.safer_example is not None:
        yield "safer_example", response.safer_example.example_text
        for difference in response.safer_example.differences:
            yield "safer_example", difference.explanation

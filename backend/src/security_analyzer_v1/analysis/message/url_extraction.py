"""Linear, bounded extraction of explicit links and reviewed bare domains."""

from dataclasses import dataclass, field
from hashlib import sha256

from security_analyzer_v1.analysis.url.normalization import (
    PassiveUrlNormalizer,
    UrlNormalizationError,
    UrlNormalizer,
)
from security_analyzer_v1.analysis.url.rules import KNOWN_SHORTENER_DOMAINS
from security_analyzer_v1.schemas import MAX_MESSAGE_BODY_LENGTH, MAX_MESSAGE_URLS

_PREFIXES = ("https://", "http://", "www.")
_TOKEN_STOP = frozenset("<>\"'`")
_LEFT_BLOCKED = frozenset("._%+-@")
_SIMPLE_TRAILING = frozenset(".,;:!?")
_BARE_DOMAIN_CHARACTERS = frozenset(".-")


@dataclass(frozen=True, slots=True, repr=False)
class ExtractedMessageUrl:
    value: str = field(repr=False)
    occurrence_index: int
    normalized_key: str = field(repr=False)

    def __repr__(self) -> str:
        return f"ExtractedMessageUrl(occurrence_index={self.occurrence_index})"


@dataclass(frozen=True, slots=True)
class MessageUrlExtraction:
    candidates: tuple[ExtractedMessageUrl, ...] = field(repr=False)
    detected_count: int
    unique_count: int
    skipped_count: int


class MessageUrlExtractor:
    """Extract candidates in first textual occurrence order without regex.

    Messages include reviewed bare shortening domains because they frequently
    appear without a scheme. Screenshot OCR may opt into all PSL-validated bare
    domains so independently reliable domain evidence survives unsupported text.
    """

    def __init__(
        self,
        *,
        normalizer: UrlNormalizer | None = None,
        include_bare_domains: bool = False,
    ) -> None:
        self._normalizer = normalizer or PassiveUrlNormalizer()
        self._include_bare_domains = include_bare_domains

    def extract(self, body: str) -> MessageUrlExtraction:
        if len(body) > MAX_MESSAGE_BODY_LENGTH:
            raise ValueError("Message body exceeds the supported length")

        lowered = body.lower()
        detected_count = 0
        unique: list[ExtractedMessageUrl] = []
        seen: set[str] = set()
        index = 0
        while index < len(body):
            prefix = _prefix_at(lowered, index)
            if prefix is not None and _has_left_boundary(body, index):
                occurrence_index = index
                token_end = _token_end(body, occurrence_index)
                value = _trim_trailing_punctuation(body[occurrence_index:token_end])
                index = max(token_end, occurrence_index + len(prefix))
                if len(value) <= len(prefix):
                    continue

                detected_count += 1
                normalized_key = self._normalized_key(value)
                if normalized_key in seen:
                    continue
                seen.add(normalized_key)
                unique.append(
                    ExtractedMessageUrl(
                        value=value,
                        occurrence_index=occurrence_index,
                        normalized_key=normalized_key,
                    )
                )
                continue

            if not _could_start_bare_domain(body, index):
                index += 1
                continue

            occurrence_index = index
            token_end = _bare_domain_end(body, occurrence_index)
            value = body[occurrence_index:token_end].removesuffix(".")
            index = max(token_end, occurrence_index + 1)
            bare_domain_key = self._accepted_bare_domain_key(value)
            if bare_domain_key is None:
                continue

            detected_count += 1
            if bare_domain_key in seen:
                continue
            seen.add(bare_domain_key)
            unique.append(
                ExtractedMessageUrl(
                    value=value,
                    occurrence_index=occurrence_index,
                    normalized_key=bare_domain_key,
                )
            )

        selected = tuple(unique[:MAX_MESSAGE_URLS])
        return MessageUrlExtraction(
            candidates=selected,
            detected_count=detected_count,
            unique_count=len(unique),
            skipped_count=max(len(unique) - MAX_MESSAGE_URLS, 0),
        )

    def _normalized_key(self, value: str) -> str:
        try:
            return self._normalizer.normalize(value).normalized_url
        except UrlNormalizationError:
            digest = sha256(value.encode("utf-8", errors="replace")).hexdigest()
            return f"invalid:{digest}"

    def _accepted_bare_domain_key(self, value: str) -> str | None:
        if "." not in value or "@" in value:
            return None
        try:
            normalized = self._normalizer.normalize(value)
        except UrlNormalizationError:
            return None
        if normalized.registered_domain is None or normalized.public_suffix is None:
            return None
        if (
            not self._include_bare_domains
            and normalized.registered_domain not in KNOWN_SHORTENER_DOMAINS
        ):
            return None
        return normalized.normalized_url


def _prefix_at(lowered: str, index: int) -> str | None:
    for prefix in _PREFIXES:
        if lowered.startswith(prefix, index):
            return prefix
    return None


def _has_left_boundary(body: str, index: int) -> bool:
    if index == 0:
        return True
    previous = body[index - 1]
    return not (previous.isalnum() or previous in _LEFT_BLOCKED)


def _could_start_bare_domain(body: str, index: int) -> bool:
    return body[index].isalnum() and _has_left_boundary(body, index)


def _bare_domain_end(body: str, start: int) -> int:
    index = start
    while index < len(body):
        character = body[index]
        if not (character.isalnum() or character in _BARE_DOMAIN_CHARACTERS):
            break
        index += 1
    return index


def _token_end(body: str, start: int) -> int:
    index = start
    while index < len(body):
        character = body[index]
        if character.isspace() or ord(character) < 32 or character in _TOKEN_STOP:
            break
        index += 1
    return index


def _trim_trailing_punctuation(value: str) -> str:
    while value and value[-1] in _SIMPLE_TRAILING:
        value = value[:-1]
    for opening, closing in (("(", ")"), ("[", "]"), ("{", "}")):
        while value.endswith(closing) and value.count(closing) > value.count(opening):
            value = value[:-1]
    return value

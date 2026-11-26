"""Canonical privacy-normalized URL text for empirical character modeling.

The versioned product URL parser and lexical extractor remain authoritative.
This module adds a separate, private-research text contract. Raw URL values are
request-lifetime inputs only and are deliberately excluded from dataclass reprs.
"""

from __future__ import annotations

import math
import re
import struct
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass, field
from enum import StrEnum
from typing import cast
from urllib.parse import parse_qsl, unquote

from security_analyzer_v1.analysis.url.features import LexicalUrlFeatureExtractor
from security_analyzer_v1.analysis.url.normalization import (
    NormalizedUrl,
    PassiveUrlNormalizer,
)
from security_analyzer_v1.analysis.url.vector import (
    LexicalUrlFeatureVectorBuilder,
    UrlFeatureVector,
)

URL_TEXT_NORMALIZATION_VERSION = "url-text-normalized-1.0.0"
URL_TEXT_PRIVACY_POLICY_VERSION = "url-text-privacy-1.0.0"
URL_CHARACTER_HASHING_VERSION = "url-character-hashing-1.0.0"
MAX_URL_TEXT_INPUT_CHARACTERS = 2_048
MAX_URL_TEXT_INPUT_BYTES = 8_192
MAX_REPRESENTATION_CHARACTERS = 4_096
CHARACTER_NGRAM_RANGE = (3, 5)
HASH_DIMENSION = 1 << 20
HASH_SEED = 0
ALTERNATE_SIGN = False
L2_NORMALIZATION = True

USERINFO_PRESENT = "<USERINFO_PRESENT>"
IPV4_HOST = "<IPV4_HOST>"
IPV6_HOST = "<IPV6_HOST>"
EMAIL = "<EMAIL>"
PHONE = "<PHONE>"
UUID = "<UUID>"
CODE = "<CODE>"
NUMERIC_ID = "<NUMERIC_ID>"
# This is a redaction marker, never a credential.
TOKEN = "<TOKEN>"  # nosec B105
PRIVATE_ID = "<PRIVATE_ID>"
QUERY_VALUE = "<QUERY_VALUE>"
EMBEDDED_URL = "<EMBEDDED_URL>"
FRAGMENT_PRESENT = "<FRAGMENT_PRESENT>"

_EMAIL = re.compile(r"(?i)(?<![a-z0-9._%+-])[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}")
_PHONE = re.compile(
    r"(?<!\d)(?=[+0-9 .()\-]{8,24}(?!\d))(?=[+0-9 .()\-]*[ .()\-])"
    r"\+?\d(?:[ .()\-]*\d){7,14}(?!\d)"
)
_UUID = re.compile(
    r"(?i)\b[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-"
    r"[89ab][0-9a-f]{3}-[0-9a-f]{12}\b"
)
_PRIVATE_NUMBER = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
_LONG_NUMERIC = re.compile(r"(?<!\d)\d{9,}(?!\d)")
_CODE = re.compile(r"(?<!\d)\d{4,8}(?!\d)")
_EXPLICIT_TOKEN = re.compile(
    r"(?i)(?:\beyJ[a-z0-9_-]{12,}(?:\.[a-z0-9_-]{8,}){1,2}\b|"
    r"\b(?:api|access|refresh|session|secret|token|key)[_-]?[a-z0-9._~-]{12,}\b|"
    r"\bsk-[a-z0-9_-]{12,}\b)"
)
_TOKEN_CANDIDATE = re.compile(r"(?i)(?<![a-z0-9])(?:[a-z0-9_~+/.=-]{20,})(?![a-z0-9])")
_EMBEDDED_URL = re.compile(r"(?i)(?:https?://|https?%3a%2f%2f|www\.)")
_MALFORMED_PERCENT = re.compile(r"%(?![0-9a-fA-F]{2})")
_PATH_TOKEN = re.compile(r"<[A-Z0-9_]+>|[a-z0-9]+|%[0-9A-F]{2}|[^a-z0-9%<]+|[<>]", re.I)
_WHITE_SPACES = re.compile(r"\s\s+")


class UrlTextNormalizationError(ValueError):
    """Safe failure for an untransformable research URL."""


class DomainRepresentation(StrEnum):
    DOMAIN_TEXT_PRESERVING = "domain-text-preserving"
    REGISTERED_DOMAIN_MASKED = "registered-domain-masked"


class SuffixMode(StrEnum):
    TEXT_RETAINED = "suffix-text-retained"
    CATEGORY_SHAPE_ONLY = "suffix-category-shape-only"
    LEXICAL_IDENTITY_REMOVED = "suffix-lexical-identity-removed"


class QueryKeyCategory(StrEnum):
    AUTHENTICATION = "AUTHENTICATION"
    PAYMENT = "PAYMENT"
    REDIRECT = "REDIRECT"
    TRACKING = "TRACKING"
    NEUTRAL = "NEUTRAL"
    UNKNOWN = "UNKNOWN"


_QUERY_KEYS: dict[QueryKeyCategory, frozenset[str]] = {
    QueryKeyCategory.AUTHENTICATION: frozenset(
        {
            "auth",
            "code",
            "credential",
            "login",
            "otp",
            "password",
            "pin",
            "session",
            "signin",
            "token",
            "verify",
        }
    ),
    QueryKeyCategory.PAYMENT: frozenset(
        {"amount", "billing", "card", "checkout", "invoice", "pay", "payment"}
    ),
    QueryKeyCategory.REDIRECT: frozenset(
        {"continue", "destination", "next", "redirect", "return", "url"}
    ),
    QueryKeyCategory.TRACKING: frozenset(
        {
            "campaign",
            "clickid",
            "ref",
            "source",
            "utm_campaign",
            "utm_medium",
            "utm_source",
        }
    ),
    QueryKeyCategory.NEUTRAL: frozenset(
        {"category", "filter", "lang", "locale", "page", "q", "query", "search", "sort"}
    ),
}


@dataclass(frozen=True, slots=True)
class UrlTextBundle:
    """Six transient, privacy-normalized research representations."""

    normalized: NormalizedUrl = field(repr=False)
    lexical_vector: UrlFeatureVector = field(repr=False)
    domain_preserving_suffix_text: str = field(repr=False)
    domain_preserving_suffix_shape: str = field(repr=False)
    domain_preserving_suffix_removed: str = field(repr=False)
    domain_masked_suffix_text: str = field(repr=False)
    domain_masked_suffix_shape: str = field(repr=False)
    domain_masked_suffix_removed: str = field(repr=False)

    def text(
        self,
        representation: DomainRepresentation,
        suffix_mode: SuffixMode,
    ) -> str:
        mapping = {
            (
                DomainRepresentation.DOMAIN_TEXT_PRESERVING,
                SuffixMode.TEXT_RETAINED,
            ): self.domain_preserving_suffix_text,
            (
                DomainRepresentation.DOMAIN_TEXT_PRESERVING,
                SuffixMode.CATEGORY_SHAPE_ONLY,
            ): self.domain_preserving_suffix_shape,
            (
                DomainRepresentation.DOMAIN_TEXT_PRESERVING,
                SuffixMode.LEXICAL_IDENTITY_REMOVED,
            ): self.domain_preserving_suffix_removed,
            (
                DomainRepresentation.REGISTERED_DOMAIN_MASKED,
                SuffixMode.TEXT_RETAINED,
            ): self.domain_masked_suffix_text,
            (
                DomainRepresentation.REGISTERED_DOMAIN_MASKED,
                SuffixMode.CATEGORY_SHAPE_ONLY,
            ): self.domain_masked_suffix_shape,
            (
                DomainRepresentation.REGISTERED_DOMAIN_MASKED,
                SuffixMode.LEXICAL_IDENTITY_REMOVED,
            ): self.domain_masked_suffix_removed,
        }
        return mapping[(representation, suffix_mode)]


@dataclass(frozen=True, slots=True)
class SparseHashedVector:
    """Sorted, bounded sparse vector with no recoverable vocabulary."""

    dimension: int
    indices: tuple[int, ...]
    values: tuple[float, ...]

    def __post_init__(self) -> None:
        if self.dimension != HASH_DIMENSION:
            raise ValueError("Hash dimension is incompatible")
        if len(self.indices) != len(self.values):
            raise ValueError("Sparse hash index/value lengths differ")
        if tuple(sorted(set(self.indices))) != self.indices:
            raise ValueError("Sparse hash indices must be unique and sorted")
        if any(index < 0 or index >= self.dimension for index in self.indices):
            raise ValueError("Sparse hash index is outside the fixed dimension")
        if not all(math.isfinite(value) for value in self.values):
            raise ValueError("Sparse hash values must be finite")


def transform_url_text(raw_url: str) -> UrlTextBundle:
    """Apply the shared app parser, lexical extractor, and privacy transform."""

    if not isinstance(raw_url, str):
        raise UrlTextNormalizationError("URL text must be a string")
    if len(raw_url) > MAX_URL_TEXT_INPUT_CHARACTERS:
        raise UrlTextNormalizationError("URL text exceeds the character bound")
    try:
        raw_bytes = raw_url.encode("utf-8")
    except UnicodeEncodeError as error:
        raise UrlTextNormalizationError("URL text has invalid encoding") from error
    if len(raw_bytes) > MAX_URL_TEXT_INPUT_BYTES:
        raise UrlTextNormalizationError("URL text exceeds the byte bound")
    try:
        normalized = PassiveUrlNormalizer().normalize(raw_url)
        features = LexicalUrlFeatureExtractor().extract(normalized)
        lexical_vector = LexicalUrlFeatureVectorBuilder().build(features)
    except ValueError as error:
        raise UrlTextNormalizationError(
            "URL text failed application parsing"
        ) from error

    shared_tail = _safe_tail(normalized)
    variants: dict[tuple[DomainRepresentation, SuffixMode], str] = {}
    for representation in DomainRepresentation:
        for suffix_mode in SuffixMode:
            host = _safe_host(normalized, representation, suffix_mode)
            authority = host
            if normalized.has_userinfo:
                authority = f"{USERINFO_PRESENT}@{authority}"
            if normalized.port is not None and _is_non_default_port(normalized):
                authority = f"{authority}:<NON_DEFAULT_PORT>"
            text = f"{normalized.scheme}://{authority}{shared_tail}"
            if len(text) > MAX_REPRESENTATION_CHARACTERS:
                raise UrlTextNormalizationError(
                    "Normalized representation exceeds bound"
                )
            variants[(representation, suffix_mode)] = text

    return UrlTextBundle(
        normalized=normalized,
        lexical_vector=lexical_vector,
        domain_preserving_suffix_text=variants[
            (DomainRepresentation.DOMAIN_TEXT_PRESERVING, SuffixMode.TEXT_RETAINED)
        ],
        domain_preserving_suffix_shape=variants[
            (
                DomainRepresentation.DOMAIN_TEXT_PRESERVING,
                SuffixMode.CATEGORY_SHAPE_ONLY,
            )
        ],
        domain_preserving_suffix_removed=variants[
            (
                DomainRepresentation.DOMAIN_TEXT_PRESERVING,
                SuffixMode.LEXICAL_IDENTITY_REMOVED,
            )
        ],
        domain_masked_suffix_text=variants[
            (DomainRepresentation.REGISTERED_DOMAIN_MASKED, SuffixMode.TEXT_RETAINED)
        ],
        domain_masked_suffix_shape=variants[
            (
                DomainRepresentation.REGISTERED_DOMAIN_MASKED,
                SuffixMode.CATEGORY_SHAPE_ONLY,
            )
        ],
        domain_masked_suffix_removed=variants[
            (
                DomainRepresentation.REGISTERED_DOMAIN_MASKED,
                SuffixMode.LEXICAL_IDENTITY_REMOVED,
            )
        ],
    )


def hash_normalized_text(text: str) -> SparseHashedVector:
    """Reproduce frozen X2B HashingVectorizer output without ML dependencies."""

    if not isinstance(text, str):
        raise UrlTextNormalizationError("Normalized URL text must be a string")
    if len(text) > MAX_REPRESENTATION_CHARACTERS:
        raise UrlTextNormalizationError("Normalized representation exceeds bound")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as error:
        raise UrlTextNormalizationError(
            "Normalized representation has invalid encoding"
        ) from error

    counts: Counter[int] = Counter()
    for ngram in _iter_character_ngrams(text):
        signed_hash = _murmurhash3_signed(ngram.encode("utf-8"), HASH_SEED)
        counts[abs(signed_hash) % HASH_DIMENSION] += 1
    if not counts:
        return SparseHashedVector(HASH_DIMENSION, (), ())

    norm = math.sqrt(math.fsum(count * count for count in counts.values()))
    indices = tuple(sorted(counts))
    values = tuple(_float32(counts[index] / norm) for index in indices)
    return SparseHashedVector(HASH_DIMENSION, indices, values)


def _character_ngrams(text: str) -> tuple[str, ...]:
    return tuple(_iter_character_ngrams(text))


def _iter_character_ngrams(text: str) -> Iterator[str]:
    normalized = _WHITE_SPACES.sub(" ", text)
    minimum, maximum = CHARACTER_NGRAM_RANGE
    for size in range(minimum, min(maximum + 1, len(normalized) + 1)):
        for index in range(len(normalized) - size + 1):
            yield normalized[index : index + size]


def _murmurhash3_signed(data: bytes, seed: int) -> int:
    """Return MurmurHash3 x86_32 with scikit-learn's signed convention."""

    value = seed & 0xFFFFFFFF
    length = len(data)
    block_end = length - (length % 4)
    for offset in range(0, block_end, 4):
        block = int.from_bytes(data[offset : offset + 4], "little")
        block = (block * 0xCC9E2D51) & 0xFFFFFFFF
        block = _rotate_left_32(block, 15)
        block = (block * 0x1B873593) & 0xFFFFFFFF
        value ^= block
        value = _rotate_left_32(value, 13)
        value = (value * 5 + 0xE6546B64) & 0xFFFFFFFF

    tail = data[block_end:]
    tail_value = 0
    if len(tail) == 3:
        tail_value ^= tail[2] << 16
    if len(tail) >= 2:
        tail_value ^= tail[1] << 8
    if tail:
        tail_value ^= tail[0]
        tail_value = (tail_value * 0xCC9E2D51) & 0xFFFFFFFF
        tail_value = _rotate_left_32(tail_value, 15)
        tail_value = (tail_value * 0x1B873593) & 0xFFFFFFFF
        value ^= tail_value

    value ^= length
    value ^= value >> 16
    value = (value * 0x85EBCA6B) & 0xFFFFFFFF
    value ^= value >> 13
    value = (value * 0xC2B2AE35) & 0xFFFFFFFF
    value ^= value >> 16
    return value if value < 0x80000000 else value - 0x100000000


def _rotate_left_32(value: int, count: int) -> int:
    return ((value << count) | (value >> (32 - count))) & 0xFFFFFFFF


def _float32(value: float) -> float:
    return cast(float, struct.unpack("<f", struct.pack("<f", value))[0])


def query_key_category(raw_key: str) -> QueryKeyCategory:
    """Map a query key to one reviewed category without retaining its spelling."""

    key = re.sub(r"[^a-z0-9_]+", "_", unquote(raw_key).casefold()).strip("_")
    for category, approved in _QUERY_KEYS.items():
        if key in approved:
            return category
    return QueryKeyCategory.UNKNOWN


def _safe_host(
    normalized: NormalizedUrl,
    representation: DomainRepresentation,
    suffix_mode: SuffixMode,
) -> str:
    if normalized.is_ip_address:
        return IPV4_HOST if normalized.ip_version == 4 else IPV6_HOST

    hostname_labels = normalized.hostname_ascii.split(".")
    suffix_labels = (
        normalized.public_suffix.split(".") if normalized.public_suffix else []
    )
    suffix_count = len(suffix_labels)
    identity_labels = (
        hostname_labels[:-suffix_count] if suffix_count else hostname_labels
    )

    if representation is DomainRepresentation.DOMAIN_TEXT_PRESERVING:
        leading = identity_labels
    else:
        registered_index = len(identity_labels) - 1
        leading = [
            (
                f"<REGISTERED_LABEL_{_length_bucket(label)}>"
                if index == registered_index
                else f"<SUBDOMAIN_LABEL_{_length_bucket(label)}>"
            )
            for index, label in enumerate(identity_labels)
        ]

    suffix = _safe_suffix(suffix_labels, suffix_mode)
    labels = [*leading, *suffix]
    return ".".join(labels) if labels else "<HOST_SHAPE_UNKNOWN>"


def _safe_suffix(labels: list[str], mode: SuffixMode) -> list[str]:
    if not labels:
        return ["<SUFFIX_NONE>"]
    if mode is SuffixMode.TEXT_RETAINED:
        return labels
    if mode is SuffixMode.LEXICAL_IDENTITY_REMOVED:
        return ["<SUFFIX_REMOVED>"]
    return [
        f"<SUFFIX_{_label_category(label)}_{_length_bucket(label)}>" for label in labels
    ]


def _label_category(label: str) -> str:
    if label.startswith("xn--"):
        return "IDN"
    if label.isalpha():
        return "ALPHA"
    if label.isdigit():
        return "NUMERIC"
    return "MIXED"


def _length_bucket(value: str) -> str:
    length = len(value)
    if length <= 3:
        return str(length)
    if length <= 7:
        return "4_7"
    if length <= 15:
        return "8_15"
    if length <= 31:
        return "16_31"
    return "32_63"


def _safe_tail(normalized: NormalizedUrl) -> str:
    path = _safe_path(normalized.path)
    query = _safe_query(normalized.query)
    fragment = f"#{FRAGMENT_PRESENT}" if normalized.fragment else ""
    return f"{path}{query}{fragment}"


def _safe_path(path: str) -> str:
    safe_segments = [_safe_path_segment(segment) for segment in path.split("/")]
    safe = "/".join(safe_segments)
    return safe if safe.startswith("/") else f"/{safe}"


def _safe_path_segment(segment: str) -> str:
    if not segment:
        return ""
    decoded = unquote(segment, errors="replace")
    if _EMBEDDED_URL.search(decoded) or _EMBEDDED_URL.search(segment):
        return EMBEDDED_URL
    value = _MALFORMED_PERCENT.sub("<MALFORMED_ENCODING>", decoded)
    value = _UUID.sub(UUID, value)
    value = _EMAIL.sub(EMAIL, value)
    value = _PHONE.sub(PHONE, value)
    value = _PRIVATE_NUMBER.sub(PRIVATE_ID, value)
    value = _EXPLICIT_TOKEN.sub(TOKEN, value)
    value = _TOKEN_CANDIDATE.sub(_replace_token_candidate, value)
    value = _LONG_NUMERIC.sub(NUMERIC_ID, value)
    value = _CODE.sub(CODE, value)
    return _redact_high_entropy_tokens(value)


def _replace_token_candidate(match: re.Match[str]) -> str:
    value = match.group(0)
    has_letter = any(character.isalpha() for character in value)
    has_digit = any(character.isdigit() for character in value)
    return TOKEN if has_letter and has_digit else value


def _redact_high_entropy_tokens(value: str) -> str:
    output: list[str] = []
    for token in _PATH_TOKEN.findall(value):
        if token.startswith("<") and token.endswith(">"):
            output.append(token)
            continue
        if token.isalnum() and _is_private_identifier(token):
            output.append(PRIVATE_ID)
        else:
            output.append(token.casefold())
    return "".join(output)


def _is_private_identifier(value: str) -> bool:
    if len(value) < 16:
        return False
    if value.isalpha() and len(value) < 32:
        return False
    frequencies = {
        character: value.casefold().count(character)
        for character in set(value.casefold())
    }
    entropy = -sum(
        (count / len(value)) * math.log2(count / len(value))
        for count in frequencies.values()
    )
    return entropy >= 3.25 or len(value) >= 32


def _safe_query(query: str) -> str:
    if not query:
        return ""
    try:
        pairs = parse_qsl(query, keep_blank_values=True, errors="replace")
    except ValueError as error:
        raise UrlTextNormalizationError("Query parsing failed safely") from error
    safe_pairs: list[str] = []
    for key, value in pairs:
        category = query_key_category(key)
        replacement = (
            EMBEDDED_URL
            if _EMBEDDED_URL.search(unquote(value, errors="replace"))
            else QUERY_VALUE
        )
        safe_pairs.append(f"<QUERY_KEY_{category.value}>={replacement}")
    if not safe_pairs:
        return f"?<QUERY_KEY_UNKNOWN>={QUERY_VALUE}"
    return "?" + "&".join(safe_pairs)


def _is_non_default_port(normalized: NormalizedUrl) -> bool:
    return not (
        (normalized.scheme == "http" and normalized.port == 80)
        or (normalized.scheme == "https" and normalized.port == 443)
    )

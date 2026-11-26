"""Deterministic sparse character hashing for normalized research URL text."""

from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass
from typing import Final

import numpy as np
from scipy.sparse import csr_matrix
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.utils import murmurhash3_32

CHARACTER_HASHING_VERSION: Final = "url-character-hashing-1.0.0"
CHARACTER_NGRAM_RANGE: Final = (3, 5)
SUPPORTED_HASH_DIMENSIONS: Final = (1 << 18, 1 << 19, 1 << 20)
DEFAULT_HASH_DIMENSION: Final = 1 << 20
HASH_SEED: Final = 0
ALTERNATE_SIGN: Final = False
SIGNED_HASHING: Final = False
L2_NORMALIZATION: Final = True
MAX_COLLISION_ANALYSIS_DOCUMENTS: Final = 20_000
MAX_COLLISION_ANALYSIS_NGRAMS: Final = 8_000_000


class CharacterHashingError(ValueError):
    """Safe error for an unsupported hashing request."""


@dataclass(frozen=True, slots=True)
class CollisionCapacity:
    dimension: int
    distinct_ngram_count: int
    occupied_bucket_count: int
    colliding_ngram_count: int
    collision_fraction: float
    estimated_matrix_nonzero_values: int
    estimated_csr_bytes: int


@dataclass(frozen=True, slots=True)
class CollisionAnalysis:
    document_count: int
    sampled_ngram_occurrences: int
    distinct_ngram_count: int
    truncated: bool
    elapsed_seconds: float
    capacities: tuple[CollisionCapacity, ...]
    vocabulary_persisted: bool = False


def character_vectorizer(*, dimension: int) -> HashingVectorizer:
    """Return the frozen, stateless character vectorizer."""

    if dimension not in SUPPORTED_HASH_DIMENSIONS:
        raise CharacterHashingError("Hash dimension is outside the approved set")
    return HashingVectorizer(
        analyzer="char",
        ngram_range=CHARACTER_NGRAM_RANGE,
        n_features=dimension,
        alternate_sign=ALTERNATE_SIGN,
        norm="l2",
        lowercase=False,
        dtype=np.float32,
    )


def hash_url_texts(texts: list[str] | tuple[str, ...], *, dimension: int) -> csr_matrix:
    """Hash already-normalized text; no fitting or vocabulary is created."""

    matrix = character_vectorizer(dimension=dimension).transform(texts)
    return matrix.tocsr()


def analyze_hash_capacity(
    texts: list[str] | tuple[str, ...],
    *,
    estimated_total_rows: int,
) -> CollisionAnalysis:
    """Estimate capacity from a bounded sample without persisting n-grams."""

    if estimated_total_rows < len(texts):
        raise CharacterHashingError("Estimated row count is smaller than the sample")
    if len(texts) > MAX_COLLISION_ANALYSIS_DOCUMENTS:
        raise CharacterHashingError("Collision sample exceeds its document bound")
    started = time.perf_counter()
    analyzer = character_vectorizer(dimension=DEFAULT_HASH_DIMENSION).build_analyzer()
    identities: dict[bytes, tuple[int, int, int]] = {}
    occurrences = 0
    truncated = False
    row_nonzero_totals = [0, 0, 0]
    processed_rows = 0
    for text in texts:
        row_buckets = [set[int]() for _ in SUPPORTED_HASH_DIMENSIONS]
        for ngram in analyzer(text):
            occurrences += 1
            if occurrences > MAX_COLLISION_ANALYSIS_NGRAMS:
                truncated = True
                break
            digest = hashlib.sha256(ngram.encode("utf-8")).digest()
            signed_hash = murmurhash3_32(ngram, seed=HASH_SEED, positive=False)
            unsigned_hash = signed_hash & 0xFFFFFFFF
            bucket_tuple = tuple(
                unsigned_hash % dimension for dimension in SUPPORTED_HASH_DIMENSIONS
            )
            identities.setdefault(digest, bucket_tuple)
            for index, bucket in enumerate(bucket_tuple):
                row_buckets[index].add(bucket)
        for index, row_bucket in enumerate(row_buckets):
            row_nonzero_totals[index] += len(row_bucket)
        processed_rows += 1
        if truncated:
            break

    distinct = len(identities)
    capacities: list[CollisionCapacity] = []
    analyzed_rows = processed_rows
    for index, dimension in enumerate(SUPPORTED_HASH_DIMENSIONS):
        occupied = len({buckets[index] for buckets in identities.values()})
        colliding = max(0, distinct - occupied)
        average_nnz = row_nonzero_totals[index] / max(1, analyzed_rows)
        estimated_nnz = round(average_nnz * estimated_total_rows)
        estimated_bytes = estimated_nnz * 8 + (estimated_total_rows + 1) * 4
        capacities.append(
            CollisionCapacity(
                dimension=dimension,
                distinct_ngram_count=distinct,
                occupied_bucket_count=occupied,
                colliding_ngram_count=colliding,
                collision_fraction=colliding / max(1, distinct),
                estimated_matrix_nonzero_values=estimated_nnz,
                estimated_csr_bytes=estimated_bytes,
            )
        )
    return CollisionAnalysis(
        document_count=analyzed_rows,
        sampled_ngram_occurrences=min(occurrences, MAX_COLLISION_ANALYSIS_NGRAMS),
        distinct_ngram_count=distinct,
        truncated=truncated,
        elapsed_seconds=time.perf_counter() - started,
        capacities=tuple(capacities),
    )

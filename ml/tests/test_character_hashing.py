"""Determinism and capacity tests for vocabulary-free character hashing."""

from __future__ import annotations

import numpy as np
import pytest

import security_analyzer_v1_ml.character_hashing as hashing
from security_analyzer_v1_ml.character_hashing import (
    SUPPORTED_HASH_DIMENSIONS,
    CharacterHashingError,
    analyze_hash_capacity,
    character_vectorizer,
    hash_url_texts,
)


def test_hashing_is_sparse_deterministic_bounded_and_l2_normalized() -> None:
    texts = ["https://example.com/help", "https://<IPV4_HOST>/<CODE>"]
    first = hash_url_texts(texts, dimension=1 << 18)
    second = hash_url_texts(texts, dimension=1 << 18)
    assert first.shape == (2, 1 << 18)
    assert first.dtype == np.float32
    assert (first != second).nnz == 0
    assert np.allclose(np.sqrt(first.multiply(first).sum(axis=1)), 1.0)
    assert character_vectorizer(dimension=1 << 18).alternate_sign is False
    with pytest.raises(CharacterHashingError, match="approved"):
        character_vectorizer(dimension=123)


def test_collision_analysis_covers_all_predeclared_dimensions() -> None:
    analysis = analyze_hash_capacity(
        ["https://example.com/help", "https://example.test/login"],
        estimated_total_rows=100,
    )
    assert (
        tuple(item.dimension for item in analysis.capacities)
        == SUPPORTED_HASH_DIMENSIONS
    )
    assert analysis.distinct_ngram_count > 0
    assert all(item.estimated_csr_bytes > 0 for item in analysis.capacities)
    assert analysis.vocabulary_persisted is False
    with pytest.raises(CharacterHashingError, match="smaller"):
        analyze_hash_capacity(["a", "b"], estimated_total_rows=1)


def test_collision_analysis_bounds_and_truncation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with pytest.raises(CharacterHashingError, match="document bound"):
        analyze_hash_capacity(["abc"] * 20_001, estimated_total_rows=20_001)
    monkeypatch.setattr(hashing, "MAX_COLLISION_ANALYSIS_NGRAMS", 2)
    analysis = analyze_hash_capacity(
        ["https://example.com/one", "https://example.test/two"],
        estimated_total_rows=20,
    )
    assert analysis.truncated is True
    assert analysis.document_count == 1
    assert analysis.sampled_ngram_occurrences == 2

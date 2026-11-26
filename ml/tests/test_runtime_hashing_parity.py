"""Cross-package parity for the frozen X2B URL-text representation."""

from __future__ import annotations

import numpy as np
from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    HASH_DIMENSION,
    hash_normalized_text,
    transform_url_text,
)
from sklearn.feature_extraction.text import HashingVectorizer

from security_analyzer_v1_ml.character_hashing import hash_url_texts
from security_analyzer_v1_ml.data import extract_feature_vector

INERT_URLS = (
    "https://example.com/help",
    "http://sub.example.org:8080/a//b?q=hello+world#section",
    "https://user@example.net/path/550e8400-e29b-41d4-a716-446655440000",
    "https://xn--bcher-kva.example/search?next=https%3A%2F%2Fexample.org",
    "https://192.0.2.4/code/123456",
)


def test_runtime_preprocessing_and_sparse_hash_match_research_reference() -> None:
    vectorizer = HashingVectorizer(
        analyzer="char",
        ngram_range=(3, 5),
        n_features=HASH_DIMENSION,
        alternate_sign=False,
        norm="l2",
        lowercase=False,
        dtype=np.float32,
    )
    for raw_url in INERT_URLS:
        runtime = transform_url_text(raw_url)
        research_normalized, research_features = extract_feature_vector(raw_url)

        assert runtime.normalized == research_normalized
        assert runtime.lexical_vector == research_features

        text = runtime.domain_preserving_suffix_text
        runtime_hash = hash_normalized_text(text)
        direct_reference = vectorizer.transform([text]).tocsr()
        project_reference = hash_url_texts((text,), dimension=HASH_DIMENSION)

        assert runtime_hash.indices == tuple(
            int(item) for item in direct_reference.indices
        )
        np.testing.assert_array_equal(
            direct_reference.indices, project_reference.indices
        )
        np.testing.assert_allclose(
            np.asarray(runtime_hash.values, dtype=np.float32),
            direct_reference.data,
            rtol=0,
            atol=0,
        )
        np.testing.assert_allclose(
            direct_reference.data,
            project_reference.data,
            rtol=0,
            atol=0,
        )


def test_zero_vector_matches_research_reference() -> None:
    runtime = hash_normalized_text("ab")
    reference = hash_url_texts(("ab",), dimension=HASH_DIMENSION)

    assert runtime.indices == ()
    assert runtime.values == ()
    assert reference.nnz == 0

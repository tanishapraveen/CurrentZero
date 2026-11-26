"""Temporary ownership, minimization, expiry, eviction, and concurrency tests."""

from concurrent.futures import ThreadPoolExecutor
from uuid import UUID

import pytest

from security_analyzer_v1.education.references import (
    SESSION_IDENTIFIER_PATTERN,
    AnalysisReferenceStore,
    DuplicateAnalysisReferenceError,
    InvalidTemporarySessionError,
    OversizedAnalysisSnapshotError,
    TrustedAnalysisSnapshot,
    minimize_analysis_result,
)
from security_analyzer_v1.schemas import UrlAnalysisRequest
from security_analyzer_v1.services import DevelopmentFixtureProvider

BASE_ID = UUID("00000000-0000-4000-8000-000000000041")


def _snapshot(analysis_id: UUID = BASE_ID) -> TrustedAnalysisSnapshot:
    provider = DevelopmentFixtureProvider(id_factory=lambda: analysis_id)
    return minimize_analysis_result(
        provider.analyze(UrlAnalysisRequest(url="https://example.com/private"))
    )


def test_session_identifiers_are_opaque_random_and_server_shaped() -> None:
    first = AnalysisReferenceStore.new_session_identifier()
    second = AnalysisReferenceStore.new_session_identifier()

    assert first != second
    assert SESSION_IDENTIFIER_PATTERN.fullmatch(first)
    assert SESSION_IDENTIFIER_PATTERN.fullmatch(second)


@pytest.mark.parametrize(
    ("ttl", "capacity", "maximum"),
    [(0, 1, 1), (1, 0, 1), (1, 1, 0)],
)
def test_store_requires_positive_limits(ttl: int, capacity: int, maximum: int) -> None:
    with pytest.raises(ValueError, match="limits must be positive"):
        AnalysisReferenceStore(
            ttl_seconds=ttl,
            capacity=capacity,
            max_snapshot_bytes=maximum,
        )


def test_reference_requires_same_session_without_revealing_other_owner() -> None:
    store = AnalysisReferenceStore()
    owner = store.new_session_identifier()
    other = store.new_session_identifier()
    snapshot = _snapshot()
    store.put(owner, snapshot)

    assert store.get(owner, BASE_ID) == snapshot
    assert store.get(other, BASE_ID) is None
    assert store.get(None, BASE_ID) is None
    assert store.get(owner, UUID(int=42)) is None


def test_store_retains_digest_not_full_session_identifier() -> None:
    store = AnalysisReferenceStore()
    owner = store.new_session_identifier()
    store.put(owner, _snapshot())

    assert owner not in repr(store.__dict__)


def test_unknown_or_malformed_session_is_replaced_not_adopted() -> None:
    store = AnalysisReferenceStore()
    invented = store.new_session_identifier()

    replacement = store.resolve_session(invented)

    assert replacement != invented
    assert store.is_valid_session_identifier(replacement)


def test_recognized_session_is_reused_for_later_analysis() -> None:
    store = AnalysisReferenceStore()
    owner = store.new_session_identifier()
    store.put(owner, _snapshot())

    assert store.resolve_session(owner) == owner


def test_expiration_is_fixed_and_cannot_resurrect() -> None:
    now = [100.0]
    store = AnalysisReferenceStore(ttl_seconds=30, clock=lambda: now[0])
    owner = store.new_session_identifier()
    store.put(owner, _snapshot())

    now[0] = 129.9
    assert store.get(owner, BASE_ID) is not None
    now[0] = 130.0
    assert store.get(owner, BASE_ID) is None
    now[0] = 100.0
    assert store.get(owner, BASE_ID) is None


def test_cleanup_reports_expired_entries() -> None:
    now = [10.0]
    store = AnalysisReferenceStore(ttl_seconds=5, clock=lambda: now[0])
    owner = store.new_session_identifier()
    store.put(owner, _snapshot())
    now[0] = 15.0

    assert store.cleanup() == 1
    assert store.cleanup() == 0


def test_capacity_uses_deterministic_fifo_eviction() -> None:
    store = AnalysisReferenceStore(capacity=2)
    owner = store.new_session_identifier()
    ids = [UUID(int=value) for value in (41, 42, 43)]
    for analysis_id in ids:
        store.put(owner, _snapshot(analysis_id))

    assert store.get(owner, ids[0]) is None
    assert store.get(owner, ids[1]) is not None
    assert store.get(owner, ids[2]) is not None
    assert len(store) == 2


def test_new_store_after_restart_has_no_references() -> None:
    owner = AnalysisReferenceStore.new_session_identifier()
    first_process = AnalysisReferenceStore()
    first_process.put(owner, _snapshot())

    restarted_process = AnalysisReferenceStore()

    assert restarted_process.get(owner, BASE_ID) is None


def test_snapshot_size_and_session_shape_are_enforced() -> None:
    owner = AnalysisReferenceStore.new_session_identifier()
    with pytest.raises(OversizedAnalysisSnapshotError):
        AnalysisReferenceStore(max_snapshot_bytes=32).put(owner, _snapshot())
    with pytest.raises(InvalidTemporarySessionError):
        AnalysisReferenceStore().put("predictable", _snapshot())


def test_active_reference_cannot_be_reassigned_or_overwritten() -> None:
    store = AnalysisReferenceStore()
    owner = store.new_session_identifier()
    store.put(owner, _snapshot())

    with pytest.raises(DuplicateAnalysisReferenceError):
        store.put(store.new_session_identifier(), _snapshot())


def test_retrieved_mutation_does_not_change_stored_snapshot() -> None:
    store = AnalysisReferenceStore()
    owner = store.new_session_identifier()
    store.put(owner, _snapshot())
    retrieved = store.get(owner, BASE_ID)
    assert retrieved is not None
    retrieved.recommended_action.steps.append("A caller-only mutation.")

    again = store.get(owner, BASE_ID)

    assert again is not None
    assert "A caller-only mutation." not in again.recommended_action.steps


def test_minimized_snapshot_omits_observed_values_and_raw_input() -> None:
    snapshot = _snapshot()
    serialized = snapshot.model_dump_json()

    assert "observed_value" not in serialized
    assert "https://example.com/private" not in serialized


def test_concurrent_writes_are_bounded_and_retrievable() -> None:
    store = AnalysisReferenceStore(capacity=100)
    owner = store.new_session_identifier()
    identifiers = [UUID(int=value) for value in range(1, 101)]

    with ThreadPoolExecutor(max_workers=8) as executor:
        list(executor.map(lambda item: store.put(owner, _snapshot(item)), identifiers))

    assert len(store) == 100
    assert all(store.get(owner, analysis_id) is not None for analysis_id in identifiers)

"""Minimized screenshot snapshot validation, ownership, expiry, and capacity."""

from uuid import uuid4

import pytest
from pydantic import ValidationError

from security_analyzer_v1.analysis.screenshot.schemas import ScreenshotAnalysisStatus
from security_analyzer_v1.analysis.screenshot.snapshot import (
    ScreenshotReferenceStore,
    TrustedScreenshotSnapshot,
)
from security_analyzer_v1.education.references import TrustedRequestedAction
from security_analyzer_v1.schemas import (
    RecommendedAction,
    RequestedActionType,
    Uncertainty,
)

OWNER = "A" * 43
OTHER_OWNER = "B" * 43


def _snapshot() -> TrustedScreenshotSnapshot:
    return TrustedScreenshotSnapshot(
        analysis_id=uuid4(),
        status=ScreenshotAnalysisStatus.INSUFFICIENT_EVIDENCE,
        risk=None,
        confidence=None,
        suspicious_evidence=(),
        protective_evidence=(),
        unavailable_checks=(),
        uncertainty=Uncertainty(
            summary="Not enough usable passive evidence.",
            factors=["Sender identity was not verified."],
        ),
        recommended_action=RecommendedAction(
            summary="Verify independently.",
            steps=["Use a known official route."],
        ),
        user_context_provided=False,
        qr_summaries=(),
        model_version="development-screenshot-decision-table-2.0.0",
        feature_schema_version="screenshot-features-2.0.0",
        policy_version="composition-policy-2.2.0",
    )


def test_snapshot_rejects_an_action_not_grounded_in_minimized_evidence() -> None:
    payload = _snapshot().model_dump(mode="json")
    payload["requested_actions"] = [
        TrustedRequestedAction(
            action_id="untrusted_action",
            action_type=RequestedActionType.OPEN_LINK,
            summary="Open the supplied link.",
            supporting_evidence_ids=("missing_evidence",),
        ).model_dump(mode="json")
    ]

    with pytest.raises(ValidationError, match="minimized evidence"):
        TrustedScreenshotSnapshot.model_validate(payload)


def test_reference_store_enforces_owner_duplicate_and_expiry() -> None:
    now = [100.0]
    store = ScreenshotReferenceStore(ttl_seconds=10, clock=lambda: now[0])
    snapshot = _snapshot()
    store.put(OWNER, snapshot)

    assert store.get(OWNER, snapshot.analysis_id) == snapshot
    assert store.get(OTHER_OWNER, snapshot.analysis_id) is None
    assert store.get(None, snapshot.analysis_id) is None
    assert store.get("invalid", snapshot.analysis_id) is None
    with pytest.raises(ValueError, match="already exists"):
        store.put(OWNER, snapshot)

    now[0] = 111.0
    assert store.get(OWNER, snapshot.analysis_id) is None


def test_reference_store_evicts_oldest_and_rejects_invalid_or_oversized_puts(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    store = ScreenshotReferenceStore(capacity=1)
    first = _snapshot()
    second = _snapshot()
    with pytest.raises(ValueError, match="invalid temporary session"):
        store.put("invalid", first)
    store.put(OWNER, first)
    store.put(OWNER, second)
    assert store.get(OWNER, first.analysis_id) is None
    assert store.get(OWNER, second.analysis_id) == second

    monkeypatch.setattr(
        "security_analyzer_v1.analysis.screenshot.snapshot.MAX_TRUSTED_SNAPSHOT_BYTES",
        1,
    )
    with pytest.raises(ValueError, match="exceeds"):
        store.put(OWNER, _snapshot())


def test_resolve_session_preserves_valid_candidate_and_generates_bounded_value() -> (
    None
):
    store = ScreenshotReferenceStore()

    assert store.resolve_session(OWNER) == OWNER
    generated = store.resolve_session(None)
    assert len(generated) == 43
    assert generated != OWNER

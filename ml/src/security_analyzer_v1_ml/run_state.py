"""Explicit operational guard around one-time final-test consumption."""

from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints
from security_analyzer_v1.modeling.json_io import (
    canonical_json_bytes,
    strict_json_loads,
)

NonBlank = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class FinalTestStateError(RuntimeError):
    """Raised when final-test consumption is absent, ambiguous, or repeated."""


class FinalTestRunState(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    state_version: str = "final-test-run-state-1.0.0"
    experiment_id: NonBlank
    split_digest: Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{64}$")]
    reason: NonBlank
    consumed_at: datetime


def consume_final_test(
    state_path: Path,
    *,
    experiment_id: str,
    split_digest: str,
    reason: str,
    allow_final_test: bool,
    clock: Callable[[], datetime] = lambda: datetime.now(UTC),
) -> FinalTestRunState:
    if not allow_final_test:
        raise FinalTestStateError("Final-test use requires an explicit override")
    if state_path.exists():
        raise FinalTestStateError("Final test was already consumed for this run")
    state = FinalTestRunState(
        experiment_id=experiment_id,
        split_digest=split_digest,
        reason=reason,
        consumed_at=clock(),
    )
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_bytes(canonical_json_bytes(state.model_dump(mode="json")))
    return state


def read_final_test_state(state_path: Path) -> FinalTestRunState | None:
    if not state_path.exists():
        return None
    try:
        return FinalTestRunState.model_validate(
            strict_json_loads(state_path.read_text(encoding="ascii"))
        )
    except ValueError as error:
        raise FinalTestStateError("Final-test run state is invalid") from error

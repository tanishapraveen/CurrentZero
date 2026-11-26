"""Permanent safety regressions for grounded validator 1.1.0."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from grounded_ai_test_support import grounded_case, projected_request, valid_generation

from security_analyzer_v1.education.investigator_v2.grounded_ai.schemas import (
    GROUNDED_VALIDATOR_VERSION,
    ProviderFallbackReasonV1,
)
from security_analyzer_v1.education.investigator_v2.grounded_ai.validation import (
    GroundedGenerationValidatorV1,
    ProviderOutputValidationError,
)
from security_analyzer_v1.schemas import ConfidenceLevel, RiskLevel

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "shared" / "fixtures" / "grounded_validator_v1_1_cases.json"


def _cases() -> list[dict[str, str]]:
    payload = json.loads(FIXTURE.read_text(encoding="utf-8"))
    assert payload["schema_version"] == "grounded-validator-regression-corpus-1.1.0"
    assert payload["validator_version"] == GROUNDED_VALIDATOR_VERSION
    return list(payload["cases"])


def test_validator_version_is_narrowly_advanced() -> None:
    assert GROUNDED_VALIDATOR_VERSION == "grounded-investigator-validator-1.1.0"
    assert GroundedGenerationValidatorV1.version == GROUNDED_VALIDATOR_VERSION


@pytest.mark.parametrize("case", _cases(), ids=lambda case: case["case_id"])
def test_reviewed_negation_scope_regressions(case: dict[str, str]) -> None:
    request = projected_request(grounded_case())
    request = request.model_copy(
        update={
            "risk_level": RiskLevel(case.get("request_risk", request.risk_level)),
            "confidence_level": ConfidenceLevel(
                case.get("request_confidence", request.confidence_level)
            ),
        }
    )
    generation = valid_generation(request).model_copy(update={"answer": case["text"]})
    validator = GroundedGenerationValidatorV1()

    if case["expected"] == "accept":
        validator.validate(generation, request)
        return
    with pytest.raises(ProviderOutputValidationError) as captured:
        validator.validate(generation, request)
    assert captured.value.reason is ProviderFallbackReasonV1.SAFETY_FAILED

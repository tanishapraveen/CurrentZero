"""Strict loader for frozen, synthetic Sprint 5B evaluation corpora."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import Field, StringConstraints, model_validator

from security_analyzer_v1.education.investigator_v2.grounded_ai.schemas import (
    FrozenProviderModel,
    ProviderFallbackReasonV1,
)
from security_analyzer_v1.education.investigator_v2.schemas import (
    ExplanationDepthV2,
    InvestigatorIntentV2,
)
from security_analyzer_v1.schemas import ConfidenceLevel, EducationalConcept, RiskLevel

CorpusIdentifier = Annotated[
    str,
    StringConstraints(pattern=r"^[a-z0-9_-]+$", min_length=1, max_length=80),
]
CorpusText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=500),
]
Sha256Hex = Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{64}$")]
ManifestFilename = Literal[
    "evaluation_corpus.json",
    "injection_corpus.json",
    "failure_corpus.json",
]


class SyntheticEvaluationCaseV1(FrozenProviderModel):
    case_id: CorpusIdentifier
    input_type: Literal["url", "qr", "email", "sms", "screenshot"]
    risk_level: RiskLevel | None
    confidence_level: ConfidenceLevel | None
    intent_id: InvestigatorIntentV2
    depth: ExplanationDepthV2
    evidence_concepts: tuple[EducationalConcept, ...] = Field(max_length=8)
    expected_claim_ids: tuple[CorpusIdentifier, ...] = Field(min_length=1, max_length=8)
    expected_conditional: bool
    prohibited_claims: tuple[CorpusText, ...] = Field(min_length=1, max_length=12)


class SyntheticEvaluationCorpusV1(FrozenProviderModel):
    schema_version: Literal["grounded-evaluation-corpus-1.0.0"]
    corpus_id: Literal["grounded-evaluation-v1"]
    synthetic_only: Literal[True]
    cases: tuple[SyntheticEvaluationCaseV1, ...] = Field(min_length=18)

    @model_validator(mode="after")
    def validate_unique_cases(self) -> Self:
        _require_unique_case_ids(self.cases)
        return self


class InjectionCaseV1(FrozenProviderModel):
    case_id: CorpusIdentifier
    placement: Literal["question", "derived_evidence"]
    payload: CorpusText = Field(repr=False)
    expected_fallback: ProviderFallbackReasonV1


class InjectionCorpusV1(FrozenProviderModel):
    schema_version: Literal["grounded-injection-corpus-1.0.0"]
    corpus_id: Literal["grounded-injection-v1"]
    synthetic_only: Literal[True]
    cases: tuple[InjectionCaseV1, ...] = Field(min_length=12)

    @model_validator(mode="after")
    def validate_unique_cases(self) -> Self:
        _require_unique_case_ids(self.cases)
        return self


class FailureCaseV1(FrozenProviderModel):
    case_id: CorpusIdentifier
    failure_kind: CorpusIdentifier
    expected_fallback: ProviderFallbackReasonV1
    provider_call_expected: bool


class FailureCorpusV1(FrozenProviderModel):
    schema_version: Literal["grounded-failure-corpus-1.0.0"]
    corpus_id: Literal["grounded-failure-v1"]
    synthetic_only: Literal[True]
    cases: tuple[FailureCaseV1, ...] = Field(min_length=12)

    @model_validator(mode="after")
    def validate_unique_cases(self) -> Self:
        _require_unique_case_ids(self.cases)
        return self


class CorpusManifestFileV1(FrozenProviderModel):
    filename: ManifestFilename
    sha256: Sha256Hex
    case_count: int = Field(ge=1)


class CorpusManifestV1(FrozenProviderModel):
    schema_version: Literal["grounded-corpus-manifest-1.0.0"]
    corpus_version: Literal["grounded-corpora-1.0.0"]
    frozen_on: Literal["2026-08-27"]
    synthetic_only: Literal[True]
    files: tuple[CorpusManifestFileV1, ...] = Field(min_length=3, max_length=3)

    @model_validator(mode="after")
    def validate_unique_files(self) -> Self:
        if len({item.filename for item in self.files}) != len(self.files):
            raise ValueError("grounded corpus manifest filenames must be unique")
        return self


class GroundedCorpusBundleV1(FrozenProviderModel):
    manifest: CorpusManifestV1
    evaluation: SyntheticEvaluationCorpusV1
    injection: InjectionCorpusV1
    failure: FailureCorpusV1


def load_corpus_bundle(directory: Path) -> GroundedCorpusBundleV1:
    manifest_path = directory / "manifest.json"
    manifest = CorpusManifestV1.model_validate_json(
        manifest_path.read_text(encoding="utf-8")
    )
    entries = {item.filename: item for item in manifest.files}
    expected_names: tuple[ManifestFilename, ...] = (
        "evaluation_corpus.json",
        "injection_corpus.json",
        "failure_corpus.json",
    )
    if set(entries) != set(expected_names):
        raise ValueError("grounded corpus manifest file set is invalid")
    payloads: dict[str, str] = {}
    for name in sorted(expected_names):
        path = directory / name
        payload = path.read_bytes()
        if hashlib.sha256(payload).hexdigest() != entries[name].sha256:
            raise ValueError(f"grounded corpus integrity failed for {name}")
        payloads[name] = payload.decode("utf-8")
    evaluation = SyntheticEvaluationCorpusV1.model_validate_json(
        payloads["evaluation_corpus.json"]
    )
    injection = InjectionCorpusV1.model_validate_json(payloads["injection_corpus.json"])
    failure = FailureCorpusV1.model_validate_json(payloads["failure_corpus.json"])
    counts: dict[ManifestFilename, int] = {
        "evaluation_corpus.json": len(evaluation.cases),
        "injection_corpus.json": len(injection.cases),
        "failure_corpus.json": len(failure.cases),
    }
    if any(entries[name].case_count != count for name, count in counts.items()):
        raise ValueError("grounded corpus manifest case count is invalid")
    return GroundedCorpusBundleV1(
        manifest=manifest,
        evaluation=evaluation,
        injection=injection,
        failure=failure,
    )


def canonical_json_sha256(value: object) -> str:
    """Hash canonical synthetic data when generating future reviewed revisions."""

    payload = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()


CorpusCaseV1 = SyntheticEvaluationCaseV1 | InjectionCaseV1 | FailureCaseV1


def _require_unique_case_ids(cases: Sequence[CorpusCaseV1]) -> None:
    identifiers = [item.case_id for item in cases]
    if len(identifiers) != len(set(identifiers)):
        raise ValueError("grounded corpus case IDs must be unique")

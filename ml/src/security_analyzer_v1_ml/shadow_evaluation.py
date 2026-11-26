"""Offline-only Sprint 3C-B evaluation and aggregate metric calculation."""

from __future__ import annotations

import math
import time
from collections import Counter
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Final, cast

import numpy as np
from numpy.typing import NDArray
from security_analyzer_v1.analysis.url.dark_empirical import (
    DarkEmpiricalDiagnostic,
    DarkEmpiricalUrlAnalysisService,
)
from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    UrlTextNormalizationError,
    hash_normalized_text,
    transform_url_text,
)
from security_analyzer_v1.analysis.url.service import PassiveUrlAnalysisService
from security_analyzer_v1.modeling.empirical_artifacts import (
    LoadedEmpiricalArtifact,
    LocalEmpiricalArtifactRegistry,
)
from security_analyzer_v1.modeling.empirical_inference import (
    MAX_EMPIRICAL_INFERENCE_SECONDS,
    ResearchEmpiricalInferenceService,
    _calibrate,
    _float32_sigmoid,
    _float32_sparse_dot,
)
from security_analyzer_v1.modeling.empirical_signal import (
    EmpiricalInferenceStatus,
    EmpiricalLimitationId,
    EmpiricalProvenanceStatus,
    EmpiricalResearchSignal,
)
from security_analyzer_v1.schemas import (
    AnalysisResult,
    ConfidenceLevel,
    RiskLevel,
    UrlAnalysisRequest,
)

from security_analyzer_v1_ml.b1_materialization import (
    B1_THRESHOLD,
    PartitionScores,
    _calibration_metrics,
    _validation_metrics,
)
from security_analyzer_v1_ml.shadow_corpus import (
    AuthoredCase,
    PrivateValidationCorpus,
)
from security_analyzer_v1_ml.shadow_outcomes import (
    ReconstructedDeterministicResult,
    ShadowBandOutcome,
    ShadowDecision,
    classify_shadow,
    reconstruct_deterministic,
)
from security_analyzer_v1_ml.shadow_protocol import (
    EXPECTED_ARTIFACT_ID,
    EXPECTED_MANIFEST_SHA256,
    EXPECTED_VALIDATION_ROWS,
    ShadowProtocol,
)

PRIVATE_ARTIFACT_ROOT: Final = Path("ml/artifacts/private")
PRIVATE_MANIFEST_RELATIVE_PATH: Final = f"{EXPECTED_ARTIFACT_ID}/manifest.json"
X2B_RECONSTRUCTION_PROTOCOL: Final = Path(
    "ml/configs/x2b_b1_reconstruction_protocol.json"
)


class ShadowEvaluationError(RuntimeError):
    """A typed infrastructure, parity, accounting, or privacy gate failure."""


@dataclass(slots=True)
class ArtifactLifecycleCounters:
    successful_load_count: int = 0
    artifact_validation_count: int = 0
    artifact_file_open_count: int = 0
    inference_count: int = 0


@dataclass(frozen=True, slots=True)
class LoadedShadowArtifact:
    package: LoadedEmpiricalArtifact
    raw_service: ResearchEmpiricalInferenceService
    normalized_service: PrivateNormalizedInferenceService
    counters: ArtifactLifecycleCounters


class PrivateNormalizedInferenceService:
    """Score the already-approved normalized representation without raw URL claims."""

    def __init__(
        self,
        package: LoadedEmpiricalArtifact,
        counters: ArtifactLifecycleCounters,
        *,
        clock: Callable[[], float] = time.perf_counter,
    ) -> None:
        self._package = package
        self._counters = counters
        self._clock = clock

    def infer(self, privacy_normalized_text: str) -> EmpiricalResearchSignal:
        self._counters.inference_count += 1
        started = self._clock()
        try:
            vector = hash_normalized_text(privacy_normalized_text)
            score = _float32_sparse_dot(
                self._package.model.intercept,
                self._package.coefficients,
                vector.indices,
                vector.values,
            )
            probability = _float32_sigmoid(score)
            calibrated = _calibrate(probability, self._package)
        except UrlTextNormalizationError:
            return EmpiricalResearchSignal.unavailable(
                EmpiricalInferenceStatus.PREPROCESSING_REJECTED,
                duration_ms=_duration_ms(started, self._clock()),
            )
        except Exception:
            return EmpiricalResearchSignal.unavailable(
                EmpiricalInferenceStatus.INFERENCE_FAILED,
                duration_ms=_duration_ms(started, self._clock()),
            )
        duration_ms = _duration_ms(started, self._clock())
        if duration_ms > MAX_EMPIRICAL_INFERENCE_SECONDS * 1000:
            return EmpiricalResearchSignal.unavailable(
                EmpiricalInferenceStatus.TIME_BUDGET_EXCEEDED,
                duration_ms=duration_ms,
            )
        return _available_signal(
            package=self._package,
            score=score,
            probability=probability,
            calibrated=calibrated,
            duration_ms=duration_ms,
        )


class _CountingRawInferenceService:
    def __init__(
        self,
        base: ResearchEmpiricalInferenceService,
        counters: ArtifactLifecycleCounters,
    ) -> None:
        self._base = base
        self._counters = counters

    def infer(self, raw_url: str) -> EmpiricalResearchSignal:
        self._counters.inference_count += 1
        return self._base.infer(raw_url)


class _RecordingBase:
    def __init__(self) -> None:
        self._base = PassiveUrlAnalysisService()
        self.last_result: AnalysisResult | None = None

    def analyze(self, request: UrlAnalysisRequest) -> AnalysisResult:
        result = self._base.analyze(request)
        self.last_result = result
        return result


class _RecordingSink:
    def __init__(self) -> None:
        self.items: list[DarkEmpiricalDiagnostic] = []

    def record(self, diagnostic: DarkEmpiricalDiagnostic) -> None:
        self.items.append(diagnostic)


@dataclass(slots=True)
class ShadowAggregate:
    total: int = 0
    evaluated: int = 0
    failures: int = 0
    unavailable: int = 0
    preservation: int = 0
    escalation: int = 0
    confidence_reductions: int = 0
    public_equivalent: int = 0
    outcomes: Counter[str] = field(default_factory=Counter)
    relationships: Counter[str] = field(default_factory=Counter)
    failure_statuses: Counter[str] = field(default_factory=Counter)
    sources: list[str] = field(default_factory=list, repr=False)
    labels: list[int] = field(default_factory=list, repr=False)
    probabilities: list[float] = field(default_factory=list, repr=False)
    calibrated_probabilities: list[float] = field(default_factory=list, repr=False)
    deterministic_risks: list[str] = field(default_factory=list, repr=False)
    shadow_risks: list[str] = field(default_factory=list, repr=False)
    threshold_states: list[bool] = field(default_factory=list, repr=False)

    def add_private(
        self,
        *,
        source: str,
        label: int,
        signal: EmpiricalResearchSignal,
        decision: ShadowDecision,
    ) -> None:
        self.total += 1
        self.outcomes[decision.outcome.value] += 1
        self.relationships[decision.relationship.value] += 1
        if decision.failure_status is not None:
            self.failures += int(decision.outcome is ShadowBandOutcome.ARTIFACT_FAILURE)
            self.unavailable += int(
                decision.outcome is ShadowBandOutcome.EMPIRICAL_UNAVAILABLE
            )
            self.failure_statuses[decision.failure_status.value] += 1
            return
        if (
            signal.uncalibrated_probability is None
            or signal.calibrated_probability is None
        ):
            raise ShadowEvaluationError("Available signal lost numeric aggregate data")
        self.evaluated += 1
        preserved = decision.deterministic_risk is decision.shadow_risk
        self.preservation += int(preserved)
        self.escalation += int(not preserved)
        self.confidence_reductions += int(
            decision.deterministic_confidence is not decision.shadow_confidence
        )
        self.sources.append(source)
        self.labels.append(label)
        self.probabilities.append(signal.uncalibrated_probability)
        self.calibrated_probabilities.append(signal.calibrated_probability)
        self.deterministic_risks.append(decision.deterministic_risk.value)
        self.shadow_risks.append(decision.shadow_risk.value)
        if decision.threshold_triggered is None:
            raise ShadowEvaluationError("Available decision lost threshold state")
        self.threshold_states.append(decision.threshold_triggered)


def load_shadow_artifact(repository_root: Path) -> LoadedShadowArtifact:
    """Validate the canonical B1 package exactly once for this process."""

    root = repository_root.resolve(strict=True)
    counters = ArtifactLifecycleCounters()
    registry = LocalEmpiricalArtifactRegistry(
        artifact_root=root / PRIVATE_ARTIFACT_ROOT
    )
    package = registry.load_research(
        manifest_relative_path=PRIVATE_MANIFEST_RELATIVE_PATH,
        expected_manifest_sha256=EXPECTED_MANIFEST_SHA256,
    )
    counters.successful_load_count = 1
    counters.artifact_validation_count = 1
    # The fail-closed registry performs one bounded read for the manifest and
    # one for every manifest-declared payload. It performs no lazy file reads.
    counters.artifact_file_open_count = 1 + len(package.manifest.files)
    if package.manifest.artifact_id != EXPECTED_ARTIFACT_ID:
        raise ShadowEvaluationError("Loaded artifact identity changed")
    return LoadedShadowArtifact(
        package=package,
        raw_service=ResearchEmpiricalInferenceService(package),
        normalized_service=PrivateNormalizedInferenceService(package, counters),
        counters=counters,
    )


def validate_truth_table() -> dict[str, Any]:
    """Exercise 3 risks x 3 confidences x 4 empirical states."""

    count = 0
    for risk in RiskLevel:
        for confidence in ConfidenceLevel:
            deterministic = ReconstructedDeterministicResult(
                risk=risk,
                confidence=confidence,
                triggered_rules=(),
                medium_or_high_indicator=False,
                low_indicator=False,
            )
            for state, signal in (
                ("available_negative", _synthetic_signal(False)),
                ("available_positive", _synthetic_signal(True)),
                (
                    "unavailable",
                    EmpiricalResearchSignal.unavailable(
                        EmpiricalInferenceStatus.PREPROCESSING_REJECTED
                    ),
                ),
                (
                    "artifact_failure",
                    EmpiricalResearchSignal.unavailable(
                        EmpiricalInferenceStatus.ARTIFACT_INVALID
                    ),
                ),
            ):
                observed = classify_shadow(
                    deterministic=deterministic,
                    signal=signal,
                )
                _assert_truth_table_case(risk, confidence, state, observed)
                count += 1
    if count != 36:
        raise ShadowEvaluationError("Truth-table accounting changed")
    return {"combinations": count, "status": "PASS"}


def evaluate_authored_cases(
    cases: tuple[AuthoredCase, ...], loaded: LoadedShadowArtifact
) -> dict[str, Any]:
    """Run live passive analysis and prove dark wrapper result identity."""

    outcome_counts: Counter[str] = Counter()
    family_counts: Counter[str] = Counter()
    risk_counts: Counter[str] = Counter()
    for case in cases:
        request = UrlAnalysisRequest(url=case.raw_url)
        base = _RecordingBase()
        sink = _RecordingSink()
        wrapped = DarkEmpiricalUrlAnalysisService(
            base=base,
            empirical=_CountingRawInferenceService(loaded.raw_service, loaded.counters),
            sink=sink,
        )
        actual = wrapped.analyze(request)
        expected = base.last_result
        if expected is None or actual is not expected:
            raise ShadowEvaluationError("Authored public result identity changed")
        if actual.model_dump_json() != expected.model_dump_json():
            raise ShadowEvaluationError("Authored public result bytes changed")
        if actual.risk is None or actual.confidence is None or len(sink.items) != 1:
            raise ShadowEvaluationError("Authored analysis result is incomplete")
        vector = transform_url_text(case.raw_url).lexical_vector
        reconstructed = reconstruct_deterministic(vector)
        if (
            reconstructed.risk is not actual.risk.level
            or reconstructed.confidence is not actual.confidence.level
        ):
            raise ShadowEvaluationError("Vector/live deterministic parity failed")
        diagnostic = sink.items[0]
        if not diagnostic.available or diagnostic.threshold_triggered is None:
            raise ShadowEvaluationError("Authored empirical inference unavailable")
        # Classification uses the captured threshold and a typed synthetic
        # signal so an authored probability is not persisted in the aggregate.
        classified = classify_shadow(
            deterministic=reconstructed,
            signal=_synthetic_signal(diagnostic.threshold_triggered),
            known_synthetic=True,
        )
        outcome_counts[classified.outcome.value] += 1
        family_counts[case.family_id] += 1
        risk_counts[actual.risk.level.value] += 1
    return {
        "case_count": len(cases),
        "public_result_equivalence_count": len(cases),
        "public_result_equivalence": True,
        "vector_risk_and_confidence_parity": True,
        "network_contact": False,
        "accuracy_metrics_included": False,
        "family_counts": dict(sorted(family_counts.items())),
        "deterministic_risk_counts": dict(sorted(risk_counts.items())),
        "shadow_band_outcomes": dict(sorted(outcome_counts.items())),
    }


def evaluate_private_validation(
    corpus: PrivateValidationCorpus,
    loaded: LoadedShadowArtifact,
) -> tuple[ShadowAggregate, dict[str, Any]]:
    """Consume the complete frozen validation stream once without row output."""

    aggregate = ShadowAggregate()
    for row in corpus.stream_once():
        deterministic = reconstruct_deterministic(row.vector)
        signal = loaded.normalized_service.infer(row.privacy_normalized_text)
        decision = classify_shadow(deterministic=deterministic, signal=signal)
        aggregate.add_private(
            source=row.source,
            label=row.label,
            signal=signal,
            decision=decision,
        )
    if aggregate.total != EXPECTED_VALIDATION_ROWS:
        raise ShadowEvaluationError("Private final accounting is incomplete")
    accounted = aggregate.evaluated + aggregate.failures + aggregate.unavailable
    if accounted != EXPECTED_VALIDATION_ROWS:
        raise ShadowEvaluationError("Each private row was not accounted once")
    metrics = build_development_shadow_metrics(aggregate)
    return aggregate, metrics


def build_development_shadow_metrics(aggregate: ShadowAggregate) -> dict[str, Any]:
    if aggregate.evaluated != EXPECTED_VALIDATION_ROWS:
        raise ShadowEvaluationError("Development metrics require complete inference")
    labels = np.asarray(aggregate.labels, dtype=np.int64)
    probabilities = np.asarray(aggregate.probabilities, dtype=np.float64)
    calibrated = np.asarray(aggregate.calibrated_probabilities, dtype=np.float64)
    sources = np.asarray(aggregate.sources)
    deterministic = np.asarray(aggregate.deterministic_risks)
    shadow = np.asarray(aggregate.shadow_risks)
    thresholds = np.asarray(aggregate.threshold_states, dtype=np.bool_)

    base_scores = PartitionScores(
        record_ids=(),
        sources=tuple(aggregate.sources),
        labels=labels,
        probabilities=probabilities,
    )
    b1_validation = _validation_metrics(base_scores)
    b1_calibration = _calibration_metrics(base_scores, calibrated)
    strata = {
        "overall": _policy_metrics(labels, deterministic, shadow, thresholds),
        "phiusiil-non-final": _policy_metrics(
            labels[sources == "phiusiil-non-final"],
            deterministic[sources == "phiusiil-non-final"],
            shadow[sources == "phiusiil-non-final"],
            thresholds[sources == "phiusiil-non-final"],
        ),
        "phreshphish-train": _policy_metrics(
            labels[sources == "phreshphish-train"],
            deterministic[sources == "phreshphish-train"],
            shadow[sources == "phreshphish-train"],
            thresholds[sources == "phreshphish-train"],
        ),
    }
    transitions = _paired_transitions(labels, deterministic, shadow)
    return {
        "classification": "DEVELOPMENT SHADOW METRICS",
        "accounting": {
            "total": aggregate.total,
            "evaluated": aggregate.evaluated,
            "unavailable": aggregate.unavailable,
            "artifact_failures": aggregate.failures,
        },
        "policy_behavior": {
            "preservation_count": aggregate.preservation,
            "preservation_rate": _ratio(aggregate.preservation, aggregate.total),
            "escalation_count": aggregate.escalation,
            "escalation_rate": _ratio(aggregate.escalation, aggregate.total),
            "confidence_reduction_count": aggregate.confidence_reductions,
            "confidence_reduction_rate": _ratio(
                aggregate.confidence_reductions, aggregate.total
            ),
            "shadow_band_outcomes": dict(sorted(aggregate.outcomes.items())),
            "relationships": dict(sorted(aggregate.relationships.items())),
            "failure_statuses": dict(sorted(aggregate.failure_statuses.items())),
        },
        "policy_metrics": strata,
        "paired_confusion_transitions": transitions,
        "b1": {
            "validation": b1_validation,
            "calibration": b1_calibration,
        },
    }


def evaluate_policy_gates(
    metrics: Mapping[str, Any], protocol: ShadowProtocol
) -> dict[str, Any]:
    gates = protocol.gates
    policy = cast(Mapping[str, Any], metrics["policy_metrics"])
    overall = cast(Mapping[str, Any], policy["overall"])
    source_sections = [
        cast(Mapping[str, Any], policy[source])
        for source in ("phiusiil-non-final", "phreshphish-train")
    ]
    b1 = cast(Mapping[str, Any], metrics["b1"])
    calibration = cast(Mapping[str, Any], b1["calibration"])
    support_minimum = int(gates["minimum_labeled_support_per_escalation_branch"])
    support_ok = all(
        int(overall[key]) >= support_minimum
        for key in ("low_to_caution_count", "caution_to_high_count")
    )
    checks = {
        "overall_concern_fpr_increase": _pp(overall, "concern_fpr_change")
        <= float(gates["overall_benign_concern_fpr_increase_max_percentage_points"]),
        "source_concern_fpr_increase": all(
            _pp(section, "concern_fpr_change")
            <= float(
                gates["each_source_benign_concern_fpr_increase_max_percentage_points"]
            )
            for section in source_sections
        ),
        "overall_high_fpr_increase": _pp(overall, "high_fpr_change")
        <= float(gates["overall_benign_high_fpr_increase_max_percentage_points"]),
        "source_high_fpr_increase": all(
            _pp(section, "high_fpr_change")
            <= float(
                gates["each_source_benign_high_fpr_increase_max_percentage_points"]
            )
            for section in source_sections
        ),
        "low_to_caution_precision": float(overall["low_to_caution_precision"])
        >= float(gates["low_to_caution_precision_minimum"]),
        "caution_to_high_precision": float(overall["caution_to_high_precision"])
        >= float(gates["caution_to_high_precision_minimum"]),
        "b1_negative_caution_phishing": float(
            overall["b1_negative_caution_phishing_rate"]
        )
        <= float(gates["b1_negative_caution_phishing_rate_maximum"]),
        "b1_negative_high_phishing": float(overall["b1_negative_high_phishing_rate"])
        <= float(gates["b1_negative_high_phishing_rate_maximum"]),
        "minimum_escalation_support": support_ok,
        "overall_ece": _ece(calibration, "overall")
        <= float(gates["overall_ece_maximum"]),
        "each_source_ece": all(
            _ece(calibration, source) <= float(gates["each_source_ece_maximum"])
            for source in ("phiusiil-non-final", "phreshphish-train")
        ),
        "large_calibration_bins": _large_bins_pass(calibration, gates),
    }
    if not support_ok:
        outcome = "ROLE_B_SHADOW_EVIDENCE_INSUFFICIENT"
    elif all(checks.values()):
        outcome = "ROLE_B_SHADOW_POLICY_PASS"
    else:
        outcome = "ROLE_B_SHADOW_POLICY_FAIL"
    return {
        "classification": "SHADOW POLICY VALIDATION GATES",
        "checks": checks,
        "outcome": outcome,
        "level_2_ready": False,
        "qualifier": (
            "Independent or prospective confirmation is still required before "
            "controlled Level-2 beta activation."
        ),
    }


def verify_x2b_metric_reproduction(
    metrics: Mapping[str, Any], reconstruction_protocol: Mapping[str, Any]
) -> dict[str, Any]:
    """Reproduce validation metrics without misusing calibration-partition targets."""

    targets = cast(Mapping[str, Any], reconstruction_protocol["metric_parity_targets"])
    b1 = cast(Mapping[str, Any], metrics["b1"])
    observed_validation = cast(Mapping[str, Any], b1["validation"])
    validation_target = cast(Mapping[str, Any], targets["validation"])
    failures: list[str] = []
    _compare_metric_group(
        observed_validation["pooled"], validation_target["pooled"], failures, "pooled"
    )
    for source in ("phiusiil-non-final", "phreshphish-train"):
        _compare_metric_group(
            cast(Mapping[str, Any], observed_validation["per_source"])[source],
            cast(Mapping[str, Any], validation_target["per_source"])[source],
            failures,
            source,
        )
    return {
        "status": "PASS" if not failures else "FAIL",
        "failures": failures,
        "threshold_unchanged": B1_THRESHOLD,
        "reproduced_scope": "frozen_validation_partition_metrics",
        "calibration_reference_scope": (
            "The frozen X2B calibration targets were measured on the separate "
            "calibration partition and are not compared with validation-partition "
            "Brier, log-loss, or ECE."
        ),
    }


def _policy_metrics(
    labels: NDArray[np.int64],
    deterministic: NDArray[np.str_],
    shadow: NDArray[np.str_],
    thresholds: NDArray[np.bool_],
) -> dict[str, Any]:
    benign = labels == 0
    phishing = labels == 1
    det_concern = deterministic != RiskLevel.LOW_RISK.value
    shadow_concern = shadow != RiskLevel.LOW_RISK.value
    det_high = deterministic == RiskLevel.HIGH_RISK.value
    shadow_high = shadow == RiskLevel.HIGH_RISK.value
    low_raise = (deterministic == RiskLevel.LOW_RISK.value) & (
        shadow == RiskLevel.CAUTION.value
    )
    caution_raise = (deterministic == RiskLevel.CAUTION.value) & (
        shadow == RiskLevel.HIGH_RISK.value
    )
    caution_phishing = (deterministic == RiskLevel.CAUTION.value) & phishing
    high_phishing = (deterministic == RiskLevel.HIGH_RISK.value) & phishing
    result: dict[str, Any] = {
        "support": len(labels),
        "deterministic_concern_fpr": _mask_rate(det_concern, benign),
        "shadow_concern_fpr": _mask_rate(shadow_concern, benign),
        "deterministic_high_fpr": _mask_rate(det_high, benign),
        "shadow_high_fpr": _mask_rate(shadow_high, benign),
        "deterministic_concern_recall": _mask_rate(det_concern, phishing),
        "shadow_concern_recall": _mask_rate(shadow_concern, phishing),
        "deterministic_high_recall": _mask_rate(det_high, phishing),
        "shadow_high_recall": _mask_rate(shadow_high, phishing),
        "low_to_caution_count": int(np.sum(low_raise)),
        "low_to_caution_precision": _mask_rate(phishing, low_raise),
        "caution_to_high_count": int(np.sum(caution_raise)),
        "caution_to_high_precision": _mask_rate(phishing, caution_raise),
        "b1_negative_caution_phishing_count": int(
            np.sum(caution_phishing & ~thresholds)
        ),
        "b1_negative_caution_phishing_rate": _mask_rate(~thresholds, caution_phishing),
        "b1_negative_high_phishing_count": int(np.sum(high_phishing & ~thresholds)),
        "b1_negative_high_phishing_rate": _mask_rate(~thresholds, high_phishing),
    }
    result["concern_fpr_change"] = float(result["shadow_concern_fpr"]) - float(
        result["deterministic_concern_fpr"]
    )
    result["high_fpr_change"] = float(result["shadow_high_fpr"]) - float(
        result["deterministic_high_fpr"]
    )
    result["concern_recall_change"] = float(result["shadow_concern_recall"]) - float(
        result["deterministic_concern_recall"]
    )
    result["high_recall_change"] = float(result["shadow_high_recall"]) - float(
        result["deterministic_high_recall"]
    )
    result["wilson_95"] = {
        "low_to_caution_precision": _wilson(
            int(np.sum(low_raise & phishing)), int(np.sum(low_raise))
        ),
        "caution_to_high_precision": _wilson(
            int(np.sum(caution_raise & phishing)), int(np.sum(caution_raise))
        ),
    }
    return result


def _paired_transitions(
    labels: NDArray[np.int64],
    deterministic: NDArray[np.str_],
    shadow: NDArray[np.str_],
) -> dict[str, int]:
    counts: Counter[str] = Counter()
    for label, before, after in zip(labels, deterministic, shadow, strict=True):
        counts[f"label_{int(label)}:{before}->{after}"] += 1
    return dict(sorted(counts.items()))


def _assert_truth_table_case(
    risk: RiskLevel,
    confidence: ConfidenceLevel,
    state: str,
    observed: ShadowDecision,
) -> None:
    if state in {"unavailable", "artifact_failure"}:
        if (
            observed.shadow_risk is not risk
            or observed.shadow_confidence is not confidence
        ):
            raise ShadowEvaluationError("Unavailable truth-table preservation failed")
        return
    positive = state == "available_positive"
    expected_risk = risk
    expected_confidence = confidence
    if positive and risk is RiskLevel.LOW_RISK:
        expected_risk = RiskLevel.CAUTION
        expected_confidence = _reduced(confidence)
    elif positive and risk is RiskLevel.CAUTION:
        expected_risk = RiskLevel.HIGH_RISK
    elif not positive and risk in {RiskLevel.CAUTION, RiskLevel.HIGH_RISK}:
        expected_confidence = _reduced(confidence)
    if (
        observed.shadow_risk is not expected_risk
        or observed.shadow_confidence is not expected_confidence
    ):
        raise ShadowEvaluationError("Available truth-table behavior changed")


def _synthetic_signal(triggered: bool) -> EmpiricalResearchSignal:
    probability = B1_THRESHOLD if triggered else max(0.0, B1_THRESHOLD - 0.1)
    return EmpiricalResearchSignal(
        available=True,
        artifact_id=EXPECTED_ARTIFACT_ID,
        artifact_version="1.0.0-research.1",
        preprocessing_version="url-text-normalized-1.0.0",
        feature_representation_version="url-character-hashing-1.0.0",
        calibration_version="x2b-b1-probability-calibration-1.0.0",
        linear_decision_score=0.0,
        uncalibrated_probability=probability,
        calibrated_probability=probability,
        operating_threshold=B1_THRESHOLD,
        threshold_triggered=triggered,
        inference_status=EmpiricalInferenceStatus.AVAILABLE,
        inference_duration_ms=0.0,
        limitation_ids=(EmpiricalLimitationId.RESEARCH_ONLY,),
        provenance_status=EmpiricalProvenanceStatus.VERIFIED_RESEARCH,
    )


def _available_signal(
    *,
    package: LoadedEmpiricalArtifact,
    score: float,
    probability: float,
    calibrated: float,
    duration_ms: float,
) -> EmpiricalResearchSignal:
    return EmpiricalResearchSignal(
        available=True,
        artifact_id=package.manifest.artifact_id,
        artifact_version=package.manifest.artifact_version,
        preprocessing_version=package.manifest.preprocessing_version,
        feature_representation_version=package.manifest.feature_representation_version,
        calibration_version=package.manifest.calibration_version,
        linear_decision_score=score,
        uncalibrated_probability=probability,
        calibrated_probability=calibrated,
        operating_threshold=package.model.operating_threshold,
        threshold_triggered=probability >= package.model.operating_threshold,
        inference_status=EmpiricalInferenceStatus.AVAILABLE,
        inference_duration_ms=duration_ms,
        limitation_ids=(
            EmpiricalLimitationId.DETERMINISTIC_RECONSTRUCTION,
            EmpiricalLimitationId.ORIGINAL_BINARY_NOT_RETAINED,
            EmpiricalLimitationId.RESEARCH_ONLY,
            EmpiricalLimitationId.NO_EXTERNAL_CONFIRMATION,
            EmpiricalLimitationId.NOT_PRODUCT_APPROVED,
        ),
        provenance_status=EmpiricalProvenanceStatus.VERIFIED_RESEARCH,
    )


def _compare_metric_group(
    observed_value: object,
    target_value: object,
    failures: list[str],
    name: str,
) -> None:
    observed = cast(Mapping[str, Any], observed_value)
    target = cast(Mapping[str, Any], target_value)
    if observed["support"] != target["support"]:
        failures.append(f"validation:{name}:support")
    if observed["confusion_matrix"] != target["confusion_matrix"]:
        failures.append(f"validation:{name}:confusion_matrix")
    for key in ("precision", "recall", "f1", "specificity", "fpr", "fnr"):
        if key in target and abs(float(observed[key]) - float(target[key])) > 1e-12:
            failures.append(f"validation:{name}:{key}")
    for key in ("pr_auc", "roc_auc"):
        if key in target and abs(float(observed[key]) - float(target[key])) > 1e-10:
            failures.append(f"validation:{name}:{key}")


def _large_bins_pass(calibration: Mapping[str, Any], gates: Mapping[str, Any]) -> bool:
    minimum = int(gates["large_bin_minimum_count"])
    maximum = float(gates["large_bin_absolute_gap_maximum"])
    for name in ("overall", "phiusiil-non-final", "phreshphish-train"):
        section = cast(Mapping[str, Any], calibration[name])
        for raw_bin in cast(list[dict[str, Any]], section["reliability_bins"]):
            if int(raw_bin["count"]) < minimum:
                continue
            mean = raw_bin["mean_probability"]
            observed = raw_bin["observed_positive_rate"]
            if (
                mean is None
                or observed is None
                or abs(float(mean) - float(observed)) > maximum
            ):
                return False
    return True


def _ece(calibration: Mapping[str, Any], name: str) -> float:
    return float(
        cast(Mapping[str, Any], calibration[name])["expected_calibration_error"]
    )


def _pp(values: Mapping[str, Any], key: str) -> float:
    return float(values[key]) * 100.0


def _mask_rate(
    numerator_mask: NDArray[np.bool_], denominator_mask: NDArray[np.bool_]
) -> float:
    denominator = int(np.sum(denominator_mask))
    return _ratio(int(np.sum(numerator_mask & denominator_mask)), denominator)


def _ratio(numerator: int, denominator: int) -> float:
    return numerator / denominator if denominator else 0.0


def _wilson(successes: int, total: int) -> dict[str, float | int]:
    if total == 0:
        return {"successes": successes, "total": total, "lower": 0.0, "upper": 1.0}
    z = 1.959963984540054
    proportion = successes / total
    denominator = 1 + z * z / total
    center = (proportion + z * z / (2 * total)) / denominator
    margin = (
        z
        * math.sqrt(proportion * (1 - proportion) / total + z * z / (4 * total * total))
        / denominator
    )
    return {
        "successes": successes,
        "total": total,
        "lower": max(0.0, center - margin),
        "upper": min(1.0, center + margin),
    }


def _reduced(confidence: ConfidenceLevel) -> ConfidenceLevel:
    return {
        ConfidenceLevel.LOW: ConfidenceLevel.LOW,
        ConfidenceLevel.MODERATE: ConfidenceLevel.LOW,
        ConfidenceLevel.HIGH: ConfidenceLevel.MODERATE,
    }[confidence]


def _duration_ms(started: float, finished: float) -> float:
    duration = (finished - started) * 1000
    return max(0.0, duration) if math.isfinite(duration) else 0.0

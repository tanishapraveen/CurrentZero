# Sprint 3B-URL-X2B Pre-Result Protocol

Status: frozen before source or phishing scoring  
Experiment: `v2-sprint-3b-url-x2b-source-diverse-1`  
Machine-readable authority: `ml/configs/x2b_url_protocol.json`
Canonical protocol SHA-256:
`a54bbbb348f86c945571e0daa6b37908b4ac9aea659c1e062ef3993d14413069`

## Purpose and boundary

X2B evaluates whether an empirical passive-URL classifier trained on the
approved source-diverse X2A development pool can resist source and registered-
domain shortcuts. It is private research. It does not modify the product
predictor, Flutter, APIs, risk behavior, Confidence, or production settings.
Sprint 3C and external final evaluation remain blocked.

Only the frozen X2A `train`, `validation`, and `calibration` partitions are
eligible. PhreshPhish TEST, both sealed PhiUSIIL final tests, privacy-
quarantined rows, mixed-label components, and all new datasets are forbidden.
The database and both aggregate reports are pinned by path, byte count, and
SHA-256 in the machine-readable protocol.

## Source-identity gate

The first result is a source classifier, never a phishing classifier feature.
It predicts PhiUSIIL versus PhreshPhish from representations A–F using the
frozen training partition and reports only on validation. Representation D is
registered-domain-masked text with suffix lexical identity removed.

The experiment stops before the phishing matrix only when every representation
has source ROC-AUC and PR-AUC at least `0.99` and every B→C, E→F, and C→D
control reduces each relevant metric by less than `0.02` absolute. This gate
cannot be weakened after results.

## Candidate and staged design

Stage 1 runs all 11 approved candidates on the natural pooled training set and
in both single-source-to-held-source directions. Held-source thresholds are
chosen only on the training source's validation subset and then transferred
unchanged. The pooled provisional operating point uses recall `0.90` and FPR
`0.05` as a tradeoff, not an approval gate.

A family advances only when both held-source directions exceed source
prevalence by at least `0.05` PR-AUC, have ROC-AUC at least `0.60`, recall at
least `0.50`, and FPR at most `0.50`. At most three nondominated families
advance; fewer advance when fewer are credible. Ties within `0.01` follow the
approved safety priority, then prefer domain-masked, simpler, and stable-ID
order.

Stage 2 compares Phi-only, Phresh-only, natural pooled, source-balanced,
source/class-balanced, and group-capped source-balanced policies for survivors.
The cap is exactly 25 rows per frozen hard component, applied before source
balancing.

## Representations and solvers

Character representations use privacy-normalized 3–5 character n-grams,
unsigned 2^20 hashing buckets, and L2 normalization. Main domain-masked
candidates use Representation D. Character and combined linear candidates use
three deterministic `partial_fit` epochs with 2,048-row sparse batches and the
frozen optimizer settings. This is logistic regression or linear SVM fitted by
a bounded SGD solver, not a different model family. Engineered tree and forest
limits are frozen in the JSON protocol.

The hash diagnostic uses deterministic whole-group samples of at most 80,000
training and 20,000 validation rows, balanced by source/class as closely as
whole groups permit. It compares only 2^18, 2^19, and 2^20 on Representation D.

## Evaluation, calibration, and selection

Reports include full confusion metrics, PR-AUC, ROC-AUC, prevalence, hard-
component bootstrap intervals, per-source and held-source behavior, domain-
frequency buckets, anonymous target concentration, runtime, peak memory, and
size estimates. Unsupported subgroups produce an explicit limitation rather
than a fabricated metric.

Domain frequency is calculated from training only. A validation domain absent
from training is grouped with the singleton bucket and identified in reporting
as singleton/unseen-from-training; calibration is not consulted to define a
model-selection subgroup.

Only the strongest family/policy justified by train and validation can be
calibrated. One global Platt/sigmoid calibrator is fitted on the existing
calibration partition. Overall, per-source, class-conditional, Brier, log-loss,
ECE, and reliability-bin results are required. No source-specific production
calibrator is permitted. Operating curves may support proposed future gates;
X2B does not freeze final artifact approval thresholds.

## Resource stop rules

The process starts only with at least 4 GiB available physical RAM and 20 GiB
free disk. Character data remain sparse and sequential. Process RSS targets a
hard ceiling of 1.5 GiB. The run stops safely after three below-2-GiB available-
RAM measurements spanning at least ten seconds, immediately above the RSS
ceiling, or immediately below the disk floor. Dense character matrices,
excessive paging, and post-result protocol reduction are forbidden.

## Privacy and artifacts

No raw URL, readable normalized URL, query value, fragment, credential, token,
raw n-gram, recovered vocabulary, or row-level prediction is persisted. Source
and target are diagnostic metadata only. Candidate weights, coefficients, and
feature importances cannot become user-facing explanations. No candidate binary
is committed. Aggregate generated results remain ignored, private, research-
only, and subject to the final retention decision.

Any scientifically necessary change after the first result creates a new
experiment version and requires separate approval.

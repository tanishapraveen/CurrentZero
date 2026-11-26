# Research-Only Model Card

## Status and intended use

- Artifact model version: `research-synthetic-logistic-1.0.0`
- Feature schema: `url-lexical-1.0.0`
- Preprocessing: `standard-scaler-1.0.0`
- Calibration: `research-synthetic-sigmoid-1.0.0`
- Approval state: `research_only`

This transparent logistic artifact exists only to mechanically validate the
Sprint 6 Path B training, calibration, evaluation, packaging, loading, and
inference pipeline. It is not an approved product model. The normal V1 app
continues to use the explicitly labeled deterministic development predictor,
and production startup remains blocked.

> Synthetic pipeline verification metrics; not empirical product performance;
> not suitable for model selection claims; not suitable for production
> approval.

The artifact must not be used to claim real phishing-detection accuracy,
robustness, expected error rates, campaign coverage, generalization, or
deployment readiness.

## Model and feature boundary

The candidate is a binary scikit-learn logistic regression with an L2 penalty,
`liblinear` solver, `C=1.0`, maximum 500 iterations, and random state
`20260729`. A standard scaler is fit on the training split only. The canonical
JSON package stores scaler means/scales, coefficients, and intercept; the
backend performs inference with Python standard-library math and Pydantic. It
does not deserialize pickle or joblib content and does not import
artifact-provided code.

The model consumes the 26 ordered, finite float values defined by the backend's
authoritative `URL_FEATURE_CONTRACT`. Logical booleans are encoded only as
`0.0` or `1.0`; counts are finite, non-negative, integral floats no larger than
100,000. Artifact loading and inference both require the exact schema version,
feature names, order, count, logical types, and preprocessing version.

## Training and selection

The committed fixture contains 40 locally authored, inert URLs: 20
`constructed_neutral` and 20 `constructed_phishing_like`. Those names describe
fixture construction, not verified safety or empirical phishing observations.
Relationship-aware deterministic splitting produced 16 training, 8 validation,
8 calibration, and 8 final-test records, balanced across the two synthetic
classes.

Candidate selection compares a transparent logistic model and constrained tree
on validation F1 only. Exact ties use the declared priority
`transparent_logistic`, then `constrained_tree`. The fixture selected logistic
only to prove that mechanism. The deterministic development policy is reported
as a non-trained, non-probabilistic comparison and is not calibrated.

The constrained tree comparison uses Gini criterion, maximum depth 3, minimum
2 samples per leaf, and random state `20260729`. It can describe finite split
rules but may be unstable on small data and is not packaged by the initial safe
JSON format.

## Calibration and risk bands

The selected candidate's calibration-split probabilities are clipped to
`[1e-9, 1 - 1e-9]`, transformed to logits, and fitted to calibration labels by
a one-dimensional held-out sigmoid (`platt-logit-1.0.0`). At least four records
from each class are required. Empty, single-class, undersized, malformed, or
non-finite inputs produce typed research limitations or failures.

Calibrated likelihood is bounded to `[0, 1]`. Fixed research thresholds,
declared before final-test evaluation, map values below 0.35 to Low Risk, values
from 0.35 to below 0.70 to Caution, and values at or above 0.70 to High Risk.
This likelihood/risk mapping is separate from the application's qualitative
confidence, which reflects evidence coverage and analysis limitations.

## Synthetic verification results

> Synthetic pipeline verification metrics; not empirical product performance;
> not suitable for model selection claims; not suitable for production
> approval.

The one declared synthetic final-test run contained four records of each
fixture class. The calculation output was TP 4, TN 4, FP 0, FN 0; precision,
recall, and F1 1.0; false-positive and false-negative rates 0.0; Brier score
`0.000001446176336464119`; log loss `0.0006997345114554234`; and expected
calibration error `0.0006990100276314693`. These near-perfect values are an
expected consequence of a tiny, deliberately separable authored fixture. They
must not be interpreted as expected product behavior or used to compare model
families.

## Explanation boundary

Internal diagnostics may calculate bounded mathematical terms of the form
`standardized feature value × coefficient`. They are not causal, complete, or
user-facing evidence. They are limited to ten terms and remain absent from the
Flutter UI and result evidence. Deterministic evidence generation remains the
authoritative explanation layer.

## Limitations and approval requirements

- No approved external dataset, empirical labels, prevalence estimate, label
  noise study, temporal holdout, campaign holdout, geographic/user analysis, or
  adversarial evaluation exists.
- Mutation-family robustness and cross-source generalization cannot be measured
  from the fixture.
- The calibration calculation is mechanically tested, not empirically
  validated.
- Byte identity is proven only for two clean runs on the recorded Windows,
  Python, and dependency environment.
- A future production artifact requires approved dataset governance, real
  held-out evaluation, calibration evidence, schema compatibility, integrity
  review, documented limitations, and verifiable human approval metadata.

## V2 Sprint 3A candidate-card boundary

Sprint 3A defines future candidates but creates no empirical model card or
artifact. URL candidates are the current deterministic baseline, regularized
logistic regression, a constrained tree, and a bounded random forest over the
unchanged `url-lexical-1.0.0` contract. Message candidates are the deterministic
baseline, bounded word/character TF-IDF logistic models, and a calibrated
linear SVM, with text-only, URL-only, and combined comparisons.

Model selection will consider recall/FNR, benign FPR, PR-AUC, calibration,
subgroup/source/temporal stability where supported, latency, size,
explainability, and reproducibility. A complex model must materially outperform
an eligible simpler one. Proposed numerical targets are provisional until
approved data/group support is known and must be frozen before final-test
unsealing.

The complete pre-data protocol is `V2_EXPERIMENT_PLAN.md`. This existing card
continues to describe only the synthetic pipeline artifact.

## V2 Sprint 3B-URL pre-final candidate addendum

Twenty learned configurations across standardized logistic regression,
constrained trees, and bounded random forests were compared with the unchanged
deterministic policy. The conditional research comparison is an ordinary
depth-8 tree with minimum leaf size 500. It was selected by provisional
recall/FPR feasibility, material PR-AUC equivalence, and the simpler-model
tie-break—not by the highest aggregate score alone.

Approval state is
`CONDITIONAL_RESEARCH_COMPARISON_ONLY_SOURCE_SHORTCUT_BLOCK`. Removing scheme
formatting reduced validation PR-AUC from 0.988797 to 0.741102. This material
shortcut blocks final-test unsealing and artifact approval. The generated safe
JSON remains ignored, research-only, and disconnected from the product. The
deterministic development predictor remains active; no trained-model or
production-performance claim exists.

## V2 Sprint 3B-URL-R diagnostic addendum

The fixed comparison reference was not reselected. Its scheme-free original
validation result is PR-AUC .741102, recall .538467, and FPR .067224; on the
independently split HTTPS control it is PR-AUC .929682, ROC-AUC .959733,
recall .880956, and FPR .052181. These values establish Outcome B only. They do
not approve a model, calibration for use, an artifact, or a trained-product
claim. Full evidence is in `SPRINT_3B_URL_R_REMEDIATION_REPORT.md`.

## V2 Sprint 3B-URL-X2A representation addendum

No model exists from X2A. The phase prepared domain-preserving and registered-
domain-masked character text with retained/shape-only/removed suffix variants,
then selected 2^20 hashing buckets because it had the lowest worst sampled
collision fraction (5.508%) among the three predeclared capacities. This is a
representation-sizing result, not accuracy, calibration, robustness, fairness,
generalization, or artifact evidence.

Provisional Role B remains unchanged: a future empirical URL model may become
one bounded detector signal while deterministic user-facing evidence remains
independent. X2B results may strengthen or weaken that recommendation. The
current product continues using the deterministic development predictor.

## V2 Sprint 3B-URL-X2B development-candidate addendum

B1/domain-preserving hashed character logistic regression with source/class-
balanced training is the selected development candidate only. It has strong
pooled development discrimination but material source/domain instability.
Recommended role is B (one future signal beside deterministic evidence). No
artifact, product role, threshold, production use, or empirical explanation is
approved. See `SPRINT_3B_URL_X2B_REPORT.md`.
# Sprint 3C-A runtime integration status

No empirical classifier has been approved or materialized. Sprint 3C-A adds a
synthetic-only dark runtime contract for the selected B1-shaped representation:
`domain_preserving_suffix_text` → character 3–5 gram hashing → sparse logistic
linear score → uncalibrated positive-class probability → global logistic
calibration operating directly on that probability. The synthetic artifact contains no
trained coefficient, real calibrator, empirical metric, user data, or product
approval.

The internal signal records trusted artifact/version identities, an
uncalibrated score, a calibrated probability, a threshold on the explicitly
declared uncalibrated-probability scale, inference status/duration, research
limitations, and verified research provenance. It contains no URL, normalized
text, query, evidence ID, coefficient, path, or user identity. Its output is
discarded before the deterministic result is returned.

Sprint 3C-B1M-R versions this research-only package contract to 2.0.0 and
separates the linear decision score, uncalibrated probability, and calibrated
probability. The frozen threshold applies only to the uncalibrated probability.
B1 remains unmaterialized; this is a runtime-compatibility correction, not an
empirical model card or approval.

# Sprint 3C-B1M reconstructed B1 addendum

Artifact `x2b-b1-domain-preserving-source-class-balanced`, version
`1.0.0-research.1`, is now privately materialized under empirical research
artifact schema 2.0.0. Its manifest SHA-256 is
`180c73b2f88e52bf8944ab2ee285efa2b21003c4b969d2980cc83a3fc00125d6` and
its total package size is 4,198,832 bytes.

The base float32 intercept is `0.006906390190124512`. Calibration is logistic
regression on the uncalibrated positive-class probability, with float64
coefficient `9.547030585819567` and intercept `-3.631444894814028`. The frozen
operating threshold `0.6245134472846985` also applies to the uncalibrated
probability. The artifact remains private, research-only, unconfirmed on an
untouched external source, dark in the product, and forbidden in production.

# Sprint 3C-B shadow-policy addendum

B1 stayed frozen and dark. Validation confusion/ranking metrics reproduced
exactly; validation calibrated metrics were Brier 0.0257888933, log loss
0.1022493989, and ECE 0.0136527673. This is development evidence.

Role B failed: overall benign concern FPR increased 1.0317 percentage points
(gate 0.50), and PhreshPhish increased 1.6490 points (gate 1.00). B1 remains
private, research-only, forbidden in production, and ineligible for Level 2.

# Sprint 3 closure classification

B1's final Sprint 3 status is **Level-1 research model**: reproducibly
materialized, private, `research_only`, dark, and production-blocked. It is not
scientifically discarded merely because the first aggregation policy failed.
Model quality and aggregation-policy quality are separate claims.

`role-b-research-policy-1.0.0` is frozen and failed its benign false-alert
acceptance criteria. It will not be edited or retested against the consumed
80,679-row validation partition as confirmation. No empirical model affects
the user-facing detector. See [Sprint 3 closure](SPRINT_3_CLOSURE.md).

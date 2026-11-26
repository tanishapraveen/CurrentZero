# Research Evaluation

## Interpretation boundary

> Synthetic pipeline verification metrics; not empirical product performance;
> not suitable for model selection claims; not suitable for production
> approval.

This evaluation validates implementations of splitting, metric calculation,
calibration reporting, threshold reporting, artifact packaging, and final-test
state. It is not evidence of real phishing detection effectiveness.

## Frozen experiment

- Experiment: `synthetic-pipeline-verification-1.0.0`
- Split digest: `4772d249fbad774b2fa61dd85b57e7e6d616823631011109f26588496bfba3b7`
- Candidate: transparent logistic selected by validation-only F1/tie mechanics
- Calibrator: held-out `platt-logit-1.0.0`
- Risk thresholds: fixed synthetic research policy, Caution 0.35, High Risk 0.70
- Final-test support: 4 constructed neutral, 4 constructed phishing-like

The evaluator cannot select models, features, hyperparameters, calibrators, or
thresholds. Its one-time state records the experiment ID, split digest, reason,
and consumption. A missing explicit override or already-consumed state fails.
Operational timing is excluded from reproducible scientific content.

## Calculation-verification output

| Measure | Synthetic output |
| --- | ---: |
| True positive / true negative | 4 / 4 |
| False positive / false negative | 0 / 0 |
| Precision / recall / F1 | 1.0 / 1.0 / 1.0 |
| False-positive / false-negative rate | 0.0 / 0.0 |
| Brier score | 0.000001446176336464119 |
| Log loss | 0.0006997345114554234 |
| Expected calibration error, 5 bins | 0.0006990100276314693 |
| Risk-band counts | 4 Low Risk, 4 High Risk |

Threshold behavior at 0.10, 0.25, 0.50, 0.75, and 0.90 and one-source-family
metrics were also emitted. All happened to produce the same perfect confusion
matrix because the tiny authored classes are deliberately separable. These
figures do not estimate expected false-positive/negative rates or calibration
in use.

## Calibration mechanics

The calibrator receives only selected-candidate probabilities and labels from
the eight calibration records. It requires at least four records per class,
clips probabilities at `1e-9`, converts them to logits, and fits one-dimensional
logistic regression with `liblinear`, `C=1000.0`, 500 maximum iterations, seed
`20260729`, and one thread. Stable sigmoid evaluation bounds outputs to `[0,1]`.

Typed limitations cover empty, single-class, undersized-class, malformed-shape,
out-of-range, and non-finite inputs. An unsupported calibration split cannot be
silently replaced or described as calibrated. Application confidence remains a
separate evidence-coverage concept and was not empirically evaluated here.

## Report contents and limitations

The versioned report includes confusion counts, precision, recall, F1, FPR,
FNR, per-class support, Brier score, log loss, expected calibration error,
reliability bins, threshold behavior, risk-band distribution, source-family
breakdown, failure record IDs, split digest, final-test state, and typed
limitations.

The recorded limitations are synthetic data only, unavailable mutation-family
robustness measurement, public confidence not evaluated, and a single synthetic
source family. Empirical evaluation remains pending approved governed data.

## V2 Sprint 3A pre-data evaluation protocol

`V2_EXPERIMENT_PLAN.md` supersedes validation-F1-only selection for a future
empirical experiment without changing the synthetic verification run above.
The empirical plan requires domain/campaign/template/source-aware groups, row
and independent-group denominators, PR-AUC/ROC-AUC where meaningful,
confusion/error rates, calibration measures, group-respecting uncertainty,
subgroups, robustness, source-shortcut diagnostics, and bounded error review.

The row-random comparison is only:

> LEAKAGE-INFLATION DIAGNOSTIC — NOT VALID MODEL PERFORMANCE

No numerical empirical acceptance gate is frozen. The previously proposed
recall, FPR, confidence-bound, and subgroup-FNR values are provisional goals
until approved dataset and independent-group support are known. The gate must
be frozen before the separately authorized final test is unsealed.

## V2 Sprint 3B-URL pre-final evidence

The validation/calibration evidence and all twenty candidate rows are frozen in
`SPRINT_3B_URL_PREFINAL_REPORT.md`. The conditional tree comparison produced
validation PR-AUC 0.988797 and ROC-AUC 0.988950. After Platt calibration fitted
only on 22,602 calibration rows, validation Brier/log-loss/ECE were
0.021758/0.088277/0.008531. The selected point had recall 0.920219 and FPR
0.001188 with group-bootstrap intervals [0.914433, 0.926116] and
[0.000787, 0.001634].

These are not valid product or generalization claims. The scheme ablation
collapsed PR-AUC by 0.247695, so source-shortcut risk blocks approval. Proposed
but unfrozen gates are recall at least 0.90, FPR at most 0.01, recall-interval
lower bound at least 0.88, and FPR-interval upper bound at most 0.02, with
shortcut resolution as a prerequisite. Final-test metrics do not exist.

## V2 Sprint 3B-URL-R shortcut-remediation evidence

The independently split HTTPS-only control retained 178,249 rows and 140,967
independent groups. The fixed comparison tree produced validation PR-AUC
.929682, ROC-AUC .959733, recall .880956, and FPR .052181. In the original
scheme-free research view it produced PR-AUC .741102, recall .538467, and FPR
.067224. Platt-calibrated HTTPS validation Brier/log-loss/ECE were
.0476289/.1749218/.0117063.

The remaining features predict within-source format cohort strongly, phishing
domain concentration is severe, and rare-domain PR-AUC falls to .852173. This
is Outcome B: signal remains, but it is not credible enough to select a model,
freeze gates, or unseal a final set. Complete candidate, ablation,
concentration, privacy, and test evidence is in
`SPRINT_3B_URL_R_REMEDIATION_REPORT.md`.

## PhreshPhish independent source-shift evaluation

Under the frozen X1 protocol, the project scored 152,019 eligible rows from the
pinned official TEST split exactly once. Transfer classification was `C_POOR`
for every fixed candidate:

| Candidate | Recall | FPR | PR-AUC | ROC-AUC | Classification |
| --- | ---: | ---: | ---: | ---: | --- |
| Development predictor | 0.02282 | 0.00091 | N/A | N/A | `C_POOR` |
| Original PhiUSIIL | 0.53925 | 0.83243 | 0.35198 | 0.32999 | `C_POOR` |
| HTTPS control | 0.73200 | 0.84479 | 0.34875 | 0.34324 | `C_POOR` |
| Scheme feature | 0.79012 | 0.88315 | 0.33610 | 0.29450 | `C_POOR` |

These are source-shift research measurements, not product-performance claims.
They do not authorize standalone use, candidate selection, gate freezing,
artifact packaging, or product integration. PhreshPhish is consumed for
model-development decisions. Full metrics, calibration, group-bootstrap
intervals, subgroup diagnostics, population composition, and limitations are
in `SPRINT_3B_URL_X1_REPORT.md`.

## V2 Sprint 3B-URL-X2A evaluation boundary

X2A reports only source composition, privacy accounting, concentration,
overlap/leakage, partition balance, and hashing capacity. It reports no model
score because no model was trained. Source-prediction diagnostics are ready but
not run.

Future X2B evaluation may use the prepared validation/calibration partitions
for model-development decisions, but cannot use consumed PhreshPhish TEST or
either sealed PhiUSIIL final test. A changed model ultimately requires a newly
approved untouched external confirmation source after preprocessing, model,
calibration, thresholds, and acceptance gates are frozen.

## V2 Sprint 3B-URL-X2B evidence

X2B completed the frozen source gate, 11-family reduction, 18 Stage-2
candidate/policy comparisons, 2^18–2^20 hash diagnostic, hard-component
intervals, subgroups, operating curves, and calibration. B1/source-class-
balanced is a development candidate (PR-AUC .993360, recall .903257, FPR
.010340), not an externally validated or approved artifact. Full evidence and
proposed next gates are in `SPRINT_3B_URL_X2B_REPORT.md`.

# Sprint 3C-B1M-R Completion Report

Date: 2026-08-12

Classification: reconstruction specification and runtime-compatibility fix

Starting commit: `cab59da08e24e3157a43f9425fa1424f68fa54f0`

Materialization state: **B1 not materialized; separate approval still required**

## Outcome

B1M-R is complete as a specification and engineering-compatibility phase. The
machine-readable authority is
`ml/configs/x2b_b1_reconstruction_protocol.json`, SHA-256
`47ca56aaa5bdb35edb929d60a2eea67c6723a49356a249cb26e10de39d045d5c`.
It freezes the valid identity as:

> A deterministic reconstruction of the frozen X2B B1 training protocol.

It does not claim byte identity with the original, unretained X2B estimator.
Future Run A and Run B must be byte-identical to each other where promised and
must reproduce the frozen aggregates within predeclared tolerances. Any miss is
a stop condition; tuning to match is forbidden.

## Explicit estimator configurations

The complete effective `SGDClassifier.get_params(deep=False)` set under pinned
scikit-learn 1.9.0 is:

| Parameter | Value |
| --- | --- |
| `alpha` | `0.000001` |
| `average` | `true` |
| `class_weight` | `null` |
| `early_stopping` | `false` |
| `epsilon` | `0.1` |
| `eta0` | `0.01` |
| `fit_intercept` | `true` |
| `l1_ratio` | `0.15` |
| `learning_rate` | `optimal` |
| `loss` | `log_loss` |
| `max_iter` | `1000` |
| `n_iter_no_change` | `5` |
| `n_jobs` | `null` |
| `penalty` | `l2` |
| `power_t` | `0.5` |
| `random_state` | `20260809` |
| `shuffle` | `false` |
| `tol` | `0.001` |
| `validation_fraction` | `0.1` |
| `verbose` | `0` |
| `warm_start` | `false` |

The complete effective `LogisticRegression.get_params(deep=False)` calibrator
set is:

| Parameter | Value |
| --- | --- |
| `C` | `1.0` |
| `class_weight` | `null` |
| `dual` | `false` |
| `fit_intercept` | `true` |
| `intercept_scaling` | `1` |
| `l1_ratio` | `0.0` |
| `max_iter` | `1000` |
| `n_jobs` | `null` |
| `penalty` | `deprecated` |
| `random_state` | `20260809` |
| `solver` | `lbfgs` |
| `tol` | `0.0001` |
| `verbose` | `0` |
| `warm_start` | `false` |

## Environment and dtype findings

Committed X2B evidence recovers Windows 11 and Python 3.12.13 but not the exact
interpreter build. That absence is documented rather than invented. A future
reconstruction is pinned to CPython
`3.12.13 (main, Aug 7 2026, 02:26:41) [MSC v.1944 64 bit (AMD64)]`, with base
executable SHA-256
`d8e3f0adf246db00358c0c4ed349cf714898178f9558fb0e944f79f5c07f8eaa`.

The synthetic, database-free probe found:

- exact hashing matrix `X`: float32;
- SGD `coef_` and `intercept_`: float32;
- SGD averaged and standard internal parameters: float32;
- calibrator input: float64;
- calibrator `coef_` and `intercept_`: float64.

No cast or quantization is allowed. The research loader allowlists only native
float32 B1 coefficient/intercept data and native float64 calibrator parameters.

## Corrected score and package semantics

The authoritative committed X2B implementation passed the uncalibrated B1
positive-class probability directly to the calibrator. The runtime now keeps
three internal concepts distinct:

`base_linear_score -> base_probability -> logistic calibration on
base_probability -> calibrated_probability`

`threshold_input` and `calibration_input` are both
`uncalibrated_probability`; `score_semantics` is
`positive_class_probability`. The threshold `0.6245134472846985` applies only
to the uncalibrated probability.

The package versions are manifest/model/calibration/synthetic-evaluation
2.0.0 plus future reconstruction-evaluation 1.0.0. Version-1 synthetic
packages are rejected rather than reinterpreted. All 3C-A path, link, file-set,
size, digest, dimension, duplicate-key, and numeric fail-closed controls remain.

## Database binding and parity gate

The future preflight verifies the exact 1,323,446,272-byte database and SHA-256
`86690a2ee4a33d44a0d2aa858f2c79d38738520fe07ccf634912af380301777b`
before a read-only, immutable, query-only SQLite open. It then verifies the
canonical schema digest
`b05a20d1e714c834dbc21f27851f2afa6cbeea8915cbef8c29e3bc68c1dfdcbb`,
required schema/metadata, and all 12 partition/source/class aggregate counts,
followed by a second identity and digest check. Any mismatch stops.

The main frozen aggregate targets are threshold
`0.6245134472846985`, TN/FP/FN/TP `43263/452/3576/33388`, PR-AUC
`0.9933596045665355`, ROC-AUC `0.9941187510275353`, recall
`0.9032572232442376`, FPR `0.010339700331693926`, calibration Brier
`0.029816440390350876`, log loss `0.11784313273399631`, and ECE
`0.014790222948936858`. The complete per-source/class targets are in the frozen
JSON. Threshold tolerance is zero; supports/confusion/reliability counts are
exact; ranking metrics use `1e-10`, rate metrics `1e-12`, and calibration and
reliability probabilities `1e-9` absolute tolerances.

## Verification results

- ML: **223 passed**, exact branch-aware coverage
  **95.37444933920705%**.
- Backend with disposable PostgreSQL: **621 passed, 1 skipped**, exact
  branch-aware coverage **95.47142857142858%**.
- Explicit localhost Mailpit integration: **1 passed**.
- ML/backend Ruff formatting and lint: passed.
- Strict mypy: passed for 29 ML and 75 backend source files.
- Bandit: zero findings; existing reviewed `nosec` notices only.
- `pip check`: no broken requirements.
- Repository audit: all checks passed across 428 tracked files, zero detected
  secret-history matches and zero executable model artifacts.
- Public response/history/Investigator/Knowledge Check/OpenAPI equivalence and
  production rejection: passed within the backend suite.
- Synthetic runtime: every mandatory request, concurrency, and memory bound
  passed. Artifact-load p95 was 112.493 ms against the provisional 100 ms
  target, the already accepted **LOW / NON-BLOCKING ENGINEERING PERFORMANCE
  TARGET MISS**.

## Commands executed

- complete ML `pytest` gate and exact coverage JSON export;
- ML/backend Ruff format checks and lint;
- ML/backend strict mypy;
- ML/backend Bandit and `pip check`;
- isolated PostgreSQL migration plus complete backend `pytest` gate;
- explicit local Mailpit integration test;
- synthetic empirical-runtime benchmark;
- repository audit and ignored/private-artifact inventory;
- Git whitespace, status, diff, and tracked-artifact checks.

## Privacy, artifacts, and remaining boundary

No private SQLite row was selected. The real private database was not opened by
B1M-R; its database/WAL/SHM timestamps remain from 2026-08-08. Dtype discovery
used a six-row synthetic sparse matrix, and schema discovery used a disposable
in-memory database built from committed schema code.

No B1 coefficient, intercept, calibrator parameter, model binary, or empirical
package was produced. No artifact is tracked or present under `ml/artifacts`.
PhreshPhish TEST was not reused, both PhiUSIIL final tests remain sealed, no
dataset was downloaded, and no user-facing empirical integration began.

Actual B1 reconstruction remains blocked pending explicit approval. The private
research-data retention deadline remains 2026-09-10.

Sprint-wide outcome and related checkpoint links: [V2 Sprint 3 closure](SPRINT_3_CLOSURE.md).

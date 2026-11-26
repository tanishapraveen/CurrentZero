# Sprint 3C-B1M-R Reconstruction Specification

Status: frozen before private SQLite row access on 2026-08-12. B1
materialization remains unapproved.

Machine-readable authority:
`ml/configs/x2b_b1_reconstruction_protocol.json`

SHA-256:
`47ca56aaa5bdb35edb929d60a2eea67c6723a49356a249cb26e10de39d045d5c`

## Identity and immutable boundary

The only permitted future identity is:

> A deterministic reconstruction of the frozen X2B B1 training protocol.

The original X2B B1 coefficient array and calibrator parameters were not
retained. No future artifact may claim byte identity with that unretained
binary. A separately approved B1M run must instead prove exact frozen input and
configuration parity, exact threshold parity, Run A/Run B byte identity with
each other, and aggregate parity with committed X2B evidence within the
predeclared tolerances below.

This phase does not train, fit, calibrate, export, or approve B1. It does not
access PhreshPhish TEST, either sealed PhiUSIIL final test, another dataset, or
any user-facing empirical path.

## Recovered environment

Committed evidence at X2B commit
`c6e07db53c2345f026b2b6b13a921a8795f5d956` records Windows 11 and Python
3.12.13, but no run-specific full interpreter build string. That missing fact
is not reconstructed or invented.

The environment frozen for a future reconstruction is CPython
`3.12.13 (main, Aug 7 2026, 02:26:41) [MSC v.1944 64 bit (AMD64)]` on
`Windows-11-10.0.26200-SP0`. The base interpreter executable SHA-256 is
`d8e3f0adf246db00358c0c4ed349cf714898178f9558fb0e944f79f5c07f8eaa`.
The scientific dependency pins remain joblib 1.5.3, narwhals 2.24.0, NumPy
2.5.1, PyArrow 25.0.0, scikit-learn 1.9.0, SciPy 1.18.0, and threadpoolctl
3.6.0. Execution is single-threaded.

The pinned scikit-learn source files were cross-checked as follows:

| Source | SHA-256 |
| --- | --- |
| `_stochastic_gradient.py` | `2b57f21f5ecf70c5b129095e15e7577d2f61dbf542c30117c561dddb0803c338` |
| `_logistic.py` | `cd59941417485ba08ec5231ac685f95c83dfba97cf6d72bc554ada2b4ac264ce` |

The repository's virtual environment is backed by a replaceable bundled
runtime. Its CPython build changed during B1M-R while the Python version
remained 3.12.13. The final build and executable digest above therefore form a
mandatory fail-closed precondition, not an informal note.

## Fully explicit B1 estimator

The frozen estimator is `sklearn.linear_model.SGDClassifier` with:

| Parameter | Value |
| --- | --- |
| `loss` | `log_loss` |
| `penalty` | `l2` |
| `alpha` | `0.000001` |
| `l1_ratio` | `0.15` |
| `fit_intercept` | `true` |
| `max_iter` | `1000` |
| `tol` | `0.001` |
| `shuffle` | `false` |
| `verbose` | `0` |
| `epsilon` | `0.1` |
| `n_jobs` | `null` |
| `random_state` | `20260809` |
| `learning_rate` | `optimal` |
| `eta0` | `0.01` |
| `power_t` | `0.5` |
| `early_stopping` | `false` |
| `validation_fraction` | `0.1` |
| `n_iter_no_change` | `5` |
| `class_weight` | `null` |
| `warm_start` | `false` |
| `average` | `true` |

Training uses `partial_fit`, three epochs, 2,048-row sparse batches, ascending
`record_id` order restarted for each epoch, and `int64` classes `[0, 1]` on the
first call. The representation is `domain_preserving_suffix_text`, normalized
by `url-text-normalized-1.0.0`, then unsigned L2-normalized character 3-5 gram
hashing into 2^20 buckets with seed 0 and `alternate_sign=false`.

Source/class weights use the entire frozen 376,501-row train partition and are:

| Cell | Weight |
| --- | ---: |
| PhiUSIIL benign | `1.20569831042566` |
| PhiUSIIL phishing | `1.9854296743165711` |
| PhreshPhish TRAIN benign | `0.7474172979497197` |
| PhreshPhish TRAIN phishing | `0.7524481981261791` |

## Fully explicit calibrator

The global calibrator is `sklearn.linear_model.LogisticRegression` with:

| Parameter | Value |
| --- | --- |
| `penalty` | `deprecated` |
| `C` | `1.0` |
| `l1_ratio` | `0.0` |
| `dual` | `false` |
| `tol` | `0.0001` |
| `fit_intercept` | `true` |
| `intercept_scaling` | `1` |
| `class_weight` | `null` |
| `random_state` | `20260809` |
| `solver` | `lbfgs` |
| `max_iter` | `1000` |
| `verbose` | `0` |
| `warm_start` | `false` |
| `n_jobs` | `null` |

It fits once on the existing calibration partition, with no source-specific
calibrator.

## Native dtype probe

A small synthetic sparse probe used the exact factories above and did not open
the private database. Results:

| Value | Native dtype |
| --- | --- |
| hashed sparse `X` | `float32` |
| `coef_` | `float32` |
| `intercept_` | `float32` |
| `_average_coef` / `_average_intercept` | `float32` |
| `_standard_coef` / `_standard_intercept` | `float32` |
| calibrator input | `float64` |
| calibrator `coef_` / `intercept_` | `float64` |

No cast or quantization is permitted during materialization.

## Correct score and calibration semantics

The committed X2B protocol text called the calibration input a decision score,
but the authoritative committed implementation used
`predict_proba(... )[:, 1]`. The correct pipeline is therefore:

```text
base linear decision score
  -> sigmoid
uncalibrated B1 positive-class probability
  -> LogisticRegression.predict_proba on that probability as one feature
calibrated positive-class probability
```

The operating threshold `0.6245134472846985` applies to the uncalibrated B1
probability. It does not apply to the linear decision score or calibrated
probability. The research runtime now names all three values separately and
computes `threshold_triggered` only on the uncalibrated probability.

## Artifact schema version

The non-executable research package is explicitly versioned to:

- manifest `empirical-url-research-manifest-2.0.0`;
- model `empirical-url-logistic-model-2.0.0`;
- calibration `empirical-url-calibration-2.0.0`;
- synthetic evaluation `synthetic-runtime-evaluation-2.0.0`;
- future reconstruction evaluation
  `x2b-b1-reconstruction-evaluation-1.0.0`.

The former version-1 synthetic package is rejected rather than silently
reinterpreted. The model declares `decision_function`,
`positive_class_probability`, `threshold_input=uncalibrated_probability`, and
native float32 coefficient/intercept types. The calibrator declares
`calibration_input=uncalibrated_probability` and native float64 parameters.

The loader retains the exact file allowlist, path containment, symlink,
size/dimension, SHA-256, duplicate-key, non-finite, magnitude, unexpected-file,
and production-enablement rejection gates from 3C-A. Only the observed native
`float32` coefficient payload is allowlisted.

## Database schema binding

Before any future training-field query, the gate must:

1. resolve the repository-contained regular file with no symlink component;
2. verify exact size `1,323,446,272` bytes and SHA-256
   `86690a2ee4a33d44a0d2aa858f2c79d38738520fe07ccf634912af380301777b`;
3. verify the file identity did not change during hashing;
4. open it using SQLite `mode=ro&immutable=1` and set/verify
   `PRAGMA query_only=ON`;
5. canonicalize `sqlite_schema`, `pragma_table_xinfo`,
   `pragma_foreign_key_list`, `pragma_index_list`, and `pragma_index_xinfo`;
6. verify schema SHA-256
   `b05a20d1e714c834dbc21f27851f2afa6cbeea8915cbef8c29e3bc68c1dfdcbb`,
   the exact tables, columns, declared types, nullability, constraint fragments,
   and index set;
7. verify the seven exact metadata key/value pairs;
8. verify all 12 partition/source/class aggregate counts; and
9. reverify file identity and SHA-256 after closing SQLite.

The expected fingerprint was derived before private-database access from the
committed X2A schema initializer plus the committed leakage-stage partition
index. The implementation's synthetic authorizer test proves the preflight
does not select URL-text, feature-blob, digest, target, or component fields.
Any mismatch stops before model training.

## X2B aggregate parity target

The machine-readable protocol contains the full pooled and per-source
validation targets plus overall, per-source, and class-conditional calibration
targets. The main frozen values are:

| Target | Value |
| --- | ---: |
| threshold | `0.6245134472846985` |
| validation TN / FP / FN / TP | `43263 / 452 / 3576 / 33388` |
| validation PR-AUC | `0.9933596045665355` |
| validation ROC-AUC | `0.9941187510275353` |
| validation recall | `0.9032572232442376` |
| validation FPR | `0.010339700331693926` |
| calibration Brier | `0.029816440390350876` |
| calibration log loss | `0.11784313273399631` |
| calibration ECE | `0.014790222948936858` |

Predeclared tolerances are zero for threshold and exact for supports/confusion
counts/reliability-bin counts; `1e-10` absolute for validation ranking metrics;
`1e-12` for validation rate metrics; and `1e-9` for calibration metrics and
reliability-bin probability values. A miss requires an immediate stop. Tuning,
resampling, recalibration, or threshold adjustment to match the old aggregate
is forbidden.

## B1M-R closure boundary

Closure requires the full ML and backend 95% branch gates, Ruff, strict mypy,
Bandit, package consistency, public contract/equivalence and production-gate
regressions, repository/privacy scans, no generated model payload, stopped test
processes, and a clean committed tree. After this protocol is committed, a
metadata/aggregate-only run of the database gate may verify the frozen binding;
it still may not query model-input fields. Actual reconstruction requires new
explicit approval.

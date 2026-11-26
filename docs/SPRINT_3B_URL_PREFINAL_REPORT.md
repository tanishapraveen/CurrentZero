# V2 Sprint 3B-URL Pre-Final-Test Checkpoint

Date: 2026-08-07  
Scope: empirical URL ingestion, leakage-safe splitting, train/validation
comparison, calibration, shortcut diagnostics, and proposed approval gates  
Status: **STOPPED BEFORE FINAL-TEST UNSEALING**

## Executive decision

The approved pre-final-test work is complete. The final test remains
mechanically sealed and has never been loaded or scored. No product predictor,
API, result contract, feature schema, or user-facing behavior changed.

The constrained tree with ordinary weighting, depth 8, and minimum leaf size
500 is the best *conditional research comparison* under the predeclared
simplicity rule. It is **not approved as an artifact**. A severe PhiUSIIL
source-format shortcut blocks approval: all retained `legitimate_reference`
rows use HTTPS formatting, compared with 51.005% of `phishing_verified` rows.
Removing scheme-format features reduces validation PR-AUC from 0.988797 to
0.741102. The final test should not be unsealed until the project owner decides
how to resolve that source-shift risk and separately freezes the numerical
gate.

## 1. Dataset file, version, and digests

| Field | Frozen value |
| --- | --- |
| Source | UCI Machine Learning Repository, dataset 967 |
| Dataset | PhiUSIIL Phishing URL (Website) |
| Version basis | UCI record donated 2024-03-03; no separate file version published |
| Dataset page | <https://archive.ics.uci.edu/dataset/967/phiusil-phishing-url-dataset> |
| Archive | `phiusiil+phishing+url+dataset.zip` |
| Archive bytes | 15,376,007 |
| Archive SHA-256 | `0a639fd03aea6308c5b1c10c92aa23c2ce1505447a9137271865cd0badc9a59a` |
| CSV | `PhiUSIIL_Phishing_URL_Dataset.csv` |
| CSV bytes | 56,854,345 |
| CSV SHA-256 | `a236549cd369cd80bd478ff8e1779cbf44c58d5c3f79f7a51a1adbed7d06d1c6` |
| Licence | CC BY 4.0 |
| Feature contract | `url-lexical-1.0.0`, 26 features |
| Config digest | `33805ca19cdfdae2add5759443b997b20ed49d5f1071b3f58e05d9da413e1d16` |
| Accepted-record digest | `056ed80d1e5b208cf2bd8fe8a5ccbc849d0dda1d5fee3a5195ff6783e9eaa75f` |
| Split digest | `ba19d926aade9e75a301649f617988b38ff4bcdcf3f6b9b0e9ad2a2a7c437687` |

Attribution: Prasad, A. & Chandra, S. (2024). *PhiUSIIL Phishing URL
(Website)* [Dataset]. UCI Machine Learning Repository.
<https://doi.org/10.1016/j.cose.2023.103545>.

## 2. Raw, accepted, excluded, and quarantined counts

| Outcome | Rows |
| --- | ---: |
| Observed | 235,795 |
| Accepted after privacy/validation | 227,312 |
| Privacy-quarantined | 8,472 |
| Transformation failures excluded | 11 |

The accounting identity is exact: 227,312 + 8,472 + 11 = 235,795.
Quarantine reasons can overlap within a row: apparent phone number 5,908;
token-like value 2,165; apparent email address 1,183; sensitive query parameter
886; private identifier 11; embedded credentials 10; verification-code-like
value 2. Reports retain only safe IDs, counts, reason codes, and hashes.

## 3. Class distribution

| Stage | `legitimate_reference` | `phishing_verified` | Total |
| --- | ---: | ---: | ---: |
| Source declaration / observed valid labels | 134,850 | 100,945 | 235,795 |
| Accepted after privacy/validation | 134,844 | 92,468 | 227,312 |
| Leakage-safe usable rows after group conflicts | 134,674 | 91,336 | 226,010 |

`legitimate_reference` is a source label, not a claim of verified or current
safety.

## 4. Independent groups

The corrected leakage graph contains 173,499 usable independent groups. It
groups exact URL identity, normalized identity, and registered domain.
Path/query and source-format duplicates are counted diagnostically. SimHash
near-duplicate edges require the same path/query template, source-format shape,
TLD, template specificity of at least two, URL-length delta at most eight, and
Hamming distance at most eight.

There were 111 mixed-label groups containing 1,302 rows. Every such row was
quarantined; no label was majority-voted. The first broad SimHash experiment
was rejected before training because it incorrectly linked 119,581 rows into
mixed-label chains. The anchored regression fix reduced this to the defensible
base-domain conflict count and is covered by tests.

## 5. Duplicate and near-duplicate findings

| Relation | Repeated buckets | Related rows | Rows beyond first | Oversized buckets |
| --- | ---: | ---: | ---: | ---: |
| Exact URL digest | 375 | 750 | 375 | 0 |
| Normalized URL digest | 820 | 1,647 | 827 | 0 |
| Registered domain | 5,316 | 58,782 | 53,466 | 0 |
| Path/query template diagnostic | 1,175 | 5,281 | 4,106 | 0 |
| Source-format diagnostic | 1,479 | 224,680 | 223,201 | 0 |

Anchored near-duplicate detection found 979 unique pairs. It skipped 783
oversized band buckets rather than performing unbounded comparisons.

## 6. Split counts and group counts

Group integrity took priority over exact percentages.

| Split | Rows | `legitimate_reference` | `phishing_verified` | Independent groups | Registered domains |
| --- | ---: | ---: | ---: | ---: | ---: |
| Train | 135,606 | 80,804 | 54,802 | 89,085 | 89,275 |
| Validation | 33,901 | 20,201 | 13,700 | 30,906 | 30,930 |
| Calibration | 22,602 | 13,468 | 9,134 | 22,602 | 22,602 |
| Sealed final test | 33,901 | 20,201 | 13,700 | 30,906 | 30,928 |

There are zero groups crossing splits. Ordinary supervised storage contains no
final-test rows. Final-test features and labels are separate SQLite files; the
feature vault has no label column and the label vault has no feature column.
The experiment-global unseal registry does not exist. `unseal_event` is null.

## 7. Source-shortcut findings

The source-shortcut gate is **blocking**.

- `scheme_is_https`: 1.000000 mean for `legitimate_reference`, 0.510047 for
  `phishing_verified`; absolute gap 0.489953.
- `used_assumed_scheme`: 0 for both labels. The required explicit test found no
  signal because every accepted row supplied a scheme.
- TLD distribution total-variation distance: 0.416134.
- Top registered-domain concentration: 0.1083% for `legitimate_reference` and
  6.8512% for `phishing_verified`.
- Mean URL length: 28.236 versus 41.194.
- Mean path length: 1.000 versus 8.093.
- Mean query length: 0.000 versus 0.908.
- The single dataset source prevents held-source-out evaluation.

These are collection/source correlations, not proof that a particular
indicator causes phishing. The dramatic scheme ablation below confirms that
the selected model depends materially on one.

## 8. Validation metrics for all candidates

Each learned row shows the validation-selected point under provisional
recall/FPR goals. These are not final-test or production metrics.

| Candidate | Weight | Configuration | PR-AUC | ROC-AUC | Recall | FPR |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Logistic | ordinary | C=0.1 | 0.980177 | 0.976117 | 0.900146 | 0.000545 |
| Logistic | ordinary | C=1.0 | 0.980243 | 0.976083 | 0.900511 | 0.000099 |
| Tree | ordinary | depth=4, leaf=100 | 0.979725 | 0.983457 | 0.911679 | 0.002871 |
| Tree | ordinary | depth=4, leaf=500 | 0.979725 | 0.983457 | 0.911679 | 0.002871 |
| Tree | ordinary | depth=8, leaf=100 | 0.990360 | 0.990053 | 0.903650 | 0.000000 |
| **Tree** | **ordinary** | **depth=8, leaf=500** | **0.988797** | **0.988950** | **0.920219** | **0.001188** |
| Forest | ordinary | depth=8, leaf=50, trees=100 | 0.991569 | 0.991244 | 0.908978 | 0.000644 |
| Forest | ordinary | depth=8, leaf=200, trees=100 | 0.990525 | 0.990663 | 0.908905 | 0.001733 |
| Forest | ordinary | depth=12, leaf=50, trees=100 | 0.991864 | 0.991250 | 0.907737 | 0.000792 |
| Forest | ordinary | depth=12, leaf=200, trees=100 | 0.990798 | 0.990584 | 0.928978 | 0.001881 |
| Logistic | balanced | C=0.1 | 0.980853 | 0.977378 | 0.900219 | 0.000990 |
| Logistic | balanced | C=1.0 | 0.980994 | 0.977410 | 0.901022 | 0.000099 |
| Tree | balanced | depth=4, leaf=100 | 0.980017 | 0.983900 | 0.906277 | 0.002970 |
| Tree | balanced | depth=4, leaf=500 | 0.980017 | 0.983900 | 0.906277 | 0.002970 |
| Tree | balanced | depth=8, leaf=100 | 0.990466 | 0.990049 | 0.907737 | 0.000050 |
| Tree | balanced | depth=8, leaf=500 | 0.988807 | 0.989018 | 0.908321 | 0.000842 |
| Forest | balanced | depth=8, leaf=50, trees=100 | 0.991538 | 0.991041 | 0.901460 | 0.000990 |
| Forest | balanced | depth=8, leaf=200, trees=100 | 0.990921 | 0.990696 | 0.900073 | 0.001485 |
| Forest | balanced | depth=12, leaf=50, trees=100 | 0.991587 | 0.991086 | 0.904380 | 0.001188 |
| Forest | balanced | depth=12, leaf=200, trees=100 | 0.990842 | 0.990595 | 0.903869 | 0.001436 |

The deterministic development policy is non-probabilistic. At its fixed
low-versus-caution/high comparison it produced recall 0.049635 and FPR
0.000248; PR-AUC and ROC-AUC are intentionally unavailable.

## 9. Calibration metrics

The selected tree was fitted on train, selected on validation, and calibrated
only on the 22,602-row calibration split. Platt/sigmoid calibration was used.
Isotonic had enough nominal group support (13,468 negative and 9,134 positive
groups) but was not used because Platt is the predeclared default.

| Quality view | Brier | Log loss | ECE |
| --- | ---: | ---: | ---: |
| Calibration-set apparent fit | 0.016770 | 0.069518 | 0.003856 |
| Validation after independent calibration fit | 0.021758 | 0.088277 | 0.008531 |

Selected calibrated validation operating curve:

| Threshold | Recall | FPR | Precision |
| ---: | ---: | ---: | ---: |
| 0.05 | 0.978394 | 0.108658 | 0.859286 |
| 0.10 | 0.968540 | 0.048562 | 0.931158 |
| 0.20 | 0.965182 | 0.031731 | 0.953765 |
| 0.30 | 0.958905 | 0.016880 | 0.974700 |
| 0.40 | 0.958248 | 0.014653 | 0.977950 |
| 0.50 | 0.947518 | 0.008316 | 0.987223 |
| 0.60 | 0.929854 | 0.003416 | 0.994613 |
| 0.70 | 0.929051 | 0.002376 | 0.996243 |
| 0.80 | 0.921314 | 0.001683 | 0.997314 |
| 0.85 | 0.920219 | 0.001188 | 0.998100 |
| 0.90 | 0.882117 | 0.000545 | 0.999091 |
| 0.95 | 0.882117 | 0.000545 | 0.999091 |

Validation reliability bins after the independent calibration fit:

| Probability bin | Rows | Mean probability | Observed phishing rate |
| --- | ---: | ---: | ---: |
| [0.0, 0.1) | 19,651 | 0.015485 | 0.021933 |
| [0.1, 0.2) | 386 | 0.131132 | 0.119170 |
| [0.2, 0.3) | 386 | 0.227029 | 0.222798 |
| [0.3, 0.4) | 54 | 0.392674 | 0.166667 |
| [0.4, 0.5) | 275 | 0.471503 | 0.534545 |
| [0.5, 0.6) | 341 | 0.556127 | 0.709677 |
| [0.6, 0.7) | 32 | 0.629625 | 0.343750 |
| [0.7, 0.8) | 120 | 0.779832 | 0.883333 |
| [0.8, 0.9) | 560 | 0.875337 | 0.958929 |
| [0.9, 1.0] | 12,096 | 0.999584 | 0.999091 |

Validation class-conditional Brier scores were 0.007003 for
`legitimate_reference` and 0.043513 for `phishing_verified`. The calibrated
validation point is recall 0.920219, FPR 0.001188, precision 0.998100, with 95%
group-bootstrap intervals of [0.914433, 0.926116] for recall and
[0.000787, 0.001634] for FPR. Calibrated probability is not product Confidence.

## 10. Ablation results

| Removed feature group | PR-AUC | Change from selected model | Recall | FPR |
| --- | ---: | ---: | ---: | ---: |
| **Scheme formatting** | **0.741102** | **-0.247695** | **0.538467** | **0.067224** |
| `used_assumed_scheme` | 0.988797 | 0.000000 | 0.920219 | 0.001188 |
| `mismatched_brand_count` | 0.988796 | -0.000001 | 0.920365 | 0.001188 |
| `is_known_shortener` | 0.988796 | -0.000001 | 0.920365 | 0.001188 |
| `suspicious_token_count` | 0.988796 | -0.000001 | 0.920365 | 0.001188 |
| Path/query-derived group | 0.988833 | +0.000036 | 0.914161 | 0.000743 |

The scheme result is the decisive approval blocker.

## 11. Row-random diagnostic

**LEAKAGE-INFLATION DIAGNOSTIC — NOT VALID MODEL PERFORMANCE**

The diagnostic used train + validation only and did not access final test. It
ignored duplicate/domain/near-duplicate groups and produced PR-AUC 0.976305,
ROC-AUC 0.978915, recall 0.903584, and FPR 0.018514. It was *lower* than the
leakage-aware validation result, so this run did not show conventional
row-random inflation. It remains invalid for approval or performance claims.

## 12. Runtime and artifact-size estimates

- Full pre-final comparison/diagnostic run: 153.12 seconds in the recorded
  Windows/Python environment; a prior run took 175.29 seconds.
- Selected tree fit: 0.324 seconds.
- Selected tree median estimate: 0.399 ms per 1,000 validation rows.
- Selected tree parameter estimate: 6,119 bytes.
- Complete ignored research-candidate JSON with metadata/calibration: 6,693
  bytes.
- Logistic estimates were about 2.0 KB; forest estimates ranged from about
  206 KB to 489 KB and were materially slower.

These are local operational estimates, not service-level guarantees.

## 13. Recommended model candidate

Conditional research comparison: `constrained_tree`, ordinary weighting,
`max_depth=8`, `min_samples_leaf=500`.

Reason: it met the provisional operating goals, was within the configured
0.010 PR-AUC material-equivalence margin of the best forest, and won the
predeclared simpler-model tie-break. Status:
`CONDITIONAL_RESEARCH_COMPARISON_ONLY_SOURCE_SHORTCUT_BLOCK`.

This is not approval to replace the deterministic development predictor, load
the research JSON in the product, or make an empirical performance claim.

## 14. Proposed frozen approval gates

These values are **proposed, not frozen**, and require explicit human approval:

- minimum phishing recall: 0.90;
- maximum `legitimate_reference` false-positive rate: 0.01;
- 95% group-bootstrap recall lower bound: at least 0.88;
- 95% group-bootstrap FPR upper bound: at most 0.02;
- fixed calibrated operating threshold and every config/artifact digest must
  be frozen before unseal;
- source-shortcut risk must be resolved before artifact approval;
- one explicit experiment-global unseal event only.

Recommendation: do **not** freeze or unseal yet. First approve a source-shift
remediation or independent held-source evaluation plan.

## 15. Limitations

- Temporal generalization was not empirically established from PhiUSIIL.
- PhiUSIIL is one source; cross-source generalization is unmeasured.
- Source labels were not independently reverified by this project.
- `legitimate_reference` does not mean safe.
- Privacy filtering disproportionately removed phishing-labelled rows, which
  may alter the represented population.
- The accepted corpus retains a severe scheme/TLD/domain source shortcut.
- The near-duplicate algorithm is deliberately conservative and skips
  oversized buckets; it does not claim exhaustive campaign discovery.
- Calibration-set apparent quality is not an unbiased final estimate.
- No final-test metric, production artifact, product integration, message
  model, or temporal claim exists.

## 16. Tests and audits

- ML: 93 passed; branch coverage 95.04% (required 95%).
- Empirical focused suite: 26 passed across ingestion, splitting, training, and
  fail-closed boundary tests.
- ML Ruff: passed.
- ML strict mypy: passed for 17 source modules.
- Backend regression without unavailable integrations: 499 passed, 37 skipped;
  Ruff and strict mypy passed for 69 source modules.
- The backend default coverage invocation recorded the same 499 passes but
  exited nonzero at 85.26% because the stopped PostgreSQL/Mailpit environment
  skipped 37 account/persistence integration tests. No backend code changed.
- Network guard tests deny DNS and socket connection entry points and prove the
  extractor makes no destination call.
- Raw URL marker scan of the processed database and pre-final report: passed.
- Repository audit: passed; zero tracked executable model artifacts, sensitive
  environment files, or high-confidence secret matches.
- Git ignore/tracking audit: raw archive, CSV, processed databases, arrays,
  run output, and research artifact are ignored and untracked.
- Reproducibility: two full empirical runs produced the same scientific report
  SHA-256 `71825641fcf1ce87d04de923c85881b35cf096b43a21a573ca8bb274c1651251`
  and research candidate SHA-256
  `0599e2ee5e9d8da088588217ff3f09a4992d45d10825b5919da78bde8a1c9507`.

## Stop boundary

No research process remains running. The final test is sealed, no final-test
metric is present, and no empirical model is connected to the product. Await
human approval; do not begin final-test evaluation, message modeling, product
integration, or Sprint 3C.

Sprint-wide outcome and related checkpoint links: [V2 Sprint 3 closure](SPRINT_3_CLOSURE.md).

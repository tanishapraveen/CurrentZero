# Sprint 3B-URL-X1 Completion Report

Date: 2026-08-08 (America/Chicago)

Starting X0 commit: `83d457aebe67ca9cca1b8b6bac074a641dbe5498`

Frozen-protocol commit: `61df233381024cad4e79cbe77f5d593b7adb542e`
Classification: **Private anti-phishing research / source-shift evaluation**

X1 is complete. The fixed 26-feature PhiUSIIL reference transferred poorly to
PhreshPhish, as did the fixed HTTPS and scheme-controlled references. This is
a negative scientific result, not a product-model comparison or approval.
PhreshPhish is now `CONSUMED_FOR_MODEL_DEVELOPMENT_DECISIONS` and cannot be
used again as an untouched evaluation source.

Both PhiUSIIL final tests remain sealed. No candidate was trained, selected,
recalibrated, or threshold-tuned on PhreshPhish. No artifact, gate, feature
schema, product predictor, API, Flutter screen, message model, or Sprint 3C
work was authorized or changed.

## 1. Projected and actual transfer

The protocol froze 11,478,108 selected-column bytes plus 45,386 Parquet
footer/trailer bytes, for **11,523,494 expected response-body bytes**. The
actual transfer was exactly **11,523,494 bytes** across 147 exact HTTP 206
responses from the approved pinned Hugging Face CDN host. That is 0.12559% of
the 9,175,760,158-byte full test shards; 9,164,236,664 full-shard bytes were
avoided. HTTP/TLS framing is not included.

Only `sha256`, `url`, `label`, `date`, and `target` were projected. HTML,
language fields, the train split, and benchmarks were not acquired. Remote
HTML bytes, projection/HTML overlaps, transport-cache files, and cache bytes
were all zero.

## 2. Exact test rows

All 21 official test shards produced **168,060 rows**, exactly matching the
pinned X0 footers. Processing used 175 guarded in-memory batches.

## 3. Class counts

| Stage | Benign | Phish | Total |
| --- | ---: | ---: | ---: |
| Pinned source rows | 91,260 | 76,800 | 168,060 |
| Accepted after privacy/validation | 84,829 | 67,190 | 152,019 |

Source labels remain publisher-provided research labels. `benign` is not a
claim that a destination is currently safe.

## 4. Published count discrepancy

The publisher card states 76,876 test phishing rows, while the immutable
shards contain 76,800: a difference of 76. The discrepancy remains an
**unresolved publisher-metadata mismatch**. X1 used the observed pinned shard
count and did not rewrite the publisher statement.

## 5. Privacy quarantine

**15,938 rows** were privacy-quarantined before feature extraction. Reason
counts overlap when one row triggers more than one rule:

| Safe reason category | Count |
| --- | ---: |
| Apparent phone number | 13,177 |
| Token-like value | 3,999 |
| Apparent email address | 1,006 |
| Sensitive query parameter | 456 |
| Embedded credentials | 71 |
| Private identifier | 36 |

Another 103 rows were excluded for transformation failure. The accounting
identity is exact: 152,019 accepted + 15,938 quarantined + 103 excluded =
168,060 observed. No quarantined value appears in evidence or documentation.

## 6. Accepted evaluation rows

The accepted set contains 152,019 rows: 84,829 benign and 67,190 phish. It has
152,004 privacy-safe normalized-identity groups and no duplicate opaque source
identifier. Accepted-record digest:
`8ac640ea5a81a55ab79efd7bc6469c6ddf002c7251d11d24290b588fe87e4c68`.

The privacy filter changes the evaluated population. All performance figures
apply only to the accepted rows.

## 7. Independent domain/group counts

There are **62,527** accepted registered-domain groups. Class-conditioned
support is 42,687 benign groups and 19,954 phishing groups; a domain can occur
in both classes, so class counts are not added to obtain the overall count.

## 8. Domain concentration

| Class | Rows | Groups | Effective groups | Top 1 | Top 10 | Top 100 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Benign | 84,829 | 42,687 | 282.796 | 5.328% | 11.422% | 21.811% |
| Phish | 67,190 | 19,954 | 48.980 | 13.785% | 18.716% | 47.919% |

Phishing concentration remains material even though raw domain names are
never retained or reported. Concentration is less extreme than the PhiUSIIL
HTTPS-control validation phishing class's 31.606 effective groups and 44.125%
top-ten share, but it is still too strong to ignore in interpretation.

## 9. Source-format comparison with PhiUSIIL

| Source/view and class | HTTPS | Median URL | Median host | Query prevalence | Effective domains |
| --- | ---: | ---: | ---: | ---: | ---: |
| PhiUSIIL validation benign | 100.000% | 28 | 19 | 0.000% | 20,201.000 |
| PhiUSIIL validation phish | 24.526% | 29 | 19 | 2.285% | 6,563.046 |
| PhiUSIIL HTTPS-control benign | 100.000% | 28 | 19 | 0.000% | 20,218.000 |
| PhiUSIIL HTTPS-control phish | 100.000% | 39 | 22 | 4.485% | 31.606 |
| PhreshPhish benign | 99.395% | 53 | 17 | 0.054% | 282.796 |
| PhreshPhish phish | 84.578% | 37 | 23 | 18.745% | 48.980 |

PhreshPhish materially changes scheme, length, query, TLD, and domain-family
structure. The very low cross-source ranking results show that the PhiUSIIL
references learned source-specific relationships that do not transfer.

## 10. Date and target diagnostics

Date is collection date and remains descriptive only:

- accepted benign: 2025-09-08 through 2025-12-16, zero missing;
- accepted phish: 2025-09-09 through 2025-11-06, zero missing;
- benign has an observed 38-day gap from 2025-11-07 through 2025-12-14 and a
  four-day gap around the end of October;
- phishing has one observed missing day, 2025-10-03;
- class-conditioned monthly total-variation distance is 0.265718, so class
  date behavior differs substantially.

No temporal robustness or chronological-performance claim is made.

`target` is null for every accepted benign row and present for every accepted
phishing row. There are 2,364 anonymous target categories, 25.878 effective
categories, a 12.868% top-one share, and a 51.220% top-ten share. Target was
never a predictive input, was never treated as campaign identity, and appears
only as anonymous ranks in subgroup results.

## 11. Fixed candidate identities and digests

| View | Artifact digest | Model digest | Frozen threshold |
| --- | --- | --- | ---: |
| Development policy | `8df89abc99dd922ca31b5a5a1e51cc5d0afde6f4389bc7eaf4b4ca340ee11c48` | n/a | 0.5 ordinal boundary |
| Original PhiUSIIL reference | `8bbf465ff2af0375a2270c1bc25ae0ad5624dc094c683ba1d90886a5b21051cb` | `b7ef5587a8343ce9811486373384b4217bd383c069af18973b404a53808d1504` | 0.8777070875 |
| HTTPS-control reference | `9073d170bee8066218e591eb8a5eb73b5d1e1ff8b14bf4aab557d6a0b20564e6` | `971b6ba981a0736e5f3b2d2154a0c9bbd64ba68dce8a61a334a9c3fc6377d433` | 0.2559903153 |
| Scheme-controlled research view | `d57afaaf72ad026ad0f3cd6e8440437245bda51e989d86b201b5a78b43748b14` | `60649755fe36c850122606ac6df22f842b93e780aa37c4f593837cc7a6b0940d` | 0.4845678694 |

All identities, feature views, tree parameters, calibration values, thresholds,
seeds, metrics, subgroups, bootstrap, and failure criteria were frozen in
protocol SHA-256
`bef50e2e71391ceca5be115bc1cd2c9bf10f64da65a89a6836e0e7ce81c912fd`
before a PhreshPhish test URL was accessed.

## 12. One-time source-shift metrics

| Fixed view | TN | FP | FN | TP | Precision | Recall | F1 | FPR | PR-AUC | ROC-AUC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development policy | 84,752 | 77 | 65,657 | 1,533 | .952174 | .022816 | .044564 | .000908 | n/a | n/a |
| Original reference | 14,215 | 70,614 | 30,958 | 36,232 | .339105 | .539247 | .416374 | .832428 | .351978 | .329991 |
| HTTPS control | 13,166 | 71,663 | 18,007 | 49,183 | .406989 | .731999 | .523123 | .844794 | .348750 | .343243 |
| Scheme controlled | 9,912 | 74,917 | 14,102 | 53,088 | .414734 | .790118 | .543948 | .883153 | .336104 | .294499 |

Specificity/FNR respectively were .999092/.977184, .167572/.460753,
.155206/.268001, and .116847/.209882 in table order. Every candidate completed
with zero scoring failures. Candidate runtimes were 9.666, 4.497, 4.932, and
4.317 seconds. Runtime is operational evidence, not a reproducibility claim.

## 13. Calibration transfer

| Probabilistic view | Brier | Log loss | ECE |
| --- | ---: | ---: | ---: |
| Original reference | .602904 | 8.026494 | .603686 |
| HTTPS control | .529528 | 6.098983 | .509518 |
| Scheme controlled | .539424 | 5.241952 | .529690 |

Calibration transfer failed badly for every fixed probabilistic view. No
PhreshPhish recalibration was performed. Development policy has no probability,
so Brier, log loss, ECE, PR-AUC, and ROC-AUC are correctly unavailable rather
than fabricated.

## 14. Subgroup results

Forty-four frozen subgroup definitions were evaluated per candidate; 42 met a
two-class or class-conditional support rule. Every result reports row and
independent-group counts. Unsupported two-class metrics are withheld.

Important supported failures include:

- original-reference recall fell to .016393 for anonymous target rank 018
  (610 rows, 82 domain groups), .051457 for rank 003 (4,392/115), and .077179
  for rank 004 (3,304/114);
- HTTPS-control recall fell to .330709 for rank 020 (508/327) and .347011 for
  rank 014 (853/62); rare-domain recall was .598051 with .789513 FPR;
- scheme-controlled rare-domain recall was .695421 with .819311 FPR;
- the development policy had zero recall in several adequately supported
  anonymous target groups.

These anonymous target strata diagnose instability; they do not identify a
brand, sender, campaign, or attacker.

## 15. Group-aware uncertainty

The frozen method used 500 registered-domain cluster bootstrap replicates,
seed 20260808, and 95% percentile intervals.

| View | Recall 95% interval | FPR 95% interval |
| --- | --- | --- |
| Development policy | [.017245, .028672] | [.000658, .001193] |
| Original reference | [.445705, .618682] | [.825201, .839640] |
| HTTPS control | [.719329, .742206] | [.835478, .853931] |
| Scheme controlled | [.773246, .804673] | [.875047, .891934] |

The intervals do not rescue any candidate: the controls' higher recall comes
with extremely high benign false-positive rates.

## 16. Transfer classification

The frozen multi-criterion rubric gives **C. Poor transfer** overall and for
all four references. The original 26-feature reference triggered every frozen
poor-transfer condition: recall below .60, FPR above .20, PR-AUC below .70,
ECE above .15, recall loss above .20 from its frozen PhiUSIIL baseline, and an
adequately supported subgroup below .40 recall.

This is not a declaration that a newly changed model was independently
validated. It is evidence that the unchanged PhiUSIIL references do not
generalize adequately to this independent source.

## 17. Recommended scientific next step

- Do not approve or integrate the current 26-feature candidate as a standalone
  detector.
- More source-diverse training is scientifically justified, but is not
  authorized by X1.
- Consider a feature-schema revision through a separately approved pre-data
  protocol; do not remove features post hoc from these outcomes.
- Keep a URL model as one bounded component of a larger evidence-based
  detector rather than the sole decision source.
- Any future pooled, retrained, recalibrated, threshold-adjusted, or
  schema-revised candidate needs a new untouched source with adequate
  independent-domain support. PhreshPhish cannot be that source again.

No numerical gate is frozen and neither PhiUSIIL final test should be unsealed.

## 18. Raw-data and cache deletion verification

No full Parquet shard was downloaded. Raw URL objects existed only in bounded
in-memory shard processing and were released before the next shard. No raw URL,
path, query, fragment, HTML, target name, or row-level feature file was written.
The isolated runtime directory is absent after completion. Hugging Face cache
snapshots were identical before and after; created files/bytes were zero.

The only local ignored state retained is the safe one-time consumption
registry. It contains protocol/result digests, candidate view IDs, timestamps,
and state—no row data. The committed result contains safe aggregates only.

## 19. Reproducibility

- Frozen protocol SHA-256:
  `bef50e2e71391ceca5be115bc1cd2c9bf10f64da65a89a6836e0e7ce81c912fd`.
- Safe result SHA-256:
  `6a502369f5119d639a58d02442537a0fac5131b628c7ffdf54c672178fd373de`.
- Candidate-report digest:
  `3343e4d4218bd1ddca3cf309c09d288118bdeba02458696548f8852c0390cd84`.
- Opaque source-identifier aggregate digest:
  `c1880505a1d0d0ed556d10feca03109db670d56f1ce0e4e91b94da4e60d7ba3c`.

All three fixed models and calibrators reconstructed exactly before acquisition
and matched the frozen digests. Protocol, result, and registry cross-digests
and canonical JSON were revalidated after scoring. The score is intentionally
not rerun: one-time consumption is part of the reproducibility boundary, not a
defect to bypass.

## 20. Tests, audits, and coverage

- Focused X0/X1 tests: 16 passed.
- Full ML suite: 120 passed; 95.27% branch coverage against the 95% gate.
- Ruff formatting/check: passed for 40 ML/X0/X1 files.
- Strict mypy: passed for 18 ML source modules and four X0/X1 script/test files.
- Bandit: passed; only the already reviewed SQL `nosec` warning was emitted.
- `pip check`: passed.
- Repository audit: all checks passed; zero history-secret matches, tracked
  sensitive environment files, or executable model artifacts/loaders.
- Canonical JSON, protocol/result/registry cross-digests, privacy accounting,
  exact transfer, zero HTML, zero raw-marker, ignore/tracking, forbidden
  artifact, and temporary-state checks passed.
- No dependency changed in X1. X0's reviewed locked environment had no known
  vulnerabilities. A post-X1 live PyPI re-query was blocked by the sandbox
  before connecting and is not represented as a new vulnerability-audit pass.

## 21. Files changed

Created:

- `scripts/phreshphish_x1.py`;
- `ml/tests/test_phreshphish_x1.py`;
- `ml/configs/phreshphish_x1_protocol.json`;
- `ml/configs/phreshphish_x1_results.json`;
- this completion report.

Relevant governance, assumptions, decisions, limitations, privacy, security,
testing, reproducibility, evaluation, changelog, and ML README documents were
updated. No backend, API, database, Flutter, predictor, feature-schema,
confidence, risk-policy, or production file changed.

## 22. Commits

- `61df233381024cad4e79cbe77f5d593b7adb542e` — froze code, tests, candidate
  digests, thresholds, metrics, subgroup rules, and failure criteria before
  test access.
- The focused result/documentation completion commit is reported at final
  handoff because a commit cannot truthfully contain its own object ID.

## 23. Services and process shutdown

No PostgreSQL, Mailpit, FastAPI, Flutter, ChromeDriver, browser, model-training,
or destination-inspection service was started for X1. The final handoff records
the post-gate listener/process check.

## 24. Working tree and stop

The safe result and documentation are committed only after final scans. The
handoff reports the final commit and clean status. Stop after X1: do not begin
retraining, pooled training, feature changes, gate freezing, final-test
unsealing, artifact approval, product integration, message modeling, or Sprint
3C without a new explicit approval.

Sprint-wide outcome and related checkpoint links: [V2 Sprint 3 closure](SPRINT_3_CLOSURE.md).

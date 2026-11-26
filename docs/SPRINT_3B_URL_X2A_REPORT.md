# Sprint 3B-URL-X2A Completion Report

Date: 2026-08-08 (America/Chicago)

Starting X2A protocol commit: `e5539e6cf3f5a9bfc6d197f14be419d9a8cb44d8`

Schema-correction commit: `c79f0b77efbfdef99e2a7b960289aa0d0209e45a`

Acceptance-remediation commit: `af5a050b63a175749d6e1596c927bcd2ba3d7de1`

Classification: **Private anti-phishing research and model development only**

X2A is complete. It produced a privacy-normalized, cross-source development
pool from PhiUSIIL NON-FINAL rows and the official PhreshPhish TRAIN split.
It did not train, calibrate, select, package, or integrate a model. The product
predictor, API risk behavior, confidence, Flutter application, saved history,
and production configuration are unchanged.

PhreshPhish TEST remains permanently consumed for model-development decisions.
Both PhiUSIIL final tests remain sealed. No new final test was created. Sprint
3C remains blocked.

## 1. Exact PhreshPhish TRAIN transfer

The pinned sparse Parquet transport read **34,037,387 projected bytes** and
**112,549 footer/trailer bytes**, for exactly **34,149,936 response-body
bytes** across 392 exact range responses and 56 official TRAIN shards. Only
`sha256`, `url`, `label`, `date`, and `target` were projected. HTML, `lang`,
`lang_score`, benchmark payloads, and TEST rows were excluded.

HTML bytes, transport-cache files, and transport-cache bytes created were all
zero. Raw URLs existed only inside bounded processing batches. Acquisition took
1,359.916 seconds and stayed within the committed byte and memory bounds.

## 2. Rows observed

All **498,255** pinned official TRAIN rows were observed. This exactly matches
the frozen manifest and X0 inventory.

## 3. Class counts

| Stage | Benign | Phish | Total |
| --- | ---: | ---: | ---: |
| Pinned PhreshPhish TRAIN | 276,729 | 221,526 | 498,255 |
| Accepted PhreshPhish TRAIN | 276,382 | 216,063 | 492,445 |
| Accepted PhiUSIIL NON-FINAL | 114,406 | 77,412 | 191,818 |

Publisher labels are research labels. `benign` is not a claim that a current
destination is safe.

## 4. Privacy quarantine and transformation exclusions

PhreshPhish TRAIN quarantined **5,541** rows under the safe aggregate category
`post_transform_privacy_failure`; **269** additional rows were excluded as
`application_transform_failure`. The accounting identity is exact: 492,445 +
5,541 + 269 = 498,255.

The mechanically selected PhiUSIIL NON-FINAL input observed 192,109 rows,
quarantined 291 for `post_transform_privacy_failure`, excluded none, and
accepted 191,818. Safe processing quarantine entries are retained locally;
no quarantined value is retained or reported.

## 5. Accepted rows

The two accepted source pools contain **684,263 rows** before cross-source
mixed-label quarantine:

- PhiUSIIL NON-FINAL: 191,818;
- PhreshPhish TRAIN: 492,445.

After conservative mixed-label hard-component quarantine, **537,859 rows**
remain usable in development partitions. No raw URL column exists in the
private derived database.

## 6. PhreshPhish TRAIN date distribution

Dates are descriptive collection metadata, not proof of chronology or temporal
generalization. Accepted benign rows span 2024-07-31 through 2025-09-08;
accepted phishing rows span 2024-07-02 through 2025-09-08. Neither class has a
missing accepted date.

| Month | Benign | Phish |
| --- | ---: | ---: |
| 2024-07 | 146 | 51,701 |
| 2024-08 | 84,544 | 15,023 |
| 2024-09 | 75,245 | 28,248 |
| 2024-10 | 14,860 | 23,591 |
| 2024-11 | 0 | 15,329 |
| 2024-12 | 0 | 7,631 |
| 2025-01 | 0 | 22,426 |
| 2025-02 | 0 | 9,128 |
| 2025-03 | 0 | 5,449 |
| 2025-04 | 0 | 2,666 |
| 2025-05 | 0 | 0 |
| 2025-06 | 6,751 | 4,643 |
| 2025-07 | 44,584 | 13,245 |
| 2025-08 | 41,329 | 13,789 |
| 2025-09 | 8,923 | 3,194 |

The substantial class-period differences are a source-shift warning.

## 7. Registered-domain concentration

Domain names are represented only by aggregate counts and private one-way
digests in this report and derived store.

| Class | Rows | Unique groups | Effective groups | Top 1 | Top 10 | Top 100 | Singleton groups | Frequent groups |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Benign | 276,382 | 96,113 | 405.895 | 3.903% | 10.787% | 24.726% | 74.719% | 6.564% |
| Phish | 216,063 | 42,595 | 37.942 | 9.123% | 43.655% | 60.540% | 74.307% | 5.637% |

Phishing-label domain concentration is material. Domain-preserving results in
X2B must not be preferred merely because they exploit that concentration.

## 8. Target concentration

Targets are private one-way diagnostic groups and are not classifier inputs,
campaign identity, sender identity, or attacker-intent evidence.

| Class | Rows | Non-null | Null | Unique targets | Effective targets | Top 1 of non-null | Top 10 of non-null |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Benign | 276,382 | 84 | 276,298 | 1 | 1.000 | 100.000% | 100.000% |
| Phish | 216,063 | 216,063 | 0 | 1,580 | 2.602 | 60.911% | 87.888% |

The extreme target imbalance is a source-construction diagnostic. Target is
excluded from phishing classification.

## 9. Cross-source overlap counts

| Relationship | Duplicate groups | Rows in duplicate groups | Cross-source groups | Cross-source rows | Mixed-label groups | Oversized groups skipped |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Exact identity | 448 | 896 | 109 | 218 | 0 | 0 |
| Application-normalized identity | 1,779 | 3,562 | 1,013 | 2,026 | 2 | 0 |
| Privacy-redacted template | 13,704 | 423,897 | 833 | 312,444 | 721 | 63 |

The bounded near-duplicate pass added 1,453,471 hard-isolation edges, including
134,527 cross-source edges. Edge counts are not independent family counts.

## 10. Leakage-component statistics

- hard components before domain grouping: 478,667;
- largest usable hard component: 506 rows;
- median and 95th-percentile hard-component size: 1 row;
- mixed-label hard components: 996;
- rows quarantined from those components: 146,404;
- label-homogeneous domain groups hard-isolated: 238,390;
- mixed-label domain groups retained as diagnostics only: 266;
- oversized domain groups retained as diagnostics only: 5;
- final source-aware partition units: 342,052.

No exact, normalized, eligible-template, or hard component crosses a
development partition. No otherwise usable row is unassigned.

## 11. Train, validation, and calibration counts

| Partition | Phi benign | Phi phish | Phresh benign | Phresh phish | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Training | 78,067 | 47,408 | 125,934 | 125,092 | 376,501 |
| Validation | 16,729 | 10,159 | 26,986 | 26,805 | 80,679 |
| Calibration | 16,729 | 10,159 | 26,986 | 26,805 | 80,679 |

The realized split is exactly 70% / 15% / 15% at aggregate level, subject to
whole relationship groups. Both sources and both classes are present in every
partition. No final partition was created.

## 12. Source representation balance

The usable development pool contains 179,251 PhiUSIIL rows and 358,608
PhreshPhish rows. Training contains 125,475 PhiUSIIL rows and 251,026
PhreshPhish rows; validation and calibration each contain 26,888 PhiUSIIL rows
and 53,791 PhreshPhish rows.

X2B can derive natural pooled, source-balanced, source/class-balanced,
group-capped, single-source, and held-source-out training views from these
partitions without changing partition membership. Source identity is a
diagnostic target only and is not a phishing-classifier feature.

## 13. Finalized `url-text-normalized-1.0.0` contract

The shared source-independent transform applies the application parser and
unchanged `url-lexical-1.0.0` extractor, then replaces userinfo, IP hosts,
emails, phones, UUIDs, codes, long numeric IDs, tokens, high-entropy private
IDs, query values, embedded URLs, and fragment contents. Arbitrary query keys
map only to authentication, payment, redirect, tracking, neutral, or unknown
categories.

Input is bounded at 2,048 characters and 8,192 UTF-8 bytes. Output is bounded
at 4,096 characters per representation. The same implementation processed both
sources and is the required future-runtime preprocessing reference. This is a
private research contract, not `url-lexical-2.0.0` or a public API schema.

## 14. Domain-preserving representation

`domain-text-preserving` retains privacy-safe hostname text and the selected
suffix form. It measures maximum lexical signal but carries the greatest
memorization and source-shortcut risk. It is a diagnostic candidate, not the
default merely because it may score better.

Across the 4,000-row source/class-balanced capacity sample, its three suffix
forms contained 112,994 to 118,147 distinct 3-5 character n-grams.

## 15. Registered-domain-masked representation

`registered-domain-masked` replaces registered-domain and subdomain lexical
identity with label-role and length-shape placeholders while retaining approved
structure. Its suffix forms contained 40,081 to 43,405 distinct sampled
n-grams. X2B must report this representation as the required domain-
memorization generalization diagnostic.

## 16. TLD/suffix ablation

Both domain representations have three frozen suffix modes:

- suffix text retained;
- suffix category and label-length shape only;
- suffix lexical identity removed.

No live TLD-reputation service or destination contact is used. X2B must treat
suffix identity as a shortcut diagnostic rather than a reputation fact.

## 17. Hashing dimension and collision analysis

Character hashing is deterministic MurmurHash3 with seed behavior fixed by the
implementation, 3-5 character n-grams, unsigned values,
`alternate_sign=false`, float32 sparse values, and L2 normalization. It fits or
persists no vocabulary. Hashing is not encryption.

| Buckets | Worst sampled collision fraction | Worst estimated full CSR bytes |
| ---: | ---: | ---: |
| 2^18 (262,144) | 19.590% | 890,769,808 |
| 2^19 (524,288) | 10.519% | 890,846,184 |
| 2^20 (1,048,576) | 5.508% | 890,889,216 |

Under the predeclared lowest-worst-collision rule, **2^20 buckets** is selected
for future X2B experiments. No matrix or classifier was trained in X2A.

## 18. Estimated X2B memory and runtime

At 2^20 buckets, estimated full sparse CSR storage ranges from approximately
469 MB to 891 MB per representation (excluding estimator, index, temporary,
and process overhead). Holding all six at once would require about 4.26 GB just
for estimated CSR arrays, so X2B should materialize/evaluate bounded views
sequentially.

The 4,000-row capacity samples took 3.15 to 6.49 seconds per representation on
this Windows research computer. A simple linear extrapolation is roughly 7 to
15 minutes per full representation and about 62 minutes for all six
sequentially. These are planning estimates, not measured X2B training times;
actual vectorization, solver, cross-validation, and source-diagnostic costs
must be measured in X2B.

## 19. Source-prediction diagnostic readiness

The unchanged lexical vector, domain-preserving text, domain-masked text, and
partitioned source labels are available for the frozen future diagnostic. The
diagnostic has status `ready_for_x2b_not_run`. Source identity was not supplied
to a phishing classifier and no source classifier was trained in X2A.

## 20. Tests and coverage

- focused X2A leakage/privacy acceptance regressions: 9 passed;
- complete ML suite: 151 passed;
- branch-aware coverage: 95.25% against the 95% gate;
- Ruff formatting and lint: passed for 50 ML/script files;
- strict mypy: passed for 23 source files;
- pre-access revision, split, schema, projection, byte, privacy, and sealed-
  source checks: passed.

The first live acquisition stopped safely before persisting a PhreshPhish row
when the pinned Arrow text columns were observed as `large_string` rather than
the predeclared `string`. The user approved the exact four-type correction;
the correction and regression were committed before the successful retry.

The first full-data partition audit exposed an empty validation split caused
by an isolation-local greedy objective. A focused global-balance correction and
regression were committed. Only reproducible derived partition annotations
were cleared; all 684,263 accepted records and 6,101 source-processing
quarantine records were preserved. The corrected rebuild has both sources and
classes in all partitions.

Primary execution and gate commands were run from the repository root, except
the `..\.venv` pytest/mypy commands, which were run from `ml/`:

```powershell
.\.venv\Scripts\python.exe scripts/phreshphish_x2a.py --validate-preaccess
.\.venv\Scripts\python.exe scripts/phreshphish_x2a.py --process-phiusiil
.\.venv\Scripts\python.exe scripts/phreshphish_x2a.py --acquire-phreshphish-train --authorize-approved-train-acquisition
.\.venv\Scripts\python.exe scripts/phreshphish_x2a.py --build-partitions
.\.venv\Scripts\python.exe scripts/phreshphish_x2a.py --analyze
..\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff format --check ml scripts/phreshphish_x2a.py
.\.venv\Scripts\python.exe -m ruff check ml scripts/phreshphish_x2a.py
..\.venv\Scripts\python.exe -m mypy --config-file pyproject.toml
.\.venv\Scripts\python.exe -m bandit -q -r ml/src scripts/phreshphish_x0.py scripts/phreshphish_x1.py scripts/phreshphish_x2a.py
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe scripts/audit_repository.py
```

## 21. Privacy, network, and repository audit results

The final representation audit reports:

- prohibited raw-data columns: zero;
- residual query values: zero;
- residual fragment values: zero;
- residual userinfo values: zero;
- persisted vocabulary artifact: false;
- raw URLs retained or logged: false;
- hashing described as encryption: false;
- external destination contact: false;
- HTML transfer: zero bytes;
- transport cache creation: zero files and zero bytes.

Ruff formatting/lint and strict mypy passed. Bandit reported zero security
findings after the fixed allowlisted research SQL identifiers and the literal
`<TOKEN>` redaction marker were documented at their exact sites. `pip check`
reported no broken requirements. The repository audit passed every check with
zero secret-history matches, tracked sensitive environment files, executable
model artifacts/loaders, or missing ignored-path probes. Generated-evidence
digests, exact counts, raw-column absence, three-way balance, sealed/consumed
states, and ignored/private path behavior all passed. No dependency changed in
X2A, so a new online vulnerability claim is not made.

The privacy audit failure from the first analysis was a position-
blind audit defect, not evidence that original private component values were
persisted; its component-aware regression now rejects unsafe authority/query/
fragment structures without treating safe path punctuation as component data.

## 22. Files changed

X2A created the frozen protocol/configuration, shared URL-text transformation,
hashing/capacity analysis, private cross-source dataset builder, hierarchical
leakage/partition implementation, governed TRAIN acquisition script, and their
tests. This report and relevant assumptions, decisions, limitations, privacy,
testing, scope, governance, reproducibility, training, model/dataset-card, and
changelog records are updated at completion.

No backend runtime, API, Flutter, product predictor, risk/confidence policy,
database migration, account/history behavior, or production configuration was
changed.

## 23. Commits

- `e5539e6cf3f5a9bfc6d197f14be419d9a8cb44d8` - froze the complete X2A
  protocol, privacy pipeline, transport, graph, capacity analysis, and tests
  before TRAIN acquisition;
- `c79f0b77efbfdef99e2a7b960289aa0d0209e45a` - corrected the four observed
  pinned Arrow text types and added the pre-network schema regression;
- `af5a050b63a175749d6e1596c927bcd2ba3d7de1` - corrected the partition
  objective and component-aware privacy audit with regressions;
- the focused completion-documentation commit is reported at final handoff
  because a commit cannot truthfully contain its own object ID.

## 24. Generated-data retention state

The ignored local directory
`ml/data/processed/x2a-url-development-1.0.0/` retains a roughly 1.32 GB private
SQLite development store plus four safe aggregate/reproducibility JSON reports.
It contains privacy-normalized text, engineered vectors, one-way grouping
digests, labels, safe date/TLD metadata, and partition annotations, but no raw
URL column, raw query, fragment, userinfo, HTML, or vocabulary artifact.

It is approved only for the private X2B research window. It is excluded from
Git and public redistribution and must be deleted at the end of that approved
research/rights window. Transport caches were not retained.

## 25. Service and process shutdown

No PostgreSQL, Mailpit, FastAPI, Flutter, ChromeDriver, product, active-
inspection, destination-fetch, or model-training service was required for
X2A. The final handoff records the post-gate process and listener check.

## 26. Working tree and stop

The final handoff records the completion commit and clean working-tree status.
Stop after X2A. Do not train X2B, unseal either PhiUSIIL final test, reuse
PhreshPhish TEST, acquire another external source, change the product, begin
message modeling, or begin Sprint 3C without a new explicit approval.

Sprint-wide outcome and related checkpoint links: [V2 Sprint 3 closure](SPRINT_3_CLOSURE.md).

# Sprint 3C-B1M Completion Report

Date: 2026-08-15

Classification: private deterministic B1 reconstruction; research only

Starting checkpoint: `cd7ca85ce8cf485726e2d38da6a4286cba672c93`

Frozen protocol SHA-256:
`47ca56aaa5bdb35edb929d60a2eea67c6723a49356a249cb26e10de39d045d5c`

## Outcome

Sprint 3C-B1M passed. B1 was reconstructed twice from the frozen private
development inputs in two independent CPython processes. Run A and Run B are
byte-identical where required, reproduce the frozen X2B aggregate evidence
within the predeclared tolerances, and match the strict runtime scorer. The
artifact remains private, ignored, dark, `research_only`, and production-
forbidden.

This proves deterministic reconstruction under the recovered B1M environment.
It does not prove identity with the original unretained X2B estimator, external
confirmation, product-beta approval, or production approval.

## Run A and Run B

| Check | Run A | Run B | Result |
| --- | --- | --- | --- |
| Manifest SHA-256 | `180c73b2f88e52bf8944ab2ee285efa2b21003c4b969d2980cc83a3fc00125d6` | same | PASS |
| Coefficient SHA-256 | `2986671a6ecd3b858bce30315f0f93d3ff383f1540163d5455cbe443c13822d1` | same | PASS |
| Parity-reference SHA-256 | `6bd1f695d2b4d9dbb2c86f9d41e78187a62f9eff8ddcc3ce0391ef8c52343cc1` | same | PASS |
| Package bytes | 4,198,832 | 4,198,832 | PASS |
| Independent process and clean directory | yes | yes | PASS |

Coefficient payload, intercept, calibrator coefficient/intercept, threshold,
preprocessing/hashing metadata, canonical JSON, manifest, file sizes, and every
per-file digest are identical. Neither run reused the other's estimator,
parameters, calibrator, or files.

## Artifact identity and semantics

- ID: `x2b-b1-domain-preserving-source-class-balanced`
- version: `1.0.0-research.1`
- schema: empirical URL research artifact 2.0.0
- approval: `research_only`
- synthetic: false
- total bytes: 4,198,832
- coefficient payload: 1,048,576 little-endian float32 values / 4,194,304 bytes
- base intercept: float32 `0.006906390190124512`
- calibration: logistic regression on uncalibrated positive-class probability
- calibration coefficient: float64 `9.547030585819567`
- calibration intercept: float64 `-3.631444894814028`
- threshold: `0.6245134472846985` on uncalibrated positive-class probability

## Frozen X2B metric parity

Reconstruction matched all frozen pooled and per-source validation and
calibration targets within the predeclared tolerances. Main pooled values:

| Metric | Reconstructed value |
| --- | ---: |
| PR-AUC | 0.9933596045665355 |
| ROC-AUC | 0.9941187510275353 |
| Recall | 0.9032572232442376 |
| FPR | 0.010339700331693926 |
| TN / FP / FN / TP | 43,263 / 452 / 3,576 / 33,388 |
| Brier score | 0.029816440390350876 |
| Log loss | 0.11784313273399631 |
| ECE | 0.014790222948936858 |

No tolerance, threshold, row selection, sampling, weight, or calibration rule
was changed after observing results.

## Prediction, threshold, and dark Role-B parity

The reconstructed scikit-learn estimator, strict packaged-artifact scorer, and
3C-A sparse runtime agree on normalized representations, sparse indices and
values, uncalibrated probability, calibrated probability, and threshold
Boolean for the approved private reference cases. Runtime scoring reproduces
float32 CSR accumulation and native float32 sigmoid behavior exactly.

The real package produced available internal signals through
`role-b-research-policy-1.0.0`, while returned `AnalysisResult` objects and
their serialized Risk, Confidence, Evidence, Investigator, Knowledge Check,
history, and other public content remained byte-equivalent. Production with
empirical enablement fails during typed settings validation before artifact
parameters are loaded.

## Real B1 benchmark

The inert-fixture benchmark used 20 fresh processes, 100 validated reloads,
1,000 sequential inferences, and 100 batches of eight concurrent requests.

| Stage | p50 ms | p95 ms | p99 ms | max ms |
| --- | ---: | ---: | ---: | ---: |
| Fresh-process load | 832.624 | 888.001 | 908.574 | 908.574 |
| Validated reload | 72.439 | 95.209 | 103.946 | 104.213 |
| Normalization | 0.202 | 0.440 | 1.021 | 39.108 |
| Hashing | 0.688 | 1.597 | 2.781 | 10.562 |
| Scoring | 0.119 | 0.268 | 0.503 | 1.981 |
| Calibration | 0.001 | 0.003 | 0.004 | 0.059 |
| Total inference | 1.038 | 2.436 | 4.403 | 48.702 |
| Eight-request concurrency | 1.096 | 3.674 | 9.955 | 18.882 |

Steady incremental memory was 4.269 MiB and peak incremental memory was 8.279
MiB. Every mandatory inference, concurrency, maximum-request, and memory bound
passed. Fresh-process p95 missed the provisional 100 ms target; this is a LOW /
NON-BLOCKING ENGINEERING PERFORMANCE TARGET MISS. SHA-256, schema, numeric,
path, symlink, and size validation remain enabled.

## Privacy, rights, and private files

The artifact and run roots are ignored and absent from Git. Safe JSON scans
found no raw URL, query value, fragment, password, credential, or token value.
No external/sealed test was accessed, PhreshPhish TEST was not reused, no new
dataset was downloaded, and no artifact was uploaded.

Generated private files are:

- canonical five-file B1 package under
  `ml/artifacts/private/x2b-b1-domain-preserving-source-class-balanced/`;
- Run A and Run B package copies and private parity references under
  `ml/runs/private/b1m/`;
- canonical private parity and reproducibility evidence;
- aggregate benchmark and coverage evidence.

Rights remain **PRIVATE / RESEARCH_ONLY / ANTI-PHISHING RESEARCH USE**. Public
distribution and production use remain blocked.

## Regression and audit gate

- ML: 255 passed; exact branch-aware coverage 95.19826964671954%.
- Backend with disposable PostgreSQL: 622 passed, 3 expected skips; exact
  branch-aware coverage 95.44228311798949%.
- Explicit private B1 backend tests: 2 passed.
- Explicit Mailpit integration: 1 passed.
- Alembic: head `410d5679314f`; no schema drift.
- OpenAPI and contract fixture regeneration: byte-identical.
- Flutter: 125 tests passed; format and analysis passed.
- Real ChromeDriver critical flow: passed after a focused stable-key E2E test
  correction; application behavior was unchanged.
- Ruff, strict mypy, Bandit, `pip check`, Python dependency audits, Dart OSV
  audit, repository/history secret audit, ignored-artifact checks, and private
  JSON privacy scan: passed.

- JavaScript Web release build: passed with the documented
  `--no-wasm-dry-run` toolchain workaround.
- Android debug APK: built successfully. Official Android build-tools 36.0.0
  `apksigner` reports `Verifies`, v2=true, one RSA-2048 Android Debug signer;
  APK SHA-256 is
  `7aaa198dbeea41a0834b0272da5c73c09038afffa061717602d3d0e3c7a58092`.

## Retention decision

The development database is exactly 1,323,446,272 bytes with SHA-256
`86690a2ee4a33d44a0d2aa858f2c79d38738520fe07ccf634912af380301777b`.
Private B1M run/evidence files total 9,717,438 bytes. Of those, 9,668,883 bytes
are removable temporary/run copies if the 48,555-byte canonical parity and
reproducibility evidence is retained. The 4,198,832-byte canonical artifact
must remain for runtime parity work.

Deleting the database prevents future reconstruction from the frozen rows; it
would leave only the already-materialized package and its integrity/parity
evidence. On 2026-08-15, the project owner selected the historical
retain-through-deadline option. At this checkpoint, the private database,
canonical artifact, parity evidence, and temporary B1M run evidence therefore
remained private, ignored, and unchanged through 2026-09-10; no private data
had yet been deleted. This historical status was superseded by the
[September 13 retention closure](SPRINT_3_RETENTION_DELETION_REPORT.md).

## Commands executed

- `scripts/b1_materialize.py --run A`, `--run B`, and `--finalize` in separate
  pinned interpreter processes;
- `scripts/benchmark_b1_runtime.py` against the canonical private package;
- focused B1 materialization/runtime/private-artifact pytest selections;
- complete ML pytest with branch coverage and complete backend pytest through
  the disposable-PostgreSQL runner;
- explicit Mailpit integration, Alembic upgrade/current/check, and schema-drift
  checks;
- OpenAPI and contract-fixture regeneration with byte comparison;
- ML/backend Ruff, strict source mypy, Bandit, `pip check`, and `pip-audit`;
- Flutter tests, Dart format, Flutter analysis, ChromeDriver E2E, JavaScript Web
  release build, Android debug APK build, and official APK signature check;
- Dart hosted-package OSV query, repository/history audit, Git/private-artifact
  inventory, privacy pattern scan, release-version check, and whitespace/status
  checks.

## Files changed

- B1 streaming reconstruction, calibration, packaging, reproducibility, and
  benchmark modules/scripts;
- strict backend float32 runtime parity implementation and focused tests;
- opt-in real-private-artifact dark/production tests;
- stable browser E2E selector regression correction;
- assumptions, decisions, architecture, security, privacy, testing, training,
  model-card, reproducibility, engineering-gate, and completion documentation.

Sprint 3C-B1M stops here. It does not begin product activation, Level 2, B2,
external evaluation, or Sprint 3C continuation.

## Commit, shutdown, and workspace state

One focused Sprint 3C-B1M closure commit contains the approved implementation,
tests, E2E selector correction, and documentation; its final ID is reported in
the handoff because a commit cannot reliably contain its own hash. PostgreSQL
and Mailpit were stopped and removed cleanly after the gate. No listener
remained on ports 8000, 7357, 4444, 45432, 41025, or 48025, and no repository
FastAPI, Flutter, ChromeDriver, pytest, materialization, or benchmark process
remained. The tracked working tree was clean; ignored private B1 artifacts and
research evidence remain intentionally present pending the retention decision.

Sprint-wide outcome and related checkpoint links: [V2 Sprint 3 closure](SPRINT_3_CLOSURE.md).

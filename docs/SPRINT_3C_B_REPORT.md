# Sprint 3C-B Completion Report

Status: complete on 2026-08-15 with `ROLE_B_SHADOW_POLICY_FAIL`.

This is a research-only dark development-evidence result. It is not an
independent evaluation, does not establish Level-2 readiness, and does not
change any public detector result or product behavior.

## Frozen identities

- protocol/corpus freeze commit: `3f4d48d`
- pre-observation runner commit: `e7deb54`
- protocol SHA-256:
  `c9a5d7a4019e3f9c2eeee99d89e29e7830e554aa2082593a7126c9a776f47bfd`
- authored corpus SHA-256:
  `d5b925f483a7a327a0e9d084d3835c4053ab5c7a7f316e4f2ef3775ac7623f76`
- B1 manifest SHA-256:
  `180c73b2f88e52bf8944ab2ee285efa2b21003c4b969d2980cc83a3fc00125d6`
- development database SHA-256:
  `86690a2ee4a33d44a0d2aa858f2c79d38738520fe07ccf634912af380301777b`
- database bytes: `1,323,446,272`
- database schema SHA-256:
  `b05a20d1e714c834dbc21f27851f2afa6cbeea8915cbef8c29e3bc68c1dfdcbb`
- policy: `role-b-research-policy-1.0.0`
- threshold: `0.6245134472846985` on uncalibrated positive probability
- retention deadline: 2026-09-10; unchanged

The protocol and all 148 authored cases were committed before any private
validation-row access. The runner and tests were committed before the observed
run. B1, the threshold, preprocessing, hashing, calibration, and Role-B policy
were not changed.

## Accounting and containment

- 148/148 authored cases accounted for
- 36/36 truth-table combinations passed
- 80,679/80,679 private validation rows accounted for in one complete stream
- evaluated: 80,679; unavailable: 0; artifact failures: 0
- artifact loads: 1; artifact validations: 1; bounded artifact reads: 5
- evaluation-process inferences: 80,827 (148 authored + 80,679 private)
- database pre/post SHA-256, byte count, schema, metadata, and aggregate counts:
  identical
- row-level research output persisted: none
- public result equivalence: 148/148; unchanged
- network destination contact: none

Private deterministic claims are limited to risk and confidence semantics that
can be reconstructed exactly from the stored 26-value lexical vector. Private
rows were not treated as full live-service results, and readable destinations
were not reconstructed. Authored inert URLs separately proved full passive
service behavior and public-result identity.

## Development shadow metrics

The policy preserved 46,852 results (58.0721%) and proposed 33,827 escalations
(41.9279%). It proposed 30,775 Low-to-Caution escalations and 3,052
Caution-to-High escalations. Confidence was reduced for 504 rows (0.6247%).

Relationships were: 11,232 supported by medium/high deterministic evidence;
4,039 weak deterministic context; 20,846 model-only concern; 275
empirical-negative disagreement; and 44,287 uncertain.

| Frozen gate | Observed | Result |
|---|---:|---|
| Overall benign concern-FPR increase <=0.50 pp | 1.0317 pp | FAIL |
| PhiUSIIL benign concern-FPR increase <=1.00 pp | 0.0359 pp | PASS |
| PhreshPhish benign concern-FPR increase <=1.00 pp | 1.6490 pp | FAIL |
| Overall benign High-FPR increase <=0.25 pp | 0.0023 pp | PASS |
| Each-source benign High-FPR increase <=0.50 pp | max 0.0037 pp | PASS |
| Low-to-Caution precision >=80% | 98.5345% | PASS |
| Caution-to-High precision >=90% | 99.9672% | PASS |
| B1-negative among deterministic Caution phishing <=10% | 7.1516% | PASS |
| B1-negative among deterministic High phishing <=5% | 0% | PASS |
| Labeled escalation support >=200 per branch | 30,775 / 3,052 | PASS |
| Overall ECE <=0.03 | 0.013653 | PASS |
| Each-source ECE <=0.07 | max 0.026133 | PASS |
| Large-bin absolute calibration gap <=0.10 | within gate | PASS |

The Low-to-Caution escalation precision Wilson 95% interval is
98.3941%-98.6629%; the Caution-to-High interval is 99.8146%-99.9942%.

Validation-partition B1 metrics exactly reproduced the frozen X2B confusion,
ranking, and threshold metrics: TN 43,263; FP 452; FN 3,576; TP 33,388;
PR-AUC 0.9933596046; ROC-AUC 0.9941187510. Validation-partition calibrated
metrics were Brier 0.0257888933, log loss 0.1022493989, and ten-bin ECE
0.0136527673. These are development metrics, not external performance.

## Aggregate-only scope correction

The first post-stream checker halted as `SPRINT_3C_B_GATE_FAILURE` because it
incorrectly compared validation-partition Brier/log-loss/ECE with frozen X2B
targets measured on the separate calibration partition. Threshold and
validation confusion/ranking metrics already matched exactly.

The comparison scope was corrected from the existing aggregate report only.
The private database was not reopened, the validation stream was not rerun,
and no observed aggregate, policy, threshold, calibration, or model parameter
changed. The corrected infrastructure result passes; the scientific policy
outcome remains the negative result `ROLE_B_SHADOW_POLICY_FAIL` because the two
concern-FPR gates above failed.

## Runtime benchmark

The exact workload completed: 20 fresh-process validations; 100 validated
reload comparisons; 10,000 warm sequential inferences; and 100 batches each at
concurrency 1, 8, and 32.

- warm total p50/p95/p99/max: 2.218 / 4.126 / 7.897 / 116.496 ms
- concurrency-8 p95: 6.914 ms
- concurrency-32 p95/max: 18.082 / 71.531 ms
- steady/peak incremental memory: 11.438 / 11.467 MiB
- all mandatory latency and memory gates: PASS
- fresh-process load p95: 849.707 ms against the provisional 100 ms target

The fresh-load result remains a **LOW / NON-BLOCKING ENGINEERING PERFORMANCE
TARGET MISS**. Integrity, schema, numeric, path, symlink, and size validation
were not weakened.

## Final regression and release gates

- Backend/PostgreSQL/Mailpit: 623 passed, 2 private opt-in tests skipped;
  exact combined line/branch coverage 95.44228311798949%.
- ML: 319 passed; exact combined line/branch coverage
  95.34285346712981%.
- Flutter: format changed 0 of 78 files; analysis found no issues; 125 tests
  passed. Local-validation interaction p95 was 44.464 ms.
- Real ChromeDriver flow: passed URL, email, SMS, QR, Investigator, Knowledge
  Check, Learn, registration, login, anonymous transfer, authenticated save,
  history, progress, and logout against FastAPI and disposable PostgreSQL.
- Builds: JavaScript Web release passed; Android debug APK passed. Android
  build-tools 36.0.0 verified APK Signature Scheme v2, one RSA-2048 Android
  Debug signer. APK SHA-256:
  `7AAA198DBEEA41A0834B0272DA5C73C09038AFFFA061717602D3D0E3C7A58092`;
  size 178,716,819 bytes.
- Alembic current/head: `410d5679314f`; no schema drift.
- OpenAPI, V1 contract fixtures, and V2 contract fixtures regenerated with no
  tracked drift.
- Backend and ML Ruff, strict source mypy, and Bandit passed. `pip check`
  passed. Both pinned Python locks had no known advisories; the OSV batch found
  no advisories for 77 locked hosted Dart packages.
- Repository/history secret, private-path, executable-artifact, and Gradle
  integrity audit passed. Version alignment remained the approved V2
  development versions.

The final new threshold-invariant branches fail closed and have focused tests.
An earlier backend full-suite attempt reported a transient cluster of artifact
test errors; all affected tests passed alone and the complete clean
authoritative rerun passed without a backend code change. The Flutter batch
launcher also encountered the known SDK cache-lock permission boundary; the
same pinned SDK completed the gates through its direct Dart launcher.

## Commands executed

The acceptance run used the repository virtual environment and pinned local
Flutter/Android tools. Principal commands were:

```powershell
python -m pytest -c ml/pyproject.toml ml/tests --cov-branch
python scripts/run_postgres_tests.py tests --cov-branch
python -m ruff format --check ...
python -m ruff check ...
python -m mypy --config-file backend/pyproject.toml
python -m mypy --config-file ml/pyproject.toml
python -m bandit -c backend/pyproject.toml -r backend/src
python -m bandit -c ml/pyproject.toml -r ml/src
python -m pip check
python -m pip_audit -r backend/requirements.lock --no-deps --disable-pip
python -m pip_audit -r ml/requirements.lock --no-deps --disable-pip
python scripts/export_openapi.py
python scripts/export_contract_fixtures.py
python scripts/export_v2_contract_fixtures.py
python scripts/audit_repository.py
python scripts/verify_release_versions.py
python scripts/run_web_e2e.py
alembic current
alembic heads
alembic check
dart format --output=none --set-exit-if-changed .
flutter analyze
flutter test
flutter build web --release --no-wasm-dry-run ...
flutter build apk --debug ...
apksigner verify --verbose --print-certs app-debug.apk
```

The one-time private command was `scripts/run_b1_shadow_evaluation.py` under
the frozen protocol. It was not rerun after its complete 80,679-row stream.

## Final classification

`ROLE_B_SHADOW_POLICY_FAIL`

The evaluated policy is too aggressive for the frozen concern-FPR gates on
this development evidence. No post-result policy revision is made in this
sprint. Any future revision requires a new policy version, frozen protocol,
approval, and evaluation. `LEVEL_2_READY` and `LEVEL_2_ENGINEERING_READY` are
not claimed.

Public Risk, Confidence, evidence, API responses, snapshots, history,
Investigator, Knowledge Checks, Today You Learned, and Flutter remain
deterministic and unchanged. Production classification, Level-2 activation,
B1 retraining, threshold movement, recalibration, B2, new data acquisition,
sealed-test access, and public artifact distribution remain blocked.

There are 26 days from this 2026-08-15 checkpoint to the unchanged 2026-09-10
retention deadline. The retained database and B1 evidence remain private and
ignored; no automatic deletion or deadline extension was introduced.

Sprint-wide outcome and related checkpoint links: [V2 Sprint 3 closure](SPRINT_3_CLOSURE.md).

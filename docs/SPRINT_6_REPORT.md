# Sprint 6 Path B Report

## 1. Delivered pipeline functionality

Sprint 6 implements a real, offline, research-only model pipeline under the
neutral `security_analyzer_v1_ml` namespace:

- one authoritative 26-feature URL contract shared with the application;
- governed manifest/JSONL ingestion with digest, schema, label, identity, safe
  destination, and duplicate validation;
- deterministic relationship-aware train/validation/calibration/final-test
  splitting and leakage rejection;
- non-trained deterministic policy comparison, transparent scaled logistic
  candidate, and constrained tree candidate;
- validation-only selection with a frozen deterministic tie rule;
- held-out sigmoid calibration with typed limitations;
- fixed pre-final-test research risk thresholds;
- explicit one-time final-test evaluation and operational run state;
- complete calculation reports and prominent synthetic disclaimers;
- byte-reproducible canonical JSON packaging and scientific reports;
- strict local artifact registry and dependency-light logistic inference;
- production startup rejection for research and ordinary relabel attempts;
- a one-command configuration-driven pipeline with no approval flag.

The public FastAPI/Flutter result contract is unchanged. The application still
uses the labeled deterministic development predictor. No research artifact is
enabled in the product.

## 2. Dependency and license inventory

Training is exact-pinned separately in `ml/requirements.lock`:

| Package | Version | License recorded | Approx. wheel / unpacked |
| --- | --- | --- | ---: |
| scikit-learn | 1.9.0 | BSD-3-Clause | 8.2 / 27.3 MB |
| NumPy | 2.5.1 | BSD-3-Clause plus bundled notices | 12.4 / 41.6 MB |
| SciPy | 1.18.0 | BSD-3-Clause plus bundled notices | 36.6 / 107.8 MB |
| joblib | 1.5.3 | BSD-3-Clause | 0.31 / 0.93 MB |
| threadpoolctl | 3.6.0 | BSD-3-Clause | 0.019 / 0.067 MB |
| narwhals | 2.24.0 | MIT | 0.46 / 1.98 MB |

Total approximate size is 58.0 MB downloaded and 179.7 MB unpacked. Official
CPython 3.12 Windows x86-64 wheels were used without compilation. Official
manylinux x86-64 wheels were also available at the checkpoint. `pip check`
passes, and the completion PyPI advisory audits report no known vulnerabilities
for either exact-pinned lock. The locks are exact but not hash-pinned; that is a
documented supply-chain improvement for Sprint 7.

The backend lock contains none of these six packages. Loading and executing the
transparent JSON artifact needs only standard-library math and already-required
Pydantic.

## 3. Feature-contract parity

`url-lexical-1.0.0` and `url-numeric-identity-1.0.0` define exactly 26 ordered
float values. Tests enforce names, order, count, logical boolean/count types,
float conversion, `0.0`/`1.0` booleans, integral non-negative counts, maximum
count, finite values, schema version, and preprocessing version.

The ML ingestion path invokes the backend passive normalizer, lexical extractor,
and vector builder. The canonical fixture
`shared/fixtures/url_feature_vector_contract.json` matches between the
application pipeline, training ingestion, and artifact inference. Runtime drift
or a different artifact dimension/order/schema fails typed and closed.

## 4. Split and leakage isolation

The 40 inert authored records have explicit source, related-group,
mutation-family, duplicate, and domain identities. Connected identities stay in
one split. The deterministic result is 16 train, 8 validation, 8 calibration,
and 8 final test, each balanced across the two constructed classes. Split
digest:
`4772d249fbad774b2fa61dd85b57e7e6d616823631011109f26588496bfba3b7`.

Tests reject exact and normalized duplicates, altered formatting, repeated
registered-domain leakage, mutation siblings, related samples, overlap,
conflicting related labels, missing assignments, and tampered split/dataset
digests. Training APIs cannot accept calibration/test records, and the final
test cannot influence selection, calibration, thresholds, retries, or
acceptance.

## 5. Reproducibility proof

Two separate clean Python processes used Python 3.12.13, seed `20260729` for
Python/NumPy/scikit-learn/splitting, one thread, fixed solvers and parameters,
the exact locks, an explicit experiment timestamp, and
`SOURCE_DATE_EPOCH=1785283200`.

All nine artifact/scientific files were byte-identical: 9 compared, 0
mismatches. The artifact manifest SHA-256 in both runs was
`6fa407a1d2f7ffa0e14ac34543e7d0e8216a575e60a40db20185c03e2d0520b5`.
`REPRODUCIBILITY.md` records every file digest. Operational final-test state was
present but deliberately excluded from scientific digests. Both generated run
directories were removed.

Strict byte equality is demonstrated only in this same controlled Windows
environment. Cross-platform semantic and digest comparison remains required.

## 6. Calibration and metric verification

Calibration uses only four records per synthetic class from the calibration
split, clips raw candidate probabilities at `1e-9`, transforms to logits, and
fits `platt-logit-1.0.0`. Empty, single-class, undersized, malformed, out-of-
range, non-finite, or incompatible inputs return typed limitations/failures.
Calibrated likelihood and risk bands are separate from public qualitative
confidence.

> Synthetic pipeline verification metrics; not empirical product performance;
> not suitable for model selection claims; not suitable for production
> approval.

The eight-record final-test calculation produced TP 4, TN 4, FP 0, FN 0;
precision/recall/F1 1.0; FPR/FNR 0.0; Brier
`0.000001446176336464119`; log loss `0.0006997345114554234`; and five-bin ECE
`0.0006990100276314693`. The tiny authored fixture is intentionally separable,
so these values are not estimates, performance claims, or model-selection
evidence.

## 7. Artifact integrity and corruption tests

The canonical package contains only `manifest.json`, `model.json`,
`calibration.json`, and `evaluation.json`. The loader verifies the out-of-band
manifest digest before references, each declared size/digest, exact file set,
root containment, versions, features, numeric bounds, and cross-file identity.

Tests prove fail-closed behavior for wrong expected/reference digests, missing or
extra files, malformed/binary JSON, duplicate keys, unknown fields, unsupported
types/versions, incorrect dimensions/order/schema, non-finite/excessive values,
per-file/total size limits, absolute/traversing paths, symlinked files/roots,
outside-root files, incompatible calibration/evaluation/split metadata, and
non-finite inference math. No pickle, joblib backend deserialization, executable
format, artifact code, or network access exists.

## 8. Production gating

Packaging hardcodes `research_only`. The CLI has no `--approve` or equivalent.
Production startup rejects research artifacts, missing artifact configuration,
provider injection, the development predictor, and a manually relabeled
artifact because Sprint 6 has no reviewed human-approval verifier. No ordinary
configuration can turn this pipeline output into a production artifact.

A future gate must independently verify approved external-data governance, real
held-out evaluation, calibration evidence, limitations, schema/integrity, and
explicit human approval metadata.

## 9. Tests, coverage, audits, builds, and E2E

- ML: **66 passed**, **95.78% branch-aware coverage**.
- Backend with disposable PostgreSQL: **388 passed, 1 optional skipped**,
  **95.11% branch-aware coverage**; explicit Mailpit test: **1 passed**.
- Flutter: formatting unchanged, analysis clean, **49 tests passed**.
- Browser E2E: real Web-to-FastAPI URL, message, QR, Investigator, Knowledge
  Check, Learn, registration/login, explicit transfer, history, and progress
  flow passed.
- Builds: JavaScript Web release passed; Android debug APK passed.
- APK: verifies with one 2,048-bit RSA debug signer and APK Signature Scheme v2.
- Static analysis: Ruff passed over 130 files; strict mypy passed for 107 backend
  source/test/script files and 11 ML source files; Bandit scanned 11,847 lines
  with zero findings.
- Dependencies: `pip check` passed; backend and ML advisory audits reported no
  known vulnerabilities.
- Contracts: OpenAPI and all canonical fixtures regenerated without drift.
- Source boundaries: no ML network client, no training dependency in the backend
  lock, no permanent `quishguard_ml` package/import/config namespace, no tracked
  generated/private data or artifact.

The first integrated backend attempt encountered Windows permission errors in
the default Pytest temp directory. A repository-scoped test temp directory
allowed all tests to run. That run exposed 94.97% coverage, below the unchanged
95% gate; focused inference drift/non-finite regression tests raised the final
coverage to 95.11%. Initial audit and Flutter version commands similarly needed
their approved per-user cache/network access; their final reruns passed. These
environment diagnostics did not reduce any acceptance criterion.

Non-blocking warnings remain: upstream Starlette TestClient deprecation, Web
Cupertino font notice, Android SDK XML-version mismatch notice, exact locks not
hash-pinned, and seven Flutter packages with newer incompatible versions.

## 10. Feature commits

| Commit | Feature |
| --- | --- |
| `35602ad` | Harden versioned feature contract |
| `3861cb0` | Governed ingestion and leakage-safe splits |
| `d7b5c8d` | Reproducible transparent baselines |
| `1cbfdf9` | Held-out sigmoid calibration |
| `0f051d4` | Isolated synthetic metric reporting |
| `a8885a9` | Safe canonical packaging and local registry |
| `af61276` | Bounded runtime inference and production gating |
| `64dd985` | Reproducible end-to-end orchestration |
| `e31137f` | Fail-closed inference regression branches |
| `29b036a` | Strict integration-test typing |

Documentation and this acceptance report are the final Sprint 6 commit.

## File change summary

- Configuration and boundaries: `.env.example`, `.gitignore`,
  `backend/pyproject.toml`, backend typed settings/startup, and the canonical
  contract fixture exporter were updated.
- Authoritative URL contract/runtime: URL vector, predictor, calibration, and
  result-builder modules were hardened; `backend/.../modeling/` added strict
  JSON, artifact, registry, inference, and factory modules plus `py.typed`.
- Backend verification: artifact support and registry, model factory, inference,
  JSON, configuration, URL prediction, and strict account-helper tests were
  added or updated.
- ML package: `ml/pyproject.toml`, exact lock, experiment config, manifest,
  40-record JSONL fixture, README, and all modules under
  `ml/src/security_analyzer_v1_ml/` were added.
- ML verification: shared test support plus calibration, config, data,
  evaluation, metrics, packaging, pipeline, split, and training suites were
  added under `ml/tests/`.
- Shared contract: `shared/fixtures/url_feature_vector_contract.json` was added.
- Documentation: all ten required living engineering documents were updated;
  dataset/model cards, training, evaluation, reproducibility, and this Sprint 6
  report were added.

## Commands executed

The main execution/audit command inventory was:

```text
python -m pip install -r ml/requirements.lock
python -m pip install --no-deps -e ml
python -m pip check
python -m pip_audit -r backend/requirements.lock --no-deps --disable-pip
python -m pip_audit -r ml/requirements.lock --no-deps --disable-pip

python -m pytest -c ml/pyproject.toml ml/tests
python -m pytest backend/tests/test_model_inference.py --no-cov
python scripts/run_postgres_tests.py tests
$env:RUN_LOCAL_SERVICE_TESTS='1'; python -m pytest backend/tests/integration/test_mailpit.py --no-cov

python -m ruff format --check backend/src backend/tests ml/src ml/tests scripts
python -m ruff check backend/src backend/tests ml/src ml/tests scripts
python -m mypy --config-file backend/pyproject.toml backend/src backend/tests scripts
python -m mypy --config-file ml/pyproject.toml
python -m bandit -c backend/pyproject.toml -r backend/src ml/src scripts

python scripts/export_openapi.py
python scripts/export_contract_fixtures.py
python -m security_analyzer_v1_ml.pipeline --repository-root . --config ml/configs/synthetic_pipeline.toml --output ml/runs/sprint-6-acceptance-a --allow-final-test
python -m security_analyzer_v1_ml.pipeline --repository-root . --config ml/configs/synthetic_pipeline.toml --output ml/runs/sprint-6-acceptance-b --allow-final-test

powershell -File scripts/local_services.ps1 validate
powershell -File scripts/local_services.ps1 start
powershell -File scripts/local_services.ps1 status
powershell -File scripts/local_services.ps1 stop
dart format --output=none --set-exit-if-changed .
flutter analyze
flutter test
flutter build web --release --no-wasm-dry-run --dart-define=API_BASE_URL=http://localhost:8000 --dart-define=ENABLE_ACCOUNT_SYSTEM=true
flutter build apk --debug --dart-define=API_BASE_URL=http://10.0.2.2:8000 --dart-define=ENABLE_ACCOUNT_SYSTEM=true
java -jar apksigner.jar verify --verbose --print-certs app-debug.apk
python scripts/run_web_e2e.py

git diff --check
git status --short
git ls-files -- ml/data/raw ml/data/external ml/data/processed ml/runs ml/artifacts/generated ml/artifacts/private
rg -n -i quishguard_ml backend ml shared scripts frontend
rg -n "import socket|urllib|requests|httpx|aiohttp" ml/src
```

Commands that needed local Docker, browser/tool caches, PyPI advisory access,
or Git writes used the approved escalation boundary. Temporary paths were
explicitly scoped under `backend/` or ignored `ml/runs/` and removed afterward.

## 11. Assumptions, deviations, and limitations

No approved empirical dataset or artifact was provided, so Path B was followed
exactly. The only data is the permitted authored fixture. The selected candidate
is not called a best model. No model accuracy, robustness, calibration quality,
or readiness claim is made. Internal coefficient terms remain noncausal research
diagnostics and are not exposed in Flutter.

The accepted Python stack resolved to Python 3.12.13. No compilation, data
download, active destination inspection, LLM integration, background queue,
public API expansion, or production model enablement occurred.

## 12. Generated data and artifacts

`git ls-files` confirms no files under external/raw/processed data, run,
generated artifact, or private artifact directories are tracked. The two
reproducibility runs, Pytest temp directories, and audit caches were removed.
Only the approved inert fixture and versioned schemas/config/code are committed.

## 13. Service state

The localhost PostgreSQL and Mailpit containers were stopped and removed after
acceptance. Their named development volumes were preserved. The Compose status
is empty. The E2E runner terminated its FastAPI, Flutter, ChromeDriver, and
browser process trees.

## 14. Manual verification

1. Install the exact backend and ML locks using `SETUP.md`.
2. Run the ML suite and confirm at least 95% branch-aware coverage.
3. Run two controlled pipeline commands from `REPRODUCIBILITY.md`; compare the
   nine declared files and confirm `research_only` plus identical digests.
4. Try the production configuration with the generated manifest and confirm
   startup rejects the artifact.
5. Start local services, run the PostgreSQL suite, Mailpit test, Flutter suite,
   Web/APK builds, APK verification, and Web E2E commands in `SETUP.md`.
6. Stop local services and confirm `git status --short` is empty.

At final handoff, the documentation is committed, local services are stopped,
and `git status --short` is empty.

## Placeholders and unfinished items

- The deterministic development predictor remains a declared placeholder; no
  trained product model exists.
- The dataset and metrics are synthetic mechanics fixtures only.
- Production model approval and empirical evaluation are intentionally absent.
- External LLM integration, production mail delivery, active inspection,
  screenshot analysis, and production deployment remain unavailable as already
  documented.

Sprint 6 Path B is complete within this research boundary. Work stops before
Sprint 7 pending approval.

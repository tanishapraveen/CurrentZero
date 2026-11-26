# Sprint 2 Report

Date: 2026-07-24

Status: accepted by the automated Sprint 2 gate. Sprint 3 has not started.

## Delivered

- Offline HTTP(S) URL validation and normalization with safe schemeless input,
  IDNA handling, IPv4/IPv6 detection, default-port normalization, registered
  domains, and user-information removal.
- Versioned lexical feature extraction for URL structure, suspicious and
  encoded characters, reviewed tokens, shorteners, and conservative
  brand/domain mismatches.
- Deterministic suspicious and genuinely observed protective evidence with
  stable evidence IDs and educational concepts.
- Replaceable feature-vector, predictor, calibration, evidence, confidence,
  and result-builder interfaces with explicit version metadata.
- A named deterministic development decision-table predictor and ordinal
  calibrator. Neither is trained or statistically calibrated, and production
  continues to reject placeholder predictor mode.
- Real passive analysis through `POST /api/v1/analyses/url`, including typed
  invalid-input errors, unavailable checks, uncertainty, recommended action,
  and all three approved risk levels.
- A real Flutter Results experience with separate risk and confidence cards,
  structured suspicious/protective evidence, passive scope and finality,
  explicit Low Risk safety qualification, unavailable checks, uncertainty,
  action guidance, and version information.
- A Sprint 1 architecture diagram showing the complete Flutter UI to response
  path and every major Sprint 1 package/module relationship, plus Sprint 2
  backend and Flutter boundary diagrams.
- Regeneratable, cross-client OpenAPI and canonical passive-result fixtures.

## Feature commits

- `fd82766` — offline URL normalization.
- `1fee512` — lexical features and deterministic evidence.
- `2b1172e` — passive predictor, calibration, confidence, and result pipeline.
- `84e1a85` — real passive URL FastAPI endpoint and contract fixture.
- `3589ddf` — explanatory Flutter passive URL Results experience.

The previously uncommitted Sprint 1 implementation and requested architecture
diagram were first captured in baseline commit `106bd49`, after the protective
ignore commit `2b99823`.

## Files created or changed

- Backend analysis modules under
  `backend/src/security_analyzer_v1/analysis/url/` for normalization, rules,
  features, vectors, prediction, calibration, evidence, confidence, result
  building, and orchestration.
- FastAPI wiring and typed error behavior in `backend/src/security_analyzer_v1/`.
- Unit, integration, security, regression, interface, and contract tests under
  `backend/tests/`.
- Flutter disclosure, Results presentation, fixtures, widget tests, and the Web
  integration flow under `frontend/`.
- `shared/openapi/v1.json` and
  `shared/fixtures/url_analysis_passive_development.json`.
- Contract exporters under `scripts/`, the Python dependency lock, root setup
  files, README, and all relevant records under `docs/`.

Across the five feature commits, 46 files changed: 2,909 insertions and 174
deletions. The old Sprint 1 fixture was removed rather than retained as a
misleading API path.

## Commands executed

The Sprint 2 implementation and acceptance run used these command families:

- `git add` and one `git commit` after each major feature.
- Python installation from `backend/requirements.lock` and editable backend
  installation after adding pinned `idna` and offline-configured `tldextract`.
- `pytest` for backend unit, integration, API contract, security, regression,
  interface, feature-schema, and socket-blocked tests.
- `ruff format --check`, `ruff check`, strict `mypy`, and Bandit for backend and
  scripts.
- `pip check` and `pip-audit -r backend/requirements.lock`.
- `dart format`, `flutter analyze`, and `flutter test`.
- `python scripts/run_web_e2e.py` against local FastAPI and ChromeDriver.
- `flutter build web --release` and `flutter build apk --debug` with local API
  definitions.
- Android `apksigner verify --verbose` and SHA-256 hashing.
- `scripts/export_openapi.py` and `scripts/export_contract_fixtures.py` with
  before/after SHA-256 comparisons.
- `git diff --check`, `git check-ignore`, `git status`, and targeted `rg` scans
  for secret patterns, sensitive logging, model artifacts, and destination
  network clients.

## Test and verification results

- Backend: 81 passed; 97.59% branch-aware coverage; one documented upstream
  Starlette TestClient deprecation warning.
- Ruff format: 33 Python files already formatted; lint passes.
- Strict mypy: 32 source/test/script files checked with no issues.
- Bandit: no issues in 1,834 backend lines or 138 script lines.
- Installed requirements are consistent; the locked dependency audit reports
  no known vulnerabilities.
- Dart format: 13 source/test files checked, zero changed.
- Flutter analysis: no issues.
- Flutter: 14 unit/widget tests passed.
- Real browser critical flow: both integration-test phases passed against the
  live local passive FastAPI endpoint.
- Flutter Web release: pass; WebAssembly dry run succeeded. The documented
  unused Cupertino-font notice remains non-blocking.
- Android debug APK: pass; v2 signature verified; SHA-256
  `E3224F903AE2DA00DBE6385A65C9F3E8D50476E6D3399B32CB44B1FDB99C4440`.
- OpenAPI regeneration retained SHA-256
  `6363C90FB5B70B6C9F0A9B3D9135E7991D010105B545B4D21BF4EC7F3A051BEB`.
- Passive fixture regeneration retained SHA-256
  `639986F4504F6F9CE9900EBD70D80BE278ED66A72781D472CAA9F3FE70FC2710`.
- Secret-pattern, sensitive-log, unapproved-model-artifact, and forbidden
  destination-network-client scans found no matches. Required local and build
  paths remain ignored.

## Corrected acceptance attempts

- A combined sandboxed Flutter caller timed out after five minutes without
  starting Dart. An isolated invocation exposed denied access to Dart's
  user-local configuration directory. The formatter, analyzer, and tests were
  rerun separately with approved SDK/cache access and all exited zero; the
  timed-out caller is not counted as a pass.
- The first APK verifier used an obsolete Android SDK path. The next used the
  correct SDK but an obsolete JDK path. Flutter Doctor identified its configured
  JDK, and verification was rerun with existence checks and exited zero. Neither
  failed verifier invocation is counted as passing.
- The first Results E2E execution result became unavailable when its execution
  cell closed. The entire local browser flow was rerun and passed; only the
  observable rerun is reported.
- Git initially refused the Results feature commit because repository-local
  author configuration was missing. The existing prior commit identity was
  restored locally; no global identity was invented or changed.

## Placeholders, limitations, and unfinished work

- `development-rule-predictor-1.0.0` and the ordinal development calibrator are
  explicit placeholders. No trained model artifact, statistical calibration,
  probability, training-data claim, or production approval exists.
- The exact local brand registry covers only Apple, Google, Microsoft, and
  PayPal. The exact local shortener list is finite. Both generate supporting
  evidence, not proof.
- Public Suffix List data is the reviewed dependency-bundled snapshot and does
  not update at runtime.
- Active DNS, certificate, redirect, reputation, page, browser, JavaScript,
  screenshot, and behavioral checks remain unavailable and backend-disabled.
- No PostgreSQL, SQLAlchemy, Alembic, authentication, session, persistence,
  LLM, QR, message, Knowledge Check, learning, history, or progress feature was
  added in Sprint 2.
- The URL analyzer stores nothing, performs no destination network access, and
  is not production-deployable while placeholder prediction is configured.
- Android was compiled and signature-checked but not exercised on an emulator
  or physical device.

## Manual verification

1. Follow `docs/SETUP.md` to start FastAPI and Flutter Web locally.
2. Submit `https://example.com/` and confirm Low Risk and Low confidence appear
   separately, with the explicit statement that this is not a safety guarantee.
3. Submit `https://bit.ly/security-check` and confirm shortener evidence,
   unavailable destination checks, and a non-clickable destination.
4. Submit `https://user@paypal-login.example.com/verify` and confirm High Risk,
   user-information and brand-mismatch evidence, and conservative action
   guidance. Confirm the user-information value is not displayed.
5. Submit `https://bücher.de/` and confirm the IDN is accepted and normalized
   without a destination request.
6. Submit `https://bad_host.example` and confirm a helpful typed validation
   error with no risk or confidence score.
7. Supply optional context to the same technical URL twice and confirm the
   classification does not decrease or otherwise change.
8. Inspect a result on a phone-width browser and confirm cards wrap without
   overflow, evidence remains readable, and no suspicious value is clickable.
9. Run the documented backend, Flutter, E2E, Web build, and Android build checks.

Sprint 3 requires explicit approval before implementation begins.

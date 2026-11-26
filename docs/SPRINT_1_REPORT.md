# Sprint 1 Report

Date: 2026-07-24

Status: accepted by the automated Sprint 1 gate. Sprint 2 has not started.

## Delivered

- A protective root ignore policy and initial safety commit (`2b99823`).
- Monorepo directories for Flutter, FastAPI, future ML boundaries, shared
  contracts, scripts, and required documentation.
- Central typed configuration for development, testing, and production with
  fail-fast production safety rules.
- Strongly typed versioned Pydantic result, evidence, error, and request schemas.
- A deterministic, visibly disclosed URL fixture endpoint that performs no
  destination DNS or HTTP access and stores no submitted input.
- Privacy-safe structured request logs and explicit development CORS origins.
- A responsive Flutter Web/Android shell with a typed API client, non-clickable
  suspicious URL rendering, complete fixture Results presentation, and safe
  validation/error states.
- Canonical OpenAPI and JSON contract fixtures shared across backend and Dart
  tests.
- A real Chrome-to-Flutter-to-FastAPI integration flow.
- Reproducible Flutter Web and Android builds with a checksum-pinned, versioned
  Gradle wrapper.

## Files created or changed

- Root: `.gitignore`, `.env.example`, and `README.md`.
- Backend: `backend/pyproject.toml`, `backend/requirements.lock`, application
  modules under `backend/src/security_analyzer_v1/`, and backend tests.
- Frontend: Flutter project configuration, Web and Android platform files,
  feature-based Dart source under `frontend/lib/`, unit/widget tests, and the
  browser integration test.
- Shared: `shared/openapi/v1.json` and canonical result/error fixtures.
- Scripts: OpenAPI export and local Web E2E orchestration.
- Documentation: all required V1 engineering, security, privacy, testing,
  setup, scope, decision, assumption, and limitation records.
- ML: a boundary README only; no model artifact or training claim exists.

## Commands executed

The acceptance run used the following command families with the pinned local
toolchain paths documented in `docs/SETUP.md`:

- `git check-ignore`, `git add .gitignore`, and the initial safety `git commit`
- Python virtual-environment creation and installation from
  `backend/requirements.lock`
- Flutter project creation for Web and Android, `flutter config`, and
  `flutter doctor -v`
- Android license acceptance after explicit approval, followed by `sdkmanager`
  installation of platform-tools, platform 36, and build-tools 36.0.0
- `pytest`
- `ruff format --check` and `ruff check`
- `mypy src tests ../scripts`
- `bandit` for backend source and repository scripts
- `pip-audit -r backend/requirements.lock`
- `dart format --output=none --set-exit-if-changed .`
- `flutter analyze` and `flutter test`
- `python scripts/run_web_e2e.py`
- `flutter build web --release`
- `flutter build apk --debug`
- `apksigner verify --verbose`
- `python scripts/export_openapi.py` with before/after SHA-256 comparison
- `git diff --check`, `git check-ignore`, `git status`, and targeted `rg`
  safety scans
- `flutter doctor -v` and `gradlew.bat --version`
- SHA-256 verification for downloaded tool archives, the Gradle distribution,
  the Gradle wrapper JAR, the OpenAPI snapshot, and the final APK

The first Android build caller timed out after 15 minutes while its Gradle child
continued compiling. The child then produced the APK; the exact build was rerun
from the warm cache and exited zero in 41.1 seconds. No timed-out attempt is
counted as a passing check.

Other corrected attempts were retained in the task record: an initial backend
batch referenced the virtual environment from the wrong directory; the first
full static run found one Ruff formatting issue plus strict test-typing issues;
the first `apksigner` invocation lacked command-local `JAVA_HOME`; and an
over-broad read-only Gradle cache listing timed out before being replaced with
an exact-file hash. The Gradle wrapper-generation task succeeded but replaced
its own active Windows launcher, causing that one caller to exit nonzero; a
fresh wrapper invocation, official hash comparison, and subsequent Android
build all passed. These corrected attempts are not counted as passing checks.

## Test and verification results

- Backend: 32 passed; 96.14% branch-aware coverage; one documented upstream
  TestClient deprecation warning.
- Ruff format: 15 Python files already formatted.
- Ruff lint: pass.
- Strict mypy: 14 source/test/script files checked, no issues.
- Bandit: no issues in backend source or scripts.
- Locked dependency audit: no known vulnerabilities.
- Flutter: 12 unit/widget tests passed; analysis found no issues; Dart format
  changed zero files.
- Real browser critical flow: 2 integration-test phases passed against a live
  local FastAPI process.
- Flutter Web release build: pass, including successful WebAssembly dry run.
- Android debug APK: pass; v2 signature verified; SHA-256
  `a78835d01bd2e0fafc0e5281f3289f12e0c650727a54dd9e4c10d39b6e05e878`.
- OpenAPI: regeneration retained SHA-256
  `427bc795904a6d56fe135c87d3b4e97c38745cdd51513db3c4c14c6767bc4365`.
- Secret-pattern and forbidden destination-network client scans: no matches.
- Ignore policy and whitespace checks: pass.

## Git state

The requested protective `.gitignore` is committed in `2b99823`. The Sprint 1
implementation remains untracked and uncommitted for review; no additional
commit or staging action was requested. Generated builds, local SDK state,
caches, `.env` files, and keystores remain ignored.

## Placeholders, limitations, and unfinished work

- The URL response is a deterministic development fixture, not a real
  classifier, trained model, calibrated score, or passive URL analyzer.
- Production rejects the fixture predictor; therefore this Sprint 1 service is
  not production-deployable by design.
- No database, ORM, migration, account, session, LLM, active inspection,
  external reputation call, QR decoder, message analyzer, learning module,
  history, progress, or deletion flow exists yet.
- Android was compiled and signature-checked but not exercised on an emulator
  or physical device.
- Branding is temporary and the launcher artwork is the stock Flutter asset.
- The upstream dependency warnings listed in `docs/KNOWN_LIMITATIONS.md` remain.

## Manual verification

1. Follow `docs/SETUP.md` to start the backend and Flutter Web app.
2. Confirm the black development shell shows the temporary name and explicit
   development-fixture warning.
3. Submit a blank value and malformed URL; confirm each receives helpful input
   feedback and no risk/confidence result.
4. Submit `https://example.com/login`; confirm the result is visibly labeled as
   fixture data with Caution risk, Low confidence, unavailable checks,
   uncertainty, safe action, and version fields.
5. Confirm the rendered destination is selectable text but has no link action.
6. Narrow the browser to a phone-sized viewport and confirm no horizontal
   overflow or hidden result sections.
7. Run the E2E script and both build commands from `docs/SETUP.md`.

Sprint 2 requires explicit approval before implementation begins.

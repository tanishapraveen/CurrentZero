# Local Setup

## Release-check environment — 2026-10-18

Use the current product interpreter and locked dependencies for normal checks.
The reviewed packaging tool is `pip==26.2.1`; the backend lock now requires
`urllib3==2.8.0` to close the October dependency-audit findings. Do not downgrade
the product interpreter to satisfy retired Sprint 3 research checks or recover
deleted research data. Those opt-in historical checks have separate, explicit
environment requirements.

The automated browser runner is `scripts/run_web_e2e.py`. It uses a fresh,
disposable PostgreSQL database, API port **8124**, Web port **7457**, and
ChromeDriver port **4444**. All Web/API hostnames are `127.0.0.1`. It refuses
occupied ports instead of attaching to the normal app on 7357/8000. Set
`FLUTTER_EXECUTABLE`, `CHROMEDRIVER_EXECUTABLE`, and
`SCREENSHOT_OCR_DOCKER_EXECUTABLE` to the installed executables; ChromeDriver
must match the installed Chrome build family. Do not commit these local paths
or credentials. The runner reads the existing ignored `.env.compose`, creates
session secrets in memory, and removes its disposable database on completion.

Start the documented PostgreSQL and Mailpit services first. The reviewed OCR
image must already be available for the screenshot portion. This runner enables
accounts, Learning Studio, Investigator V2, and screenshot analysis only in its
isolated test runtime; external AI, active inspection, and empirical prediction
stay disabled. It has a 12-minute outer limit including compilation and bounded
individual UI waits. Avoid competing Flutter builds during that run.

The browser test injects safe image bytes at the image-picker boundary and then
uses the real upload, decoding/OCR, analysis, database, and cookie/CSRF paths.
It does not claim to test the operating system's file chooser.

## Detector clarity review — 2026-10-14

The current review build is served at `http://127.0.0.1:7357/#/analyze` and calls
`http://127.0.0.1:8000`. Keep those hostnames consistent. After rebuilding
`frontend/build/web-home-review`, reload the tab. A backend restart with new
process-local authentication secrets invalidates old sessions; sign in again
if prompted. Accounts and saved history are not deleted. The current review
profile keeps screenshot analysis and external AI disabled; shared screenshot
presentation is covered by focused tests, not a new live screenshot/OCR run.
Exact review build and verification commands: `DETECTOR_CLARITY_REVIEW.md`.


## Approved ILOVEYOU film in the platform — 2026-10-10

Use **Learn -> Open History Lab -> Watch story** or
`#/learn/history/iloveyou_2000` in the normal app. Keep
`ENABLE_V2_LEARNING_STUDIO=true`. The owner-approved recording was made on
ElevenLabs Free: visible titles include `elevenlabs.io`, and commercial/public
release clearance is not implied.

Before a video build, run from the repository root:

```powershell
node tools/history_lab_motion/scripts/bundle-approved-film.mjs
node tools/history_lab_motion/scripts/bundle-approved-film.mjs --check
```

This uses retained, hash-verified local exports without re-rendering or synthesis.
Generated MP4s are ignored; a clean checkout needs those retained files. Captions,
transcript data and poster are tracked. The integrated review is the actual
`lib/main.dart` build at `http://127.0.0.1:7390/#/learn/history`, not the old
isolated player. Full build/server/check/shutdown instructions are in
`history_lab/ILOVEYOU_PLATFORM_INTEGRATION.md`.

The film works without the backend. This review does **not** restart the stopped
API/database or prove that login, analysis, or saved progress are available.
Restore the full runtime below for those functions, preserving hostname and
explicit CORS consistency. Existing 7388/7389 review links are historical.

## History Lab source storyboard — 2026-10-09

The documentary pilot's static handoff review is separate from the website:
`http://127.0.0.1:7379/review.html` while the loopback review server is running.
It is **six static composition frames, not the 24-second Jitter movie**. It has no
login, database, progress writes, external requests or animation playback. See
`history_lab/JITTER_HANDOFF.md` and `history_lab/PILOT_REPORT.md`.

Launch from the repository root on an unused port:

```powershell
.\.venv\Scripts\python.exe -m http.server 7379 --bind 127.0.0.1 --directory shared/content/history_lab/iloveyou_2000
```

The source package is not bundled in Flutter. Do not install a new animation
stack or advertise History Lab as playable until a genuine export and its
cross-platform gates are accepted. This checkpoint does not fix or restart the
separately blocked Docker/account-enabled environment.

## Approved stories in the main app — 2026-10-09

The normal route is **Learn -> Games -> What Would You Do**
(`#/learn/games/what_would_you_do`). All eight
approved stories already use the main game's engine and progress controller.
Use `lib/main.dart`, not the isolated `decision_story_preview.dart` gallery.

The current main-app build is `frontend/build/web-product-stories`, served at
`http://127.0.0.1:7378/#/learn/games/what_would_you_do`. It has accounts enabled,
but **the current local backend is stopped because Docker's engine is not
answering**. Only existing bundled/offline lessons and games are available;
login, analysis and database-backed progress are not available. This is not a
replacement for the account-enabled runtime below and does not simulate saves.

For the fully connected app, restore the existing Docker engine, start the
documented Compose services and account-enabled API, and use port 7357 below.
Keep `ENABLE_V2_LEARNING_STUDIO=true` in both backend and Flutter. If using
7378 instead, explicitly allow `http://127.0.0.1:7378` in backend
`CORS_ALLOWED_ORIGINS` before startup; never use credentialed wildcard CORS.
Keep `127.0.0.1` for both frontend and API. Do not reset volumes to repair Docker.

Full commands, tests, shutdown guidance and remaining gates are recorded in
`V2_DECISION_STORIES_ENSEMBLE.md` under **Main-app rollout**. The fresh port avoids
reusing cached assets from the old standalone gallery; a query string alone is
not cache invalidation. The original review servers have not been replaced.

## Earlier game-batch review

The 2026-10-03 game batch uses isolated Web release output
`frontend/build/web-games-b1-final` and loopback port **7361**, preserving the
approved lesson preview on 7359. Build/launch commands and scenario links are
in `V2_GAMES_BATCH_1.md`. Anonymous bundled games work without the backend;
account saves require the normal FastAPI/PostgreSQL services below. This static
preview is not a full account-enabled environment. Avoid replacing an existing
preview directory while its old Flutter assets remain cached in the browser.

## Learning closure preview — 2026-10-03

The latest closure review uses the release Web build with
`ENABLE_V2_LEARNING_STUDIO=true`. Its static review address is
`http://127.0.0.1:7359/?review=20261003-closure-final#/learn` while the review
server runs. It supports anonymous bundled lessons; it does not start FastAPI,
PostgreSQL, Mailpit, or account persistence. See `V2_LEARNING_CLOSURE.md` for the
exact build/server commands and blocked database follow-up.

After rebuilding versioned Flutter content, use a fresh review origin or clear
only that local review origin's cached assets before reloading. Changing just
the top-level query string does not refresh cached JavaScript/catalog files.
Never bypass the catalog digest check to work around stale preview assets.
Keep frontend and API hostnames consistent for the normal account-enabled app.

## V2 Sprint 0 branch

The documentation-only V2 foundation is on `codex/v2-development`, created
directly from immutable `v1.0.0`. Sprint 0 adds no dependency, environment
variable, provider, dataset, migration, service, or runtime command. The V1
setup below therefore remains the only implemented local runtime.

Do not infer that a planned flag or module in the V2 documents is available.
The temporary user-visible identity `Security Analyzer — V2 Development Build`
is planned for the first approved V2 runtime sprint; Sprint 0 intentionally
does not change the running V1 identity or version metadata.

The Development V1 research-demonstration runtime uses
`APP_ENVIRONMENT=research_demonstration`. The application visibly identifies
itself as **Development V1 / Research Demonstration**. This
profile is local-only and is not a public production deployment profile.

## Requirements

- Git
- Python 3.12
- Flutter 3.44.8 / Dart 3.12.2 or a compatible reviewed update
- JDK 17
- Android SDK platform/build tools for debug APK verification
- Chrome and a matching ChromeDriver for Web integration tests
- Docker Desktop 4.84.0 with Docker Compose 5.3.1 and the WSL 2 Linux backend

PostgreSQL and Mailpit run as pinned, development-only Docker services in
Sprint 5. Redis, Android Studio, an emulator, production mail, and an LLM key
are not required.

The minimal verified Android installation contains platform-tools, platforms
35 and 36, and build-tools 36.0.0. Platform 35 revision 2 was added by the
approved first secure-storage plugin build. Android Studio and an emulator are
intentionally not required. Accept the Android SDK licenses interactively
before the first build; never automate acceptance without the developer's
explicit agreement.

## Local PostgreSQL and Mailpit

Docker Desktop is installed per-user at
`%LOCALAPPDATA%\Programs\DockerDesktop`, uses WSL 2, and runs Linux containers
only. Kubernetes is disabled. Generate the ignored development environment and
start the exact service versions with:

```powershell
.\.venv\Scripts\python.exe scripts\bootstrap_local_env.py
powershell -ExecutionPolicy Bypass -File scripts\local_services.ps1 validate
powershell -ExecutionPolicy Bypass -File scripts\local_services.ps1 start
```

PostgreSQL binds only to `127.0.0.1:45432`; Mailpit binds SMTP to
`127.0.0.1:41025` and its local Web UI to `127.0.0.1:48025`. These ports are
below the Windows default dynamic/ephemeral range so WSL-managed port
exclusions do not make startup nondeterministic. The ignored
`.env.compose` contains a random local-only database password. The lifecycle
script uses a credential-free Docker CLI config in
`%LOCALAPPDATA%\QuishGuard\docker-public` for public image pulls, so it neither
reads nor copies a developer's Docker registry credentials.

Stop containers while preserving local data:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\local_services.ps1 stop
```

Use the explicit `clean` action only when both named development volumes should
also be removed. Neither Compose configuration nor these commands represent a
production deployment.

## Backend

From the repository root on Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.lock
.\.venv\Scripts\python.exe -m pip install --no-deps -e backend
```

Run the API without Uvicorn's request-line access log, which could include
private query strings on future endpoints:

```powershell
Set-Location backend
..\.venv\Scripts\python.exe -m uvicorn security_analyzer_v1.main:app `
  --host 127.0.0.1 --port 8000 --no-access-log
```

The application emits its own privacy-safe structured request log.

To run the account-enabled local API, start the Compose services, then set
development-only values in the same terminal before starting Uvicorn:

```powershell
$qgCompose = Get-Content .env.compose | ConvertFrom-StringData
$env:ENABLE_ACCOUNT_SYSTEM='true'
$env:DATABASE_URL="postgresql+psycopg://$($qgCompose.POSTGRES_USER):$($qgCompose.POSTGRES_PASSWORD)@127.0.0.1:$($qgCompose.POSTGRES_PORT)/$($qgCompose.POSTGRES_DB)"
$qgRng=[Security.Cryptography.RandomNumberGenerator]::Create()
$qgAuthBytes=New-Object byte[] 48
$qgRateBytes=New-Object byte[] 48
$qgRng.GetBytes($qgAuthBytes)
$qgRng.GetBytes($qgRateBytes)
$qgRng.Dispose()
$env:AUTH_SESSION_SECRET=[Convert]::ToBase64String($qgAuthBytes)
$env:RATE_LIMIT_SECRET=[Convert]::ToBase64String($qgRateBytes)
$env:ENABLE_V2_LEARNING_STUDIO='true'
Set-Location backend
..\.venv\Scripts\python.exe -m alembic upgrade head
..\.venv\Scripts\python.exe -m uvicorn security_analyzer_v1.main:app `
  --host 127.0.0.1 --port 8000 --no-access-log
```

These secrets are process-local development values. Restarting the backend with
new values invalidates earlier local browser sessions, so reload Flutter Web and
sign in again after a backend restart. Do not paste the values into a committed
file. Production requires its own managed PostgreSQL URL and, when accounts are
enabled, managed authentication and limiter secrets.

Normal registration does not send a Mailpit message and does not require email
verification. After registration, return to Sign In and use the same exact
password. Mailpit remains available for an explicitly requested password reset.
The dormant email-verification API is not part of the V1 Flutter flow.

## Flutter Web

In another terminal:

```powershell
Set-Location frontend
flutter pub get
flutter run -d chrome --web-hostname=127.0.0.1 --web-port=7357 `
  --dart-define=API_BASE_URL=http://127.0.0.1:8000 `
  --dart-define=ENABLE_ACCOUNT_SYSTEM=true `
  --dart-define=ENABLE_V2_LEARNING_STUDIO=true
```

Keep the browser URL and `API_BASE_URL` on the same hostname. In particular,
do not open `127.0.0.1:7357` while compiling the API URL as `localhost:8000`:
the browser correctly withholds the host-only SameSite session cookie in that
cross-site combination, so CSRF-protected analysis and account requests fail.

## Checks

```powershell
Set-Location backend
..\.venv\Scripts\python.exe -m pytest --no-cov
..\.venv\Scripts\python.exe ..\scripts\run_postgres_tests.py tests
..\.venv\Scripts\python.exe -m ruff format --check .
..\.venv\Scripts\python.exe -m ruff check .
..\.venv\Scripts\python.exe -m mypy
..\.venv\Scripts\python.exe -m ruff format --check `
  ..\scripts\benchmark_investigator_v2.py ..\scripts\run_web_e2e.py
..\.venv\Scripts\python.exe -m ruff check `
  ..\scripts\benchmark_investigator_v2.py ..\scripts\run_web_e2e.py
..\.venv\Scripts\python.exe -m bandit -c pyproject.toml -r src

Set-Location ..
.\.venv\Scripts\python.exe -m bandit -r scripts
.\.venv\Scripts\python.exe -m pip_audit -r backend\requirements.lock
.\.venv\Scripts\python.exe scripts\export_openapi.py
.\.venv\Scripts\python.exe scripts\export_contract_fixtures.py

Set-Location frontend
$dartFiles = git ls-files '*.dart'
dart format --output=none --set-exit-if-changed $dartFiles
flutter analyze
flutter test
flutter build web --release --no-wasm-dry-run `
  --dart-define=API_BASE_URL=http://127.0.0.1:8000 `
  --dart-define=ENABLE_ACCOUNT_SYSTEM=true `
  --dart-define=ENABLE_V2_LEARNING_STUDIO=true
flutter build apk --debug `
  --dart-define=API_BASE_URL=http://10.0.2.2:8000 `
  --dart-define=ENABLE_ACCOUNT_SYSTEM=true `
  --dart-define=ENABLE_V2_LEARNING_STUDIO=true
```

The first backend command is the fast no-database test-body check, so coverage
is intentionally disabled while PostgreSQL integration tests are skipped. The
disposable-PostgreSQL command is the authoritative full backend and coverage
gate; it applies Alembic migrations, runs the complete suite, enforces the 95%
threshold, and drops its temporary database.

Before a Learning Studio build, verify catalog parity from the repository root:

```powershell
.\.venv\Scripts\python.exe scripts\sync_learning_catalog.py --check
```

Without the backend, the enabled Flutter build uses its generated bundled
catalog and labels the experience `Offline lessons`. Anonymous learning state
is memory-only. Progress synchronization requires an account-enabled backend;
opening a lesson never writes progress.

Run bounded retention cleanup with the account-enabled `DATABASE_URL` set:

```powershell
.\.venv\Scripts\python.exe scripts\cleanup_retention.py
```

Run the real Web critical flow from the repository root:

```powershell
$env:FLUTTER_EXECUTABLE='C:\Users\Rinay\Tools\flutter\bin\flutter.bat'
$env:CHROMEDRIVER_EXECUTABLE='C:\Users\Rinay\Tools\chromedriver-150\chromedriver-win64\chromedriver.exe'
.\.venv\Scripts\python.exe scripts\run_web_e2e.py
```

The verified JavaScript Web release uses `--no-wasm-dry-run` because Flutter's
optional WebAssembly compatibility pass stalled on the current Windows
toolchain. This flag does not disable or weaken JavaScript release compilation;
WebAssembly compatibility is not a V1 claim.

Verify the generated debug APK with the Android SDK's `apksigner`. If the batch
launcher cannot resolve Java, invoke `lib\apksigner.jar` with Flutter's
configured JDK 17. A valid Sprint 3 debug artifact reports `Verifies` and APK
Signature Scheme v2 `true`. The same acceptance check applies to Sprint 4.

## Configuration

Copy `.env.example` to an ignored `.env` only for local overrides. No real
secret belongs in committed files. `AUTH_SESSION_SECRET` is required in
production only when `ENABLE_ACCOUNT_SYSTEM=true`.

Sprint 4 temporary analysis references default to a 30-minute fixed lifetime,
1,000 in-memory entries, and a 256 KiB minimized snapshot limit. Override only
with `EDUCATION_REFERENCE_TTL_SECONDS`, `EDUCATION_REFERENCE_CAPACITY`, and
`EDUCATION_REFERENCE_MAX_BYTES`. Restarting FastAPI intentionally removes all
temporary references; these settings do not enable persistence.

The external Investigator remains disabled. `AI_PROVIDER_TIMEOUT_SECONDS`
defaults to 5 seconds and is capped at 30; `AI_PROVIDER_MAX_RETRIES` is limited
to zero or one. These settings do not configure a provider or secret, and
`ENABLE_AI_INVESTIGATOR=true` cannot start the education coordinator without an
explicit approved provider implementation.

## Temporary identity rename checklist

The Flutter runtime identity is centralized in
`frontend/lib/core/config/product_identity.dart`. When a permanent name is
approved, also update the platform-required mirrors in:

- `frontend/web/index.html`
- `frontend/web/manifest.json`
- `frontend/android/app/src/main/AndroidManifest.xml`
- repository documentation

## Android wrapper integrity

The wrapper launchers and JAR are versioned. `gradle-wrapper.properties` pins
the SHA-256 of the Gradle 9.1.0 complete distribution. Verify the JAR against
the hash recorded in `docs/DECISIONS.md` when upgrading Gradle; do not accept an
unreviewed wrapper change.

## Sprint 6 research pipeline

Install exact runtime and research dependencies into the development virtual
environment. The second lock is training-only and is intentionally absent from
the backend production runtime:

```powershell
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.lock
.\.venv\Scripts\python.exe -m pip install --no-deps -e backend
.\.venv\Scripts\python.exe -m pip install -r ml\requirements.lock
.\.venv\Scripts\python.exe -m pip install --no-deps -e ml
```

Run the offline synthetic pipeline only into a new ignored directory:

```powershell
$env:PYTHONHASHSEED='20260729'
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
$env:NUMEXPR_NUM_THREADS='1'
.\.venv\Scripts\python.exe -m security_analyzer_v1_ml.pipeline `
  --repository-root . `
  --config ml/configs/synthetic_pipeline.toml `
  --output ml/runs/manual-verification `
  --allow-final-test
```

The final-test flag is deliberately required, each run state permits one use,
and the output is always `research_only`. Do not copy a generated artifact into
production configuration: Sprint 6 has no approved artifact and production
startup will reject it.

Research checks:

```powershell
.\.venv\Scripts\python.exe -m pytest -c ml\pyproject.toml ml\tests
.\.venv\Scripts\python.exe -m mypy --config-file ml\pyproject.toml
.\.venv\Scripts\python.exe -m ruff format --check ml\src ml\tests
.\.venv\Scripts\python.exe -m ruff check ml\src ml\tests
.\.venv\Scripts\python.exe -m pip_audit -r ml\requirements.lock `
  --no-deps --disable-pip
```

See `TRAINING.md`, `EVALUATION.md`, and `REPRODUCIBILITY.md` before interpreting
any output.

## Release verification

The approved Development V1 / Research Demonstration source version is
`v1.0.0`. Verify version and repository integrity from the root:

```powershell
.\.venv\Scripts\python.exe scripts\verify_release_versions.py
.\.venv\Scripts\python.exe scripts\audit_repository.py
```

The full commands and results are recorded in `SPRINT_7_REPORT.md`. Final human
review is recorded separately in `ACCESSIBILITY_EVIDENCE.md` and
`MANUAL_ACCEPTANCE.md`; automated tests remain supporting evidence only.

For isolated verification, create a clean checkout/archive of the intended
commit in an ignored directory. Do not copy `.env`, `.env.compose`, virtual
environments, Flutter `build/`, Docker volumes, research runs/artifacts, or
private configuration. In the isolated copy:

1. create a new Python 3.12 virtual environment and install the exact backend
   and ML locks plus editable packages with `--no-deps`;
2. run `flutter pub get` from the committed Flutter lock;
3. generate a new ignored `.env.compose`; set process-local
   `POSTGRES_VOLUME_NAME` and `MAILPIT_VOLUME_NAME` to unique lowercase
   clean-check names; validate/start the pinned loopback services, and migrate
   a newly created empty disposable database;
4. run backend, explicit Mailpit, ML, static, Flutter, contract, browser E2E,
   version, and repository gates;
5. build Flutter Web and the Android debug APK and verify APK v2 signing;
6. prove development/testing/research startup and the intended production
   model-approval failure; then stop services and remove only synthetic
   temporary databases, dumps, and processes.

Record any prerequisite discovered during the isolated check before changing
these instructions.

The optional volume-name variables change only the Docker volume names and have
safe fixed defaults for normal development. Use a unique value such as
`quishguard-v1-rc-clean-<short-commit>-postgres-data`; never derive it from a
secret. Keep the same two values for `validate`, `start`, `status`, `stop`, and
the final explicit `clean` action. The clean action then removes only those
isolated volumes and leaves the normal development volumes untouched.

The governed synthetic dataset is explicitly checked out with LF endings by
`.gitattributes` because its manifest verifies exact bytes. Do not remove or
override that rule on Windows; a CRLF-converted fixture correctly fails the
dataset integrity gate.

## V2 Sprint 2 local result flow

Sprint 2 adds no dependency, migration, service, provider, secret, or feature
flag. Use the existing PostgreSQL/Mailpit, account-enabled FastAPI, and Flutter
Web commands above. Keep `127.0.0.1` consistent across the browser and API.

Secure Web cookies now use `Path=/api` so one anonymous or authenticated
session can authorize both `/api/v1` analyzer/education/account routes and the
private `/api/v2` result-experience route. After switching from an older build,
reload the Web app; new session bootstrap expires any legacy `/api/v1` cookie.
Do not disable CSRF or replace explicit credentialed CORS.

The private composition endpoint is:

```text
POST /api/v2/analyses/{analysis_id}/result-experience
```

It is normally called by the typed Flutter client after a real analyzer
response. Do not place private analysis references in shell history, logs, or
screenshots. `scripts/run_web_e2e.py` is the supported full local verification
because it creates fresh process-local secrets, migrates a disposable database,
uses one hostname, tests authentication plus all analyzers, and removes its
temporary processes/database.

## V2 Sprint 6B local game review

For saved progress, use the same `127.0.0.1` PostgreSQL/Mailpit,
account-enabled FastAPI, and Flutter Web setup. For the human game-only gate,
an anonymous review profile may instead set `ENABLE_ACCOUNT_SYSTEM=false` in
both processes; gameplay and session-only progress remain real, while saved
account progress is accurately unavailable. Enable the existing Learning
Studio flag on both sides; no game-specific secret, provider, external service,
or new database is required:

```text
ENABLE_V2_LEARNING_STUDIO=true
```

Run Flutter Web with the existing account and Learning Studio defines, then
open `http://127.0.0.1:7357/#/learn/games`. The bundled validated snapshot keeps
gameplay available if the backend becomes temporarily unavailable; account
progress synchronization is then truthfully unavailable. Review requirements
are in `V2_SPRINT_6B_HUMAN_REVIEW.md`.
# Optional Sprint 3C-A synthetic dark runtime

Normal development requires no empirical configuration and uses:

```text
ENABLE_EMPIRICAL_PREDICTOR=false
```

Tests generate the only approved synthetic package into an ignored temporary
directory. A non-production research process may set the flag plus
`EMPIRICAL_ARTIFACT_ROOT`, `EMPIRICAL_MANIFEST_RELATIVE_PATH`, and
`EMPIRICAL_MANIFEST_SHA256` to that package. Missing or invalid research
artifacts become typed unavailable signals and preserve deterministic output.
Do not point these settings at private X2B data. Production always rejects the
flag before reading a configured path.

Run the aggregate-only engineering benchmark from the repository root:

```powershell
.\.venv\Scripts\python.exe scripts\benchmark_empirical_runtime.py
```

# Sprint 4A local screenshot review

The October 13 detector discovery presentation is included in the standard
local review build on port 7357. It uses the existing API on 127.0.0.1:8000 and
the existing account/session configuration. Reload after rebuilding the static
Web bundle; do not change hostnames or regenerate session secrets to refresh UI.
Its lesson link follows `ENABLE_V2_LEARNING_STUDIO`. See
`DETECTOR_DISCOVERY_REVIEW.md` for the exact build command and review examples.
The screenshot runtime remains separately feature-gated as described below.

Normal builds keep `ENABLE_SCREENSHOT_ANALYSIS=false`. For the approved local
human-review profile only, use the exact reviewed Docker client and immutable
OCR image ID. Start the pinned PostgreSQL/Mailpit Compose services first and
run Alembic to head. Use one hostname (`127.0.0.1`) for Flutter and FastAPI.

The backend review process requires process-local random account secrets plus:

```text
APP_ENVIRONMENT=development
ENABLE_ACCOUNT_SYSTEM=true
ENABLE_SCREENSHOT_ANALYSIS=true
SCREENSHOT_OCR_DOCKER_EXECUTABLE=<absolute reviewed docker.exe>
SCREENSHOT_OCR_IMAGE_DIGEST=sha256:7bddd0d9f417f6de4ee8066235de27bd6ee51d334a4c8d0628b7284ac7aee49a
CORS_ALLOWED_ORIGINS=["http://127.0.0.1:7357"]
```

Start Flutter Web with:

```powershell
flutter run -d web-server --web-hostname=127.0.0.1 --web-port=7357 `
  --dart-define=API_BASE_URL=http://127.0.0.1:8000 `
  --dart-define=ENABLE_ACCOUNT_SYSTEM=true `
  --dart-define=ENABLE_SCREENSHOT_ANALYSIS=true
```

For a private Sprint 5A human-review build, also set the independent backend
capability:

```text
ENABLE_INVESTIGATOR_V2=true
```

and add this Flutter compile-time visibility flag:

```powershell
--dart-define=ENABLE_INVESTIGATOR_V2=true
```

Both settings are required for the interactive panel. Flutter cannot authorize
the feature if the backend flag is false. Omitting either flag preserves the
existing static deterministic Investigator. Do not set
`ENABLE_AI_INVESTIGATOR`, add a provider key, or enable external networking for
Sprint 5A.

Run the repeatable automated helpers from the repository root:

```powershell
.\.venv\Scripts\python.exe scripts\verify_screenshot_migration.py
.\.venv\Scripts\python.exe -m scripts.benchmark_screenshot_runtime
.\.venv\Scripts\python.exe scripts\audit_dart_osv.py `
  --dart C:\Users\Rinay\Tools\flutter\bin\dart.bat
```

This local profile is private development only. Do not publish the OCR image or
enable Screenshot Analysis in a normal/research-demonstration/production
configuration.

# Sprint 5B-1A external-AI configuration

No provider setup is permitted for 5B-1A. Keep:

```text
ENABLE_EXTERNAL_AI_PROVIDER=false
EXTERNAL_AI_MONTHLY_BUDGET_USD=0
```

The repository intentionally contains no provider API-key variable, SDK, HTTP
adapter, or runnable provider command. Do not add an OpenAI, Anthropic, or
Google credential to `.env`. `ENABLE_INVESTIGATOR_V2=true` continues to use the
approved deterministic Sprint 5A Investigator. Attempting to set
`ENABLE_EXTERNAL_AI_PROVIDER=true` fails typed settings validation until the
separate call authorization and adapter review.

The prices in `.env.example` are time-sensitive evaluation configuration, not
authorization. Recheck the official source immediately before any later call.
The future dedicated safety-ID HMAC key must be purpose-separated and at least
32 bytes, but no value is generated or configured in 5B-1A.

### Isolated homepage review — October 2026

The approved homepage defaults on (`ENABLE_HOME_REDESIGN_PREVIEW=true`). It uses the
existing main application and real backend, not a mock. Build into the separate
`frontend/build/web-home-review` directory and run the shared preview server with
`--home` on `http://127.0.0.1:7357`. Keep `API_BASE_URL=http://127.0.0.1:8000`
and explicit backend CORS for the same preview origin; do not mix hostnames or
broaden credentialed CORS. Do not start over an existing listener.

Exact build/start commands, feature flags, stop instructions and acceptance
boundary: `HOMEPAGE_VISUAL_PROOF.md`. Human visual approval was received October 13;
explicit false retains the old layout for regression checks. This flag does not
change analyzer or learning behavior.

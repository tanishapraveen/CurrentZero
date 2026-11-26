# Sprint 5 Report

Sprint 5 is complete. It adds the real PostgreSQL-backed anonymous/account
system, ownership, history, progress, transfer, retention, and Web/Android
credential boundaries approved for V1. It does not add a trained model, active
inspection, production mail, an external LLM provider, or production
deployment claims.

## 1. Delivered functionality

- Anonymous Web and native session bootstrap with explicit transport contracts.
- Registration with a generic non-enumerating response and no automatic login.
- Web/native login, current user, logout, page-session restoration, reset-code
  completion, verification-code completion, and password-confirmed deletion.
- Exact 15–256 Unicode-character/1,024-byte password policy with Argon2id.
- Separate display/comparison email forms with Unicode and IDNA coverage.
- Session-bound CSRF, purpose-separated token digests, PostgreSQL fixed-window
  limiting, key rotation support, and allowlisted audit events.
- Anonymous-session temporary, authenticated-session temporary, and saved-user
  analysis ownership enforced in PostgreSQL.
- Explicit current-session Save, saved history/detail, attempt persistence,
  topic progress, retention cleanup, and deletion cascades.
- Explicit anonymous transfer preview with no selection, selected transactional
  transfer, ownership validation, and bounded hashed idempotency.
- Flutter Account destination with registration/login, reset/verification,
  transfer selection, history/detail, progress, settings, logout, deletion,
  and Save actions on URL/QR/message results.
- Android secure-storage adapter and Web HttpOnly-cookie client boundary.
- Real local PostgreSQL and Mailpit environment with pinned images,
  localhost-only ports, health checks, named volumes, and deterministic
  start/stop/clean commands.

## 2. Database schema and migration

Alembic revision `410d5679314f` creates:

- `users`;
- `sessions`;
- `analyses`;
- `knowledge_check_attempts`;
- `topic_progress`;
- `account_tokens`;
- `transfer_operations`;
- `rate_limit_windows`;
- `security_audit_events`.

Foreign keys cascade or null references according to the privacy model.
`ck_analyses_exactly_one_owner` uses PostgreSQL `num_nonnulls` to reject both
zero-owner and multi-owner rows. `ck_analyses_retention_matches_owner` requires
temporary rows to expire and saved rows to have a save time with no expiry.
Session kind/transport/CSRF shape, token digest lengths, account-token purpose,
audit-category allowlists, and transfer digest lengths are also database
constraints. `alembic check` reported no schema drift.

## 3. Web and Android session design

Web uses only HttpOnly, SameSite=Lax cookies scoped to `/api/v1`; production
adds Secure. Web login and anonymous bootstrap never return the raw cookie
credential. Dart retains only the CSRF value in memory. Restoring a valid Web
session replaces the CSRF token without exposing or changing the cookie.

Native uses separate native endpoints and typed bearer responses. A native
Authorization header is the sole native authorization source and causes Web
cookies to be ignored. Missing Origin never selects native delivery. Android
stores authenticated and anonymous credentials only through
`NativeSessionVault` → `SecureStore` → `flutter_secure_storage` 10.3.1. Logout,
reset, deletion, and replacement clear or atomically replace the appropriate
secure key.

Adapter behavior, platform boundary, plugin compilation, Android debug APK,
and APK v2 signing were verified. Actual Android Keystore behavior was not run
on a physical device or emulator and remains a release-hardening task.

## 4. Transfer and authorization results

- Unsaved authenticated analyses are visible only to the creating session,
  including when another valid session belongs to the same user.
- Explicit Save succeeds only from that creating authenticated session.
- Saved rows are user-owned and are available to the user's other valid
  sessions.
- Transfer requires a valid authenticated session and a separately validated
  anonymous session. Idempotency never substitutes for ownership.
- Preview returns `selected_analysis_ids=[]`; Flutter renders every checkbox
  unselected and disables transfer until the user chooses at least one.
- Idempotent replay returns the recorded response. Reuse with another sorted
  payload returns `409`. Mixed owned/unowned selections roll back completely.
- Direct database tests prove invalid owner combinations cannot bypass API or
  repository authorization.

## 5. Retention and cleanup

Default expiry is 24 hours for anonymous sessions, temporary analyses,
idempotency records, and limiter windows; 30 days for authenticated sessions;
30 minutes for reset codes; 24 hours for verification codes; and 90 days for
allowlisted security audit rows. Saved minimized results and aggregate progress
remain until deletion.

`scripts/cleanup_retention.py` deleted zero currently expired development rows
at final acceptance and printed only category/count pairs. Its integration test
deletes expired temporary data while preserving saved history. Account deletion
removes user-owned sessions, analyses, attempts, progress, tokens, and transfer
records through foreign-key cascades.

## 6. Tests, builds, audits, and coverage

- Full PostgreSQL-backed backend gate: **348 passed, 1 optional local-service
  test skipped, 1 documented warning**, **95.68% branch-aware coverage**.
- Explicit real Mailpit SMTP delivery: **1 passed**.
- Flutter unit/widget tests: **49 passed**.
- Real Flutter Web → FastAPI → PostgreSQL/Mailpit E2E: **passed**. It covered
  anonymous URL/QR/message analysis, grounded education, Learn, registration,
  Web login, unselected preview, selected transfer, progress fetch, and history.
- Dart format drift: **none**. Flutter analysis: **no issues**.
- Flutter Web release: **passed** with the documented `--no-wasm-dry-run` and
  optional Cupertino-font notice.
- Android debug APK and secure-storage plugin compilation: **passed**. APK
  SHA-256: `0930811cd2a750aa2dee48f81dd51e4078e47e2d32e270e6ec06fd26583208fc`.
  APK Signature Scheme v2: **true**.
- Ruff format/lint: **passed**. Strict mypy: **97 source files, no issues**.
  Bandit backend/scripts: **passed**. `pip check`: **passed**.
- Locked Python dependency audit: **no known vulnerabilities found**.
- Alembic drift, OpenAPI and canonical fixture regeneration, whitespace,
  ignored-environment, tracked-secret, ordinary-browser-storage, and
  high-confidence credential scans: **passed**.
- The test run emits Starlette's documented `httpx` TestClient deprecation
  warning. Flutter lists seven newer constraint-incompatible transitive
  packages; the reviewed lock remains unchanged.

## 7. Feature commits

- `81f6bb5` — `build(dev): add verified PostgreSQL and Mailpit services`
- `dce440b` — `feat(persistence): add PostgreSQL ownership foundation`
- `e385c0c` — `feat(accounts): add secure sessions ownership and progress`
- `016bb6c` — `feat(frontend): add account history and secure session flows`
- Sprint-close documentation/acceptance commit: recorded after this report.

## 8. Assumptions and deviations

- The approved exact password, comparison-email, explicit transport,
  three-owner, unselected transfer, hashed idempotency, local limiter, audit,
  Mailpit, and Android acceptance decisions were implemented as specified.
- Web E2E uses `localhost` for both UI and API. An initial mixed
  `localhost`/`127.0.0.1` test correctly lost SameSite cookies; the harness was
  fixed without weakening cookie policy.
- The approved Android build installed Android SDK Platform 35 revision 2,
  required by the plugin build, in the existing per-user SDK. It did not install
  Android Studio, an emulator, Kubernetes, or Windows containers.
- No product requirement was silently replaced with SQLite, mock persistence,
  a frontend bearer for Web, or automatic anonymous transfer.

## 9. Security/privacy limitations and disclosed placeholders

- The deterministic development predictor remains a clearly labeled
  placeholder and production rejects it. No trained-model claim is made.
- Active destination inspection and all destination network requests remain
  backend-disabled. No active inspection gate is claimed complete.
- The external AI provider is disabled; the deterministic grounded explanation
  remains the operational Investigator path.
- Mailpit is local capture, not production delivery. Reset/verification mail is
  synchronous in V1.
- The limiter is single-deployment PostgreSQL state, not a distributed global
  abuse system.
- Cleanup must be externally scheduled; there is no production job runner.
- No live Android Keystore, device, or emulator runtime verification occurred.
- Release signing, production secrets, deployment, public identity/branding,
  and production model integration remain unfinished.

## 10. Manual verification

1. Run `scripts/local_services.ps1 start` and confirm both services are healthy
   and bound only to the documented loopback ports.
2. Set the ignored/local account environment described in `docs/SETUP.md`, run
   `alembic upgrade head`, and start FastAPI without its access log.
3. Start Flutter Web with `API_BASE_URL=http://localhost:8000` and accounts
   enabled.
4. Analyze without an account; open Investigator and complete a Knowledge
   Check.
5. Create an account and inspect the captured Mailpit verification code. Confirm
   registration does not log in automatically.
6. Sign in. Confirm transfer candidates are all unselected, select one, and
   transfer it.
7. Create another analysis while signed in, use Save, open it from History, and
   confirm Progress reflects later authenticated Knowledge Check attempts.
8. Log out and confirm analysis remains available anonymously but saved history
   requires sign-in.
9. Exercise reset/verification with Mailpit, then delete the account with its
   password and confirm history/current-user access is gone.
10. Run the commands in `docs/TESTING.md`, then stop local services.

## 11. Service shutdown

Final Compose status contains no PostgreSQL or Mailpit containers and no bound
project ports. Uvicorn and ChromeDriver E2E processes were also absent. Named
development volumes were preserved; `clean` remains the explicit destructive
volume-removal action.

## 12. Repository state

The sprint-close commit includes the documentation and acceptance record. The
final post-commit check confirms a clean working tree. Sprint 6 has not started.

## Commands executed

Material commands used during Sprint 5 included:

```text
Docker/host gate:
  Windows RAM and C: free-space queries
  Docker installer SHA-256 and Authenticode verification
  docker version
  docker compose version
  docker info
  wsl --version / WSL distribution checks

Local services:
  scripts/bootstrap_local_env.py
  scripts/local_services.ps1 validate|start|status|stop
  PostgreSQL version/query and Mailpit /readyz checks
  pinned image digest and loopback-binding inspection

Backend/database:
  pip install from backend/requirements.lock and editable backend install
  alembic upgrade head
  alembic current
  alembic check
  scripts/run_postgres_tests.py
  scripts/run_postgres_tests.py tests
  scripts/cleanup_retention.py
  pytest tests/integration/test_mailpit.py --no-cov (explicitly enabled)
  ruff format --check backend scripts
  ruff check backend scripts
  mypy backend/src backend/tests scripts
  bandit over backend/src and scripts
  pip check
  pip-audit -r backend/requirements.lock
  scripts/export_openapi.py
  scripts/export_contract_fixtures.py

Flutter/build/E2E:
  flutter pub add flutter_secure_storage:10.3.1
  dart format --output=none --set-exit-if-changed .
  flutter analyze
  flutter test
  flutter build web --release --no-wasm-dry-run
  flutter build apk --debug
  apksigner.jar verify --verbose --print-certs
  scripts/run_web_e2e.py

Repository:
  git diff --check
  tracked-file, ignored-environment, secret-pattern, and ordinary-storage scans
  feature commits after tested major boundaries
```

Observed corrective reruns are disclosed: two early test assertions compared
per-request random IDs as if they were leaks; the first E2E compile had one
missing explicit Web `null` vault argument; and the first live browser attempt
used mixed hostnames. Each issue was corrected, regression-covered where
meaningful, and followed by the passing full gates above.

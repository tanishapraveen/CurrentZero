# Verification Scripts

`verify_backup_restore.py` performs the bounded, synthetic-only PostgreSQL
backup/restore acceptance drill documented in `docs/BACKUP_RESTORE.md`. It
creates and removes only validated temporary database names and retains no
dump.

`benchmark_release.py` runs bounded synthetic API, database, Argon2id,
retention, artifact, and QR-memory regression measurements. It requires the
localhost-only Compose PostgreSQL service and always drops its uniquely named
database. `benchmark_web_startup.py` measures a built Flutter Web release using
fresh local headless Chrome sessions; callers must provide the reviewed
ChromeDriver and Web build paths. Neither benchmark runs during API startup.

`verify_release_versions.py` fails on RC version drift. `audit_repository.py`
reports counts only while checking tracked history for high-confidence secret
shapes, ignored private/generated paths, forbidden executable model formats,
and Gradle wrapper integrity.

## Local PostgreSQL and Mailpit

Create the ignored development credentials once:

```powershell
python scripts/bootstrap_local_env.py
```

Then manage the pinned localhost-only services deterministically:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/local_services.ps1 validate
powershell -ExecutionPolicy Bypass -File scripts/local_services.ps1 start
powershell -ExecutionPolicy Bypass -File scripts/local_services.ps1 status
powershell -ExecutionPolicy Bypass -File scripts/local_services.ps1 stop
```

Use `clean` instead of `stop` only when the local PostgreSQL and Mailpit named
volumes should also be removed. These services are development-only and do not
represent a production deployment.

For clean-checkout verification, keep the normal stack stopped and set unique
process-local `POSTGRES_VOLUME_NAME` and `MAILPIT_VOLUME_NAME` values for every
lifecycle command. Compose otherwise uses the fixed normal development volume
names. An explicit `clean` with the same isolated names removes only the clean-
check volumes.

`run_web_e2e.py` is the platform-neutral orchestration entry point for the real
Flutter Web-to-FastAPI critical flow. It starts local-only FastAPI and
ChromeDriver processes, runs the browser test on the allowlisted port, and
terminates their process trees in a `finally` block. The test exercises direct
URL, email/SMS, and safe checked-in QR flows through real HTTP endpoints. It
also opens each analysis's grounded Investigator, answers its Knowledge Check,
and opens a public Learn lesson. It uses Flutter's headless `web-server` drive
target to avoid depending on a browser debug extension.

Set `FLUTTER_EXECUTABLE` and `CHROMEDRIVER_EXECUTABLE` when those tools are not
on PATH. Run the script with the repository virtual environment so the pinned
backend is available.

`export_openapi.py` regenerates the committed API schema snapshot.

`export_contract_fixtures.py` regenerates deterministic passive URL, QR URL,
message, analysis-derived education, and public Learn fixtures plus the
565-byte documentation-domain QR PNG. Backend and Flutter tests parse the JSON
fixtures; the browser runner injects the PNG bytes only into its test picker.

`benchmark_empirical_runtime.py` creates a locally authored synthetic
research-only artifact in an operating-system temporary directory, verifies and
loads it, then reports aggregate load, normalization, sparse inference,
eight-request concurrency, and incremental-memory percentiles. It writes no
artifact or per-URL output into the repository and makes no empirical model
performance claim.

`verify_screenshot_migration.py` creates a disposable PostgreSQL database and
proves the status-width upgrade/downgrade/re-upgrade, historical-row
preservation, and Alembic drift gate. `benchmark_screenshot_runtime.py` must be
run as `python -m scripts.benchmark_screenshot_runtime`; it uses only authored
safe fixtures and the explicitly configured immutable local OCR image.

`verify_learning_studio_migration.py` creates a disposable PostgreSQL database
and proves the Sprint 6A learning-progress tables upgrade, downgrade,
re-upgrade, and Alembic drift gate.
`audit_dart_osv.py --dart <absolute dart executable>` queries OSV for the exact
resolved hosted Dart package/version pairs and prints aggregate advisory IDs.

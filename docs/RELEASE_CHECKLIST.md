# V1 release checklist

Release title: **Development V1 / Research Demonstration**

Target release: `v1.0.0`

## Scope and classification

- [x] Feature freeze preserved; no detector behavior, active inspection,
  external AI, screenshot analysis, production queue, or public production
  deployment added during finalization.
- [x] Current classifier remains the visibly disclosed deterministic
  development predictor; no trained or approved empirical model is claimed.
- [x] ML pipeline and artifacts remain research-only; production classification
  startup remains blocked.
- [x] Mailpit remains development-only and the Android APK remains debug-signed.
- [x] `/api/v1`, result schemas, feature/preprocessing schemas, policy versions,
  artifact schemas, migrations, and saved historical metadata are unchanged.

## Technical gates

- [x] Backend full suite with disposable PostgreSQL and branch-aware coverage at
  or above 95%; optional Mailpit test run separately and passed.
- [x] ML full suite with branch-aware coverage at or above 95%.
- [x] Alembic migrations reached head and schema-drift checks passed.
- [x] Ruff format/lint, strict backend/ML mypy, Bandit, and `pip check` passed.
- [x] Flutter formatting, static analysis, and unit/widget tests passed.
- [x] Real Flutter Web-to-FastAPI ChromeDriver critical flow passed.
- [x] OpenAPI and deterministic fixtures regenerated without unintended drift.
- [x] Flutter Web JavaScript release build passed.
- [x] Android debug APK built and official APK Signature Scheme v2 verification
  passed.
- [x] Production fail-closed configuration/model-approval matrix passed.
- [x] Dependency, vulnerability, license, container, Gradle, artifact, privacy,
  secret, raw-data, repository-history, and ignored-path audits passed.
- [x] Package, FastAPI, Flutter, and ML release versions aligned to `1.0.0`
  without schema-version drift.
- [x] Equivalent isolated-copy verification passed using fresh credentials,
  isolated service volumes, migrations, tests, E2E, builds, signature checks,
  production blocking, tracked-source comparison, and complete teardown.

## Human and finding gates

- [x] Human keyboard-only, focus-order/restoration, and visible-focus review.
- [x] Named Windows screen-reader review on the documented browser platform.
- [x] Human 200% zoom, narrow-layout, non-color status, deletion, transfer,
  expired-state, Knowledge Check, loading, timeout, empty, and error review.
- [x] Full manual acceptance matrix in `MANUAL_ACCEPTANCE.md`.
- [x] Finding `S7-A11Y-004` closed through completed review and explicit final
  human approval.
- [x] No unresolved critical or high finding.
- [x] No unresolved or unaccepted medium finding.
- [x] Low residuals for non-hashed Python locks and non-byte-reproducible debug
  APK packaging remain explicitly accepted and documented.
- [x] The optional local backup-helper assertion is recorded as accepted low
  finding `S7-OPS-021`; required PostgreSQL/migration gates and cleanup pass.

## Finalization gate

- [x] Final application and release-documentation changes are limited to the
  approved `1.0.0` finalization.
- [x] PostgreSQL, Mailpit, FastAPI, Flutter, ChromeDriver, and test processes are
  stopped after verification.
- [x] One focused release-finalization commit is the intended annotated-tag
  target.
- [x] Annotated tag name and immutable target policy are `v1.0.0`; the tag must
  never be moved, replaced, or overwritten.

Final readiness: **approved for `v1.0.0` as Development V1 / Research
Demonstration only**. This is not approval for production classification or
public production deployment.

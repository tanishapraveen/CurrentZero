# Sprint 5A — Investigator 2.0 Deterministic Foundation

Date: 2026-08-20

Branch: `codex/v2-development`

Status: **HR1 AUTOMATED GATE PASSED / HUMAN ITEMS 3–7 AWAITING RE-REVIEW;
SPRINT 5A NOT CLOSED**

## Scope and architecture

Sprint 5A adds an explicitly enabled, deterministic interactive explanation
layer to Results 2.0. The flow is owned trusted snapshot → minimized
`investigator-context-2.0.0` → server intent/applicability resolution → typed
`InvestigatorResponsePlanV2` → grounding validation → reviewed catalog render →
final structure/prose validation → one answer and applicable follow-ups.

The detector remains authoritative. Risk, Confidence, evidence, analyzer
versions, and snapshots cannot be changed by the Investigator. The capability
defaults off and is independent of the historical AI flag. No external AI
provider, SDK, credential, web lookup, DNS/destination inspection, browser
inspection, or active destination contact was added.

## Delivered boundaries

- Additive session/respond API routes preserve the existing screenshot/static
  V2 POST route and all V1 contracts.
- Unified ownership remains non-enumerating for unknown, expired, and foreign
  analyses. Deterministic per-analysis/owner rate, concurrency, input, and
  output limits are enforced and tested.
- Context is structurally minimized and screenshot-safe. Supported historical
  URL, QR, email, SMS, and screenshot snapshots adapt only faithful fields;
  otherwise the static deterministic fallback or typed unavailable state is
  used.
- Custom intent is server-derived. Unsupported or inapplicable requests receive
  a bounded supported alternative rather than invented context.
- Flutter provides 3–5 guided questions, a labeled 500-character custom field,
  Simple/Detailed/Technical depth, one current answer, relevant next questions,
  optional approved Learn links, deterministic/fallback status, and explicit
  non-persistence messaging.
- No conversation, question, answer, transcript, grounding trace, or implicit
  progress event is stored or ordinarily logged.

## Automated acceptance evidence

The figures in this section are the original Sprint 5A checkpoint. HR1 must
rerun the complete gate; its final evidence is recorded in the HR1 addendum
below.

- Backend/PostgreSQL complete suite: 789 passed, 3 approved skips, one known
  upstream deprecation warning, and exact unrounded branch-aware coverage
  95.31297248261264%. The separately enabled localhost Mailpit delivery test
  passes.
- ML regression remains 319 passing tests at 95.34285346712981% exact branch-
  aware coverage without accessing private Sprint 3 inputs.
- Flutter formatting and analysis are clean; all 136 unit/widget tests pass.
- Real Chrome E2E passes URL, email, SMS, QR, real screenshot OCR, interactive
  detailed Investigator response, Knowledge Check, Learn, account, transfer,
  explicit Save/history, and logout flows.
- OpenAPI and canonical fixtures reproduce byte-for-byte. V1 schemas and
  existing result fixtures are unchanged.
- Deterministic benchmark: three warmups, twenty measured requests, 6.489 ms
  p95 against the <=250 ms local engineering target; no external network used.
- Web release and Android debug APK builds pass. Android `apksigner` reports a
  valid v2 signature with one RSA-2048 Android Debug signer.
- Ruff, strict mypy, Bandit, `pip check`, Python advisory audits, Dart OSV,
  repository/history privacy-secret-model scans, release-version alignment,
  migration round-trip/schema drift, and Gradle integrity gates pass.

## Build evidence

- Human-review Web build: `frontend/build/web/`
- Web `main.dart.js`: 3,034,011 bytes; SHA-256
  `80A3D3665B03796067E372E950C862289A52CE7928317788F92A035D267F4716`
- Android debug APK:
  `frontend/build/app/outputs/flutter-apk/app-debug.apk`
- APK: 178,763,432 bytes; SHA-256
  `A613CE21622F737473DB1B9304E35B8998F04F0B90F0325879D6C2236E965FD1`

The APK is debug-signed and the build is a private development artifact, not a
public production release.

## Holds and limitations

The original checkpoint left every Sprint 5A human row pending. Subsequent
human results and HR1 disposition are recorded below; automation does not pass
any human decision. Sprint 5B has not started. Sprint 4B remains
`TECHNICALLY_QUALIFIED / PHYSICAL_DEVICE_GATE_PENDING`. At this historical
checkpoint, the Sprint 3 material remained under its retain-through-2026-09-10
decision and was not inspected, altered, retrained, recalibrated, deleted, or
extended during Sprint 5A. That status was superseded by the
[September 13 retention closure](SPRINT_3_RETENTION_DELETION_REPORT.md).

The unrelated untracked `webgps-extension/` directory was left exactly as
found: uninspected, unstaged, unmodified, undeleted, and not added to ignore
rules.

## Sprint 5A-HR1 correction checkpoint

Human review preserved items 1, 2, 8, and 9 as passed, failed items 3–6, and
partially failed item 7. The corrections are deliberately separated by owner:

- Flutter now places one loading/completion state and the one current answer
  directly after the triggering controls without focus movement. Selecting a
  new depth regenerates the same active question; a serialized latest-wins
  queue and request/depth validation prevent stale overwrite. Failed responses
  preserve the prior valid answer.
- `insufficient_evidence` omits normal Investigator questions and explains the
  boundary without implying Low Risk, while detector results remain visible.
- Screenshot OCR opts into validated bare-domain extraction. Unsupported
  surrounding language remains unavailable, but independently reliable domain
  evidence is passively analyzed and returns a partial result. No language
  meaning is fabricated.
- The deterministic message analyzer now recognizes a general delivery-problem
  pattern and escalates it only when paired with an actionable link,
  credential, payment, verification, download, or personal-information
  request. Delivery wording alone is Caution; brand mentions alone are not
  High Risk. New results use message feature/policy/predictor version `1.2.0`.

Focused evidence: 21 Flutter Investigator/Results tests passed; 23 URL-
extraction/screenshot-policy tests passed; and the combined message/screenshot
regression set passed 114 tests. Human items 3–7 remain failed/partial-fail
until explicit re-review. Sprint 5B remains blocked.

## HR1 complete automated gate — 2026-08-22

- Backend/PostgreSQL: 814 collected; 811 passed and 3 approved opt-in tests
  skipped. Exact unrounded branch coverage is 95.35185925629749%. The separate
  localhost Mailpit test passed.
- Migration: disposable proof passed `16 -> 32 -> 16 -> 32`, preserved its
  historical row, reached Alembic head `6f8b3c4a2d11`, and found no schema
  drift.
- ML: all 319 tests passed at exact branch coverage 95.34285346712981%. No
  private Sprint 3 opt-in or private-input path was enabled.
- Flutter: all 89 tracked Dart files are format-clean, analysis reports no
  issues, and all 139 unit/widget tests pass.
- Real Chrome E2E: URL, email, SMS, QR, real screenshot OCR, Investigator
  session/response, Knowledge Check, Learn, registration/login, explicit
  anonymous transfer, CSRF-protected Save/history, progress, and logout pass
  against a freshly migrated disposable PostgreSQL database. The runner
  removed its temporary database and child processes.
- Compatibility: V1/V2 OpenAPI and canonical fixture exporters reproduce with
  no generated drift. The only shared-fixture differences are the six
  pre-existing user deletions, which HR1 does not restore, stage, or modify.
- Static/security: backend production/tests and the active Sprint 5A scripts
  pass Ruff; strict mypy passes all 102 backend and 35 ML source files; backend,
  scripts, and ML Bandit scans report zero findings. `pip check` passes.
- Dependency/audit: both pinned Python locks report no known vulnerabilities;
  all 77 hosted Dart packages report zero OSV advisories. Repository/history
  secret, sensitive-environment, executable-model, ignored-private-path,
  release-version, Gradle distribution, and wrapper-JAR checks pass.
- Performance: three warmups and twenty deterministic Investigator requests
  produce 7.194 ms p95 against the 250 ms local engineering target, without
  external network use.
- Builds: Web release passes. `main.dart.js` is 3,038,088 bytes with SHA-256
  `02FE7B7DA184FEBDEA1F34D15D201E7DFC3F03638A6415F06EA7B6AEF178750F`.
  Android debug APK passes and is 178,777,506 bytes with SHA-256
  `EC8D733E27D753F88F9858F710D515DC72F1E4022A7F007B27ED3C553CA813CB`.
  Build-tools 36.0.0 verifies APK Signature Scheme v2 with one RSA-2048 Android
  Debug signer.

The broad historical `ruff ... scripts` example also reports pre-existing
format debt in frozen Sprint 3 research scripts; forcing mypy over tests/scripts
reports a pre-existing duplicate module path. HR1 did not change those scripts
or access their private data. The maintained gate is full backend
production/tests, full ML, and the active Sprint 5A scripts, as reflected in
`SETUP.md`. Bandit and repository audits still scan the complete scripts tree.

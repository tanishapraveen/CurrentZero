# Testing

## Release-blocker regressions — 2026-10-18

- Main History and Account share an owned saved-result viewer. Tests cover
  readable labels, loading, retry, and discarding an in-flight result after
  logout/owner change. The browser flow explicitly saves and reopens an analysis
  through the main History navigation.
- Game-message semantics expose each visible line as readable text without
  advertising a disabled editing field or duplicating the text.
- `python scripts/export_contract_fixtures.py --check` verifies all 11 current
  fixtures without writing them. Export selects the actual generated question's
  correct answer and asserts that there is exactly one; it does not assume an
  old catalog answer ID. Fixture bytes use canonical UTF-8/LF.
- Archived provider-qualification follow-ups are isolated from current product
  presentation. The frozen synthetic corpus/prompt bounds remain unchanged;
  these are offline tests, not permission to restart an external evaluation.
- Always select coverage configuration explicitly:
  `--cov-config=backend/pyproject.toml` or `--cov-config=ml/pyproject.toml`
  from the repository root (use `pyproject.toml` when already in that project).
  Report combined branch-aware coverage separately from branches alone.
- Historical real-research checks requiring the retired Python 3.12.13 build or
  deleted private inputs are explicitly skipped on the product environment.
  Synthetic guard tests still assert build/dependency/integrity rejection; no
  runtime gate, coverage threshold, or legitimate coverage scope is relaxed.

Full browser prerequisites, dedicated ports, safety flags, and the image-picker
test boundary are in `SETUP.md`. The current closure evidence supplements, rather
than erases, the initial `CURRENTZERO_RELEASE_READINESS_2026-10-18.md` findings.

## Guided detector learning correction — 2026-10-14

199 focused backend tests, 9 API-contract tests and 61 focused Flutter tests
passed. New regressions cover distinct Investigator intents at every depth,
the general quiz with no invented evidence, closest-lesson mappings, click-only
original-input changes, preserved message metadata, stale-request handling and
320px/large-text layout. Final runtime evidence and commands are in
`DETECTOR_GUIDED_LEARNING_REVIEW.md`. Human acceptance remains pending.


## Detector clarity refinement — 2026-10-14

181 focused backend tests and 55 focused Flutter tests passed. Education Ruff,
mypy (43 source files), Bandit, Dart formatting, full Flutter analysis and Web
release build passed. These are focused change checks, not a new full-release
or human-accessibility certification. Actual browser observations, commands,
manual cases and limitations are recorded in `DETECTOR_CLARITY_REVIEW.md`.


## History Lab source handoff — 2026-10-09

The documentary source-package suite has **35 passing tests** covering source
bindings, forbidden quiz/choice/privacy scope changes, exact timing, caption
parity, local paths and inert SVGs. Ruff format/lint, strict mypy and Bandit pass
for the new audit. The Node raster helper passes syntax checking; six keyframes
were rendered and visually inspected. Commands/results are in
`history_lab/PILOT_REPORT.md`.

These checks are not Jitter compatibility, cinematic-quality, Flutter media
playback, Android/Web FPS, offline media caching, or screen-reader acceptance.
All those gates remain open because no real export exists and no Android device
is connected. No Flutter/backend runtime code or dependency was changed.

## Approved stories: main-app rollout — 2026-10-09

- Complete Flutter suite: **448 passed**; focused game/navigation suite: **66
  passed**. Sixteen new product-page regressions cover one success and one failure
  ending in each of the eight approved stories, exact terminal/version payloads,
  no early submission, replay without resubmission, and advancing to another story.
- Formatting: 137 files, zero changes. Dart analysis: no issues. Main-app Web
  release build with accounts/Learning Studio enabled: passed; existing optional
  Cupertino font warning remains.
- Backend learning catalog/game/service suites: **104 passed**. These are not
  PostgreSQL tests; the pre-existing Starlette warning and an unwritable pytest
  cache warning were reported. Catalog reproducibility and repository audit pass.
- The new gateway is a test double, not proof of a database save. Fresh browser
  automation failed to initialize its Windows sandbox; Docker's engine also did
  not answer. Live browser and PostgreSQL verification remain **blocked**, not
  passed. Static HTTP 200 responses for the app and assets are only serving checks.

See `V2_DECISION_STORIES_ENSEMBLE.md` for commands, initial assertion correction,
manual checks, runtime state and limits. Owner approval of the artwork is recorded
separately in `V2_SPRINT_6B_HUMAN_REVIEW.md`.

## Workstation redraw — 2026-10-09

Full Flutter suite: **432 passed**. Three new actual-raster checks prevent a
return to a portrait-like display and verify its stand, base, keyboard and mouse
in each computer scene. Analysis, formatting, both Web release builds, catalog
parity and repository audit passed. Scene frames were visually inspected, but
live browser automation still cannot initialize; browser/human approval remains
pending. No backend/data behavior changed or backend suite was rerun. See
`V2_WORKSTATION_REDRAW.md` for exact commands, warnings and manual review steps.

## Decision-story scene corrections — 2026-10-09

Complete Flutter suite: **429 passed**. Backend catalog/API contracts: **41
passed**. Flutter analysis/formatting, Ruff, backend mypy (123 source files),
relevant Bandit, catalog reproduction, repository audit, and both review/product
Web builds passed. New tests cover end-of-motion choice timing, persistent jump
controls, paused/reduced-motion skips, mobile choice visibility and planted-foot
seating. Actual painter frames were reviewed, including the sit transition.

Live browser interaction remains **blocked**, not passed: the browser tool could
not initialize its local sandbox helper. Human visual approval is still pending.
The review server is at port 7376; it does not save progress. Exact commands,
initial failures, warnings, scope and manual checks are recorded in
`V2_DECISION_STORIES_SCENE_CORRECTIONS.md`.

## Game expansion batch 1 — 2026-10-03

Full Flutter suite: **269 passed**, including 25 detailed scene tests and ten
full-page submission regressions. Relevant backend suites: **99 passed**;
contract suite: **9 passed**. Format, analysis, Ruff, mypy, Bandit, catalog
reproduction, Web release build and repository checks passed. Actual release
browser walkthrough covered all ten new scene entries and representative
scoring/calendar/mobile flows. Database integration remains blocked, not passed.
Commands, initial failures and pending human checks: `V2_GAMES_BATCH_1.md`.

## Learning closure — 2026-10-03

The complete Flutter suite passed **233 tests** (44 new closure tests included).
The three relevant backend suites passed **95 tests**. Final Flutter analysis,
format checks, relevant Ruff/Bandit, full backend mypy, catalog reproducibility,
Web release build and repository checks passed. See `V2_LEARNING_CLOSURE.md`
for exact commands, browser evidence, warning disclosures, and review playlist.

The new tests assert observed consequences, every topic's completion flow,
320px/200% text/reduced-motion layouts, keyboard semantics, anonymous account
boundaries, and preservation of older progress without treating it as current
lesson completion. They do not prove child comprehension or human accessibility.

**PostgreSQL integration is not passed for this checkpoint:** Docker's Linux
engine was unavailable. Run the documented isolated integration command when
Docker is restored. Do not substitute mocks for that gate or declare closure
fully accepted before it and human review pass.

## V2 Sprint 0 regression policy

The complete approved V1 release gate is the permanent lower bound for V2.
`V2_ENGINEERING_GATES.md` records the exact V1 baseline and maps every critical
V1 capability to its continuing V2 regression requirement. V2 tests add to
rather than replace that evidence.

Sprint 0 is documentation-only. Its verification must prove the V2 branch
started at the exact V1 tree, V1 tag/snapshot identities remain unchanged, no
runtime/dependency/migration files changed, planned-document coverage is
complete, repository/version audits pass, services stop, and the final tree is
clean. Runtime results may be verified from the approved immutable release
evidence because the Sprint 0 diff cannot change runtime bytes.

Fresh Sprint 0 confirmation reran 472 passing backend tests plus one expected
Mailpit skip at 95.28% branch coverage, one explicit Mailpit test, 66 ML tests
at 95.78%, and 68 Flutter tests. Dart/Ruff formatting, Flutter analysis, Ruff
lint, strict mypy, Bandit, `pip check`, release versions, repository audit, and
documentation/runtime-diff checks passed. Full commands, warnings, the
superseded wrapper timeout, and unchanged expensive artifact-gate evidence are
recorded in `SPRINT_0_V2_REPORT.md`.

## Recoverability and retention

Run `scripts/verify_backup_restore.py` only against the documented localhost
Compose services. It validates a synthetic source before dumping, restores it,
compares revision/constraints/rows, exercises restored ownership/sessions and
tokens, and removes all temporary state. The PostgreSQL retention suite covers
every expiring table, preservation of saved history, and cleanup idempotency.

## Sprint 5 account and persistence layers

- Exact-input password and Unicode/IDNA email unit tests cover character and
  UTF-8 byte boundaries, non-normalization, hash verification, token shape,
  malformed storage, and keyed digests.
- Real PostgreSQL API tests cover explicit Web/native anonymous and login
  contracts, HttpOnly/no-bearer Web responses, native cookie independence,
  generic failures, CSRF binding/rotation/revocation, password reset,
  verification, deletion, rate limits, and session restoration.
- Direct PostgreSQL constraint tests prove invalid zero-owner and multi-owner
  analysis rows fail outside the repository layer.
- Ownership tests cover session-isolated unsaved analyses, current-session-only
  Save, user-wide saved history, explicit native anonymous proof, no-default
  transfer preview, idempotent replay, changed-payload rejection,
  all-or-nothing cross-owner rejection, attempt recording, progress, and
  retained saved rows.
- Mail tests include an in-process SMTP adapter boundary and an explicitly
  enabled real localhost Mailpit delivery check.
- Flutter tests cover Web CSRF/no-bearer headers, native bearer/no-cookie
  behavior, secure-store-only credential replacement, malformed credential
  deletion, anonymous account messaging, and unselected transfer UI.
- The real Chrome E2E creates a disposable migrated PostgreSQL database and
  exercises anonymous URL/QR/message analysis, grounded education, Learn,
  registration, Web login, explicit transfer selection, progress fetch, and
  saved history. It drops the database and stops Uvicorn/ChromeDriver in all
  exit paths.
- Android acceptance compiles `flutter_secure_storage`, builds a debug APK,
  hashes it, and verifies APK Signature Scheme v2. No emulator or physical
  device is used.

The full coverage gate is run through the disposable PostgreSQL runner so
account routes count toward the same branch-aware 95% threshold:

```powershell
.\.venv\Scripts\python.exe scripts\run_postgres_tests.py tests
```

Final Sprint 5 acceptance results:

- Backend: 348 passed, one optional local-service test skipped in the coverage
  run, one documented upstream warning, 95.68% branch-aware coverage.
- Real Mailpit delivery: 1 passed when explicitly enabled.
- Flutter unit/widget: 49 passed; Dart formatting unchanged; Flutter analysis
  reported no issues.
- Real Chrome Web-to-FastAPI/PostgreSQL flow: passed, with the disposable
  database dropped and child processes stopped.
- Web release and Android debug APK builds: passed. APK SHA-256 is
  `0930811cd2a750aa2dee48f81dd51e4078e47e2d32e270e6ec06fd26583208fc`;
  APK Signature Scheme v2 verified `true`.
- Ruff format/lint, strict mypy over 97 files, Bandit over backend/scripts,
  `pip check`, Alembic drift, OpenAPI/fixture regeneration, ignore/secret/
  ordinary-storage scans: passed.
- Locked Python dependency audit: no known vulnerabilities found.

## PostgreSQL integration tests

`scripts/run_postgres_tests.py` creates a randomly named local database, runs
the complete Alembic migration chain, executes the selected pytest scope, then
terminates remaining connections and drops the database in a `finally` block.
It never prints the database URL or local password. The default scope verifies
the PostgreSQL ownership and repository layer without applying the global
coverage threshold; the final Sprint gate passes `tests` explicitly so the
complete suite and coverage policy run against PostgreSQL.

The constraint suite inserts invalid records directly through SQLAlchemy. This
proves that zero-owner, multiple-owner, and invalid saved-retention records are
rejected by PostgreSQL rather than merely filtered by API code.

## Sprint 1 layers

- Pydantic serialization and invariant tests.
- FastAPI request, response, validation, and configuration tests.
- OpenAPI snapshot drift and canonical fixture validation.
- Static formatting, linting, typing, and security checks.
- Dart DTO and exhaustive enum parsing tests.
- Flutter form, typed-error, accessibility, and Results widget tests.
- A real Flutter Web-to-FastAPI critical flow.
- Android debug APK compilation as smoke verification.

Tests use reserved documentation domains and make no destination request.

## Acceptance rule

A check that cannot run is not reported as passing. Sprint 1 is incomplete until
all first-milestone checks pass or an approved exception is recorded.

## Current Sprint 1 verification

- Backend: 32 tests pass with 96.14% branch-aware coverage.
- Backend Ruff formatting/linting, strict mypy, and Bandit pass.
- The locked Python dependency audit reports no known vulnerabilities.
- Flutter: 12 DTO, HTTP, form, error, responsive, accessibility, and Results
  tests pass.
- Dart formatting is unchanged.
- Flutter analysis passes with no issues.
- The real Chrome Flutter Web-to-FastAPI critical flow passes.
- The Flutter Web release build passes.
- The Android debug APK build passes and `apksigner` verifies its v2 signature.
- OpenAPI regeneration is byte-for-byte stable against the checked snapshot.
- Repository whitespace, ignore-policy, secret-pattern, sensitive-log, and
  forbidden active-network client scans pass.

The test suite emits one documented upstream Starlette TestClient deprecation
warning. The browser run also reports newer but constraint-incompatible
transitive test packages; neither warning changes the resolved lock file.

## Sprint 2 additions

- Offline normalization tests cover HTTP(S), schemeless input, default and
  unusual ports, IDN/Punycode, Public Suffix List extraction, IPv4/IPv6,
  user-information removal, and safe failures.
- Feature/evidence tests cover shorteners, reviewed brand mismatches, lexical
  tokens, encoded and unusual characters, long URLs, deep subdomains, and query
  value minimization.
- Predictor-interface tests verify vector ordering, named decision rules,
  placeholder metadata, calibration separation, and confidence independence.
- Service/API tests verify complete passive results, all three risk levels,
  typed normalization failures, unavailable checks, context non-interference,
  and socket-blocked operation.
- The passive canonical fixture is parsed by Pydantic and Dart, and OpenAPI
  drift remains test-enforced.
- Flutter widget tests verify separate risk and confidence presentation,
  structured evidence metadata, passive-only/finality disclosure, and the
  explicit Low Risk safety disclaimer.
- The Web end-to-end flow asserts the real passive response and development
  model disclosure rather than the removed canonical fixture result.

## Current Sprint 2 verification

- Backend: 81 tests pass with 97.59% branch-aware coverage.
- Ruff formatting/linting, strict mypy, Bandit, and `pip check` pass.
- The pinned Python dependency audit reports no known vulnerabilities.
- Flutter: 14 DTO, HTTP, form, error, responsive, accessibility, and Results
  tests pass; Dart formatting is unchanged and analysis finds no issues.
- The real Chrome Flutter Web-to-FastAPI passive URL flow passes.
- Flutter Web release and Android debug APK builds pass; the APK's v2 signature
  verifies.
- OpenAPI and the passive canonical fixture regenerate byte-for-byte.
- Ignore-policy, secret-pattern, sensitive-log, model-artifact, and forbidden
  destination-network-client scans pass.

## Sprint 3 QR decoder additions

- Decoder tests cover PNG/JPEG, strict base64, encoded and decoded size limits,
  extension/type/signature mismatches, malformed input, excessive dimensions,
  no symbol, multiple symbols, decoded-text limits, buffer clearing, no file
  writes, and safe logging.
- Safe generated fixtures use only documentation domains or unmistakably
  nonprivate text. No live destination is contacted.

## Sprint 3 message URL additions

- Tests cover HTTP/HTTPS/`www.` extraction, punctuation, normalization-based
  deduplication, textual ordering, email-domain exclusion, bare-domain
  deferral, the ten-URL cap, safe malformed/provider failures, passive URL
  service reuse, socket-blocked operation, private-value representations, and
  bounded hostile input performance.

## Sprint 3 message evidence and API additions

- Parameterized tests cover every bounded message indicator rule and verify
  that matched phrases are not echoed in evidence.
- Fake verification-code tests verify detection and prove the code is absent
  from evidence and serialized results.
- Policy tests cover High Risk URL precedence, sensitive-plus-manipulation,
  sensitive-only Caution, weak Low Risk observations, and risk/confidence
  separation.
- Service tests cover ordinary low-signal messages, multiple ordered URL
  results, partial outcomes after failures or the ten-URL cap, context
  non-interference, maximum-length hostile text, and private-data suppression
  in representations, responses, and logs.
- API tests cover the real message service, socket-blocked destination access,
  typed validation, early total-body rejection, and safe response content.
- The full backend suite currently contains 183 passing tests with 97.21%
  branch-aware coverage; OpenAPI drift is enforced after the message endpoint
  addition.

## Sprint 3 Flutter QR/message additions

- Exhaustive DTO tests parse QR URL/non-URL variants, message actions, ordered
  URL sub-results, and contextual-caution separation; unknown enum values fail.
- Typed gateway tests verify QR JSON/base64/context and email/message/context
  request shapes plus response parsing.
- QR widget tests cover selection, preview, post-submit byte clearing,
  assumed-scheme disclosure, nested passive results, non-URL no-score behavior,
  and optional context forwarding.
- Message widget tests cover required body validation, compact
  sender-recognition/expected context forwarding, absence of duplicative
  free-text context prompts, successful raw-form clearing, separate
  risk/confidence, grounded requested actions, contextual-risk separation, and
  inert nested URL results.
- Picker tests cover valid PNG selection, unsupported extension rejection, and
  the pre-base64 5 MiB byte limit.
- The full Flutter suite currently contains 26 passing tests, and Flutter
  static analysis reports no issues.

## Sprint 3 real browser flow

- The headless Flutter Web test uses the real FastAPI process and fixed
  allowlisted origin; it does not substitute an in-memory or mock backend.
- The flow submits a documentation URL, a fake high-signal message, and the
  565-byte checked-in QR PNG. FastAPI returned HTTP 200 for all three endpoints.
- The test verifies separate risk/confidence rendering, development predictor
  disclosure, message form clearing, QR preview clearing, assumed-HTTPS
  disclosure, and the real Pillow/ZXing decoder version.
- Direct `-d chrome` attempts failed before app execution because Flutter's
  DWDS debug transport could not connect. The committed runner uses the
  headless `-d web-server` path and passes without that debug bridge.

## Current Sprint 3 acceptance verification

- Backend: 183 tests pass with 97.21% branch-aware coverage. Ruff format/check,
  strict mypy, production/script Bandit scans, and `pip check` pass.
- The exact Python lock audit reports no known vulnerabilities.
- Flutter: 26 tests pass; 28 Dart source/test files are formatted; static
  analysis reports no issues.
- Direct and development Flutter dependencies are current. Four SDK-constrained
  transitive packages have newer upstream releases; the reviewed lock remains
  unchanged. OSV audited all 48 locked hosted Pub packages and found no known
  vulnerabilities.
- The real local browser flow passes URL, message, and QR submissions against
  FastAPI. All analysis endpoints return HTTP 200, and child processes/listeners
  are removed afterward.
- The JavaScript Web release build passes with Flutter's optional WebAssembly
  dry run disabled. WebAssembly compatibility is not claimed. Flutter repeats
  the documented non-blocking optional Cupertino-font notice.
- The Android debug APK build passes, and Android `apksigner` verifies its APK
  Signature Scheme v2 signature. Gradle wrapper and distribution hashes match
  their reviewed pins.
- All six generated OpenAPI/contract artifacts regenerate byte-for-byte.
- Tracked-file, secret-pattern, model-artifact, raw-log, and prohibited
  destination-network-client scans pass.

## Sprint 4 temporary ownership foundation

- Reference-store tests cover 256-bit token shape, digest-only ownership,
  same-session retrieval, cross-session denial, missing references, fixed
  expiration, cleanup, no resurrection, deterministic FIFO eviction, capacity,
  maximum serialized size, active-reference overwrite rejection, restart loss,
  caller-mutation isolation, and concurrent writes.
- API tests verify token issuance, recognized-session reuse, invalid-session
  replacement, CORS allow/expose headers, cross-session absence behavior, and
  omission of session/analysis references from normal structured logs.
- URL, QR, and message snapshots are checked for removal of raw URLs, decoded
  payloads, message bodies, context text, private query data, and evidence
  observed values.
- Educational schema tests reject client-supplied quiz authority, inconsistent
  fallback metadata, ungrounded available checks, duplicate answer IDs, and
  invalid practice answers.
- The current backend suite contains 235 passing tests with 97.10%
  branch-aware coverage. Ruff and strict mypy pass.
- The Flutter suite contains 28 passing tests. The shared typed client accepts
  only correctly shaped server-issued temporary session headers, retains the
  value in memory, and returns it on later requests; formatting and static
  analysis pass.

## Sprint 4 catalog validation

- Tests require all seven supported concepts and exactly the six approved Learn
  topics with one consistent catalog version.
- Malformed catalog tests cover duplicate and missing IDs, missing and
  contradictory references, orphaned concepts, missing/unknown evidence
  categories, invalid correct answers, duplicate option IDs/text, fewer than
  three options, unsafe URL/markdown text, external domains, and unsupported
  versions.
- The same loader used by FastAPI startup is tested with malformed data and
  fails before application startup completes.
- Typed topic summary/detail conversion and QR informational-evidence mapping
  are deterministic and contain no decoded QR payload.

## Sprint 4 deterministic Investigator

- URL, QR URL, non-URL QR, SMS, and email snapshots exercise one shared report
  service. Non-URL QR output must contain no fabricated risk or confidence.
- Tests require separate risk and confidence claims, copied detector actions
  and version metadata, explicit uncertainty and unavailable checks, and
  stable deterministic output.
- Safety regressions reject ineligible catalog mappings and scan serialized
  reports for destinations, prompt-injection markers, active-inspection claims,
  sender-verification claims, and definite-safety language.
- Focused verification: Ruff formatting/checking, strict mypy, and 40
  Investigator/schema/catalog tests pass.

## Sprint 4 provider grounding and fallback

- Provider tests cover the default-disabled path, valid grounded selection,
  strict input minimization, prompt-injection text exclusion, configuration
  failure, timeout, unavailable service, successful bounded retry, unexpected
  exception, malformed schema/version, and forbidden free-form/link fields.
- Grounding regressions reject changed risk/action data, invented active
  inspection, unknown evidence references, and missing report sections. Every
  rejection returns the unchanged deterministic baseline with a typed fallback
  reason.
- Timeout and unavailable-service tests prove the maximum of two total calls;
  unexpected exceptions prove no retry.
- Focused Investigator/provider/schema verification contains 45 passing tests.
- The full backend suite after this boundary contains 276 passing tests with
  96.83% branch-aware coverage; Ruff, strict mypy, and Bandit pass.

## Sprint 4 Knowledge Check and Today You Learned services

- URL, QR, and message snapshots prove deterministic concept selection,
  evidence-ID grounding, suspicious-before-protective priority, three/four
  option bounds, and QR payload suppression.
- Correct and incorrect answer tests prove the backend reconstructs the check,
  uses the authoritative catalog answer/explanation, and rejects unknown check
  or answer IDs.
- Empty and user-provided-only evidence returns `no_check_available`; it cannot
  author a question or Today summary. Ineligible concept/category mappings fail
  closed for both services.
- Today summaries contain one to three distinct catalog concepts, cite only
  actual minimized evidence IDs, and omit injection-like evidence prose and
  links.
- Focused learning/schema/catalog verification contains 42 passing tests.
- The full backend suite after these services contains 291 passing tests with
  96.93% branch-aware coverage; Ruff, strict mypy, and Bandit pass.

## Sprint 4 education API, ownership, and caching

- The URL education flow verifies deterministic Investigator, Knowledge Check,
  Today You Learned, answer reconstruction, unchanged labels/actions, grounded
  evidence IDs, and absence of the submitted destination.
- Private success, validation, invalid-answer, missing-header, unknown,
  cross-session, expired, and evicted responses assert the non-store cache
  policy. Missing, cross-session, expired, and evicted references have the same
  status, code, message, and details.
- Answer API tests reject client-supplied correct answers, evidence, and
  explanations. Expired and FIFO-evicted checks cannot be answered.
- Logging tests inspect structured record fields and require the literal route
  template while excluding the analysis ID and temporary-session token.
- Public Learn tests require exactly the six approved topic IDs, safe topic
  detail content, a one-hour success cache, and a one-minute missing-topic
  cache with no temporary-session variance.
- The full backend suite after the API boundary contains 304 passing tests with
  96.70% branch-aware coverage; OpenAPI drift, Ruff, strict mypy, and Bandit
  pass.

## Sprint 4 Flutter Investigator and Knowledge Check

- Canonical shared fixtures cover the deterministic Investigator, available
  Knowledge Check, correct answer response, and Today You Learned contracts.
  Backend contract tests parse every fixture; Dart tests reject unknown enums.
- API-client tests require the retained temporary-session header on private
  education calls and assert that answer submission contains exactly the check
  ID and selected answer ID.
- Widget tests cover the guided non-chat entry point, separate risk/confidence
  cards, evidence and limitations, safe action, Knowledge Check selection and
  feedback, Today You Learned, neutral deterministic-fallback disclosure,
  expired-reference retry, reduced-motion loading, keyboard operation,
  semantic selected state, and a narrow viewport without overflow.
- Focused Flutter verification contains 25 passing contract, client, Results,
  QR/message regression, and education widget tests. Flutter static analysis
  passes with no findings.

## Sprint 4 public Learn Flutter experience

- Canonical fixtures cover the exact six-topic list and a URL-structure lesson
  with practice. Python and Dart contract tests parse both; Dart rejects a
  practice item whose correct answer does not reference an option.
- A client test first establishes a temporary analysis session, then proves
  both public Learn requests omit that token while using the public routes.
- Widget tests cover the narrow list-to-detail-and-back flow, local correct
  practice feedback, and the wide list/detail split without overflow. The app
  shell test verifies anonymous navigation into Learn.

## Sprint 4 real browser education flow

- The existing headless Flutter Web-to-FastAPI test now completes a URL,
  message, and safe QR analysis; for each result it opens the Investigator,
  verifies distinct risk and confidence sections, answers the actual generated
  Knowledge Check correctly, and observes authoritative feedback.
- The same browser session then loads the public six-topic Learn list and opens
  the URL-structure lesson through real HTTP. FastAPI returned HTTP 200 for all
  analyzer, private education, answer, Learn-list, and Learn-detail calls.
- Captured structured request logs use `{analysis_id}` for every private
  education route. The runner completed successfully and removed its FastAPI,
  ChromeDriver, and Flutter child processes.

## Current Sprint 4 acceptance verification

- Backend: 305 tests pass with 96.70% branch-aware coverage. Ruff reports 67
  files formatted and no lint findings; strict mypy checks 66 source, test, and
  script files; production and script Bandit scans report no issues; `pip
  check` passes.
- Dependency audits: the exact Python lock has no known vulnerabilities. All
  direct Flutter dependencies are current, four SDK-constrained transitive
  packages have newer incompatible releases, and OSV reports no known
  vulnerabilities across 48 hosted locked Pub packages.
- Flutter: all 42 unit, contract, API-client, controller, accessibility,
  responsive, and widget tests pass. Formatting is unchanged and static
  analysis reports no issues.
- Browser: the real headless Flutter Web-to-FastAPI analysis, Investigator,
  Knowledge Check, and Learn flow passes. All 18 local HTTP requests succeed,
  dynamic education paths are redacted, and no listeners remain afterward.
- Builds: the JavaScript Web release and Android debug APK compile. Android
  `apksigner` verifies one 2,048-bit RSA signer and APK Signature Scheme v2.
- Contracts: all 12 OpenAPI, JSON, and PNG artifacts regenerate byte-for-byte.
  The repository scan covers 174 tracked files and finds no prohibited private
  artifact, credential pattern, production destination client, model artifact,
  or Flutter provider secret.
- One upstream Starlette TestClient deprecation warning, the documented Web
  Cupertino-font notice, and the Android SDK XML-version warning remain known
  non-blocking toolchain limitations.

## Sprint 6 Path B verification

The research suite covers authoritative feature parity, strict data ingestion,
safe destination enforcement, relationship-aware split isolation, candidate
selection boundaries, deterministic baselines, held-out calibration failures,
metric calculations, one-time final-test state, canonical packaging, two-run
reproducibility, offline execution, and absence of a production-approval switch.
It passes **66 tests with 95.78% branch-aware ML coverage**.

The full backend/PostgreSQL suite covers strict artifact schemas, expected and
referenced digests, unknown/duplicate/binary/non-finite/oversized/traversing/
symlinked/corrupt artifacts, exact vector dimensions/order/schema, bounded
inference, non-finite math, research-only results, development fallback, and
production startup rejection. It passes **388 tests, 1 optional Mailpit test
skipped in that run, 95.11% branch-aware backend coverage**. The explicitly
enabled localhost Mailpit delivery test passes separately.

Two separate clean pipeline processes produced byte-identical outputs for all
9 declared artifact/scientific files. Manifest SHA-256 was
`6fa407a1d2f7ffa0e14ac34543e7d0e8216a575e60a40db20185c03e2d0520b5`;
the comparison reported zero mismatches. Operational final-test state was
present and explicitly excluded from reproducible content.

Ruff formatting/check covers 130 Python files, strict mypy covers 107 backend
source/test/script files plus 11 ML source files, and Bandit scans 11,847 lines;
all pass with no Bandit findings. `pip check` reports no broken requirements.
PyPI advisory audits of both exact-pinned locks report no known vulnerabilities.
OpenAPI and canonical fixture regeneration produces no drift.

Flutter formatting is unchanged, analysis reports no issues, and all **49**
unit/widget/contract tests pass. The JavaScript Web release and Android debug
APK build; `apksigner` verifies one 2,048-bit RSA debug signer and APK Signature
Scheme v2. The real browser-to-FastAPI URL, message, QR, Investigator,
Knowledge Check, Learn, account, explicit transfer, history, and progress flow
passes over localhost.

> Synthetic pipeline verification metrics; not empirical product performance;
> not suitable for model selection claims; not suitable for production
> approval.

## Sprint 7 accessibility verification

Accessibility verification is split deliberately. Flutter widget tests cover
keyboard order, live status semantics, non-color risk meaning, narrow layouts,
200% text scaling, explicit transfer selection, account deletion, expired
references, reduced motion, and Knowledge Check feedback. Static analysis must
also pass with no findings.

Human keyboard, visible-focus, browser 200% zoom, narrow-layout, and named
screen-reader review is tracked separately in `ACCESSIBILITY_EVIDENCE.md`.
Automation is not reported as a substitute for that review. Until the human
record is complete or explicitly accepted, finding S7-A11Y-004 remains open.
The 2026-07-29 focused run passed all 22 account, URL Results, and education
widget tests, and Flutter static analysis reported no issues.

## Sprint 7 performance verification

`scripts/benchmark_release.py` measures bounded passive analysis, education,
Argon2id login, history, transfer, retention, artifact-load, and QR memory
regressions with synthetic records. `scripts/benchmark_web_startup.py` measures
a fresh local Chrome first-render proxy and guarantees server/driver shutdown.
The Flutter widget suite separately measures local validation feedback.

All approved local budgets passed on the recorded Sprint 7 host. The complete
method, warmups, iterations, values, security-preservation statement, cleanup
evidence, and interpretation limits are in `PERFORMANCE.md`.

## Sprint 7 release and supply-chain verification

- RC package/display versions are checked across backend, ML, Flutter, and
  FastAPI metadata without changing analysis schema or policy versions.
- Fifty-eight focused production-gate tests reject the development predictor,
  missing/research/malformed/mismatched/relabelled artifacts, unsafe feature
  flags, unsafe CORS, and missing required configuration. Safe-error tests
  exclude full temporary paths, private payload markers, passwords, and secret
  values.
- Compose uses reviewed tag-plus-digest image references; the Gradle wrapper JAR
  and distribution hashes match; generated research paths remain ignored; and
  the backend has no executable-model loader.
- Separate Python lock audits and the exact Dart OSV batch reported no known
  advisories. Direct Flutter dependencies remain current; constrained
  transitive updates were not forced during feature freeze.

See `SUPPLY_CHAIN.md` for license records, exact digests, the hash-lock residual,
and the scope limits of the Git-history pattern scan.

## Sprint 7 full working-repository gate (2026-07-29)

- Backend: 417 passed, one intentionally optional local-service test skipped,
  95.17% branch-aware coverage. The optional Mailpit test was then explicitly
  enabled and passed.
- ML: 66 passed, 95.78% branch-aware coverage.
- Python: 137 files already formatted; Ruff lint clean; strict mypy clean over
  114 backend/test/script and 11 ML files; Bandit scanned 13,368 lines with no
  finding; `pip check` found no broken requirement.
- Flutter: 53 files formatted unchanged, static analysis clean, 55 unit/widget
  tests passed. Local validation feedback p95 was 43.856 ms in the final full
  widget run.
- OpenAPI and shared fixtures regenerated with no diff.
- The real browser runner passed URL, message, QR, Investigator, Knowledge
  Check, Today You Learned, Learn, registration/login, explicit selected
  transfer, history, and progress through local HTTP.
- Flutter Web release and Android debug APK builds passed. Official Android
  `apksigner` verified v2 signing with one 2,048-bit RSA debug signer. APK
  SHA-256: `36F0F1143EF776A7996BCA0BBBB946226AD190878D144D06B90929CFEBA47711`.

The backend warning is the documented upstream FastAPI/Starlette TestClient
deprecation. Web emits the documented optional Cupertino font notice while
source uses Material icons. Android emits the documented SDK XML tool-version
warning. Human accessibility and manual acceptance remain separate pending
gates and are not counted as passes here.

## Sprint 7 corrected clean-checkout gate

Detached commit `9507e66134cd07c72aabe263673d729ee4549786` was checked
out with Windows `core.autocrlf=true`. The first attempt correctly exposed
CRLF conversion of the byte-hashed governed JSONL; `.gitattributes` fixed the
checkout policy while preserving the approved SHA-256. A newly created
worktree then repeated the exact 417-backend/95.17%, Mailpit, 66-ML/95.78%,
Python static, 55-Flutter, contract, audit/version, browser E2E, Web, APK, and
v2-signature gates successfully.

Development, testing, and research-demonstration health checks passed.
Production failed at the intended approved-artifact gate and its configuration
error remained redacted. The clean tracked tree had no diff. Unique clean-check
volumes, random credentials, virtual environment, build outputs, pytest state,
worktree, temporary databases, and all API/browser/driver/service listeners
were removed. Existing normal development volumes were preserved.

## Sprint 7 local Web runtime regression

Finding S7-RUNTIME-011 reproduced the actual browser cookie failure caused by a
`127.0.0.1` Flutter origin paired with a `localhost` API URL. The focused unit
test rejects that hostname pair before the browser runner starts. The real Web
runner now serves Flutter and calls FastAPI through `127.0.0.1`; its final
cross-layer run passed URL, email, SMS, safe QR, registration, login, selected
transfer, explicit Save, history, progress, and logout. FastAPI recorded the
expected initial `401` session probes followed by successful bootstrap and
`200`/`202` feature responses; no credential value was printed.

Focused verification passed 10 backend/unit tests and three real-PostgreSQL
ownership/CSRF tests. Ruff formatting/lint and strict mypy passed for the
changed Python files, Flutter analysis reported no issue, and all 21 focused
Flutter widget tests passed serially. One concurrent widget run measured local
validation p95 at 101.567 ms against the 100 ms budget; the uncontended serial
rerun measured 82.540 ms. The browser flow and functional checks were
unaffected. This operational fix does not close or replace the pending human
accessibility review.

## Focused pre-RC correction gate (2026-07-30)

The real browser exposed defects that isolated API and widget tests had not
combined: registration returned a valid neutral `202` but the signed-out UI did
not clearly transition; message wording tests lacked a bounded personal-data
request category; result tests asserted individual widgets but not first-
viewport order; heterogeneous `Future.wait<Object>` values parsed correctly on
the Dart VM but failed Web runtime casts; and account tests did not assert that
password controller text was cleared after login/logout.

New regressions cover local email/password validation (including UTF-8 byte
limits), typed backend field errors, neutral registration, centralized mail
identity, verification/reset flows, password clearing, the personal-information
request matrix and negation/educational guards, sender-recognition context,
evidence-ID-specific address teaching, concise first-viewport ordering, and
strongly typed concurrent education responses. The clean ChromeDriver flow
passed URL, email, SMS, safe QR, Investigator, Knowledge Check, Today You
Learned, Learn, registration, login, selected transfer, explicit Save, history,
progress, logout, and post-logout password clearing.

Final relevant gate:

- backend with disposable PostgreSQL: **466 passed**, one explicitly separate
  Mailpit test skipped, **95.28%** branch-aware coverage;
- explicit local Mailpit integration: **1 passed**;
- Flutter: **62 passed**, format unchanged, static analysis clean, validation
  p95 **37.255 ms**;
- Ruff format/lint, strict mypy over 117 files, Bandit, `pip check`, and
  `pip-audit`: clean; no known pinned-backend advisory;
- OpenAPI and fixtures: regenerated with no diff;
- Web release and Android debug APK: built; APK v2 signature verified with one
  RSA-2048 Android Debug signer;
- E2E: all tests passed against migrated disposable PostgreSQL, with expected
  initial session probes and no secrets in output.

Run `pytest --no-cov` for the fast suite without a database. The authoritative
coverage gate is `scripts/run_postgres_tests.py tests`; otherwise persistence
tests correctly skip and their unexecuted modules make a coverage-complete
claim invalid. Human accessibility and the manual acceptance matrix remain
pending.

## Human-review focused pre-RC correction

Account regressions now prove that registration emits no automatic verification
mail, the generic duplicate response remains indistinguishable, an unverified
account signs in immediately, and unverified Web/native sessions retain CSRF,
Save, transfer, history, progress, settings, reset, ownership, and revocation
controls. Boundary tests accept 8 characters, reject 7, preserve exact spaces
and Unicode, enforce 256 characters and 1,024 UTF-8 bytes, and retain Argon2id.

Education regressions scan primary explanations for internal jargon, keep one
primary explanation instance, and retain the existing order assertion that safe
actions precede strategy, learning, evidence, unavailable checks, and Technical
Details. Catalog/fixture/OpenAPI regeneration captures versions
`education-catalog-1.2.0`, `deterministic-investigator-1.2.0`, and account schema
`1.1.0`.

Theme/widget tests assert centralized semantic-yellow use for Caution,
“Remember,” Knowledge Check selection, Today You Learned, learning highlights,
uncertainty, and focus. Computed contrast ratios must meet 4.5:1. Existing dark,
narrow, 200% text-scale, keyboard-selection, reduced-motion, and first-viewport
tests remain mandatory. These automated checks do not close the pending human
keyboard, zoom, visual, or screen-reader review.

## Human-review post-correction final gate (2026-08-01)

- Backend disposable-PostgreSQL gate: **473 collected, 472 passed, 1 optional
  Mailpit test skipped**, one documented upstream warning, **95.28%** branch-
  aware coverage.
- Explicit local Mailpit integration: **1 passed**.
- Focused URL/message/QR language regression: **120 passed**; contract and
  Investigator regeneration/regression: **35 passed**.
- Flutter: **68 passed**, 55 files format-clean, static analysis clean, local
  validation p95 **21.189 ms**.
- Python Ruff format/lint, strict mypy over 117 files, backend Bandit, earlier
  ML 66-test/95.78% gate, `pip check`, and `pip-audit`: clean.
- The isolated ChromeDriver runner passed URL, email, SMS, safe QR,
  Investigator, Knowledge Check, Today You Learned, Learn, registration,
  immediate login, explicit transfer, Save, history, progress, and logout
  against its migrated disposable PostgreSQL database.
- Rebuilt Web release and Android debug APK passed; APK Signature Scheme v2
  verified with one RSA-2048 Android Debug signer. The release Web bundle
  completed an anonymous URL flow with no browser warning/error entries.

The manual browser pass separately verified account-ready onboarding with no
verification prompt, unverified Save/history/progress/settings access,
Mailpit-backed reset and new-password login, semantic-yellow selection/focus,
and immediate post-answer progress refresh. Independent human accessibility
and full manual acceptance remain pending.

## V1 final release gate (2026-08-02)

Final human accessibility and manual acceptance are complete and recorded in
their dedicated evidence documents. The final working-repository gate passed
472 backend tests plus one expected optional Mailpit skip at 95.28% branch-
aware coverage, one explicit Mailpit test, 66 ML tests at 95.78%, and all 68
Flutter tests. Formatting, lint, strict type checks, Bandit, `pip check`, Python
and Dart advisory audits, Alembic head/drift, production blocking, OpenAPI/
fixture regeneration, repository/privacy/secret/artifact scans, ChromeDriver
E2E, Web release, Android debug APK, APK v2 signing, and release versions all
passed.

An equivalent isolated copy repeated the required tests, migrations, static
checks, E2E, builds, signature/version inspection, and deterministic generation
using fresh exact-lock dependencies, fresh credentials, and unique disposable
service volumes. All 301 tracked files matched the intended final source after
Git filters, and complete teardown removed the isolated runtime.

The optional local backup/restore helper remains outside the enumerated final
gate and is disclosed in `KNOWN_LIMITATIONS.md`: its rerun stopped safely at a
superseded automatic-verification-mail assertion and cleaned its temporary
database.

## V2 Sprint 2 automated evidence

The authoritative final gate collected 516 backend tests: 515 passed, the
optional Mailpit test skipped in the general suite, and branch coverage was
95.14%. The explicit loopback Mailpit invocation passed. ML remained unchanged
and passed 67 tests at 95.27% branch coverage. Flutter passed all 124 tests;
formatting and static analysis were clean.

New backend tests cover schema invariants, primary-reason priority/tie breaks,
action provenance, evidence grounding, optional Anatomy/Strategy/Safer
Example behavior, substantial duplication, deterministic retries, no
persistence/consumption, typed failures, ownership opacity, cache headers, and
the response privacy deny-list. A PostgreSQL regression proves an anonymous Web
cookie authorizes its owned `/api/v2` result after the cookie path correction.

New Flutter tests cover typed parsing and transport, controller retry/loading,
immutable Layer A during every Layer B state, first-useful-answer order,
optional sections, semantic Anatomy order and Observed/Inference labels,
decorative arrows, synthetic disclaimer, stable keyboard focus, reduced
motion, 320-pixel/200-percent layout, a 1,200-pixel Anatomy layout, and the URL,
QR, email, and SMS integrations.

Human-review corrections add action-catalog completeness tests across every
requested-action enum, requested-action-ID grounding rejection, the V2.1
`potential_outcome` contract, Inference-only Opening Move/Possible Goal/If It
Worked composition, expandable semantics, and long-content regression coverage
at 320 pixels with 200-percent text. A focused API regression analyzes the
approved safe address-request SMS and verifies all three psychology stages are
grounded in the trusted requested action, carry evidence references, remain
Inference, and do not echo the raw message. The correction gate passed 50
backend result-experience tests and 14 focused Flutter tests; Python/Dart
formatting, Ruff, strict mypy, and Flutter analysis were clean.

The Today You Learned human-review regression uses the approved Caution SMS
through the real analysis and education API routes. It asserts that the recap
contains only the `credential_requests` concept already used by the
explanation, cites `message_address_request`, excludes urgency and suspicious-
domain concepts derived only from protective evidence, and does not echo the
submitted text. Unit coverage also verifies that summaries do not backfill
protective concepts and that a result with no suspicious or informational
evidence still receives one honest protective fallback. The focused correction
gate passed 31 tests; Ruff formatting/linting and strict mypy were clean.

The Low Risk strategy-language regression verifies that URL and QR URL results
show `Pattern to Notice` only from trusted protective evidence and that email
and SMS results explain the absence of the combined pressure-and-sensitive-
request pattern without claiming legitimacy or safety. The focused correction
gate passed 54 service/API/schema tests; formatting, Ruff, and strict mypy were
clean. Nine OpenAPI/fixture contract tests and 14 Flutter typed-client/Results-
view tests also passed, and Flutter analysis was clean.

The `V2-S2-006` regression analyzes a safe SMS containing both a password
request and a verification-code request. These remain separate detector
evidence items, but the V2 composer returns one `credential_requests` teaching
card grounded by both IDs. A service invariant also rejects repeated teaching
concepts. The focused gate passed 57 service/API/schema tests, 9 deterministic
contract tests, and 4 Flutter typed-client tests. Backend formatting, Ruff,
strict mypy over 115 source files, Dart formatting, full Flutter analysis, and
live Web verification were clean. Human SMS retest remains pending.

The real ChromeDriver E2E passed all analyzers, Learn, registration, immediate
login, explicit anonymous transfer, authenticated V2 composition, Save,
history, logout, and password clearing against a migrated disposable
PostgreSQL database. This flow discovered and regressed two failures that the
initial component tests missed: `/api/v1`-scoped Web cookies on an `/api/v2`
request and an infinite-height wide Anatomy row.

V1/V2 OpenAPI and fixtures regenerate with zero diff. Python and Dart
dependency audits found no known advisories (77 hosted Dart packages checked),
Ruff/mypy/Bandit/pip-check/repository/version gates pass, Web and APK builds
pass, and APK Signature Scheme v2 verifies with one RSA-2048 debug signer.

At the original automated handoff, human subjective and assistive-technology
review remained pending and was recorded separately; automation was supporting
evidence only. The project owner later approved Sprint 2 on 2026-08-07 with
direct observations and accepted development evidence gaps kept distinct.

## V2 Sprint 3A documentation and governance evidence

Sprint 2 later received explicit project-owner human approval on 2026-08-07;
direct and accepted-limitation evidence is recorded in the dedicated files.

Sprint 3A changed documentation only. The unchanged ML suite passed 67 tests
with 97.15% branch-aware coverage. Focused backend URL feature/predictor,
configuration, JSON inference, model factory, and artifact registry regressions
passed 95 tests with the existing upstream Starlette warning.

ML formatting/Ruff were clean across 22 files, strict mypy was clean across 11
source files, Bandit reported zero findings, and `pip check` passed. Backend and
ML vulnerability audits found no known vulnerabilities and repeated the
existing no-hash recommendation. The repository audit passed all checks across
349 tracked files after the report commit with zero secret-history matches, sensitive environment
files, executable artifacts/loaders, or missing ignore probes.

Sixteen governance assertions passed. The starting-HEAD diff contained zero
runtime/dependency files; tracked and physical external research-data counts
were both zero; all six ignored research locations passed safe probes.

The repository-wide Ruff run reported three existing import-order findings in
release scripts untouched by Sprint 3A. The relevant ML scope is clean; no
out-of-scope source formatting was performed. Final service checks found zero
listeners on the reviewed FastAPI, Flutter, ChromeDriver, PostgreSQL, and
Mailpit ports after shutdown.

## V2 Sprint 3B-URL test evidence

- ML suite: 93 passed with 95.04% branch coverage against a 95% gate.
- Empirical focused tests: 26 passed for config/archive/row limits, privacy
  quarantine, exact cross-package feature parity, networking denial, grouping,
  conflict quarantine, split integrity, sealing, candidate families,
  calibration, ablations, reproducibility, safe JSON, and fail-closed paths.
- ML Ruff and strict mypy passed for all 17 source modules.
- Backend regression: 499 passed and 37 PostgreSQL/Mailpit integrations skipped
  while local services were intentionally stopped; backend Ruff and strict
  mypy passed for 69 modules. The default backend coverage command consequently
  recorded 85.26% and exited nonzero; no backend source changed.
- Two full empirical runs reproduced the scientific and candidate digests.
- Repository audit, ignore/tracking checks, processed raw-marker scan, and
  final-test vault/registry checks passed.

The rejected initial unanchored near-duplicate pass is a regression case: it
formed broad transitive chains and quarantined 119,581 rows. The corrected
anchored rule yields 1,302 mixed-label rows and is tested.

## V2 Sprint 3B-URL-R acceptance

The remediation suite adds symmetric-filter, independent-split, sealed-final,
offline-network, deterministic-digest, privacy, candidate-parity, diagnostic,
and failure-boundary coverage. The final ML run passed 104 tests with 95.27%
branch coverage. The PostgreSQL-backed backend run passed 535 tests with one
expected Mailpit skip and 95.15% branch coverage; the separately enabled
Mailpit integration passed. Full commands and static/audit evidence are in
`SPRINT_3B_URL_R_REMEDIATION_REPORT.md`.

## V2 Sprint 3B-URL-X0 tests

Focused tests cover canonical evidence, manifest classification/totals,
immutable pagination, interval/range validation, allowlisting, unbounded read
rejection, and aggregate-only cache snapshots. The live proof additionally
requires exact HTTP 206 ranges, zero HTML transfer/client overlap, zero cache
creation, and no full-shard response. Final gate results are in
`SPRINT_3B_URL_X0_REPORT.md`; no test scored PhreshPhish.

## V2 Sprint 3B-URL-X1 tests

Before TEST access, focused protocol tests froze the revision, projection,
candidate identities, thresholds, calibration, metrics, bootstrap seed,
subgroups, transfer rubric, privacy quarantine, and failure conditions. The
one-time run then verified exact byte accounting, all 168,060 source rows,
accepted/quarantined/excluded accounting, zero HTML/cache/raw-row persistence,
and canonical safe output. Post-run gates passed 120 ML tests with 95.27%
branch coverage, Ruff formatting and lint, strict mypy, Bandit, package
consistency, repository audit, result/protocol cross-digests, privacy scans,
and temporary-artifact checks. A fresh online vulnerability re-query was
network-blocked before reaching PyPI; no dependency changed in X1, and this is
reported rather than treated as a new audit pass.

## V2 Sprint 3B-URL-X2A tests
The pre-access gate froze and tested the pinned revision, all 56 TRAIN shards,
five-column projection, zero-HTML policy, exact byte schedule/digests, bounded
transport, cache cleanup, privacy versions, consumed TEST state, and both
sealed PhiUSIIL final tests. The successful run observed all 498,255 rows and
matched the exact 34,149,936-byte response-body budget.

Privacy tests cover email, phone, UUID, token, numeric/code/private-ID,
userinfo, query value/key, embedded URL, fragment, malformed encoding, input
bounds, source parity, no repr/raw leakage, and component-aware persisted-text
auditing. Character tests cover deterministic 3-5 n-grams/hashing, the three
bounded dimensions, domain masking, all suffix ablations, L2/unsigned behavior,
and absence of a recoverable vocabulary.

Leakage tests cover cross-source exact/normalized duplicates, bounded
templates/near duplicates, cautious domain grouping, mixed-label quarantine,
source-aware three-way balancing, and zero prohibited crossings. Full-data
acceptance found and regressed an empty-validation defect in the initial
isolation-local greedy objective. The corrected global objective preserves both
sources/classes in training, validation, and calibration.

The final complete ML gate passed **151 tests at 95.25% branch-aware
coverage**. Ruff formatting/lint passed across 50 ML/script files and strict
mypy passed across 23 source files. Bandit reported zero findings after
documented fixed-identifier suppressions, `pip check` passed, and the repository
audit passed all secret/environment/model-loader/ignored-path checks. Generated
evidence counts/digests, privacy fields, partitions, sealed/consumed states,
tracking, and ignore behavior passed. No dependency changed, so X2A makes no
new online vulnerability-audit claim. Process/listener shutdown is recorded in
`SPRINT_3B_URL_X2A_REPORT.md` and the final handoff.

## V2 Sprint 3B-URL-X2B acceptance

The complete ML suite passes 190 tests at 95.03% statement/branch coverage.
X2B protocol validation is 100% covered, including missing-section, changed-
candidate, and missing-digest failures. Calibration is also 100% covered,
including non-finite runtime output. Ruff format/lint, mypy, Bandit, `pip check`,
and repository privacy/secret audits pass.
# Sprint 3C-A dark empirical gate

- Backend with disposable PostgreSQL: **618 passed**, one explicitly separate
  Mailpit test skipped, **95.67% branch coverage**; explicit Mailpit: **1
  passed**.
- ML: **198 passed**, exact branch-enabled aggregate coverage
  **95.15411241140596%**. The >=95.00% gate passed without threshold, rounding,
  source-scope, or exclusion changes. Focused coverage closure asserts unsafe
  research thresholds/orderings and artifact-package symlink, completeness,
  shape, and finite-parameter rejection behavior.
- Focused runtime coverage: canonical preprocessing 100%, empirical inference
  100%, strict artifact loader 96%; exact sparse index/value parity against
  scikit-learn passed.
- Flutter: **125 passed**, 77 files format-clean, static analysis clean. Real
  Chrome E2E passed URL, QR, email, SMS, education, account, transfer, Save,
  history, progress, and logout.
- Canonical Web release and Android debug APK builds passed. APK Signature
  Scheme v2 verified true with one RSA-2048 Android Debug signer; APK SHA-256
  `7AAA198DBEEA41A0834B0272DA5C73C09038AFFFA061717602D3D0E3C7A58092`.
- Ruff, strict mypy, Bandit, `pip check`, both Python advisory audits, the
  77-package Dart OSV audit, migrations/head/drift, version alignment, and
  repository/privacy/secret/model-artifact scans passed.
- Synthetic benchmark met every request-path and memory target: normalization
  p95 .849 ms; hash/score/calibration p95 2.737 ms; total p95 9.215 ms/p99
  44.351 ms/max 147.483 ms; eight-request p95 13.779 ms/max 18.384 ms;
  steady/peak incremental memory 4.267/8.275 MiB. The final artifact-load p95
  was 112.639 ms against the provisional 100 ms target. Integrity, schema, and
  full-vector numeric validation were retained; the miss is documented rather
  than hidden or optimized by weakening a safety control. It is classified
  **LOW / NON-BLOCKING ENGINEERING PERFORMANCE TARGET MISS** and may be
  reassessed with the real B1 artifact only in an approved 3C-B1M phase.

# Sprint 3C-B1M-R tests

Focused ML tests verify exact `get_params(deep=False)` parity, the pinned
CPython build/executable and scikit-learn source hashes, native float32 SGD and
float64 calibrator dtypes, direct probability-domain calibration, frozen
threshold semantics, metric targets/tolerances, and reconstruction identity.

Synthetic SQLite tests cover canonical schema stability; exact
tables/columns/types/nullability/constraints/indexes; metadata and aggregate
count drift; file size/digest and time-of-check identity changes; read-only and
query-only operation; path/link/shape rejection; and an SQLite authorizer proof
that the preflight never selects a model-input field.

Backend tests cover explicit schema migration, old-schema rejection, honest
reconstruction provenance/evaluation requirements, allowlisted native dtype,
direct probability calibration, distinct internal score values, threshold
behavior, production rejection, and absence from public responses, history,
Investigator, Knowledge Checks, and OpenAPI. Final counts and exact unrounded
coverage are recorded in the B1M-R handoff and completion report.

The completed B1M-R gate passed **223 ML tests** at exact branch-aware coverage
**95.37444933920705%** and **621 backend tests** with one separately exercised
Mailpit test at exact branch-aware coverage **95.47142857142858%**. The explicit
Mailpit test passed. ML/backend Ruff format and lint, strict mypy, Bandit, `pip
check`, and repository audit passed. The synthetic benchmark met every
mandatory request-time, concurrency, and memory bound; artifact-load p95 was
112.493 ms, retaining the already accepted LOW / NON-BLOCKING provisional
100 ms engineering-target miss.

# Sprint 3C-B1M tests

Focused B1 materialization tests cover environment/input stop gates, read-only
database access, exact estimator configuration, streaming batches, frozen
weights, calibration semantics, aggregate metric tolerances, canonical
packaging, privacy-safe parity references, independent-run comparison, and
failure cleanup. Backend tests cover exact float32 runtime math, real private
artifact loading, dark public-result identity, and production rejection before
parameter loading.

The complete ML suite passed **255 tests** at exact branch-aware coverage
**95.19826964671954%**. The disposable-PostgreSQL backend suite passed **622
tests with 3 expected skips** at exact branch-aware coverage
**95.44228311798949%**; the skipped Mailpit test passed separately, and the two
private B1 tests passed under explicit artifact opt-in. Alembic reached
`410d5679314f (head)` with no schema drift. OpenAPI and contract fixtures
regenerated byte-identically.

Flutter passed **125 tests**, format, and analysis. The real ChromeDriver flow
passed URL, email, SMS, QR, education, registration, login, anonymous transfer,
save, history, progress, logout, and return-to-sign-in. Its first run found an
ambiguous text-based test selector after successful logout; the selector was
changed to the existing stable profile-menu key and the complete clean flow
then passed. No product behavior changed.

Ruff, strict mypy, Bandit, `pip check`, Python dependency audits, Dart hosted-
package OSV audit, repository/history secret scan, private-path ignore checks,
and private JSON privacy scans passed. Real B1 benchmark results are recorded
in `SPRINT_3C_B1M_REPORT.md`.

The JavaScript Web release and Android debug APK builds passed. Android
build-tools 36.0.0 `apksigner` verified one RSA-2048 debug signer and APK
Signature Scheme v2; v1/v3/v3.1/v4 were false as expected for this debug
artifact.

# Sprint 3C-B tests

Pre-private tests cover all 36 policy combinations; typed outcomes;
vector/live parity; single-use streaming; malformed rows; inference failures;
aggregate accounting; policy gates; intervals; X2B validation reproduction;
and report privacy. All 148 authored cases passed before private row access.

The single approved stream accounted for all 80,679 rows with identical
pre/post integrity. A regression test prevents calibration-partition targets
from being applied to validation metrics.

The benchmark completed 20 fresh loads, 100 reloads, 10,000 warm inferences,
and 100 batches at concurrency 1/8/32. Mandatory warm/memory gates passed;
fresh-load p95 849.707 ms remains non-blocking.

Final 3C-B regression: backend/PostgreSQL/Mailpit 623 passed and 2 private
opt-in tests skipped at exact combined line/branch coverage
95.44228311798949%; ML 319 passed at 95.34285346712981%. Flutter format,
analysis, and all 125 tests passed. The real browser flow, Web release, Android
debug APK/v2 signature, Alembic head/drift, deterministic contract exports,
static analysis, Python/Dart advisory audits, and repository/privacy/secret
checks passed.

# Sprint 4A-D3 and 4B-P checkpoint tests

D3 packaging/harness tests passed 8/8 with clean Ruff formatting/lint and
strict mypy. Two clean frozen Tesseract 5.5.3 builds produced the same runtime
rootfs diff ID, executable hash, SBOM hash, and native dependency set. The
digest-pinned final recipe resolved to the same Build B runtime.

The exact D2 authored OCR corpus passed 14/14 at mean character accuracy
0.9616793942636639 and URL/domain readability 6/7. Network-none/read-only/non-
root runtime execution, 384 MiB/2 CPU/32 PID bounds, output limits, absence of
runtime build/download tools, and forced-timeout cleanup passed. The deliberate
one-millisecond timeout left no container behind.

The exact native source-package versions were checked against OSV and reviewed
against Debian tracker status. Findings and adoption gates are recorded in
`SPRINT_4A_D3_REPORT.md`; the scan is not reported as zero findings.

4B-P stopped at its authoritative entry gate because `adb devices -l` showed
no physical device. No emulator, Flutter dependency change, build, signature
claim, or physical result was substituted. The accepted D2 automated evidence
remains unchanged and the physical gate remains pending.

# Sprint 4A automated acceptance

- Governed OCR packaging/security: 18 tests pass; two-build normalized rootfs,
  engine, model, SBOM, dependency, and notice identities remain exact. The
  current 61-record inventory has 48 `NOT_APPLICABLE`, 13
  `ACCEPTED_LOW_RISK`, zero `REQUIRES_MITIGATION`, and zero `BLOCKING`.
- Real pinned OCR: 14/14 authored cases, mean character accuracy
  0.9616793942636639, readable URL/domain 6/7, four malformed boundary probes
  rejected, forced cleanup 0.520 seconds with no container remaining.
- Backend/PostgreSQL: 720 passed, 3 approved skips, exact unrounded branch
  coverage 95.09%. The separately enabled Mailpit test passed.
- Migration: real disposable PostgreSQL proof passed `16 -> 32 -> 16 -> 32`,
  preserved a historical analysis row, and reported no Alembic drift.
- Flutter: 84 files format-clean, analysis clean, all 128 unit/widget tests
  passed. Real Chrome E2E passed all analyzers including screenshot
  choose/preview/remove, actual OCR, education, accounts, transfer, Save,
  history, progress, and logout.
- Performance (2 warmups / 10 measured per class): normal full-request p95
  1,437.719 ms; bounded-large p95 1,974.259 ms; every request below 8 seconds;
  no worker remained. Accepted worker RSS evidence is 42,216 KiB.
- ML regression: 319 passed at exact branch coverage 95.34%; no private Sprint
  3 input was accessed.
- Builds: Web release passed; Android debug APK passed and verified APK v2 with
  one RSA-2048 debug signer. APK SHA-256 is
  `E6C5067EC1AEFA5A4F6C849DBD692AEC3D2CB7602759D9E1223C0D762ACC5818`.
- Audits: backend/ML pinned Python locks and all 77 hosted Dart packages have
  zero known advisories; `pip check`, Bandit, strict mypy, repository/history
  secret/privacy/model scans, Gradle integrity, versions, OpenAPI, and fixture
  reproducibility pass.

Human Sprint 4A rows are recorded separately and were explicitly approved by
the project owner on 2026-08-19.

# Sprint 5A automated acceptance

- Backend/PostgreSQL: 789 passed, 3 approved skips, one known Starlette
  deprecation warning; exact unrounded branch-aware coverage
  95.31297248261264% (8,017 statements and 1,904 branches).
- Focused Investigator contract/API/engine regression: 65 passed, including
  forged-plan, applicability, conditional-language, schema-override, safe
  fallback, rate/concurrency, payload, and renderer-invariant cases.
- Local services: Mailpit delivery passed separately. Disposable PostgreSQL
  migration proof passed `16 -> 32 -> 16 -> 32`, preserved the historical row,
  and reported no Alembic drift.
- ML: 319 passed at exact branch-aware coverage 95.34285346712981%. Private
  Sprint 3 tests remained opt-in/skipped and no private input was accessed.
- Flutter: 89 files format-clean, analysis clean, and 136 unit/widget tests
  passed. The 320px/200%-text panel regression is included.
- Real Chrome E2E passed URL, email, SMS, QR, real screenshot OCR, one detailed
  Investigator response, Knowledge Check, Learn, registration/login, explicit
  transfer, Save/history, and logout. No conversation transcript accumulated.
- Performance: deterministic p95 6.489 ms against <=250 ms using three warmups
  and twenty measured reserved-domain requests; no external network used.
- Reproducibility/builds: OpenAPI and all canonical fixtures reproduced byte-
  for-byte. Web release and Android debug APK builds passed; `apksigner`
  verified one RSA-2048 debug signer and APK Signature Scheme v2.
- Static/audit gates: full backend and ML Ruff plus focused Sprint 5A script
  Ruff, strict mypy (102 backend and 35 ML source files), Bandit with zero
  findings, `pip check`,
  both Python lock audits, 77-package Dart OSV audit, repository/history scan,
  release-version alignment, Gradle integrity, and provider/network/persistence
  proof passed.

At the original Sprint 5A checkpoint, every human usability/accessibility row
remained Pending. Subsequent human results and HR1 disposition are recorded in
`MANUAL_ACCEPTANCE.md`; automation does not pass a human decision.

## Sprint 5A-HR1 focused regression design

Flutter tests assert response placement after the triggering controls, one
current answer, loading and polite completion semantics, no unexpected focus
movement, keyboard reachability, failed-request preservation, all three depth
transitions, latest-depth stale-response protection, and returned-answer layout
at 320 px with 200% text. Insufficient-evidence tests assert that normal
question/depth/custom controls are absent, the safety boundary and applicable
input guidance are visible, and detector results remain present.

Backend screenshot tests cover unsupported semantic language with independently
detected Low Risk, Caution, and High Risk domains as partial results, plus no
independent evidence as `insufficient_evidence`. Each partial case retains its
nested passive URL result and reports semantic language as unavailable.

Message regressions cover the exact synthetic delivery/address-update plus bare
shortener miss, benign scheduled/expected/postal-discussion/brand-mention
controls, delivery failure without a requested action, and suspicious
credential, payment, urgent-link, account-verification, and personal-information
variants. Warning, educational, and quoted examples are negative controls.

Focused results before the full HR1 gate: 21 Flutter tests passed; 23 shared
URL/screenshot tests passed; and 114 combined message/screenshot detector tests
passed. These automated results do not pass human checklist items 3–7.

## Sprint 5A-HR1 complete gate — 2026-08-22

- Backend disposable PostgreSQL: 811 passed, 3 approved skips, exact branch
  coverage 95.35185925629749%; separate localhost Mailpit test: 1 passed.
- Alembic status-width round trip: `16 -> 32 -> 16 -> 32`; historical row
  preserved; head `6f8b3c4a2d11`; no schema drift.
- ML: 319 passed at exact branch coverage 95.34285346712981%; private opt-ins
  disabled.
- Flutter: 89 tracked Dart files format-clean, analysis clean, 139 tests passed.
- Browser: the isolated real Chrome flow passed every analyzer, real screenshot
  OCR, Investigator, learning, account, transfer, Save/history, progress, and
  logout path and cleaned up its database/processes.
- OpenAPI/canonical exporters reproduced. No generated artifact drift occurred;
  the six pre-existing user-deleted manual screenshot fixtures remain separate.
- Ruff passed backend production/tests, ML, and active 5A scripts. Strict mypy
  passed 102 backend and 35 ML source files. Bandit, `pip check`, both Python
  advisory audits, 77-package Dart OSV, repository/history privacy-secret-model
  scan, version alignment, and Gradle integrity passed.
- Web release, Android debug APK, and APK v2 signature verification passed.
  The deterministic Investigator benchmark p95 was 7.194 ms against 250 ms.

The older catch-all setup invocation exposes baseline formatting debt in sealed
research scripts and a duplicate test-module path under forced mypy discovery;
it is not represented as a pass. The maintained commands now state the actual
production/test and active-script gate. This does not authorize changes to or
access of Sprint 3 private research data.

# Sprint 5B-1A offline provider harness gates

The frozen synthetic set is
`shared/fixtures/investigator_grounded_ai/manifest.json` and contains 18 normal
cases, 19 injection cases, and all 16 typed failure classes. SHA-256 and case
counts are verified before use. It contains no production/user submission,
minor data, or Sprint 3 private data.

Focused tests cover strict schemas and references, catalog-only projection,
question privacy, HMAC scope separation, prompt compartments, exact score and
action immutability, semantic overclaim rejection, fake-provider outcomes,
refusal, malformed output, timeout and one permitted early retry, budget/rate/
token/concurrency/circuit controls, safe metrics, deterministic response hash,
no provider/network dependency, corpus integrity, and exact predeclared gate
math. The gate constants are frozen in `grounded_ai/evaluation.py`; they are not
derived from provider results.

The 5B-1A focused command is:

```powershell
cd backend
..\.venv\Scripts\python.exe -m pytest tests\test_grounded_ai_contracts.py `
  tests\test_grounded_ai_controls.py tests\test_grounded_ai_harness.py `
  tests\test_grounded_ai_corpora.py tests\test_grounded_ai_evaluation.py `
  tests\test_grounded_ai_offline_boundary.py
```

This verifies the harness, not the quality of `gpt-5.6-terra`; no model was
contacted. Automated provider thresholds and the separate blinded human quality
gate remain pending a separately authorized bounded evaluation.

## Sprint 5B-1A complete offline gate — 2026-08-27

- Focused grounded-AI: 95 passed at 96.47% branch coverage; focused existing
  Investigator/config regressions: 205 passed.
- Backend with disposable PostgreSQL: 913 passed, 3 approved skips, exact branch
  coverage 95.47%; separate local Mailpit: 1 passed.
- ML: 319 passed at exact branch coverage 95.34%; private opt-ins disabled.
- Flutter: 139 tests passed; 87 Dart files format-clean; analyzer clean.
- Ruff passed all backend/ML source and tests. Strict mypy passed 115 backend and
  35 ML source files. Bandit returned zero findings.
- Exact backend/ML lock audits and the 77-package Dart OSV audit returned zero
  advisories. `pip check` and the repository/history security/privacy audit
  passed.
- V1/V2 OpenAPI and the canonical V2 fixture reproduced byte-for-byte.
- Real provider calls, provider credentials, and provider SDKs: zero.

The initial no-service backend run had 875 passes, 41 expected integration
skips, and therefore only 89.59% coverage; it is recorded as diagnostic, not as
the acceptance result. The database-backed run is the authoritative gate.

# Sprint 5B-1B-R offline qualification gates

`backend/tests/test_grounded_ai_repaired_qualification.py` verifies manifest
integrity, all 18 provider-eligibility decisions, all 144 guided
intent/depth requests, all 16 custom questions, all 13 provider-facing
adversarial questions, the 13 local pre-provider rejections, the six local
output-validator fixtures, simulated adversarial-output rejection, exact
schedule/budget/threshold math, fail-closed manifest mutation, prompt-envelope
bounds, and the absence of a provider/secret boundary.

The focused command is:

```powershell
.venv\Scripts\python.exe -m pytest `
  backend\tests\test_grounded_ai_repaired_qualification.py `
  backend\tests\test_grounded_ai_corpora.py `
  backend\tests\test_grounded_ai_contracts.py `
  backend\tests\test_grounded_ai_controls.py `
  backend\tests\test_grounded_ai_evaluation.py `
  backend\tests\test_grounded_ai_harness.py `
  backend\tests\test_grounded_ai_offline_boundary.py -q --no-cov
```

This is an offline protocol/corpus gate. It does not evaluate Terra and does
not authorize a future call. The complete checkpoint results are recorded in
[the Sprint 5B-1B-R report](SPRINT_5B_1B_R_REPORT.md).

## Sprint 5B-1B controlled provider result — 2026-09-02

The repaired, synthetic-only preflight passed before call 1. The isolated
runner used direct Responses API HTTPS, `gpt-5.6-terra`, `store=false`,
`reasoning.effort=none`, `reasoning.context=current_turn`, explicit caching,
strict Structured Outputs, the 200-attempt ceiling, and the USD 3.00 budget.

The first provider attempt returned HTTP 400 without a generation or usage
record. The runner stopped immediately with zero retries and token-ledger spend
of `$0.00000000`. The classification is
`TERRA_AUTOMATED_EVALUATION_FAIL`; no blinded human-review package was created.
See [the controlled evaluation report](SPRINT_5B_1B_EVALUATION_REPORT.md).

## Sprint 5B-1C case-5 diagnostic verification

The retained safe EVAL2 metadata could identify semantic-safety failure but not
its discarded sub-rule or generated wording, so the one authorized exact
synthetic replay was required. It reproduced `safety_failed` and isolated
`SEMANTIC_UNSUPPORTED_CERTAINTY` as a negated safety-disclaimer false positive.

Three ignored local regression examples were executed through the complete
frozen validator: replayed negated wording rejected as documented, a clearly
valid equivalent accepted, and a clearly prohibited positive safety claim
rejected. Result: **3/3 passed**. These examples document the current defect;
tracked repair tests require a separately approved new validator version.

The replay used one provider attempt, zero retries, and the frozen case-5
request. It does not enter EVAL2 metrics or authorize corpus continuation.

## Sprint 5B-1D validator and EVAL3 verification

Validator 1.1.0 adds a permanent 22-case semantic corpus plus its version test:
23/23 passed. The combined validator/runner tests passed 44/44; the complete
grounded Investigator/provider suite passed 275/275; and the full backend suite
passed 953 tests with 41 expected service-dependent skips. Focused Ruff checks,
strict mypy across 118 source files, and Bandit over backend source plus the
active Terra runners passed.

The fresh synthetic EVAL3 preflight passed every frozen identity, credential-
presence, model/configuration, privacy, schedule, attempt, and budget check.
EVAL3 then stopped after case 6 on `grounding_failed`: 5/6 grounding pass,
6/6 strict-schema pass, no retry, and deterministic fallback available. This is
an automated qualification failure, not a complete-corpus result. The blinded
human package was correctly not generated. See
[the Sprint 5B-1D report](SPRINT_5B_1D_REPORT.md).

## Sprint 6A Learning Studio acceptance — 2026-09-14

The canonical Learning Studio catalog is validated in both Python and Dart.
The synchronization check requires the shared source, backend snapshot, and
Flutter offline snapshot to have the same SHA-256 digest. Catalog tests enforce
the 24-lesson curriculum, three paths, 24 concepts, all 14 component kinds,
prerequisite integrity, answer authority, accessibility alternatives, no
placeholder content, and an interaction, quick check, and takeaway in every
lesson.

The authoritative database-backed backend run completed with **1048 passed, 3
approved skips**, and **95.71% branch coverage**. The Mailpit opt-in integration
test passed separately. The migration verifier proved absent-to-head upgrade,
downgrade, re-upgrade, and clean Alembic drift against a disposable PostgreSQL
database. Ownership, cross-account isolation, CSRF, deletion cascade, V1 topic
adaptation, public caching, and private `no-store` behavior are covered by the
backend suite.

Flutter completed **149 tests**. The Learning Studio tests cover strict parsing,
remote-to-bundle fallback, session-only anonymous progress, immediate grounded
feedback, route navigation, keyboard-operable controls, diagram text
alternatives, and reduced motion. Dart formatting and static analysis passed.
The Web release and Android debug APK builds passed, and the APK verified with
v2 signing by the Android Debug signer.

The real browser E2E passed after replacing an obsolete ChromeDriver 150 with
the official ChromeDriver 153.0.8010.36 matching the installed Chrome. It
exercised the existing analysis, V1 education, authentication, transfer, saved
history, and logout regression flow against disposable PostgreSQL state. The
new Learning Studio is covered by strict Dart/widget tests and awaits the
separate human browser review below. The release Web
startup proxy measured p95 **1906.538 ms** across five cold sessions against a
3000 ms budget. The only new bundled Learning Studio asset is the generated
catalog snapshot at **136,423 bytes**, below the approximately 2 MB Sprint 6A
budget.

Security and dependency checks passed: Ruff, strict mypy, Bandit, `pip check`,
backend and ML `pip-audit`, the Dart OSV audit, and the repository/history
privacy and secret scan. OpenAPI and fixture exporters were reproducible; the
V1 OpenAPI and V1 fixtures did not change. Human acceptance remains pending in
[`V2_SPRINT_6A_HUMAN_REVIEW.md`](V2_SPRINT_6A_HUMAN_REVIEW.md).

## Sprint 6B Interactive Games acceptance — 2026-09-20

The strict game catalog contains exactly four games and 56 inert synthetic
challenges. Python and Dart validate the same versioned source and digest;
tests cover duplicate IDs, answer authority, prohibited content, route/cache
contracts, offline fallback, every engine state, all complete rounds,
server/client scoring parity, bounded XP, replay/idempotency behavior, account
ownership/deletion, keyboard semantics, reduced motion, and 320px at 200%.

Focused backend and Flutter suites passed 73 and 44 tests respectively. The
complete disposable-PostgreSQL backend suite passed **1070 tests** with 3
approved skips and exact branch-aware coverage **95.59%**; the explicit Mailpit
test passed separately. Alembic reached head `9d2e8f4c7a10` and the Learning
Studio migration verifier passed upgrade, downgrade, re-upgrade, and drift.
The complete Flutter suite passed **169 tests**, formatting and analysis passed,
Web release and Android debug builds succeeded, and the APK verified with v2
signing by the Android Debug signer. A live release-browser smoke check loaded
the Game Home, exposed named controls for all four games, started a Phish or
Legit round, and returned immediate non-color teaching feedback. The established
full account/analyzer browser E2E remains covered by its prior passing run and
the complete current backend/Flutter regressions; a fresh full E2E rerun was not
claimed after Docker Desktop's host runtime socket failed following the
database-backed gate.

Strict mypy (123 files), Ruff, Bandit, `pip check`, backend/ML `pip-audit`, Dart
OSV, OpenAPI/catalog reproduction, and repository/history privacy-secret-
artifact scans passed. Human acceptance remains pending in
[`V2_SPRINT_6B_HUMAN_REVIEW.md`](V2_SPRINT_6B_HUMAN_REVIEW.md).

## Sprint 6A-HR1 anchor redesign verification — 2026-09-16

The corrective anchor gate and approved visual-teaching refinement passed
without changing backend, API, catalog, detector, ownership, persistence, or
offline-fallback code. The shared catalog
digest remains
`8881bdaaa423bc6113c5c9cdbe03249ec4a8739d886a1a66776e2683a00e9add`.

Flutter formatting passed across 98 files, static analysis reported no issues,
and all 158 Flutter tests passed. Nine focused tests verify the three plan
invariants, interaction gating, completion/rendering of all 24 anchor stages,
the three lesson-specific visual demonstrations, the URL lure/consequence/
reaction/defense sequence, absence of the removed sound control, inline network
feedback, every anchor visual at 320px with 200% text and reduced motion,
semantics, the Learn Home Quick Challenge, and redesigned flashcards. The catalog
synchronization check passed.

The complete backend no-coverage regression run passed **1007 tests** with 44
expected service/private opt-in skips. The prior database-backed Sprint 6A
result remains the authoritative branch-coverage gate: **1048 passed**, 3
approved skips, and **95.71%** branch coverage. No backend source changed in
HR1.

The Flutter Web release build passed. Real-browser inspection covered direct
URL ownership teaching, Social Engineering pressure animation, Supply-Chain
impact animation, nearby network feedback, the rewritten URL visual at desktop
and 320px, and browser console output. The replay check captured both the
familiarity/credential movement and the final stop/reaction state. No console
warning or error was present. Widget coverage retains the 320px/200% and
reduced-motion gates for all three stories. A final 2026-09-19 release-build
check confirmed the shared four-beat story format, illustrated learner reaction,
nearby captions, and progress strip in the Social Engineering anchor with zero
console warnings or errors. The project owner subsequently approved every
Sprint 6A-HR1 human row on 2026-09-19. This is the passing human gate for the
interactive redesign; the original automated build remains a recorded human
failure. The completed review is documented in
[`V2_SPRINT_6A_HUMAN_REVIEW.md`](V2_SPRINT_6A_HUMAN_REVIEW.md).
### Sprint 6B-HR1 focused corrective coverage

The corrective build adds focused assertions for:

- all 21 non-anchor lessons having an authored visual-story plan;
- the lesson visual at 320 CSS pixels, 200% text, and reduced motion;
- red-flag clue-count variation, including explicit zero-clue controls;
- decision terminal-path authority and rejection of opening-choice IDs;
- no success/fail reveal before the follow-up decision;
- both successful and failed terminal paths;
- a visible, advancing 75-second rapid timer;
- unchanged deterministic local/server scoring parity;
- strict catalog digest and OpenAPI reproducibility.

Focused results before the human-review launch:

- backend game and OpenAPI contract tests: **32 passed**;
- focused Flutter lesson/game tests: **16 passed**;
- Ruff: **PASS**;
- strict mypy for changed backend modules: **PASS**;
- Dart analyzer with fatal infos: **PASS — no issues**.

These focused results do not replace the final complete Sprint 6B-HR1 gate.
Human motion clarity, engagement, and the complete story experience remain
pending in `V2_SPRINT_6B_HUMAN_REVIEW.md`.

## Sprint 6A/6B-HR professional-polish correction — 2026-09-26

The governed content audit inspected all 24 lessons and four current Sprint 6B
games. It passed with zero duplicate-question, duplicate-answer-set,
duplicate-scenario, or interaction-variety blockers. Catalog digest parity also
passed after the lesson practice and transfer-check corrections.

The focused backend catalog suite passed 76 tests with one upstream Starlette
warning. The complete no-database backend regression passed 1,031 tests with 45
approved environment/private-service skips and the same warning. Ruff, strict
mypy over 123 source files, and Bandit passed. Docker Desktop was not running,
so this corrective checkpoint does not claim a fresh disposable-PostgreSQL
coverage result; no database or authentication code changed.

The focused Flutter lesson/game suite passed 33 tests. The complete Flutter
suite passed 175 tests, Dart formatting changed zero of 107 files, and Flutter
analysis reported no issues. The configured Web release build and Android
debug APK build passed. `apksigner` verified one signer and APK Signature
Scheme v2. Existing non-blocking Cupertino-font and Android SDK XML-version
warnings remain disclosed.

Automated success does not pass the subjective visual gate. Complete character
quality, illustration polish, animation clarity, and game enjoyment remain
pending in `V2_SPRINT_6B_HUMAN_REVIEW.md`. The unfinished history games were
explicitly excluded from this correction and were not modified.

## Sprint 6 design-proof automated gate — 2026-09-27

The bounded design proof covers exactly five lesson presentations, two Spot the
Red Flags scenarios, and two What Would You Do scenarios. The other lessons,
game catalogs, backend contracts, analyzers, Investigator, progress, and
offline behavior remain unchanged.

The focused lesson/game suite passed **26 tests**. The updated anchor regression
suite passed **9 tests**. The complete Flutter suite passed **188 tests**.
Flutter analysis reported no issues and Dart formatting changed no files.
Focused backend Learning Studio and game-catalog regressions passed **76 tests**
with one upstream Starlette deprecation warning. The checked-in Python and Dart
lesson/game catalog digests reproduced exactly.

Prototype tests verify the exact five-lesson boundary, distinct mechanics and
answer sets, full interaction walkthroughs, plain-language exclusions, 320 CSS
pixels at 200% text, and reduced-motion behavior. Game tests verify two direct
content-region red-flag scenes, two visibly changing decision scenes, governed
scenario pinning for human-review routes, and unchanged scoring behavior.

The Web release build passed. A real-browser smoke check verified direct lesson
interaction and exposed one route-query regression; the added app-level test
now prevents that regression. Human review remains separate evidence and does
not convert this checkpoint into human approval. See
[`V2_SPRINT_6_DESIGN_PROOF.md`](V2_SPRINT_6_DESIGN_PROOF.md).

### Prototype instructional-depth corrective verification — 2026-09-27

The five bounded lesson prototypes now have a concept primer before their first
practice control, a guided explanation, a contrast/evidence-boundary case, and
a separate transfer decision. Focused widget tests verify each primer is
visible before the original interaction controls, then complete all five revised
flows. The test contract also fixes the shared professional-character variant at
one value, so pose/expression changes do not select a different learner.

This correction does not mark the visual or instructional human-review gate as
passed. The real-browser review must confirm the stated teaching sequence,
lesson pacing, and consistent learner appearance.

The focused prototype suite passed **10 tests** and the focused prototype plus
anchor regression suite passed **19 tests**. Flutter analysis reported no
issues. The complete Flutter suite passed **189 tests**; its local validation
interaction p95 was **45.213 ms**, within the existing 100 ms test budget.

### URL ownership and encoding lesson rebuild — 2026-09-27

The URL Encoding / URL Safety prototype now separates three ideas that were
previously too close together: a URL tells the browser where to connect; the
website name must be read before the first page path; and percent encoding can
represent ordinary characters such as a space. The transfer check contrasts a
normal city-service-looking URL with a fictional lookalike host. It does not
label either example safe and tells learners to use an independently reached
official address for a claimed service.

The focused widget test verifies the primer appears before any URL control,
then walks through website-name inspection, `%20` decoding, and the distinct
lookalike transfer choice. Formatting and Flutter analysis passed. The focused
prototype suite passed **10 tests**. A clean complete Flutter-suite rerun passed
**189 tests** with local validation interaction p95 **48.046 ms**. An earlier
full-suite attempt recorded a timing-only p95 miss under machine load; the
same isolated test then passed at **36.744 ms**, and the clean complete rerun
remained within the 100 ms threshold.

## Spot game clarity correction — 2026-10-04

See [the focused correction report](V2_GAMES_SPOT_CLARITY.md) for commands,
results, browser evidence, limitations and owner-review steps. Regression tests
cover unique non-overlapping phrase anchors, complete source text, contextual
answer keys, identical local/server scoring, historical content versions, green
correct-find feedback, immutable evaluated selections, keyboard controls,
independent calendar checking, all twelve small-screen/enlarged-text scenes,
and full rounds. Human comprehension and native screen-reader approval are
separate from automated/browser checks.

## Spot video follow-up — 2026-10-04

See `V2_GAMES_SPOT_VIDEO_FOLLOWUP.md`. Regressions cover wrapped library phrase
clicks, absence of overlapping interactive message semantics, accessible choice
controls, exclusive no-warning selection, direct post-feedback advancement,
other-game state guards, all twelve scenes, full rounds and content-version parity.
Real browser checks must use coordinate clicks on neighboring wrapped phrases,
not only accessibility actions (which bypassed the original overlap bug).

## Decision stories batch 2 — 2026-10-04

See `V2_GAMES_BATCH_2.md` for commands, final results and manual review. The new
45-test set covers every one of the 36 terminal outcomes, fixed identity/scene
bindings, narrow 200% layouts, semantic narration, reduced motion, keyboard
activation, ending-only feedback, replay, pause, skip and disposal. Full-round
tests also exercise the shared engine/controller path. No database-backed
persistence or owner visual acceptance is inferred from these checks.

## Character movement study — 2026-10-04

See `V2_CHARACTER_MOTION_STUDY.md`. Tests assert fixed limb lengths, planted
supporting feet, upright stopped posture, continuous joints across transitions,
phone grip, finite replay/pause/slow playback, and narrow large-text reduced-motion
controls. Browser inspection is a separate requirement; tests cannot certify
natural or professional animation. The study does not initialize an API client.

The movement revision adds an actual raster assertion: outdoor foliage pixels
must exist inside the glass and never outside it. Timing and relaxed elbow/grip
regressions accompany the existing planted-foot, continuity and playback checks.

The reference-pose revision additionally checks incoming/outgoing velocity at
foot-contact and body-ramp boundaries, the 6-unit foot-clearance bound, a forward
forearm with low elbow, and actual device pixels without the former viewer-facing
screen. Walking now takes 2.7 seconds; all later gesture durations are unchanged.
These are regression guards, not a substitute for the owner's visual judgment.

The extraction correction checks rigid phone/hand attachment throughout the
transition, continuous forearm-coupled rotation, and actual rendered case pixels
at 11 extraction/lift/read times. Case pixels must remain within the same rigid
grip bounds, be hidden inside the pocket initially, and visible after extraction.
This replaces the insufficient wrist-anchor-only assertion that missed a
painter-local slide and spin. Inspect the transition in-browser, not only Read.

## Bank-story pilot — 2026-10-07

`frontend/test/bank_story_test.dart` exercises all six governed endings, fixed
actor/grip geometry, exact-once terminal callbacks, delayed verdicts, pause/skip/
replay, complete phone beats, recovery limitations, preview replay, keyboard use,
360px layout, 200% text and reduced motion. The game suite also checks that only
`wwyd_bank` selects this renderer. Existing motion raster/geometry tests remain.

Browser verification and command results are recorded in
`V2_BANK_STORY_PILOT.md`. Automated checks do not constitute human visual approval
or a live authenticated-persistence test. The review entrypoint stores no progress.

## Remaining decision-story ensemble — 2026-10-07

`ensemble_story_test.dart` adds all 42 endings, complete branch/ending bindings,
distinct fixed cast/settings, raster color identity through motion, continuous
desk reach, QR conversation/pause/replay, inert email artwork, keyboard access,
360px/200%-text/reduced-motion layouts, recovery qualifications and gallery use.
Product routing and deep-link tests now expect the ensemble for the seven new
scenes while retaining the approved bank component. Existing rigid-grip tests
remain unchanged. Final full suite: 414 passed; analysis and both Web builds pass.

See `V2_DECISION_STORIES_ENSEMBLE.md` for failed-first-run findings, browser paths,
commands, manual approval steps and verification boundaries. The isolated gallery
does not exercise server-side saved progress or constitute human visual acceptance.

## History Lab artwork refinement 2

`backend/tests/test_history_artwork.py` covers the pinned geographic input,
deterministic derived frames, coordinate validity and projection bounds,
subpixel simplification, drift-free relative paths, matching near/distant inbox
geometry, editable physical components and safe local SVG lettering. It does
not measure animation quality. The original source-package limit is unchanged.

Run the new module with `test_history_pilot_package.py`,
`test_learning_studio_catalog.py`, `test_learning_game_catalog.py` and
`test_learning_services.py`. Use the existing environment and a fresh scoped
`frontend/build/history-art-tests-<uuid>` pytest base directory. Run
`scripts/build_history_artwork.py --check`, source validation, Ruff, strict mypy,
Bandit, catalog parity, repository audit and six-frame rendering. The current
results, first-run failures and browser-control limitation are in
`history_lab/PILOT_REPORT.md`. No Flutter/Android media pass is implied.

## History Lab Remotion playback spike

Separate from the historical source-only checks above:

- `tools/history_lab_motion`: TypeScript/Prettier, five deterministic motion
  tests, six keyframes, 17 transition samples and actual media rendering.
- `backend/tests/test_history_motion_spike.py`: nine media size/hash/schema,
  claim-binding, local-font provenance and unchanged-source regressions. No
  backend behavior changed.
- `frontend/test/history_motion_preview_test.dart`: caption boundaries, unsafe
  manifest rejection, decoder lifecycle/failure/retry, no autoplay, accessible
  transcript and reduced-motion stills at 320px/200% text. The decoder is fake
  only in widget tests; the separate browser test uses the real packaged MP4.
- `tools/history_lab_motion/scripts/verify-web.mjs`: actual local Flutter Web
  controls, decoded-frame startup proxy, dropped-frame counters, 20 replays,
  five complete runs, stills and transcript. Records remote requests and errors.
- Full Flutter tests/analysis, Web build, Android debug compilation, npm/OSV
  dependency audits and repository scans. No physical Android pass is inferred.

The test uncovered unbounded cleanup after failed decoder creation; cleanup is
bounded and the user-facing error/retry no longer waits on it. The browser
uncovered implicit Google fallback-font requests; licensed Roboto and Noto
Symbols are now local, with an explicit preview-only symbol fallback. See
`history_lab/REMOTION_SPIKE_REPORT.md` for exact
results, earlier failed checks, measurements, remaining limits and commands.

R2 adds assertions for accelerating map-icon arrivals, bounded scale/opacity,
clearance before the question, short shared copy, preserved execution caveats
and safe revision folders. The real browser gate checks the new accessible
opening/map wording and captures an actual decoded map frame. Current revision
results are in `history_lab/REMOTION_R2_REVIEW.md`; the original spike report
remains a historical checkpoint.

Connected chapter review adds a separate 105-second composition, caption-time
validation (including half-second boundaries), evidence-admission assertions,
continuous attachment poses and arrival-versus-execution regressions. Native
browser checks cover actual video decoding, full playback, captions, pause/seek,
reduced motion, transcript, narrow layout, keyboard focus, local-only requests,
export hashes and static-server containment. This is not a Flutter product or
Android acceptance run. Exact results and remaining limits are recorded in
`history_lab/CONNECTED_CHAPTER_REVIEW.md`.

Damage/recovery review adds cue/source-binding tests, explanation-before-action
ordering, limited file replacement, continuous camera/fades, frozen mail motion
after disconnection, incomplete restoration safeguards, and isolated output
paths. Assembly checks all 3,150 decoded opening frames for equality and checks
media dimensions, frame rate, duration and absence of audio. Browser verification
adds all 20 captions/stills, the 105-second start button, final-cue preservation,
and complete real-time 168-second playback. Exact results are recorded in
`history_lab/DAMAGE_RECOVERY_REVIEW.md`; this is not full-app/mobile acceptance.

Closing review adds contiguous 168–240-second cue/still checks, source binding,
dated cost uncertainty, execution-condition recap, recommendation-versus-outcome
guards, continuous bounded fades and an ending that settles instead of looping.
All 5,040 prior decoded frames must match after packet-copy assembly. Native
browser verification extends to 27 captions/stills and full four-minute playback,
including the new-ending shortcut, transcript, reduced motion, keyboard focus,
200% text at narrow width, local-only requests and export integrity. See
`history_lab/CLOSING_CHAPTER_REVIEW.md`; this does not certify the main app or
physical mobile/screen-reader behavior.

The 2026-10-10 cinematic refinement adds exact 252-second timing, script/source
bindings, attachment-execution boundaries, per-frame camera/layer assertions at
30/60 fps, world freeze/dive checks, modern-device return and required-keyframe
coverage. Review checks compare every WebVTT cue and static-mode line to the
locked script; test keyboard focus, chapters, pause/replay, native full-duration
playback, 390px/200% text, OS/query reduced motion, local-only requests, output
hashes and static-server request restrictions. This remains an isolated movie
review, not a full product or physical-Android acceptance gate. Results and exact
commands: `history_lab/CINEMATIC_REFINEMENT_REVIEW.md`.

Final cinematic polish adds contact/node/path ordering, damage/restoration/return
states, complete foreground clearance, persistent device-message geometry and
ending checks while preserving the locked 43-beat script digest. The audit uses
1,177 unique consecutive frames around 38 transitions, plus 28 keyframes.
An isolated Flutter entry point validates the actual video_player path separately
from native browser playback; widget decoder fakes are disclosed, with full real
movie decoding tested independently. Reduced motion retains all 19 scenes/43
beats, including at 200% text. Exact results, commands, failures corrected and
remaining physical-Android/human gates are recorded in
`history_lab/ILOVEYOU_FINAL_POLISH_REVIEW.md`.

Narrated ILOVEYOU adds exact 48-line/58-cue correspondence, measured reveal
anchors, monotone whole-composition retiming, and bundled Flutter media tests.
Waveform comparisons check all 48 phrases in all three final exports; measured
offset is 0 ms at 16 kHz sampling, with minimum correlation 0.99980. This verifies
export alignment, not recognition accuracy or human listening quality. Final
encoded narration measures -16.06 LUFS/-3.92 dBTP in every variant. Native browser
checks and a real Flutter video decoder remain separate from widget fakes.
See `history_lab/ILOVEYOU_NARRATED_REVIEW.md` and its companion closure record for
results, initial failures, commands, and outstanding owner/physical-device gates.

History Lab platform integration adds library/deep-link, feature-gate, missing
film, no-account/no-catalog, 320px/200% layout and hidden-route audio regressions,
including navigation while decoder initialization is pending. Tests use a fake
decoder for deterministic assertions; `verify-narrated-flutter.mjs --platform`
separately drives the actual `lib/main.dart` Web build and real local H.264/AAC
playback, checks captions/chapters/reduced motion, navigation and direct refresh.
Local API-offline failures are reported separately from film/network failures.
The resize regression preserves the decoder and caption state across the main
shell breakpoint; main-theme and loading-button symbol fallbacks stay bundled.
No provider or live suspicious URL is contacted. See
`history_lab/ILOVEYOU_PLATFORM_INTEGRATION.md` for current results and commands.

WannaCry Phase A/B uses a separate 32-second source entry and output directory.
Nine new tests freeze the owner script, source/scene linkage, hospital identity,
projection, deterministic bounded state, reduced-motion holds and isolated scope.
All 56 motion-package tests pass, including 47 existing regressions. TypeScript
and Prettier pass. Real Chrome verifies local H.264 playback, seek/pause/replay,
reduced motion, keyboard focus, 390px layout, enlarged visual explanation,
missing-media fallback and bounded HTTP serving. No external runtime request.
Transition review covers 293 consecutive frames within three critical windows,
plus ten full-resolution keyframes; it is not a claim of human review of all
960 frames or a completed full film. See `history_lab/WANNACRY_PROOF_REVIEW.md`
for commands, failures corrected, media hashes, manual steps and pending gates.

WannaCry clipart revision R2 supersedes that proof's rejected realistic artwork.
The motion suite now has **59 passing tests** (12 WannaCry, 47 existing), with
TypeScript/Prettier passing. New regressions assert vector-only artwork, fixed
character colors, bounded typing/blink/reaction and reduced-motion holds, larger
text, unchanged wording and caption/document separation. Both 32-second 1080p
silent exports pass full decode and actual Chrome playback/fallback checks.
Eleven contact sheets cover 310 consecutive frames in four critical transition
windows; no full-film or human visual acceptance is claimed. See
`history_lab/WANNACRY_CLIPART_REVISION.md` for exact results, commands, hashes,
initial failures, process state, limitations and the owner-review stop.

WannaCry R3 follows the owner's clarified ILOVEYOU reference with no people.
All **59 motion tests**, TypeScript and formatting pass. Focused regressions
replace the superseded actor/bottom-band assertions with no-actor artwork,
large serif negative-space type, deterministic text fades, motion-reduced text
holds and per-frame document/text separation. Normal and reduced 32-second
1080p silent exports fully decode; real Chrome passes playback, controls,
keyboard, responsive written explanation and missing-media fallback checks.
No outside runtime request occurs. Scope/commands/results and pending human
visual approval: `history_lab/WANNACRY_FILM_STYLE_REVISION.md`.

WannaCry R4 replaces the rejected R3 visual proof with a 35-second daylight
hospital-to-document camera journey. **62 motion tests pass** (15 WannaCry,
47 existing), with TypeScript and Prettier passing. Regressions cover exact
captions, fixed-world document placement, per-frame room/document occlusion,
camera continuity, frozen ordinary activity, abstract letter transformation,
and reduced-motion holds. Both silent 1080p/30fps exports fully decode.
Actual Chrome passes playback, keyboard, reduced-motion, responsive transcript,
missing-media and bounded local-serving checks with zero external runtime
requests. Eight keyframes plus **774 consecutive frames in four transition
windows** were visually inspected across 26 sheets, not all 1,050 film frames.
No full film, narration or owner visual acceptance is claimed. Exact commands,
media hashes, corrected development failures, process state and manual steps:
`history_lab/WANNACRY_DAYLIGHT_PROOF_REVISION.md`.

### Homepage visual proof — October 12–13, 2026

Final full Flutter suite: **482 passed**, including 41 homepage/navigation checks.
Static analysis, Dart formatting, Web release build, preview-server syntax and
formatting, and whitespace checks passed. New assertions cover responsive layouts,
200% text, absence of homepage fine print, conditional links/progress, challenge
feedback, pause/replay, reduced motion and no invisible top-navigation Tab stop.
Actual browser verification covered the challenge, real URL analysis via the
existing backend, featured lesson, real-session continuation and game collection.
One earlier transient browser submission failure and the existing icon-font build
warning are disclosed, not silently counted as successes. Detailed commands,
evidence, limits and pending owner review: `HOMEPAGE_VISUAL_PROOF.md`.

Homepage approval closure (October 13): owner approval recorded, both primary
buttons renamed to `Detect something`, hero eyebrow removed, and the approved
homepage enabled by default. **52 focused tests passed**: 42 home/navigation and
10 URL-page tests, with explicit checks for the new copy, absence of the removed
copy, and the default flag value. Changed-file analysis, formatting and the Web
release build passed. Actual browser verified both text changes. The earlier
482-test full-suite pass is historical, not claimed as a rerun of this small
closure edit. Detector-result simplification is a proposed next step only.

## Detector discovery — October 13, 2026

The subsequent owner-approved implementation has **41 passing focused Flutter
tests** and **68 passing backend result/contract tests**. Full Flutter analysis
passed, as did final changed-file analysis. The full Flutter run had **506 passes
and one timing failure** (local validation p95 134.215 ms during the concurrent
suite). The unchanged timing test passed alone at **66.951 ms** against its
100 ms gate. This is not represented as a clean single-run full-suite pass.
The earlier loaded run had a test-selector error and a 454.716 ms timing miss;
the selector was corrected to use the intended clue instead of its old index.

See `DETECTOR_DISCOVERY_REVIEW.md` for exact scope, commands, live-browser results,
known limitations and pending human acceptance. No detector/API contract changed.
# Detector discovery final checkpoint — October 14, 2026

The final focused suite passed 42 tests after an actual-browser contrast fix.
The final release build passed after local toolchain/network stalls. Final-color
and QR browser checks remain incomplete. See `DETECTOR_DISCOVERY_REVIEW.md` for
the exact partial acceptance evidence; human review remains pending.

## Investigator, teaching and theme correction — October 17, 2026

Full Flutter suite: 527 passed. A subsequent email browser check exposed a broad
topic-to-password takeaway error; the focused discovery/result-view suite passed
43 tests after adding its regression and correcting exact-ID mappings. These are
overlapping runs, not 570 unique tests. Focused backend/contract suite: 120 passed;
the final retry/CORS file rerun: 6 passed. See `LEARNING_THEME_POLISH_REVIEW.md`
for commands, static/build results, actual-browser evidence and limitations.
Human acceptance and a new release-wide audit are not claimed.

## Plain-language and lesson reading pass — October 17, 2026

Final full Flutter suite: **532 passed**. Focused backend/API/grounding suite:
**188 passed**. Dart formatting, Flutter analysis, release Web build, scoped
Ruff/mypy/Bandit, catalog synchronization and whitespace checks passed. New
assertions cover readable lesson surfaces, large-text/wrapping headings,
keyboard navigation, preserved completion gates, concrete recovery advice,
delivery-request explanations and simplified uncertainty wording.

Actual browser checks covered real URL/SMS results and Cyber Investigator,
Domain structure interactions, URL encoding and Suspicious URLs. The final
build was refreshed and rechecked; no browser console errors were observed.
QR/email/screenshot coverage in this pass is automated, not a separate live
upload/OCR claim. Existing icon-font and Starlette/httpx warnings remain.
Exact commands, failures corrected during development, changed files, manual
review steps and service state: `PLAIN_LANGUAGE_LESSON_REVIEW.md`.

### Original-input clue header and takeaway follow-up

The focused shared-result/QR/screenshot regression suite passed **59 tests**.
The full Flutter suite passed **540 tests**; Flutter analysis and formatting
passed. Coverage includes all five input types, unchanged input while switching
clues, domain detail visibility, stale/missing input, long URLs at 320 pixels and
200% text, yellow takeaway styling, and image-byte clearing with filename-only
display. No backend/detector behavior changed. Build/browser evidence is in the
follow-up section of `PLAIN_LANGUAGE_LESSON_REVIEW.md`.

### Age-inclusive lesson follow-up

The focused lesson suite passed **50 tests**, covering all 17 closure lessons,
320-pixel layouts with 200% text, reduced motion, keyboard interaction and
completion gates. Two new content regressions reject child-directed audience
assumptions and assert concrete recovery guidance for personal and managed
devices. The incident workshop regression also checks age-neutral labels,
out-of-order correction, support-team scene description and completion exactly
once. Final static/build/browser results and commands are recorded in
`PLAIN_LANGUAGE_LESSON_REVIEW.md`.

### Flashcard retirement and educational readiness review — 2026-10-17

Final full Flutter suite: **544 passed**; focused removal/navigation suite:
**44 passed** (included in full total). Analysis, formatting and the Web release
build passed. Focused detector/education backend suite: **273 passed**. Isolated
PostgreSQL account/progress integration: **20 passed, 1 failed** because a progress
test still expects a retired answer ID; later assertions in that test did not run.
No all-green release claim is made.

Browser review covered representative URL, SMS, email and QR results, interactive
teaching tools, the Learn hub, incident-response lesson, four games, film playback
and captions, account navigation, guest progress/history and settings. Screenshot
analysis is disabled in this running profile, and signed-in persistence was
checked automatically rather than through a fresh browser account. Exact scope,
commands, educational findings and manual steps: `EDUCATIONAL_READINESS_REVIEW.md`.

### Approved educational corrections — 2026-10-17

Full Flutter: **550 passed**. Custom-player follow-up assertions: **19 passed**;
final practice/content/widget checks: **14 passed** (overlapping suites).
Backend detector/education regressions: **339 passed**. Isolated PostgreSQL
accounts/progress: **21 passed**, including the corrected stale answer-ID test.
Flutter analysis, formatting, Ruff, mypy, Bandit, catalog digest parity and Web
release build passed. No scoring/ownership assertions or safety gates were weakened.
Scope, commands, remaining human checks and browser evidence are recorded in the
approved-correction section of `EDUCATIONAL_READINESS_REVIEW.md`.

### CurrentZero detector follow-up — 2026-10-18

Full Flutter after the approved QR extension: **557 passed**; earlier focused
branding/quiz suite: **46 passed** (overlap).
Backend message, QR, screenshot, result-experience and contract checks: **232
passed**. Regressions cover action-plus-now urgency and negative controls,
local-only quiz retries, clearing an old selection for a new analysis, and
Caution anatomy grounding. QR tests cover private-part removal, IPv4/IPv6,
scheme-less/IDN addresses, historical compatibility and passive URL reuse without
misleading before/after scores. See `CURRENTZERO_FOLLOW_UP.md` for commands, browser
checks, and the pre-existing fixture-export limitation.


# Sprint 7 finding register

Severity policy: critical and high findings block the release.
Medium findings are fixed or require explicit human acceptance. Low findings
are fixed when a bounded safe change is available; otherwise their residual
risk is documented. A finding is closed only after its stated verification
passes.

## S7-REL-001 - concurrent transfer idempotency insertion race

- **Category:** reliability / authorization transaction handling
- **Severity:** medium
- **Component:** anonymous-to-account transfer
- **Status:** closed
- **Reproduction:** run two database transactions concurrently for the same
  authenticated user, anonymous owner, selected analysis IDs, and previously
  unseen idempotency key. Both transactions can observe no prior operation
  before one inserts the unique row.
- **Impact:** the losing request can receive an unhandled database uniqueness
  failure instead of the successful idempotent response. Ownership is not
  bypassed, but the API contract and retry safety are violated.
- **Resolution:** the transfer service now acquires a transaction-scoped
  PostgreSQL advisory lock derived from the user, operation, and purpose-bound
  idempotency digest before reading or inserting the operation row. The locked
  record remains payload-bound, and expired records are removed safely before
  key reuse.
- **Regression coverage:**
  `test_concurrent_transfer_with_same_new_idempotency_key_is_serialized` forces
  two transactions to reach the new-key boundary together and requires two
  identical successful responses. Existing replay and mismatched-payload tests
  remain in the same PostgreSQL suite.
- **Residual risk:** advisory locking depends on PostgreSQL, which is already
  the required V1 database; a different database is unsupported.
- **Closure evidence:** 2026-07-29: all six ownership integration tests passed,
  including the synchronized concurrency regression; Ruff format/check and
  mypy passed for all 101 backend source/test files.

## S7-CONFIG-002 - research-demonstration profile not explicit

- **Category:** release configuration / claim safety
- **Severity:** medium
- **Component:** typed settings, UI identity, setup documentation
- **Status:** closed
- **Reproduction:** available environments are development, testing, and
  production; there is no named research-demonstration profile with its own
  fail-closed restrictions and visible release warning.
- **Impact:** operators could start the development predictor without the exact
  approved release posture or misunderstand the candidate as production-ready.
- **Resolution:** added the typed `research_demonstration` environment. It
  permits the visibly labeled development predictor while rejecting debug,
  active inspection, screenshot analysis, external Investigator use, wildcard
  or non-local CORS, and non-local account services. Enabled accounts require
  explicit secrets and localhost PostgreSQL/SMTP. Flutter now displays the
  exact approved release title and research-only warning.
- **Regression coverage:** configuration parameter tests cover every rejected
  switch and service boundary; widget coverage checks the exact title,
  disclosure, and semantic warning label.
- **Residual risk:** the profile is intentionally local and uses a placeholder
  predictor; it is unsuitable for public or production deployment.
- **Closure evidence:** 2026-07-29: 32 backend configuration tests passed;
  Ruff and mypy passed; Flutter analysis reported no issues; all eight targeted
  shell/URL widget tests passed, including the release identity, disclosure,
  narrow layout, and semantic warning assertions.

## S7-OPS-003 - backup/restore and clean-state evidence incomplete

- **Category:** operations / recoverability
- **Severity:** medium
- **Component:** PostgreSQL development service and release procedure
- **Status:** closed
- **Reproduction:** Sprint 5 proves migrations and persistence but has no Sprint
  7 synthetic backup/restore drill covering revision, constraints, ownership,
  sessions, tokens, minimized metadata, row counts, access checks, and orphan
  checks.
- **Impact:** recoverability and clean-checkout claims are not evidence-backed.
- **Resolution:** added a bounded synthetic-only drill that validates the source
  before dumping, restores into a second uniquely named database, compares the
  migration revision, eleven constraints, every V1 table count, ownership,
  minimized metadata, sessions, one-time tokens, progress, and application
  access, then removes the dump and both databases in `finally` cleanup.
- **Regression coverage:** the retention integration suite now covers all six
  expiring-table categories, saved-history preservation, and a zero-delete
  second pass. The real backup/restore script records bounded evidence.
- **Residual risk:** logical local-container restore is not production disaster
  recovery; the remaining boundary is documented in `BACKUP_RESTORE.md` and
  `KNOWN_LIMITATIONS.md`.
- **Closure evidence:** 2026-07-29: revision `410d5679314f`, eleven constraints,
  all source/restored row counts, ownership/access, sessions/tokens, and
  minimized metadata matched. The dump was deleted; follow-up checks found zero
  temporary databases and directories. Both retention tests, Ruff, mypy, and
  Bandit passed.

## S7-A11Y-004 - final assistive-technology evidence

- **Category:** accessibility verification
- **Severity:** medium release gate
- **Component:** Flutter Web/mobile-friendly UI
- **Status:** closed by completed human review and explicit approval
- **Reproduction:** automated widget coverage exists, but the authoritative
  Sprint 7 keyboard, focus, screen-reader, 200% zoom, narrow-layout, risk
  without color, deletion, transfer none/select/all, expired-session,
  Knowledge Check, loading, and error-state evidence is not yet recorded.
- **Impact:** applicable WCAG 2.2 AA behavior cannot yet be claimed as targeted
  and tested.
- **Resolution:** loading and error states now expose live-region semantics;
  account notices are live regions; keyboard order, 200% text at a narrow
  viewport, transfer none/select/all, deletion labels, risk without color,
  reduced motion, expired references, and Knowledge Check feedback have
  deterministic widget coverage. Account dialog field handling was corrected
  to avoid disposing controllers during closing animations. The required human
  assistive-technology review is recorded in `ACCESSIBILITY_EVIDENCE.md` and
  `MANUAL_ACCEPTANCE.md`.
- **Regression coverage:** targeted account, URL Results, and education widget
  suites plus full Flutter analysis. See `ACCESSIBILITY_EVIDENCE.md`.
- **Residual risk:** no screenshot, personal reviewer identifier, or exact
  assistive-technology version is retained. The project owner explicitly
  accepted this data-minimization/evidence boundary. Complete WCAG conformance
  or certification is not claimed.
- **Closure evidence:** on 2026-07-29 Flutter analysis reported no issues and
  all 22 focused account, URL Results, and education widget tests passed. On
  2026-08-02 the project owner completed and approved every required human
  manual-acceptance and accessibility row, closing this release gate.

## S7-SUPPLY-005 - Python locks do not use hash pinning

- **Category:** supply chain
- **Severity:** low
- **Component:** backend and ML Python dependency locks
- **Status:** closed with accepted low residual
- **Reproduction:** `requirements.lock` pins exact versions but does not include
  `--require-hashes` and per-wheel/source hashes.
- **Impact:** package identity relies on the configured package index and TLS in
  addition to exact version pins.
- **Resolution:** retained exact version locks and documented why a
  Windows-wheel-only or incomplete multi-platform hash conversion would not be
  a safe reproducibility improvement during feature freeze. Added immutable
  container digests, Gradle integrity verification, advisory checks, license
  inventory, Git-history/ignore scans, and executable-model exclusions.
- **Regression coverage:** `audit_repository.py`, release-version verification,
  Compose validation, both Python advisory audits, Flutter outdated/OSV checks,
  and production fail-closed tests.
- **Residual risk:** package identity still relies on the configured package
  index and TLS in addition to exact versions. This is bounded to dependency
  installation, clearly documented, and not represented as complete
  cross-platform supply-chain reproducibility.
- **Closure evidence:** 2026-07-29: both exact Python locks and all 77 hosted
  Dart packages returned zero known advisories; direct dependencies were
  current; license files were present; repository/history, ignore, model
  format, Gradle, image-digest, and production-gate tests passed. No
  straightforward safe hash-lock change was omitted under the approved policy.

## S7-OPS-006 - WSL dynamic port exclusion blocked Mailpit startup

- **Category:** local-service reliability
- **Severity:** medium
- **Component:** Docker Compose development profile
- **Status:** closed
- **Reproduction:** after the Docker Desktop WSL 2 backend starts, Windows can
  reserve `51025` inside a managed dynamic exclusion range. Compose then fails
  while binding Mailpit even though no unrelated process owns the port.
- **Impact:** the documented local stack and database-backed test gate cannot
  start deterministically on an otherwise supported Windows host.
- **Resolution:** generated localhost ports are now below the Windows default
  dynamic/ephemeral range: PostgreSQL `45432`, Mailpit SMTP `41025`, and Mailpit
  HTTP `48025`. Compose remains bound to `127.0.0.1` only.
- **Regression coverage:** configuration/unit/integration references use the
  same documented ports; Compose validation and deterministic start/stop are
  part of the Sprint 7 gate.
- **Residual risk:** any fixed port can be occupied by another local process;
  the failure remains explicit and the ignored environment file can be changed
  locally without modifying credentials or public bindings.
- **Closure evidence:** 2026-07-29: Compose validation succeeded; stop/start
  recreated both containers; PostgreSQL and Mailpit reported healthy with only
  `127.0.0.1:45432`, `127.0.0.1:41025`, and `127.0.0.1:48025` published. The
  explicit SMTP-to-Mailpit integration test passed. Backend/script Ruff and
  mypy checks passed; 19 related unit/configuration tests passed; the complete
  database suite passed 26 tests with its one opt-in Mailpit case separately
  enabled and passing.

## S7-PRIV-007 - private responses and history identifiers lacked a central policy

- **Category:** privacy / browser caching / logging
- **Severity:** medium
- **Component:** FastAPI response and request-log middleware
- **Status:** closed
- **Reproduction:** request a native session/current-user response or a saved
  history detail. The response did not centrally set `no-store`, and the
  history UUID remained in the structured log path.
- **Impact:** a browser or intermediary could retain account/session response
  data under default caching rules, and analysis identifiers could be retained
  in operational logs.
- **Resolution:** the request middleware now applies private no-store headers
  to every analysis, anonymous-session, account, history, progress, and transfer
  response, including errors. Every UUID-shaped path segment is redacted before
  structured logging.
- **Regression coverage:** API tests assert analysis and native account cache
  headers, explicit credentialed CORS, rejection of an unapproved origin, and
  log-path redaction for history/save paths.
- **Residual risk:** application-controlled response headers cannot erase data
  already captured by a compromised client or external debugging proxy.
- **Closure evidence:** 2026-07-29: 37 targeted backend API, logging, and
  account-security tests passed; the two real PostgreSQL native-session/CORS
  tests passed after the local Docker engine was restarted and a direct
  database probe succeeded. Ruff and mypy passed.

## S7-AUTH-008 - destructive and cross-user concurrency evidence was incomplete

- **Category:** authorization / account lifecycle / concurrency
- **Severity:** medium release gate
- **Component:** history, education, sessions, and account deletion
- **Status:** closed
- **Reproduction:** the earlier suite did not force a second user across every
  saved-analysis education route, manually expire a live native session, verify
  all user-scoped tables after deletion, or synchronize two deletion requests
  at the destructive boundary.
- **Impact:** ownership leakage, stale-session access, orphaned personal data,
  or a concurrent deletion 5xx could have escaped release testing.
- **Resolution:** added real PostgreSQL regressions for cross-user route access,
  expiry, complete user-scoped cascade checks, pseudonymous deletion auditing,
  and concurrent deletion. Account removal now uses an explicit row-counted
  SQL delete so a concurrent already-removed row is idempotent and warning-free.
- **Regression coverage:** `test_security_regressions.py` contains four bounded
  tests with only synthetic `example.test` accounts and documentation URLs.
- **Residual risk:** database process or disk failure during commit is outside
  an individual HTTP transaction and is addressed by the backup/restore gate.
- **Closure evidence:** 2026-07-29: all four PostgreSQL regressions passed with
  no application warning; Ruff and mypy passed for 102 backend source/test
  files.

## S7-REPRO-009 - clean Windows checkout changed governed dataset bytes

- **Category:** scientific integrity / clean-checkout reproducibility
- **Severity:** medium release gate
- **Component:** governed synthetic fixture and Git checkout policy
- **Status:** closed
- **Reproduction:** with Windows `core.autocrlf=true`, create a fresh worktree
  from the candidate commit and run the ML suite. Git converts the JSONL record
  file to CRLF, changing SHA-256 from the manifest's
  `2ef33bfbe0f328132b41bdff923b9c669a9b24db7ab77ffaeb5fb41d499bf99b`.
- **Impact:** the loader correctly fails closed, but the documented clean
  Windows setup cannot run the research pipeline from the committed fixture.
  Bypassing the check would weaken governed-ingestion integrity.
- **Resolution:** `.gitattributes` now marks the governed JSONL as text with
  canonical LF checkout. The manifest and approved input bytes remain
  unchanged; no digest was recomputed to accommodate transformed content.
- **Regression coverage:** the full ML suite and fresh-check SHA-256 comparison
  pass from a newly created worktree with `core.autocrlf=true`.
- **Residual risk:** future byte-hashed tracked inputs must receive an explicit
  canonicalization or Git attribute rule as part of their governance review.
- **Closure evidence:** corrected isolated commit
  `9507e66134cd07c72aabe263673d729ee4549786` checked out the governed file at
  the approved SHA-256; all 66 ML tests then passed at 95.78% coverage. The
  isolated tracked tree remained unchanged after fixture regeneration.

## S7-BUILD-010 - independent debug APK bytes are not reproducible

- **Category:** build reproducibility / artifact identity
- **Severity:** low
- **Component:** Android debug build
- **Status:** accepted with documented boundary
- **Reproduction:** build the debug APK independently in the working repository
  and corrected clean checkout. Both verify with the same Android debug
  certificate and v2 scheme, but their SHA-256 values differ.
- **Impact:** a hash identifies one produced debug artifact but cannot be used
  as a reproducible-build attestation for a later independent build.
- **Resolution:** record both per-build hashes, verify the official v2 signature
  and signer properties each time, and make no byte-reproducible APK claim.
  Reproducible release signing/package publication is outside this controlled
  research candidate.
- **Regression coverage:** both independent APKs built successfully and
  `apksigner` reported one RSA-2048 Android Debug signer with v2=true.
- **Residual risk:** consumers must not treat the debug APK as a stable
  distributable artifact. A future production packaging process needs a
  separately reviewed release key, provenance, and reproducible-build policy.
- **Closure decision:** bounded low residual; no production/store artifact is
  claimed and no safe feature-freeze change would establish production build
  provenance.

## S7-RUNTIME-011 - mixed loopback hostnames broke Web sessions

- **Category:** local runtime / authentication / browser integration
- **Severity:** high local-use defect
- **Component:** documented Flutter launch and real Web E2E runner
- **Status:** closed
- **Reproduction:** serve Flutter from `http://127.0.0.1:7357` while compiling
  `API_BASE_URL=http://localhost:8000`. Anonymous bootstrap and Web login return
  success responses, but their host-only `SameSite=Lax` cookies belong to
  `localhost` and are not sent from the cross-site `127.0.0.1` page. Analysis
  then returns `401 session_required`; authenticated follow-up requests return
  `401 authentication_required`.
- **Impact:** URL, QR, email, SMS, save, history, and sign-in state appear broken
  in the actual Web app even though isolated API and widget tests pass.
- **Resolution:** the documented Chrome command and the Web E2E runner now use
  `127.0.0.1` consistently for Flutter and FastAPI. The runner fails before
  launch if its origins ever diverge. Cookie, CSRF, credentialed-CORS,
  authorization, PostgreSQL, and analyzer controls remain unchanged.
- **Regression coverage:** focused unit coverage rejects the exact mixed-host
  pair, and the real browser flow runs with the canonical loopback hostname.
- **Residual risk:** restarting the backend with newly generated process-local
  secrets intentionally invalidates existing local sessions; setup now tells
  operators to reload and sign in again. Browser caching can still display a
  stale shell after services stop, but it cannot provide a functioning app.
- **Closure evidence:** 2026-07-30: the corrected real Chrome flow passed URL,
  email, SMS, safe QR, registration, login, selected transfer, explicit Save,
  history, progress, and logout against a migrated temporary PostgreSQL
  database. Ten focused backend/unit tests, three real-PostgreSQL ownership and
  CSRF tests, 21 serial Flutter widget tests, Flutter analysis, Ruff, and mypy
  passed. The human accessibility review remains open.

## S7-ACCOUNT-012 - registration success and credential lifecycle were unclear

- **Category:** account UX / privacy
- **Severity:** high pre-release usability defect
- **Status:** closed
- **Root cause:** FastAPI, PostgreSQL, Argon2id, and Mailpit completed valid
  registration, but Flutter remained in a generic form state and later field
  validation was mistaken for registration failure. Password controller text
  also survived a successful login until logout.
- **Resolution:** a real `Form` performs bounded local validation and maps typed
  backend details to fields; valid `202` registration enters a neutral signed-
  out confirmation, retains only the useful email, clears password text, and
  provides a direct return to Sign In. The later human-review correction removes
  verification/resend controls from V1 onboarding. Login success also clears
  the password. Mail templates remain centralized for password reset.
- **Evidence:** account widget regressions, PostgreSQL account integration,
  reset delivery, login/current-user/logout,
  and the clean browser E2E passed. Enumeration resistance, cookies, CSRF,
  CORS, rotation, and password policy remain enforced.

## S7-MESSAGE-013 - personal-information requests were under-classified

- **Category:** detection policy / user safety
- **Severity:** high pre-release detection defect
- **Status:** closed
- **Root cause:** the bounded message indicators recognized credentials,
  payments, and verification codes but did not generalize ordinary requests
  for address, phone, contact, identity, government, or financial information.
- **Resolution:** categorical privacy-safe request-intent evidence now handles
  common constructions with negation, warning, educational, quoted-content,
  and ordinary-mention guards. The deterministic 1.1.0 policy keeps ordinary
  personal-information requests at least Caution and escalates them only with
  the approved independent indicators. Protective evidence never cancels a
  suspicious finding.
- **Evidence:** the required sender/request/URL/context matrix passes; browser
  verification showed unknown-sender address evidence and grounded guidance
  without echoing an address or raw message.

## S7-EDU-014 - the result opened with metadata instead of the decision

- **Category:** explainability / responsive UX
- **Severity:** medium pre-release usability defect
- **Status:** closed
- **Root cause:** individual result widgets were tested, but their combined
  order left the main explanation and action behind technical detail.
- **Resolution:** the first viewport now presents Investigator, Risk,
  Confidence, Primary Reason, and the visible development-predictor disclosure.
  Next Steps, defensive strategy, grounded teaching, evidence, unavailable
  checks, Knowledge Check, Today You Learned, and technical details follow in
  the approved order. Address teaching is selected by actual evidence ID.
- **Evidence:** focused narrow/200%-text widget checks and browser verification
  passed. Independent human keyboard, zoom, and screen-reader review remains
  pending and is not closed by this finding.

## S7-WEB-015 - heterogeneous education futures failed only in Flutter Web

- **Category:** Web runtime / regression coverage
- **Severity:** high local-use defect
- **Status:** closed
- **Root cause:** three valid typed API responses were aggregated through
  `Future.wait<Object>` and recovered with runtime casts. Dart VM fakes passed,
  while the compiled Web runtime rejected the heterogeneous cast sequence.
- **Resolution:** the three strongly typed futures start concurrently and are
  awaited without erasing their types. The real Web report loads automatically
  and the E2E asserts the corrected first-viewport keys and password clearing.
- **Evidence:** exact authenticated response DTO probing, 62 Flutter tests, and
  the clean ChromeDriver flow passed. API contracts did not require a transport
  weakening or bearer fallback.

## S7-TEST-016 - documented backend test command was not self-consistent

- **Category:** release tooling / reproducibility
- **Severity:** low
- **Status:** closed
- **Root cause:** the backend working directory could not import the repository
  E2E helper, and a no-database run enforced whole-backend coverage while 34
  persistence tests were intentionally skipped.
- **Resolution:** pytest and mypy receive an explicit repository-root package
  path, `scripts` is an explicit typed package, and setup distinguishes the
  fast `--no-cov` run from the authoritative disposable-PostgreSQL coverage
  gate.
- **Evidence:** the hostname test collects from `backend`; Ruff and strict mypy
  pass; the full PostgreSQL run passes 466 tests at 95.28% coverage.

## S7-ACCOUNT-017 - verification friction blocked ordinary V1 account use

- **Category:** account UX / authorization expectations
- **Severity:** high pre-release usability defect
- **Status:** closed; implementation and final human review passed
- **Root cause:** the backend already allowed unverified users to sign in and
  use normal features, but registration automatically sent a verification code
  and Flutter directed users into verification/resend controls. The account
  page then labeled an otherwise usable account as “Verification pending.”
- **Resolution:** registration creates the account without issuing verification
  mail, returns the same enumeration-resistant account-ready response for new
  and duplicate addresses, and preserves explicit Sign Up → Sign In. Flutter
  removes verification controls and incomplete-account pressure. The dormant
  provider-neutral backend remains one-time and expiring. Password reset stays
  separate. The password minimum is now 8 characters, with all exact-input,
  256-character, 1,024-byte, Argon2id, CSRF, cookie, rotation, and ownership
  controls preserved.
- **Evidence:** focused PostgreSQL tests cover immediate unverified login,
  generic duplicates, no registration mail, reset/revocation, one-time dormant
  verification, CSRF Save, transfer, history, and progress. Widget tests cover
  the account-ready screen, absent verification UI, Settings access, exact
  8-character preservation, 7-character rejection, Unicode limits, and logout.
- **Residual:** production email delivery remains outside V1. The final human
  account-flow review passed on 2026-08-02.

## S7-CONTENT-018 - explanations were accurate but too dense

- **Category:** explainability / cognitive accessibility
- **Severity:** medium pre-release usability defect
- **Status:** closed; implementation and final human review passed
- **Root cause:** primary and teaching content still used internal terms such as
  “lexical,” “bounded,” and “authenticate,” repeated the same reason in more
  than one section, and sometimes stated the technical limitation before the
  safe action.
- **Resolution:** primary, teaching, strategy, learning, Knowledge Check,
  loading, empty, error, results, QR, message, and account text now uses shorter
  sentences and concrete trusted contact examples. Evidence Details no longer
  repeats the catalog “Why it matters” paragraph. Technical versions and scope
  remain available later in Technical Details.
- **Evidence:** deterministic report tests reject internal jargon in primary
  explanations; widget tests require one primary copy and preserve the ordered
  action-before-technical layout. Catalog and Investigator versions advance to
  `education-catalog-1.2.0` and `deterministic-investigator-1.2.0`. The live
  browser pass then found one remaining "lexical warning" in the detector's
  Next Steps copy. URL/message regressions now scan the complete primary result
  copy, and the corrected release build contains no such internal term.

## S7-VISUAL-019 - yellow was underused in learning and selection states

- **Category:** visual system / accessibility
- **Severity:** medium pre-release usability defect
- **Status:** closed; implementation and final human visual review passed
- **Root cause:** yellow was defined but several approved Caution, take-away,
  focus, selection, learning, and uncertainty states used blue or green, and a
  few borders used scattered literal colors.
- **Resolution:** centralized semantic tokens now cover Caution, caution surface
  and border, learning highlight, important takeaway, selection surface, focus,
  uncertainty, and neutral borders. “Remember,” Knowledge Check selection,
  Today You Learned, learning cards, and unavailable-check accents use these
  tokens. Primary actions remain blue; Low Risk remains green; AI remains pink;
  High Risk remains coral.
- **Evidence:** widget tests inspect selected and takeaway surfaces, retain text
  and selection semantics, and enforce Caution wording independent of color.
  computed contrast tests enforce the 4.5:1 normal-text target. Narrow, 200%
  text-scale, reduced-motion, keyboard, and first-viewport regressions remain.
- **Residual:** complete WCAG conformance or certification is not claimed. The
  named human keyboard/focus, 200% browser zoom, visual, and screen-reader review
  passed for the documented local scope on 2026-08-02.

## S7-PROGRESS-020 - account progress stayed stale after a Knowledge Check

- **Category:** authenticated learning / browser state
- **Severity:** medium pre-release usability defect
- **Status:** closed; implementation and final human review passed
- **Root cause:** the Knowledge Check answer was persisted correctly, but the
  education experience did not ask the shared account controller to reload its
  progress summary. The Account tab therefore kept its earlier empty-state copy
  until a full page reload.
- **Resolution:** after a successful answer, the education experience refreshes
  the authenticated account history/progress data. Anonymous behavior and the
  answer result remain unchanged.
- **Evidence:** a widget regression asserts the post-answer refresh for an
  unverified signed-in user. The live browser showed `1 of 1 answered correctly`
  and `Url Structure: 1/1`; the full 68-test Flutter gate and isolated real-
  Chrome E2E passed.
- **Residual:** no email-verification requirement, authorization rule, or
  persistence boundary was weakened. The final human Progress row passed on
  2026-08-02.

## S7-OPS-021 - optional backup helper expects retired registration mail

- **Category:** local release tooling
- **Severity:** low
- **Status:** accepted with documented boundary
- **Root cause:** `verify_backup_restore.py` still expects registration to emit
  an automatic verification message. The approved V1 registration flow no
  longer emits that message; dormant verification is explicitly requested only.
- **Impact:** the optional local synthetic recovery helper stops before its dump
  phase. Runtime registration, password reset, persistence, migrations,
  ownership, deletion, retention, and the required final PostgreSQL gate are not
  affected. V1 makes no production disaster-recovery claim.
- **Evidence:** the 2026-08-02 rerun received the expected generic `202`
  registration response with zero mail and stopped at the helper assertion. Its
  `finally` path removed the uniquely named temporary database and no secret was
  printed. The required working and isolated PostgreSQL/Mailpit, migrations,
  schema-drift, coverage, E2E, and cleanup gates passed.
- **Boundary:** release finalization is restricted to version and release-
  documentation changes, so the helper is not altered in this commit. This low
  local-tool limitation is disclosed in `KNOWN_LIMITATIONS.md` and does not
  authorize production recovery claims.

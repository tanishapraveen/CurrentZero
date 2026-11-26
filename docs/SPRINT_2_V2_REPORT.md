# V2 Sprint 2 Report — Results Experience 2.1

Date: 2026-08-03

Status: automated implementation and acceptance gate passed. Required human
usability and accessibility review remains **Pending**. Sprint 3A has not
started.

## 1. Contract and versions

Sprint 2 adds the private, presentation-only endpoint:

`POST /api/v2/analyses/{analysis_id}/result-experience`

The current response schema is `result-experience-2.1.0`; the composition policy is
`result-composition-policy-2.1.2`; immediate-action wording is
`immediate-action-wording-1.0.0`. The response deliberately omits the analysis
reference. It includes immutable source detector versions. The canonical V2
OpenAPI SHA-256 is
`5930780B6D5D0EC216F11B84686F06D112183D0B25564B18C485376F096A49EE`; the
canonical URL result-experience fixture SHA-256 is
`64E419EE4330AD02E734BCE928BE256DCF5A393AA9CD17C23059043993E98C84`.

The route is logically idempotent, creates no record, does not consume the
temporary analysis reference, applies `private, no-store, max-age=0`, reuses
the existing opaque ownership lookup, and returns typed 404, 409, or 503 error
envelopes. `/api/v1` remains unchanged. Its OpenAPI SHA-256 remains
`452A5664734DB04D0EC559CE94E7D0703A2528746118E988C898567AF5B8D1A3`.

## 2. Shared architecture

Backend modules under `security_analyzer_v1.experience` separate Pydantic
schemas, reviewed catalog content, grounding/duplication governance,
deterministic composition, and the thin route. The service consumes only a
trusted minimized analysis snapshot and reuses the existing deterministic
Investigator and education catalog.

Flutter modules under `features/results_experience` separate typed domain
models, the HTTP gateway, async state, and one shared view. Thin
`DetectorResultViewData` adapters accept already-returned URL, QR, email, and
SMS results; they do not receive or rebuild raw submissions and do not apply
detector policy.

## 3. Detector immutability

Grounding governance verifies risk, confidence, detector action, evidence
references, and source version metadata against the trusted snapshot. The
composition service never calls feature extraction, prediction, calibration,
or result building. Tests reject version drift, unknown evidence, action
provenance drift, duplicated substantial content, malformed composition, and
unsupported analysis state.

Layer A is built from the original detector response and remains independently
renderable. Layer B may load, fail, expire, or be retried without hiding Layer
A or replacing the classification.

## 4. First viewport and failure behavior

The loaded order is Investigator, Risk, Confidence, Primary Reason, Immediate
Safe Action, and visible development-model disclosure. While Layer B loads or
fails, Risk, Confidence, Primary Reason, Immediate Safe Action, uncertainty,
unavailable checks, and technical version details remain available. Layer B
arrival does not request focus. Its error card has a local, calm retry.

## 5. Attack Anatomy

Available anatomy uses an unnumbered, responsive psychology clue board.
It is collapsed behind an explicit `Explore Attack Anatomy` teaser until the
user chooses to open it. The learning exercise explicitly asks the user to
assume the message is an attack, without changing the detector result. Each
grounded requested-action type maps to reviewed, deterministic Opening Move,
Possible Goal, and If It Worked content. All three are Inference, cite the
source detector action and evidence, and explain possible psychology and
outcomes without reproducing the private request. Hook and Pressure remain
Observed only when supported. The board keeps a deterministic semantic reading
order and no longer restates the literal requested action. The composer does
not generate Defense because that duplicated Next Steps; the schema enum
remains compatible. Version 2.1 adds `potential_outcome`, while the response
still contains no more than five unique categories. A small closing note
identifies the section as a defensive what-if and says it neither proves sender
identity nor reveals actual thoughts.

Low-evidence URL and QR examples use the typed empty state: the evidence does
not support a reliable interaction pattern. No attacker identity, mental
state, or unsupported intent is claimed. A real wide-browser regression found
and fixed an unbounded-height anatomy row; the cards are now top-aligned.

## 6. Strategy titles

Strategy remains optional when no scored or supportable pattern exists. Scored
Low Risk URL, QR URL, email, and SMS results use actual protective evidence for
`Pattern to Notice` and a reviewed `Why it didn't match here` explanation.
These explanations identify only a specific warning pattern the checks did not
observe and repeat that the result does not verify legitimacy or safety. When
sufficient manipulation evidence exists, catalog-governed content continues
to use an evidence-matched title and does not call an unverified sender a
scammer.

## 7. Safer Example

Examples are selected only from the reviewed catalog, always serialize
`synthetic: true`, cite actual evidence concepts, contain no submitted content,
real contact detail, or live destination, and keep this disclaimer visible:

> This example shows clearer communication patterns, but clear wording alone
> does not prove that a message is legitimate.

The comparison first explains what the user is reading, labels the detector
concern as coming from this analysis, and labels the catalog content as a
made-up example message. It displays the example's descriptive title and a
`What changed and why` explanation before the remaining need for independent
verification. It never calls the example safe, verified, or legitimate.

## 8. Duplication controls

Deterministic normalization compares substantial sentences across sections.
Required risk/confidence definitions, model disclosure, safer-example
disclaimer, and essential safety terms are allowlisted. Identical full actions,
teaching paragraphs, strategy/anatomy explanations, and copied Today You
Learned content are rejected. The canonical URL, QR, email, and SMS
compositions pass these checks.

## 9. Privacy and security results

The V2 response privacy regression checks for raw message bodies, submitted
addresses and phone numbers, credentials, verification codes, QR payload/image
data, full private URLs, query strings, fragments, user email, analysis/session
references, cookies, and tokens. Only evidence/concept identifiers and bounded
privacy-safe observations are allowed. The repository audit found zero tracked
sensitive environment files, zero secret-history matches, zero executable
model artifacts, and all generated/private path probes ignored.

The first real browser run exposed a cross-version authentication defect: Web
cookies were scoped to `/api/v1`, so the browser correctly withheld them from
`/api/v2`. Session and anonymous cookies are now scoped to `/api`, still
HttpOnly, SameSite=Lax, Secure in production, and cleared for both the new and
legacy paths. CSRF, ownership, explicit CORS, and private-cache controls were
not weakened.

## 10. Automated gate results

- Backend with disposable PostgreSQL and migrations: **515 passed, 1 expected
  optional Mailpit skip**, branch coverage **95.14%**. One upstream
  Starlette/TestClient deprecation warning remains.
- Explicit loopback Mailpit delivery: **1 passed**.
- ML: **67 passed**, branch coverage **95.27%**. No artifact was promoted.
- Flutter: **124 passed**; 78 files format-clean; analysis clean. The focused
  shared-result suite passed 10 tests, including the 1,200-pixel anatomy
  regression and the 320-pixel/200-percent/reduced-motion cases.
- Real ChromeDriver E2E: **passed** URL, email, SMS, safe QR, Investigator,
  Knowledge Check, Today You Learned, Learn, registration, login, explicit
  transfer, authenticated V2 composition, Save, history, and logout.
- Alembic current/head: `410d5679314f`; `alembic check`: no new operations.
- Python: 131 backend/script files format-clean; Ruff clean; strict mypy clean
  across 128 files; backend and script Bandit scans found no issues; `pip
  check` clean. ML: 22 files format/lint clean; strict mypy clean across 11
  source files.
- Contracts: V1 and V2 OpenAPI plus canonical fixtures regenerated with zero
  diff; V1 OpenAPI remained byte-stable.
- Builds: JavaScript Web release passed; Android debug APK passed. `apksigner`
  reports one RSA-2048 Android Debug signer and APK Signature Scheme v2 true.
- Dependency audits: backend and ML Python locks have no known vulnerabilities;
  the Dart OSV batch checked 77 hosted packages and found zero advisories.
- Repository/version audit: all checks passed; V2 development versions align
  at Python `2.0.0.dev0`, API `2.0.0-dev.0`, and Flutter `2.0.0-dev.0+2`.

Non-blocking toolchain notices: eight Flutter transitive packages have newer
incompatible releases; the Web build reports an optional Cupertino-font
notice although tested icons are Material; Android reports an SDK XML
tool-version mismatch. The artifacts still build and signature verification
passes.

## 11. Human review

Automated implementation evidence is complete. Human Sprint 2 review remains
**Pending** and is not inferred from tests. The first-useful-answer row passed
with the approved SMS fixture. The reviewer reported two Medium usability
findings: Attack Anatomy resembled a numbered plan and duplicated Pattern
content, its first revised Defense duplicated Next Steps, and its structure-only
revision did not deliver the intended attacker-psychology lesson. Safer Example
did not initially frame what the user was reading. The approved V2.1
psychology sequence, expandable teaser, generated-Defense removal, closing
limitation, clearer Safer Example, and regression coverage are implemented.
The reviewer subsequently reported Pass for both the corrected Attack Anatomy
and corrected Safer Example in the Codex in-app browser on Windows. The
separate section-uniqueness finding remains open until explicit retest. The
reviewer must still assess whether empty optional sections should be omitted,
evidence-appropriate strategy titles, speed of the first useful answer under
slow education loading, keyboard/focus behavior, 200% zoom, narrow layout,
non-color meaning, and a named screen-reader reading order. Pending rows are
recorded in `MANUAL_ACCEPTANCE.md` and `ACCESSIBILITY_EVIDENCE.md`.

The section-uniqueness retest exposed a third Medium, release-blocking content
coherence finding. For the approved Caution SMS, the detector produced one
suspicious personal-information-request concept plus protective evidence for
no detected manipulation and low-risk linked URLs. The legacy Today You
Learned selector filled its remaining slots from those protective items, then
rendered the catalog's generic urgency and registered-domain lessons. Although
the evidence IDs were technically grounded, the lessons described warning
concepts that the result had not taught as observed concerns. The smallest
correction was approved and implemented: Today You Learned now uses only the
evidence selected for the explanation—up to three suspicious items, or a
single informational/protective fallback when no suspicious item exists. It
never fills unused slots from a lower tier. The exact safe SMS regression now
returns only `credential_requests`, grounded by `message_address_request`.
The reviewer subsequently reported Pass for the corrected Today You Learned
content and then Pass for the complete Results-page section uniqueness in the
Codex in-app browser on Windows. This closes the content-coherence finding;
unrelated pending human-review and accessibility rows remain open.

The next human review exposed `V2-S2-004`, a fourth Medium, release-blocking
usability and data-minimization finding. The message form inherited three
free-text context prompts even though message analysis already derives sender
claims and requested actions from the submitted text. `Where did it come
from?` was ambiguous, while the other two prompts asked the user to repeat
message content. The approved smallest correction removes those controls from
the email/SMS UI and retains only the discrete sender-recognition and
message-expected choices. The backend contract remains compatible, QR context
is unchanged, and technical detection behavior is unchanged. Human retest is
pending.

Focused verification for `V2-S2-004` passed all 5 QR/message page widget tests,
including absence of the three removed prompts and forwarding only the compact
message context. The changed Dart files are format-clean, and full Flutter
static analysis reports no issues.

The reviewer subsequently reported Pass for the simplified message context in
the Codex in-app browser on Windows. Finding `V2-S2-004` is closed. The
separate Results-page optional-section row and other pending human-review and
accessibility rows remain open.

The reviewer then reported Pass for the typed empty Attack Anatomy state on
the Low Risk `https://example.com/help` fixture in the Codex in-app browser on
Windows and explicitly preferred it as-is. The Results-page optional-section
row is complete; other pending human-review and accessibility rows remain
open.

The strategy-language review exposed `V2-S2-005`, a Medium, release-blocking
teaching-coherence finding. The reviewer wants Low Risk results to retain
`Pattern to Notice` and explain why the analyzed input did not fit the warning
pattern. Current composition returns no Strategy for URL/QR inputs and no
Strategy when suspicious evidence supplies no eligible strategy insight. The
approved correction is a Low Risk, evidence-grounded `Why it didn't match
here` insight built only from actual protective observations, with an explicit
reminder that fewer warning signs do not verify legitimacy or safety. It is
implemented for scored URL, QR URL, email, and SMS results without changing the
existing schema or detector result. Human retest remains pending.

Focused verification for `V2-S2-005` passed 54 result-experience
service/API/schema tests. The exact Low Risk URL regression cites only
`registered_domain_identified`; email and SMS regressions cite only the
detector's explicit no-sensitive-action and no-manipulation observations. URL
and QR URL service coverage, response privacy, immutable detector labels,
formatting, Ruff, and strict mypy all passed. Nine OpenAPI/fixture contract
tests and 14 Flutter typed-client/Results-view tests passed; Flutter analysis
was clean.

The reviewer subsequently reported Pass for the corrected Low Risk strategy
language in the Codex in-app browser on Windows. Finding `V2-S2-005` is closed;
other pending human-review and accessibility rows remain open.

The reviewer then reported Pass for the Low Risk URL result using
`https://example.com/help` in the Codex in-app browser on Windows. The submitted
destination remained inert, and the result preserved the distinction between
fewer warning signs and a safety guarantee. Other pending human-review and
accessibility rows remain open.

The reviewer subsequently reported Pass for the Email result using a safe
fictional urgency-and-credential-request message in the Codex in-app browser on
Windows. The result made the manipulation and requested action understandable
while preserving the limitation that pressure or wording alone does not prove
phishing. The separate SMS, QR, Layer B failure, and accessibility observations
remain pending.

The SMS review exposed `V2-S2-006`, a Medium, release-blocking
teaching-coherence finding. The safe fixture correctly produced separate
credential-request and verification-code detector evidence, but both evidence
items use the `credential_requests` educational concept. The former Results
composer created one complete `Why This Was Flagged` card for each of its three
highest-ranked evidence items, so the same reviewed teaching content was
rendered twice. The approved correction now creates at most one card per
educational concept in the existing ranked order and places every contributing
evidence ID on that single card. Duplication governance rejects repeated
teaching concepts. The detector evidence, risk, confidence, and safe action
remain unchanged.

Focused verification for `V2-S2-006` passed 57 service/API/schema tests and 9
OpenAPI/fixture contract tests. The exact safe SMS regression produces one
`credential_requests` card grounded by both `message_credential_request` and
`message_verification_code_request`, preserves response privacy, and prevents
repeated teaching concepts. Four Flutter typed-client tests passed; backend
formatting, Ruff, strict mypy over 115 source files, Dart formatting, and full
Flutter analysis were clean. Live Flutter Web verification showed the single
credential/code card followed by the distinct urgency card, with no browser
warning or error. That implementation verification did not itself complete the
separate human retest.

The reviewer subsequently reported Pass for the corrected SMS result in the
Codex in-app browser on Windows. The credential/password and verification-code
findings now support one teaching card, the distinct urgency lesson remains
separate, and the calm independent-verification guidance remains intact.
Finding `V2-S2-006` is closed; the QR, Layer B failure, and accessibility
observations remain pending.

The reviewer then reported Pass for the QR URL result using the checked-in safe
QR fixture in the Codex in-app browser on Windows. The decoded destination
reused the URL result flow, remained inert, and the unavailable Attack Anatomy
state was understandable. The Layer B failure and accessibility observations
remain pending.

The reviewer subsequently reported Pass for the Layer B failure/retry state in
the Codex in-app browser on Windows. A temporary in-memory review service made
only the V2 composition endpoint return its normal typed unavailable response;
no source file or security control changed. Risk, Confidence, Primary Reason,
Immediate Safe Action, uncertainty, and details remained usable, and local
retry failed calmly without changing the detector result or exposing technical
data. The normal service was restored immediately after review. Accessibility
observations remain pending.

The reviewer reported Pass for keyboard-only navigation of the shared result in
the Codex in-app browser on Windows 11 at default zoom. Tab and Shift+Tab moved
in logical order; Enter, Space, and Escape operated the reviewed controls;
result arrival did not steal focus; and dismissing the reviewed menu returned
focus. This observation did not include a screen reader or judge the visual
clarity of the focus indicator. Those separate accessibility rows remain
pending.

The visible-focus review exposed `V2-S2-007`, a Medium, release-blocking
accessibility finding. After the top-left Back button, keyboard focus first
entered a second Profile-menu focus target at the same position as the real
menu trigger. It then passed through the Profile trigger and the Email and SMS
segmented choices with absent or visually weak focus differentiation before a
clear two-pixel focus border reappeared at the message field. Inspection found
that the Profile menu wraps an already focusable `PopupMenuButton` in a second
`Focus` node, while the affected non-text controls rely on a subtle focus
overlay instead of the clear field treatment. Focus remained logically
reachable and was not trapped, but its location was not continuously visible.
At finding-record time, no app-code correction had been made pending approval
of the smallest focused fix. The remaining accessibility observations remain
pending.

The reviewer approved the focused correction for `V2-S2-007`. The Profile
menu now uses its existing actionable trigger as the only traversal stop and
restores focus to that trigger after dismissal. A two-pixel semantic-yellow
outline makes Profile focus explicit. The shared segmented-button theme adds a
two-pixel focused boundary and a strong per-segment focus overlay, preserving
the separate selected state. The exact regression verifies Back, one Profile
stop, Email, SMS, and the message field in order, plus Profile focus
restoration and the resolved focus tokens. All 125 Flutter tests passed and
Flutter static analysis reported no issues. A rebuilt Flutter Web session on
Windows showed a continuous visible sequence from Back through Profile,
Email, SMS, and the message field with no duplicate Profile stop. This is
implementation evidence only; the finding remains open until the reviewer
reports the direct human retest result.

The reviewer subsequently reported Pass for the corrected visible-focus
sequence in the Codex in-app browser on Windows. Finding `V2-S2-007` is
closed. The named-screen-reader, non-color meaning, zoom, narrow-viewport,
reduced-motion, Anatomy-semantics, Layer B focus/retry, and Safer Example
accessibility observations remain pending.

Focused verification of the V2.1 human-review correction passed 50 backend
result-experience tests and 14 Flutter model/widget tests. Backend formatting,
Ruff, strict mypy, Dart formatting, and Flutter analysis were also clean. The
API regression uses the approved safe SMS fixture and verifies grounded,
Inference-labeled Opening Move, Possible Goal, and If It Worked content without
returning the submitted message text.

The focused learning-summary correction passed 31 service/API tests plus Ruff
formatting and linting and strict mypy across 115 source files. Its API
regression also verifies that raw submitted text is absent and that urgency and
suspicious-domain concepts are not returned for the approved Caution SMS.

## 12. Files changed

- Backend: new `experience` package, thin V2 route wiring, V2 OpenAPI export,
  and cross-version cookie-path compatibility.
- Flutter: new `features/results_experience` domain/data/application/
  presentation package; URL/QR/message adapters; shared result integration;
  wide-layout fix.
- Shared: `openapi/v2.json` and
  `fixtures/result_experience_url_v2.json`.
- Tests: backend schemas/service/API/privacy/ownership, Flutter models/client/
  controller/view/all-analyzer integration, and the real Web E2E journey.
- Documentation: architecture, contracts, security, privacy, testing, setup,
  V2 scope/compatibility/gates/roadmap, assumptions, decisions, limitations,
  and pending human-review matrices.

## 13. Commits

- `f520573` — define the V2 result-experience contract
- `e4cd804` — compose grounded V2 result experience
- `7f70dca` — expose the private V2 endpoint
- `58a3c38` — add the typed Flutter V2 client
- `49375ef` — build the shared Results 2.0 experience
- `1fdb265` — share V2 results across analyzers
- `6627ff2` — type the V2 API test harness
- `1fea79f` — preserve cross-version sessions and correct wide result layout
- `027c84f` — keep E2E diagnostics analyzer-clean

The documentation/evidence commit is recorded after this report is finalized.

## 14. Commands executed

Final command families, after corrected diagnostic attempts:

```powershell
.\.venv\Scripts\python.exe scripts\run_postgres_tests.py tests
$env:RUN_LOCAL_SERVICE_TESTS='1'; .\.venv\Scripts\python.exe -m pytest backend\tests\integration\test_mailpit.py --no-cov
.\.venv\Scripts\python.exe -m pytest --cov=src --cov-branch --cov-report=term-missing --cov-fail-under=95  # from ml/
.\.venv\Scripts\python.exe -m ruff format --check ...
.\.venv\Scripts\python.exe -m ruff check ...
.\.venv\Scripts\python.exe -m mypy ...
.\.venv\Scripts\python.exe -m bandit ...
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pip_audit -r backend\requirements.lock
.\.venv\Scripts\python.exe -m pip_audit -r ml\requirements.lock --no-deps --disable-pip
.\.venv\Scripts\python.exe scripts\export_openapi.py
.\.venv\Scripts\python.exe scripts\export_contract_fixtures.py
.\.venv\Scripts\python.exe scripts\export_v2_contract_fixtures.py
.\.venv\Scripts\python.exe scripts\run_web_e2e.py
.\.venv\Scripts\python.exe scripts\verify_release_versions.py
.\.venv\Scripts\python.exe scripts\audit_repository.py
flutter analyze
flutter test
flutter build web --release --no-wasm-dry-run --dart-define=API_BASE_URL=http://127.0.0.1:8000 --dart-define=ENABLE_ACCOUNT_SYSTEM=true
flutter build apk --debug --dart-define=API_BASE_URL=http://10.0.2.2:8000 --dart-define=ENABLE_ACCOUNT_SYSTEM=true
apksigner verify --verbose --print-certs frontend\build\app\outputs\flutter-apk\app-debug.apk
alembic current
alembic heads
alembic check
```

Corrected attempts are disclosed: the initial real-browser run found the
`/api/v1` cookie path; later runs exposed the wide anatomy-row constraint and
one stale registration-text assertion; the first `apksigner` call lacked
command-local `JAVA_HOME`; and a test diagnostic briefly used a deprecated
Finder property. Each was corrected and its final gate passed.

## 15. Assumptions and deviations

No new dependency, migration, database field, feature flag, persistence side
effect, external provider, destination request, detector rule, predictor,
calibration, or trained-model claim was added. One to four Next Steps are
allowed; optional Anatomy, Strategy, teaching, unavailable-check, and Safer
Example sections remain honestly absent or typed empty rather than filled with
generic content.

The only implementation deviations discovered during acceptance were the
necessary `/api` Web-cookie scope for additive API versions and top alignment
instead of equal-height stretching for wide Anatomy cards. Both preserve the
approved security and presentation behavior.

## 16. Remaining limitations

- Classification still uses the deterministic untrained development predictor.
- External AI, active destination inspection, screenshots, empirical model
  approval, and production deployment remain disabled/not implemented.
- Analysis references are process-local and expire; Layer B can become
  unavailable after restart while Layer A remains usable.
- Catalog content is English-only and bounded; optional sections are not
  available for every evidence combination.
- Android is debug-signed; WebAssembly compatibility is not claimed.
- Human Sprint 2 content review passed. The project owner explicitly approved
  the sprint on 2026-08-07 with the development-only accessibility evidence
  limitations recorded in `ACCESSIBILITY_EVIDENCE.md`.

## 17. Stop condition

PostgreSQL and Mailpit were stopped at the original automated handoff, and no
FastAPI, Flutter, ChromeDriver, or test process remained. Human review later
passed and explicit project-owner approval on 2026-08-07 closed Sprint 2.
Sprint 3A was authorized separately; this report's implementation evidence is
otherwise unchanged.

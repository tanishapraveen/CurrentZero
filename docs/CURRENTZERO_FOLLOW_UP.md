# CurrentZero follow-up — October 18, 2026

## Scope and findings

Starting commit: `0ced59062f1e5cc49f0307b244860f1ca47e63b4` on
`codex/v2-development`. Existing edits to KNOWN_LIMITATIONS/MANUAL_ACCEPTANCE,
six deleted manual screenshots, and unrelated untracked directories were
present before this work and are excluded.

1. CurrentZero is the owner-selected display name. Internal identifiers,
   historical metadata, database records, and V1 release remain unchanged.
2. The live QR quiz was already answered and all choices were disabled. A new
   email quiz started with no selected answer. Automatic selection on a fresh
   check was **not reproduced**. Confirmed defect: no way to practise after an
   answer. Add Try again/Practice again, clear selection, and use the first
   server-validated answer key locally without another saved attempt.
3. The owner's synthetic email, “Send your verification code now so we can stop
   a payment,” reproduced High Risk/Moderate confidence plus the contradictory
   no-pressure clue. The phrase matcher recognized “act now” but not an action
   followed by “now.” Add guarded action-now recognition; no private text is
   included in generated evidence. Risk remains separate from confidence.
4. Caution Attack Anatomy is already supported for grounded deception. Actual
   passive `https://paypal.example.com` produces Caution and an anatomy; numeric
   `https://192.0.2.1/help` produces Caution without inventing attacker intention.
5. The live numeric QR result's Try a change fell back to a generic message.
   The owner approved using the website address extracted from the QR, with
   private details removed. The optional preview excludes credentials,
   subdomains, paths, query and fragment and is omitted from stored snapshots.
   The exercise uses URL transformations and real passive analysis. It reports
   the changed address's result without comparing it to the original full QR.
   Missing/non-link previews hide the exercise instead of inventing a message.

## Verification

- Focused Flutter: 46 passed; initial full Flutter: 552 passed; final after the
  approved QR extension: **557 passed**.
- Backend expanded final suite: **232 passed** (no coverage claim).
- Ruff lint/format, focused strict mypy (5 source files), and Bandit: passed.
- Initial Flutter analysis found import ordering and a missing control-flow
  brace; corrected without changing behavior. Final analysis/build recorded below.
- Final Flutter analysis: **no issues**. Final Web release build: **passed (43.5 s)**.
  The existing Cupertino-font warning remains; no new font assets were added.
- Backend health returned `{"status":"ok"}` after a targeted restart.
- PostgreSQL and Mailpit remained healthy and bound to loopback only.

### Known verification limitation

The existing `scripts/export_contract_fixtures.py` stops at its outdated
catalog-based answer ID: `KnowledgeCheckAnswerError: selected answer is not
available`. Current checks are evidence-specific, but this generator still asks
the old catalog for an answer key. No tracked fixture changed before the stop.
This is not a passing fixture-reproducibility gate and is not hidden by changing
the canonical historical fixtures. OpenAPI export separately succeeded. Current
V1 OpenAPI adds the optional versioned QR preview; V2 has a title-only update.
The original V1 tag/commit and canonical historical fixture content are unchanged.

The backend tests emitted existing Starlette/httpx deprecation and pytest cache
permission warnings. Screenshot UI is disabled in the current review profile;
shared screenshot behavior was tested automatically, not manually claimed.
No full release gate, fresh account/persistence E2E, Android APK build, model
evaluation, provider call, private dataset access or active URL request ran.

## Commands

From repository root (Flutter commands from `frontend/`):

```powershell
./.venv/Scripts/python.exe -m pytest --no-cov -q backend/tests/test_message_evidence.py backend/tests/test_message_service.py backend/tests/test_result_experience_service.py backend/tests/test_result_experience_api.py backend/tests/test_contracts.py backend/tests/test_qr_service.py backend/tests/test_screenshot_service.py backend/tests/test_screenshot_policy.py backend/tests/test_screenshot_education_api.py backend/tests/test_sprint_4b_qr_frame_equivalence.py
./.venv/Scripts/python.exe -m ruff check backend/src/security_analyzer_v1/analysis/message/evidence.py backend/src/security_analyzer_v1/analysis/qr/result_builder.py backend/src/security_analyzer_v1/product_identity.py backend/src/security_analyzer_v1/main.py backend/tests/test_message_evidence.py backend/tests/test_result_experience_service.py backend/tests/test_contracts.py scripts/export_openapi.py
./.venv/Scripts/python.exe -m mypy --config-file backend/pyproject.toml backend/src/security_analyzer_v1/schemas.py backend/src/security_analyzer_v1/analysis/message/evidence.py backend/src/security_analyzer_v1/analysis/qr/classifier.py backend/src/security_analyzer_v1/analysis/qr/result_builder.py backend/src/security_analyzer_v1/product_identity.py
./.venv/Scripts/python.exe -m bandit -q backend/src/security_analyzer_v1/analysis/message/evidence.py backend/src/security_analyzer_v1/analysis/qr/result_builder.py backend/src/security_analyzer_v1/product_identity.py
./.venv/Scripts/python.exe scripts/export_openapi.py
./.venv/Scripts/python.exe scripts/export_contract_fixtures.py
flutter test --no-pub --reporter expanded
flutter analyze --no-pub
flutter build web --release --no-pub --no-web-resources-cdn --no-wasm-dry-run --output build/web-home-review --dart-define=API_BASE_URL=http://127.0.0.1:8000 --dart-define=ENABLE_ACCOUNT_SYSTEM=true --dart-define=ENABLE_V2_LEARNING_STUDIO=true --dart-define=ENABLE_INVESTIGATOR_V2=true
git diff --check
```

Formatting used Dart format on changed Dart files and Ruff format on changed
Python files. Logs are local ignored `tmp/currentzero-*`. Restart used the
existing ignored `tmp/local_review_backend.py`, hidden, with no secret output.

## Owner verification

1. Check CurrentZero on Home, the navigation header and browser title.
2. Submit the synthetic verification-code email above. Confirm a pressure clue
   and no contradictory “No clear pressure” clue.
3. Open Quick check, deliberately miss it, choose Try again, and correct it.
   Submit a different analysis: its check must have no answer preselected.
4. Submit `https://paypal.example.com` as text, not by visiting it. Confirm
   Caution and a conditional Attack Anatomy explaining the misleading name.
5. Upload `tmp/currentzero-review/qr-website-address-example.png`. The QR contains
   a documentation-only numeric address and synthetic path/query/fragment.
   Try a change should show only `https://192.0.2.1/`. Add a familiar name: confirm
   the @ explanation and the separate changed-address result. Plain-text QR
   results should not show this exercise.

These are automated/browser corrections awaiting the owner's review, not a new
human-acceptance declaration. External AI, active inspection, empirical
classification, and screenshot UI remain disabled in the local review profile.

## Actual browser verification

- Reloaded the existing app. Browser title, navigation brand, and logo
  accessibility label read CurrentZero.
- Submitted the exact synthetic verification-code email. High Risk/Moderate
  remained unchanged. The result now says “The wording pushes you to hurry,”
  with no contradictory no-pressure clue.
- Opened Quick check: no preselected answer. Chose the expiring-code distractor,
  submitted, received Not quite, clicked Try again: selection cleared, choices
  unlocked, and Check answer disabled until choosing. Selected the correct
  answer, submitted, and received Correct with Practice again. Screenshot:
  `tmp/currentzero-review/quiz-retry.jpg`.
- Submitted `https://paypal.example.com` through the analyzer (not navigation).
  Caution/Moderate displayed; How it works opened three conditional Anatomy
  parts: Opening Move, Possible Goal, If It Worked.
- Browser inspection before changes confirmed the numeric QR's generic-message
  fallback. A private-detail-free extracted-address replacement was subsequently
  approved and implemented, with browser verification recorded below.
- Final QR browser verification: uploaded the locally generated synthetic
  numeric-address QR. Original result Caution/Moderate. Try a change displayed
  `https://192.0.2.1/`, omitting `/help`, the synthetic query token and fragment.
  Clicking Add a familiar name produced `https://trusted.example@192.0.2.1/`,
  an explanation to read after @, and a real passive result of High Risk/Moderate
  for the changed address only. No score-transition arrow or claim about changing
  the original QR was shown. Screenshot `tmp/currentzero-review/qr-link-exercise.jpg`.

Changed file groups: public identity/Web/Android metadata; shared detector quiz
controller/view; message urgency evidence; QR classifier, typed schema, frontend
parser and exercise; ten test files; current OpenAPI export/snapshots; assumptions,
decisions, contracts, privacy, testing and this report. No learning content,
stored attempts, database schema, model artifact or authentication policy changed.

The local review server remains on 7357; backend on 8000 (final restart parent
PID 34272); PostgreSQL and Mailpit are healthy on existing loopback bindings.
No test runner is intentionally left running. Restarting the review backend
rotated its existing process-local session keys; stored user data was not deleted.

Human review remains with the owner; the minimized QR address decision is approved.

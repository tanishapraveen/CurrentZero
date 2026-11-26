# Detector clarity refinement — October 14, 2026

Historical checkpoint, superseded by the owner's guided-learning correction.
See `DETECTOR_GUIDED_LEARNING_REVIEW.md`: no manual editor, no Pattern to Notice,
distinct question answers, general quiz fallback and more specific lesson matching.


Status: implemented; focused automated checks passed; human review pending.
Starting commit: `51f0b37` on `codex/v2-development`. V1 release/tag untouched.

## What changed

- The analyzer picker matches the approved navy, cream, blue and yellow Home theme.
- Removed the URL status subtitle, redundant top-level passive-only paragraph,
  decorative ellipsis, inert Replay reveal, and detected-details caption.
  Genuine incomplete/failure states and expandable technical limitations remain.
- Next steps, clue explanations and Pattern to Notice use shorter plain language.
  Optional exploration controls are more prominent. Missing Attack Anatomy is a
  neutral informational state. Low Risk results do not show Safer Example.
- Try a change now edits the actual submitted URL/message and calls the real
  analyzer. It shows separate risk/confidence changes and added/removed/remaining
  evidence, without mutating the original result or saving it automatically.
- QR/screenshot/history comparisons require pasted original/edited text and
  explicitly compare text only. No private submission is reconstructed.
- Cyber Investigator replaces the visible AI name. Guided questions remain;
  free-text question UI and deterministic badge are removed. Simple answers
  explain concepts without listing network-inspection jargon. Technical depth
  retains details. External AI remains disabled.
- Knowledge Checks use an evidence-specific question bank, recap the actual
  relevant clue, use plausible alternatives, and are graded server-side.
  Unmatched evidence returns no check instead of an unrelated broad-topic quiz.
- Existing lesson recommendation and evidence-grounded Today You Learned remain.

## Code and documentation areas

- Frontend: shared results view, plain-language/clue adapters, real comparison
  widget and gateway scope, URL/message/QR forms, analyzer picker, Investigator.
- Backend: evidence question bank, Knowledge Check service, Investigator simple
  answer adapter and guided-question ordering. Detector/predictor code unchanged.
- Regression tests: comparison requests/metadata/immutability/disposal/errors,
  evidence-specific quiz answers, simple-language grounding, shared presentation.
- Updated assumptions, decisions, architecture, API contracts, privacy, setup,
  testing, and the superseded discovery report. Pre-existing dirty limitations
  and manual-acceptance documents were deliberately not edited or staged.

## Automated results

| Check | Result |
| --- | --- |
| Focused backend suite | 181 passed; one existing Starlette/httpx deprecation warning |
| Focused Flutter suite | 55 passed |
| Flutter analysis | No issues |
| Dart/Ruff formatting and Ruff lint | Passed |
| Education mypy | Passed, 43 source files |
| Education Bandit | Passed; existing comment-token warnings only |
| Web release build | Passed; existing missing Cupertino icon-font warning |
| Working-tree whitespace check | Passed; normal LF/CRLF notices |

This is not a rerun of the full ML/Android/release-coverage acceptance gate.
No new human accessibility approval is asserted.

## Actual browser observations

Using the rebuilt Flutter Web app at `http://127.0.0.1:7357` with the real local
FastAPI backend at `http://127.0.0.1:8000`:

1. The themed analyzer picker rendered and opened the link/message/QR forms.
2. `https://example.com/help` returned Low Risk / Low confidence. The removed
   status/disclaimer/decorative controls were absent; no safer-example tab.
3. Editing to `http://example.com/help` made a real second request and added the
   unencrypted-connection clue. The original HTTPS result stayed unchanged.
4. Low-risk How it works displayed a neutral unavailable anatomy and simple
   pattern explanation, without an error indicator.
5. Cyber Investigator loaded guided questions. “What can this check not tell
   me?” returned a plain answer about website ownership and what happens later.
6. The HTTPS Knowledge Check repeated the taught HTTPS concept, accepted an
   answer and returned server-graded Correct feedback. No free-text question box.
7. Synthetic SMS: “Your account will be suspended today. Send your password now
   to keep access.” returned High Risk / Moderate confidence. Editing to “Please
   send your password when you have time.” removed the threat clue but retained
   the password clue and High Risk; the original result was unchanged.
8. Switching the message mode to Email and submitting “The library meeting is
   at 4 pm tomorrow.” returned a Low Risk / Low confidence email result with the
   shared concise presentation and no safer-example tab.
9. The QR chooser was exercised with `shared/fixtures/qr_url_example_com.png`,
   but the automation did not attach the file. The app correctly requested an
   image before analysis. This is NOT a successful live QR analysis claim.
10. Screenshot mode remained disabled; no live screenshot/OCR check was claimed.
    Shared QR/screenshot behavior is covered by focused automated tests.

The browser reported no console errors in the inspected run. Backend health
returned HTTP 200 `{"status":"ok"}`. Request logs showed successful analysis,
education and answer requests without request bodies or secret values. A stale
anonymous session after the restart was replaced through the existing flow.

## Commands used

From the repository root (PowerShell):

```powershell
.\.venv\Scripts\python.exe -m pytest backend/tests/test_learning_services.py backend/tests/test_education_api.py backend/tests/test_investigator_v2_engine.py backend/tests/test_result_education_clarity.py backend/tests/test_investigator_v2_api.py backend/tests/test_investigator_v2_contracts.py backend/tests/test_screenshot_education_api.py backend/tests/test_result_experience_service.py backend/tests/test_result_experience_schemas.py backend/tests/test_result_experience_api.py -q --no-cov -p no:cacheprovider
.\.venv\Scripts\python.exe -m mypy --config-file backend/pyproject.toml backend/src/security_analyzer_v1/education
.\.venv\Scripts\python.exe -m ruff check backend/src/security_analyzer_v1/education backend/tests/test_result_education_clarity.py
.\.venv\Scripts\python.exe -m ruff format --check backend/src/security_analyzer_v1/education backend/tests/test_result_education_clarity.py
.\.venv\Scripts\python.exe -m bandit -q -r backend/src/security_analyzer_v1/education
git diff --check
```

From `frontend/` (Flutter SDK: `C:/Users/Rinay/Tools/flutter`):

```powershell
flutter test --no-pub test/result_input_comparison_test.dart test/result_discovery_test.dart test/result_experience_view_test.dart test/investigator_v2_test.dart test/analyzer_results_v2_integration_test.dart --reporter expanded
flutter analyze --no-pub
flutter build web --release --no-pub --no-web-resources-cdn --no-wasm-dry-run --output build/web-home-review --dart-define=API_BASE_URL=http://127.0.0.1:8000 --dart-define=ENABLE_ACCOUNT_SYSTEM=true --dart-define=ENABLE_V2_LEARNING_STUDIO=true --dart-define=ENABLE_INVESTIGATOR_V2=true
```

Dart format checked the touched Dart files. Ruff format/check and Bandit checked
the changed education area. No database migrations or dependency installations.

## Manual review and remaining limitations

- Open `#/analyze`, check the picker at a narrow width, and test the URL/SMS
  examples above. Try a change, then reopen another panel and compare the original.
- Check the guided Simple/Detailed/Technical responses and one quiz answer.
- Upload the repository's example.com QR fixture manually; check image-text
  comparison wording. Screenshot live review requires its separately approved
  screenshot-enabled runtime profile, not enabling it implicitly here.
- The classifier remains the deterministic development predictor. Editing away
  a clue does not prove trust. No model, threshold, external AI, active fetching,
  authentication or authorization changes were made.
- Private working text is route-memory only, not saved for later editing. Image
  comparisons do not re-run OCR or alter image pixels. Unknown evidence IDs have
  no new bespoke quiz until a reviewed question is added.
- The old generic `ResultWhatIf` widget remains unused by the product results
  view; the new live comparison path does not use its synthetic scoring display.
- Human language/visual review of this revision is still pending.

## Runtime and repository handoff

The existing local site server serves the rebuilt directory. A hidden local
backend helper (`tmp/local_review_backend.py`, ignored) restarted FastAPI using
existing local database configuration and fresh process-only auth/rate-limit
secrets. No values were printed, persisted, or committed. Existing sessions may
require sign-in again; accounts and saved history were not removed.

Local review listeners: site 7357, API 8000, PostgreSQL 45432, Mailpit 41025/48025,
all bound to 127.0.0.1. Services are intentionally left running for owner review.
Test/build processes are allowed to exit; no provider evaluation is running.
Unrelated pre-existing document edits, missing screenshot fixtures and untracked
project/output folders are preserved and excluded from the focused commit.

# Guided detector learning correction — October 14, 2026

Starting checkpoint: `bf9ba23`, branch `codex/v2-development`.
Scope: the owner's correction to Try a change, Cyber Investigator, Pattern to
Notice, Knowledge Checks and lesson recommendations. No detector, model,
external-provider, authentication or History Lab changes.

## Changes

1. Try a change is click-only again. URL choices begin with the submitted URL:
   change HTTP/HTTPS, add/remove a familiar name before @, or change the visual
   styling. The original URL is inert text, not a clickable destination. Message
   choices modify urgency wording or styling without making the user type.
   Content changes use the real passive analyzer; styling sends no request.
   The original result remains unchanged, and late responses cannot replace a
   more recently selected choice.
2. If raw QR/screenshot/history input is unavailable, the activity clearly uses
   a known website name or a teaching example. It does not fabricate private
   image text or show an image-risk comparison from a synthetic example.
3. Cyber Investigator recognition advice now says what to watch for next time.
   Clue ranking names the leading recorded clue and explains its importance;
   protective-only results explicitly say there is no warning clue to rank.
   Definition, ranking and recognition answers are distinct at all three depths.
   Grounding, authoritative scores and allowed intent/action IDs are preserved.
4. Pattern to Notice is removed from shared results. Attack Anatomy remains.
5. Every valid owned result gets a Knowledge Check. If no reviewed evidence
   question fits, the screen first teaches a short safe-verification habit and
   asks about that habit. The reserved general question has empty evidence IDs,
   not invented detection evidence, and the backend grades it normally. Network
   or ownership failures remain honest errors rather than fake saved progress.
6. Recommendations use concrete evidence IDs before broad concepts: encoding
   -> URL Encoding; IDN -> Homoglyphs and IDNs; shortener -> Redirect Concepts;
   brand mismatch -> Lookalike Domains; address/HTTPS -> Domain Structure;
   password/code/payment/delivery/identity/pressure -> their relevant lessons.
   Only a genuinely unmatched topic uses the general safe-verification fallback.

## Files changed

- `frontend/.../results_experience/domain/guided_changes.dart` (new),
  `result_discovery.dart`, `presentation/result_input_comparison.dart`,
  `result_experience_view.dart` and their three focused test files.
- Backend education `evidence_questions.py`, `learning.py`, `schemas.py`,
  Investigator `engine.py` / `plain_language.py` and three regression test files.
- Assumptions, decisions, architecture, privacy, API contracts, testing and the
  prior clarity report. Pre-existing dirty documents/fixtures remain untouched.

## Verification

- 199 focused backend tests passed; 9 OpenAPI/fixture contract tests passed.
- 61 focused Flutter tests passed, including 320px/200% text/reduced motion,
  original-input changes, metadata preservation, stale-response handling,
  general teaching before a quiz, and all specific lesson IDs existing.
- Ruff lint/format, education mypy (43 source files), and Bandit passed.
- Flutter analysis initially reported three missing-brace style warnings; those
  were corrected without changing behavior. Final analysis/build recorded below.
- Existing Starlette/httpx deprecation and Bandit comment-token warnings only.
- No full ML, Android, release-coverage or human-accessibility recertification.

Commands (repository root, except Flutter commands from `frontend/`):

```powershell
.\.venv\Scripts\python.exe -m pytest backend/tests/test_learning_services.py backend/tests/test_education_api.py backend/tests/test_education_schemas.py backend/tests/test_investigator_v2_engine.py backend/tests/test_result_education_clarity.py backend/tests/test_investigator_v2_api.py backend/tests/test_investigator_v2_contracts.py backend/tests/test_screenshot_education_api.py backend/tests/test_result_experience_service.py backend/tests/test_result_experience_schemas.py backend/tests/test_result_experience_api.py -q --no-cov -p no:cacheprovider
.\.venv\Scripts\python.exe -m pytest backend/tests/test_contracts.py -q --no-cov -p no:cacheprovider
.\.venv\Scripts\python.exe -m ruff check backend/src/security_analyzer_v1/education backend/tests/test_education_schemas.py backend/tests/test_investigator_v2_engine.py backend/tests/test_learning_services.py
.\.venv\Scripts\python.exe -m ruff format backend/src/security_analyzer_v1/education backend/tests/test_learning_services.py backend/tests/test_education_schemas.py backend/tests/test_investigator_v2_engine.py
.\.venv\Scripts\python.exe -m mypy --config-file backend/pyproject.toml backend/src/security_analyzer_v1/education
.\.venv\Scripts\python.exe -m bandit -q -r backend/src/security_analyzer_v1/education
flutter test --no-pub test/result_input_comparison_test.dart test/result_discovery_test.dart test/result_experience_view_test.dart test/investigator_v2_test.dart test/analyzer_results_v2_integration_test.dart --reporter expanded
flutter analyze --no-pub
flutter build web --release --no-pub --no-web-resources-cdn --no-wasm-dry-run --output build/web-home-review --dart-define=API_BASE_URL=http://127.0.0.1:8000 --dart-define=ENABLE_ACCOUNT_SYSTEM=true --dart-define=ENABLE_V2_LEARNING_STUDIO=true --dart-define=ENABLE_INVESTIGATOR_V2=true
git diff --check
```

The SDK is `C:/Users/Rinay/Tools/flutter`. Dart format covered the changed files.
No new dependencies, migration, trained-model claim or provider call.

## Manual review

- Analyze `https://example.com/help`; choose Try a change and click its choices.
  There must be no editor. Original restores the exact submitted text.
- Ask “What should I watch for next time?” and “Which clue matters most?”;
  check that each directly answers its own question instead of repeating a definition.
- Analyze a URL containing `%20`; its recommendation should be URL Encoding.
- Analyze “Send your password now.”; the message activity uses that text, and
  the lesson concerns credential requests rather than a random general topic.
- Check How it works: no Pattern to Notice section. Open Quick check: a lesson
  recap precedes the question, including the general fallback on sparse evidence.
- Check narrow screen/keyboard interaction. Owner acceptance remains pending.

## Runtime boundary

The local backend was restarted with the existing ignored review helper; its
process-only secrets were regenerated without printing or saving them. Accounts
and saved history were not deleted. Old sessions may require sign-in again.
External AI, active inspection and screenshot mode remain disabled in this
review profile. Site/API use 127.0.0.1 consistently at ports 7357/8000. Existing
PostgreSQL/Mailpit stay in place. Services are left running for owner review.

## Final browser/build evidence

- Final Flutter analysis: no issues. Web release build: passed (90.1 seconds
  after the last label correction). Existing CupertinoIcons font warning remains;
  no new dependency was added to silence it.
- Browser review found the transformed preview still said "original link".
  Corrected it to "Your link/message with this change"; added assertions for
  transformed and restored labels. All 9 comparison tests passed again, then
  analysis and the Web build were rerun. This does not add 9 unique tests to the
  61-test focused-suite total above.
- Chrome actual UI, synthetic `https://example.com/help`: original shown exactly,
  no editing field in Try a change; HTTP choice called the real analyzer and
  showed the new unencrypted-connection clue. Domain Structure recommended.
- Chrome actual Investigator: "What should I watch for next time?" advised
  checking the website name, misspellings and a familiar name inside an unrelated
  address. "Which clue matters most?" separately explained that this result had
  no warning clue to rank and described the available HTTPS detail. Both response
  requests returned HTTP 200. No model/provider call was made.
- Chrome actual Quick check: HTTPS teaching was shown before the HTTPS question;
  the correct option was submitted and the server returned Correct (HTTP 200).
- After reloading the final build, synthetic SMS "Send your password now."
  recommended Credential Requests. The calmer-wording choice used "Send your
  password when you can.", displayed the corrected preview label, and retained
  High Risk / Moderate confidence and the password warning. Original result
  remained unchanged. How it works opened Attack Anatomy, without Pattern to
  Notice. Message analysis/comparison returned HTTP 200.
- The no-evidence general quiz, QR/history missing-original behavior, exact
  encoding/IDN/shortener lesson mappings, narrow-screen and reduced-motion paths
  were verified by focused tests, not claimed as newly human-approved or all
  individually browser-tested. Live screenshot mode was not enabled.
- In-app-browser screenshot capture was unavailable to the inspection tool;
  the browser verification above used Chrome. Local proof screenshots contain
  only the safe synthetic inputs (`output/guided-learning-review.jpg` and
  `output/guided-learning-next-time.jpg`), not private submissions.
- Test/build processes exited. Site PID 27112, backend PID 12444 and existing
  PostgreSQL/Mailpit proxy PID 24496 remain running on localhost for review.
  Ports: 7357, 8000, 45432, 48025 and 41025. No secrets were printed or saved.
- Detector/ML/OpenAPI tracked paths unchanged. Frozen V1 tag object and release
  commit verified unchanged. No RC/release tag created. Pre-existing dirty files
  and unrelated folders are excluded from this correction commit.

Owner review remains pending; automated/browser checks are not human acceptance.

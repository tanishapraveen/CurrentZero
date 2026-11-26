# Learning reliability and app-wide theme — October 17, 2026

Starting commit: `2939b52e758f4c10824bf3b7beae7a7fb6398f81` on
`codex/v2-development`. Scope is the owner's Investigator, Today You Learned,
Try a change and app-wide theme request. Human review remains pending.

## Causes and corrections

1. The Investigator permits six new requests per analysis per minute, plus
   existing longer-window limits. Reopening its result panel recreated its
   controller, and revisiting answers requested them again. The UI also reported
   a generic rate limit with a hard-coded 60-second retry even for longer limits.
   Visited panels now retain state; bounded in-memory guided-answer reuse avoids
   repeat requests. The backend reports the remaining fixed window and exposes
   Retry-After to the allowed frontend origins. A visible countdown respects it.
   Limits, CSRF, ownership, cookies and allowed origins were not weakened.
2. Today You Learned used the clue description. It now teaches a reusable habit
   or technical principle using the same exact evidence as the explanation.
   Live email verification additionally caught a delivery-information finding
   grouped under the broad credential topic. Exact-ID mappings now teach delivery
   verification rather than an unrelated password lesson; regression added.
3. "Make it official" was decorative styling. URL examples now change the real
   path; messages rewrite supported request phrases in context. Password/code,
   payment, delivery-information and link-opening requests have distinct edits.
   Links/email tokens are preserved. A nonmatching message gets a hypothetical
   support-team claim inside its body, not a UI heading. Existing real analyzers
   evaluate available original input. The original result remains immutable.
4. The homepage palette was local to home/results. Shared tokens, editorial
   cream openings and desktop top navigation now extend it to Learn, games,
   account, history, progress, preferences and History Lab's library. The layout
   takes cues from [Stripe](https://stripe.com), without copying its assets or
   text. Existing lesson/game/film scenes and their content remain unchanged.

## Changed files

- Backend: accounts/rate_limits.py, education/investigator_v2/api.py, main.py;
  test_investigator_retry_window.py (new), test_investigator_v2_api.py.
- Flutter core: design_system/app_components.dart, design_tokens.dart,
  navigation/app_shell.dart, network/analysis_api_client.dart, theme/app_theme.dart.
- Flutter feature views: accounts/account_page.dart and private_summary_pages.dart;
  history_lab/history_lab_page.dart; learning_studio/learning_game_pages.dart and
  learning_studio_page.dart; preferences/preferences_page.dart.
- Flutter teaching: education/application/investigator_v2_controller.dart;
  results_experience/domain/guided_changes.dart and result_discovery.dart;
  results_experience/presentation/result_experience_view.dart.
- Flutter tests: account_page_test.dart, investigator_v2_test.dart,
  result_discovery_test.dart, result_experience_view_test.dart,
  result_input_comparison_test.dart and url_analysis_page_test.dart.
- This report, ASSUMPTIONS.md, DECISIONS.md, PRIVACY.md and TESTING.md.

Pre-existing edits to KNOWN_LIMITATIONS.md and MANUAL_ACCEPTANCE.md, deleted
screenshot review fixtures and unrelated untracked projects are not part of this
change and are preserved.

## Automated verification

- Full Flutter suite: **527 passed**, including existing narrow/large-text,
  reduced-motion, lesson/game and authentication regressions. An earlier run had
  526 passes and one obsolete public-title expectation; that assertion was updated
  to the approved unversioned header and the full suite rerun successfully.
- Final email takeaway regression: discovery/result-view suite **43 passed**.
  This was run after the final exact-ID correction and overlaps the full suite.
- Focused backend/security/contract suite: **120 passed**; retry/CORS final file
  rerun **6 passed**. Existing Starlette/httpx deprecation warning remains.
- Ruff lint/format, focused mypy and Bandit: passed. Flutter analysis: no issues.
- Dart formatting and whitespace checks: passed. Final Web build/browser status
  recorded below. No new dependencies, migrations or provider calls.

Commands (Python at repository root; Flutter/Dart in frontend):

```powershell
.venv/Scripts/python.exe -m pytest backend/tests/test_investigator_retry_window.py backend/tests/test_account_security.py backend/tests/test_investigator_v2_api.py backend/tests/test_investigator_v2_engine.py backend/tests/test_result_education_clarity.py backend/tests/test_contracts.py -q --no-cov -p no:cacheprovider
.venv/Scripts/python.exe -m pytest backend/tests/test_investigator_retry_window.py -q --no-cov -p no:cacheprovider
.venv/Scripts/python.exe -m ruff check backend/src/security_analyzer_v1/accounts/rate_limits.py backend/src/security_analyzer_v1/education/investigator_v2/api.py backend/src/security_analyzer_v1/main.py backend/tests/test_investigator_retry_window.py backend/tests/test_investigator_v2_api.py
.venv/Scripts/python.exe -m ruff format --check backend/src/security_analyzer_v1/accounts/rate_limits.py backend/src/security_analyzer_v1/education/investigator_v2/api.py backend/src/security_analyzer_v1/main.py backend/tests/test_investigator_retry_window.py backend/tests/test_investigator_v2_api.py
.venv/Scripts/python.exe -m mypy backend/src/security_analyzer_v1/accounts/rate_limits.py backend/src/security_analyzer_v1/education/investigator_v2/api.py
.venv/Scripts/python.exe -m bandit -q backend/src/security_analyzer_v1/accounts/rate_limits.py backend/src/security_analyzer_v1/education/investigator_v2/api.py backend/src/security_analyzer_v1/main.py
flutter test --no-pub --reporter expanded
flutter test --no-pub --reporter expanded test/result_discovery_test.dart test/result_experience_view_test.dart
flutter analyze --no-pub
dart format --output=none --set-exit-if-changed <changed Dart files>
flutter build web --release --no-pub --no-web-resources-cdn --no-wasm-dry-run --output build/web-home-review --dart-define=API_BASE_URL=http://127.0.0.1:8000 --dart-define=ENABLE_ACCOUNT_SYSTEM=true --dart-define=ENABLE_V2_LEARNING_STUDIO=true --dart-define=ENABLE_INVESTIGATOR_V2=true
git diff --check
```

Flutter SDK: `C:/Users/Rinay/Tools/flutter`. A sandboxed backend-test attempt
stalled before running tests; its verified test processes were stopped and the
same scoped test command succeeded with the local runtime permission.

## Live-browser evidence and owner checks

- Real browser SMS: code-sharing request changed to formal account-verification
  wording inside the message. A fresh real analysis retained High Risk/Moderate
  confidence. Today You Learned taught why a sign-in code is an account key.
- Investigator's recognition and strongest-clue answers remained distinct.
  Reopening an already received answer and switching Ask -> Quick check -> Ask
  made zero additional response/session requests. The fresh backend log counted
  one session and two response requests, all successful, no 429 in that check.
- Review Learn, games, account, progress, history and preferences for the shared
  palette and simpler page openings. Desktop navigation moves to the top;
  small-screen navigation and large text remain available.
- Try a parcel request and a password/code request: their formal versions must
  differ, keep the supplied link, and not claim the sender became legitimate.
- On a URL, choose Add official-sounding words: the path changes, not its owner.
  All displayed suspect addresses remain inert, not destination links.
- True rate exhaustion remains possible. Tests verify the countdown blocks new
  calls while cached answers remain usable, then permits a deliberate retry.
  No automatic retry storm or broadened rate allowance is introduced.

## Limits and runtime

- English rule-based rewrites, not an LLM. Not every phrase has a specialized
  rewrite; a clearly hypothetical claim is the bounded fallback.
- QR/screenshot/history results without originals use labeled examples. Their
  shared teaching behavior is fixture-tested; live OCR is not enabled here.
- A browser viewport override failed screenshot capture and was reset. Actual
  review used the normal in-app viewport; automated tests cover narrow/large-text
  layouts. No new human accessibility approval is claimed.
- No full ML/Android/release audit was required or run for these focused changes.
  Detector rules, risk/confidence, API/result schemas, evidence, model/policy
  versions, approved research boundaries and the immutable V1 release stay intact.
- Backend restart uses the existing ignored local helper. Process-only session
  secrets change on restart, so an old browser login may require signing in again.
  No secret values or raw user submissions were printed or committed.
- API/site use 127.0.0.1 consistently (8000/7357). PostgreSQL and Mailpit retain
  their existing loopback-only bindings and data. Services remain up for review;
  no Docker reset, volume deletion or account deletion was performed.
- External AI, active inspection and screenshot analysis remain disabled in the
  local review profile. History Lab production remains paused.

## Final verification checkpoint

- Final Web release build passed in 80.0 seconds. The existing CupertinoIcons
  font-family warning remains; no new dependency was installed to hide it.
- Final Flutter analysis: no issues. Changed Dart formatting and git whitespace
  checks passed. Focused Python static checks passed with no findings.
- Final live email fixture: "Your package could not be delivered. Update info
  here: https://example.com/parcel" becomes "Your package could not be delivered.
  Please confirm your delivery details here: https://example.com/parcel". Real
  analysis retains High Risk / Moderate confidence and both delivery clues.
  The recap teaches checking the delivery company's known app/site. Delivery
  scams is the recommended shipped lesson, not a password lesson.
- Final Learn screen visibly shows the cream editorial opening, navy canvas,
  blue actions and preserved learning activities. Browser error log: empty.
  Proofs: `output/parcel-guided-change-20261017.jpg`,
  `output/learning-wording-review-20261017.jpg`,
  `output/learning-theme-review-20261017.jpg` (local, not committed).
- The URL-path rewrite and QR/screenshot missing-original behavior have focused
  automated coverage. The final live URL-comparison check was not completed;
  do not count it as browser acceptance. Live SMS and email checks are described
  above. Owner review of all surfaces remains pending.
- PostgreSQL and Mailpit are healthy with loopback-only ports. Backend 8000 and
  site 7357 remain listening on 127.0.0.1 for review. No pytest, Flutter test,
  flutter_tester or ChromeDriver process remains after verification.
- No release tag or V1 release change. Pre-existing dirty files remain outside
  these focused changes; the overall worktree is not claimed clean.

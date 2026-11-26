# Plain-language and lesson presentation review — October 17, 2026

Starting HEAD: `1500209` on `codex/v2-development`.
Scope: owner-approved wording cleanup and lesson theme. Human review is pending.

## What changed

- Shared result explanations and Attack Anatomy use shorter, concrete language
  about website names, account access, payments, personal details and QR codes.
  Possible goals remain conditional. The detector and evidence selection did not change.
- Cyber Investigator removes repeated boilerplate. Detailed answers add relevant
  recognition advice; Simple answers avoid engineering vocabulary. Recovery advice
  starts with an explicit "If" and gives a concrete next step. Legacy headings now
  also say Cyber Investigator, not AI Investigator.
- All 24 currently routed lessons use the homepage's navy/cream/blue visual frame.
  Reading surfaces have dark text on cream or blue, larger type and more spacing.
  The fallback player uses the same frame. Activities retain their own layouts,
  timing, character art, motion controls, keyboard behavior and completion gates.
- Lesson/workshop prose removes obvious metaphor disclaimers (including the
  bookshelf and metal-key comments), unhelpful definitions and repeated directions.
  Necessary explanations of host, website ownership, encoding and other concepts remain.
- Cleaned screenshot/link loading text, old game "synthetic" badges and the legacy
  general-recommendation footnote. Privacy controls and useful uncertainty remain.

Examples:

| Before | After |
| --- | --- |
| An independent official route | Open the company's app yourself or call a number you already know |
| Access-granting information | A password or sign-in code |
| This is a visual analogy. Real websites do not have bookshelves. | Start with example.org: it tells you which website the other parts belong to. |

## Boundaries

No new dependencies, providers, model calls, destination contact, migrations,
detector behavior, evidence/grounding rules, rate limits, CSRF, cookie settings,
account ownership, quiz answers, activity IDs, saved progress or release tags changed.
Frozen provider/research files and the immutable V1 tag were not modified.
Catalog synchronization remains reproducible with the existing digests.

The local screenshot-analysis flag remains disabled; its copy and result path
are tested with local fixtures, not represented as live OCR verification.
This is a broad copy pass, not a claim that every archived/frozen text artifact
was rewritten. Technical details remain available where users choose to open them.
History Lab films and their timed narration were not edited.

## Verification

- Focused backend/API/grounding tests: 188 passed after the final wording changes.
- Initial lesson/results Flutter tests: 97 passed.
- New readability and clue-presentation tests: 32 passed (overlap, not additional coverage).
- Final full Flutter suite, including the final form/progress cleanup: 532 passed.
- Flutter analysis passed. Final Dart format check: 22 changed/new files, zero changes.
- Final release Web build passed (61.8 seconds). The existing missing Cupertino
  icon-font warning remains; no dependency was added to conceal it.
- Ruff, mypy and Bandit scoped to the changed Python modules passed. Catalog parity passed.
- Final whitespace check passed. No test/build workers remained at handoff.

The first backend invocations referenced two nonexistent test filenames and did
not run tests. Corrected, verified file lists were used for the reported passing
suite. The initial full Flutter run had two obsolete copy assertions; the next
had one remaining legacy-home footnote assertion. They now assert the requested
new wording/absence, while keeping behavioral and security assertions intact.
One Flutter invocation used the repository root instead of frontend and exited
without running; this was corrected. These are disclosed command errors, not
passing tests. Existing Starlette/httpx deprecation warnings remain.

### Commands

From the repository root:

```powershell
.venv/Scripts/python.exe -m pytest backend/tests/test_investigator_v2_engine.py backend/tests/test_investigator_v2_api.py backend/tests/test_investigator_v2_contracts.py backend/tests/test_result_experience_service.py backend/tests/test_result_experience_schemas.py backend/tests/test_result_experience_api.py backend/tests/test_result_education_clarity.py backend/tests/test_screenshot_education_api.py backend/tests/test_education_api.py backend/tests/test_contracts.py -q --no-cov -p no:cacheprovider
.venv/Scripts/python.exe -m ruff check backend/src/security_analyzer_v1/education/investigator_v2/engine.py backend/src/security_analyzer_v1/education/investigator_v2/plain_language.py backend/src/security_analyzer_v1/experience/catalog.py backend/tests/test_investigator_v2_engine.py
.venv/Scripts/python.exe -m ruff format --check backend/src/security_analyzer_v1/education/investigator_v2/engine.py backend/src/security_analyzer_v1/education/investigator_v2/plain_language.py backend/src/security_analyzer_v1/experience/catalog.py backend/tests/test_investigator_v2_engine.py
.venv/Scripts/python.exe -m mypy backend/src/security_analyzer_v1/education/investigator_v2/engine.py backend/src/security_analyzer_v1/education/investigator_v2/plain_language.py backend/src/security_analyzer_v1/experience/catalog.py
.venv/Scripts/python.exe -m bandit -q backend/src/security_analyzer_v1/education/investigator_v2/engine.py backend/src/security_analyzer_v1/education/investigator_v2/plain_language.py backend/src/security_analyzer_v1/experience/catalog.py
.venv/Scripts/python.exe scripts/sync_learning_catalog.py --check
git diff --check
```

From frontend, using `C:/Users/Rinay/Tools/flutter/bin`:

```powershell
dart format --output=none --set-exit-if-changed <changed Dart files>
flutter test --no-pub --reporter expanded
flutter analyze --no-pub
flutter build web --release --no-pub --no-web-resources-cdn --no-wasm-dry-run --output build/web-home-review --dart-define=API_BASE_URL=http://127.0.0.1:8000 --dart-define=ENABLE_ACCOUNT_SYSTEM=true --dart-define=ENABLE_V2_LEARNING_STUDIO=true --dart-define=ENABLE_INVESTIGATOR_V2=true
```

### Owner review

1. Open a URL result and an email/SMS result. Compare Next steps, How it works,
   and the Cyber Investigator's Simple/Detailed answers for clarity and relevance.
2. Open URL encoding, Suspicious URLs and Domain structure. Check the new visual
   frame, then continue into the existing activities. Definitions should teach;
   captions should not explain that illustrations are pretend.
3. Check a lesson on a narrow screen or with enlarged text. Back/Continue, motion
   controls and quiz feedback should remain usable.

No new human acceptance, competition readiness or release-wide audit is claimed.
Pre-existing changes to KNOWN_LIMITATIONS.md, MANUAL_ACCEPTANCE.md, deleted
screenshot review images and unrelated untracked projects are preserved/excluded.

## Changed-file inventory

- Backend: education/investigator_v2/engine.py and plain_language.py;
  experience/catalog.py; tests/test_investigator_v2_engine.py.
- Lesson presentation: new lesson_heading.dart; anchor_lesson_player.dart,
  anchor_lesson_plans.dart, prototype_lesson_player.dart,
  standard_lesson_player.dart, standard_lesson_visual_story.dart,
  learning_component_view.dart, learning_game_scenes.dart;
  closure/closure_lesson_player.dart, lesson_plans.dart and lesson_workshops.dart.
- Other Flutter presentation: education/education_experience.dart,
  home/home_page.dart, message_analysis/message_analysis_page.dart,
  qr_analysis/qr_analysis_page.dart, screenshot_analysis/screenshot_analysis_page.dart,
  url_analysis/url_analysis_page.dart; results_experience/domain/result_discovery.dart.
- Flutter tests: new lesson_readability_test.dart; closure_lessons_test.dart,
  result_discovery_test.dart and home_page_test.dart.
- Documentation: this report, ASSUMPTIONS.md, DECISIONS.md and TESTING.md.

## Live-browser observations

Browser verification used the existing in-app tab and real local backend at
127.0.0.1:8000, with the built Flutter app at 127.0.0.1:7357.

- Domain structure: readable cream introduction; all four address parts produce
  their own explanation; Continue remains locked until every part is explored.
  The bookshelf disclaimer is absent. Website, subdomain and path teaching remains.
- URL encoding: cream masthead and teaching card; preserved approved primer and
  interactive lesson. Suspicious URLs: same visual frame around its distinct game-like lesson.
- URL `https://example.com/help`: real analysis completed, Low Risk / Low confidence.
  HTTPS explanation describes information being scrambled during travel. The
  next-time question advises checking the website name and misspellings rather
  than merely repeating that definition.
- Synthetic SMS asking for a school password and verification code: High Risk /
  Moderate confidence. Next action is plain language. Attack Anatomy describes
  habit, possible password capture and reuse across accounts, with conditional wording.
- Browser console: no errors observed during these checks.
- Screenshots: ignored local review files in tmp/readability-review (URL-encoding
  intro, live SMS Anatomy and domain-structure-final.png). No submitted personal
  content used. After the final rebuild/restart, a fresh URL analysis also
  confirmed the simplified form and Investigator uncertainty wording, and the
  Domain structure page confirmed its final blue progress bar and updated intro.

QR, email and screenshot shared-copy paths are covered by automated fixtures/API
tests; separate live uploads and live email were not repeated in this pass.
The local API was restarted with the existing helper and unchanged feature flags;
temporary browser sessions reset, but accounts and stored history were not removed.
PostgreSQL and Mailpit remained healthy, localhost-only. Services are kept running
for owner review; no matching pytest, Flutter test/build/analyze, mypy or Bandit
worker remained at handoff. Backend health returned HTTP 200 after the final
restart. The review tab is left on Domain structure.

## Checkpoint

Backend copy/test commit: `2447510` (Simplify grounded detector explanations and
action wording). The following focused frontend/documentation commit contains
the lesson theme and remaining display-copy changes. Unrelated pre-existing
modifications, fixture deletions and untracked projects are not staged.

The immutable V1 tag remains object `ac3b4a69d4961a1ce453d8745c24280f6a65972f`,
targeting `cf2c5ea716eac4341a9c382b0a95c600369c5d3c`.

## Follow-up: original input and visible takeaway

Owner requested that every clue scene identify the input instead of elevating an
extracted registered domain. Starting checkpoint: `f47a3fb`.

- Shared URL/email/SMS scenes display the existing submitted text above clues.
  Upload scenes identify the selected QR/screenshot filename. No raw-image
  retention was added; controller tests still assert immediate zeroing of bytes.
- The website name is revealed in the selected registered-domain clue, never
  used as a substitute for the original input. Inputs remain non-clickable.
- Today You Learned is a distinct yellow card with navy text, larger heading
  and body text, and a lightbulb icon. Takeaway selection is unchanged.
- Old/history results do not contain original private input. They explicitly
  show it as unavailable rather than reconstructing or fabricating it.

Changed files: shared result_experience_view.dart/result_discovery_widgets.dart;
QR and screenshot controllers/pages; result_discovery_test.dart,
result_experience_view_test.dart, qr_message_page_test.dart and
screenshot_analysis_test.dart; these review/assumption/decision/privacy/testing notes.
No backend, API, detector, network policy, provider, research or catalog changes.

Focused tests: 59 passed. An initial new test used a nonexistent viewport setter;
it was corrected to the supported property before the passing run. File searches
also had a Windows glob and nonexistent test-file lookup error; neither changed
files. Full-suite/static/build/browser follow-up is recorded at handoff below.

Commands from frontend:

```powershell
flutter test --no-pub test/result_discovery_test.dart test/result_experience_view_test.dart test/qr_message_page_test.dart test/screenshot_analysis_test.dart --reporter expanded
flutter test --no-pub --reporter expanded
flutter analyze --no-pub
flutter build web --release --no-pub --no-web-resources-cdn --no-wasm-dry-run --output build/web-home-review --dart-define=API_BASE_URL=http://127.0.0.1:8000 --dart-define=ENABLE_ACCOUNT_SYSTEM=true --dart-define=ENABLE_V2_LEARNING_STUDIO=true --dart-define=ENABLE_INVESTIGATOR_V2=true
```

Manual review: paste a link into the local detector (do not navigate to it).
Check that Your link shows the complete submitted link. Switch between clues:
the original stays put, while Main website name appears only in its clue detail.
Repeat with an email/SMS and an uploaded image; check the yellow learning card.
Saved results without raw input must not present an extracted domain as original.

Final follow-up verification:

- Full Flutter suite: **540 passed**. Focused 59-test run overlaps that total.
- Flutter analysis: no issues (64.6 seconds). Formatting: 10 files, zero changes.
- Release Web build: passed (90.5 seconds); existing Cupertino icon-font warning.
- Real local browser: the owner's link was pasted into the passive analyzer,
  never opened as a destination. Your link showed the complete submission;
  switching to the website-name clue revealed example.com below the buttons.
  Yellow Today You Learned card was visible with its existing grounded takeaway.
- A synthetic school-account SMS also showed its exact submitted message above
  the clues. Console errors: none observed. Email/QR/screenshot variants were
  verified with widget/controller tests, not separate live uploads in this pass.
- Browser proof: ignored local files in tmp/input-preview-review. The final tab
  remains on the owner's link result. Local API health: HTTP 200. Backend flags
  for active inspection, external AI and screenshot OCR remain false.
- No backend restart or credential change was needed. The existing local services
  remain available for review; test/build processes finished. Pre-existing dirty
  documentation, deleted image fixtures and unrelated projects remain untouched.

This focused follow-up is ready for owner review, not a release-wide reapproval.

## Follow-up: beginners of every age — October 17, 2026

Owner feedback identified child-directed language in Incident Response and other
lessons. Starting checkpoint: `7ede802`. The learner may be a child, adult or
senior; clear language should not assume an age or require an adult intermediary.

Changes:

- Reworded lesson guidance about passwords, codes, payments, deliveries, privacy,
  verification, screenshots, links, networks and incident response. Actions now
  name the real app, organization, known contact or appropriate support team.
- Incident Response distinguishes personal devices from school/work devices,
  retains concrete password/payment recovery advice and avoids blame.
- Its interactive help sequence and animation description use the school
  technology team, consistent with Maya's existing fictional school story.
- No animations, catalog/scoring IDs, completion versions, backend, detector,
  provider, privacy, authentication or historical research data changed.

Files: `lesson_plans.dart`, `lesson_workshops.dart`, `lesson_readability_test.dart`,
`closure_lessons_test.dart`, plus these review/assumption/decision/testing notes.
Existing dirty limitation/acceptance documents and deleted fixtures are untouched.

Checks: **50 focused Flutter tests passed**. They cover all 17 closure lessons,
responsive large-text layouts, activity order, keyboard access and completion.
New assertions preserve meaningful recovery advice while rejecting age-based
learner assumptions. No backend/ML tests are needed for this copy-only change.

Commands (from frontend; installed Flutter/Dart executables):

```powershell
dart format lib/features/learning_studio/presentation/closure/lesson_plans.dart lib/features/learning_studio/presentation/closure/lesson_workshops.dart test/lesson_readability_test.dart test/closure_lessons_test.dart
flutter test --no-pub test/lesson_readability_test.dart test/closure_lessons_test.dart --reporter expanded
flutter analyze --no-pub
flutter build web --release --no-pub --no-web-resources-cdn --no-wasm-dry-run --output build/web-home-review --dart-define=API_BASE_URL=http://127.0.0.1:8000 --dart-define=ENABLE_ACCOUNT_SYSTEM=true --dart-define=ENABLE_V2_LEARNING_STUDIO=true --dart-define=ENABLE_INVESTIGATOR_V2=true
```

Manual review: open Incident Response. Read its second chapter, try the three-step
help activity (including an out-of-order choice), then read Different mistakes
need different help. Check that the advice covers personal and school/work
devices without treating the learner as a child. Sample Passwords, Payments and
Safe Verification for the same tone. School stories remain examples. Human
acceptance of this wording and any broader game-copy review remain separate.

Final verification:

- Flutter analysis: no issues (58.3 seconds). Formatting: four files, zero
  outstanding changes. Scoped whitespace check passed.
- Release Web build: passed (93.6 seconds). Existing missing Cupertino icon-font
  warning remains; no dependency changes were introduced.
- Actual browser: reloaded the built app, read the revised second and fourth
  Incident Response chapters, tried an out-of-order recovery step, then completed
  stop/tell/follow. Continue unlocked only after the sequence. The scene caption
  identifies a school technology staff member. No browser console errors seen.
- Proof: ignored `tmp/age-inclusive-review/incident-response.png`. The review tab
  remains on the corrected fourth chapter. Other lesson copy was checked through
  source review and the all-closure lesson tests, not 17 separate browser runs.
- Existing local services remain running for owner review. Test, analysis and
  build commands finished; no Dart/Flutter test/build worker remained at the
  process check. No API restart, account change or secret inspection was needed.
- No placeholders or mocks were added to the product. This focused copy pass
  does not claim a full release audit or human acceptance. Existing unrelated
  working-tree changes are preserved.

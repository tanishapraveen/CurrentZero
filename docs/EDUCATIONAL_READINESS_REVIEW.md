# Educational readiness review — 2026-10-17

## Outcome and scope

Flashcards are removed from the current app experience. The Learn hub has no
flashcard entry, old flashcard bookmarks display the Learn hub, and historical
inline flashcard components are neither rendered nor counted as lesson steps.
Catalog parsing, historical records, account data and existing progress are
preserved. No database migration or detector/scoring change was made.

The educational review found concrete issues worth correcting before submission.
This is **not an all-features-passed or human-acceptance declaration**. Each main
feature area was inspected, with representative browser journeys and automated
coverage; not every scenario, answer branch, device or account state was manually
replayed. Only the flashcard removal was implemented. The findings below remain
proposals for owner review.

Starting commit: `f880108` on `codex/v2-development`. The V1 release is untouched.

## Prioritized educational findings

### 1. Some game questions give away the answer — fix before submission

**Observed in the browser:** Phish or Legit asks, “How would you classify this
authored safe reference?” before the learner answers. The club-room-change
example was classified correctly without needing its clues. Eight benign cases
in the game catalog use this prompt.

**Why it matters:** Success can reflect reading the label rather than recognizing
independent confirmation and the absence of a sensitive request.

**Proposed correction:** Use a neutral prompt for both classifications. Keep the
explanation after the answer. Review every round for labels that reveal its key.

Evidence: `frontend/assets/learning/v2/games.v1.snapshot.json`, prompts beginning
at line 727; local screenshot `tmp/education-review/game-answer-hint.png`.

### 2. URL Detective omits the reference needed to answer — fix before submission

**Observed in the browser:** “Which deserves more caution?” compares
`https://account.school.example.invalid` with
`https://school-login.invalid/account`. It asks which domain does not match the
school's brand claim, but does not first establish the school's real address.
Choosing the second option produces a correct answer.

**Why it matters:** Both are unfamiliar synthetic addresses. The learner cannot
establish ownership from a school-sounding name alone. The exercise rewards
guessing the author's intended address.

**Proposed correction:** Supply a known reference, such as “Your school normally
uses example.invalid,” then ask the learner to compare. Explain the meaningful
part of each address. Do not teach that a synthetic suffix is itself a warning.

Evidence: game catalog comparison around lines 2015–2029; local screenshot
`tmp/education-review/url-comparison-context.png`.

### 3. A detector's follow-up teaching can drift away from the submitted situation

**Observed in the browser:** The USPS/incomplete-address/`bit.ly` message now
returns High Risk with Moderate confidence, and finds delivery pressure. But its
Safer Example says that “Example Service support” will not ask for a password or
verification code, although the submitted message asks for delivery information.
Its suggested lesson is Suspicious URLs rather than the available delivery-scam
lesson. The general URL lesson is relevant, but not the closest match here.

**Why it matters:** The learner has to translate a generic password example back
into a package-address problem. This weakens the connection between detection,
explanation and practice.

**Proposed correction:** Prioritize the detected delivery concept and use a
delivery-specific contrast: check the order in the carrier's known app instead
of updating details through an unexpected text. Audit analogous credential,
payment, QR and identity-request cases. Keep the result's actual evidence as the
source; do not fabricate details to personalize an example.

### 4. Some explanations still use system language instead of teaching language

**Observed in the browser:** The delivery message's top clue says “A linked
destination requires caution,” with “At least one analyzed link produced a
Caution passive result” and “1 analyzed URL result(s).” The overall result is
High Risk. A benign email exposes “0 sensitive-action rule matches.” A successful
bank-story ending says “Ending the pressure and changing channels restores
control of the verification.”

**Why it matters:** A beginner has to decode internal terminology and reconcile
the link's Caution label with the message's High Risk label without an immediate
plain explanation.

**Proposed correction:** Explain the observation and its consequence directly:
“This short link hides the website you would reach. The message also pressures
you to update delivery details.” For the story: “You ended the call and used the
number on your bank card, so the caller could no longer guide your next move.”
Preserve the underlying classifications; this is a presentation issue.

### 5. Child-directed guidance remains in games

**Observed in the browser:** The bank scene in Spot the Red Flags tells the
learner to “Ask a trusted adult” to open the bank app or call the card number.
Other game-catalog feedback uses the same audience assumption.

**Why it matters:** Adults and seniors can interpret this as an app meant only
for children. The lesson-specific age-inclusive correction did not cover games.

**Proposed correction:** Give the action directly, with optional help from
someone trusted. Keep school characters where they belong to a story, not as
assumptions about the person learning.

### 6. Completion and understanding are not sufficiently distinguished

**Observed in the browser:** In Incident response basics, a deliberately wrong
answer received a helpful correction, then enabled Complete lesson. There was
an Explore the lesson again option, but no immediate second application question.
The lesson could be marked completed after that wrong answer.

**Source-confirmed:** The Learn hub's “Strong” skill label depends on completed
lesson count, not demonstrated accuracy (`learning_studio_page.dart`,
`_SkillStatusRow`). This review did not complete an entire path in the browser.

Several catalog quizzes use very implausible distractors, such as running more
files after a suspicious download, turning up brightness before scanning a QR,
or giving every guest administrator access. The Incident response quiz also
repeats the just-taught school-laptop situation under “Take the idea somewhere
new.” The detector's domain quiz contrasts the correct main-name comparison
with a logo and link length.

**Why it matters:** Completion and easy multiple-choice success can exaggerate
how well the learner can apply the idea independently.

**Proposed correction:** Keep a welcoming completion flow, but label completion
as completion. Offer a short, different follow-up situation after a wrong answer.
Use plausible alternatives and explanations of why each is weaker. Reserve
mastery-like labels for actual evidence of understanding; do not simply force
repeated guessing until the correct answer is selected.

### 7. QR results could make the decoded destination easier to find — lower priority

**Observed in the browser:** Uploading `qr_url_example_com.png` shows the original
filename and HTTPS/domain clues. The complete decoded destination is not
immediately prominent beside the uploaded-image identity.

**Proposed correction:** Keep the original-input header, but add a clearly
labelled, non-clickable “Website inside this code” preview when safely available.
Do not reconstruct a full URL from partial saved evidence or retain private data.

## What worked well in this review

- High- and Low-Risk URL results kept risk and confidence separate. The low-risk
  HTTPS explanation clearly said encryption does not prove honesty.
- Cyber Investigator answered “What should I watch for next time?” with specific
  advice about comparing the real website name, not an unrelated HTTPS answer.
- Try a Change used the original URL and introduced an `@` clue through real
  reanalysis. The SMS formal-wording option rewrote the request, not just a title.
- Low-risk results did not show a Safer Example, and had a Knowledge Check.
- Spot the Red Flags accepted two selected clues, explained them and offered the
  next example without an extra explanation screen.
- What Would You Do let a learner recover from a less-safe first decision. The
  ending followed two choices rather than revealing every verdict immediately.
- The incident-response lesson directly taught personal versus managed-device
  actions. Its ordering activity corrected an out-of-order choice helpfully.
- History Lab playback, pause, visible captions and transcript expansion worked.
  Audio quality was not newly evaluated; playback was muted during this review.
- The homepage mini-question gave a clear explanation of the deadline clue.

## Coverage and limitations

| Area | Actual browser coverage | Additional coverage / gap |
| --- | --- | --- |
| Home and navigation | Entry points, mini-question feedback, sign-in navigation | Full Flutter suite |
| URL | `https://example.com/help` and `https://paypal-login.example.com/verify`; result, clues, actions, Investigator, Knowledge Check, Try a Change, lesson recommendation | No destination was opened; backend unit/service tests |
| SMS | Synthetic USPS address-update text with bare `bit.ly`; result and teaching tools | Backend message tests; not every linguistic variation |
| Email | Benign library book-club message; result and takeaway | Backend message tests; no real private messages |
| QR | Uploaded safe `qr_url_example_com.png`; decoded URL result | QR service tests; no fresh camera-capture test |
| Screenshot | Opened route; it reports feature disabled in this running build | Screenshot service/widget tests passed; **no fresh live OCR verification** |
| Learn | Hub, legacy flashcard bookmark, current incident-response lesson through activity, wrong-answer feedback and completion | Catalog/source review and Flutter tests cover all 24 lesson definitions/players; not all 24 newly replayed manually |
| Phish or Legit | One untimed round through classification and explanation | Other rounds/timed logic covered by tests; no full timed session manually replayed |
| Spot the Red Flags | Bank case, expanded controls, two selected clues, feedback | Other scenes/variants automated, not all manually replayed |
| URL Detective | One two-address comparison and answer | Catalog and automated coverage for other exercises |
| What Would You Do | Bank story, skip, two decisions, recovery branch, success ending | Other branches/animations not all manually replayed |
| History Lab | Film playback progressed to 2:47; pause, captions, expanded transcript | Not a fresh full-film audio sync or all-chapter audit |
| Account | Sign-in page opens; no real credentials entered | Isolated PostgreSQL account integration tests; no fresh signed-in browser journey |
| Progress/history | Guest states and sign-in entry | Isolated persistence/ownership tests, with one stale-fixture failure below |
| Preferences | Display/motion controls inspected | Automated preference tests; user's settings not reset |
| Flashcard retirement | Hub and old deck URL show no flashcards | New routing, hidden-component and skipped-step regressions |

The first URL submission temporarily showed an unavailable/retry result; retry
succeeded without a service restart. The correct health route remained
`/api/v1/health`. This does not establish a persistent analyzer outage or its cause.

This is not a fresh phone/tablet, installed Android, screen-reader, all-keyboard,
password-reset-mail, deletion or competition-package acceptance pass. Existing
automated coverage does not replace those human checks.

## Automated results

- Final full Flutter suite: **544 passed** (67 seconds).
- Focused flashcard/navigation/learning regression run: **44 passed** (15 seconds;
  included in the full total, not extra distinct tests).
- Flutter analysis: **no issues**. Dart formatting and whitespace checks passed.
- Web release build: **passed** (46.6 seconds). Existing missing Cupertino font
  warning remains; no font/dependency change was made.
- Focused backend detector/education suite: **273 passed** (16.22 seconds).
- Isolated PostgreSQL account + learning-progress suite: **20 passed, 1 failed**
  (22.47 seconds). The failing test expects obsolete answer ID `request` to be
  correct for `phishing_basics_check`; the current catalog's correct ID is
  `service`. It also submits obsolete ID `logo` as its wrong answer. This is not
  evidence that a current visible answer is misgraded. The test stops before
  its later XP assertions, so those assertions were not verified by this run.
  The fixture was not silently updated to manufacture a green report.
- Existing Starlette/httpx deprecation and pytest-cache permission warnings were
  observed. They did not prevent the other backend tests from running.

No full release gate, new ML evaluation, external provider call, dataset access,
empirical promotion, active destination inspection or security-policy change.

### Commands

Run Flutter commands in `frontend/`; Python commands in the repository root:

```powershell
& C:/Users/Rinay/Tools/flutter/bin/flutter.bat test --no-pub --reporter expanded
& C:/Users/Rinay/Tools/flutter/bin/flutter.bat test --no-pub test/learning_studio_test.dart test/app_navigation_test.dart test/learning_studio_anchor_redesign_test.dart --reporter expanded
& C:/Users/Rinay/Tools/flutter/bin/flutter.bat analyze --no-pub
& C:/Users/Rinay/Tools/flutter/bin/flutter.bat build web --release --no-pub --no-web-resources-cdn --no-wasm-dry-run --output build/web-home-review --dart-define=API_BASE_URL=http://127.0.0.1:8000 --dart-define=ENABLE_ACCOUNT_SYSTEM=true --dart-define=ENABLE_V2_LEARNING_STUDIO=true --dart-define=ENABLE_INVESTIGATOR_V2=true
./.venv/Scripts/python.exe -m pytest --no-cov backend/tests/test_result_education_clarity.py backend/tests/test_learning_services.py backend/tests/test_learning_studio_catalog.py backend/tests/test_learning_game_catalog.py backend/tests/test_investigator_v2_engine.py backend/tests/test_investigator_v2_api.py backend/tests/test_education_api.py backend/tests/test_url_service.py backend/tests/test_message_service.py backend/tests/test_qr_service.py backend/tests/test_screenshot_service.py -q
./.venv/Scripts/python.exe scripts/run_postgres_tests.py tests/integration/test_account_api.py tests/integration/test_learning_studio_progress.py --no-cov -q
git diff --check
```

Formatting verification uses `dart format --output=none --set-exit-if-changed`
with the eight changed Dart files listed below. Logs and screenshots are local
ignored artifacts under `tmp/education-review*`, not public user-data captures.

## Files changed and preservation

- `frontend/lib/core/navigation/app_route.dart`
- `frontend/lib/core/navigation/app_shell.dart`
- `frontend/lib/features/learning_studio/presentation/learning_component_view.dart`
- `frontend/lib/features/learning_studio/presentation/learning_studio_page.dart`
- `frontend/lib/features/learning_studio/presentation/standard_lesson_player.dart`
- `frontend/test/app_navigation_test.dart`
- `frontend/test/learning_studio_anchor_redesign_test.dart`
- `frontend/test/learning_studio_test.dart`
- This report, `ASSUMPTIONS.md`, `DECISIONS.md`, `TESTING.md`

Existing unrelated changes in `KNOWN_LIMITATIONS.md`, `MANUAL_ACCEPTANCE.md`, six
missing screenshot fixtures and unrelated untracked project directories were
preserved and excluded from the focused commit. Known limitations from this
review are recorded here rather than overwriting those existing document edits.

No retained historical flashcard data or account progress was deleted. Removed
presentation code remains recoverable from Git. No secrets were printed, and
only synthetic test inputs were submitted. The isolated test database is removed
by the established test helper; the user's development database is preserved.

## Manual review and submission sequence

1. Reload the local app. In Learn, verify Practice and Explore offers games and
   History Lab, not flashcards. Open an old flashcard bookmark and verify it shows
   Learn. Open a lesson and check that there is no empty flashcard step.
2. Review findings 1–6 with the supplied examples before approving a small
   educational correction pass. Do not reopen approved visuals without a reason.
3. After corrections, ask several first-time learners of different ages to use
   one detector, complete a lesson and play a game without coaching. Ask them to
   explain the clue and a safe next action in their own words, then give a new
   example. Record misunderstandings rather than only completion rates.
4. Recheck screenshot analysis in its approved enabled configuration, and run a
   fresh signed-in browser flow covering saved analyses, learning progress and
   return visits. Repair the stale integration fixture and rerun that suite.
5. Once those checks pass, freeze the build, verify the exact submission package
   on another device, and prepare a short demonstration of Detect → Explain →
   Practice → Remember. Do not add another feature just to fill the remaining time.

## Local service state

The existing Web preview on 7357, backend on 8000, and healthy localhost-only
PostgreSQL/Mailpit containers remain running for the owner's review. No service
restart, account reset or Docker configuration change was needed. The History
Lab film was paused and test workers completed. The app is left on Learn.

## Approved correction pass — 2026-10-17

Owner approval followed this review. This section supersedes the six open
implementation proposals above; it does not retroactively change their observed
evidence or claim new human acceptance. Starting commit: `756be519`.

### Corrections delivered

1. All 24 Phish or Legit cases share the neutral question “How would you classify
   this message?” Benign examples no longer identify themselves in that prompt.
2. URL Detective's school comparison now supplies `example.invalid` as the known
   address. Feedback explains both choices against that reference.
3. Lesson selection continues past a general link finding to specific suspicious
   evidence. The delivery example selects Delivery Scams. Safer examples match
   detected delivery, code, password, payment and personal-information requests;
   screenshot message evidence uses the same mapping. These are authored
   contrasts, not generated personal messages or verified sender statements.
4. Aggregate link clues use plain language, distinguish the link from the overall
   message result and omit internal rule counts. Bank/friend-payment story
   endings explain concrete actions. Underlying detector evidence is preserved.
5. Games no longer instruct a presumed child to find a “trusted adult”; guidance
   names the bank, support team or person involved and a separate way to check.
6. Targeted lesson/check distractors were improved, including incident response,
   passwords, QR, encoding, redirects, network security and brand mismatch.
   Closure-lesson reminders are optional, behind “Need a reminder?” Each of the
   24 lessons has a different optional follow-up after a missed final check.
   Follow-ups are unscored and cannot overwrite the recorded response or block
   completion. The completion-based skill label is now “Completed,” not “Strong.”

The stale PostgreSQL test now uses the existing current correct/wrong answer IDs
`service`/`button`. Its original XP and replay assertions are unchanged and pass.
No score key, classifier, result/API version, authentication control, animation,
existing completion version, saved account or historical record was changed.
Catalog digests and both bundled snapshots were regenerated together.

### Final automated verification

- Full Flutter suite: **550 passed** (75 seconds). Additional tests added inside
  existing custom-player regressions then passed **19/19**. Final follow-up copy
  and narrow-screen/200%-text checks passed **14/14**. These overlap the full
  suite; do not add them together as distinct test counts.
- Detector/education backend regression suite: **339 passed** (26.42 seconds).
- Isolated PostgreSQL accounts/learning-progress suite: **21 passed** (15.79
  seconds); migrations reached head, disposable database removed by the helper.
- Flutter analysis: **no issues**. Dart formatting: **15 files unchanged**;
  Python formatting: **6 files unchanged**. Ruff, targeted mypy (8 source files),
  Bandit, catalog digest parity and whitespace checks passed.
- Final Web release build: **passed**, 56.0 seconds. Existing missing Cupertino
  font warning and Starlette/httpx deprecation remain; no dependency change.

Earlier development runs exposed two test inputs that did not match the existing
payment rule, a widget test that scrolled past its target, a type-inference name
collision and two import-order warnings. These were corrected without changing
detector rules or thresholds. A sandbox-limited backend run was stopped and
rerun with localhost access. No failed run is counted as a pass.

### Commands and files

The full command list below supplements the preceding review commands. Commands
run from the repository root unless stated otherwise:

```powershell
./.venv/Scripts/python.exe scripts/sync_learning_catalog.py
./.venv/Scripts/python.exe scripts/sync_learning_catalog.py --check
./.venv/Scripts/python.exe -m pytest --no-cov backend/tests/test_result_experience_service.py backend/tests/test_result_experience_api.py backend/tests/test_result_education_clarity.py backend/tests/test_learning_game_catalog.py backend/tests/test_learning_studio_catalog.py backend/tests/test_learning_services.py backend/tests/test_investigator_v2_engine.py backend/tests/test_investigator_v2_api.py backend/tests/test_education_api.py backend/tests/test_url_service.py backend/tests/test_message_service.py backend/tests/test_qr_service.py backend/tests/test_screenshot_service.py -q -o cache_dir=tmp/pytest-education-fixes
./.venv/Scripts/python.exe scripts/run_postgres_tests.py tests/integration/test_account_api.py tests/integration/test_learning_studio_progress.py --no-cov -q -o cache_dir=../tmp/pytest-education-integration
./.venv/Scripts/python.exe -m ruff check backend/src/security_analyzer_v1/experience backend/src/security_analyzer_v1/education/evidence_questions.py backend/tests/test_result_experience_service.py backend/tests/test_learning_game_catalog.py backend/tests/integration/test_learning_studio_progress.py
./.venv/Scripts/python.exe -m mypy --config-file backend/pyproject.toml -p security_analyzer_v1.experience -m security_analyzer_v1.education.evidence_questions
./.venv/Scripts/python.exe -m bandit -q -r backend/src/security_analyzer_v1/experience backend/src/security_analyzer_v1/education/evidence_questions.py
# In frontend/:
& C:/Users/Rinay/Tools/flutter/bin/flutter.bat test --no-pub --reporter expanded
& C:/Users/Rinay/Tools/flutter/bin/flutter.bat test --no-pub test/learning_studio_anchor_redesign_test.dart test/prototype_lessons_test.dart --reporter expanded
& C:/Users/Rinay/Tools/flutter/bin/flutter.bat test --no-pub test/learning_studio_test.dart --reporter expanded
& C:/Users/Rinay/Tools/flutter/bin/flutter.bat analyze --no-pub
& C:/Users/Rinay/Tools/flutter/bin/flutter.bat build web --release --no-pub --no-web-resources-cdn --no-wasm-dry-run --output build/web-home-review --dart-define=API_BASE_URL=http://127.0.0.1:8000 --dart-define=ENABLE_ACCOUNT_SYSTEM=true --dart-define=ENABLE_V2_LEARNING_STUDIO=true --dart-define=ENABLE_INVESTIGATOR_V2=true
```

Formatting checks use `dart format --output=none --set-exit-if-changed` on the
changed Dart files, and `ruff format --check` on the six changed Python files.
Run `git diff --check` before committing. Local logs: `tmp/education-*`.

Changed groups: backend `experience/service.py`, new `experience/safer_examples.py`,
`education/evidence_questions.py`; canonical lesson/game JSON and four generated
snapshots/two digests; frontend discovery wording/recommendations, clue rendering,
learning models, hub, component/closure/anchor/prototype players and new
`lesson_follow_up.dart`; eight regression files; assumptions, decisions, testing
and this report. Unrelated dirty files listed above remain excluded.

### Remaining acceptance boundary

These are focused corrections, not proof that every learner now understands the
app. Have first-time learners explain a clue and choose a next step without
coaching, then try a new example. No broad rewrite, adaptive curriculum, external
AI call, ML/private-data access or active destination contact was added. The
disabled screenshot profile and previously listed device/screen-reader/full
signed-in-browser checks still require their separate acceptance pass.

Cyber Detective is only a proposed name; no rename or availability check occurred.

### Browser verification and handoff

- Submitted the synthetic USPS/incomplete-address/short-link SMS through the
  running Flutter app. It still returns High Risk / Moderate confidence. Its
  general-link clue is now plain-language; no internal URL count is shown.
- Expanded Compare an Example: the contrast concerns delivery/address/payment,
  not an unrelated password. The recommendation says Delivery Scams; clicking it
  opens `/learn/lesson/delivery_scams`.
- Started Phish or Legit in untimed mode: Club Room Change now asks the neutral
  classification question. Replayed four Advanced URL Detective answers; the
  modified school-reference case is Beginner content and was verified by the
  catalog regression rather than claimed as a new browser observation.
- Replayed Incident Response's teaching and ordered activity through its check.
  The reminder starts collapsed. Deliberately chose delete-and-wait: explanatory
  feedback appeared with Try a Different Example. The new password-exposure
  question accepted the correct action, gave distinct feedback, and left the
  original wrong radio choice locked and unchanged. Completion remained optional.
- Screenshot evidence: `tmp/education-fixes/delivery-lesson.png`,
  `delivery-example.png`, `neutral-game-question.png`, `optional-follow-up.png`.
  These contain only synthetic scenarios and guest-session activity.

Manual owner review: repeat that delivery example, check the school comparison
in Beginner URL Detective, and try one missed check in a lesson. Confirm the
wording makes sense without coaching. Human acceptance remains pending.

The local review backend was restarted using the existing ignored launcher
`tmp/local_review_backend.py`; its temporary session keys changed, but saved
accounts/progress were preserved. Web 7357 and backend 8000 remain running for
review. External AI, active inspection, empirical classification and screenshot
analysis remain disabled in this profile. No credential values were printed or
committed. The disposable integration database was removed by the test helper.

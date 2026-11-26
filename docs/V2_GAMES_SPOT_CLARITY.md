# Spot the Red Flags — clarity and fair-feedback correction

Date: 2026-10-04

Status: AUTOMATED AND BROWSER CHECKS PASSED; OWNER REVIEW PENDING

Scope: all twelve Spot scenarios, including delivery and school pilots, under
the owner's approval following the three screenshots. No lesson, other game,
History Center, detector, provider, research dataset, or V1 release change.

## What changed

- Full messages replace fragmented clue cards inside the realistic scenes.
  The sender, request, purpose, deadline, destination and background are now
  available together. Exact selectable phrases come from the canonical catalog.
- Context appears before the exercise, with beginner definitions. A website
  mismatch is judged against an explicitly known fictional website, not an
  official-sounding name or the `.invalid` practice suffix.
- Green/check means a correctly found clue; red/flag means a missed clue;
  amber/question means a selected detail to reconsider. Written explanations
  accompany color. Before checking, a blue highlight only means selected.
- The original message remains intact after checking. Explanations are a
  separate review below it, rather than teacher commentary inserted into a text.
- A collapsed phrase list provides larger keyboard/assistive controls. It
  shares the same selected option IDs as inline highlighting. No-warning is
  offered in every example, not only the benign examples.
- The parking illustration visibly layers a new sticker over an older code
  and shows the original printed address. The attachment shows protected view.
- Content revision is `1.3.0`. Old progress records retain their old versions;
  they do not silently complete newly revised content. No migration is needed.

## Answer-key corrections

| Example | What is clearer or fairer |
| --- | --- |
| Delivery | Complete failed-delivery request; already-paid order, surprise fee, deadline and different destination. Generic sender and tracking number are not standalone clues. |
| School | Ordinary maintenance note distinguished from the actual request to reply with a password. The separately opened portal is labeled as the learner's check. |
| Password | Known school website supplied; different page, timer and password request evaluated in context. Keeping a password is not a standalone required clue. |
| Invoice | Complete payment request; changed bank account, deadline and instruction not to call are explicit. |
| Bank | Complete transfer claim; the code request and instruction not to call are the two clues. The amount/name alone prove neither a scam nor safety. |
| Social | Complete copyright/appeal request, loss threat and different website, with a known app for comparison. |
| Support | Recipe-page pop-up context makes the unsupported scan claim, trapped-window wording, support redirection and remote-control request understandable. |
| Parking | Covered code, short deadline and different destination; an ordinary parking fee alone is not the clue. |
| Document request | Personal-ID request and different club website; incomplete-profile claim alone is not proof. |
| Library | Due date matches an existing loan slip; ordinary physical book return, no secret or online-payment request. |
| Schedule | A separately opened known calendar confirms the time; its text is not misrepresented as part of the message. |
| Attachment | Expected staff-portal route supplied; outside email and requests to remove viewing protections/run macros are concrete. |

The shared scoring algorithm is unchanged; only the revised educational content
and answer keys change. Warning counts still vary from zero through four.

## Verification

- Full Flutter suite: **278 passed**, zero failures; local validation p95
  **15.420 ms**. Final build includes the larger-control regression.
- Focused backend learning/catalog/service and API contracts: **111 passed**,
  zero failures; one existing Starlette/httpx deprecation warning.
- Flutter analysis and final changed-file Dart analysis: no issues. Whole
  `lib`/`test` formatting check: **118 files**, zero changes.
- Ruff and formatting: pass. Mypy: **123 source files**, no issues. Bandit:
  pass. Repository privacy/secret/artifact scan: all checks pass, zero sensitive
  tracked files and zero detected history-secret matches.
- Canonical/generated learning snapshots reproduce exactly. Game digest:
  `cda51cee578dcbf3265651ddab4176ab1313d43bf416912078d0c5b37b4b88fd`.
  V1 OpenAPI is unchanged; V2 only adds the accepted `1.3.0` content revision.
- Other three games compare equal to HEAD before this correction. All lesson
  content is unchanged. V1 annotated tag and release commit remain exact.
- Web release build: pass (40.2 seconds), with the pre-existing font warning.

Browser observations on the actual Flutter release builds:

- Delivery: complete sentence, cause, amount, time and full inert address visible.
- Bank: selecting the code request directly in the message works. A mixed answer
  shows a green correct find, amber ordinary amount and red missed no-call clue.
- Password: the known school address is supplied before the complete sign-in
  picture; no real password input or website navigation is present.
- Final library scene: expanding the phrase list, Tab then Space, visibly
  checks a phrase and updates its inline highlight. Space unmarks it. The
  no-warning answer receives the correct ordinary-message feedback.
- Final parking scene at **320px**: original address, partially covered code,
  sticker wording, deadline and phone preview remain readable without horizontal
  clipping. The temporary viewport override was reset afterward.
- Final browser error/warning capture returned an empty list. No destination
  navigation, real input, download, provider request or account mutation occurred.

The browser-verification skill prompted live checks, which caught inline-focus
limitations missed by widget-only testing. Standard optional checkbox controls
were added and verified with actual browser keyboard input.

Relevant commands from the repository root:

```powershell
.\.venv\Scripts\python.exe scripts/sync_learning_catalog.py
.\.venv\Scripts\python.exe scripts/sync_learning_catalog.py --check
.\.venv\Scripts\python.exe scripts/export_openapi.py
.\.venv\Scripts\python.exe scripts/export_openapi.py --check
.\.venv\Scripts\python.exe -m pytest backend/tests/test_learning_game_catalog.py backend/tests/test_learning_studio_catalog.py backend/tests/test_learning_services.py backend/tests/test_contracts.py --no-cov -q
.\.venv\Scripts\ruff.exe check backend/src/security_analyzer_v1/education/studio backend/tests/test_learning_game_catalog.py
.\.venv\Scripts\ruff.exe format --check backend/src/security_analyzer_v1/education/studio/game_schemas.py backend/tests/test_learning_game_catalog.py
.\.venv\Scripts\bandit.exe -q -r backend/src/security_analyzer_v1/education/studio
.\.venv\Scripts\python.exe scripts/audit_repository.py
git diff --check
```

From `backend`: `..\.venv\Scripts\python.exe -m mypy`.

From `frontend` (installed SDK `C:\Users\Rinay\Tools\flutter\bin`):

```powershell
dart format lib/features/learning_studio/presentation/spot_scenes lib/features/learning_studio/presentation/learning_game_pages.dart test/detailed_spot_scenes_test.dart test/learning_games_test.dart
dart format --output=none --set-exit-if-changed lib test
flutter analyze
dart analyze lib/features/learning_studio/presentation/spot_scenes lib/features/learning_studio/presentation/learning_game_pages.dart lib/features/learning_studio/domain/learning_game_models.dart test/detailed_spot_scenes_test.dart test/learning_games_test.dart
flutter test test/detailed_spot_scenes_test.dart test/learning_games_test.dart --reporter expanded
flutter test --reporter expanded
flutter build web --release --no-wasm-dry-run --no-web-resources-cdn --output build/web-games-clarity-final --dart-define=API_BASE_URL=http://127.0.0.1:8000 --dart-define=ENABLE_ACCOUNT_SYSTEM=true --dart-define=ENABLE_V2_LEARNING_STUDIO=true
```

The intermediate build used `build/web-games-clarity` on loopback port 7362.
Initial test failures were corrected rather than waived: a test's fixed line
index assumed every scene's second line was a message; a Finder/recursive-span
test helper needed correction; the newly present Spot context exposed an
irrelevant post-answer technical accordion; and the larger-control test needed
an explicit no-warning answer plus timely disposal of its semantics handle.

## Owner review

Fresh preview: `http://127.0.0.1:7363/`. Use
`#/learn/games/spot_the_red_flags?scenario=rf_bank` to start with the bank text,
or replace `rf_bank` with any governed scenario ID in the catalog.

1. Read the delivery and bank texts: can you understand the whole situation
   before selecting anything?
2. Select one actual warning and one ordinary detail; leave another warning
   unselected. Check the green/amber/red feedback and compare explanations.
3. Review the password example. The known school address should make the
   comparison fair; "keep your current password" is no longer required.
4. Inspect the parking sticker and preview. Try both ordinary-message examples;
   the separate calendar should remain available after checking.
5. Use Tab/Space with the optional phrase list, try a narrow screen and enlarged
   text, and confirm the realistic scene is still the main experience.

## Limitations and boundaries

- Human comprehension, native screen-reader review and final owner visual
  acceptance remain pending. Automated semantics checks are not human approval.
- Web accessibility mode did not reliably focus inline RichText spans through
  the browser controls. The collapsed phrase list supplies standard checkbox
  targets; primary pointer highlighting remains within the complete message.
- Browser review is session-only/offline catalog play when the API is stopped.
  No authenticated PostgreSQL persistence or new database gate is claimed here.
- Existing speed-star scoring and desktop/mobile round-reset issues belong to
  the previously planned cross-game closure pass, not this correction.
- Illustrations remain native Flutter drawings, not photographic renders.
  Practice QR symbols do not scan. No live destination is opened.
- Existing Cupertino-font build warning and Starlette/httpx test deprecation
  are disclosed; no new dependency was added to silence them.
- Existing owner changes in `KNOWN_LIMITATIONS.md`, `MANUAL_ACCEPTANCE.md`, six
  removed screenshot fixtures and unrelated project/output directories are
  preserved and excluded from this correction's commit.

Stop for owner review before starting another game batch.

## Files and process handoff

Changed files cover the canonical game catalog and generated snapshots/digest,
the accepted content-version enum and V2 OpenAPI snapshot, scene plans,
`detailed_spot_scene.dart`, new `inspectable_message.dart`, the game review page,
frontend/backend regression tests, and the assumptions/decisions/testing/batch
documentation. No source changes outside that scope are included.

All test and build processes completed. No FastAPI or database was started by
this correction. The final loopback-only preview is left running for owner
review; this is a game preview, not a claim that sign-in/persistence is running.
The temporary port-7362 preview was stopped through its own terminal session;
only the final port-7363 preview remains from this correction. A Windows CIM
process-detail query was denied; no permission workaround was attempted.

```powershell
.\.venv\Scripts\python.exe -m http.server 7363 --bind 127.0.0.1 --directory 'C:\Users\Rinay\Documents\New project\frontend\build\web-games-clarity-final'
```

Stop the preview with Ctrl+C in its terminal or stop only its verified Python
server PID. Unrelated owner work remains unstaged; no release tag is created
or moved. This correction does not close the pending human-review gate.

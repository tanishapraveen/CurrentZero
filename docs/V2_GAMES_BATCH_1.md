# Game expansion — batch 1

Date: 2026-10-03

Status: IMPLEMENTED; OWNER VISUAL REVIEW PENDING; DATABASE GATE NOT PASSED

The subsequent owner-requested correction of all twelve Spot scenarios is
recorded in [V2_GAMES_SPOT_CLARITY.md](V2_GAMES_SPOT_CLARITY.md). This original
batch report remains historical evidence; its card-style interactions and
`1.2.0` content are superseded by the `1.3.0` clarity revision.

The owner approved all 24 lessons, then the game expansion plan and requested
genuinely realistic, detailed visuals. This delivery covers only the ten
remaining Spot the Red Flags scenes. Stop for review before the six remaining
What Would You Do stories. History Center remains separately scoped.

## Delivered scenes

Native Flutter controls sit within detailed, original device/document
illustrations: beveled frames, screen/status bars, email headers, conversation
bubbles, keyboard, woodgrain, paper edges, mounting bolts and a layered sticker.
Text is readable and resizable, not a bitmap. These are illustrative interfaces,
not photography or rendered films. No new characters appear in this batch.

| Scenario | Experience | Terms taught before inspection |
| --- | --- | --- |
| `rf_password` | Sign-in picture with address bar and non-editable password area | Account, password, website address |
| `rf_payment` | School-office invoice email with changed payment request | Invoice, bank account |
| `rf_bank` | Phone notification and transfer-alert conversation | Transfer, fraud, sign-in code |
| `rf_social` | Saved social-app message and appeal request | Screenshot, creator, copyright, appeal |
| `rf_support` | Warning over a dimmed browser page | Pop-up, remote control; a claim is not a scan |
| `rf_qr` | Mounted parking notice, sticker and pretend phone preview | QR code, address preview |
| `rf_verify` | Email requesting a pictured identity document | Verification, profile, photo ID |
| `rf_benign_library` | Ordinary library email and physical-desk instructions | Reminder, due date, library desk |
| `rf_benign_schedule` | Phone conversation and separately opened known calendar | Schedule, independent source |
| `rf_attachment` | File preview, instruction banner and document grid | Attachment, payroll, editing, macros |

Clue controls are the relevant parts of the scene, not a detached checklist.
Marked details are blue, not automatically correct. Submission labels found and
missed clues and unnecessary selections, with explanations beside each detail.
The scene stays open. Benign examples retain the explicit no-warning answer.
The known calendar can be compared during play and always appears in feedback.

Motion is finite, silent, pausable/replayable, with equivalent still states.
The poster is deliberately static. No timing bonus depends on animation.
Synthetic controls never navigate, send, download, collect secrets or change
settings. All existing governed answer keys and point rules remain unchanged.

## Files and compatibility

- New `frontend/.../presentation/spot_scenes/spot_scene_plans.dart` and
  `detailed_spot_scene.dart`: typed teaching metadata, accessible scenes and
  decorative painters. No new dependency or image asset.
- Updated `learning_game_scenes.dart`: ten-ID routing and safe controller
  initialization/disposal; two approved Spot pilot renderers preserved.
- Updated `learning_game_pages.dart`: preserve inspected state during scoring.
- Updated controller: require matching content version for current completion;
  historical records remain. Frontend catalog digest updated.
- Spot content advances from `1.1.0` to `1.2.0`; canonical catalog, checksum and
  backend/frontend snapshots regenerated. All challenge IDs, answers and point
  rules unchanged. Other games retain their prior versions (Phish or Legit and
  What Would You Do `1.1.0`, URL Detective `1.0.0`). Catalog schema stays `1.1.0`.
- Backend `game_schemas.py` and V2 OpenAPI only add `1.2.0` to the allowed content
  version enum. No new fields, routes, migrations or V1 contract changes.
- New scene tests; expanded full-game and backend catalog regressions.
- Documentation records scope, compatibility, actual evidence, pending review
  and all-lesson human approval without waiving the separate database gate.

## Final verification

| Check | Result |
| --- | --- |
| Complete Flutter suite | **269 passed**, none failed; local validation p95 54.423 ms |
| New scene tests | 25 included above: all ten interactions; all ten at 320px/200% text/reduced motion; keyboard, semantics, calendar, wrong selection, pause/replay |
| Full-page regressions | Ten included above: scene remains open through real game submission, with all option explanations |
| Progress regression | Old completion does not complete the new version; current completion does; both records retained |
| Backend learning catalog/game/service | **99 passed**, existing Starlette/httpx deprecation warning |
| API contract suite | **9 passed**, same warning; V1/V2 OpenAPI parity |
| Flutter formatting / analysis | 117 files checked, zero format changes; no analysis issues |
| Ruff / Python format | Passed; 124 files already formatted |
| Backend mypy | No issues in 123 source files |
| Bandit learning package | Passed, no findings |
| Catalog reproducibility | Canonical/backend/frontend byte and digest parity passed |
| Final Web release build | Passed in 81.6 seconds; existing Cupertino font-family warning |
| Repository audit / whitespace | Passed; zero detected secret patterns or tracked private/executable model artifacts |
| PostgreSQL progress integration | NOT RUN / BLOCKED: Docker inaccessible; not replaced with a fake database |

Actual release-browser checks opened all ten scenario routes and inspect states.
Visual inspection covered phone, email, sign-in, browser warning, document and
poster surfaces. Bank scoring with a missed clue verified preserved state and
inline feedback. The schedule scene opened its independent calendar and accepted
the no-warning answer. The 320px library scene wrapped readably and its controls
worked. Browser warning/error capture was empty. This is not an owner or native
screen-reader pass.

The browser caught a real integration bug missed by isolated scene tests: the
parent answer-state transition remounted the scene and closed it during scoring.
Fixed it and added ten full-page regressions. Initial tests also exposed lazy
animation-controller initialization during disposal; fixed that lifecycle issue.
A static-poster expectation, two test lint warnings and an incorrect historical
version expectation were corrected. All final results are post-correction.

## Commands

From the repository:

```powershell
.venv\Scripts\python.exe scripts/sync_learning_catalog.py
.venv\Scripts\python.exe scripts/sync_learning_catalog.py --check
.venv\Scripts\python.exe scripts/export_openapi.py
.venv\Scripts\python.exe -m pytest backend/tests/test_learning_game_catalog.py backend/tests/test_learning_studio_catalog.py backend/tests/test_learning_services.py --no-cov -q
.venv\Scripts\python.exe -m pytest backend/tests/test_contracts.py --no-cov -q
.venv\Scripts\python.exe -m ruff check backend/src backend/tests/test_learning_game_catalog.py
.venv\Scripts\python.exe -m ruff format --check backend/src backend/tests/test_learning_game_catalog.py
.venv\Scripts\python.exe -m bandit -q -r backend/src/security_analyzer_v1/education/studio
.venv\Scripts\python.exe scripts/audit_repository.py
git diff --check
```

From `backend`: `..\.venv\Scripts\python.exe -m mypy`.

From `frontend`:

```powershell
& 'C:\Users\Rinay\Tools\flutter\bin\dart.bat' format lib/features/learning_studio/presentation/spot_scenes lib/features/learning_studio/presentation/learning_game_pages.dart test/detailed_spot_scenes_test.dart test/learning_games_test.dart
& 'C:\Users\Rinay\Tools\flutter\bin\dart.bat' format --output=none --set-exit-if-changed lib test
& 'C:\Users\Rinay\Tools\flutter\bin\flutter.bat' analyze
& 'C:\Users\Rinay\Tools\flutter\bin\flutter.bat' test test/detailed_spot_scenes_test.dart test/learning_games_test.dart --reporter expanded
& 'C:\Users\Rinay\Tools\flutter\bin\flutter.bat' test --reporter expanded
& 'C:\Users\Rinay\Tools\flutter\bin\flutter.bat' build web --release --no-wasm-dry-run --no-web-resources-cdn --output build/web-games-b1-final --dart-define=API_BASE_URL=http://127.0.0.1:8000 --dart-define=ENABLE_ACCOUNT_SYSTEM=true --dart-define=ENABLE_V2_LEARNING_STUDIO=true
```

The intermediate build used `build/web-games-b1` and port 7360. The final build
is separate from that and the approved lesson build. A first backend invocation
used a nonexistent `test_learning_studio_service.py` and collected no tests;
the corrected command above passed. Nothing missing was counted as passed.

## Owner review

Preview base: `http://127.0.0.1:7361/`. Append
`#/learn/games/spot_the_red_flags?scenario=ID`, using each ID in the table.
Start the round, then use the inspect/read button. That scenario appears first;
the existing round then continues with other eligible cases.

1. Compare the bank phone, invoice email, parking sticker and attachment preview.
   Do the devices/documents feel believable rather than like generic cards?
2. Confirm unfamiliar words are explained before play. Inspect clues without
   entering secrets, scanning real codes or opening websites.
3. Mark/unmark details, deliberately miss one, and check feedback. Original
   content should stay open, with the explanation beside the relevant detail.
4. Compare the schedule with the separately saved calendar. Try the explicit
   no-warning answer in both ordinary-message scenes.
5. Test keyboard navigation, enlarged text, narrow screens and reduced motion.

## Limitations and remaining scope

- No new model/provider, training, private research data access, active inspection,
  public deployment or dependency. Test gateways are disclosed test doubles;
  real account/database verification remains separately blocked.
- Six branching-story expansions and the cross-game scoring pass are later
  batches. Existing speed stars can reward quick wrong answers; fix in the
  planned scoring pass, not this visual batch.
- Crossing the app's desktop/mobile layout boundary restarted the unsaved round
  during browser review. Track this cross-game state issue for closure; it is
  not evidence of lost saved records.
- Native screen-reader review and child-comprehension validation remain pending.
- The pre-existing font-family warning remains; new Material icons rendered.

## Process and repository handoff

All test/build commands completed. No backend/database service was started by
this batch. Docker could not be accessed; no system-permission workaround was
attempted. The temporary 7360 preview is stopped. Final loopback preview **7361**
remains for review; pre-existing 7357 and approved-lesson 7359 are preserved.

```powershell
.venv\Scripts\python.exe -m http.server 7361 --bind 127.0.0.1 --directory 'C:\Users\Rinay\Documents\New project\frontend\build\web-games-b1-final'
```

Stop it with Ctrl+C in its terminal. One focused batch commit contains our
changes. The worktree is not globally clean: earlier owner edits in manual
acceptance/limitations, six removed screenshot fixtures, and unrelated project
and output directories remain excluded. No release tag moved.

**Stop for owner review; do not automatically start the branching-story batch.**

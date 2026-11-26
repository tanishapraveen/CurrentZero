# What Would You Do: scene-review corrections

Date: 2026-10-09. Starting commit: `be3b64688d98572aeb60fbee39a14f96a7b71e69`.
Status: implemented and automated checks passed; browser/human review pending.

## Authorized changes

The owner requested shorter motion-to-choice gaps, an always-available skip/jump
control, grounded scenery, believable computer viewing angles, detailed props,
a quick walk-and-sit in the friend story, and simpler failure explanations.
This corrects the earlier ensemble delivery; it does not reopen lessons, other
games, History Center, detection, accounts, or research/provider decisions.

- Opening duration now follows the actual motion: desktop 5.5 seconds, courtyard
  3.8 seconds, and phone/hallway 7.3 seconds. Bank motion keeps its existing
  trajectory but ends the opening when the reading pose is ready (7.3 seconds).
- Skip to choices remains available while playing/paused. After completion it
  becomes Go to choices; both reveal and scroll to the real choices. Show ending
  provides the equivalent terminal shortcut. Controls are above every scene.
- Non-conversation ensemble branches take 2.4 seconds; endings take 2.8 seconds.
  The two-person caption exchange keeps five seconds. Pause, replay, reduced
  motion and exact-once result recording remain in place.
- Package: two recognizable coats on hooked hangers replace the wall rectangles;
  the planter has a rim, soil, tapered pot and floor contact.
- School: bookshelf and planter meet the ground. The monitor/laptop surfaces in
  all three computer stories face left toward the character, with a pictured
  keyboard under the reaching hand. Readable device close-ups are unchanged.
- Password reset: layered framed landscape, articulated desk lamp and grounded
  bookcase replace the ambiguous icon/stick shapes.
- Support: a hung hammer, screwdriver and pliers, supported shelf and grounded
  toolbox replace the unfinished tool icon.
- Friend: Leah walks in 2.3 seconds, settles for 0.3 seconds and sits over 1.2
  seconds. Her feet stay planted while her hips move back/down onto a slatted
  bench. Brief torso lean and both arms share the rigid phone/hand transform.
  Bench legs and tree roots visibly meet the ground. Identity stays fixed.
- Identity: a framed cafe sign with drawn cup/saucer/steam and a detailed counter
  reaching the floor replace the coffee icon and floating counter.

## Content and compatibility

All 24 FAIL explanations use shorter, concrete wording. The What Would You Do
content revision is `1.2.1` (previously `1.2.0`). Success text, options, terminal
IDs, answer keys, points, other games and lessons are unchanged. A structural
comparison against HEAD verified that only those explanations and this content
revision changed in the canonical catalog.

Generated backend/frontend snapshots and the frontend pinned digest are updated
together. Current games digest:
`b55434a1f32003a8ede3b48ea797610b03480c3f1fda541f5ae117f80267755b`.
The V2 OpenAPI change is one additional permitted game-content version; V1's
OpenAPI is unchanged. Historical progress is not rewritten; the existing policy
keeps older attempts but requires the current content revision for current
completion. No migration or persistence change is introduced.

## Verification and limitations

New regressions cover all seven openings finishing within one display tick of
their motion, persistent jump controls, pause/skip, reduced motion, and narrow
screen scrolling to the actual choice. Courtyard tests assert walking distance,
seated hip displacement, planted feet, fixed leg lengths and bounded torso lean.
Existing all-path scoring, keyboard, 200% text and fixed-appearance tests remain.
Optional `WRITE_STORY_REVIEW_FRAMES=1` emits ignored painter PNGs during tests;
production code and ordinary tests do not write these files.

Actual painter rasters were inspected for the corrected settings and intermediate
sit poses, not just final positions. These are detailed vector illustrations,
not photorealistic scenes or motion capture. Test rasters use the test font and
are not proof of browser typography. No new downloaded assets or dependencies.

Browser automation could not start: the local sandbox helper reported
`helper_unknown_error: setup refresh had errors`. No live-browser pass is claimed
for this revision. The verification skill's end-to-end gate remains open at
that boundary, even though widget paths exercise the actual catalog, scene,
choice and result components. Human review remains mandatory.

The separate review gallery uses the real catalog and game components, but has
no API client and does not save progress. No live account/PostgreSQL integration,
ML suite, Android build or full release gate is implied by this scoped fix.
Pre-existing unrelated documentation edits, missing screenshot fixtures and
unrelated project directories are preserved and excluded from the commit.

## Manual review

1. Open each story. Use Skip while playing, then Replay/Pause/Skip. Let one
   opening finish and use Go to choices; check it reaches the actual answers.
2. Inspect the three computer scenes: character, keyboard and display should
   face each other. Check bookshelves, plants and desk legs meet the floor.
3. Watch Friend asks for money from arrival through sitting, including pause
   during descent. Check the seat, feet, phone grip and fixed appearance.
4. Inspect the coats, lamp, landscape, tools, cafe sign, counter and trees.
5. Take a failed path and read its explanation. Replay must not record twice.
6. Repeat with a narrow window and reduced motion. Stop for owner approval.

## Commands and final results

| Check | Result |
| --- | --- |
| Complete Flutter suite | 429 passed, 0 failed |
| Final focused motion/bank/ensemble suite | 103 passed, 0 failed |
| Backend catalog + API contracts | 41 passed, 0 failed |
| Flutter analysis | No issues |
| Dart formatting | 13 files, no changes required |
| Relevant Ruff lint/format | Passed |
| Full backend strict mypy | 123 source files passed |
| Bandit on changed backend source | Passed, no findings |
| Catalog snapshot/digest reproduction | Passed |
| Repository secret/artifact audit | All checks passed |
| Review Web release build | Passed |
| Main app Web release build | Passed |
| Loopback preview root and compiled script | Both HTTP 200 |
| Actual browser interaction | Blocked by local browser-tool startup failure |

Initial added timing tests checked exactly at the finite simulation's endpoint;
Flutter marks completion on its following display tick. They now assert that
the motion has reached 1.0 and choices exist within the next 16 ms, rather than
allowing an idle tail. All seven pass. The first full suite had 428 pass/1 fail:
the changed catalog digest had not yet been updated in the frontend's production
pin. Updating that pin (not removing its integrity check) produced 429/0. Two
analyzer style findings were fixed; final analysis is clean.

Warnings: the existing optional Cupertino icon-font build warning remains;
these scenes use Material icons. The backend contract run reports the existing
Starlette/httpx deprecation warning. An earlier focused backend run also warned
that its cache directory was unwritable; the final 41-test run used
`-p no:cacheprovider` and had no cache warning. No warnings were suppressed by
changing product code.

Commands from `frontend` (installed SDK `C:\Users\Rinay\Tools\flutter\bin`):

```powershell
dart.bat format --output=none --set-exit-if-changed lib/features/learning_studio/domain/learning_game_models.dart lib/features/learning_studio/presentation/decision_stories lib/features/learning_studio/presentation/motion_study/walk_phone_motion.dart lib/features/learning_studio/presentation/motion_study/walk_phone_painter.dart test/ensemble_story_test.dart
flutter.bat test test/ensemble_story_test.dart test/bank_story_test.dart test/walk_phone_motion_test.dart --reporter compact
flutter.bat test --reporter compact
flutter.bat analyze
flutter.bat build web --release --no-wasm-dry-run --no-web-resources-cdn --target lib/decision_story_preview.dart --output build/web-ensemble-corrections-review
flutter.bat build web --release --no-wasm-dry-run --no-web-resources-cdn --target lib/main.dart --output build/web-ensemble-corrections-product
```

Commands from root unless a directory is stated:

```powershell
.venv/Scripts/python.exe scripts/sync_learning_catalog.py
.venv/Scripts/python.exe scripts/sync_learning_catalog.py --check
.venv/Scripts/python.exe scripts/export_openapi.py
.venv/Scripts/python.exe -m pytest -c backend/pyproject.toml backend/tests/test_contracts.py backend/tests/test_learning_game_catalog.py -o addopts='' -p no:cacheprovider -q
.venv/Scripts/python.exe scripts/audit_repository.py
git diff --check
git rev-parse HEAD
git rev-parse v1.0.0
git rev-parse 'v1.0.0^{}'
```

From `backend`, using `..\.venv\Scripts\python.exe -m`:

```powershell
ruff check src/security_analyzer_v1/education/studio/game_schemas.py tests/test_learning_game_catalog.py
ruff format --check src/security_analyzer_v1/education/studio/game_schemas.py tests/test_learning_game_catalog.py
mypy
bandit -q src/security_analyzer_v1/education/studio/game_schemas.py
```

The static review server was launched hidden using `Start-Process`, the repository
Python, and arguments below; it is intentionally left running for human review.

```powershell
.venv/Scripts/python.exe -m http.server 7376 --bind 127.0.0.1 --directory frontend/build/web-ensemble-corrections-review
```

Review URL: `http://127.0.0.1:7376/`. Opening in the app was queued, not confirmed
visible. The listener was verified loopback-only, PID 30392 at verification time.
To stop later, resolve port 7376 again, verify that its listener is this exact
repository preview command, then stop that listener; never reuse a stale PID.
No backend, Docker, database, external provider or destination was started.
All task-owned tests, analyzers, exporters and build commands finished. A final
process check found no remaining Dart or Flutter test processes. Only the new
loopback preview server is intentionally retained for review; unrelated work
and services were not terminated.
The V1 tag object remains `ac3b4a69d4961a1ce453d8745c24280f6a65972f` and target
`cf2c5ea716eac4341a9c382b0a95c600369c5d3c`.

Changed modules: scene controller, bank opening timing, new ensemble motion,
ensemble scenery, shared optional torso lean, catalog/model digest, generated
snapshots, content-version schema and V2 OpenAPI, focused regressions, architecture,
assumptions, decisions, testing and this report. No source placeholder or mock
was introduced; the explicitly isolated no-save preview remains a limitation.

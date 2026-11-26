# Decision-story workstation redraw

Date: 2026-10-09. Starting commit: `8a31a8f0b344487e6614b4a3096f2b1ecba2b62f`.
Scope: School account login, Password reset you did not request, and Fake
technical support. Owner accepted the other scene corrections and requested a
recognizable computer in these three stories only.

## Correction

The previous portrait-like panel and detached keyboard did not read as a desktop
computer. The shared workstation now has a landscape 164 x 102 display face,
gently angled toward the person, a visible rear casing/bezel, webcam/power light,
connected stand and weighted base, a keyboard with case depth, and a mouse.
The inner display uses inert window/desktop shapes; the existing accessible
close-up still supplies readable story text. The support story retains its
moving remote-control cursor, now drawn as a pointer within the wide display.

The library book-icon plaque and floor plant are removed. Its bookcase remains.
The study's lamp and landscape and the workshop's tools stay in place. No
characters, motion, skin/clothing colors, choices, story text, verdicts, scores,
catalog versions/digests, API contracts, providers, or persistence were changed.
The other scenes are not reopened by this correction.

## Verification and review boundary

Three added rendered-pixel regressions check actual landscape display proportions,
stand neck/base, keyboard depth and mouse in each computer story. Existing
all-path scoring, fixed-appearance, timing, keyboard, narrow/large-text and motion
tests remain. The first focused run exposed an antialiased boundary sample in
the new keyboard check; sampling the solid interior fixed the assertion without
altering product behavior. The display, stand and mouse checks passed initially.

Actual new painter frames from all three rooms were visually inspected. The
user's previous screenshot—not a claim of aesthetic correctness from tests—was
the reference for the recognizability correction. These remain original vector
illustrations, not photography or motion capture. No external assets were added.

The verification skill's live-browser boundary remains blocked: CUA's local
runtime failed to initialize with `helper_unknown_error: setup refresh had errors`.
No browser interaction pass is claimed. Backend/login/saved progress, Android,
ML and release-wide audits are outside this visual-only change. The separate
review gallery uses the actual game components and catalog but does not save
progress. Human visual acceptance remains pending for these three workstations.

## Manual review

1. Open School account login. Confirm the monitor is recognizably wide, supported
   by its stand, with the keyboard/mouse on the desk; the wall plaque and floor
   plant should be absent.
2. Open Password reset you did not request and Fake technical support. Check the
   same workstation silhouette fits beside the existing lamp/tools and faces
   toward the character.
3. In support, choose to give remote access and observe the pointer staying on
   the pictured screen. The readable close-up and choices should work as before.
4. Watch the walk/reach transition; try Skip, Pause and a terminal choice. No
   change to character identity, animation timing or scoring is expected.

## Commands and results

- Complete Flutter suite: **432 passed, 0 failed** (includes the three new raster
  regressions); final Flutter analysis: **no issues**; formatter: **2 unchanged**.
- Review Web release build and main app Web release build: **passed**. Both keep
  the previously documented optional Cupertino icon-font warning; no dependency
  was added or warning hidden for this drawing change.
- Catalog reproducibility and repository audit: **passed**. Lesson/game digests
  remain unchanged. `git diff --check` passed.
- Preview root and compiled script: **HTTP 200**, bound only to `127.0.0.1:7377`.
- Browser interaction: **not verified**, due to the tool startup failure above.
  Opening the new review in the app was queued, not confirmed visible.

From `frontend` with `C:\Users\Rinay\Tools\flutter\bin` SDK:

```powershell
dart.bat format lib/features/learning_studio/presentation/decision_stories/ensemble_painter.dart test/ensemble_story_test.dart
dart.bat format --output=none --set-exit-if-changed lib/features/learning_studio/presentation/decision_stories/ensemble_painter.dart test/ensemble_story_test.dart
flutter.bat test test/ensemble_story_test.dart --reporter compact
flutter.bat test --reporter compact
flutter.bat analyze
flutter.bat build web --release --no-wasm-dry-run --no-web-resources-cdn --target lib/decision_story_preview.dart --output build/web-workstation-review
flutter.bat build web --release --no-wasm-dry-run --no-web-resources-cdn --target lib/main.dart --output build/web-workstation-product
```

`WRITE_STORY_REVIEW_FRAMES=1` was set only in the focused test process to emit
ignored frames under `frontend/build/ensemble-review-frames/`. The initial
focused run was 78 passed/3 failed at the antialiased keyboard-edge sample;
the subsequent complete 432-test pass includes the corrected interior sample.

From repository root:

```powershell
.venv/Scripts/python.exe scripts/sync_learning_catalog.py --check
.venv/Scripts/python.exe scripts/audit_repository.py
git diff --check
git rev-parse HEAD
git rev-parse v1.0.0
git rev-parse 'v1.0.0^{}'
.venv/Scripts/python.exe -m http.server 7377 --bind 127.0.0.1 --directory frontend/build/web-workstation-review
```

The last command is launched with `Start-Process -WindowStyle Hidden` and
separate ignored stdout/stderr logs. Review URL:
`http://127.0.0.1:7377/?review=workstations`. It is intentionally left running;
the prior preview is not stopped. Listener PID was 38216 at verification time.
For shutdown, resolve port 7377 again and verify its listener is this repository's
exact preview command before stopping it; do not trust an old PID alone.
All test/build/analyzer processes completed; the final process check found no
remaining Dart/Flutter test processes. No backend, database, provider or active
destination inspection was started.

Only `ensemble_painter.dart`, `ensemble_story_test.dart`, this report and
ASSUMPTIONS/DECISIONS/TESTING documentation are changed by this task. Unrelated
documentation edits, missing screenshot fixtures and untracked project folders
remain untouched and excluded from the focused commit. The immutable V1 tag
object/target remain `ac3b4a69d4961a1ce453d8745c24280f6a65972f` /
`cf2c5ea716eac4341a9c382b0a95c600369c5d3c`. Stop for owner review; do not start the
next game or History Center.

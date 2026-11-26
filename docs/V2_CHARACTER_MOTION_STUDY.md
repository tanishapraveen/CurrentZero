# Character movement study

Date: 2026-10-04
Status: isolated preview; human visual acceptance pending; not integrated in games.

## Scope

The owner identified unnatural walking/hand movement and character identity
changes, and approved one short walk -> stop -> take out phone -> read preview.
This supersedes further story expansion until the basic movement is accepted.
No existing game, lesson, answer key, score, catalog, API, detector, database,
authentication, or V1 tag is changed. Existing unrelated work is preserved.

## Implementation

- `frontend/lib/motion_preview.dart`: independent Flutter entrypoint with finite
  12-second playback, pause/replay, half speed, timeline scrubbing and four still
  positions. Controls fit short windows; narrow/large text can scroll.
- `frontend/lib/features/learning_studio/presentation/motion_study/walk_phone_motion.dart`:
  world-space foot contacts, alternating swing legs, support-derived standing
  height, fixed-length limb geometry, connected wrist/phone, stable identity.
- `walk_phone_painter.dart`: original side-profile character with visible facial
  features, clothing, hands and shoes, stationary room props, pocket occlusion.
- `frontend/test/walk_phone_motion_test.dart`: focused behavioral regressions.

The person does not cross laterally between two front-facing foot tracks. In
side view, the far leg naturally passes behind the near leg. There is no changing
skin/clothing selector. No downloaded assets, model/provider calls, audio, or new
package. These are authored vector movements, not photorealism or motion capture.

## Verification

Initial compilation found a Dart `num`/`double` mismatch, corrected before build.
The first playback test exposed offscreen controls in a short viewport; scene
height is now constrained by both viewport height and available width. Browser
inspection then exposed a crouched standing pose, corrected by deriving pelvis
height from support-leg geometry and adding an upright-posture assertion.

- Final focused preview + existing game/story suites: **84 passed**, 0 failed
  (23 seconds). The eight new tests include 1,201 joint-length samples and
  12,000 adjacent-frame continuity samples, with actual behavior assertions.
- Flutter analysis: pass, no issues (11.1 seconds). Final formatter check:
  four files, zero changes. `git diff --check`: pass.
- Web release build: pass (60.5 seconds). The existing optional Cupertino icon
  font warning remains; this preview uses bundled Material icons only.
- Repository audit: all checks passed; no tracked sensitive environment files,
  historical secret matches, or executable model artifacts reported. The preview
  source does not initialize a network client or contain credentials.
- Real browser: final build opened on a fresh loopback origin to avoid old
  Flutter service-worker assets. Inspected Walk/Stop/Pocket/Read positions,
  keyboard timeline stepping, half-speed playback and pause controls. Checked
  compact 832x720 and narrow 390x844 views; no clipping of controls in those
  views. Console warning/error capture returned an empty list.
- Reduced motion and 200% text are widget-tested; native screen-reader and
  human naturalness acceptance remain pending. The full backend/ML/database
  suites were not rerun for this isolated frontend-only entrypoint.

## Commands

From `frontend`, using the existing `C:/Users/Rinay/Tools/flutter/bin/` toolchain:

```powershell
dart.bat format lib/motion_preview.dart lib/features/learning_studio/presentation/motion_study test/walk_phone_motion_test.dart
flutter.bat test test/walk_phone_motion_test.dart test/detailed_decision_story_test.dart test/learning_games_test.dart
flutter.bat analyze
flutter.bat build web --release --no-wasm-dry-run --no-web-resources-cdn --target lib/motion_preview.dart --output build/web-motion-study
```

From repository root:

```powershell
.venv/Scripts/python.exe -m http.server 7369 --bind 127.0.0.1 --directory frontend/build/web-motion-study
.venv/Scripts/python.exe scripts/audit_repository.py
git diff --check
```

The preview URL is `http://127.0.0.1:7369/`. The static server is loopback-only;
it needs no database/backend or login and performs no account or game mutation.
Stop the preview with Ctrl+C when serving in a terminal, or stop only its recorded
server process after verifying its identity. The final listener process is 3936
(launcher 13716); the earlier preview-only server on 7368 (launcher 27588 and
its serving child) is stopped at handoff. Do not stop
unrelated review servers. Test and build processes exited; this task started no
FastAPI, PostgreSQL, Mailpit, Docker, or provider process.

## Human review / remaining limitations

1. Replay at normal speed: are the footsteps and weight shift believable?
2. Pause or use half speed: do the knees/elbows bend naturally, without flips?
3. Stop/Pocket/Read stills: is the person upright, and is the phone visibly held?
4. Scrub the extraction: does the phone come out of the pocket rather than appear?
5. Check skin, face, hair and clothing stay consistent throughout.

This is one fixed side-view study, not a completed branching bank story or a fix
to the older school character. It must receive owner visual approval before any
game uses it. Native screen-reader quality is not certified by widget semantics
tests. No whole-sprint completion, competition readiness, or database gate claim.

## Owner-requested revision 2 — 2026-10-04

The initial preview was not approved as final: the owner requested a quicker
walk, natural phone holding, and correction of greenery spilling through the
window. Only the isolated preview is revised.

- Walking is 3.1 seconds rather than 4.9 (about 1.58x speed). The remaining
  gestures keep their durations; total playback becomes 10.2 seconds. Seek
  buttons, normal/half-speed playback, labels and semantics use that timeline.
- Phone is read at lower-chest height, with the elbow down, palm behind the
  device, fingers around the edge, thumb alongside and little finger supporting
  the base. Extraction transitions into the settled grip; identity stays fixed.
- The outdoor greenery is clipped to the actual glass rectangle before drawing
  the window bars and sill. A raster test checks for zero foliage pixels outside.
- The later real story should show a separate readable phone-screen close-up,
  synchronized with the held device. That remains planned, not delivered here.

Verification: **87 focused tests passed**, 0 failed (15 seconds); Flutter analysis
passed (8.1 seconds). Three new regression tests cover quicker walking with
unchanged gesture durations, relaxed reading pose, and actual window pixels.
Existing game/story tests are included; product renderers and catalogs unchanged.
Formatter check: four files unchanged; `git diff --check`: pass. Web release
build passed in 36.3 seconds with the unchanged optional Cupertino font warning.
The actual browser showed the contained greenery and new supporting grip;
normal-speed playback, still-position controls and updated 10.2-second timeline
worked. Inspected the compact 832x720 layout and restored the viewport afterward.
Console warning/error capture was empty. Visual naturalness still awaits the
owner's judgment, and the unchanged limitations above remain open.

Current preview: `http://127.0.0.1:7370/`, loopback listener PID 8268 (launcher
23536). The previous 7369 preview and its launcher were stopped after checking
their identities; other services were untouched. Test/build commands exited.
The source changes are the motion model, painter, preview controls and focused
test file; this report, assumptions, decisions and testing docs were updated.
Existing unrelated documentation edits/deleted fixtures remain unstaged.

Revision build command (from `frontend`):

```powershell
flutter.bat build web --release --no-wasm-dry-run --no-web-resources-cdn --target lib/motion_preview.dart --output build/web-motion-study-r2
```

Serve from the repository root:

```powershell
.venv/Scripts/python.exe -m http.server 7370 --bind 127.0.0.1 --directory frontend/build/web-motion-study-r2
```

## Owner-requested revision 3 — reference pose and smoother gait

Date: 2026-10-04. Revision 2 was not visually accepted. The owner supplied a
side-profile phone-reading illustration and requested a less marching-like,
smoother and slightly faster walk. The illustration is a pose reference only;
no copy is included in the application or repository.

Changes (only this isolated preview):

- Walk duration: **2.7 seconds**, previously 3.1; total sequence **9.8 seconds**.
  Reaching, extraction and reading retain their previous durations.
- Swing-foot clearance: **6 scene units**, previously 17. Quintic forward travel
  and a low fourth-power sine clearance curve meet the floor with zero velocity
  and acceleration. The supporting foot stays planted, without sliding.
- Body travel integrates a continuous velocity ramp rather than joining
  incompatible position eases. Support-height transfer uses a smooth maximum
  instead of an abrupt maximum switch. No independent high-knee oscillation.
- Reading pose: elbow below the hand; forearm forward/up; head and gaze lower.
  The phone leans away from the character and is seen edge-on, with its screen
  facing him. The wrist does not rotate with the phone. Palm/thumb/fingers wrap
  the device instead of presenting a bright screen to the viewer.
- Fixed identity, pocket occlusion, window clipping, pause/replay, keyboard seek,
  half speed and reduced-motion stills remain. No audio, provider, new package,
  product scene, detector, backend, scoring or persistence change.

### Verification

- **89 focused tests passed**, 0 failed (17 seconds): motion study plus existing
  detailed-decision-story and learning-game regression suites. New behavioral
  assertions cover velocity continuity at contact/ramp boundaries and a rendered
  phone edge without the old screen; existing tests now enforce the lower lift,
  quicker walk, forward forearm and updated playback timing.
- Formatter: 4 files, 0 changes on final check. Flutter analysis: no issues
  (10.3 seconds). Web release build: pass (42.6 seconds). The pre-existing optional
  Cupertino font warning remains; this preview uses bundled Material icons.
- Repository audit: all checks passed, zero tracked sensitive environment files,
  zero historical secret matches, zero executable model artifacts.
- Actual browser: checked walking and reading poses, advancing normal playback,
  completion, half-speed control, pocket/read seeks and keyboard timeline advance.
  Inspected 832x720 and 390x844 layouts; controls remained visible without overlap.
  Console warning/error capture: empty. Window greenery remains inside the glass.
- Tests cannot certify natural movement; owner acceptance remains pending.
  Native screen-reader acceptance and the other study limitations remain open.
  No full backend/ML/database gate was run for this isolated frontend change.

### Commands and review

From `frontend`, with the installed `C:/Users/Rinay/Tools/flutter/bin/` binaries:

```powershell
dart.bat format lib/motion_preview.dart lib/features/learning_studio/presentation/motion_study test/walk_phone_motion_test.dart
flutter.bat test test/walk_phone_motion_test.dart test/detailed_decision_story_test.dart test/learning_games_test.dart
flutter.bat analyze
flutter.bat build web --release --no-wasm-dry-run --no-web-resources-cdn --target lib/motion_preview.dart --output build/web-motion-study-r3
dart.bat format --output=none --set-exit-if-changed lib/motion_preview.dart lib/features/learning_studio/presentation/motion_study test/walk_phone_motion_test.dart
```

From repository root:

```powershell
.venv/Scripts/python.exe scripts/audit_repository.py
.venv/Scripts/python.exe -m http.server 7371 --bind 127.0.0.1 --directory frontend/build/web-motion-study-r3
git diff --check
```

Open `http://127.0.0.1:7371/`, click Replay at normal speed, then use Half speed
or the timeline to inspect foot contacts. Click Read to compare the hand, phone
orientation and gaze with the supplied reference. Check identity remains fixed.
The readable phone-screen inset for actual stories is still planned, not part
of this study. Do not roll these movements into the games before visual approval.

Changed files: motion model, painter, motion tests, this report, assumptions,
decisions and testing documentation. Unrelated existing work stays unstaged.
The new loopback-only preview listener is PID 17804 (launcher 17032); keep it
running for review. All test/build/audit commands finished. No backend, database,
mail service or provider was started for this revision.
The superseded 7370 listener was stopped after command-line identity validation;
its launcher exited too. Other existing review servers were left untouched.
The temporary browser viewport override was reset after verification.

## Owner-requested revision 4 — continuous phone attachment

Date: 2026-10-04. Revision 3 was rejected for the extraction transition, not just
the final pose. Reproduced in the browser around 5.3 seconds: the case dangled
below the palm before moving up through it. Cause: the painter translated the
phone by 27 units relative to the hand during `gripSettle`, while separately
rotating the phone and leaving the palm fixed. The former wrist-anchor assertion
did not cover those painter-local changes; the final-pose raster test missed them.

Correction: remove `gripSettle` and the independent timed phone rotation. The palm,
fingers and phone now share one rigid grip transform coupled to the forearm. The
phone has a constant offset and local angle in that grip. Pocket clipping applies
to the complete grip before rotation, so hand and device emerge together. The
reading pose, gait, palette, window, runtime duration and product games are not
changed. This remains a review-only entrypoint with no backend or provider calls.

Frame-by-frame browser review of the first repair also exposed a layer-order
defect: the bottom of the case was drawn over the near-side palm. It is now
behind the palm/fingers, with a raster assertion that skin covers the gripped
portion at every post-extraction sample. No dark case segment pierces the palm.

Regression coverage now includes rigid attachment across extraction/read samples,
continuous forearm-coupled rotation, and actual rendered case pixels at 11 times
from inside the pocket through the final pose. All case pixels must fall within
the same transformed case bounds. This detects painter-only sliding/spinning,
not just a correct abstract wrist anchor. Final human movement acceptance is
still required; passing these tests is not a claim of natural animation.

During verification, three test-only brace-style lint findings were corrected;
no lint rules or test assertions were weakened. Final focused suites: **91 tests
passed**, 0 failed (15 seconds); final Flutter analysis: no issues (5.2 seconds).
Final release-Web preview build: pass (38.6 seconds), with only the existing
optional Cupertino font warning. Formatter: 3 files, zero changes; diff whitespace
check: pass. Final browser review checked extraction/lift frames around 4.8, 5.3
and 6.3 seconds, keyboard seeking, half-speed playback through completion, and
restored normal speed. Console warning/error capture was empty. The browser skill
checklist was followed using the available in-app browser control; its separate
CLI is unavailable. Temporary viewport override was reset after inspection.

Commands (from `frontend`, installed Flutter/Dart binaries as above):

```powershell
dart.bat format lib/features/learning_studio/presentation/motion_study test/walk_phone_motion_test.dart
flutter.bat test test/walk_phone_motion_test.dart test/detailed_decision_story_test.dart test/learning_games_test.dart
flutter.bat analyze
flutter.bat build web --release --no-wasm-dry-run --no-web-resources-cdn --target lib/motion_preview.dart --output build/web-motion-study-r4
dart.bat format --output=none --set-exit-if-changed lib/features/learning_studio/presentation/motion_study test/walk_phone_motion_test.dart
```

Serve from the repository root:

```powershell
.venv/Scripts/python.exe -m http.server 7373 --bind 127.0.0.1 --directory frontend/build/web-motion-study-r4
git diff --check
```

Review at `http://127.0.0.1:7373/`: Replay the entire sequence, or select Pocket,
enable Half speed and press Play. Inspect the grip while it clears the pocket,
not only the final Read position. The fixed grip still turns with the forearm;
the removed defect is independent motion inside the hand, not all rotation.

The final loopback listener is PID 30556 (launcher 19308), left running for owner
review. Superseded 7371/7372 listeners were identity-checked and stopped; their
launchers exited too. Test/build processes finished; no database, backend, mail
or external AI service was started. Other review servers are untouched.

Changed: the two motion-study source files, motion tests, assumptions, decisions,
testing documentation and this report. Pre-existing unrelated edits, deleted
fixtures and untracked projects remain unstaged. No game rollout or human
acceptance is claimed. The full backend/ML suites were not rerun; this is an
isolated visual correction, not a release gate. No new secrets, media assets,
telemetry, dependencies or raw user inputs are introduced by the patch.

## Human movement approval — 2026-10-07

The owner approved the corrected preview ("Yes, this is great!") and then
authorized one complete story followed by an approval stop. The earlier pending
movement entries above are historical. Movement is now accepted; the subsequent
bank-story pilot has its own pending human review in `V2_BANK_STORY_PILOT.md`.

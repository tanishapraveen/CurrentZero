# One-story pilot: Bank transfer alert

Date: 2026-10-07. Status: **IMPLEMENTED; HUMAN REVIEW PENDING**.

Subsequent owner review: **APPROVED**. The owner then authorized the remaining
seven stories. The sections below retain the original pilot's scope/evidence;
see `V2_DECISION_STORIES_ENSEMBLE.md` for the separately pending rollout review.

The owner approved the corrected walk/stop/phone/read motion and requested one
complete story, followed by an approval stop. This is that single pilot, not
acceptance of the rest of What Would You Do or the Learning Studio.

## Scope and behavior

- Story: `wwyd_bank`, using the existing three initial decisions and six terminal
  outcomes. Catalog content, answers, IDs, scoring and versions are unchanged.
- The original 9.8-second approved movement opens the story. Skin, hair, shirt,
  trousers, rigid phone grip and room/window geometry remain consistent.
- The phone close-up shows the speakerphone conversation, masked sign-in code,
  bank-card contact route, account screen and branch-specific notifications.
  Native text is readable by assistive technology; no real calls or requests occur.
- Initial decisions do not display correct/incorrect feedback. The second choice
  produces the governed terminal result; SUCCESS/FAIL appears after that scene.
  Successful endings have a brief, finite confetti burst. Facial reactions are
  subtle and never change the character's identity.
- Pause, replay and skip remain available. Reduced motion shows stills without
  confetti; replay cannot resubmit a terminal result.
- Only the bank story opts into this renderer in the actual game. Other decision
  stories, lessons, history, detector, authentication and persistence are unchanged.

## Entry point and limitations

Review: `http://127.0.0.1:7374/` (loopback only).

`frontend/lib/bank_story_preview.dart` loads the real bundled game catalog, uses
the same component as the product game, and validates the selected terminal ID
through the real local scoring function. It is deliberately isolated from login
and the backend, so **progress is not saved in this preview**. That limitation is
visible in the page footer. No analyzer fixtures or provider calls are involved.

This remains original vector illustration, not film, motion capture or live bank
software. After the opening, the character keeps the approved reading pose while
phone events change; this pilot does not invent new walking/phone-to-ear gestures.
All six branches are authored, not dynamically generated. There is no audio.
The code-exposure recovery path explicitly says that locking an account may limit
harm but does not undo sharing the code. It does not promise a refund or safety.

## Verification

Story boundary: real bundled catalog -> actual story component -> two choices ->
governed terminal ID -> local evaluation -> ending feedback/replay. No API boundary
exists in the isolated preview. The normal product renderer selection is covered
by widget tests; live authenticated progress persistence was not exercised here.

- Complete Flutter suite: **351 passed, 0 failed**, 74 seconds.
- New bank-specific suite: **10 passed, 0 failed**; all six terminal paths.
- Integration regression verifies only `wwyd_bank` receives the new renderer.
- Existing character geometry/raster, detailed-story, red-flag and game tests pass
  as part of the full suite.
- Static analysis: **no issues**, 28.8 seconds.
- Formatting: **7 files, 0 changes**.
- Review release-Web build: **pass**, 44.3 seconds.
- Normal application release-Web build: **pass**, 72.4 seconds. Both builds show
  the existing optional Cupertino-font warning; no such icons are used here.
- Catalog parity: **pass**; games digest remains
  `7a1c840c9dc874cd6c09bd553085ccd37eb875021b8c39a892e9bd11f760a142`.
- Repository privacy/secret/artifact audit: **all checks passed**; no sensitive
  tracked files or history secret matches. No new dependencies, secrets, raw user
  input, external media, telemetry or network destination contact were introduced.
- Whitespace check: pass (existing LF/CRLF normalization warnings only).

Initial verification found one brace-style lint issue and an overly exact
semantics-label test matcher (Flutter combines the phone label with its text).
The brace was corrected and the matcher now checks the label prefix, preserving
the actual accessible phone text. The final complete suite and analysis pass.
No lint rule, scoring rule or accessibility requirement was disabled.

Browser evidence: the real release build was inspected at the default desktop
viewport and at 390 x 844. All six endings were traversed. Opening movement,
paused extraction/lift states, speakerphone captions, independent-card-number
transition, code disclosure, transfer approval, recovery limitation and delayed
verdicts were observed. Keyboard activation worked for the app-checking path.
The 360px/200%-text/reduced-motion case is additionally automated. Console warning
and error capture was empty. Temporary viewport override is reset after review.
This follows the verification skill's complete-flow checklist, using the browser
control available in Codex; automated success is not human visual acceptance.

## Manual approval checklist

1. Watch the opening: walking, stopping, phone extraction and reading should match
   the approved study. Check the transition, not just the last pose.
2. Read the call and code in the close-up. Are they clear with minimal top text?
3. Try each first choice, then both follow-up choices (six endings). Check whether
   the phone changes make the consequence understandable before the verdict.
4. Inspect the successful recovery after sharing the code: its limitation must
   remain clear. Check the ending explanation and replay/skip controls.
5. Try a narrow window and keyboard. Decide whether this visual treatment is ready
   to use for other stories. No other story will be changed before approval.

## Files

- New: `bank_story_scene.dart`, `bank_story_preview.dart`, `bank_story_test.dart`.
- Updated: `detailed_decision_story.dart`, `learning_game_pages.dart`,
  `walk_phone_painter.dart`, `learning_games_test.dart`.
- Documentation: this report, assumptions, decisions, testing, movement-study
  approval record. Pre-existing limitations/manual-acceptance edits are preserved
  without including them in the feature commit.

## Commands

Installed SDK: `C:\Users\Rinay\Tools\flutter\bin`. Commands run from `frontend`
unless noted; tests/build output stays in ignored `build/`.

```powershell
dart.bat format lib/bank_story_preview.dart lib/features/learning_studio/presentation/decision_stories/bank_story_scene.dart lib/features/learning_studio/presentation/decision_stories/detailed_decision_story.dart lib/features/learning_studio/presentation/learning_game_pages.dart lib/features/learning_studio/presentation/motion_study/walk_phone_painter.dart test/bank_story_test.dart test/learning_games_test.dart
flutter.bat test test/bank_story_test.dart test/walk_phone_motion_test.dart test/detailed_decision_story_test.dart test/learning_games_test.dart
flutter.bat test test/bank_story_test.dart
flutter.bat test --reporter compact
flutter.bat analyze
dart.bat format --output=none --set-exit-if-changed lib/bank_story_preview.dart lib/features/learning_studio/presentation/decision_stories/bank_story_scene.dart lib/features/learning_studio/presentation/decision_stories/detailed_decision_story.dart lib/features/learning_studio/presentation/learning_game_pages.dart lib/features/learning_studio/presentation/motion_study/walk_phone_painter.dart test/bank_story_test.dart test/learning_games_test.dart
flutter.bat build web --release --no-wasm-dry-run --no-web-resources-cdn --target lib/bank_story_preview.dart --output build/web-bank-story-review
flutter.bat build web --release --no-wasm-dry-run --no-web-resources-cdn --target lib/main.dart --output build/web-bank-story-product-check
```

From repository root:

```powershell
.venv/Scripts/python.exe scripts/sync_learning_catalog.py --check
.venv/Scripts/python.exe scripts/audit_repository.py
.venv/Scripts/python.exe -m http.server 7374 --bind 127.0.0.1 --directory frontend/build/web-bank-story-review
git diff --check
git status --short
```

The server was launched hidden. Loopback listener PID 17764 (launcher 39764) is
left running for human review. Test/build/audit commands completed; no test
process is intentionally left running. To stop the review later, first verify
that the listener on 7374 is still this repository's Python static server, then
stop that exact process (and its matching launcher if still running). Do not
blindly reuse a PID from this report after it has been recycled.

No Docker, PostgreSQL, Mailpit, FastAPI or external provider was started. Existing
servers and unrelated worktree changes remain untouched. The focused feature
commit contains only the files listed above. Frozen V1 tag/release are unchanged.
Stop here for owner approval; do not roll the visual treatment into other stories.

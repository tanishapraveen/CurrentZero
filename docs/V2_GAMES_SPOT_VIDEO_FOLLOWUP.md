# Spot the Red Flags — video follow-up

Date: 2026-10-04. Starting commit: `7bf370fd675a83ff3d5660b0f5ec225dfb0937e4`.
Scope: the owner's recording and concise-instructions/direct-next request only.
Human acceptance of this correction remains pending.

## Findings and corrections

1. **Confirmed pointer bug.** In the library reminder, a wrapped tappable
   RichText phrase produced a rectangular Web accessibility hit area overlapping
   neighboring phrases. An actual browser coordinate click on “return it at the
   library desk” selected “You do not need to reply…” instead. Accessibility
   action clicks and native widget hit tests did not reproduce that browser
   overlay, explaining the previous coverage gap.
2. Keep glyph-level phrase clicks and native keyboard focus, but expose the
   intact message as read-only semantic text. The existing optional standard
   checkbox list provides labeled, checked Web keyboard/screen-reader controls.
   This avoids overlapping interactive text rectangles without turning messages
   into disconnected cards or opening real links.
3. The recording shows `PARCEL TEAM` for delivery and `FRAUD DEPARTMENT` for
   the separate bank example. Rename the latter `Bank Account Alerts` so its
   role is clearer. The parcel sender was not a fraud label.
4. Above each scene, retain the title, one selection instruction, and one short
   tap/underline instruction. Remove the repeated practice/context/vocabulary/
   inspection paragraphs. Necessary independently known facts remain visible as
   small saved-order, bookmark, account, loan-slip, or open-tab props. This keeps
   address comparisons fair without a long setup explanation.
5. Keep green correct, red missed, and amber mistaken selections plus inline
   explanations. Remove Spot's separate See why/consequence screen. A safe habit
   and Next example (or Finish round) follow the feedback directly. Next resets
   scroll to the start of the incoming scene.
6. Selecting no-warning clears marked clues; marking a clue clears no-warning.
   This prevents contradictory answers. Once submitted, answers remain locked.
   Other games still require their original review transition.

## Compatibility and boundaries

- Spot content revision: `1.4.0`. Schema/catalog versions remain unchanged.
  Versions 1.0.0–1.3.0 remain accepted for historical records.
- No correct-option IDs, points formula, detector behavior, lesson content,
  other-game content, authentication, provider configuration, or private research
  data changed. The bank option ID and neutral-answer meaning are unchanged.
- Catalog snapshots, digest pin and V2 OpenAPI version enumeration are regenerated.
  The V1 OpenAPI snapshot and immutable V1 release are untouched.
- No database, authentication or external-destination requests are needed for
  this bundled-catalog, session-only game preview. Authenticated persistence is
  not a claimed verification result.

## Automated verification

- Focused Flutter scene/game suite: **64 passed**, including new pointer,
  semantics, none-exclusivity and direct-next regressions; complete rounds of
  all four games; all twelve Spot scenes at 320px/200%/reduced motion.
- Final full Flutter suite: **280 passed** after the scroll adjustment.
  Flutter analysis: no issues. Format: **118 files, zero changes**.
  Local-validation regression p95: **31.565 ms**, under its 100 ms gate.
- Backend learning/catalog/service/API-contract suite: **112 passed**, one
  pre-existing Starlette/httpx deprecation warning.
- Ruff check/format and Bandit on education studio: pass.
- Backend mypy: pass, **123 source files**.
- OpenAPI and learning-catalog reproducibility: pass.
- Repository privacy/secret/artifact audit: all checks pass; no tracked
  sensitive environment files or executable model artifacts.
- Web release build: pass; existing Cupertino-font warning remains.
- Initial analysis found two missing-brace style hints in new tests; corrected.
  No test assertion or coverage threshold was relaxed.

## Browser evidence

- Original port-7363 build: reproduced wrong-neighbor selection with a physical
  coordinate click, not merely an accessibility action.
- Corrected build: library middle/first/wrapped-final phrases independently mark;
  unmarking the middle preserves both neighbors. Checkbox states agree.
- Tab/Space unmarks the expected checkbox. No-warning clears other choices.
- Library submission shows inline explanation and Next example without See why.
- Browser review found the next-scene scroll issue; a focused regression and
  correction were added before final handoff.
- Final Web build: direct library submission/Next returns to the top of the
  school example with cleared selection. No separate explanation route appears.
  Browser warning/error log query returned no entries. This is representative
  browser evidence, not a claim that all twelve scenarios were manually replayed.

## Commands

From the repository root unless a directory is specified:

```powershell
git rev-parse HEAD
git status --short
.\.venv\Scripts\python.exe scripts/sync_learning_catalog.py
.\.venv\Scripts\python.exe scripts/export_openapi.py
.\.venv\Scripts\python.exe scripts/sync_learning_catalog.py --check
.\.venv\Scripts\python.exe scripts/export_openapi.py --check
.\.venv\Scripts\python.exe -m pytest backend/tests/test_learning_game_catalog.py backend/tests/test_learning_studio_catalog.py backend/tests/test_learning_services.py backend/tests/test_contracts.py --no-cov -q
.\.venv\Scripts\ruff.exe check backend/src/security_analyzer_v1/education/studio backend/tests/test_learning_game_catalog.py
.\.venv\Scripts\ruff.exe format --check backend/src/security_analyzer_v1/education/studio backend/tests/test_learning_game_catalog.py
.\.venv\Scripts\bandit.exe -q -r backend/src/security_analyzer_v1/education/studio
.\.venv\Scripts\python.exe scripts/audit_repository.py
git diff --check
# backend/
..\.venv\Scripts\python.exe -m mypy
# frontend/; SDK: C:\Users\Rinay\Tools\flutter\bin
flutter test test/detailed_spot_scenes_test.dart test/learning_games_test.dart --reporter expanded
flutter test --reporter expanded
flutter analyze
dart format --output=none --set-exit-if-changed lib test
flutter build web --release --no-wasm-dry-run --no-web-resources-cdn --output build/web-spot-video-final --dart-define=API_BASE_URL=http://127.0.0.1:8000 --dart-define=ENABLE_ACCOUNT_SYSTEM=true --dart-define=ENABLE_V2_LEARNING_STUDIO=true
```

Video inspection: temporary `imageio-ffmpeg==0.6.0` installed with `--no-deps`
under `output/video-review-tools`; FFmpeg extracted local contact sheets at
1-second / 5-second / 10-second intervals. The recording was not uploaded,
copied into source, or committed. The sandboxed package request was network
blocked; the approved elevated download succeeded. No application dependency
or lockfile changed. Browser skills used the available CUA fallback because
the agent-browser CLI was not installed.

## Owner verification

1. Start the library example. Mark and unmark each underlined phrase, especially
   the middle phrase while the final phrase wraps onto another line.
2. Select no-warning, check the answer, then Next example. Verify you see the
   new scene from its top without an extra explanation screen.
3. Review bank and parcel: bank sender is Bank Account Alerts, delivery sender
   is PARCEL TEAM. Compare the delivery message with its short saved-order prop.
4. Try the optional checkbox list with Tab/Space and a narrow screen. Confirm
   instructions are brief and the scene still provides enough information.

## Limitations and preservation

Native screen-reader and child-comprehension human approval remain pending.
The existing optional phrase list is the Web assistive-control path; the message
itself is read as a whole. Synthetic scenes are Flutter drawings, not real
messages. No external URL, QR destination, provider or research dataset is used.
Full backend/ML/DB/Android release gates were not rerun for this focused game fix.

Existing owner edits in `KNOWN_LIMITATIONS.md` and `MANUAL_ACCEPTANCE.md`, six
removed screenshot fixtures, and unrelated untracked project/output directories
are preserved and excluded from this commit. No release tag is created or moved.

Stop for owner review; do not proceed to another game or sprint automatically.

## Process handoff

All test, analysis, build and video-extraction commands completed. No FastAPI,
PostgreSQL, Mailpit, provider worker or test browser driver was started here.
The intermediate 7364 server was stopped and replaced with the final build:

```powershell
.\.venv\Scripts\python.exe -m http.server 7364 --bind 127.0.0.1 --directory 'C:\Users\Rinay\Documents\New project\frontend\build\web-spot-video-final'
```

Review URL: `http://127.0.0.1:7364/?review=20261004-video-final#/learn/games/spot_the_red_flags?scenario=rf_benign_library`.
Stop the server with Ctrl+C in its own terminal. The old 7363 review server is
separate from the final build and should not be used to judge these corrections.

Files changed: the three Spot presentation files; game page/engine and digest
pin; two Flutter test files; canonical game catalog, digest, generated snapshots;
backend accepted content-version enum/test; V2 OpenAPI snapshot; assumptions,
decisions, testing, limitations, and this report. Only the new limitations
section is staged; the earlier owner-edited section remains unstaged.

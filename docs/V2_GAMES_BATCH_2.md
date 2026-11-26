# Game expansion — batch 2: What Would You Do

Date: 2026-10-04

Status: IMPLEMENTED; HUMAN VISUAL REVIEW PENDING; DATABASE GATE NOT PASSED

The owner approved Spot the Red Flags and authorized the six remaining decision
stories, requesting realistic, detailed animation and minimal introductory copy.
The two approved decision pilots, all lessons, other games and History Center
are not reopened by this batch.

## Delivery

| Story | Setting | Choice-dependent visual events |
| --- | --- | --- |
| Bank transfer alert | Kitchen, bank-card prop and phone | Lift phone to ear, end/reconnect call, code leaves the phone, account review |
| Unrequested password reset | Evening study | Message/form/account screen changes, password submission, repeated alerts, walking away |
| School QR giveaway | Locker hallway and poster | Inspect sticker, meet staff, cover sticker, share image, warning to friends |
| Fake technical support | Home workstation | Remote cursor opens files, connection cable separates, trusted scan, payment request |
| Friend's money request | School courtyard | Read chat, money leaves the phone, separate call, warning/report messages |
| Photo-ID request | Dining table, laptop and ID prop | ID leaves the device, additional upload, official account check, report exposure |

Each story preserves its three opening choices and two outcomes per choice:
18 first-choice branches and 36 terminal outcomes in this batch. These are
authored two-decision stories, not an open-ended simulation. Exact governed
IDs select visuals; no branch is inferred from an option's position.

The new actors have full bodies, articulated limbs, eyes, eyebrows, ears, hair,
hands, clothing seams and shoes. Identity and palette are fixed per story,
independent of emotion or outcome. Settings include furniture, windows,
lighting props, lockers and devices. These are original vector illustrations,
not photorealistic footage, generated video, or motion-capture animation.

Openings last seven seconds; consequences and endings last five seconds.
Pause/resume, replay and skip are available. Reduced motion exposes equivalent
still states and choices immediately. No audio, flashing alarm or timing score.
Only terminal choices produce SUCCESS/FAIL, explanation and success confetti.
Replay never records another attempt. Recovery after sharing data/payment does
not claim the disclosure was undone or the payment refunded.

The page begins with the story title and scene, not a context/instruction essay.
Essential dialogue and consequences remain in resizable text below the scene.
Native buttons carry the real choices; decorative screens do not collect input,
scan QR codes, contact destinations, send money, upload ID, or control devices.

## Files and compatibility

- `frontend/.../presentation/decision_stories/story_plans.dart`: six exact-ID
  visual plans and synthetic message copy.
- `story_actor.dart`: stable palettes and articulated full-body rendering.
- `story_scene.dart`: six environments and action-specific visual effects.
- `detailed_decision_story.dart`: accessible finite motion, choice sequencing,
  ending feedback, guarded one-time outcome callback.
- `learning_game_pages.dart`: route only the six new IDs into this renderer;
  approved pilot renderer remains byte-for-byte unchanged.
- What Would You Do content version advances from 1.1.0 to 1.2.0. Its challenge
  records, answer keys and scoring remain identical. Other game definitions
  remain identical. Canonical checksum, both snapshots and Dart digest updated.
- No API/schema/feature/policy version, route, database schema or migration
  changes. Historical versions remain supported.
- New focused test file and ending-timing regression in the existing game tests;
  backend version assertion updated.

## Automated evidence

- Full Flutter suite, sequential final run: **325 passed**, 0 failed (3m27s).
  Existing local-validation p95 gate: **46.193 ms < 100 ms**.
- New story tests: **45 passed** within the full run: complete 36-ending matrix,
  all six narrow/200%/reduced-motion scenes, catalog/identity bindings, recovery
  limits, keyboard activation, pause/skip/replay/disposal and one-time recording.
- Post-browser corrections: **76 focused game/story tests passed** (24s),
  including an explicit scene-aspect-ratio assertion at phone width. Browser
  review caught stretched mobile proportions and minor prop/pose alignment;
  the renderer now keeps uniform character proportions and the staff member
  faces the poster while covering it. Final story-only rerun: **45 passed** (8s).
- Focused backend catalog, learning service and contract tests: **112 passed**,
  0 failed; one existing Starlette/httpx deprecation warning.
- Ruff check and format: pass (8 targeted files); mypy: pass (123 sources);
  targeted Bandit: pass; Flutter analysis: pass; formatting: 124 files unchanged.
- Catalog/snapshot/checksum parity, OpenAPI reproducibility and repository
  privacy/secret/artifact audit: pass. No new dependencies or downloaded assets.
- Final Web release build: **pass**, 82.6s. The pre-existing optional Cupertino
  icon-font warning remains; Material icons used here are bundled and rendered.
- First iteration: three Dart compile errors and one brace lint were corrected.
  An accessibility-test handle needed explicit disposal before test completion.
  The first full run also exposed an old immediate-verdict assertion, now updated
  to assert no verdict until the ending finishes. Its unrelated timing gate was
  168.850 ms during concurrent build load; the threshold was not changed, and the
  complete sequential rerun passed at 46.193 ms. A later test-import ordering
  lint was corrected; the static check was rerun, not waived.

## Browser evidence

The real Flutter release build was exercised through the Codex browser because
the agent-browser CLI was unavailable. No endpoint mocks were inserted.

- All six openings rendered with distinct settings and actionable choices.
- Bank: separate bank call, reporting, SUCCESS, Continue, then Next challenge.
- Reset: email Cancel Reset, submit-password choice, FAIL with explanation.
- Support: allow remote access, moving cursor/file window, disconnect, SUCCESS.
- QR: 390px viewport, staff branch, changed scene and follow-up choices. The
  first phone-size view exposed a stretched aspect ratio; corrected in source
  and covered by a new layout assertion. The final port-7367 build was then
  inspected at 390px and confirmed to preserve the actor's proportions.
- Social and ID: actual opening scenes, full dialogue and first-choice controls
  inspected. Their terminal matrices are automated-tested, not claimed as 36
  individually browser-reviewed endings.
- Browser warning/error capture returned an empty list on the inspected runs.
- User acceptance of the new appearance/clarity remains pending.

## Commands

From repository root unless stated otherwise:

```powershell
.venv/Scripts/python.exe scripts/sync_learning_catalog.py
.venv/Scripts/python.exe scripts/sync_learning_catalog.py --check
.venv/Scripts/python.exe scripts/export_openapi.py --check
.venv/Scripts/python.exe -m pytest backend/tests/test_learning_game_catalog.py backend/tests/test_learning_studio_catalog.py backend/tests/test_learning_services.py backend/tests/test_contracts.py --no-cov -q
.venv/Scripts/python.exe -m ruff check backend/src/security_analyzer_v1/education/studio backend/tests/test_learning_game_catalog.py
.venv/Scripts/python.exe -m ruff format --check backend/src/security_analyzer_v1/education/studio backend/tests/test_learning_game_catalog.py
.venv/Scripts/python.exe -m bandit -r backend/src/security_analyzer_v1/education/studio -q
.venv/Scripts/python.exe scripts/audit_repository.py
git diff --check
```

From `backend`: `../.venv/Scripts/python.exe -m mypy src`.
From `frontend`, using `C:/Users/Rinay/Tools/flutter/bin/`:

```powershell
dart.bat format lib test
flutter.bat test test/detailed_decision_story_test.dart
flutter.bat test
flutter.bat test --concurrency=1
flutter.bat analyze
flutter.bat test test/detailed_decision_story_test.dart test/learning_games_test.dart
flutter.bat build web --release --no-wasm-dry-run --no-web-resources-cdn --output build/web-decision-review --dart-define=API_BASE_URL=http://127.0.0.1:8000 --dart-define=ENABLE_ACCOUNT_SYSTEM=true --dart-define=ENABLE_V2_LEARNING_STUDIO=true
```

## Human review

Final review: `http://127.0.0.1:7367/#/learn/games/what_would_you_do?scenario=wwyd_bank`.
The new loopback-only static server command is:

```powershell
.venv/Scripts/python.exe -m http.server 7367 --bind 127.0.0.1 --directory frontend/build/web-decision-review
```

Stop this preview with Ctrl+C in its serving session. Earlier temporary check
servers on 7365/7366 were stopped after final verification; the owner's
pre-existing 7363/7364 review servers are left untouched. Final server PID:
19576 (loopback-only). Tests/builds have exited. FastAPI 8000, database 5432/5433
and Mailpit 8025 had no listening sockets during these checks; no backend or
Docker service was started by this batch.

Starting commit: `7a94d80df8a8351d79cf05966a0f2388f9aeb383`, branch
`codex/v2-development`. The frozen V1 tag object remains
`ac3b4a69d4961a1ce453d8745c24280f6a65972f`. The existing unrelated edits in
KNOWN_LIMITATIONS/MANUAL_ACCEPTANCE, six deleted screenshot fixtures, and
untracked project/output folders were preserved and excluded from this batch.

Review the six new scenarios: `wwyd_bank`, `wwyd_reset`, `wwyd_qr`,
`wwyd_support`, `wwyd_social`, `wwyd_verify`. A `?scenario=` parameter after the
game's hash route pins that challenge first, including advanced stories.

1. Watch each opening. Are the people, objects, actions and message easy to follow?
2. Try a different first choice on replay; the resulting scene and next choices
   should change, without an early correct/incorrect verdict.
3. Reach a success and a failure. Check the explanation, recovery limitations,
   confetti, then Continue and Next challenge.
4. Pause, resume, skip and replay; try keyboard-only, narrow screen and reduced
   motion. These actions must not add duplicate points/attempts.

Owner visual/comprehension approval and native screen-reader review remain
pending. Backend authentication/database persistence is not established by this
session-only preview. The pre-existing Sprint 6B database gate is not waived.
Cross-game scoring/resize limitations remain separately tracked. No whole-sprint
closure, History Center implementation, empirical model or external AI change.

# What Would You Do: remaining seven stories

Date: 2026-10-07. Status: **IMPLEMENTED; HUMAN VISUAL REVIEW PENDING**.

## Authorization and scope

The owner approved the bank-story pilot at `24026ff3` and authorized the remaining
scenes with different characters, settings and messages, smooth movement, and a
two-person conversation if feasible. This delivery covers the other seven
existing decision stories. It does not reopen approved lessons, Spot the Red
Flags, the detector, History Center, authentication or persistence.

The approved bank story remains on `BankStoryScene`. All eight stories retain
the existing catalog, three initial choices, two endings per branch, terminal
IDs, scoring, versions and progress contract. No extra dataset, provider, media
dependency or external service is used.

## Cast and settings

| Story | Character | Setting and visual treatment |
| --- | --- | --- |
| Package redelivery | Maya | Apartment entrance, parcel message, payment picture and delivery-status changes |
| School account | Jules | School library, email, saved portal and support report on a computer |
| Password reset | Nora | Home study, reset email, account activity and security controls |
| QR poster | Eli and Ms. Rivera | School hallway, altered poster, face-to-face conversation and covered sticker |
| Fake technical support | Owen | Computer workspace, browser warning, remote cursor and disconnection |
| Friend asks for money | Leah | Courtyard, social messages, independently contacted friend and direct warnings |
| Identity verification | Theo | Cafe, ID request, pictured documents and exposure-reporting outcome |

Each principal character has a fixed skin/shirt/hair palette and hairstyle;
glasses and facial hair are character properties, not scene effects. Ms. Rivera
is present in the hallway before the conversation, rather than appearing midway
through it. Eli gradually looks up from the phone. Their captioned exchange is
shown in two named bubbles. There is no audio.

The seven settings are separately drawn. They share the approved side-profile
movement rig, planted-foot gait and rigid hand/phone transform. Computer stories
use an eased, fixed-length arm reach to the desk and do not extract a phone.
The courtyard starts with the character already reading. Outcome effects, device
transitions, gaze, conversation and brief success confetti use the same finite
controller; pause/replay/skip and reduced motion apply to them together.

## Readability and safety

- Complete fictional messages replace short fragments. Device close-ups appear
  beside the scene on wide screens and beneath it on narrow screens.
- The school/reset emails depict the buttons mentioned by their text. These are
  inert artwork, not interactive links or alternate game choices.
- QR art is deliberately non-decodable. URL labels do not launch destinations;
  pictured fields do not accept credentials or files. No calls, transfers,
  uploads, reports or account actions actually occur.
- Success/failure remains delayed until the terminal scene. Replaying cannot
  record another result. Existing answer keys are unchanged.
- Recovery wording does not promise refunds, removal of already shared ID copies,
  reversal of remote viewing, or that a clean scan guarantees safety.
- New scene controls sit above variable-height content so that they do not shift
  away during transitions. No extra introductory instruction wall was added.

## Implementation map

`LearningGamePlayPage` selects `DetailedDecisionStory` for all eight IDs.
The bank flag selects the accepted `BankStoryScene`; the other seven select
`EnsembleScene`. `ensemble_scripts.dart` maps every existing branch/end ID to a
typed `StoryBeat`, independent of scoring. `EnsembleScene` composes accessible
native screen text and `EnsemblePainter` room/actor art.
`walk_phone_appearance.dart` supplies immutable appearance parameters to the
existing painter, whose default palette/geometry preserve the bank study.

`decision_story_preview.dart` provides an isolated gallery using the real bundled
catalog, component and local terminal-ID evaluation. It has no API client and
**does not save progress**. That restriction is displayed in its footer. The main
product route uses these same scene components and its existing engine.

## Tests and results

- Final complete Flutter suite: **414 passed, 0 failed**.
- Focused pre-final motion/bank/ensemble run: **86 passed**; two additional
  inert-email-picture regressions subsequently passed in the full suite.
- Flutter analysis: **no issues**.
- Formatting, catalog digest parity and repository audit: passed.
- Review Web release build and main-product Web release build: passed.
- Both builds retain the pre-existing optional Cupertino icon-font warning.
  These scenes use Material icons; no Cupertino dependency was added to silence it.
- Tests cover all **42 new terminal paths**, all 63 branch/end bindings, fixed
  character identity in actual rendered pixels, continuous desk reach, existing
  phone-grip regressions, QR captions/pause/replay, exact-once scoring, 360px layout,
  200% text, reduced motion, keyboard use, gallery and actual product routing.
- An initial focused run exposed a genuine large-text header overflow and moving
  controls. Both were corrected. An initial complete run returned 411 pass/1 fail
  because the route test still expected the old prototype key; the assertion now
  checks the new school scene. No assertion or quality gate was removed.

Browser review followed the verification skill's complete-flow checklist. The
actual release build was opened locally; all seven settings and at least one
complete path per new story were inspected. Observed paths: parcel payment
failure; school bookmark/report; reset security/review; QR staff/removal;
remote-access disconnect; friend separate-contact/report; ID upload/stop/report.
The school choice was also activated by keyboard. The identity flow was checked
at 390 x 844; the viewport was restored. Movement/reach intermediate frames,
two-person dialogue, terminal explanations and responsive device text were
reviewed rather than only inspecting final poses. Local screenshots are under
`output/ensemble-review/` and are not part of the source commit.
After the final build reload, both pictured email buttons were verified in the
browser. Captured browser warning/error logs were empty.

## Limitations and approval gate

- These remain detailed vector illustrations using a shared rig, not motion
  capture, photorealism, voice acting, or completely bespoke joint animation for
  every branch. Some consequences are conveyed by the changing device display
  and caption rather than a new full-body action. Human naturalness review remains
  open; passing geometry tests is not a claim of human visual approval.
- Browser walkthrough covers representative paths; all 42 endings are covered
  by deterministic widget tests, not 42 separate manual walkthroughs.
- This preview does not exercise live login or saved progress. No backend/ML,
  Android build, live database integration or full release gate was rerun for this
  frontend-only change. This is not release readiness or approval of other games.
- Pre-existing edits to `KNOWN_LIMITATIONS.md`, `MANUAL_ACCEPTANCE.md`, removed QR/
  screenshot fixtures, and unrelated project directories remain untouched. This
  report records the current limitations without staging their unrelated edits.

Manual review:

1. Open the gallery and choose any story; watch the walking/reach/phone transition.
2. Try **QR poster -> Ask school staff -> Let staff remove and report** for the
   two-person exchange. Check faces, gaze, fixed appearances and caption timing.
3. Try a computer story and a phone story, including one unsuccessful ending and
   one recovery. Judge whether the pictured consequence matches the choice.
4. Check pause/replay/skip, a narrow window, keyboard activation and readability.
5. Use All stories or Continue -> Try another path / Next story to continue.

Stop for owner approval after delivery. Do not proceed to History Center or
declare the Learning Studio fully accepted on the strength of these tests.

## Commands

Installed SDK: `C:\Users\Rinay\Tools\flutter\bin`. Flutter commands run from
`frontend`, with outputs under ignored `build/`:

```powershell
dart.bat format lib/decision_story_preview.dart lib/features/learning_studio/presentation/decision_stories lib/features/learning_studio/presentation/motion_study/walk_phone_appearance.dart lib/features/learning_studio/presentation/motion_study/walk_phone_painter.dart lib/features/learning_studio/presentation/learning_game_pages.dart test/ensemble_story_test.dart test/app_navigation_test.dart test/learning_games_test.dart
dart.bat fix --apply --code=curly_braces_in_flow_control_structures lib/features/learning_studio/presentation/decision_stories
dart.bat fix --apply --code=directives_ordering lib/features/learning_studio/presentation/motion_study/walk_phone_painter.dart
flutter.bat test test/ensemble_story_test.dart test/bank_story_test.dart test/walk_phone_motion_test.dart --reporter compact
flutter.bat test --reporter compact
flutter.bat analyze
flutter.bat build web --release --no-wasm-dry-run --no-web-resources-cdn --target lib/decision_story_preview.dart --output build/web-ensemble-review
flutter.bat build web --release --no-wasm-dry-run --no-web-resources-cdn --target lib/main.dart --output build/web-ensemble-product-check
```

From repository root:

```powershell
.venv/Scripts/python.exe scripts/sync_learning_catalog.py --check
.venv/Scripts/python.exe scripts/audit_repository.py
.venv/Scripts/python.exe -m http.server 7375 --bind 127.0.0.1 --directory frontend/build/web-ensemble-review
git diff --check
git status --short
```

The static server is launched hidden, loopback-only, and left running for review
at `http://127.0.0.1:7375/`. Stop it later only after verifying that port 7375's
listener still belongs to this repository's `http.server` command; do not reuse
a historical PID blindly. No backend, Docker or external provider was started.
Existing unrelated services are not stopped by this task.
At final verification the loopback listener returned HTTP 200. Test, analyzer,
build and audit commands completed; no task-owned test process is left running.
The immutable V1 tag object and target remain
`ac3b4a69d4961a1ce453d8745c24280f6a65972f` and
`cf2c5ea716eac4341a9c382b0a95c600369c5d3c` respectively.

## Main-app rollout — 2026-10-09

Starting HEAD: `b9a37fa8f97a767447bb2aba8301ec9a07510abe`, branch
`codex/v2-development`. The owner accepted the corrected scenes/workstations
and explicitly requested incorporating the stories into the actual website.
This closes the visual-review hold for these stories, not unrelated acceptance
items or live account/database verification.

### Outcome and scope

The existing main-app source already routes all eight stories through the same
approved components as the gallery. No additional production-code transplant
was needed. The normal **Learn -> Games -> What Would You Do** flow retains
terminal-only scoring, the existing progress controller, and server-authoritative
account persistence. The accepted illustrations, rig, device close-ups, story
choices and catalog versions were not changed.

Added 16 product-page regressions: a success and a failure ending for each of
`wwyd_package`, `wwyd_school`, `wwyd_bank`, `wwyd_reset`, `wwyd_qr`,
`wwyd_support`, `wwyd_social` and `wwyd_verify`. Each asserts no result is recorded
after the first choice, the correct terminal ID/story/content version is recorded
once, animation replay does not submit again, and the normal Path review/Next
challenge transition opens another story. The gateway is a test double; this
does not prove a PostgreSQL save.

The main entrypoint was built with Learning Studio/accounts enabled into
`frontend/build/web-product-stories`. A fresh loopback origin at port 7378 serves
that main app, not `decision_story_preview.dart`. HTTP checks returned 200 for
the index, bootstrap, compiled app and versioned game snapshot. The app tab was
requested through Codex; the UI tool reported it queued. Neither that result nor
HTTP success is a rendered-browser verification claim.

### Results

| Check | Result |
| --- | --- |
| Focused Flutter game + navigation suites | 66 passed, 0 failed |
| Complete Flutter suite | 448 passed, 0 failed |
| Dart formatting | 137 files, 0 changes |
| Dart static analysis | No issues |
| Main app Web release build | Passed in 46.2 seconds |
| Backend learning catalog/game/service suites | 104 passed, 0 failed |
| Catalog reproducibility | Passed; lesson/game digests unchanged |
| Repository privacy/secret/artifact audit | Passed; zero matched secret patterns |
| V1 tag and target | Unchanged |
| Live browser walkthrough | BLOCKED: browser tool sandbox initialization failed |
| PostgreSQL progress integration | BLOCKED / NOT RUN: Docker engine did not answer |

The first focused run had 50 passes and 16 failures in a new assertion that
compared a record containing a Dart List by identity. The payloads were correct;
asserting each scalar field and the list contents independently fixed the test.
No product behavior or gate was changed to make it pass. The final focused and
full runs above include the corrected assertions.

Warnings: the existing optional Cupertino font-family build warning remains.
Backend tests reported the existing Starlette/httpx deprecation and inability
to write the local pytest cache. Neither prevented test execution. No dependencies
were installed and no warning was silenced by changing runtime behavior.

### Live runtime limitation and shutdown

Docker Desktop was started hidden from its existing per-user installation.
Read-only `docker version` and `docker info` calls then hung without returning
engine status. Only those exact diagnostic child processes were stopped after
checking their parent/command. No WSL, Docker settings, components, images,
credentials, volumes or databases were reset. The Docker application remains
open for the owner to inspect. No Compose start, migrations or FastAPI start
were attempted while engine readiness was unknown.

Consequently the main app currently offers only its existing anonymous bundled
learning/game behavior. Login, analysis and database saves are unavailable;
accounts were not disabled and no save is mocked in the product. The backend
and PostgreSQL/Mailpit ports had no listeners. Restore Docker and follow
`SETUP.md` before testing those features. Port 7378 must be explicitly included
in backend CORS if used for the connected flow; otherwise use documented 7357.

All test/build/analysis commands ended. The new static server is intentionally
left running for review (launch PID 39732, which must be reverified before later
shutdown). To stop it, inspect the listener on 7378 and its process command;
stop only the process serving this repository's `web-product-stories` directory.
Do not stop an unrelated process or use a stale PID blindly. Earlier preview
servers were not changed. No provider calls, real user submissions, secret output,
research-data access, Android build or release-wide acceptance claim occurred.

### Commands

From `frontend` (the installed SDK is `C:\Users\Rinay\Tools\flutter\bin`):

```powershell
dart.bat format test/learning_games_test.dart
flutter.bat test test/learning_games_test.dart test/app_navigation_test.dart --reporter compact
dart.bat format --output=none --set-exit-if-changed lib test
dart.bat analyze
flutter.bat test --reporter compact
flutter.bat build web --release --no-wasm-dry-run --no-web-resources-cdn --target=lib/main.dart --output=build/web-product-stories --dart-define=API_BASE_URL=http://127.0.0.1:8000 --dart-define=ENABLE_ACCOUNT_SYSTEM=true --dart-define=ENABLE_V2_LEARNING_STUDIO=true --dart-define=ENABLE_INVESTIGATOR_V2=true
```

From `backend`:

```powershell
..\.venv\Scripts\python.exe -m pytest tests/test_learning_studio_catalog.py tests/test_learning_game_catalog.py tests/test_learning_services.py --no-cov -q
```

From repository root:

```powershell
.\.venv\Scripts\python.exe scripts/sync_learning_catalog.py --check
.\.venv\Scripts\python.exe scripts/audit_repository.py
git diff --check
git status --short
git rev-parse HEAD
git rev-parse v1.0.0
git rev-parse 'v1.0.0^{}'
Start-Process -FilePath "$env:LOCALAPPDATA\Programs\DockerDesktop\Docker Desktop.exe" -WindowStyle Hidden
& "$env:LOCALAPPDATA\Programs\DockerDesktop\resources\bin\docker.exe" version --format '{{.Server.Version}}'
& "$env:LOCALAPPDATA\Programs\DockerDesktop\resources\bin\docker.exe" info --format '{{.OSType}}'
.\.venv\Scripts\python.exe -m http.server 7378 --bind 127.0.0.1 --directory frontend/build/web-product-stories
```

The server was launched hidden with stdout/stderr redirected under ignored
`frontend/build/`. `Get-NetTCPConnection`/`Get-CimInstance` were used for scoped
process checks; `Invoke-WebRequest` checked only the loopback static paths above.
No environment dump or secret file contents were printed.

### Manual follow-up and files

1. Open the main website's Learn -> Games -> What Would You Do, rather than
   the standalone gallery. Check a phone, computer and two-character story.
2. Make a first choice, then a terminal choice; check the delayed verdict and
   explanation. Replay animation and continue to another story without a reset
   or duplicate result. Try keyboard, Skip, Pause and reduced motion.
3. Anonymous completion must remain session-only. After Docker/API restoration,
   sign in with a disposable local account and verify a CSRF-protected ending
   save and completion; reload owned progress and verify no replay XP farming.
4. Run the existing isolated PostgreSQL learning integration suite, then perform
   a fresh browser walkthrough. These two checks are outstanding, not waived.

Changed: `frontend/test/learning_games_test.dart`; setup, testing, architecture,
assumptions, decisions, this report, the Sprint 6B review status and V2 roadmap.
The roadmap now contains an explicitly provisional History Lab plan. No History
Lab component/schema/migration was implemented. Pre-existing changes to
`KNOWN_LIMITATIONS.md` and `MANUAL_ACCEPTANCE.md`, six removed screenshot fixtures,
and unrelated project/output directories remain untouched and excluded from
the focused commit. Current rollout limitations are recorded here instead of
overwriting those dirty documents. Stop for the live gate and History Lab scope
confirmation; do not start its pilot automatically.

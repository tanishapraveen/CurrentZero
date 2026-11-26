# Learning Studio closure

Status: ALL 24 LESSONS HUMAN-APPROVED — DATABASE GATE STILL BLOCKED

2026-10-03 follow-up: the owner explicitly approved all lessons, including the
17 closure lessons. This supersedes the earlier content-review-pending status
below, but does not waive the separate database integration or specialist
screen-reader checks. Game expansion is tracked in `V2_GAMES_BATCH_1.md`.

The owner approved the seven lesson pilots and the specifically modified game
scenarios, then approved the closure plan on 2026-10-03. The latest instruction
prioritizes clear explanations for young beginners and distinct experiences over
the October 8 stretch target. This is not approval of unseen closure content or
of every historical accessibility row.

## Scope

Preserve Social Engineering Basics, Suspicious URLs, Supply-Chain Risk, URL
Encoding, MFA Basics, QR Phishing, and Malware vs Phishing. Preserve approved
games. Develop the remaining 17 lessons listed below. History Center design is
deferred to a separate conversation; no interpretation of its scope is adopted.

| Lesson | Main learner experience | Idea explicitly taught |
| --- | --- | --- |
| What phishing is | Unpack a pretend prize message | A believable message can ask for something that puts you at risk |
| Risk vs Confidence | Change how much of an example is visible | Possible harm and strength of evidence answer different questions |
| Safe verification | Trace two routes to a club | Use contact information you already knew, outside the suspicious message |
| Password and account security | Try a leaked key against three account doors | Reusing a password can expose more than one account |
| Personal information safety | Pack only needed details for a club form | Some information belongs with trusted people, not every form |
| Lookalike domains | Compare signboards and real website names | Familiar words can be placed inside a different address |
| Urgency and pressure | Pause an animated deadline | Time pressure can rush a decision; a deadline is not proof |
| Credential requests | Follow a code to a sign-in door or another person | A sign-in code can let someone into an account |
| Payment scams | Turn a gift card over and follow the code | Sending a code can give another person the money |
| Delivery scams | Match a delivery claim to a known order | An expected parcel does not authenticate an unrelated message |
| Email and SMS impersonation | Compare identical name badges and a known contact | A name or photo alone does not identify a sender |
| Screenshot-based scams | Compare an editable picture with the real account | A picture of a result does not prove the result occurred |
| Domain structure | Explore an address using a building analogy | Connection, website name, and page location do different jobs |
| Homoglyphs and IDNs | Inspect similar letters under a magnifier | Similar-looking letters can differ; other languages are not unsafe |
| Redirect concepts | Follow an illustrated link journey | A link can send a browser onward; an unseen endpoint remains unknown |
| Network security basics | Move a guest device between network areas | Separating access can limit where trouble spreads |
| Incident response basics | Build a calm help sequence | Stop, tell a trusted adult, and follow appropriate help |

## Implementation and compatibility

- Topic-specific Flutter teaching and interaction modules use the existing
  catalog IDs, completion component, account boundary, and progress gateway.
- Lesson navigation may be shared. The teaching mechanics and arrangement are
  authored per topic; no mandatory identical sequence or animation quota.
- Guided explorations are local to the lesson. The existing governed final
  check continues to record real answer IDs through the current controller.
- Terms appearing in the final check are explained before that check. No
  learner is asked to enter a password, code, payment, or personal information.
- The same character renderer and fixed identity are used whenever a person
  appears. Scenes change action or expression, never identity or clothing.
- Animation is finite, pausable/replayable where applicable, silent, and has
  equivalent reduced-motion states. Information never depends on timing.
- No new service, data source, dependency, detector behavior, or API is needed.
- Each rewritten lesson is version `1.1.0`; seven approved pilots remain
  `1.0.0`. Existing final questions and server scoring authority are unchanged.
  Historical records are retained, but current completion/resume uses only
  matching content versions. This closes a regression where old lessons could
  appear to complete their materially changed replacements.
- Canonical catalog data continues to govern IDs, versions, questions, and
  progress. Authored teaching and guided activities live in the typed Flutter
  `presentation/closure/` module and require their own content review.

## Review playlist

Use `http://127.0.0.1:7359/?review=20261003-closure-final#/learn` for the fresh
local build while its preview server is running. This static review supports
anonymous lessons without a backend; account saves require the normal local
FastAPI/PostgreSQL environment from `SETUP.md`.

Start with **Password and account security**, **Screenshot-based scams**, and
**Domain structure** to compare very different visual mechanics. Then review
the remaining entries in the scope table. For each:

1. Read the first explanation as someone who has never heard the term before.
   Flag any word, sentence, or action that still needs an adult explanation.
2. Explore every activity option. Confirm each change shows a consequence or
   useful comparison, rather than only moving text.
3. Read the ordinary/contrasting example before the final question. Deliberately
   choose an incorrect final answer in one lesson and check the explanation.
4. Complete and revisit. Anonymous completion should survive navigation but
   not a fresh browser session or account switch; it must not claim to be saved.
5. Try keyboard navigation, a narrow screen, larger text, and reduced motion.
   Ensure the same meaning is available without animation, sound, or color.

The activities are original synthetic illustrations. They do not contact a
destination, request private information, play audio, or use an external LLM.
Readers may still need a trusted adult's help: no reading-age validation or
child usability study has been performed. Human screen-reader review remains
pending; automated semantics checks are not a substitute.

## Verification evidence — 2026-10-03

| Check | Result |
| --- | --- |
| Full Flutter suite | 233 passed; no failed tests; local validation p95 31.343 ms |
| New closure test file | 44 tests, included above: all 17 full flows; all 17 at 320px, 200% text and reduced motion; consequence, routing, account-boundary, version, keyboard and animation checks |
| Flutter formatting / analysis | 114 files checked, no formatting changes needed; final analysis: no issues |
| Backend learning catalog, game and service suites | 95 passed, one pre-existing Starlette/httpx deprecation warning |
| Ruff / format, changed Python files | All passed; three files formatted |
| Backend mypy | No issues in 123 source files |
| Bandit, learning studio package | Passed, no findings |
| Web release build | Passed in 61.2 seconds; pre-existing Cupertino font-family warning remains |
| Lesson/game catalog reproducibility | Byte/digest parity passed; game digest unchanged |
| Repository audit / diff whitespace | Passed; zero detected secret-pattern matches or tracked private/executable model artifacts |
| PostgreSQL learning-progress integration | BLOCKED / NOT RUN: Docker Linux engine unavailable after bounded startup attempts |
| Native screen-reader, young-reader comprehension, owner review of new 17 | PENDING; not substituted by automated tests |

Browser checks on the real Flutter release app covered all 17 initial routes,
direct teaching before application, reused-versus-separate account keys,
editable screenshot versus unchanged account balance, and the incident help
sequence through an incorrect final answer and explicit anonymous completion.
The app reported session-only completion without claiming account persistence.
No browser warnings/errors were observed in these flows. The fresh final build
also rendered the Domain Structure lesson and its address-building workshop.
The 320px responsive layout was inspected; all-stage 200% text/reduced-motion
coverage is automated, not a claim of human assistive-technology certification.

A reused preview origin briefly mixed old cached JavaScript with the new
versioned catalog and showed a safe load error. A fresh origin on port 7359
loaded the final release assets successfully. Query strings on the top-level
page alone do not invalidate separately cached Flutter assets. This is a local
static-preview limitation, not a reason to remove catalog integrity checks.

Earlier test-only failures were corrected: an ambiguous heading/button finder,
semantics cleanup order, and an outdated route-key assertion. One missing-brace
analysis warning in the version filter was fixed. Final analysis and the build
are clean apart from the disclosed existing font warning.

### Commands

From the repository, unless a working directory is stated:

```powershell
.\.venv\Scripts\python.exe scripts/sync_learning_catalog.py
.\.venv\Scripts\python.exe scripts/sync_learning_catalog.py --check
.\.venv\Scripts\python.exe scripts/audit_repository.py
git diff --check
```

From `frontend`:

```powershell
& 'C:\Users\Rinay\Tools\flutter\bin\dart.bat' format lib test
& 'C:\Users\Rinay\Tools\flutter\bin\dart.bat' format --output=none --set-exit-if-changed lib test
& 'C:\Users\Rinay\Tools\flutter\bin\flutter.bat' analyze
& 'C:\Users\Rinay\Tools\flutter\bin\flutter.bat' test --reporter compact
& 'C:\Users\Rinay\Tools\flutter\bin\flutter.bat' build web --release --no-wasm-dry-run --no-web-resources-cdn --dart-define=API_BASE_URL=http://127.0.0.1:8000 --dart-define=ENABLE_ACCOUNT_SYSTEM=true --dart-define=ENABLE_V2_LEARNING_STUDIO=true
```

From `backend`:

```powershell
..\.venv\Scripts\python.exe -m pytest tests/test_learning_studio_catalog.py tests/test_learning_game_catalog.py tests/test_learning_services.py --no-cov -q
..\.venv\Scripts\python.exe -m ruff check src/security_analyzer_v1/education/studio/service.py tests/test_learning_studio_catalog.py tests/integration/test_learning_studio_progress.py
..\.venv\Scripts\python.exe -m ruff format --check src/security_analyzer_v1/education/studio/service.py tests/test_learning_studio_catalog.py tests/integration/test_learning_studio_progress.py
..\.venv\Scripts\python.exe -m mypy
..\.venv\Scripts\python.exe -m bandit -q -r src/security_analyzer_v1/education/studio
```

Local service checks used the existing Docker executable's `info`, `desktop
status`, and `desktop start`. Startup did not produce an available engine;
the waiting diagnostic process was stopped. No system settings were changed.
The blocked follow-up, once Docker is available, is:

```powershell
./scripts/local_services.ps1 start
.\.venv\Scripts\python.exe scripts/run_postgres_tests.py tests/integration/test_learning_studio_progress.py --no-cov -q
./scripts/local_services.ps1 stop
```

The review server uses:

```powershell
.\.venv\Scripts\python.exe -m http.server 7359 --bind 127.0.0.1 --directory 'C:\Users\Rinay\Documents\New project\frontend\build\web'
```

### Files and remaining scope

- New: four `frontend/.../presentation/closure/` modules, the closure widget
  suite, and this report.
- Updated: lesson routing; version-aware Flutter progress DTO/controller;
  backend current-version resume selection and regressions; catalog versions,
  snapshots and digest; navigation assertion; integration fixture version;
  assumptions, decisions, limitations, architecture, testing, setup, and review
  governance documents.
- No approved pilot renderer, game scenario, game catalog, detector, account
  security control, API schema, or database migration was changed.
- Synthetic teaching scenes are real interactions, not a simulated detector or
  live account. Widget gateways are test doubles; database acceptance remains
  separately blocked and must not be described as passed.
- No Android build, provider call, dataset access, research rerun, History
  Center expansion, public deployment, or new dependency was part of this work.
- Existing unrelated worktree edits/deleted screenshot fixtures and project
  directories were preserved and excluded from the focused commit.

### Handoff process state

All test/build and Docker diagnostic commands have ended. No FastAPI,
PostgreSQL, or Mailpit listener was present on the checked local service ports.
The new static review server is intentionally left on localhost port 7359;
stop it with Ctrl+C in its terminal. The temporary port 7358 review server was
stopped. The pre-existing port 7357 server was not disturbed. The working tree
is not globally clean because the owner's unrelated changes remain preserved.
No V1 tag or release metadata was changed. Stop here for the blocked database
gate and owner review; do not begin History Center work.

## Acceptance

1. Every remaining lesson explains its terms before guided exploration or the
   final question, includes a concrete contrasting case, and gives a safer habit.
2. All 17 interactions can be completed using pointer or keyboard; screen-reader
   names and announced feedback describe the same outcome.
3. Widget checks cover normal flow, wrong answers/retry, completion, revisiting,
   account-boundary behavior, 320px/200% text, and reduced motion.
4. Full Flutter tests, analysis, format, Web build, catalog reproducibility,
   relevant backend learning tests, and repository checks pass.
5. Fresh browser walkthrough covers all 17 routes and representative interactive
   flows. Automated inspection does not substitute for the owner's human review.
6. Provide a review playlist, actual results, limitations, commands, and focused
   commits. Stop for review before any History Center implementation.

## Schedule

October 8 is a stretch target for closure plus the separately scoped History
Center. Clarity and variety take priority over this target. No completion date
for the History Center is promised before its requirements are agreed.

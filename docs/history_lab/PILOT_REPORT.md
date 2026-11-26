# History Lab documentary foundation checkpoint

Date: 2026-10-09. Starting commit:
`64ac93f795e83fb0df334906d76fcccb7aa4fbfd` on `codex/v2-development`.

**Classification: SOURCE_HANDOFF_READY / REAL_MEDIA_VALIDATION_BLOCKED.**
This is the owner's expressly authorized fallback, not completion of the full
cinematic pilot. No Jitter-authored motion, runtime export, Flutter media proof
or cross-platform performance result is claimed. Stop for the authoring/export
handoff and owner review. The complete documentary is not implemented.

## Artwork refinement 2 — owner-requested visual correction

The handoff classification above remains unchanged. Starting commit for this
refinement: `b0062f538c10e05d1b488a7e78dc71eaf64b5247`. The owner rejected the
hand-drawn map geometry and requested richer, more believable detail. This
revision is **awaiting human artwork review**, not approved cinematic output.

- Rebuilt the CRT housing, bevels, vents, support, desktop drives, individual
  keyboard keys, mouse, desk contact and lighting. The inbox now has readable
  generic interface labels; it invents no sender or private message.
- Replaced approximate polygons with 127 Natural Earth public-domain land
  polygons, using a Natural Earth 1 projection. Original publisher bytes and
  SHA-256 are retained. Land colors are decorative, never an infection heatmap.
- Updated S1/S4 anchors, S5 resting map and S2/S6 shared inbox derivatives for
  consistency. S3 remains storyboard-level; no full-sequence polish is claimed.
- Removed the center dot from S5 to avoid suggesting an outbreak location.
- Added a deterministic offline artwork composer, source provenance and
  projection-formula license. No application dependency was installed.
- Preserved all captions, shot timings, claim IDs, schemas, detector behavior,
  product routes and real-export-pending status. Only S4's accessible scene
  description now accurately describes the sourced geography.
- Thirteen SVGs total **246,313 bytes**, under the unchanged **250,000-byte**
  source-package budget. Largest SVG: **47,525 bytes**. The complete 19-file
  source/review package is **412,068 bytes**, including the unmodified
  138,160-byte public-domain geographic input. These are not movie sizes.
- Geographic path simplification removes at most 0.2 source pixels of deviation;
  coordinate rounding is 0.1px. Relative paths are derived from rounded absolute
  positions to avoid accumulated drift. No geographic data was replaced to
  make the old budget pass.
- **158 tests passed**, one existing Starlette/httpx deprecation warning.
  The 19 new tests cover geography, projection, simplification, path fidelity,
  shared components, safe text, source reproducibility and static-review honesty.
- Ruff formatting/lint, strict mypy, Bandit, source validation, catalog parity
  and repository audit passed. Six 1280x720 source frames plus contact sheet were
  rendered and visually inspected. Web media/Android playback was not run.
- First generator run failed on an XML serialization import; corrected without
  moving parsing away from defusedxml. First expanded test run: **157 passed /
  1 failed** due to a mistyped expected equatorial coordinate. The test now uses
  the independent closed-form equatorial expression; no tolerance was loosened.
- Browser control failed to initialize with the existing Windows sandbox error.
  The Computer Use skill guided the browser check; no substitute browser-control
  mechanism was used. The review HTML and both revised SVGs return HTTP 200.
  The app queued the request to show the updated review; live interaction is
  not claimed verified. PNG inspection is a source-art check only.
- No Jitter editing/export, product media, runtime AI, new incidents, hypothetical
  branches or changes to approved lessons/games were introduced.
- Test/render processes exited. The existing loopback-only review server on
  7379 stays running; other services and pre-existing dirty files are untouched.

### Review the two visual anchors

1. Open [Computer close-up](http://127.0.0.1:7379/review.html?review=art-r2&shot=S1).
   Check whether the casing, desk, keyboard and readable inbox feel coherent.
2. Open [Geographic map](http://127.0.0.1:7379/review.html?review=art-r2&shot=S4).
   Check coastline recognizability, composition, contrast and level of detail.
3. Previous/Next are **storyboard-only** controls. Final documentary playback
   still requires only Play; this refinement adds no learner interactions.
4. Approve or revise the artwork before expanding polish or building motion.
   Jitter import, actual easing/camera flow, export fidelity, Flutter playback,
   narrow-screen/large-text accessibility and Web/Android performance remain
   unpassed. Gradient/font import must be checked in the genuine exports.

Additional commands from repository root:

```powershell
.\.venv\Scripts\python.exe scripts/build_history_artwork.py
.\.venv\Scripts\python.exe scripts/build_history_artwork.py --check
.\.venv\Scripts\python.exe scripts/validate_history_pilot.py
.\.venv\Scripts\python.exe -m ruff format --check --config backend/pyproject.toml scripts/build_history_artwork.py scripts/validate_history_pilot.py backend/tests/test_history_artwork.py backend/tests/test_history_pilot_package.py
.\.venv\Scripts\python.exe -m ruff check --config backend/pyproject.toml scripts/build_history_artwork.py scripts/validate_history_pilot.py backend/tests/test_history_artwork.py backend/tests/test_history_pilot_package.py
.\.venv\Scripts\python.exe -m mypy --strict scripts/build_history_artwork.py scripts/validate_history_pilot.py
.\.venv\Scripts\python.exe -m bandit -q scripts/build_history_artwork.py scripts/validate_history_pilot.py
```

From `backend`, with a verified new UUID-named repository-local base directory:

```powershell
..\.venv\Scripts\python.exe -m pytest tests/test_history_artwork.py tests/test_history_pilot_package.py tests/test_learning_studio_catalog.py tests/test_learning_game_catalog.py tests/test_learning_services.py --no-cov -p no:cacheprovider --basetemp $historyArtTestRoot -q
```

The existing render/catalog/repository commands below were also rerun. Existing
coverage thresholds were not changed. The geographic input is marked `-text`
in `.gitattributes` so Windows checkout cannot invalidate its publisher hash.
One focused artwork-refinement commit follows the checks; its ID is supplied in
the completion response. No release tags are changed.

## Deliverables and the requested checkpoint report

| Item | Result |
| --- | --- |
| 1. Factual research | Foundation complete: 15 claims with sources, locators, uncertainty and pilot-use status. Final full-incident copy is not frozen. |
| 2. Sources reviewed | GAO testimony dated May 10/18, 2000 and FBI testimony dated August 29, 2001; links and reviewed scope in `RESEARCH_AND_STORYBOARD.md` and `claims.json`. |
| 3. Uncertain/disputed claims | Exact worldwide infections, loss totals, first inbox/person, precise geographic sequence and legal aftermath are withheld or explicitly qualified. |
| 4. Pipeline recommendation | Jitter authoring; compare real Lottie and opaque MP4 exports in Flutter; use video where measured fidelity/cost warrants. WebM is optional, not assumed universal. |
| 5. Jitter usage | Manual authoring handoff required. Plugin discovery found no connector; browser control failed to initialize. No editor session, project, upload, AI call or paid purchase occurred. |
| 6. Lottie findings | Official docs warn of unsupported effects/player differences. This exact asset's fidelity is NOT TESTED. |
| 7. WebM/MP4 findings | Official export paths verified in documentation. Actual codecs, seeking, fidelity and decoding are NOT TESTED. Opaque MP4 is the initial comparison candidate. |
| 8. Flutter architecture | Distinct local-asset player/controller, one authoritative media clock, native captions/transcript, static reduced-motion mode. Specified in `PIPELINE_AND_PLAYER.md`; not implemented without real exports. |
| 9. Spike storyboard | Six original composition frames, claim-linked captions and scene descriptions. Static local reviewer available. |
| 10. Timing | S1 0–3.5; S2 3.5–7; S3 7–11; S4 11–15.5; S5 15.5–19.5; S6 19.5–24 seconds. 30 fps/720-frame target. |
| 11. Source assets created | Seven SVG components and six SVG composition keyframes. Original computer/interface artwork; the map derives from public-domain Natural Earth geometry. No stock imagery, person, malicious file or copyrighted product screenshot. |
| 12. Handoff | `docs/history_lab/JITTER_HANDOFF.md`: every shot's assets, layer order, starting/ending composition, entrances/exits, camera, scales, opacity, easing, captions, transitions, export and reduced-motion equivalent. |
| 13. Runtime exports | **None.** Export/provenance fields remain null. No hand-written file is represented as a Jitter export. |
| 14. One to ten | Ten source inbox instances and matched-object/stagger instructions are prepared. Jitter motion remains unbuilt. Counts are illustrative. |
| 15. Global expansion | Message-field and world source frames are prepared. The map uses sourced generalized geography with decorative gradients; no city dots or inferred first origin. Motion remains unbuilt. |
| 16. Pause/reveal | Resting world keyframe and four-second native-question timing are specified. It is a rhetorical documentary question, not a learner prompt. |
| 17. Zoom back | Three matched visual-scale stages and final inbox composition are specified; continuous movement still needs real Jitter authoring and review. |
| 18. Text overlays | Structured native-caption cues, separate from the text-free export plate. The static reviewer uses actual HTML text, not baked-in caption pixels. Flutter synchronization is pending. |
| 19. Reduced motion | Six static source frames, identical historical captions and scene descriptions are prepared. Final export stills must replace/confirm them for the Flutter equivalent. |
| 20. Transcript/accessibility | Full text/descriptions in JSON and the static review; keyboard-native review buttons with focus styles and no-script transcript. Flutter keyboard, screen-reader, large-text and reduced-motion acceptance NOT RUN. |
| 21. Web performance | NOT MEASURED for animation. Browser-control initialization failed and no media exists. Static HTTP serving does not count as playback proof. |
| 22. Android performance | NOT MEASURED; `adb devices` listed no connected device. No emulator installed. |
| 23. File sizes | Revision 2: 13 SVG sources total **246,313 bytes**; largest source frame **47,525 bytes**. Complete 19-file source/review package **412,068 bytes**, including pinned geographic source. Runtime animation size: unavailable, not zero-cost playback. |
| 24. Licensing | Original computer/interface vectors and public-domain Natural Earth land. Projection formula attribution/license retained; no third-party fonts bundled. Official Jitter ownership/export-plan guidance reviewed; complete terms and final account/export rights still need confirmation. Candidate package notices described, no dependencies added. |
| 25. Full storyboard | Draft 4-minute, nine shot-group outline only in `RESEARCH_AND_STORYBOARD.md`; no full film animated. |
| 26. Entry proposal | One landscape ILOVEYOU poster with duration, Watch story and secondary transcript after media validation. No Learning Studio/global redesign or live placeholder replacement yet. |
| 27. Files | Source package, two offline helper scripts, one test module, four History Lab documents and focused core documentation updates. Existing runtime files/catalogs are unchanged. |
| 28. Dependencies | None added or upgraded. Asset validator uses already-locked `defusedxml==0.7.1`; raster review uses the existing bundled Sharp tool, not an app dependency. |
| 29. Commit | One focused source-foundation/handoff commit; obtain exact ID from `git log -1` after commit. No tag created or changed. |
| 30. Local review | `http://127.0.0.1:7379/review.html`, static storyboard only. No movie Play button or pretend cinematic preview. |
| 31. Full-incident estimate | Provisional **40–80 focused work hours after pilot approval**: research/copy 6–10, motion authoring 18–36, integration/accessibility 8–16, testing/revisions 8–18. Not a calendar promise; excludes account/device/review waits. Replace with a measured estimate after the real 24-second pipeline is timed. |
| 32. Blockers | Working Jitter authoring access or returned genuine exports; owner's asset/export-plan confirmation; physical Android test device; functioning browser control; then actual performance/human review. |
| 33. Other incidents | Target, WannaCry and SolarWinds were NOT implemented. |
| 34. Hypothetical content | No hypothetical branch, defense choice, alternate ending or quiz added. The prior active plan was replaced. |
| 35. Unrelated features | Analyze, personal History, Results, Investigator, approved lessons/games, progress/accounts, detector, providers, research data and immutable V1 remain unchanged. |

## Original foundation verification (historical; current revision above)

- Focused package tests: **35 passed**.
- Combined package plus existing learning catalog/game/service regressions:
  **139 passed, 0 failed**, with one pre-existing Starlette/httpx warning.
- Ruff formatting/lint, strict mypy, Bandit and Node syntax checks passed.
- Six final source keyframes were rasterized with the installed offline renderer
  and visually inspected. The flat map-light ellipse was revised to a soft radial
  treatment; final source sizes above include this correction.
- Static review HTML and a final SVG keyframe returned HTTP 200 on loopback.
  The request to show the review tab was queued by the app. No actual browser
  interaction or browser accessibility pass is inferred from those results.
- Source audit validates timing, references, false completion claims, prohibited
  interaction/data flags, local path containment, inert SVGs and caption parity.
  These are meaningful assertions, not an animation-quality score.
- First test run: 10 passed/25 setup errors because an old Windows pytest temp
  directory was inaccessible. A fresh, explicitly scoped repository-local temp
  directory resolved setup; no test was removed. Existing cache was untouched.
- Initial static scan found an XML-parser warning and an assert guard. The audit
  now uses the existing hardened XML package and an explicit error branch. No
  runtime safety gate was weakened or disabled to obtain a pass.
- Existing Starlette/httpx deprecation warning remains in backend tests. No full
  Flutter/ML/PostgreSQL/Android suite is claimed: their production code and assets
  are untouched; media integration has not occurred.

## Commands

From repository root, using the existing Python environment:

```powershell
.\.venv\Scripts\python.exe scripts/validate_history_pilot.py
.\.venv\Scripts\python.exe -m ruff format --config backend/pyproject.toml scripts/validate_history_pilot.py backend/tests/test_history_pilot_package.py
.\.venv\Scripts\python.exe -m ruff check --config backend/pyproject.toml scripts/validate_history_pilot.py backend/tests/test_history_pilot_package.py
.\.venv\Scripts\python.exe -m mypy --strict scripts/validate_history_pilot.py
.\.venv\Scripts\python.exe -m bandit -q scripts/validate_history_pilot.py
.\.venv\Scripts\python.exe scripts/sync_learning_catalog.py --check
.\.venv\Scripts\python.exe scripts/audit_repository.py
git diff --check
git diff --name-only HEAD -- frontend/lib frontend/pubspec.yaml frontend/pubspec.lock backend/src shared/content/learning ml
```

From `backend`, with a fresh UUID-suffixed directory under
`frontend/build/history-pilot-tests-...` after checking its resolved absolute path:

```powershell
..\.venv\Scripts\python.exe -m pytest tests/test_history_pilot_package.py tests/test_learning_studio_catalog.py tests/test_learning_game_catalog.py tests/test_learning_services.py --no-cov -p no:cacheprovider --basetemp $historyTestRoot -q
```

The first focused invocation used just `tests/test_history_pilot_package.py`.
`--no-cov` scopes this offline helper check; it is not a replacement for the
backend's release coverage gate or a threshold change.

Other commands (installed Node path reported by workspace tooling):

```powershell
node scripts/render_history_storyboard.cjs '<reviewed local node_modules/Sharp path>'
node --check scripts/render_history_storyboard.cjs
adb devices
.\.venv\Scripts\python.exe -m http.server 7379 --bind 127.0.0.1 --directory shared/content/history_lab/iloveyou_2000
```

Actual Node executable:
`C:\Users\Rinay\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe`.
Sharp package:
`C:\Users\Rinay\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\node_modules\sharp`.
ADB: `C:\Users\Rinay\AppData\Local\Android\Sdk\platform-tools\adb.exe`.
The static server was started hidden with logs under ignored `frontend/build/`.
No existing service was replaced, and no environment or credential values were
printed. No provider/evaluation/research-private-data access occurred.

## Manual handoff and stop gate

1. Review the six stills and native captions. Judge composition and story order
   only; this cannot yet answer whether motion feels cinematic.
2. Follow the Jitter shot instructions using the seven supplied SVG components.
   Keep critical text separate, make the real Lottie/MP4 comparison exports and
   collect warnings/settings/provenance. Do not send app user content to Jitter.
3. Return the real exports and editable project revision. Only then implement
   the narrowly scoped Flutter adapters, compare fidelity, and run Web/Android
   and accessibility tests. Do not substitute synthetic playback for this gate.
4. Owner watches the actual 24-second result. If the cinematic checklist is not
   strongly positive, revise the pilot; do not animate the full incident yet.

The loopback static reviewer is intentionally left running. Stop it only after
verifying the current listener on 7379 belongs to this package's `http.server`
command; do not use a stale PID. Test/validation processes must have exited at
handoff. Pre-existing services and unrelated working-tree changes are preserved.
The worktree is not globally clean: pre-existing edits to known limitations and
manual acceptance, six deleted screenshot fixtures and unrelated directories are
excluded from this task's commit. Their content is not overwritten.

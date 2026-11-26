# ILOVEYOU — main-platform integration

Owner approval: 2026-10-10. Final integration verification: 2026-10-11.
Starting HEAD: `6a9bcf2882d2e00df57a7da06f7426c94f7e9c3f`.
Branch: `codex/v2-development`. Owner approved the narrated film and asked to
incorporate it into the actual platform. Only this incident is in scope.

## Result

**Learn -> Open History Lab -> Watch story -> Play** opens the approved 4:11
film inside the normal application shell. Direct route:
`#/learn/history/iloveyou_2000`. The saved-analysis `/history` route is unchanged.
The old four incident-preview cards are no longer the History Lab experience;
no second film, timeline game, quiz or completion credit was added.

One shared `NarratedFilmPlayer` serves the platform and old isolated preview.
It plays local, bundled H.264/AAC media, with no separate audio clock, provider
call, API key, user data, progress write or account prerequisite. It retains
captions, transcript/visual descriptions, chapters, replay and sound controls.
Reduced motion follows the app/OS preference and selects the approved narrated
still-scene movie. Switching mode never starts sound. Leaving the route pauses
audio even though Flutter keeps the covered route mounted; returning requires
Play. Disposing the page releases its decoder.
The History Lab body has a stable reparenting key across the app's responsive
navigation breakpoint, preserving playback, caption state and position on resize.

The film's two runtime MP4 hashes, all 48 narration lines, 58 captions, 19
chapters and 251-second timing are unchanged. The poster is an existing approved
frame, not a new illustration. The original source recording and prior exports
are preserved. There were no synthesis calls or credit purchases.

## Attribution and release boundary

The owner confirmed **ElevenLabs Free plan**. Official guidance checked on
2026-10-10 says Free-plan content has no commercial-use license and published
content must include `elevenlabs.io` or `11.ai` in its title:
[ElevenLabs publishing guidance](https://help.elevenlabs.io/hc/en-us/articles/13313564601361-Can-I-publish-the-content-I-generate-on-the-platform).

Both the listing and player use **ILOVEYOU · 2000 | elevenlabs.io**, with a
visible Free-plan, narrator and non-commercial-use credit. This local integration
does not establish commercial clearance or decide the legal status of a
particular competition, prize, workshop or distribution. Resolve that before
final public release. Exact library voice ID and settings are still unknown;
the filename is not treated as proof. No terms were accepted on the owner's
behalf and no plan was changed. A future paid subscription does not by itself
retroactively license this Free-plan recording commercially.

Generated MP4s remain ignored rather than being silently published in Git.
The approved text/timing manifest, captions and poster are tracked. A clean
checkout needs the retained, hash-matching local exports before video builds;
without them, the player provides an error and the bundled transcript remains
available. Do not claim source-only checkout contains the generated movies.
Scoped Git attributes preserve LF bytes in the generated caption/manifest files
so their reproducibility check is stable on Windows checkouts.

## Verification

**PASS — local main-platform integration.** Not a public-production release.

| Check | Result |
| --- | --- |
| Focused Flutter playback, navigation and learning suite | 48 passed, 0 failed |
| Film authoring/timing/source tests | 47 passed, 0 failed |
| Python history source/security regressions | 63 passed, 0 failed; existing Starlette deprecation warning |
| Flutter analysis and formatting | Pass; no analysis issues; 10 touched Dart files unchanged by format check |
| TypeScript and Prettier | Pass |
| Main `lib/main.dart` Web release build | Pass; existing Cupertino font warning remains |
| Actual Chrome main-app flow | Pass, all eight check groups below |
| Bundled media/source reproducibility and SHA-256 | Pass; approved normal/reduced files unchanged |
| Local asset HTTP checks | Page/manifest/captions/videos 200; 64-byte video range returned 206 |
| Privacy/repository scan and patch whitespace | Pass; zero secret matches or tracked environment files |
| Immutable V1 tag and commit | Unchanged |

Actual browser checks: Learn -> library -> Watch story; no autoplay and explicit
Play/Pause; sound/captions and HHS chapter jump; replay and reduced-motion decoder
through its ending; all 48 transcript lines and 19 visual descriptions; narrow/wide
resize preserves the player; leaving pauses sound and browser Back does not resume;
fresh direct film-route load plays without requiring catalog success. Observed
cache-cleared Play-to-progress time was **1,315.743 ms**, including harness waits,
not a performance percentile. Screenshots were inspected in the main app shell.

Final evidence: `tools/history_lab_motion/out/narration-r1/platform-browser-results.json`
and `platform-*.png`. **Zero external requests**, zero film/application console
errors. The stopped localhost API produced 10 failed local account/catalog
requests and 20 resource-console messages (duplicated by log observers), recorded
separately; these do not imply working login/analysis/persistence. Four cancelled
local video range requests during seek/mode changes are expected, not decode
failures. No accounts, messages, URLs, private data, tokens or secrets were used.

The existing full 251-second decoding and waveform results remain historical
evidence for unchanged media, not a new physical-device or agent-listening claim.
No Android build/device acceptance, full backend/ML release gate or human
screen-reader pass was performed for this focused integration. No dependency,
backend behavior, API schema, detector policy or authentication control changed.

Initial checks exposed two test-harness issues: Flutter's real bundle I/O and
decoder disposal needed explicit real-event-loop completion in widget tests;
the actual Learn page's lazy list needed scrolling before its History Lab button
could appear in browser semantics. Assertions were preserved, not weakened.
The first browser run also exposed a genuine main-theme Google symbol-font
fallback, including the custom filled-button text style during `Loading…`.
Both now use the already-bundled `HistorySymbols` font, with regression
assertions. No new font/dependency or screen redesign was added.
The initial browser failure is retained as
`tools/history_lab_motion/out/narration-r1/platform-browser-results-initial.json`.
Additional harness corrections recognize combined accessible card labels and
force a real document reload rather than a hash-only transition. Intermediate
`platform-browser-results-card-label.json`, `-refresh.json` and
`-loading-font.json` evidence is retained beside the final browser report.
The subsequent browser resize check exposed a product issue: the main shell
changed the player's parent at its navigation breakpoint, recreating the decoder.
A History-Lab-only stable subtree key fixes it. The widget regression now asserts
one decoder, no disposal and preserved captions through narrow/wide changes;
the browser also asserts the real video remains mounted. Initial evidence is
retained as `platform-browser-results-resize.json`.

## Files changed

- `frontend/lib/features/history_lab/data/history_film.dart`: title, route and
  Free-plan credit constants.
- `frontend/lib/features/history_lab/presentation/history_lab_page.dart` and
  `narrated_film_player.dart`: library and shared bundled player.
- `frontend/lib/history_narrated_preview.dart`: thin wrapper around that player.
- `frontend/lib/core/navigation/app_route.dart`, `app_shell.dart` and
  `frontend/lib/features/learning_studio/presentation/learning_studio_page.dart`:
  main-app navigation, feature gate and removal of superseded preview UI.
- `frontend/lib/core/theme/app_theme.dart`: existing local font fallback.
- `frontend/test/app_navigation_test.dart`, `history_narrated_preview_test.dart`:
  route, accessibility-layout and audio lifecycle regressions.
- `frontend/assets/history_lab/narrated/`: tracked README, manifest, captions
  and approved poster; generated video copies remain ignored.
- `tools/history_lab_motion/scripts/bundle-approved-film.mjs`,
  `serve-preview.mjs`, `verify-narrated-flutter.mjs`: local hash-checked packaging,
  loopback main-app serving and actual-browser verification.
- `.gitattributes`, `.gitignore`: preserve caption bytes and exclude generated
  voice videos without weakening existing private-data/secret rules.
- Architecture, assumptions, decisions, setup, testing, narrated review and
  narration-closure documents, plus this integration report.

## Commands

From the repository root (Node/Flutter must be on PATH):

```powershell
node tools/history_lab_motion/scripts/bundle-approved-film.mjs
node tools/history_lab_motion/scripts/bundle-approved-film.mjs --check
.venv/Scripts/python.exe -m pytest backend/tests/test_history_motion_spike.py backend/tests/test_history_pilot_package.py backend/tests/test_history_artwork.py --no-cov -p no:cacheprovider --basetemp frontend/build/history-platform-tests
```

From `frontend`:

```powershell
flutter test --no-pub test/app_navigation_test.dart test/history_narrated_preview_test.dart test/history_motion_preview_test.dart test/history_cinematic_preview_test.dart test/learning_studio_test.dart --reporter expanded
flutter analyze --no-pub
flutter build web --release --no-pub --no-web-resources-cdn --no-wasm-dry-run -t lib/main.dart -o build/web-history-platform --dart-define=API_BASE_URL=http://127.0.0.1:8000 --dart-define=ENABLE_ACCOUNT_SYSTEM=true --dart-define=ENABLE_V2_LEARNING_STUDIO=true --dart-define=ENABLE_INVESTIGATOR_V2=true
```

From `tools/history_lab_motion`:

```powershell
npm run check
npm test
node scripts/serve-preview.mjs --platform
node scripts/verify-narrated-flutter.mjs --platform
```

The server is loopback-only at `http://127.0.0.1:7390/`, serves only the built
main application, supports video range requests and uses no-cache responses.
The fresh origin avoids old preview service-worker/cache state. This is
`lib/main.dart`, not a film-only app. Accounts remain enabled in compilation,
but the local API is stopped: analysis/login/saved progress are not available
until the documented full runtime is restored. The film and bundled learning
remain available. Do not simulate persistence or bypass authentication.

## Manual verification

1. Open `http://127.0.0.1:7390/#/learn`; choose **Open History Lab**, then
   **Watch story**. No audio should start before **Play**.
2. Play, pause, mute/unmute, show captions and use a chapter jump. Confirm the
   approved narration and text remain aligned.
3. Leave through **Back to History Lab** or the app navigation while playing.
   Audio must stop. Browser Back must not silently resume it.
4. Try Reduced motion, replay, the full transcript, a narrow window and larger
   text. Directly refresh the film route.
5. Physical Android playback and a human screen-reader pass remain open; desktop
   automated checks do not replace them.

## Shutdown and worktree

The local platform server is left running for owner review. Test/build/browser
verification processes must be finished. Stop the server with Ctrl+C in its
terminal, or verify the current port-7390 listener belongs to this repository's
`serve-preview.mjs --platform` command before stopping that process. Never reuse
a historical PID blindly. Existing preview servers are not stopped by this task.

Unrelated changes in `KNOWN_LIMITATIONS.md`, `MANUAL_ACCEPTANCE.md`, six removed
screenshot fixtures and four untracked project/output folders are preserved and
excluded from this integration commit. Immutable V1 is not changed.

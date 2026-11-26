# History Lab — Remotion cinematic pipeline spike

> Owner-requested copy/map revision R2 follows this original checkpoint. See
> [the R2 review record](REMOTION_R2_REVIEW.md) for the current movie and checks.

Date: 2026-10-09. **TECHNICALLY FEASIBLE / OWNER VISUAL REVIEW PENDING.**
This is one silent, 24-second visual sequence and an isolated Flutter playback
proof. It is not the full documentary, a product rollout, or Android playback
acceptance. The quality decision belongs to the owner.

## Required completion record

| # | Item | Result |
|---|---|---|
| 1 | Remotion feasibility | Local authoring, stills, transition inspection, H.264 rendering and real Flutter Web playback succeeded. No external editor or cloud renderer is needed. |
| 2 | Versions | Remotion/bundler/CLI/renderer 4.0.534; React/React DOM 19.3.0; TypeScript 5.9.3; Prettier 3.9.9; Node 26.8.1; npm 11.19.0; Chrome 154.0.8037.98; Flutter 3.44.8 / Dart 3.12.2; video_player 2.14.1. Lockfiles pin resolved packages. |
| 3 | Authoring location | `tools/history_lab_motion/`, separate from Flutter. Only media, fonts and a small playback/manifest layer enter Flutter. |
| 4 | Visual approach | Period-inspired detailed CRT and inbox; navy, cream and muted green editorial palette; varied-depth recipients; controlled message field; accurate sourced coastlines; a quiet serif question; return into the same original inbox. No generic lesson cards. |
| 5 | Still design | Six 1080p stills rendered and inspected, then regenerated after refinement. Runtime stills are 1280×720 JPEGs. Contact sheet and 17 intermediate-frame renders are retained in the ignored authoring output folder. |
| 6 | Shots | See the shot table below. All six are implemented; the attachment remains unopened. |
| 7 | Duration | Exactly 24.000 seconds; 720 frames in the review movie. |
| 8 | Frame rate | 30 fps review/master. A 4.5-second, 270-frame return-shot sample was also rendered at 60 fps. No claim of full-film 60 fps testing. |
| 9 | Dimensions | 1920×1080, 16:9, responsive Flutter display. |
| 10 | Motion | Frame-derived quintic smoothstep, log-space camera scale, coordinated position/scale, staggered recipient entrances, varied depth, restrained flow, overlapping network/map dissolves and a two-stage return zoom. No wall-clock randomness. |
| 11 | Assets | Four approved SVGs reused unchanged: computer, inbox, envelope and Natural Earth map. New media export, six JPEG stills, contact sheet, transition frames, typed cue manifest and licensed local text/symbol fonts. No AI imagery, private content or copied commercial mailbox screenshot. |
| 12 | Reusable primitives | Clamp/eased ramp, perceptual zoom, camera transform, deterministic staggered recipients, cluster expansion and scene opacity/scale state in `src/motion.ts`; separate computer/flow/network/world components. These do not mandate a uniform template for later incidents. |
| 13 | Refinement | Initial stills exposed an overly uniform ten-computer grid. Replaced it with irregular depth/spacing and staggered arrival; removed flow lines and editorial chrome from the final close-up. Reviewed the six revised stills and intermediate transitions, not just the endpoint. |
| 14 | WebM | Not rendered. MP4 satisfied the bounded local Web proof and is the first Android candidate. The optional renderer supports VP9, but no WebM compatibility/size claim is made. |
| 15 | MP4 | H.264 master and smaller fast-start playback copy succeeded. Actual probed metadata: 30 fps, 1080p, 24 s, no audio, `yuvj420p`, `bt470bg`, seekable. Android color/codec behavior still needs a physical phone. |
| 16 | Sizes | Master 14,412,935 bytes (13.75 MiB); review MP4 6,432,520 bytes (6.13 MiB); 60 fps sample 5,960,833 bytes (5.68 MiB). Six JPEGs total 477,179 bytes. See package details below. |
| 17 | Flutter | Separate `lib/history_motion_preview.dart` entrypoint. Real Play/Pause/Replay, native captions, transcript, safe retry, lifecycle pause, one lazily created decoder and reduced-motion still navigation. The product router remains untouched. |
| 18 | Web | PASS in fresh, isolated Chrome against the release build: ten starts, twenty replays, five full plays, real reduced-motion/transcript controls, 390px rendering, zero console errors and zero external runtime requests. |
| 19 | Android | Debug APK compilation PASS; latest artifact 179,005,460 bytes. No physical device connected. Playback, TalkBack, decoder memory and frame pacing are **NOT VERIFIED**. No emulator was installed. |
| 20 | Reduced motion | System preference initializes six manually navigated stills with captions/descriptions. Explicit switch available. Enabling it pauses the movie. This is not slowed video. |
| 21 | Accessibility | Native educational captions, always-available transcript, accessible sequence summary, labeled controls, 48px minimum main button targets, no autoplay/audio. Tested at 320px/200% text in widgets and 390px in real Web. Human screen-reader/keyboard review remains pending. |
| 22 | Performance | Median cold video start 307.3 ms; nearest-rank p95 332.7 ms, n=10. Median warm replay 51.6 ms; p95 119.4 ms, n=20. Five plays: 1 dropped frame out of 3,600 reported frames. Coarse JS heap unchanged at 20.5 MB before/after replay loop. Details and limits below. |
| 23 | Limitations | Human cinematic judgment, Android device acceptance, native/GPU memory, non-Chrome browser support, production delivery and a final chapter/progress player remain unverified/unbuilt. Silent visual spike only. |
| 24 | Learning Studio comparison | This uses a separately rendered cinematic composition with persistent camera space and richer approved artwork, not Flutter-native lesson animation. It offers more editorial control; whether the improvement is compelling is still an owner decision, not established by tests. |
| 25 | Motion Canvas | Not needed or installed. No concrete Remotion blocker justified a second framework. |
| 26 | Jitter | **JITTER_BROWSER_AUTHORING_BLOCKED** remains: prior fresh integration search found no supported connector and browser control crashed before reliable editor access. No repair attempts during this spike. `JITTER_HANDOFF.md` preserved byte-for-byte. Jitter remains the preferred external editor if access later becomes reliable. |
| 27 | Files | Inventory below. Existing unrelated documentation edits and six missing screenshot fixtures were preserved and excluded from this commit. |
| 28 | Dependencies | Isolated Remotion/React tooling; Flutter video_player and its platform implementations; licensed Roboto/Noto font assets. No backend, ML, AI-provider or authentication dependencies added. |
| 29 | Commit | One focused commit titled `Add bounded Remotion History Lab cinematic spike`; its hash is reported in the completion message. No tags/push and no V1 reference changes. |
| 30 | Review | `http://127.0.0.1:7381/`; local movie `frontend/assets/history_lab/spike/history-spike.mp4`. Opening the Codex tab was queued, not independently confirmed visible. |
| 31 | Full-incident estimate | For the previously proposed roughly four-minute story, retain a provisional **40–80 focused hours after approval**: research/script 6–10, bespoke visuals/motion 18–36, integration/accessibility 8–16, testing/revisions 8–18. Rendering is fast enough; authored content, review and device validation dominate. Not a calendar promise or authorization. |
| 32 | Schedule | The earlier October 8 target is already past as of this October 9 checkpoint. A new delivery target must be agreed after visual review and scope/script freeze; do not compress quality claims or Android validation to meet the old date. |
| 33 | Full documentary | **NOT BUILT.** This ends before the mechanism chapter. |
| 34 | Other incidents | **UNTOUCHED.** No other episode, History Lab game, detector, learning lesson or game changed. |

## Shot timing and composition

| Time | Composition and transition |
|---|---|
| 0–3.5 s | Close period computer; one email fades/slides into its inbox. Gentle camera drift and a readable hold. |
| 3.5–7 s | Pullback reveals ten computers with staggered entrances, asymmetric spacing and different apparent depths. The original is continuously present. |
| 7–11 s | Pullback continues into 68 abstract envelope clusters and connecting motion. Counts/geometry are illustrative, not historical data. |
| 11–15.5 s | Recipient field dissolves into the approved geographic map; mild scale drift. No outbreak pins, country counters or measured routes. |
| 15.5–19.5 s | Map rests and dims behind the temporary editorial question, without a card container. |
| 19.5–24 s | Map-to-network overlap, return through the smaller group, then close into the original computer and email. Lines/chrome recede so the message owns the final frame. |

The many-recipient field is a conceptual bridge, not evidence of infection at a
map coordinate. The movie has no executable attachment, sender identity,
malicious code, live destination or real mailbox content. Claim IDs H01/H05/H06/
H02 remain bound to the existing source ledger. The original Jitter manifest's
null export fields remain unchanged because this is a separate Remotion package.

## Playback and measurement details

Runtime MP4 is 55.37% smaller than the retained CRF19 master. It keeps 1080p/30
fps; compression is CRF24/slow with fast-start metadata. Movie, six stills and
manifest total 6,913,658 bytes before fonts. The six font/license files add
902,924 bytes, with a small separate provenance record. Authoring dependencies,
master, intermediate PNGs and comparison sample are not shipped as app assets.

The Android debug APK is intentionally not a delivery-size benchmark. It is
unoptimized/debug-signed and inherits existing app dependencies and OCR assets.
No release APK, store listing or production rollout was authorized.

Measurements are from Chrome 154 on this Windows machine with 16 GB RAM:

| Measure | Observed |
|---|---|
| Cold video start, 10 attempts | 138.2–332.7 ms; median 307.3 ms; nearest-rank p95 332.7 ms |
| Warm replay, 20 attempts | 17.6–123.7 ms; median 51.6 ms; nearest-rank p95 119.4 ms |
| Full 24-second plays | 5/5 completed; dropped frames 1, 0, 0, 0, 0 out of 720 each (0.0278% combined) |
| JavaScript heap | Coarse browser counter: 20,500,000 bytes before and after 20 replays |
| 30 fps master render | 120.04 s, one render worker |
| 60 fps return sample render | 57.97 s for 4.5 s, one worker; no full 60 fps runtime benchmark |
| HTTP delivery | Root 200; movie byte range 0–127 returns 206; POST 405; `.env` 404 |

Startup is an instrumented Play-to-first-video-frame proxy (includes scripted
button dispatch), **not page load time**. Cache is cleared between cold runs.
The JS counter is not total browser/native decoder/GPU memory and does not prove
absence of leaks. Concurrent local checks can affect timing. No low-end device,
throttled network, Firefox/Safari, offline reload or production CDN claim.

Local test evidence lives in ignored `tools/history_lab_motion/out/`:
`web-verification.json`, `web-smoke.json`, `mp4-render.json`,
`60sample-render.json`, `flutter-player.png`, `flutter-mobile.png`,
`flutter-transcript.png`, six stills, 17 boundary renders and a contact sheet.
Reproduction scripts and summarized findings are committed, not browser logs.

## Accessibility and copy

Embedded decorative typography: History Lab/ILOVEYOU identifier, period date,
inbox labels, opening line and editorial pause question. Historical educational
captions and descriptions are also native Flutter text, following a typed local
cue manifest; the complete transcript does not require watching the video.

The transcript distinguishes arrival from execution, explains contacts as a
stored address list, says not every recipient was infected and describes the
map as illustrative. The six reduced-motion frames have descriptions and
Previous/Next controls. No narration, sound or live-region chatter per frame.
Screen-reader labels are present and widget-tested; actual NVDA/TalkBack and
owner accessibility acceptance are not marked complete.

## Checks, regressions and honest failures

- Motion TypeScript/Prettier: PASS. Five deterministic motion tests: PASS.
- Focused Flutter proof: 6/6 PASS on final source; formatting and analysis PASS.
- Full Flutter suite: **454/454 PASS on final source**, 94 seconds in the final
  rerun; no skipped or failing tests reported.
- Targeted Python/history/learning regressions: 167/167 PASS, including nine new
  media/provenance checks. Ruff, Ruff format, strict mypy and Bandit: PASS.
- Artwork reproducibility, source validator (13 SVGs / 246,313 bytes) and
  lesson/game catalog parity: PASS; historical source-only validator output
  intentionally does not claim Remotion playback acceptance.
- Web release build: PASS. Android debug build: PASS. The build reports a
  Cupertino icon-family warning although this proof uses Material controls;
  reviewed icons render and browser console is clean. Not hidden as a pass for
  unused Cupertino widgets. Android tooling also emitted an SDK XML-version
  warning on the earlier build; compilation completed.
- npm audit: zero reported vulnerabilities. Dart OSV audit: zero advisories for
  84 hosted packages. Repository privacy/secret/artifact audit: all checks PASS.
- No whole-backend/ML release gate was run or claimed: no backend/ML runtime
  changed. An accidental subset invocation inherited the full-backend coverage
  option and reported 48.00%, failing the 95% whole-suite gate despite all 167
  selected tests passing. The correctly scoped rerun used `--no-cov`; no
  coverage threshold, exclusion or rounding setting was changed.
- Widget tests initially exposed a real decoder-create failure: cleanup could
  wait forever, hiding the retry message. Bounded asynchronous disposal now
  preserves a helpful error and transcript; the regression asserts retry works.
- Early browser checks caught implicit Google font requests. Bundled licensed
  Roboto plus Noto Symbols and an explicit preview-only fallback fixed them.
  Final actual playback reports zero external requests. No fallback engine or
  accessibility checks were disabled. One short check accidentally ran before
  a rebuild finished; the completed build was checked again.
- Test-harness corrections: use observed Flutter semantics text, not assumed
  aria-labels; scroll controls into view; clear widget asset cache; handle test
  lifecycle/semantics cleanup. None substitute for the real movie browser test.
- A Dart audit invocation initially omitted its required `--dart` argument;
  corrected command is below. That invocation did not perform an audit.

The React review skill kept static artwork, frame-derived transforms and scene
components separate; no effect-driven animation or runtime data fetching.
The full-story verification skill led to checking Flutter controls through
HTTP range delivery to a real decoder, catching the font downloads rather than
inferring success from widget mocks.

## Changed files and dependency boundary

- `tools/history_lab_motion/`: pinned package/lock/config/ignore, README, five
  source modules, motion tests, asset preparation, renderer, encoder, packager,
  loopback server and browser verifier.
- `frontend/assets/history_lab/spike/`: movie, six stills, versioned manifest.
- `frontend/assets/history_lab/fonts/`: original licensed Roboto and Noto files,
  both licenses and pinned provenance.
- `frontend/lib/history_motion_preview.dart` and
  `frontend/lib/features/history_lab/{data,presentation}/`: isolated proof.
- `frontend/test/history_motion_preview_test.dart` and
  `backend/tests/test_history_motion_spike.py`: focused regressions.
- `frontend/pubspec.yaml`, `frontend/pubspec.lock`: video playback and assets.
- `.gitattributes`: canonical line endings for provenance-hashed text assets.
- `docs/ASSUMPTIONS.md`, `docs/DECISIONS.md`, `docs/TESTING.md`,
  `docs/history_lab/PIPELINE_AND_PLAYER.md`, this report.

Flutter resolved additions: video_player 2.14.1, video_player_android 2.12.2,
video_player_avfoundation 2.12.1, video_player_platform_interface 6.9.0,
video_player_web 2.4.0, csslib 1.0.2 and html 0.15.7. Platform interface is a dev
dependency for deterministic widget tests. No authoring npm package is bundled
into Flutter. No account, payment, provider key or cloud service was configured.

Licensing references: [Remotion individual use](https://www.remotion.dev/license),
[video_player 2.14.1](https://pub.dev/packages/video_player/versions/2.14.1),
[Noto Symbols OFL](https://raw.githubusercontent.com/google/fonts/main/ofl/notosanssymbols/OFL.txt).
Noto was acquired from Google's official font repository, with its license and
content hashes retained. One upstream license-line trailing space was removed;
legal text is unchanged and both publisher/normalized hashes are recorded.
Existing Natural Earth/d3 provenance is unchanged.
Arial/Georgia are rendered using installed Windows fonts, not redistributed.
Cross-host byte-identical video output is not claimed; motion itself is frame
deterministic and input artwork/media hashes are recorded.

## Commands used / reproduction

Use the existing Python environment; Node/npm must be on PATH. No live malicious
sites, provider evaluation, private dataset, production DB or account is needed.

```powershell
# tools/history_lab_motion/
npm ci --ignore-scripts --no-fund
npm run prepare-assets
npm run check
npm test
npm audit --omit=dev
node scripts/render.mjs stills
node scripts/render.mjs boundaries
node scripts/render.mjs mp4
node scripts/encode-playback.mjs
node scripts/render.mjs 60sample
node scripts/package-preview.mjs C:\Users\Rinay\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\node_modules\sharp
node scripts/serve-preview.mjs
node scripts/verify-web.mjs --smoke
node scripts/verify-web.mjs

# frontend/
C:\Users\Rinay\Tools\flutter\bin\flutter.bat pub get
C:\Users\Rinay\Tools\flutter\bin\dart.bat format --output=none --set-exit-if-changed lib/history_motion_preview.dart lib/features/history_lab test/history_motion_preview_test.dart
C:\Users\Rinay\Tools\flutter\bin\flutter.bat test --no-pub test/history_motion_preview_test.dart
C:\Users\Rinay\Tools\flutter\bin\flutter.bat test --no-pub
C:\Users\Rinay\Tools\flutter\bin\flutter.bat analyze --no-pub
C:\Users\Rinay\Tools\flutter\bin\flutter.bat build web --release --no-pub --no-web-resources-cdn -t lib/history_motion_preview.dart -o build/history-motion-web
C:\Users\Rinay\Tools\flutter\bin\flutter.bat build apk --debug --no-pub -t lib/history_motion_preview.dart

# repository root; use a fresh scoped basetemp when repeating
.\.venv\Scripts\python.exe -m pytest backend/tests/test_history_motion_spike.py backend/tests/test_history_pilot_package.py backend/tests/test_history_artwork.py backend/tests/test_learning_studio_catalog.py backend/tests/test_learning_game_catalog.py backend/tests/test_learning_services.py -q --no-cov -p no:cacheprovider --basetemp frontend/build/history-motion-targeted-final
.\.venv\Scripts\python.exe -m ruff check backend/tests/test_history_motion_spike.py
.\.venv\Scripts\python.exe -m ruff format --check backend/tests/test_history_motion_spike.py
.\.venv\Scripts\python.exe -m mypy --strict backend/tests/test_history_motion_spike.py
.\.venv\Scripts\python.exe -m bandit -q -s B101 backend/tests/test_history_motion_spike.py
.\.venv\Scripts\python.exe scripts/build_history_artwork.py --check
.\.venv\Scripts\python.exe scripts/validate_history_pilot.py
.\.venv\Scripts\python.exe scripts/sync_learning_catalog.py --check
.\.venv\Scripts\python.exe scripts/audit_dart_osv.py --dart C:\Users\Rinay\Tools\flutter\bin\dart.bat
.\.venv\Scripts\python.exe scripts/audit_repository.py
git diff --check
git diff --cached --check
```

Renderer/encoder refuse to overwrite an existing movie. Preserve it under an
explicit revision name before a deliberate rerender; no recursive cleanup is
required. Test-script outputs and dependencies remain ignored. See the authoring
README for optional Remotion Studio preview and directory layout.

## Owner review and stop

1. Open `http://127.0.0.1:7381/`, select Play, and watch all 24 seconds.
2. Judge the pullback, map transition, quiet question and return zoom. Does it
   feel like a documentary you would keep watching, rather than a moving lesson?
3. Pause/replay; enable Reduced motion and step through all six stills. Open the
   transcript. Try a narrow window and keyboard navigation.
4. On an available physical Android device, install the isolated debug proof
   and verify play/pause/replay, interruption, large text, reduced motion,
   TalkBack and frame pacing. This remains a blocker to claiming Android pass.

The loopback review server is intentionally left available. Ctrl+C in its
terminal stops it cleanly; it exposes only the built preview and never the repo
root. Test/render browser instances close in `finally`. No new FastAPI, Docker,
PostgreSQL, Mailpit or AI-provider service was started. Do not stop unrelated
user browser processes or the prior artwork-review server.

Pre-existing dirty state is not erased: `KNOWN_LIMITATIONS.md`,
`MANUAL_ACCEPTANCE.md`, six removed screenshot fixtures and unrelated untracked
project/output directories. The focused commit must contain none of those.
V1 remains tag object `ac3b4a69d4961a1ce453d8745c24280f6a65972f` pointing to
`cf2c5ea716eac4341a9c382b0a95c600369c5d3c`.

**Stop here for owner review. No full documentary or other incident work.**

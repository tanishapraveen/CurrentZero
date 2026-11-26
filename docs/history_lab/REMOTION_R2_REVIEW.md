# History Lab cinematic preview — owner revision R2

Date: 2026-10-09. Scope: the same 24-second preview, not a full incident.
Starting checkpoint: `6f1aa7e58a9689ca905e477e2e8a19fff9c3ac0a`.
Status: **OWNER VISUAL REVIEW PENDING**.

## What changed

- Short, conversational headlines replace formal wording: "You've got mail.",
  "More copies. More inboxes.", and "The emails kept coming."
- A dark, high-contrast bottom panel holds a large headline and one short line.
  The quiet question remains large and centered on the dimmed map.
- Map emails pop in with a small eased scale/settle. A few arrive first, then
  arrivals accelerate to a crowd between 12.1 and 14.72 seconds. All fade out
  by 15.5 seconds, before the question. No sound or flashing loop.
- Shared copy feeds both the movie and the accessible native transcript. The
  attachment definition and the distinction between receiving and running the
  file remain explicit. The player summary/footer are simpler too.
- Old exports remain in `tools/history_lab_motion/out/`; R2 uses `out/r2/`.
  The runtime asset is updated; its previous version remains in Git.

## Historical and scope limits

The 48 envelope positions are editorial screen-space points, not latitude/
longitude, country-level evidence, counts or a claimed transmission order.
The map shot says: "Email pictures show the idea, not exact places or numbers."
Its accessible description repeats that distinction. Existing claim IDs, source
art, timing and factual ledger are unchanged. No malware, live destination,
real email, external AI, audio, new dependency, lesson/game or other incident.
Jitter was not retried. V1 references remain immutable.

## Visual review

Reviewed all six designed states and intermediate frames for the new burst,
including early arrivals, growing density, fade-out and the quiet question.
Readability and the ending inbox remain intact. The lower panel overlays a
small part of the bottom computer/keyboard in the ten-recipient shot; no email
subject or main screen is hidden. Human visual acceptance is still the owner's.

## Verification record

- R2 master: 13,945,346 bytes. R2 playback MP4: 6,360,305 bytes (6.07 MiB).
  Both 24 seconds, 1920×1080, 30 fps, H.264, silent. Render: 157.57 seconds,
  one worker. Six stills and 20 transition samples were rendered.
- TypeScript/Prettier and eight motion/revision tests: PASS.
- Six focused Flutter widget tests and Dart formatting: PASS.
- Full Flutter analysis: PASS (81.4 s). Web release build: PASS (91.0 s).
  The previously documented Cupertino icon-family build warning remains;
  this proof uses Material controls. No new build error.
- Android debug build: PASS (42.2 s); APK 179,005,426 bytes. ZIP inspection
  confirms its embedded movie is 6,360,305 bytes and its manifest identifies
  `engaging-copy-map-burst-r2`. Physical-device playback is still unverified.
- 167 targeted Python/history/learning tests: PASS (7.30 s); Ruff, Ruff format,
  strict mypy and Bandit: PASS. One existing Starlette/httpx deprecation warning.
- Repository privacy/secret/artifact checks: PASS. No dependency changes.
- One extra npm-check invocation used the repository root instead of the
  isolated npm project and failed to find package.json; the correct-directory
  check and tests passed. No code repair or dependency change was needed.

Real Flutter Web playback: **PASS**. Ten uncached starts, twenty replays and
five complete 24-second plays; Play/Pause, reduced-motion stills, transcript,
new opening/map copy and a 390px layout checked. Zero console errors and zero
external runtime requests. Inspected the actual decoded map screenshot.

R2 measurements: cold-start median 275.0 ms / nearest-rank p95 411.2 ms (n=10);
2 dropped frames out of 3,600 reported frames across the five runs (0.0556%);
coarse JS heap 20.5 MB before/after replays. These are local instrumented
Play-to-frame measurements, not app startup or native/GPU memory. An Android
build overlapped part of the check, so these are observations, not a controlled
R1/R2 performance comparison. Raw evidence is in ignored `out/r2/`.

The prior full Flutter suite pass remains historical; this small revision ran
the six relevant widget tests plus full analysis, not another entire release
gate. No whole-backend/ML coverage pass or physical-device pass is claimed.

Regression additions cover accelerating visible counts, valid/bounded poses,
no email overlay during the question or return, short shared copy, precise
caption timing, historical caveats and rejection of unsafe revision paths.
Widget tests use a fake decoder; browser tests play the real packaged movie.
The browser gate additionally checks the new opening/map captions and captures
the actual decoded map shot, so an older build cannot silently pass.

Changed files: Remotion scene/composition/motion modules; new shared `copy.ts`;
render/encode/package/browser scripts and revision-path helper/tests; movie,
stills and manifest; Flutter summary/copy and its focused test; Python media
tests; authoring README; assumptions, decisions, testing and both review reports.
No product router, API, detector or authentication code changed.

## Commands

From `tools/history_lab_motion/`:

```powershell
npm run format
npm run check
npm test
node scripts/render.mjs stills --revision=r2
node scripts/render.mjs boundaries --revision=r2
node scripts/render.mjs mp4 --revision=r2
node scripts/encode-playback.mjs --revision=r2
node scripts/package-preview.mjs C:\Users\Rinay\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\node_modules\sharp --revision=r2
node scripts/verify-web.mjs --revision=r2
```

From `frontend/`, with the existing Flutter installation:

```powershell
flutter test --no-pub test/history_motion_preview_test.dart
flutter analyze --no-pub
flutter build web --release --no-pub --no-web-resources-cdn -t lib/history_motion_preview.dart -o build/history-motion-web
flutter build apk --debug --no-pub -t lib/history_motion_preview.dart
```

Python: the same six targeted history/learning test modules from the original
spike, with `--no-cov -p no:cacheprovider` and a fresh scoped test directory;
Ruff check/format, strict mypy and Bandit on the changed test module. Repository
audit, staged-secret scan and `git diff --check` complete the local gate.
No backend/ML release coverage pass is claimed or threshold changed.

## Review and remaining limits

Open `http://127.0.0.1:7381/?review=history-r2` and select Play. Check the readable
panel, the multiplying map emails around seconds 12–15, and the quiet question.
Then try Pause/Replay, Reduced motion and the transcript. The server remains
loopback-only; Ctrl+C in its terminal stops it.

Physical Android playback and human screen-reader review remain pending. The
earlier 60 fps comparison belongs to R1; R2 is 1080p/30 fps. No new WebM was
rendered. No app-wide or release-readiness approval is inferred.

React-review guidance kept the overlay frame-driven and the copy shared;
playback-verification guidance checks the actual movie and native caption path.
Unrelated dirty documentation, removed screenshot fixtures and untracked
projects are preserved and excluded from the focused commit.

All task test/render commands finished and the isolated test browser closed.
The existing loopback review server remains available for the owner. No new
backend/database/provider services were started. Commit title:
`Refine History Lab copy and animate illustrative global email spread`.

Stop after this revision for owner review.

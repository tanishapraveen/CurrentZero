# History Lab cinematic spike

Newest review: `HistoryClosing30`, **240 seconds**, completes the story draft
after the owner-approved first 168 seconds. `--closing --revision=closing-r1`
renders only the final 72 seconds. Use `assemble-recovery.mjs --closing`, then
`package-connected.mjs <Sharp path> --master --closing` and
`serve-preview.mjs --closing` (**port 7384**). The 27-cue review includes the
ending, source links, captions, illustrated transcript, and still-scene mode.
See `../../docs/history_lab/CLOSING_CHAPTER_REVIEW.md` for evidence and commands.
Final wording approval, device/accessibility review and product integration
remain separate. Earlier reviews below are historical and are not overwritten.

Previous bounded review: `HistoryRecovery30`, **168 seconds**, adds damage and
recovery after the owner-approved first 105 seconds. Use `--recovery
--revision=recovery-r1` to render only the 63-second tail, then
`scripts/assemble-recovery.mjs` to join it without re-encoding the opening.
`package-connected.mjs <Sharp path> --master --recovery` builds the isolated
20-cue review; `serve-preview.mjs --recovery` uses **port 7383**. See
`../../docs/history_lab/DAMAGE_RECOVERY_REVIEW.md` for exact commands, claims,
verification and remaining scope. The cost/closing and product rollout are
still unfinished; no earlier review folder is replaced.

The owner-approved next section is now authored as the separate
`HistoryConnected30` composition (105 seconds, first 24 seconds unchanged).
See `docs/history_lab/CONNECTED_CHAPTER_REVIEW.md` at repository root for the
bounded scope and complete commands. `--connected --revision=connected-r1`
selects the new render; `package-connected.mjs` exports only an ignored local
review. `serve-preview.mjs --connected` uses port 7382, not the original 7381
Flutter proof. The full documentary and product rollout remain unfinished.

Isolated **24-second** Remotion project, not the full documentary or a product
rollout. Owner cinematic acceptance and physical Android playback are separate
gates. No credentials, user data, external AI or database is involved.

## Layout

- `src/motion.ts`: pure, deterministic camera/easing/stagger/cluster primitives.
- `src/copy.ts`: owner-revised short on-screen copy and accessible descriptions.
- `src/Scenes.tsx`: approved computer/inbox and sourced map; abstract recipients.
- `src/HistorySequence.tsx`: six-shot composition and editorial typography.
- `src/Root.tsx`: 1920×1080, 30 fps master and 60 fps comparison composition.
- `scripts/prepare-assets.mjs`: copies four canonical local SVGs into ignored
  `public/` and records hashes; never alters the source artwork.
- `scripts/render.mjs`: six stills, 17 transition samples, full MP4, optional
  WebM or bounded 4.5-second 60 fps sample. One render worker.
- `scripts/encode-playback.mjs`: H.264 fast-start playback copy; preserves master,
  resolution and frame rate. Refuses to overwrite existing videos.
- `scripts/package-preview.mjs`: validates media and creates six stills plus
  ledger-bound native captions and asset hashes in a separate spike manifest.
- `scripts/serve-preview.mjs`: path-contained, range-capable loopback Web server;
  does not expose the repository root.
- `scripts/verify-web.mjs`: fresh Chrome; actual Flutter controls, 10 cold video
  starts, 20 replays, five full runs, reduced motion and transcript.

`public/`, `bundle/`, `out/`, `node_modules/` and `.remotion/` are ignored.
Authoring packages do not enter the Flutter runtime.

## Reproduce on the reviewed Windows host

From this folder, with Node/npm available in PATH:

```powershell
npm ci --ignore-scripts --no-fund
npm run prepare-assets
npm run check
npm test
node scripts/render.mjs stills
node scripts/render.mjs boundaries
node scripts/render.mjs mp4
node scripts/encode-playback.mjs
node scripts/render.mjs 60sample
node scripts/package-preview.mjs C:\Users\Rinay\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\node_modules\sharp
```

The current owner revision uses `--revision=r2` on all render, encode, package
and browser-verification commands, writing to `out/r2/` instead of overwriting the original
exports. Supply the Sharp path before that flag on the package command.
The R2 movie has readable lower-third captions and a short, accelerating
email-picture burst over the map. These are illustrative screen positions,
not verified infection locations. All icons fade out before the quiet question.

An optional authoring UI is `npm run studio`. The verified authoring preview
uses Remotion `renderStill`/`renderMedia` with installed Chrome; no browser
download, third-party editor or cloud rendering. Motion is deterministic by
frame, but binary video parity across operating systems/fonts/encoders is not
claimed. Preserve prior videos under explicit revision names before rerendering;
do not delete broad folders to bypass overwrite protection.

From `frontend/`:

```powershell
C:\Users\Rinay\Tools\flutter\bin\flutter.bat pub get
C:\Users\Rinay\Tools\flutter\bin\flutter.bat test --no-pub test/history_motion_preview_test.dart
C:\Users\Rinay\Tools\flutter\bin\flutter.bat build web --release --no-pub --no-web-resources-cdn -t lib/history_motion_preview.dart -o build/history-motion-web
C:\Users\Rinay\Tools\flutter\bin\flutter.bat build apk --debug --no-pub -t lib/history_motion_preview.dart
```

From this folder, `node scripts/serve-preview.mjs` serves
`http://127.0.0.1:7381/`; Ctrl+C stops it. In another terminal,
`node scripts/verify-web.mjs` tests it. No FastAPI, Docker, login or provider is
needed. Android installation/playback requires a connected physical phone;
an APK build does not establish device acceptance.

## Rights

The pinned Remotion license permits individual use without a company license;
recheck if ownership/use changes. See installed `node_modules/remotion/LICENSE.md`
and [official license](https://www.remotion.dev/license). React is MIT and Flutter
`video_player` is BSD-3-Clause. Remotion/FFmpeg authoring binaries remain in the
tool installation, not the app or Git. Natural Earth/d3-geo provenance remains
with the unchanged source package. Arial/Georgia used inside the rendered movie
are installed Windows fonts, not redistributed font binaries. Flutter's Roboto
files are locally packaged with their Apache-2.0 license. The preview's Noto
Sans Symbols fallback is packaged with its SIL Open Font License. Font origins
and hashes are in `frontend/assets/history_lab/fonts/provenance.json` (from the
repository root); neither font is fetched during playback.

See `../../docs/history_lab/REMOTION_SPIKE_REPORT.md` for evidence and limitations.
`JITTER_BROWSER_AUTHORING_BLOCKED` remains; the Jitter handoff is preserved.

## Owner-directed cinematic refinement (2026-10-10)

The new 252-second film is separate from the earlier 240-second draft. Owner
copy and timing live in `src/cinematic/script.ts`; no provider or runtime API is
used. It is a human-review candidate, not final acceptance or app integration.

```powershell
npm run check
npm test
node --experimental-strip-types scripts/render-cinematic.mjs stills
node --experimental-strip-types scripts/render-cinematic.mjs transitions
node --experimental-strip-types scripts/package-cinematic.mjs C:\Users\Rinay\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\node_modules\sharp --design-only
# Inspect keyframes and intermediate transitions before rendering the master.
node --experimental-strip-types scripts/render-cinematic.mjs master
node scripts/encode-cinematic.mjs
node --experimental-strip-types scripts/package-cinematic.mjs C:\Users\Rinay\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\node_modules\sharp
node scripts/serve-preview.mjs --cinematic
# In another terminal:
node scripts/verify-cinematic.mjs
node scripts/verify-cinematic-controls.mjs
```

Review: `http://127.0.0.1:7385/`. Reduced motion: `?motion=reduce`.
The transcript and contact sheet are linked below the film. Ctrl+C stops this
server. No Docker/FastAPI/login is required. The master and runtime encodes are
ignored local artifacts under `out/cinematic-r1`; master/encode commands refuse
to overwrite them. Preserve a reviewed revision before authoring another.
Physical Android playback requires a connected device; a narrow desktop viewport
is not a substitute. See the scoped cinematic review report in `docs/history_lab`.

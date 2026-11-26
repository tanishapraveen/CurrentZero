# WannaCry — clipart visual-proof revision R2

**Historical technical checkpoint; not owner visual acceptance.** Owner clarified
that the desired reference is ILOVEYOU, with no human and no fixed bottom text
strip. Superseded by `WANNACRY_FILM_STYLE_REVISION.md` (R3).

Date: 2026-10-11. Starting checkpoint: `fc79da777f9b5cde4650f76d0c6e814e41e5a101`.
Owner rejected R1's realistic appearance and asked for **clipart animation
throughout, with larger and more prominent text**. R1's technical pass was not
visual acceptance. This is a correction to the same Phase B proof, not a new phase.

## Changes

- Replaced the realistic raster completely with original editable SVG clipart.
  The staff member, clothing, furniture, window, trees, clock, door, computer,
  screen and document are all vector shapes. The old PNG is archived unchanged
  for provenance, not loaded/copied/packaged by the R2 renderer.
- The staff member has defined eyes/face, a consistent skin/hair/clothing palette,
  seated posture, subtle typing and a blink. Typing stops as the warning arrives;
  the head/brow/mouth react. No walk cycle or photo transformation is claimed.
- The locks scale into view and the unreadable marks rotate as they form. The
  original screen → document → unreadable contents → same locked screen sequence
  is retained. All movement is deterministic and based on the film frame.
- Main explanation text is **58 logical pixels instead of 32** (81.25% larger;
  about 67 output pixels at 1080p), bold, intentionally split over one/two lines
  in a dedicated solid high-contrast band. The scene cannot extend over this band.
  Screen warnings and document labels are also larger and simpler.
- The 32-second duration, six explanation beats, complete frozen owner narration,
  research/claim ledger and future storyboard events are unchanged. Reduced motion
  holds semantic poses, including the character; no typing/blinking loop remains.
- Separate `out/wannacry-r2` exports and port **7392** avoid overwriting R1.
  Manifest version: `wannacry-proof-2.0.0`.

## Checks

- Full motion test suite: **59 passed, zero failed/skipped** (47 pre-existing,
  12 WannaCry). New assertions cover clipart-only rendering, archived-raster
  exclusion, stable character palette, bounded animation, typing-stop behavior,
  reduced motion, larger text, exact display wording and caption/document separation.
- TypeScript and Prettier: **PASS** through `npm run check`.
- Frozen owner-script digest, claim linkage, four-corner screen attachment,
  deterministic 960-frame state and isolated composition regressions still pass.
- First focused test run found numeric negative-zero in the stopped hand offset;
  the state now returns explicit zero after typing stops. This was fixed before
  final renders; no threshold or assertion was relaxed.
- Full-size keyframes inspected at frames 60, 325, 480, 630 and 915 before video
  export. Font size and visual identity are not inferred solely from unit tests.
- Inspected **310 consecutive frames across four critical windows** (70–86,
  130–170, 355–475 and 755–885), in eleven labeled contact sheets. Blink/reaction,
  document emergence and return remain continuous; character colors and the text
  band remain stable. This is not a claim of reviewing all 960 frames or of owner
  visual acceptance. Audit outputs remain local in `out/wannacry-r2`.
- Real Chrome review: **PASS** for playback/pause/seek/end/replay, preserving position
  on reduced-motion switch, OS motion preference, keyboard focus, complete written
  explanation, 390px layout and enlarged text. Zero happy-path console/network
  errors and zero external requests. Deliberate missing-video 404 produced the
  correct safe fallback and preserved the six-beat explanation.
- Local server: range 206; invalid range 416; mutation 405; traversal 403.
- Both exports independently inspected with ffprobe: **32.000 s, 1920×1080,
  H.264, 30/1 fps, no audio**. Full raw-video decoding exits 0 for both. The initial
  null-muxer attempt required an explicit `-c:v rawvideo` because the bundled
  ffmpeg omits the default wrapped-frame encoder; this was a tooling limitation,
  not a movie decode failure.
- Packaged hashes match the files. Normal: 6,751,507 bytes,
  `72336ce501b011474d9915ce8c117868c0eff223b57580c148535eb04da7f15f`.
  Reduced: 680,451 bytes,
  `928706489d0af6e5fd227636b9a5f2fc978416894ebd0facda5bb7ba21cdc4f8`.
- One local Replay-to->0.2s sample: 576.0923 ms, not a benchmark percentile.

## Commands / source boundaries

From `tools/history_lab_motion`, using the existing Node 26.8.1 and Chrome:

```powershell
node node_modules/prettier/bin/prettier.cjs --write src/wannacry scripts/render-wannacry.mjs scripts/package-wannacry.mjs scripts/audit-wannacry.mjs scripts/verify-wannacry.mjs scripts/serve-preview.mjs tests/wannacry.test.ts review/wannacry.html
node node_modules/typescript/bin/tsc --noEmit
node --experimental-strip-types --test tests/wannacry.test.ts
npm test
npm run check
node scripts/render-wannacry.mjs stills
node scripts/render-wannacry.mjs video
node scripts/render-wannacry.mjs reduced
node scripts/render-wannacry.mjs audit
node scripts/package-wannacry.mjs '<existing local Sharp path>'
node scripts/audit-wannacry.mjs '<existing local Sharp path>'
node scripts/serve-preview.mjs --wannacry
node scripts/verify-wannacry.mjs
```

Existing Sharp path:
`C:\Users\Rinay\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\node_modules\sharp`.
No new dependencies, image-generation calls, voice-generation credits or external
provider requests. React review informed frame-derived state and separated
components; end-to-end verification follows the local review → manifest/media →
Chrome decoder flow. No account/backend/private environment is involved.

Media tools: `node_modules/@remotion/compositor-win32-x64-msvc/ffprobe.exe`
with `-v error -show_entries stream=codec_name,codec_type,width,height,r_frame_rate,duration -of json <media>`,
and `ffmpeg.exe -v error -i <media> -c:v rawvideo -f null -` for both exports.
Repository checks: `git diff --check`, scoped source/claim/script unchanged diff,
status/immutable-tag checks, loopback-listener and owned-process inspection.

Review server: Node `scripts/serve-preview.mjs --wannacry`, started hidden with
working directory `tools/history_lab_motion`; PID **24180** at this checkpoint,
logs in `out/wannacry-r2/server.*.log`. Leave it running for review; stop with
`Stop-Process -Id 24180` only after confirming that PID still identifies this
review server. Do not stop the existing main-platform server.
Final process check: render, audit and test jobs have exited; the verification
browser is closed. The new loopback-only review server remains available.
Pre-existing narrated/platform/R1 preview processes were left untouched.

Source changes: new `src/wannacry/Hospital.tsx`; updated proof/object/state
components, focused tests, render/package/audit/browser scripts and isolated
server routing; review-page wording; scoped assumptions/decisions/testing,
storyboard style addendum, prior-report status and raster provenance.

## Limitations and owner review

This is still a **silent 32-second proof**, not the full film or production player
integration. Artwork quality and clarity need owner acceptance. Character movement
is restrained, not a complete performance rig. Small peripheral UI labels are
decorative; the essential explanation is large, with a written alternative and
native fullscreen. Native video controls may overlay the lower band temporarily
while the viewer interacts with them.

Existing narration identity/settings and public-distribution rights questions
remain for later production. No narration, music or sound effect was added. No
claim of physical Android or human screen-reader acceptance is made.

ILOVEYOU, main app, detector, accounts, lessons/games, frozen V1 tag, full WannaCry
narration and factual ledger remain untouched. No third incident was started.
Pre-existing unrelated edits/deleted fixtures/untracked projects remain unstaged.

Review <http://127.0.0.1:7392/>. Press Replay; check whether the clipart style and
larger text now fit the requested direction. Try Reduced motion if useful.
**STOP for owner visual approval before full-film production.**

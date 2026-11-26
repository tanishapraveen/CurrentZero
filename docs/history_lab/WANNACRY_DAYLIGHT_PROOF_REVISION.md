# WannaCry daylight camera-journey proof R4

Date: 2026-10-12. Baseline: `f0cefe4ed43658323fdecbddcc08f29e74d5ed41`.
Authority: owner's “WANNACRY HISTORY LAB — VISUAL PROOF REVISION”.
Stage: **PENDING OWNER VISUAL REVIEW — proof only**.
R3's technical checks did not constitute visual approval; the new brief supersedes it.

## Delivery and changes

1. **Duration:** 35 seconds, 1,050 frames. No full-film scenes added.
2. **Format:** 1920×1080, 30 fps, H.264/yuv420p, silent; normal and reduced motion.
3. **Hospital:** bright reception with a grounded counter/monitor/stand, keyboard,
   mouse and cable, phone, printer with sheet, clipboard, labeled document tray,
   waiting chairs on a supported frame, storage, window, clock, glass doors and
   directional signage. All artwork is original editable SVG.
4. **Ordinary motion:** subtle clock movement, printer feed, brief phone indicator,
   screen cursor, slow camera track and restrained background parallax. Activity
   freezes at the ten-second interruption; no click causes the infection.
5. **Palette:** white, cool gray, pale blue, hospital teal and navy. Coral is
   introduced locally by the warning, power/status light and faint desk reflection.
   The environment desaturates slightly but does not turn dark or red.
6. **Distinctness:** directly compared the new wide still with the existing
   ILOVEYOU `out/cinematic-r2/stills-01.png`. This is a bright institutional
   workspace and continuous physical-to-file view, not ILOVEYOU's dark retro
   email world, cream serif lettering, or text-beside-object template.
7. **Reveal:** a 0.24-second display change introduces a safe synthetic warning;
   normal UI activity stops, and FILES LOCKED appears above the monitor.
   No flashing sequence, operational malware, payment address or clickable control.
8. **Entry:** one camera follows a record at fixed world coordinates inside the
   monitor. Its window and paper expand past the viewport. Paper coverage is
   tested every frame; the room and warning stop rendering entirely while inside.
9. **Readable record:** APPOINTMENT RECORD with DATE / 12 MAY 2017, TIME / 09:30,
   DEPARTMENT / RECEPTION, STATUS / SCHEDULED. No name or patient identity.
   All text uses locally bundled Roboto; letter advances retain readable spacing.
10. **Transformation:** reusable `TransformingRecord` plus `documentMotion`.
    Existing letters separate on staggered curved trajectories, rotate, lose
    recognizable glyph shapes and become abstract pieces. Field rows and title
    rules disappear. A dispersed ring leaves room for the short ending caption.
    This is not an encryption algorithm or literal data-layout representation.
11. **Captions:** only the exact educational copy below; environmental/UI labels
    remain part of the synthetic scene, not extra teaching captions.
12. **Return:** the same camera reverses through the same scrambled paper; its
    window, monitor and room return at their original coordinates. The warning
    expands across the file from 31.9–32.6 seconds. Only after full coverage is the
    document unmounted. End on the same locked screen, never recovered contents.
13. **Layering audit:** see verification section below. Physical workplace,
    document, warning and owner captions are explicit ordered layers. No
    separate floating-paper position, dark overlay or stale document remains.
14. **Reduced motion:** six held sample views and 0.65-second fades, no travelling
    camera or fragment movement; identical caption wording and schedule.
15. **Contact sheet:** `tools/history_lab_motion/out/wannacry-r4/contact-sheet.png`.
    Eight labeled required states, 1280×1584; individual full-resolution PNGs in
    `out/wannacry-r4/stills/`.
16. **Review:** <http://127.0.0.1:7394/?review=daylight-camera-r4>.
    Local packaged files in `out/wannacry-r4/review/`.
17. **Files:** source, tests, build/review scripts and documentation listed below.
18. **Commit:** one focused proof-revision commit after verification; final ID is
    reported in the handoff. Earlier proofs and the immutable V1 tag are preserved.
19. **Known issues:** silent proof, not final film/product integration. Human
    visual/comprehension/accessibility acceptance is pending; physical Android is
    not claimed. Small decorative workstation details can need fullscreen.
    Narration rights/settings/timing remain later production checks.
20. **Readiness:** ready for owner visual review after the checks below;
    not full-film authorization or accepted visual quality.
21. **People:** none added—no faces, silhouettes, hands or human animations.
22. **Full film:** not started. No network, NHS-scale or kill-switch animation.
23. **Credits:** zero ElevenLabs or other narration/media-provider calls/credits.
    No audio generation, music or sound effects.

## Exact on-screen educational copy

```text
MAY 12, 2017
An ordinary morning.

FILES LOCKED.

READABLE.

ENCRYPTED.
The information is still there.
But you can't read it normally.

This is ransomware.
It locks access
and demands payment.
```

These are not narrated subtitles; this proof has no audio stream.
The final two-line caption has a small local contrast backing only for its hold,
not a permanent caption strip. No extra “inside a file” or algorithm caption.

## Verification

Final export, transition-sheet inspection and actual Chrome playback checks pass.
Completed source checks: **62 motion tests passed, 0 failed, 0 skipped**, including
15 WannaCry tests and 47 unchanged existing-film tests; TypeScript and Prettier pass.

- Tests cover exact caption whitelist/no text in silent beats, fixed document
  geometry, viewport coverage before room unmount, warning coverage before
  document removal, camera determinism/bounds, frozen ordinary activity,
  harmless fields, all letter transformations, motion-reduced states, isolated
  outputs and preserved script/claim linkage.
- First development run exposed an ES2022 compatibility issue with
  `findLastIndex`; replaced it with an explicit bounded loop, not a compiler
  target change. The initial newly authored camera test assumed a two-unit
  maximum; the intended 185-unit/four-second quintic move has a mathematical
  peak below three units/frame. Corrected that assertion (measured 2.89009),
  retaining full-frame continuity and no production/research gate changes.
- First visual review caught the READABLE caption on an accent line and the
  final caption against the stand; corrected spacing/contrast. Switching from
  monospaced to proportional text exposed letter overlap; explicit conservative
  advances fixed it before final export. The abstract field was also inset to
  keep held fragments inside the picture.

### Media, transitions and browser

- Both exports report **35.000000 seconds, 1920×1080, H.264, 30/1 fps** and
  video only. Full FFmpeg decode of each completes with exit code 0.
- Normal: **10,028,550 bytes**, render 153.098 seconds;
  SHA-256 `cf54bfed519cb28d3f6887fc4691ca0065629b4ee85eb74196a7a3f80180fa77`.
- Reduced: **2,105,336 bytes**, render 130.148 seconds;
  SHA-256 `073946e534c3bbd1afb070ed62aa9cad2a840cb6a2012b8d5c9129f3beb59ba5`.
- Eight labeled contact stills, full-resolution readable/final frames and
  **774 consecutive transition frames across 26 sheets** were visually
  inspected. Inclusive windows: 0–318 (hospital/monitor/interruption),
  449–605 (entry), 689–869 (transformation), 870–986 (return/takeover).
  No lingering room inside the paper, clipping, incorrect layer order,
  unexpected jump, caption flicker or stale document was observed in these
  windows. This is not a claim that all 1,050 frames received human inspection.
- Final batch audit generated all 774 frames in 115.118 seconds. Two slower
  serial audit attempts were deliberately stopped and not counted as passes;
  their partial evidence was replaced by the complete batch audit.
- Real Chrome passes 10 check groups: packaged-media hashes; duration/no
  autoplay; replay/pause; state-preserving reduced-motion switching; end/replay;
  keyboard focus/seven-beat transcript; 390px/200% written-text layout and OS
  reduced-motion preference; zero outside HTTP requests and zero happy-path
  errors; deliberate missing-video fallback/transcript; HTTP 206/416 ranges,
  POST 405 and traversal 403. The deliberate missing-video test produces two
  expected error records, not unexplained happy-path failures.
- Replay-to-progress measured 573.290 milliseconds in one local sample, not a
  benchmark percentile. Evidence: `out/wannacry-r4/browser-result.json`,
  `audit-result.json`, `audit-sheets.json` and the packaged manifest.
- React review kept state deterministic from the frame; full-flow verification
  covered the exported media, server and real browser rather than source alone.

### Scope, privacy and processes

No credentials, environment secrets, private inputs or provider APIs were used.
The browser made no external runtime requests. The only source links retained
are the existing Microsoft/NAO references; video and fonts are local.
No dependency, detector, frozen narration or application behavior changed.

Tests/renderers/audit workers and their controlled browser processes have exited.
The R4 preview remains available on **127.0.0.1:7394**, PID **30964**, for owner
review. To stop it later, first verify that PID still names this exact Node
`scripts/serve-preview.mjs --wannacry` process, then stop that PID only.
Existing ILOVEYOU/platform/R1–R3 preview servers were not stopped or changed.
No Docker/backend service was started. Pre-existing unrelated working-tree
changes remain untouched and are excluded from the focused commit.

Two non-test command invocations used an incorrect package directory/glob and
were rerun correctly; neither changed source nor counts as a passing check.

## Files changed

Motion source:
- `tools/history_lab_motion/src/wannacry/Hospital.tsx`
- `tools/history_lab_motion/src/wannacry/Objects.tsx`
- `tools/history_lab_motion/src/wannacry/Proof.tsx`
- `tools/history_lab_motion/src/wannacry/state.ts`
- New `tools/history_lab_motion/src/wannacry/TransformingRecord.tsx`
- New `tools/history_lab_motion/src/wannacry/documentMotion.ts`

Review/build/test:
- `tools/history_lab_motion/tests/wannacry.test.ts`
- `tools/history_lab_motion/review/wannacry.html`
- `tools/history_lab_motion/scripts/render-wannacry.mjs`
- `tools/history_lab_motion/scripts/package-wannacry.mjs`
- `tools/history_lab_motion/scripts/audit-wannacry.mjs`
- `tools/history_lab_motion/scripts/verify-wannacry.mjs`
- `tools/history_lab_motion/scripts/serve-preview.mjs` (WannaCry path/port only)

Documentation:
- This report; `WANNACRY_RESEARCH_AND_STORYBOARD.md`;
  `WANNACRY_FILM_STYLE_REVISION.md` historical-status note.
- `docs/ASSUMPTIONS.md`, `docs/DECISIONS.md`, `docs/TESTING.md`.
- `shared/content/history_lab/wannacry_2017/source/ASSET_PROVENANCE.md`.

No frontend/backend/ML, detector, accounts, normal-user data, research data,
frozen WannaCry narration/claims, ILOVEYOU composition or dependencies changed.
Pre-existing unrelated edits and fixture deletions remain unstaged.

## Commands and reproduction

From `tools/history_lab_motion`, with existing Node 26.8.1 and Chrome:

```powershell
npm exec -- prettier --write src/wannacry tests/wannacry.test.ts scripts/render-wannacry.mjs scripts/package-wannacry.mjs scripts/audit-wannacry.mjs scripts/verify-wannacry.mjs scripts/serve-preview.mjs review/wannacry.html
npm test
npm run check
node scripts/render-wannacry.mjs stills
node scripts/render-wannacry.mjs video
node scripts/render-wannacry.mjs reduced
node scripts/render-wannacry.mjs audit
node scripts/package-wannacry.mjs 'C:\Users\Rinay\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\node_modules\sharp'
node scripts/audit-wannacry.mjs 'C:\Users\Rinay\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\node_modules\sharp'
node scripts/serve-preview.mjs --wannacry
node scripts/verify-wannacry.mjs
```

Exact executables: `C:\Program Files\node-js\node.exe` and
`C:\Program Files\node-js\npm.cmd`. No install/download step.
Media tools: `node_modules/@remotion/compositor-win32-x64-msvc/`.
For each MP4: `ffprobe -v error -show_entries stream=codec_name,codec_type,width,height,r_frame_rate,duration -of json <media>`
and `ffmpeg -v error -i <media> -c:v rawvideo -f null -`.
Render overwrite is disabled; earlier revision directories are preserved.
Keyframes are rerenderable within R4. Generated review artifacts remain ignored.

## Owner review / stop

1. Open the R4 route, press Replay and use fullscreen.
2. Check the room feels like a hospital without needing a character.
3. At 10 seconds, judge the warning contrast and interruption.
4. At 15–20 seconds, watch the camera enter the same document, with no room behind it.
5. At 23–29 seconds, judge whether the now-unreadable information is clear.
6. At 29–35 seconds, check the return, coverage and short final caption.
7. Replay with Reduced motion; try the written visual explanation and controls.

STOP for owner review. Do not begin full-film production or narration.

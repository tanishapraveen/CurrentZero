# WannaCry — ILOVEYOU-style, people-free proof R3

**Historical checkpoint, not owner-approved.** Superseded on 2026-10-12 by the
owner's bright-hospital camera-journey direction. Current proof:
`WANNACRY_DAYLIGHT_PROOF_REVISION.md`. The results below describe R3 only.

Date: 2026-10-11. Baseline: `3b8ed90f1e0fb1fb2aa670183cafee6e9f7c29b9`.
Scope: revise the existing 32-second silent Phase B proof, then stop for review.

## Owner clarification and changes

The owner explicitly identified **ILOVEYOU**, not the first WannaCry draft, as
the look/format reference and requested no human. R2's technical pass did not
constitute visual approval.

- Re-authored the hospital as a people-free SVG workstation: detailed monitor,
  keyboard, mouse, telephone, folders, reception sign, window and supported desk.
  Removed the whole person and actor-animation state, not merely hidden layers.
- Referenced ILOVEYOU's dark teal, cream/sage palette, large Georgia serif type,
  blended negative space and restrained illustrated depth. No photo, raster
  plate, new external artwork or generated-media service.
- Removed the permanent bottom caption band. Main explanation sits beside the
  action with a gentle fade and seven-pixel entrance; reduced motion holds it.
- Maintained one continuous file identity: same monitor → document close-up →
  unreadable contents → same locked tile. Rebalanced camera/scale/position for
  the side-by-side composition, with no text/document overlap.
- Kept the approved 21-scene narration, factual ledger, six proof explanation
  labels, 32-second duration, safety boundaries and no-audio state unchanged.
  Full-storyboard staging now uses objects instead of staff.
- R3 uses `out/wannacry-r3`, manifest `wannacry-proof-3.0.0`, port 7393.
  Earlier outputs are retained; ILOVEYOU and normal platform source are untouched.

## Verification

- Complete motion tests: **59 passed, 0 failed, 0 skipped**.
- TypeScript and Prettier: **PASS**.
- Focused regressions replaced obsolete actor assertions with character removal,
  serif/negative-space format, preserved wording, bounded text transitions and
  reduced-motion behavior. Every visible-document frame stays right of the text
  by at least 80 logical pixels and inside the defined vertical/canvas bounds.
- Existing script digest, claim/source linkage, isolated composition, finite
  deterministic camera, physical screen mapping and locked-file-state tests pass.
- Inspected eight full-resolution frames: 60, 170, 325, 480, 572, 630, 825, 915,
  including partially scrambled text and return to the locked monitor.
- Inspected all ten labeled contact sheets: **293 consecutive frames in three
  windows** (130–170, 355–475, 755–885). The warning/text fades, file emergence
  and return stay continuous, preserve the illustrated setting and do not cross
  the text area. This is a bounded frame review, not a claim of human acceptance
  or inspection of every frame in the complete film.
- React-review guidance kept frame-derived animation separate from static
  artwork. Verification is scoped to review page → local manifest/media →
  actual Chrome decoder/player, not unrelated accounts/backend services.

- Both exports: **32.000 seconds, 1920×1080, H.264, 30 fps, no audio stream**.
  Full video decoding exits 0 for both. Normal: 6,025,752 bytes,
  SHA-256 `e4c1620718b2b7498cbd7406352e8b3f5fde6f52682e855cae4c406c7f050671`.
  Reduced: 613,702 bytes,
  SHA-256 `7514899656d93bf0d12e1589ef4f873c2f10e5c96ad572553329e00dc5ce2451`.
  Render times: 97.053 and 97.143 seconds respectively.
- Actual Chrome: **PASS**. Media hashes match manifest; no autoplay;
  play/pause/seek/end/replay, reduced-motion position preservation, keyboard
  focus, full six-beat transcript, 390px layout, 200% written-text enlargement and
  OS reduced-motion preference work. Zero external requests or happy-path errors.
  Deliberate missing-video 404 gives the safe fallback with transcript retained.
- Local HTTP checks: range 206, invalid range 416, POST 405, path traversal 403.
  One Replay-to-progress sample was 419.7536 ms; not a benchmark percentile.
- The direct-from-video transition extraction attempt could not use `select`
  or `settb`: those filters are absent from the bundled ffmpeg. It stopped with
  exit -22 without changing either video. Switched to the existing deterministic
  frame renderer for audit windows; full exported-video decode separately passed.

## Commands

From `tools/history_lab_motion`, existing Node 26.8.1 / Chrome and bundled tools:

```powershell
node node_modules/prettier/bin/prettier.cjs --write src/wannacry scripts/render-wannacry.mjs scripts/package-wannacry.mjs scripts/audit-wannacry.mjs scripts/verify-wannacry.mjs scripts/serve-preview.mjs tests/wannacry.test.ts review/wannacry.html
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
Media tools in `node_modules/@remotion/compositor-win32-x64-msvc`:
`ffprobe -v error -show_entries stream=codec_name,codec_type,width,height,r_frame_rate,duration -of json <media>`
and `ffmpeg -v error -i <media> -c:v rawvideo -f null -` for each export.
Failed optional extraction:
`ffmpeg -v error -n -i out/wannacry-r3/wannacry-proof.mp4 -vf "select='between(n,130,170)+between(n,355,475)+between(n,755,885)',scale=768:432,settb=1/30" -fps_mode vfr -frame_pts 1 out/wannacry-r3/audit/%04d.png`.
Inspection of `ffmpeg -hide_banner -filters` confirmed the missing filters.

The review server was started hidden as Node `scripts/serve-preview.mjs --wannacry`
from the motion package, PID **33404**, with logs in `out/wannacry-r3/server.*.log`.
It binds only `127.0.0.1:7393`. Keep it available for owner review; stop it using
`Stop-Process -Id 33404` after confirming that PID still identifies this server.
Existing review/main-platform processes were not stopped or restarted.
Final process inspection confirms render/audit/test jobs have exited and the
verification browser was closed by its harness. Only the R3 preview is intentionally
left running for this task; no backend or Docker service was started.

Source boundary checks: `git diff --check`; unchanged diff for ILOVEYOU,
frontend/backend/ML, frozen WannaCry script and claims; immutable V1 tag check;
scoped credential-pattern scan; process and loopback-listener inspection.
No secrets or environment files were read. No dependencies installed or provider
calls made. No detector, account or normal-user data used.

## Limitations and manual review

- This remains a **silent 32-second sample**, not full-film production or app
  integration. No narration, music or sound effects exist in this revision.
- Full-film voice settings, narration timing and distribution rights still need
  their later production checks. No competition-release approval is inferred.
- Small decorative screen details can require fullscreen; the main explanation
  remains prominent and the complete six-beat written alternative is available.
- Physical Android and human screen-reader/visual acceptance are not claimed.
- Prior unrelated documentation edits, deleted fixtures and untracked projects
  are preserved unstaged. Details of process status and the focused commit are
  supplied with the final handoff.

Open <http://127.0.0.1:7393/>, press Replay, and compare the typography/palette and
object-led movement with ILOVEYOU. Confirm the lack of people and clear separation
of explanation and action; try reduced motion and the written explanation.
**STOP for owner visual approval. Do not start the full film yet.**

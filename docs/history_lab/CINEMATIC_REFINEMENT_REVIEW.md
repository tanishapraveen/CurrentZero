# ILOVEYOU — cinematic refinement review

Date: 2026-10-10. Starting commit: `5b3492e61dcee17900844539999d1e6999dabfb3`.
Classification: **OWNER REVIEW REQUIRED — not final film acceptance**.

## Authorization and preservation

The owner approved the Remotion feasibility direction, then supplied a directed
19-scene re-edit. On October 10 the owner explicitly retained "Once it was opened,
the worm began to act." and approved **4:12**. These resolve the two pre-edit
questions. The previously isolated attachment is the visual referent; merely
receiving the message never starts the conceptual execution pulse.

The 240-second draft and earlier exports/compositions remain untouched. This
revision uses `HistoryCinematic30`, `out/cinematic-r1`, and a separate review
player. The protected V1 tag object remains
`ac3b4a69d4961a1ce453d8745c24280f6a65972f`, resolving to
`cf2c5ea716eac4341a9c382b0a95c600369c5d3c`. No tag, detector, backend, provider,
account, private-research or main Flutter change is included.

## Timing and script (completion items 1–5)

252 seconds, 1,920 × 1,080, 30 frames/second, silent. All supplied words are
preserved in `src/cinematic/script.ts`; all 43 beats were compared directly to
the owner attachment (43 matched, zero unmatched). Line breaks differ for the HHS/NASA
composition only. The HHS figure remains approximate and institution-specific.

| Scene | Time | Subject |
|---|---|---|
| 1 | 0:00–0:08 | Date |
| 2 | 0:08–0:22 | Email |
| 3 | 0:22–0:36 | Attachment |
| 4 | 0:36–0:49 | Opened |
| 5 | 0:49–1:05 | One becomes many |
| 6 | 1:05–1:21 | Scale explodes |
| 7 | 1:21–1:37 | World |
| 8 | 1:37–1:47 | Freeze/question |
| 9 | 1:47–2:00 | Dive back |
| 10 | 2:00–2:14 | Familiar sender |
| 11 | 2:14–2:29 | Address book |
| 12 | 2:29–2:43 | File damage |
| 13 | 2:43–2:58 | Infrastructure strain |
| 14 | 2:58–3:12 | HHS |
| 15 | 3:12–3:23 | NASA |
| 16 | 3:23–3:36 | Cleanup |
| 17 | 3:36–3:49 | Trust |
| 18 | 3:49–4:00 | Modern transition |
| 19 | 4:00–4:12 | Ending |

## Editing and visual treatment (items 6–18)

- **Continuity:** the original CRT persists through inbox, isolated attachment,
  software activity and address-book reveal. Contact rows emit envelopes into
  depth-staggered computers. Envelope positions interpolate into the world map.
  The return passes through the network and a generic institution to the same
  computer. Files, mail hardware and the original message connect the later acts.
- **Caption panel:** removed from this composition. Text occupies scene-specific
  negative space, sometimes above or below the focal object; the world has a
  blended lower gradient, not a persistent rectangle. Optional native subtitles
  are off by default and independent of the movie typography.
- **Camera/rhythm:** restrained opening, progressively retreating network view,
  short accumulating map burst, frozen question, largely text-free dive,
  deliberate mechanism/file beats, overload build, slower recovery, quiet close.
  Camera/layer values are frame-derived and tested at 30 and 60 fps.
- **Reveals:** isolated attachment; address-book recipients; network-to-world;
  HHS count; oversized "trust."; old screen becoming a modern unbranded device.
- **Depth:** approved perspective CRT, staggered scales/positions, curved paths,
  foreground envelopes, shadows, side faces, light falloff and overlapping layers.
  This remains 2D, not a claim of new 3D character animation.
- **Composition fixes:** inspected all 19 keyframes and 40 intermediate frames
  before the master render. Corrected text/art collisions in attachment, file,
  NASA and recovery compositions; varied top/side/lower text placement; enlarged
  the HHS count; retained recognizable Natural Earth geography.
- **HHS:** detailed but generic institution/mail imagery, large two-line count,
  followed by disruption duration. No global counter or exact building claim.
- **NASA:** generic file archive without NASA logo. Selected damaged pages return;
  other gaps remain. Tile proportions are symbolic, not recovery statistics.
- **Recovery:** local file/backup hardware, partial restoration and return to the
  original computer. No universal restoration or instant cure claim.
- **Trust:** original message returns, surrounding activity quiets, "trust." is
  the dominant word. No fictional victim quotation or mind-reading.
- **Modern transition:** screen proportions/rounding change into an unbranded
  phone while the mail motif persists; the original CRT returns for the close.
- **Ending:** owner lines appear one at a time; the computer retreats and the
  title fades to black. No completion badge, quiz or next-incident autoplay.

## Factual and accessibility evidence (items 19–22)

Current primary-source check: [GAO, May 18, 2000 testimony](https://www.gao.gov/assets/t-aimd-00-181.pdf),
printed pp.1–4 for the mechanism/spread, pp.7–9 for impact/restoration. Printed
p.7 supports both the approximately 3 million HHS messages and at least 1,000
NASA files, including incomplete recovery as reported then. The
[May 10 testimony](https://www.gao.gov/assets/t-aimd-00-171.pdf) remains supporting
background. No unsupported worldwide cost/count or held attribution is admitted.

Every movie beat has a FACT or EDITORIAL BRIDGE designation, plus a page locator
or interpretation boundary. Additive `cinematic_claims.json` records HHS, NASA,
execution and visual caveats without changing historical pilot-use flags.
The full generated transcript exposes those bindings next to each line.

Accessibility provisions: native keyboard-accessible video controls, explicit
Play/Pause, Replay, chapter buttons, visible focus, optional timed subtitles,
separate full transcript and visual descriptions. Controls do not auto-hide
except the browser's own native video controls. A direct `?motion=reduce` route
and OS preference select still scenes, all script beats and descriptions; there
is no animated camera in this mode and no autoplay. This is not a completed
human screen-reader or physical-device acceptance review.

Keyframes: `out/cinematic-r1/review/contact-sheet.png`, 1,440 × 2,128, all 19
scenes labeled. Required scenes 2,3,6,7,8,11,14,15,17,19 are included.
Transition contact sheet: `out/cinematic-r1/transition-contact.png` (40 samples).

## Render and browser evidence (items 23–27)

Master: H.264/yuv420p, CRF 19, 1080p30, silent. Runtime: H.264/yuv420p, CRF 22,
fast preset, fast-start, same dimensions/rate/duration. Render concurrency one;
encoder threads one. No new dependency, cloud renderer, public upload or provider.

Master render completed in **1,083.746 seconds** with one worker. Runtime encoding
completed in **520.074 seconds** with one encoder thread. Available host memory
was tight, so workers were not multiplied. Both measured files are 1080p30,
252.000 seconds, H.264 and silent; runtime encoding decoded the entire master.

| Export | Bytes | Decimal MB | Average container bitrate |
|---|---:|---:|---:|
| Master, CRF 19 | 56,985,349 | 56.99 | 1.809 Mbit/s |
| Fast-start runtime, CRF 22 | 35,517,653 | 35.52 | 1.128 Mbit/s |

The runtime copy is approximately 38% smaller without changing dimensions or
frame rate. Additional assets: 19 review JPEGs total **1,497,130 bytes**; labeled
contact sheet **1,788,504 bytes**; transcript **13,344 bytes**; captions **3,126
bytes**. This is a local-workstation measurement, not a public-network or
production-performance claim.

Actual Chrome verification: **10 check groups PASS**, plus **5 supplemental
control checks PASS**. Full native playback ended after **252.015 seconds** at
normal speed: **7,556 measured frames, zero dropped frames, zero waiting/stall
events, zero decoder errors**. The measurement starts after initial decoding;
the source remains 7,560 frames. First presented frame after Play: **39.2 ms**.
Three cache-disabled local navigation-to-decoded-frame starts: **1.517, 0.260,
0.140 seconds** (not three cold operating-system disk-cache measurements).

All 43 native subtitle cues match exact text/timing. Every reduced-motion scene
contains every script beat and description. Tab/Enter focus/activation, chapters,
pause, Replay, Previous/Next, end-to-stills state, direct reduced route, OS reduced
preference, 390px/200% text and the full transcript passed. HTTP range, invalid
range, rejected mutation, traversal containment and both movie hashes passed.
**No browser-console errors or external requests** occurred. The actual encoded
HHS frame and narrow reduced-motion screenshot were visually inspected.

Evidence: ignored local `master-render.json`, `web-encode.json`,
`package-results.json`, `browser-results.json`, `continuous-playback.json`,
`control-results.json`, `browser-desktop.png`, `browser-narrow-reduced.png` in
`out/cinematic-r1`.

Android: installed `adb devices -l` returned no attached device. Physical Android
playback is **NOT VERIFIED**; no emulator was installed/started and desktop
responsive checks are not represented as Android acceptance.

## Automated checks and commands

Completed checks:

- TypeScript and Prettier: PASS.
- Complete authoring suite: **37 passed, 0 failed** (8 new cinematic tests).
  This includes a public-copy fingerprint guarding all 43 beats after direct
  comparison with the owner attachment.
  Initial ledger-description-length assertion found the terse HHS binding;
  the binding was expanded and the suite rerun successfully, not weakened.
- Existing Python History Lab regressions: **63 passed**, one existing Starlette
  TestClient/httpx deprecation warning; no skipped test.
- Repository privacy/artifact/history scan: PASS, seven checks, zero secret
  pattern matches across 274 existing commits; generated/private paths ignored.
- Whitespace check: PASS (Git's existing Windows LF/CRLF notices are not defects).
- Node syntax checks: PASS for render, encode, package, browser verification and
  the review player. React review: pure frame-derived scenes, no network/state
  effects in compositions, existing local assets, hidden layers short-circuited,
  typed copy/timing separated from art. No added runtime dependency.
- The first browser run stopped at its Enter-key assertion: the CDP test event
  omitted the native carriage-return text. The event was corrected (no player
  workaround and no removed assertion), and keyboard activation/focus then
  passed. Caption, transcript, still-mode, narrow/200% layout and chapter checks
  passed before the full-playback phase of the second run.

From `tools/history_lab_motion`, using the installed Node/npm in PATH:

```powershell
npm.cmd run format
npm.cmd run check
npm.cmd test
node --experimental-strip-types scripts/render-cinematic.mjs stills
node --experimental-strip-types scripts/render-cinematic.mjs transitions
node --experimental-strip-types scripts/package-cinematic.mjs C:\Users\Rinay\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\node_modules\sharp --design-only
node --experimental-strip-types scripts/render-cinematic.mjs master
node scripts/encode-cinematic.mjs
node --experimental-strip-types scripts/package-cinematic.mjs C:\Users\Rinay\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\node_modules\sharp
node scripts/serve-preview.mjs --cinematic
node scripts/verify-cinematic.mjs
node scripts/verify-cinematic-controls.mjs
```

Repository root checks:

```powershell
.\.venv\Scripts\python.exe -m pytest backend/tests/test_history_motion_spike.py backend/tests/test_history_pilot_package.py backend/tests/test_history_artwork.py --no-cov -p no:cacheprovider --basetemp frontend/build/history-cinematic-tests
.\.venv\Scripts\python.exe scripts/audit_repository.py
git diff --check
git diff --cached --check
```

Read-only preflight also verified HEAD, status, V1 tag/commit, free review port,
installed tool versions, render resource use and the connected-device list.
Local Sharp contact-sheet assembly produced review artifacts only. No full
backend/ML/Flutter release gate was rerun for an isolated authoring change.

## Handoff, scope and limitations (items 28–33)

Changed/added: cinematic script/state/art/composition; new render/encode/package/
browser-check scripts; separate review HTML/CSS/JS; additive factual ledger;
composition registration and isolated server mode; focused tests; this report,
README, ASSUMPTIONS, DECISIONS and TESTING. No new runtime dependency.

Commit: one focused cinematic-refinement commit; its ID is returned in the
handoff. No tag or push is created. Final staged-patch secret and whitespace
checks passed before committing. A supplemental-test formatting warning was
corrected with the project formatter; the final full formatting/type gate passed.

Review route: `http://127.0.0.1:7385/`.
Reduced motion: `http://127.0.0.1:7385/?motion=reduce`.
Transcript: `http://127.0.0.1:7385/transcript.html`.
Master: `tools/history_lab_motion/out/cinematic-r1/iloveyou-cinematic-master.mp4`.
All media are ignored local review artifacts, not committed production assets.

Process state: render, encode and verification jobs completed; their temporary
test browsers closed. Only this pass's loopback review server is intentionally
left running, **PID 27324**, at port 7385. Stop it with Ctrl+C in its terminal,
or after verifying the PID still belongs to `serve-preview.mjs --cinematic`,
`Stop-Process -Id 27324`. Previously running review servers/tabs are preserved.
Docker, backend, Flutter and provider services were not started for this pass.

Known limits: physical Android and assistive-technology review outstanding;
silent movie, not voice narration; illustrative reconstructed art, not footage
or measured geography; human judgment of cinematic quality still required;
main-app integration intentionally not performed in this refinement.

Preserve existing unrelated changes in KNOWN_LIMITATIONS, MANUAL_ACCEPTANCE,
six missing screenshot fixtures, and unrelated untracked project directories.
Do not stage, recreate or delete those. Their presence means the overall working
tree is not clean even after a focused film commit.

Manual review: play from the beginning without chapter jumping. Judge continuity,
readability, the world pause/dive, HHS scale, NASA seriousness, the trust/modern
transition and the ending. Then try Tab/Enter, chapter seek, Replay, subtitles,
reduced motion and transcript. The owner must give a strong YES before this is
called complete. **No other History Lab incident was started. Stop for review.**

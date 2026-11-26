# WannaCry visual-proof checkpoint

**Historical R1 checkpoint. Owner rejected its realistic visual style.**
R2 is documented in [the clipart revision report](WANNACRY_CLIPART_REVISION.md).
The technical results below remain historical; they do not imply visual approval.

Date: 2026-10-11. Scope: **Phase A + Phase B only**.
Status: **TECHNICAL CHECKS PASS — OWNER VISUAL APPROVAL PENDING**.
Starting commit: `475986f7f0f33b47cab6f1c9418e2699e2f11cdf` on `codex/v2-development`.

## Required checkpoint report

1. **Research:** complete for this checkpoint, with explicit source-access and
   historical-uncertainty limits. No malware or suspicious destination contacted.
2. **Authoritative sources:** [Microsoft incident analysis](https://www.microsoft.com/en-us/security/blog/2017/05/12/wannacrypt-ransomware-worm-targets-out-of-date-systems/),
   [MS17-010](https://learn.microsoft.com/en-us/security-updates/securitybulletins/2017/ms17-010),
   [NAO NHS investigation](https://www.nao.org.uk/reports/investigation-wannacry-cyber-attack-and-the-nhs/),
   [NCSC guidance](https://www.ncsc.gov.uk/blog-post/wannacry-ransomware-guidance-updates),
   [NCSC/NCA report](https://www.ncsc.gov.uk/files/ncsc_nca_report.pdf),
   [archived NHS Digital alert](https://digital.nhs.uk/cyber-alerts/2017/cc-1411).
   Exact publication/access dates and locators are in the ledger.
3. **Uncertainty:** no invented initial phishing email/first victim; affected
   trusts are not all infected; recorded cancellations are not the total estimate;
   stopping new spread does not restore existing encrypted files. NCSC/NCA was
   reviewed through an official indexed excerpt, not a successful full-PDF read.
   NHS Digital's archive warning is preserved; no current treatment advice relies
   on it alone. No claim of millions of victims, universal immunity or guaranteed recovery.
4. **Claim ledger:** `shared/content/history_lab/wannacry_2017/claims.json`,
   `wannacry-claims-1.0.0`, 17 claims / six sources.
5. **Script correction:** approved scene 15 now says “The malware was checking
   whether it could reach a particular internet address.” All other narration is
   retained with whitespace normalization. Ending uses the owner's preapproved
   “ONE WEAKNESS. ONE OUTBREAK. A WORLDWIDE WARNING.” alternative.
6. **Final storyboard:** complete 21-scene table in
   [research and storyboard](WANNACRY_RESEARCH_AND_STORYBOARD.md); this is a production
   plan, not 21 completed animated scenes.
7. **Timing:** provisional 5:50 across 21 scenes, within the approved approximate
   5–6 minute allowance; future real Max recording determines final timing.
8. **Identity:** contemporary 2017 hospital daylight, cool blue/white/teal, restrained
   coral, detailed realism. No reused retro inbox or global-map sequence.
9. **Hospital:** reception desk, credible monitor/keyboard/telephone, waiting area,
   corridor and background staff. The same monitor anchors the whole proof.
10. **Character:** one fictional warm-brown-skinned staff member with tied dark hair,
    navy blouse and teal lanyard. Identity stays constant. She is part of a flattened
    illustrated plate, not a newly animated performance; no character-rig claim.
11. **Ransom screen:** newly authored simplified screen with lock and payment-demand
    wording. No copied operational ransomware UI, wallet, contact or payment control.
12. **Encryption:** the same document grows from its screen tile, retains its sheet,
    changes readable synthetic rows to abstract marks, then returns still locked.
    This is a conceptual view, not actual encryption code or a document-click infection.
13. **Transitions:** four-corner perspective mapping fixes content to the monitor;
    eased camera travel and matched-position document reveal/return preserve continuity.
14. **Proof result:** normal and reduced-motion media rendered; real Chrome checks
    pass. Ten keyframes and 293 frames across critical transitions visually inspected.
    Owner decides whether the look/clarity/motion meets the requested film quality.
15. **Duration:** exactly 32.000 seconds, 960 frames.
16. **Format:** 1920×1080, 30 fps, H.264/yuv420p; no audio stream. Source illustration
    is 1672×941, so the background is upscaled; output size is not native source detail.
17. **Review:** <http://127.0.0.1:7391/>. Local media and evidence under
    `tools/history_lab_motion/out/wannacry-r1/`; generated outputs remain ignored.
18. **Assets:** original hospital PNG + provenance, synthetic work/ransom screen,
    editable document/lock/mark geometry, perspective/camera state, six visual
    explanation beats and existing local Roboto fonts. See asset plan below.
19. **Accessibility:** explicit Play, native controls, Replay, reduced-motion export
    and OS preference, keyboard-visible focus, responsive page, complete visual
    explanation, safe media error. No blinking/flashing/audio. Small-screen video
    details are small; fullscreen and the enlarged written explanation remain available.
    Human screen-reader/physical-device acceptance is not claimed.
20. **Factual/safety review:** synthetic records only; no real identities, executable
    content, live malicious destinations, telemetry, credential handling or provider
    calls at runtime. Unavailable checks/uncertainty retained. Image generation was
    one offline-authoring call using synthetic production instructions only.
21. **Remaining effort:** provisional 2–3 substantial production workdays for the
    remaining film plus 1–2 for supplied narration, alignment, exports/integration
    and verification. Not a guaranteed date; audio delivery/rights can affect this.
22. **Blockers:** owner proof approval is the next gate. Before later narration,
    confirm exact Max voice/settings and permitted intended distribution. Free-plan
    public/competition rights are not automatically cleared. No technical blocker
    prevents reviewing this silent local proof.
23. **ILOVEYOU:** film source, narration, captions, media, player and progress behavior
    untouched. All 47 existing motion tests still pass; no shared Flutter change.
24. **No third incident:** none started. Target/SolarWinds/other incidents are not in scope.

## Asset plan and source boundaries

| Asset | Checkpoint state | Later work after approval |
| --- | --- | --- |
| Hospital / staff plate | Original image generated, stored with exact prompt/hash | Matched recovery/coordination views only as needed; identity review |
| Monitor / documents / locks | Editable layered proof implementation | Extend in same visual grammar |
| Network / organizations | Storyboard only | Detailed physical connections before simplification |
| Update / bounded weakness | Storyboard only | Show specific repair, not invulnerability |
| NHS scale / service disruption | Claim-linked storyboard only | Sequential, clearly defined figures and restrained consequences |
| Reachability / kill-switch distinction | Storyboard only | New spread stops; already locked machines stay locked |
| Recovery / ending | Storyboard only | Return to original setting without universal restoration claim |
| Max narration / captions | Not generated | Confirm voice/rights; align actual audio without speeding speech |
| Main app / Android | Not modified | Shared-player integration and regression after full production |

Image-generation skill was used for the detailed original hospital plate. Its
exact prompt and provenance are in
`shared/content/history_lab/wannacry_2017/source/ASSET_PROVENANCE.md`.
React-review guidance informed deterministic frame-derived state, separate
components, static assets and no runtime providers. End-to-end verification
followed review page → local server → manifest/media → actual Chrome decoder.

## Verification results

| Check | Result / evidence |
| --- | --- |
| Complete motion test suite | **56 passed, 0 failed, 0 skipped**; 9 WannaCry + 47 existing |
| TypeScript / Prettier | PASS, `npm run check` |
| Approved narration freeze | All 21 scenes and scene content digest asserted |
| Claim linkage | All 17 claims have bounded uncertainty, source refs and valid scenes |
| Source asset integrity | Hospital PNG SHA-256 asserted by test |
| Deterministic motion | All 960 frame states finite/bounded/repeatable; screen corner mapping tested |
| Reduced motion | Five held semantic frames; same duration and final locked state |
| Actual Chrome | PASS: no autoplay; Play/Pause/Seek; end/Replay; reduced switch preserves position |
| Keyboard / layout | PASS: visible focus, Enter expands explanation, 390px, 200% explanation text |
| Runtime privacy | 0 external requests; 0 happy-path console/network errors |
| Failure path | Missing-video 404 intentionally exercised; safe message and six explanation beats retained |
| Server | 206 range, 416 invalid range, 405 mutation, 403 traversal; loopback-only |
| Playback latency | 554.4721 ms from Replay to observed >0.2s media progress, one local sample; not a performance percentile |
| Media inspection | ffprobe: both 32s, H.264, 1920×1080, 30/1 fps, video-only |
| Visual audit | 10 full-size keyframes + 293 consecutive frames in windows 130–170, 355–475, 755–885; 10 labelled sheets |
| Frozen application | No diff to frontend/backend/ML or ILOVEYOU source; V1 tag unchanged |

Visual audit found no observed screen detachment, unintentional occlusion, character
identity change or document-position jump in inspected windows. Dissolves and
aspect morphs are deliberate. These windows do not constitute a manual examination
of every frame in the film. Final wording/timing and educational clarity still
need owner review; film text is not spoken captions.

Corrections made during this checkpoint:

- Corrected a footer that described the document as unreadable before encryption.
- Matched document emergence/return to the projected tile and softened the handoff.
- Removed duplicate opening text.
- Initial contact-sheet attempt failed because the bundled ffmpeg lacks the tile
  filter; reused the established local Sharp package. No dependency installed.
- Initial browser gate exposed a missing favicon; linked the local poster as the
  icon. Second run passed. The later intentional missing-media 404 is not hidden.

Normal media: 9,521,758 bytes; SHA-256
`573b736553e77865ef95b4e2f39ce9384c625accdcf1f5fee4ffbec86e598f08`.
Reduced media: 943,513 bytes; SHA-256
`dd30fe0ee9bb8e6eb6f4732ff172995337be3e49d6890eb8c25b5a5e181a29be`.
Browser checks independently match both packaged hashes to the manifest.

## Reproduction and commands

Working directory: `C:\Users\Rinay\Documents\New project\tools\history_lab_motion`.
Existing Node: `C:\Program Files\node-js\node.exe` (26.8.1).
Existing Chrome: `C:\Program Files\Google\Chrome\Application\chrome.exe`.
Existing Sharp argument:
`C:\Users\Rinay\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\node_modules\sharp`.
No dependency installation or provider credential is required.

```powershell
node scripts/render-wannacry.mjs video
node scripts/render-wannacry.mjs reduced
node scripts/render-wannacry.mjs stills
node scripts/render-wannacry.mjs audit
node scripts/package-wannacry.mjs '<existing Sharp path above>'
node scripts/audit-wannacry.mjs '<existing Sharp path above>'
node scripts/serve-preview.mjs --wannacry
node scripts/verify-wannacry.mjs
npm test
npm run check
```

The render commands deliberately refuse to overwrite the two existing MP4s;
preserve/version previous outputs before a future approved rerender. During this
turn stills were refreshed after visual corrections. Formatting was run only on
new/changed files with `node node_modules/prettier/bin/prettier.cjs --write ...`.
The focused test command `node --experimental-strip-types --test tests/wannacry.test.ts`
passed all 9 before the complete suite. `ffprobe -v error -show_entries
stream=codec_name,codec_type,width,height,r_frame_rate,duration -of json <file>`
independently inspected each export.

Other checks: scoped `git status`, `git diff`, immutable tag resolution,
loopback listener/process inspection, task-file source scan, and HTTP HEAD.
No full backend/Flutter/Android gate was run: none of that source changed and
this checkpoint is not platform integration.

The local review was started with `Start-Process` (hidden window), Node arguments
`scripts/serve-preview.mjs --wannacry`, above working directory, stdout/stderr
under `out/wannacry-r1/server.*.log`. PID at checkpoint: **10540**.
Stop only after confirming that PID still names this review server:

```powershell
Get-CimInstance Win32_Process -Filter 'ProcessId = 10540' | Select-Object Name,CommandLine
Stop-Process -Id 10540
```

## Manual owner review

1. Open <http://127.0.0.1:7391/> and press Play/Replay, optionally fullscreen.
2. Watch the full 32 seconds. Does the hospital feel credible and the move from
   screen → file → unreadable contents → locked screen make immediate sense?
3. Check that the file is still there, but its contents cannot be read normally;
   it must not look like clicking this document caused the infection.
4. Try Reduced motion and Play, then the written explanation. No narration is
   expected at this gate.
5. Approve the visual direction or identify changes before full production begins.

## Preserved work, process state and limitations

- Render/test/audit processes and their owned headless browsers exited. Only the
  new loopback review server remains for owner review. Existing port-7390 platform
  server was left untouched; no Docker/backend/session restart was needed.
- Product runtime, detector, external AI flag, Live QR status, lessons, games,
  account/history behavior and V1 release are unchanged.
- Pre-existing edits to `docs/KNOWN_LIMITATIONS.md`, `docs/MANUAL_ACCEPTANCE.md`,
  six deleted screenshot fixtures and unrelated untracked project directories
  are preserved, not staged. New limitations are kept in this scoped report to
  avoid overwriting those files. The overall working tree is therefore not clean.
- Task changes are the new WannaCry source/content/review/build/test/report files,
  additive `--wannacry` preview option and scoped assumptions/decisions/testing notes.
- No production release, full-film completion, narrator readiness, physical
  Android acceptance or human accessibility approval is claimed.
- **STOP: await owner visual-proof approval.** No full film or third incident begun.

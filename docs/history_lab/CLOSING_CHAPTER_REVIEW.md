# History Lab — complete story draft and closing review

Date: 2026-10-09. Starting commit: `1e5be3d591a5df98bc1b3bc37e60f54dc878d1a9`.
The owner approved the damage/recovery chapter and authorized continuing.
Status: automated closing checks PASS; owner review of the new ending pending.

## Scope

Append **2:48–4:00**: ordinary work displaced by repair, uncertainty about total
loss, a recap of the familiar-looking email and runnable attachment, warning
difficulties, GAO's recommendations, and a quiet source-backed ending.
The approved first 168 seconds are preserved without re-rendering or re-encoding.
This completes the planned story draft, **not product integration or final copy
approval**. No new incident, legal aftermath, audio, quiz, score, learner choice,
alternate history, external service, or app/detector/backend/auth change.

## Sources and boundaries

Rechecked the [May 18, 2000 GAO testimony](https://www.gao.gov/assets/t-aimd-00-181.pdf):
printed pp.4–5 discuss conflicting estimates and uncertainty about overall loss;
p.6 describes warning/communication difficulties; p.7 documents staff diversion;
p.9 recommends warning, practice and alternative communication arrangements.
The [May 10 testimony](https://www.gao.gov/assets/t-aimd-00-171.pdf) remains the
earlier mechanism/recovery source. Both are linked under the review player.

- H03/H05/H11/H13 are bound to this chapter without changing original pilot flags.
- Additive `closing_claims.json` records C01/C02/C03 with page-level support.
- Estimate bars have no numeric scale; their lengths are editorial illustrations.
- No dollar counter, global infection count, exact agency network topology,
  named victim, invented private correspondence or historical photograph.
- The cost statement is explicitly dated to GAO's May 2000 report, not a claim
  that later estimates cannot exist or that damage was minor.
- The recommendations are labeled as recommendations, not implemented outcomes
  or a claim that one action could have prevented the incident.
- All diagrams, clock movement and paperwork are illustrative. No actual script,
  mailbox, contact information, private data or malware exists in this review.

## Changed files

- `src/closing.ts`, `src/ClosingSequence.tsx`: seven shared cue/timing definitions,
  deterministic motion, detailed desk/paperwork/telephone, recap and source scenes.
- `src/Root.tsx`: isolated four-minute composition.
- `src/RecoverySequence.tsx`: exports existing repair illustration unchanged for
  the transition. Earlier scene rendering remains unchanged.
- `scripts/render.mjs`, `output-path.mjs`, `assemble-recovery.mjs`: isolated
  closing mode, bounded tail render, no-overwrite assembly, full prefix comparison.
- `scripts/package-connected.mjs`, `review/review.mjs`, `serve-preview.mjs`:
  27-cue versioned draft package, new-ending shortcut and loopback port 7384.
- `scripts/verify-connected.mjs`, `tests/closing.test.ts`,
  `tests/output-path.test.ts`: closing regressions and actual browser checks.
- Additive claim ledger, README, assumptions, decisions and testing documentation.

The pre-existing edits to `KNOWN_LIMITATIONS.md` / `MANUAL_ACCEPTANCE.md`, six
missing screenshot fixtures, and unrelated untracked projects are not included
or modified. Scoped limits/manual steps are recorded here instead.

## Commands

From `tools/history_lab_motion` with `C:\Program Files\node-js` on PATH:

```powershell
npm run format
npm run check
npm test
Get-ChildItem scripts -Filter *.mjs | ForEach-Object { node --check $_.FullName }
node scripts/render.mjs stills --closing --revision=closing-r1
node scripts/render.mjs boundaries --closing --revision=closing-r1
node scripts/render.mjs mp4 --closing --revision=closing-r1
node scripts/assemble-recovery.mjs --closing
node scripts/package-connected.mjs "C:\Users\Rinay\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\node_modules\sharp" --master --closing
node scripts/serve-preview.mjs --closing
node scripts/verify-connected.mjs --closing
& '.\node_modules\@remotion\compositor-win32-x64-msvc\ffmpeg.exe' -hide_banner -i out/closing-r1/history-spike.mp4 -c:v rawvideo -threads 1 -f null - -nostats
```

From repository root:

```powershell
.\.venv\Scripts\python.exe -m pytest backend/tests/test_history_motion_spike.py backend/tests/test_history_pilot_package.py backend/tests/test_history_artwork.py --no-cov -p no:cacheprovider --basetemp frontend/build/history-closing-tests
.\.venv\Scripts\python.exe scripts/audit_repository.py
git diff --check
git diff --cached --check
git rev-parse v1.0.0
git rev-parse 'v1.0.0^{commit}'
```

Additional bounded checks: derived transition contact sheets using existing Sharp,
full local FFmpeg decode, exact-file staged-secret scan, scoped Git diff/status,
listener/process inspection. No dependency install or external provider call.

## Results

Completed checks:

- 29 Node behavior tests passed (six added), none skipped/failed.
- Strict TypeScript, Prettier and all MJS syntax checks passed.
- 63 focused Python tests passed; one existing Starlette/httpx deprecation warning.
- Seven new stills and 31 boundary frames rendered and inspected. Paper overlay
  and tabletop alignment were corrected before the movie render.
- Tail: 72 seconds, 5,725,711 bytes, 252.299 seconds render time, one worker.
- Complete movie: 240 seconds, 31,670,077 bytes (30.20 MiB), 1920×1080,
  H.264 at 30 fps, no audio. Packet-copy assembly passed.
- All **5,040 approved prefix frames** match after full decoded-pixel comparison.
  Prefix digest: `227aa6c81ee1a5efba2345565d5f9a27822eda228a2486c4045b8c5d2c3439ef`.
  Approved 168-second input file digest:
  `73369c485541c23d448c357d5e8345f94602fa5c2b16942f4d55c9ba47d829de`.
- Independent FFmpeg decode passed all 7,200 frames through 4:00, no decode error.
- Repository audit passed: no tracked sensitive environment files, no executable
  model artifacts, no history secret-pattern matches; ignored/private paths intact.
- All 12 browser check groups passed. Actual continuous playback reached 240s
  in 239.458 elapsed seconds after the initial half-second start observation;
  7,178 measured frames, **zero dropped frames**. One run, not a broad device
  performance guarantee. No console errors or external runtime requests.
- All 27 WebVTT cues, transcript entries and stills are available. Pause, seek,
  the 2:48 shortcut, return from stills and end-of-film still selection passed.
- 390px viewport, 200% text, OS reduced-motion preference, keyboard traversal and
  visible focus passed. Desktop and narrow screenshots inspected. Actual screen
  reader/physical-device acceptance is not claimed.
- Range delivery (206), mutation rejection (405), traversal rejection (403),
  invalid-range rejection (416), and export hashes passed.
- Staged secret-pattern counts and whitespace checks passed. V1 tag object remains
  `ac3b4a69d4961a1ce453d8745c24280f6a65972f`, resolving to immutable commit
  `cf2c5ea716eac4341a9c382b0a95c600369c5d3c`.
- Render, assembly, FFmpeg decode and fresh-browser test processes exited. Only
  the new review listener (PID 17832, `127.0.0.1:7384`) is intentionally retained,
  alongside the pre-existing review servers; no backend/database/provider started.

The React Best Practices skill informed the pure frame-derived components and
reuse of local artwork; no random state, timers, effects or network dependencies
enter the rendered scenes. Full-Story Verification traces the actual review page
through its local manifest/media/captions into decoder playback and still/transcript
controls. Neither is treated as evidence of unrelated app functionality.

## Manual review

1. Open `http://127.0.0.1:7384/` and choose **Watch the new ending (2:48)**.
2. Check the repair-to-cost transition, meaning of estimates, readability and pace.
3. Confirm the warning scene leads naturally into recommended teamwork, without
   appearing to show a fictional intervention changing the past.
4. Replay from the start to judge the full four-minute arc and quiet ending.
5. Try pause/seek, captions, still scenes, final scene, transcript and source links.
6. Review keyboard focus and narrow layout; human accessibility remains pending.

## Limits and stop boundary

- Silent film; no narrated audio or added sounds.
- Final wording pass still pending, including previously approved draft captions.
- Full film exists only in ignored local review outputs, not Flutter product assets.
- Native Chrome verification is not physical Android/iOS or screen-reader acceptance.
- Delivery compression/mobile memory/performance and app integration remain later
  work. The current CRF19 master is retained for review, not a final download budget.
- Jitter remains blocked as previously documented; no external authoring retry.
- Review server remains running for the owner; render/test subprocesses must close.
- No release tag, push, future incident, or automatic next milestone.

## Review service lifecycle

Start: `node scripts/serve-preview.mjs --closing` from the motion project.
It is a read-only loopback server, serving only its review directory. Ctrl+C
closes the listener and open connections. For this run the retained process is
PID 17832; verify its identity before stopping it externally. Earlier review
servers were deliberately left alone. Existing unrelated working-tree edits and
deleted fixtures remain outside the focused closing commit.

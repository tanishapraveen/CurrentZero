# History Lab — damage and recovery chapter

Date: 2026-10-09. Owner requested continuing the approved connected story.
Status: automated chapter checks PASS; owner review pending.

## Scope and continuity

This adds **1:45–2:48**, not the rest of the whole incident or product integration.
The first 105 seconds remain the approved `connected-r1` movie. Only the new
63-second tail is rendered; packet-copy concatenation retains the earlier movie
without re-encoding it. The assembly gate compares decoded-pixel SHA-256 for
all 3,150 opening frames, checks both chapter formats, and checks the assembled
168-second duration. Previous review outputs are not overwritten.

Six new beats: saved files → certain files replaced → email backlog → some
networks paused → software repair → time and differing impacts. The same
detailed CRT artwork links the stages. No working attachment, computer code,
real mailbox, recipient identity, private file, or external service is used.

## Historical boundaries

Primary source rechecked: [GAO testimony, May 10, 2000](https://www.gao.gov/assets/t-aimd-00-171.pdf),
printed pp.1–3. The original `claims.json` and its historical `pilot_use` flags
remain unchanged. H07/H08/H09 are bound to this chapter separately. Additive
`recovery_claims.json` binds R01 to some Department of Defense machines needing
complete software reloads, and R02 to a multi-day defense response and differing
effects. Neither claim establishes recovery of all lost files or a universal
restoration date. Earlier [May 18 testimony](https://www.gao.gov/assets/t-aimd-00-181.pdf)
remains a source for the broader story.

- Photo/music/notes drawings are explanatory examples, not a historical file list.
- Mail quantities and travel times are illustrative, not measured transmission data.
- The unplugged connector represents taking networks offline, not a literal
  reconstruction of an identified organization's hardware or response procedure.
- The software disc/repair desk is illustrative, not a recorded military site.
- Calendar pages have no dates; the setup bar stays incomplete. No instant fix,
  universal restoration, exact day count, or lost-file recovery is implied.
- File damage and overloaded communication are distinct. Merely receiving email
  is still not presented as executing its attachment.

## Implementation

- `src/recovery.ts`: shared cue text, timing, deterministic camera/queue/repair state.
- `src/RecoverySequence.tsx`: detailed file, mail-system, and repair illustrations.
- `src/Root.tsx`: separate 168-second review composition.
- `src/MechanismSequence.tsx`: optional caption suppression only for the overlap
  at the new chapter boundary; existing composition behavior remains the default.
- `scripts/render.mjs`: isolated tail/still/boundary render mode, one worker.
- `scripts/assemble-recovery.mjs`: bounded copy-only assembly and full opening
  pixel-equivalence check; no deletion or overwriting of earlier media.
- Review packager/server/browser harness: separately versioned manifest, 20 cues,
  new-part button at 105 seconds, loopback port 7383, same security restrictions.
- Native review fix: entering still mode at the end now keeps the final scene
  instead of returning to scene one; real-browser regression added.
- Six focused recovery tests plus output-isolation regression added.

React quality guidance was used to keep deterministic frame-derived state and
small stateless scene components. Full-story verification covers local page →
manifest/media → decoded playback/captions → still/transcript alternatives.
There is no API, database, credential, provider, or app session in this flow.

## Verification

- TypeScript strict checking, Prettier and all authoring/review JavaScript syntax
  checks: PASS.
- Node motion/caption/claim/output tests: **23 passed**, zero failed/skipped.
- Existing Python history-media/package/artwork tests: **63 passed** in 2.94s;
  one pre-existing Starlette/httpx deprecation warning.
- Six final chapter stills and 31 intermediate boundary frames inspected.
  Corrected a duplicate keyboard/mouse, a disc outside the tabletop, a repair
  heading overlapping the monitor, and ghosted opening captions before export.
- New tail: **63s, 1920×1080, 30fps, silent H.264, 4,905,262 bytes**;
  **231.888 seconds** to render using one worker. Not a playback benchmark.
- Assembled movie: **168s, 25,945,347 bytes** (about 24.74 MiB), below the
  separately scoped 40 MiB extended-review cap; previous 28 MiB cap is unchanged.
- All **3,150 decoded opening frames are identical** after packet-copy assembly.
  Pixel hash: `75acf877333f0b000eba7002af1f5704d49741ec38884892b11460feef1b935b`.
- Actual Chrome review: **11 grouped checks PASS**, including 20 native caption
  cues/transcript sections, the 105-second start button, pause, seek, replay,
  chapter-preserving still mode and end-of-film still-mode regression.
- Event-based full playback reached **168 seconds** in **167.431 seconds** after
  the initial half-second. **5,018 measured video frames, 6 dropped** (about
  0.12%); no console errors, media errors or external playback requests. One
  local run, not a general device/performance guarantee.
- OS reduced-motion preference, 390px width, 200% text, transcript, visible
  keyboard focus and local file hashes: PASS. Static server byte ranges: 206;
  POST rejected: 405; path escape rejected: 403; invalid range rejected: 416.
- Repository privacy/secret/artifact audit: all checks PASS. No credentials or
  private inputs used. Original V1 tag and commit verified unchanged.

Tooling check: the pinned minimal FFmpeg lacks `hash` and `rawvideo` muxers.
The verification uses its supported `image2pipe` with the rawvideo encoder,
hashing the decoded bytes incrementally in Node. No decoded-frame dump is saved
or accumulated in memory; exact byte count rejects incomplete decoding. No new
encoder or dependency was installed, and no verification expectation was reduced.

Two polling-based full browser runs timed out at the unchanged
duration-plus-15-second allowance. Neither is counted as a pass. The second
recorded a visible, unpaused player at 129.490 seconds with the whole movie
buffered and no media error. A bounded, read-only diagnostic
played across 105 seconds and from 164 seconds to the 168-second endpoint with
no media error; a complete independent decode produced all 5,040 frames. The
diagnostic ran alongside that decode and dropped frames, so it is not presented
as a playback-performance pass. Further 8-second probes at 120 and 0 seconds
advanced by 8.027 and 8.005 seconds at playback rate 1. Both clips also have
identical AVC configuration, profile and level.

The harness now waits on the browser's actual `ended` event, recording five-second
timing samples inside the page instead of crossing the automation boundary
every 100ms. With the **same 183-second deadline**, the complete control sequence
and continuous movie passed in 167.431 seconds. Media bytes and server behavior
were not changed to obtain this result. The exact cause of the polling interaction
is not conclusively isolated; both failed runs remain disclosed rather than
being relabeled as passes. Timeout diagnostics retain only
local playback state (position, buffering, visibility and error code), not
credentials or user content. No timeout allowance or test expectation was raised.

## Commands

From `tools/history_lab_motion` (installed Node directory added to process PATH):

```powershell
npm run format
npm run check
npm test
node scripts/render.mjs stills --recovery --revision=recovery-r1
node scripts/render.mjs boundaries --recovery --revision=recovery-r1
node scripts/render.mjs mp4 --recovery --revision=recovery-r1
node scripts/assemble-recovery.mjs
node scripts/package-connected.mjs C:/Users/Rinay/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp --master --recovery
node scripts/serve-preview.mjs --recovery
node scripts/verify-connected.mjs --recovery
node scripts/diagnose-recovery.mjs
```

Repository-root focused regressions and audit:

```powershell
.\.venv\Scripts\python.exe -m pytest backend/tests/test_history_motion_spike.py backend/tests/test_history_pilot_package.py backend/tests/test_history_artwork.py --no-cov -p no:cacheprovider --basetemp frontend/build/history-recovery-tests
.\.venv\Scripts\python.exe scripts/audit_repository.py
git diff --check
git diff --cached --check
git rev-parse v1.0.0
git rev-parse 'v1.0.0^{}'
```

Also: `node --check` on authoring/review MJS files, local Sharp contact sheets,
scoped staged-patch secret-pattern count audit, and exact-path focused staging.
The pinned FFmpeg was queried for supported muxers and used for an independent
full decode (`-c:v rawvideo -threads 1 -f null - -nostats`). Its default null-output
encoder was unavailable; explicitly selecting its existing rawvideo encoder
completed all 5,040 frames. Node compared the two local MP4 AVC configurations.
No dependency installation, new tool, model call, database, or build of the
unmodified Flutter app is required for this isolated film increment.

## Manual owner review

1. Open `http://127.0.0.1:7383/?review=damage-recovery-r1`.
2. Choose **Watch the new part (1:45)**, or watch from the beginning.
3. Does the saved-file example make "replaced" understandable?
4. Is an overloaded email system clearly different from a damaged file?
5. Does the network pause visibly stop communication? Is the repair sequence
   understandable without suggesting all files returned?
6. Try pause, timeline seek, replay, still scenes, and the illustrated transcript.

Stop after this chapter for review. Final copy polish, cost/bigger-picture/closing
chapters, full-film compression, product integration, physical mobile-device
playback, screen-reader verification, and final human acceptance remain pending.
The movie remains silent. No blanket accessibility or release-completion claim.

## Workspace preservation

The existing edits in `docs/KNOWN_LIMITATIONS.md` and `docs/MANUAL_ACCEPTANCE.md`,
six missing screenshot fixtures, and unrelated untracked projects/output were
present before this task and are not part of this commit. Scoped limitations
and manual instructions are recorded here without overwriting those edits.
V1 and prior outputs are immutable; no tag, push, or release change is authorized.

All rendering, assembly, decoding, diagnostic and automated browser-test
processes finished; each fresh browser was closed in `finally`. The review
server is intentionally left listening only on `127.0.0.1:7383` (PID 7260)
for owner review. Ctrl+C in its terminal stops it; earlier preview servers are
untouched. No PostgreSQL, Mailpit, FastAPI, Docker or provider service was started.
The Codex panel-open request was queued; the explicit URL above is the fallback.
Staged-patch secret match counts are zero. No generated video enters Git.

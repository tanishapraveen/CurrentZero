# ILOVEYOU connected chapter review

Date: 2026-10-09. Status: automated review checks PASS; owner review pending.

## Approval and boundary

The owner approved the R2 visual direction, deferred final wording polish, and
approved moving into the connected message → attachment → spreading section.
The new review runs **105 seconds**: the unchanged 24-second opening followed
by 81 seconds of explanation. It is **not the full four-minute episode**.
Damage, institutional response, recovery, final conclusions, final copy,
product integration and physical-device accessibility remain unfinished.

The original R2 Flutter preview, its packaged assets, manifests and measured
results are preserved. This continuation has a separate composition and a
local native-video review at port 7382. It does not replace the product router,
change a detector, contact an AI provider, add progress persistence or edit
another incident. The Jitter handoff stays unchanged.

## Connected visual story

| Time | Visible action | Evidence / teaching boundary |
| --- | --- | --- |
| 0–24 s | Existing opening montage returns to its original computer | Existing R2 composition, no changes |
| 24–31 s | Message opens within that same monitor | H03; familiar-account possibility, no invented sender |
| 31–40 s | Paper-file attachment is identified inside the message | H04; attachment defined before it is used |
| 40–49 s | The same gold file lifts out into an explanation | H04; program means instructions; no working code |
| 49–61 s | File enters a cutaway view using the original monitor artwork | H05; activation follows the explicit run state, not receipt |
| 61–73 s | Saved contact book opens next to that computer | H06; saved email addresses, three illustrative unnamed entries |
| 73–88 s | Copies travel from the saved list to receiving inboxes | H06; Outlook is defined as an email app; no measured counts/routes |
| 88–99 s | Camera follows a connection into one receiving inbox | H05/H06; arriving attachment remains not run |
| 99–105 s | Return to the original computer to lead into the next chapter | H07/H08; damage/recovery chapter not yet built |

The new chapter's claim bindings are separate from `pilot_use` in the historical
24-second source ledger. Supported H03/H04/H07/H08 may now appear in this
owner-authorized continuation; they are **not** relabeled as original-spike
claims. No held claim is admitted. Exact attachment lettering is inert.

Primary-source refresh: [GAO testimony, May 10, 2000](https://www.gao.gov/assets/t-aimd-00-171.pdf),
printed pages 1–2, supports the known-account framing, documented filename,
run requirement and Outlook/address-book copying mechanism. Existing H06/H08
bindings also cite the [May 18 testimony](https://www.gao.gov/assets/t-aimd-00-181.pdf).
No real message body, person, address, quotation, infection count or geographic
sequence is invented. The pictorial book and paths are explanatory metaphors,
not a reconstruction of a particular victim's interface or actions.

## Architecture and files

- `src/continuation.ts`: pure absolute timeline, shared chapter text, evidence
  IDs, continuous file pose, contact and delivery states, caption timestamps.
- `src/MechanismSequence.tsx`: connected continuation using the approved monitor
  artwork, one persistent attachment, address-book movement and receiving inboxes.
- `src/Root.tsx`: separate `HistoryConnected30` composition; existing 30/60 fps
  spike compositions stay intact.
- `scripts/render.mjs`: explicit `--connected` and revision folder; no overwrite
  of earlier movies; one renderer worker.
- `scripts/package-connected.mjs`: isolated export metadata/hash/size checks,
  fourteen stills, shared transcript and WebVTT; no Flutter package mutation.
- `review/`: user-initiated native video, native seek/pause, replay/new-section
  buttons, transcript, reduced-motion stills and visible keyboard focus.
- `scripts/serve-preview.mjs`: separate fixed review root/port, only loopback,
  range responses, path containment, no mutation routes, restrictive CSP.
- `scripts/verify-connected.mjs` and `tests/continuation.test.ts`: focused
  timeline/grounding/continuity and actual browser/media checks.

The review page loads only local assets. Source links make no requests until a
viewer chooses them. No credentials, environment files, raw submissions, private
research material or account services are required. Still mode follows the
OS reduced-motion preference and never auto-plays on returning to video.

## Reproduction commands

Use the existing Node 26.8.1 / npm 11.19.0 installation and installed Chrome.
From `tools/history_lab_motion`:

```powershell
npm run format
npm run check
npm test
node scripts/render.mjs stills --connected --revision=connected-r1
node scripts/render.mjs boundaries --connected --revision=connected-r1
node scripts/render.mjs mp4 --connected --revision=connected-r1
node scripts/package-connected.mjs C:\Users\Rinay\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\node_modules\sharp --master
node scripts/serve-preview.mjs --connected
node scripts/verify-connected.mjs
```

Review outputs are ignored under `out/connected-r1`; no generated movie is
mistaken for a finished application release. Stop the review server with Ctrl+C.
Do not delete or terminate unrelated preview servers.

## Verification record

No full-app, Android, screen-reader or human-review pass is implied by this
isolated review.

- TypeScript strict type check, Prettier and JavaScript syntax checks: PASS.
- Node motion/caption/output-isolation tests: **16 passed**, zero skipped/failed.
- Existing Python history-media/package/artwork regressions: **63 passed** in
  5.50 seconds. One pre-existing Starlette/httpx deprecation warning.
- Repository privacy/secret/artifact audit: all checks PASS. Staged-patch secret
  counts zero. No provider calls or credential files used.
- Fourteen full-resolution stills and thirty transition samples reviewed.
  The six opening stills are **6/6 byte-identical** to the prior R2 PNGs.
- Full render: **105 seconds**, **1920×1080**, **30 fps**, silent H.264;
  **21,040,612 bytes**, **469.434 seconds** elapsed with one render worker.
  This is a rendering measurement, not playback latency or a controlled benchmark.
- Actual Chrome playback: PASS across nine grouped checks. One complete
  real-time playback reached 105 seconds; **3,130 measured video frames,
  zero dropped frames** after the initial half-second. This is one local run,
  not a broad device/performance guarantee. No console errors or external
  requests were recorded.
- Fourteen native WebVTT cues parsed, including fractional opening boundaries.
  New-section start, pause, seek, replay, chapter-preserving still mode and
  return-to-video-without-autoplay passed. OS reduced-motion preference,
  390px width, 200% text, transcript and visible keyboard traversal passed.
- Local server: byte ranges PASS; POST rejected (405); path escape rejected
  (403); invalid ranges rejected (416). All exported media/still hashes match.
- No Flutter/backend/ML runtime, source artwork, claim ledger or original R2
  packaged-media changes. V1 tag object remains
  `ac3b4a69d4961a1ce453d8745c24280f6a65972f`, resolving to
  `cf2c5ea716eac4341a9c382b0a95c600369c5d3c`.

Test-harness corrections: the bundled Remotion Chrome adapter takes an object
for navigation and wraps CDP screenshot data in `value`; initial verification
attempts stopped at those adapter mismatches, which were corrected. A missing
favicon request was corrected by using a local existing still. Two initial
contact-sheet commands used the wrong Windows ESM/library entry form; the
installed package entry point succeeded without downloads. These are tooling
failures, not claimed passing app checks. No test expectation was weakened.

The optional `encode-playback.mjs --revision=connected-r1` CRF24 optimization
hit its inherited 180-second spike timeout on this longer movie. The incomplete
copy is retained only as `out/connected-r1/history-spike-playback.incomplete.mp4`
and is never packaged. The complete CRF19 master is 21,040,612 bytes (about
20.07 MiB), below the separate 28 MiB connected-review budget. `--master` uses
that validated full-quality movie with the same duration, dimensions, audio
absence and integrity checks; no media validation is bypassed. Full-film
delivery optimization remains pending, not a claimed performance pass.

Additional commands/checks: `node --check` for all local authoring/review MJS
files; repository-root `.venv/Scripts/python.exe -m pytest` for
`test_history_motion_spike.py`, `test_history_pilot_package.py` and
`test_history_artwork.py` with `--no-cov -p no:cacheprovider --basetemp
frontend/build/history-connected-tests`; `scripts/audit_repository.py`;
`git diff --check`; scoped staging and the repository audit's secret-pattern
checks against the staged patch. No backend/ML coverage gate is claimed.

Render, encode and automated browser-test processes are finished; the browser
harness closes its own fresh Chrome profile in `finally`. The loopback-only
review server is left running at `http://127.0.0.1:7382/` for the owner. Earlier
preview servers and unrelated user work are preserved. Nothing was deleted:
the failed optimization was renamed to its explicit incomplete filename.

Known limitations remain: final wording, remaining episode, product integration,
full-film compression strategy, physical Android/iOS playback, screen-reader
review and human acceptance are pending. The native-browser review is not
presented as a Flutter mobile implementation. No blanket accessibility pass.

## Manual owner review

1. Play from the beginning: does the original montage flow into the same inbox?
2. Watch the new section from 0:24: is attachment → instructions → saved list →
   outgoing copies understandable without clicking to advance?
3. Check the file's movement through the transition, not just its final pose.
4. Does the receiving-inbox close-up make arrival versus running clear?
5. Try Pause, timeline seek, Replay, still scenes and the transcript.
6. Note wording for the final copy pass; report any misleading mechanism now.

This checkpoint stops for review before the damage/recovery section.

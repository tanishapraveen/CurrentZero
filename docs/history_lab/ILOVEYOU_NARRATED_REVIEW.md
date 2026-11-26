# ILOVEYOU — owner-selected Max narration

Prepared October 10, 2026. Scope: the existing, owner-approved ILOVEYOU film only.
No second incident or other product feature is included. Competition History Lab
scope remains **two incidents total**.

## Status and review boundary

Local narrated review, not a public release. Final owner listening, physical
Android playback, and distribution-rights confirmation are separate open gates.
The owner selected the full Max recording in place of the earlier proposed
short-sample comparison. Do not infer final narrated acceptance from that voice
selection, from speech recognition, or from automated decoding.

## Narrator, rights and source

- Voice: **Max — Elearning and Documentary**, selected by the owner.
- Generation model: **Eleven v4**, reported by the owner and named in the export.
- Source: `ElevenLabs_2026-10-10T22_35_30_Max - Elearning and Documentary_pvc_sp100_s50_sb75_v4.mp3`.
- Source SHA-256: `9b856111595090882fb54611789248e198ccb68cb91370e802a47ee9015dbf18`.
- Source duration: **160.365714 seconds**; 44.1 kHz mono MP3, approximately 128 kbps.
- Source filename contains `sp100_s50_sb75`; those tokens are provenance, not
  independently verified generation settings. Exact library voice ID, seed,
  active v4 settings, generation-plan status and any Beta designation are unknown.
- No agent-generated clips, regeneration, voice cloning, external upload,
  provider API request, music, or sound effects. The owner supplied the audio.
- The downloaded original is untouched. Local working copies and media are
  ignored by Git pending rights confirmation; no new narration is shipped in
  the normal application route.

Current [ElevenLabs publication guidance](https://help.elevenlabs.io/hc/en-us/articles/13313564601361-Can-I-publish-the-content-I-generate-on-the-platform)
was checked October 10, 2026: Free-generated content is non-commercial and needs
specified attribution when published; paid-generation rights and Beta exclusions
depend on the applicable terms. The owner's plan at generation is not yet
confirmed, so competition/workshop/public distribution is **not cleared by this
engineering review**. A later subscription is not assumed to retroactively
license this recording. This is a rights checkpoint, not legal advice.

## Wording, alignment and retiming

The separate owner-locked narration has 48 lines across 19 scenes. Caption text
comes exclusively from `narration-script.json`; recognition cannot rewrite it.
All 43 approved on-screen beats remain unchanged, including “Once it was opened,
the worm began to act.” The historic 252-second silent film remains preserved.

Windows' installed offline en-US recognizer matched all 48 known phrases in
order. Word ranges were obtained from its audio-range API (not zero-valued word
position properties). Recognition supplies timing assistance only; it does not
prove pronunciation, expressiveness, or exact listening quality. Human listening
has **not** been performed by the agent.

Quiet, low-amplitude boundaries split the recording; extra silence provides
reading and dramatic pauses. The speaking rate is unchanged. One strictly
monotone clock retimes the entire existing composition together, preventing a
foreground layer from being stranded over a new scene. The result is **251
seconds (4:11)** at 30 fps; timings are not guesses from script word counts.

Major text entrances start 120 ms before measured phrase/keyword onsets to allow
their fade-in. Key speech timings:

| Sequence | Narration/timing treatment |
| --- | --- |
| Attachment | “The attachment was.” at 29.185–30.665 s; reveal tied to this phrase. |
| World | Spread narration at 80.720–89.430 s, followed by breathing space before the question. |
| HHS | Institution begins at 173.550 s; “about three million” reveal at 176.650 s, immediately ahead of the measured words. HHS-only scope retained. |
| NASA | Damage 186.510–189.930 s; restoration 190.150–191.410 s; unavailable files 191.550–192.630 s. No permanent-loss claim. |
| Trust | “Trust.” at 214.485–215.225 s; visual reveal at 214.365 s. |
| Modern bridge | Narration/visuals share the 221–239 s chapter. |
| Ending | Closing phrases at 239.700, 241.370, 243.760, 246.580, and 248.250 s; final speech ends 249.220 s before black. |

The transcript explicitly distinguishes receiving an email from opening and
allowing its attachment to run. Historical sources/claim ledger are unchanged;
map positions, email counts and file tiles remain illustrative.

## Audio, captions and playback

- Two-pass loudness mastering: working narration **−16.03 LUFS**, **−1.00 dBTP**;
  no synthetic SFX or music. Working WAV does not recover quality lost in MP3.
- Final encoded audio in all three movies: **−16.06 LUFS**, **−3.92 dBTP**. The
  master normalizes mono-to-stereo playback; both runtime versions copy its AAC
  packets. The initial reduced mono-AAC encode measured −0.89 dBTP and was
  preserved separately before this repair, not represented as passing.
- 58 WebVTT cues contain every approved narration word, in order, with at most
  two short lines. Phrase/word-derived cue times follow the media clock.
- Normal and reduced-motion movies carry narration inside the MP4. Pause,
  replay, seek and mute therefore cannot desynchronize a separate audio player.
- Reduced motion holds 19 scene stills with the same timed narration/captions,
  then cuts to black. No animation or automatic scene motion is required.
- The full transcript includes all 48 narration lines plus visual descriptions
  and a historical-scope caveat. The native transcript also retains all 43
  approved display beats and their source bindings.
- Playback requires explicit Play. Sound is enabled only after that user action,
  can be muted, and playback pauses when backgrounded. Motion-mode switching
  never starts sound automatically.
- Local, bundled assets only. No runtime ElevenLabs, external API, CDN, account,
  database or detector dependency is added. This does not implement a PWA cache.

## Verification and artifacts

Technical results and final media hashes are recorded in
`ILOVEYOU_NARRATION_CLOSURE.json`; detailed generated evidence is under
`tools/history_lab_motion/out/narration-r1/` (not tracked).

- Authoring: **47/47** tests; TypeScript and Prettier checks pass.
- History regressions: **63/63**; one existing Starlette/httpx deprecation warning.
- Focused Flutter: **16/16**; analysis and formatting pass. Widget tests use
  an explicit fake decoder; browser checks separately decode the actual movies.
- Audio: all **144** phrase/export comparisons pass at **0 ms** measured offset
  (16 kHz sampling), minimum normalized waveform correlation **0.99980167**.
  The same encoded AAC narration is reused in all three final files.
- Render: 1920×1080, 30 fps, 251.008 s container duration. Forty-seven new
  still/keyframes were rendered; chapter contact sheet and reveal images inspected.
  The prior 38-window visual audit remains historical evidence, not a newly
  performed narrated 1,177-frame audit.
- Flutter release Web build succeeds with bundled/local resources. Existing
  Cupertino font-family warning remains; the reviewed controls use Material icons.
- Initial Flutter fake-time/disposal failures were corrected in the tests; the
  actual bounded disposal behavior was not weakened.
- Bundled FFmpeg lacks the `fps` and `fade` filters. Reduced-motion authoring
  uses output frame-rate duplication and a final still-to-black cut instead.
- The first full native-browser attempt ended when its test browser closed
  unexpectedly, with six control/caption checks passed and zero recorded console
  errors. That failure is preserved in `browser-results-initial.json`. Concurrent
  builds and low free memory were observed, but the exact close cause is not proven.
- Isolated native repeat: **PASS**, complete 251.251 s real-time playback,
  7,530 decoded video frames, zero drops/buffering/decoder errors, zero console
  errors or external requests. Three cache-disabled metadata starts: 1.848,
  0.202 and 0.064 s. Captions, keyboard focus, sound/mute, replay, seek,
  390px/200% text, OS reduced motion, and range-serving checks pass.
- Flutter browser-test assumptions were corrected: the actual Web plugin mutes
  via `HTMLVideoElement.muted` while keeping `volume=1`, and semantics hit targets
  must settle on the next frame before clicking. Earlier failures are retained
  separately; they were not silently counted as passes.
- Final Flutter browser: **PASS** with real bundled media, explicit Play/Pause,
  sound/mute, captions, real HHS chapter-button seek, Replay, reduced-motion
  decoding through its ending, all 48 transcript lines and 19 descriptions.
  Fresh Play starts: 2.062, 1.050 and 1.025 s. Zero console errors/external
  requests. Desktop and narrow screenshots inspected. Full-duration uninterrupted
  playback was measured in the native browser, not separately asserted for Flutter.

### Changes and process state

- New authoring: locked narration/timing data, retiming/caption modules, narrated
  compositions, offline alignment, audio preparation/export, package builder,
  and native/Flutter/audio verification helpers.
- New local review: native narrated controls/transcript/metadata, isolated Flutter
  player and manifest parser, and focused narration/widget tests.
- Small existing-file changes: optional time input on the original composition,
  composition registration, preview-server modes, JSON imports, ignored local
  media and Flutter asset-directory declaration. No detector/API/account changes.
- Documentation: this report, companion narration closure, assumptions, decisions,
  and testing notes. Prior closure records/renders remain historical checkpoints.
- Render, encoder, build, waveform and browser test processes completed. Only
  loopback review servers started for this pass remain: 7388 (native film) and
  7389 (Flutter). Earlier owner preview servers and user browser tabs are untouched.
- Unrelated pre-existing documentation changes, six missing screenshot fixtures,
  and unrelated untracked project directories were preserved and excluded from
  the focused commit. V1 release commit/tag are not changed.

Final media:

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| Master | 51,307,217 | `e18f6396e0fae5f23060debcd0fc653f87df183bf501d88ece96f3eb269cd56c` |
| Web/runtime | 34,329,862 | `7cc4f4e3c3fd89a7512919a9da233de9e3ef1685766c0fe772db81fa8c3a2aa3` |
| Reduced motion | 11,888,582 | `6163c488ec976ea604342bf1378136790d4c88394b98f7941137576c36241e17` |

All are H.264/AAC at 1080p30. Metadata reports full-range `yuvj420p` for
master/runtime and `yuv420p` for reduced motion. Actual device playback, not the
requested encoder flag, decides compatibility; physical Android remains open.

The React component checklist and full-flow verification skills were used to
check render purity, bounded player lifecycle, and real browser-to-media decoding.
They do not replace owner listening or physical-device acceptance.

### Review routes

- Normal, sound after Play: `http://127.0.0.1:7388/`
- Muted: `http://127.0.0.1:7388/?sound=off`
- Captions: `http://127.0.0.1:7388/?captions=on`
- Reduced motion: `http://127.0.0.1:7388/?motion=reduce&captions=on`
- Transcript: `http://127.0.0.1:7388/transcript.html`
- Production metadata: `http://127.0.0.1:7388/production.html`
- Contact sheet: `http://127.0.0.1:7388/contact-sheet.png`
- Isolated Flutter/bundled-media harness: `http://127.0.0.1:7389/`

Loopback preview servers are intentionally left available for owner review.
They are not deployment endpoints. Previous film servers/exports are preserved.

### Reproduction commands

From `tools/history_lab_motion`, using the installed Node executable on PATH:

```powershell
powershell.exe -NoProfile -File scripts/align-narration.ps1 -WavePath out/narration-r1/audio/source/alignment.wav -OutputPath out/narration-r1/alignment-candidates.json
node --experimental-strip-types scripts/prepare-narration.mjs
node --experimental-strip-types scripts/render-narrated.mjs stills
node --experimental-strip-types scripts/render-narrated.mjs master
node --experimental-strip-types scripts/encode-narrated.mjs reduced C:/Users/Rinay/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp
node --experimental-strip-types scripts/encode-narrated.mjs runtime
node --experimental-strip-types scripts/package-narrated.mjs C:/Users/Rinay/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp --bundle-flutter
npm run format
npm run check
npm test
node scripts/serve-preview.mjs --narrated
node scripts/verify-narrated.mjs
node scripts/serve-preview.mjs --flutter-narrated
node scripts/verify-narrated-flutter.mjs
```

Source setup requires copying the owner-supplied MP3 to
`out/narration-r1/audio/source/max-owner-selected.mp3` and decoding a 16 kHz mono
PCM `alignment.wav` with the bundled FFmpeg before alignment. Check the
preparation scripts' source paths before re-running; export
commands refuse to overwrite existing MP4s. Keep the supplied source and prior
renders. The PowerShell alignment requires the installed Windows en-US desktop
recognizer; no downloadable speech model is required.

From `frontend`:

```powershell
flutter test --no-pub test/history_motion_preview_test.dart test/history_cinematic_preview_test.dart test/history_narrated_preview_test.dart
flutter analyze --no-pub lib/history_narrated_preview.dart lib/features/history_lab/data/narrated_manifest.dart test/history_narrated_preview_test.dart
dart format --output=none --set-exit-if-changed lib/history_narrated_preview.dart lib/features/history_lab/data/narrated_manifest.dart test/history_narrated_preview_test.dart
flutter build web --release --no-pub --no-web-resources-cdn -t lib/history_narrated_preview.dart -o build/history-narrated-web
```

From repository root:

```powershell
.venv/Scripts/python.exe tools/history_lab_motion/scripts/verify-narrated-audio.py
.venv/Scripts/python.exe -m ruff check tools/history_lab_motion/scripts/verify-narrated-audio.py
.venv/Scripts/python.exe -m ruff format --check tools/history_lab_motion/scripts/verify-narrated-audio.py
.venv/Scripts/python.exe -m pytest backend/tests/test_history_motion_spike.py backend/tests/test_history_pilot_package.py backend/tests/test_history_artwork.py --no-cov -p no:cacheprovider --basetemp frontend/build/history-narration-tests
git diff --check
```

## Owner review and limitations

Watch the entire film with sound. Check pronunciation and delivery, the
attachment line, world pause, HHS reveal, NASA restoration, “Trust.” and the
ending. Turn captions on, mute/replay, seek to a chapter, and try reduced motion.
The voice was not regenerated; any actual narration mistake should be reported
for a focused correction, not silently rewritten in captions.

Physical Android and human screen-reader checks remain open. No connected
Android device was detected. Exact library voice ID/settings and generation-plan
rights still need confirmation. A decoded audio track is not proof of audible
speaker output, pronunciation quality, or human A/V acceptance.

The preceding results describe the original review checkpoint. On 2026-10-10
the owner approved the narrated review and explicitly authorized platform
integration, then confirmed Free-plan generation. The updated status, attribution,
integration checks and remaining rights/device gates are in
`ILOVEYOU_PLATFORM_INTEGRATION.md`. Do not start incident two automatically.

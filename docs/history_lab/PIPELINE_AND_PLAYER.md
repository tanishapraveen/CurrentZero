# History Lab export pipeline and Flutter player

> **2026-10-09 update:** A separately authorized Remotion cinematic spike and
> bounded Flutter proof now exist. See [the spike report](REMOTION_SPIKE_REPORT.md).
> The source/Jitter assessment below is the historical design checkpoint; its
> "no export" statements concern that checkpoint, not the new Remotion media.
> Jitter remains preferred if accessible later; its handoff is unchanged. This
> does not approve a full documentary or complete product player.

Date: 2026-10-09. **Design and source-package validation, not real-media validation.**
Jitter could not be operated from this environment. No Lottie, WebM or MP4 export
exists for the pilot, so no Flutter playback or device performance pass is claimed.
No player dependency or production entrypoint was changed.

## Recommendation and current findings

Author in Jitter. Export the same 24-second motion plate as Lottie and opaque
MP4, then compare both in Flutter, not only Jitter's preview. Prefer Lottie when
it preserves the intended vector motion and fits measured runtime budgets;
choose video per scene when the real export loses fidelity or is too expensive
to render. Keep MP4 as the initial cross-platform video candidate; consider
WebM for Web only when measured size/quality justifies an additional file.
This is a testable recommendation, not a completed codec qualification.

| Path | Verified documentation finding | Actual pilot result |
| --- | --- | --- |
| Jitter to Lottie | Export exists; unsupported effects, blend modes, negative scaling and easing can differ. Target-player testing is required. | Not exported or played. |
| Jitter to MP4 | Official help recommends MP4 as a reliable export baseline. | Not exported; codec and seek behavior unverified. |
| Jitter to WebM | Export exists; capability is plan-dependent. Transparent WebM has browser limitations. | Not exported; no alpha is needed for this pilot. |
| Flutter Lottie | Pure-Dart player supports Web/Android; custom playback control and caching are documented. | Candidate package only, not installed or integrated. |
| Flutter video | Asset playback and play/pause are documented; browser/OS codec support varies. | Candidate package only, not installed or integrated. |

Sources checked 2026-10-09:

- [Jitter export errors and Lottie limitations](https://help.jitter.video/en/articles/15252376-my-export-is-showing-an-error).
- [Jitter transparent video guidance](https://help.jitter.video/en/articles/5405604-export-transparent-videos).
- [Jitter export troubleshooting](https://help.jitter.video/en/articles/15252373-my-export-is-stuck-slow-or-won-t-complete).
- [Jitter SVG and design workflow](https://help.jitter.video/en/articles/12089209-what-is-jitter).
- [Official Figma import workflow](https://help.jitter.video/en/articles/6498727-create-a-new-file).
- [Flutter video recipe](https://docs.flutter.dev/cookbook/plugins/play-video),
  [`video_player`](https://pub.dev/packages/video_player) and
  [`video_player_web`](https://pub.dev/packages/video_player_web).
- [`lottie`](https://pub.dev/packages/lottie) and its
  [MIT license](https://pub.dev/packages/lottie/license).

Package versions observed: `lottie` 3.6.1 and `video_player` 2.14.1. These are
research observations, **not dependency pins**. Review the actual compatible
version, transitive dependencies, notices and vulnerability findings before
adding anything. Rive and alternative stacks are not part of this pilot.

## Minimal player design

Keep a distinct History Lab module; do not reuse lesson questions, game engines
or knowledge scores. A future `HistoryDocumentaryPage` composes:

1. A typed local episode/chapter manifest with version, duration, shot boundaries,
   approved asset references, caption cues, transcript, descriptions and sources.
2. A small `HistoryPlaybackController` with idle, loading, ready, playing, paused,
   ended and failed states. User action starts playback. Pause when the app is
   backgrounded or another page opens; dispose decoders and timers on exit.
3. One chosen local media adapter: Lottie controller time or video position is
   the authoritative clock. Captions follow that position, including after seek,
   replay, backgrounding and reduced-motion toggles. Never derive media time from
   independent wall-clock timers or silently auto-advance after a decode failure.
4. Native text/caption and semantic controls. Keep Play/Pause, timeline, Replay,
   transcript and reduced-motion reachable. Controls may hide only during pointer
   inactivity, never while focused, hovered, paused, errored or being read through
   accessibility navigation. Touch targets at least 48 logical pixels.
5. Explicit local error handling: show the poster, a clear failure message,
   Retry and the full transcript. No unbounded loading or automatic network fetch.

Use asset constructors only. Preload the current chapter and at most the next
poster; don't allocate all episode decoders at once. Keep native captions below
the picture on narrow/large-text layouts, rather than reducing type to fit video.
An optional detail panel pauses only if the learner chooses to open it.

**Pilot progress:** session position only. Do not award XP or equate watch time
with mastery. Resume/completion persistence is a later narrowly scoped decision;
no new progress event, account behavior or database migration is authorized by
this source-only checkpoint. Watching an episode must never silently attach
anonymous activity to an account.

## Accessibility and reduced motion

- The manifest contains historical captions and equivalent scene descriptions.
  Critical facts are not limited to pixels, color, speed, music or motion.
- Normal playback starts only on Play. No sound is required. No autoplay on entry.
- Respect the platform reduce-motion setting. Substitute the six final keyframes
  and native text, with immediate transitions or <=150 ms fades, not slower zooms.
  Static captions can progress on the same timeline after Play; Pause remains
  available, and the full transcript can be read at the learner's own pace.
- When switching modes, retain position/paused state. Seeking updates the frame,
  caption and accessible description together. Do not mark skipped chapters as
  watched, and do not auto-score transcript reading.
- Keyboard: Tab traversal with visible focus; Enter/Space on focused controls;
  arrow keys on the focused timeline for bounded seeking. No global Space trap
  in text fields or transcript selection. Escape closes optional panels and
  returns focus to their opener.
- Test 320px width, 200% text and 200% browser zoom separately. Controls and full
  text must remain reachable without horizontal scrolling or clipped focus.
- Verify NVDA/Chrome and TalkBack/Android manually. Continuous live-region speech
  on every media frame is forbidden; offer user-controlled transcript reading.

The supplied static HTML review already exposes captions/descriptions, native
buttons and a no-script transcript. It is not the Flutter implementation or an
assistive-technology acceptance pass.

## Asset layout and admission

Current source package:

```text
shared/content/history_lab/iloveyou_2000/
  claims.json
  pilot.json
  review.html
  source/svg/             seven independently importable vector assets
  source/storyboard/      six composition keyframes
docs/history_lab/
  JITTER_HANDOFF.md
  RESEARCH_AND_STORYBOARD.md
  PIPELINE_AND_PLAYER.md
  PILOT_REPORT.md
```

Proposed after real exports, not yet populated:

```text
shared/content/history_lab/iloveyou_2000/handoff/
  export-provenance.json  Jitter project/revision, author, format, settings, rights
frontend/assets/history_lab/iloveyou_2000/pilot/v1/
  lottie/
  video/
  stills/
  poster/
  captions.json
  transcript.json
```

Keep authoring files out of the mobile/web bundle. Never embed Jitter project
credentials, signed URLs or private account metadata in provenance. The current
audit intentionally rejects a claimed export: a separately reviewed admission
step must validate real files, hashes, durations, bounds and allowed resources.
For Lottie, reject expressions/external resources, bound layers/paths/images and
dimension/frame count, and admit only locally packaged references. For video,
inspect codec/profile, dimensions, frame rate, duration, audio tracks and byte
size before decoding. Validate path containment/symlinks in either case.

Web assets served once are not automatically guaranteed to survive an offline
reload. Prove packaging/cache availability explicitly on the final Web delivery
method; do not infer offline support from a temporary browser cache. On Android,
test a fresh install in airplane mode. No runtime Jitter/CDN connection is needed.

## Performance protocol and acceptance gates

All numbers below are **proposed engineering targets**, not measured results.
Keep a 720p/30 fps candidate for the baseline comparison and a 1080p candidate
where available. No quality claim may be obtained by quietly lowering resolution.

| Measure | Protocol | Proposed target |
| --- | --- | --- |
| File size | Exact bytes, each exported plate, poster and still | Lottie <=1.5 MiB, MP4 <=8 MiB, WebM only if worthwhile; combined chosen 24s runtime package <=10 MiB |
| Startup | 10 cold page/app starts and 20 warm replays; Play to first visible frame, report median/p95/device | p95 <=1.5 s cold locally available asset, <=0.5 s warm |
| Smoothness | 5 complete runs per platform/format; frame-time trace plus visual boundary inspection | No visible stalls; <=1% missed 30 fps deadlines as a proposed threshold |
| Memory | Baseline, peak, after disposal and after 20 replay cycles | Target <=80 MiB incremental peak and <=10 MiB retained growth after settling |
| Seeking | Start, each shot boundary ±1 frame, midpoint and end; replay/pause races | Correct caption/frame; target <=100 ms text/media difference |
| Offline | Web reload after explicit packaged-cache test; Android fresh install with network off | No remote request; entire core sequence and transcript work |
| Fidelity | Compare Jitter reference export to Flutter keyframes and slow boundary playback | No skipped effect, wrong easing, clipping, missing layer or text drift |

Use Chrome performance tools and Flutter profile tracing, Android profile mode
on a named physical device/API level, not widget-test duration or emulator FPS.
If video dropped-frame counters are inaccessible, report that limitation and
provide frame traces/visual review; do not write zero dropped frames. Measure
total process/native decoder memory where possible, not only Dart heap.

Record OS, device, viewport, browser, asset hashes, app commit, warmed cache
policy and codec. Test format failures and unavailable decoder behavior. Run
dependency/security audits, full Flutter tests/format/analysis, actual browser
and Android playback, and the owner's movie-quality checklist before passing.

Current status: no animation-export bytes, no latency/FPS/memory measurements,
no actual playback. `adb devices` listed no connected device. No emulator was
installed and no Android release/build success is claimed for this handoff.

## Licensing and authoring account

Computer/interface vectors are original project art. Artwork revision 2 uses
[Natural Earth public-domain land geometry](https://www.naturalearthdata.com/about/terms-of-use/)
for the world map, with exact revision/bytes/checksum retained in
`source/reference/provenance.json`. The d3-geo projection formula's copyright
and permission notice are retained in `source/reference/D3-GEO-LICENSE.txt`.
There are no third-party fonts, screenshots or stock photos. System Arial is
requested for decorative SVG UI labels, not bundled; final Jitter font handling
still needs review. Important captions remain outside the media. Jitter's
[ownership guidance](https://help.jitter.video/en/articles/16599058-templates-ownership-and-licensing)
says user content remains the user's, and distinguishes its own templates from
third-party templates with separate terms. No template is used here. The terms
page did not yield readable text in this tool; this is not a complete legal
review or a guarantee covering every asset/codec/distribution circumstance.

Jitter's [free-plan guidance](https://help.jitter.video/en/articles/16761802-trial-jitter-for-free)
lists 720p/30 fps and video/Lottie export. Advanced exports vary by plan; its
[education program](https://help.jitter.video/en/articles/6545337-apply-for-jitter-for-education)
may provide higher quality and no watermark after provider approval. Do not
assume the owner has that status, submit identity documents, accept new terms
or buy a plan automatically. Confirm the actual account/export rights manually.

Flutter package notices must be preserved when dependencies are added. Export
ownership does not remove third-party font, codec or source-material obligations.
This checkpoint changes no application dependencies or license declaration.

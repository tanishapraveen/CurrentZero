# ILOVEYOU cinematic pilot Jitter handoff

Status: **SOURCE HANDOFF ONLY — JITTER AUTHORING AND EXPORT NOT YET PERFORMED**.
Date: 2026-10-09. The owner-approved direction is a documentary, not a lesson,
quiz or simulation. Build only this 24-second sequence. The complete incident
and other incidents are not authorized here.

## Files and composition

Source root: `shared/content/history_lab/iloveyou_2000/`.
`pilot.json` is the timing/caption manifest; `claims.json` is the source ledger.
`source/storyboard/shot_01.svg` through `shot_06.svg` are composition targets,
not animation exports. `review.html` is an explicitly static review aid.

Seven separate importable SVGs are in `source/svg/`: `background`, `monitor`,
`inbox`, `envelope`, `network-links`, `world`, and `global-light`. Artwork revision
2 refines the computer and map; the inbox/map derivatives are kept consistent.
The world uses Natural Earth public-domain land data, not invented polygons.
Its source revision, transformation and license are recorded in
`source/reference/provenance.json`. Other source artwork is original. No paid
stock, bundled font, logo, person, malware or captured mailbox is included.
The inbox is period-inspired, not a pixel-copy of Microsoft Outlook. Generic
labels such as Inbox/New message are illustrative, not historical quotations.
Critical historical text remains separate native captions. Verify system-font
substitution on import; preserve text as editable or outline decorative labels
only after font rights and appearance are checked. Do not invent a sender name or personal message.

Use a **1600 x 900, 16:9 artboard**, 30 fps, duration **24.000 s / 720 frames**.
Coordinates below use top-left x/y unless a center is specified. The supplied
keyframes show the destination compositions at this size. Keep captions outside
the exported motion plate, in the Flutter caption band. Do not embed the review
page's explanatory instructions in the film.

Palette: midnight `#07131D`, lit blue `#24404B`, warm paper `#F1E7CE`, highlight
gold `#E8C879`, muted connection teal `#7A9694`. Avoid alarm-red flashing,
overshoot, bounce, cartoon motion and sound. Preserve generous empty space.

### Jitter access and import

The available integration search returned no Jitter connector. Browser control
failed before any editor session could be opened. No account, project, upload,
subscription or export was created. More integrations may exist in the plugin
directory; none was available in this task.

Inside Jitter, create one file in the owner's permitted workspace or Drafts.
Import the **separate** SVG assets, not just one flattened storyboard frame.
Duplicate inbox/envelope components within Jitter. Importing SVG does not prove
that all nested paths become separately editable; verify this on the first
asset. If sublayer edits are needed, place the originals in Figma and use the
official Figma-to-Jitter import, or recreate only the named simple shape layers.
No Figma file or third-party upload has been made in this checkpoint.

Do not use Jitter AI, stock templates or an extra animation stack for this pass.
Avoid new effects until basic transform fidelity is proved. Keep the reconstructed
inbox frame and envelope fold geometry consistent throughout the sequence.

### Shared motion rules

- E1, arrival: cubic-bezier **(0.22, 1, 0.36, 1)**; settle without overshoot.
- E2, camera: cubic-bezier **(0.45, 0, 0.20, 1)**; continuous push/pull.
- E3, opacity: cubic-bezier **(0.25, 0.10, 0.25, 1)**.
- Transform a named scene parent for camera motion; do not animate every child's
  scale independently. Camera anchor is normally `(800,450)`.
- Interpolate one curve over the full move; do not restart easing on each frame.
  Inspect intermediate frames and boundary velocities, not only stills.
- Captions use the master media time. Never run a separate looping text timer.
- Layer order below is back-to-front. Text remains an accessible Flutter overlay.
  No physical-person rig is required or authorized for this opening.

## S1 One message

| Property | Direction |
| --- | --- |
| Time | 0.000–3.500 s; frames 0–104 |
| Canvas | 1600 x 900; all shots use this canvas |
| Assets and order | Background; monitor; inbox; separate arrival envelope |
| Start | Monitor at `(319,34)`, scale `1.05`; inset inbox at monitor-local `(147,97)`, uniform scale `.78`. Highlight row initially unlit. |
| End | Match `shot_01.svg`: same computer, lit message row. |
| Entrance | 0.00–0.30 background/monitor opacity 0→1, E3. Envelope arrives 0.80–1.35, from 18 px above its final position, opacity 0→1, E1. |
| Camera | Very gentle parent scale 1.035→1.000 over 0.30–2.20, anchor center of monitor screen; no rotation. Hold 2.20–3.50. |
| Text | Native caption 0.00–3.50: “May 4, 2000. / ILOVEYOU arrives.” H01; no claim this is the first real inbox. |
| Exit and transition | 3.20–3.50 prepare the inset inbox as the matched object for S2; no fade to black. The housing recedes behind it at S2 start. |
| Purpose | Establish an ordinary-looking message at a human scale before revealing wider spread. |
| Reduced motion | `shot_01.svg` plus the same caption and S1 description, with no zoom. |
| Export | Lottie candidate plus MP4 comparison plate; silent and caption-free. |

## S2 Ten inboxes

| Property | Direction |
| --- | --- |
| Time | 3.500–7.000 s; frames 105–209 |
| Assets and order | Background; network links; ten instances of inbox |
| Start | Continue the inbox already on screen; it becomes instance 03, not a disappearing/replaced object. |
| End | Two rows of five, top-left `(130 + 275*column, 170 + 285*row)`, each scale `.40`, matching `shot_02.svg`. |
| Entrance | Original inbox moves/settles 3.50–4.45. Other inboxes arrive in order 02,04,01,05,08,07,09,06,10; first at 3.95, stagger .16 s, duration .65 s each. Start 24 px toward the original inbox, scale .36→.40, opacity 0→1, E1/E3. |
| Camera | Pull out while the computer housing fades 1→0 over 3.50–4.00. Match the original inbox corners continuously to its grid destination. No instant rectangle cloning. |
| Connections | Separate connectors fade 0→.38 from 4.30–6.20. No arrowheads or numerical transmission labels. |
| Text | 3.50–7.00: “Opening its attachment could start the spread.” H05. This prevents implying that merely receiving email ran the program. |
| Exit and transition | 6.60–7.00 begin the next pull-out, keeping central visual alignment. No pause awaiting a user action. |
| Purpose | Show replication while keeping each message recognizable. Ten is illustrative, not a measured historical count. |
| Reduced motion | `shot_02.svg`, caption and description; instant replacement or a <=150 ms opacity fade. |
| Export | Lottie candidate and MP4 reference. |

## S3 Many messages

| Property | Direction |
| --- | --- |
| Time | 7.000–11.000 s; frames 210–329 |
| Assets and order | Background; faint connection field; 60 envelope instances |
| Start | Inbox details recede as the view pulls out; use the envelope already pictured in each inbox as the visual match. |
| End | 12 columns x 5 rows of envelopes at `(133 + 111*column,195 + 92*row)`, scale `.63`, matching `shot_03.svg`. |
| Entrance | Expand in three overlapping waves, 7.20–8.30, 8.10–9.10, 8.90–10.00. Alternate rows enter from offsets of at most 26 px, not a mechanical left-to-right typewriter. Each entrance lasts .50 s, E1; final opacity varies .50–.92 for depth. |
| Camera | Pull out smoothly over 7.00–9.80, E2. Transition the visible inbox surfaces to their envelope details over .45 s as they shrink. Hold .20 s before global reveal preparation. |
| Text | 7.00–11.00: “It emailed copies to the person's contacts.” H06. Transcript explains contacts as a stored list of people to email. |
| Exit and transition | 10.00–11.00 envelope field dims .92→.20 while the world contour begins to appear behind it. Preserve scale continuity; do not scatter nodes into alleged countries. |
| Purpose | Increase perceived scale without presenting a case counter or a real network topology. |
| Reduced motion | `shot_03.svg`, caption and explicit illustrative-count description. |
| Export | Test Lottie frame cost here; video if layer cost/fidelity misses the gate. |

## S4 International scale

| Property | Direction |
| --- | --- |
| Time | 11.000–15.500 s; frames 330–464 |
| Assets and order | Background; global-light; world silhouette; fading message field |
| Start | World group at `(70,5)`, scale `1.54`, opacity 0; previous message field still visible. |
| End | World at `(70,5)`, scale `1.46`, opacity 1, matching `shot_04.svg`. |
| Entrance | 11.00–12.10 world opacity 0→1, E3; 11.00–13.20 scale 1.54→1.46, E2. Broad ambient light grows 0→1 over 12.00–14.20. |
| Camera | Ease out into a readable global view. No country dots, named locations, origin pin, arcs between cities or geographic order. |
| Text | 11.00–15.50: “The outbreak spread internationally.” H02. |
| Exit and transition | 14.60–15.50 light settles; map contrast begins reducing for S5. Do not black out. |
| Purpose | Reveal the supported international scope, not a quantitative outbreak map. |
| Reduced motion | `shot_04.svg` with the same wording; describe the silhouette rather than geographic transmission. |
| Export | Lottie gradient comparison required. MP4 if gradient/opacity differs; alpha not needed. |

## S5 The question

| Property | Direction |
| --- | --- |
| Time | 15.500–19.500 s; frames 465–584 |
| Assets and order | Background; dimmed geographic world; native question |
| Start and end | Settle at the same world composition; map opacity falls to .43 over 15.50–16.00, E3. Hold until 19.50. |
| Entrance and camera | Native question fades in at 15.50–15.80. Camera completely rests; this is an editorial pause, not a paused media controller. |
| Text | “How did a message turn into all this?” Editorial question, never presented as a historical quote. |
| Exit and transition | Native question leaves at 19.50; keep enough time to read. No center dot or line is drawn over the geography. Use only the scene-parent anchor for the camera focus. |
| Purpose | Let the scale register, then motivate the mechanism explanation without asking the learner for an answer. |
| Reduced motion | `shot_05.svg` plus question and description. Same information; no slowed camera. |
| Export | Lottie or MP4; no baked-in question text. |

## S6 Back inside

| Property | Direction |
| --- | --- |
| Time | 19.500–24.000 s; frames 585–719 |
| Assets and order | Background; world; network/envelopes; original monitor; original inbox |
| Start | Same resting world frame, then reverse the visual scale relationships; do not reverse the historical story. |
| Camera | 19.50–20.65 world to envelope field; 20.65–21.70 field to original monitor; 21.70–23.25 monitor into inbox. Treat these as one continuous E2 move, matching scales at the two handoff boundaries. |
| Entrance/exit | Overlap each adjacent group .35 s with complementary opacity. No spin, negative scale, abrupt cut or country-specific dive. The final inbox is at `(290,104)`, scale `1.70`. |
| End | Match `shot_06.svg`. Hold 23.25–24.00 on the highlighted message. Do not open or execute anything in this spike. |
| Text | 19.50–24.00: “Look inside the message.” Editorial transition into a later mechanism chapter. |
| Purpose | Bring a large event back to an understandable object and set up the next chapter. |
| Reduced motion | `shot_06.svg` with description explaining the return to the reconstructed inbox. |
| Export | Lottie and MP4 comparison; video is acceptable if camera compositing differs. |

## Export and return package

1. Save the editable Jitter project and record its revision/export date and author.
   Share only with the project owner; do not publish or upload user content.
2. Export the complete 24-second master as Lottie JSON and silent **opaque** MP4.
   Use 1280 x 720 / 30 fps as the initial shared baseline; additionally export
   1920 x 1080 / 30 fps if the account permits. Do not purchase an upgrade here.
3. Export WebM only if available and useful. Record the actual codec/profile;
   an extension alone is not a codec guarantee. No transparency is needed for
   this dark, self-contained plate. No MOV/ProRes master is bundled into the app.
4. Export six stills at 2.2, 6.5, 9.8, 14.2, 17.0 and 23.5 seconds. These must
   match the final authored movie; current SVG boards are not substitutes for
   proof of the final composition. Keep historical text separate.
5. Record all Lottie warnings, visible mismatches and export sizes. Return the
   actual files, provenance, hashes of those public synthetic assets, and the
   exact source revision. Do not call a renamed hand-written file a Jitter export.
6. Integrate only after offline asset safety checks and Flutter Web/Android
   comparison, accessibility and performance gates in `PIPELINE_AND_PLAYER.md`.

Proposed destinations after real export:
`frontend/assets/history_lab/iloveyou_2000/pilot/v1/{lottie,video,stills,poster}/`.
These runtime folders are not populated or declared in pubspec yet.

## Artwork revision 2 import notes

- These are revised source illustrations awaiting owner review, not finished
  motion assets. The existing 24-second timing and historical captions are unchanged.
- `monitor.svg` is now 900 x 740 with named housing/support/desktop/keyboard/
  mouse groups; the screen stays a separate inbox layer. Preserve these layers.
- `world.svg` is 1000 x 600. The `map-ocean`, `geographic-graticule` and
  `world-land` groups separate ocean, map grid and land. Land includes islands
  and Antarctica, uses generalized geography and has no political boundaries.
  No data-driven outbreak glow, route, pin or country sequence is authorized.
- The map has 127 geographic polygons. Its 0.2px simplification and 0.1px rounding
  are subpixel at the intended frame size; retain the source data for rebuilding.
- The reduced-detail S2 inboxes retain the exact source geometry and selection
  but omit tiny lettering. S6 uses the complete same inbox as S1.
- Gradients and decorative font rendering are additional real-export fidelity
  checks. They have been rendered as SVG stills, NOT validated through Jitter or
  Lottie. Use the MP4 comparison if export fidelity requires it.

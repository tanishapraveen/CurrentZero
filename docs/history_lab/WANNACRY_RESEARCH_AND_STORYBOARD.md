# WannaCry — research, script review and complete storyboard

Date: 2026-10-11. Owner selected the second and final competition film.
Scope now: **Phase A + 35-second revised Phase B visual proof only**.
No full film, narrator generation, product integration or third incident is authorized before proof approval.
Baseline: `475986f7f0f33b47cab6f1c9418e2699e2f11cdf`.

**Current visual direction R4, 2026-10-12:** the owner's “VISUAL PROOF
REVISION” explicitly supersedes R3. Bright modern hospital reception, cool
daylight/blue-white/teal/navy, warning coral only after interruption, no people.
One shared camera enters the fixed document; the room and monitor stop rendering
once paper fills the picture. Short owner-locked captions replace explanatory
side-by-side text. The 35-second proof is not full-film authorization.
Research, claim ledger and approved 21-scene narration remain unchanged.
See `WANNACRY_DAYLIGHT_PROOF_REVISION.md`. R1–R3 remain historical review records.

## Source of authority and locked content

Owner brief supplied 2026-10-11, titled “HISTORY LAB #2 — WANNACRY: WHEN THE FILES LOCKED”.
Subsequent explicit “Approved!” authorizes:

- Scene 15: “The malware was checking whether it could reach a particular internet address.”
- Approximately 5–6 minutes, preserving the complete owner script; 5:50 provisional timing.
- The preapproved ending: “ONE WEAKNESS. ONE OUTBREAK. A WORLDWIDE WARNING.”

Versioned source: `shared/content/history_lab/wannacry_2017/script.json`.
All 21 narration scenes are transcribed from the supplied text, with only the approved factual sentence replacement and whitespace normalization.
Narration does not yet exist. Proof labels are explanatory visual text, not purported spoken captions.

## Factual review

Ledger: `shared/content/history_lab/wannacry_2017/claims.json`, version `wannacry-claims-1.0.0`.
17 bounded claims; each links sources, publication/access dates, locator, confidence,
uncertainty and scene use. Educational definitions and reconstructed settings are
not historical footage or actual patient records.

Sources:

- Microsoft incident analysis, 2017-05-12: ransomware behavior, spread and successful connection check.
- MS17-010, 2017-03-14: date and specific weakness repaired; not universal immunity.
- NAO NHS investigation, 2017-10-27: institutional disruption, recorded/estimated cancellations, response.
- NCSC guidance update, 2017-05-19: no evidence to date of phishing spread; hard-to-update systems.
- NCSC/NCA 2017–2018 report, printed p.8 indexed primary-source excerpt: researcher registered domain; contact halts further action. Year verified; exact publication day not frozen.
- NHS Digital CC-1411, 2017-05-12: historical corroboration only. Explicit archive/inaccuracy notice means this is not standalone current security guidance.

Access date for all: 2026-10-11. The old NCSC researcher post redirects to a removed
page; it is **not** claimed as read evidence. The NCSC/NCA PDF direct read failed;
its official indexed case-study excerpt was available. Do not misrepresent this
as a full-document review.

### Boundaries / disagreements

- No exact first infection, first hospital or patient; no phishing-email origin.
- Contemporary Microsoft hypotheses are not promoted above the later NCSC
  time-bounded no-evidence observation.
- 81 trusts means affected, not 81 infected. 595 are GP practices, not hospitals.
- 6,912 is the recorded subset, not the total estimate; no deaths or financial
  losses are inferred. Definitions appear locally before the scale reveal.
- A successful connection, not mere domain existence, is the approved mechanism.
- A kill switch does not decrypt old files; not all variants/hosts necessarily stop.
- March update applies to relevant supported systems; do not put an unsupported
  Windows XP device under the March-patch animation. No visible OS-version claim
  is needed. Do not confuse affected-software vulnerability tables with measured
  infected-machine distributions.
- No global victim count; no “millions” implication; no claim payment guarantees
  recovery; no claim encryption itself is inherently bad.
- The opening/end illustrate availability. They do not invent a real staff
  member's story or claim every file was restored.

## Full-film storyboard (not yet animated)

The timecodes remain planning estimates. Actual approved Max recording will
drive final timing. No speech speed-up is permitted to hit the estimate.

| Scene | Provisional time | Picture / teaching action | Bridge to next scene | Assets / claims |
| --- | --- | --- | --- | --- |
| 1. AN ORDINARY DAY | 0:00–0:25 | An illustrated desk, telephone, keyboard and monitor establish the hospital without a person. Slow push; brief date, no fake first-victim claim. | Monitor occupies frame; its ordinary workspace remains attached to the physical bezel. | Vector hospital; matched synthetic screen; W01 |
| 2. THE SCREEN CHANGES | 0:25–0:43 | Ransom state overlays the workspace, not a hard cut. Background loses emphasis while the file tile remains visible. | Track the file tile into a conceptual explanation. No cursor click or suggestion that viewing a document caused infection. | Screen states and lock; W02 |
| 3. WHAT “ENCRYPTED” MEANS | 0:43–1:05 | Document grows from its screen position; its readable contents turn into abstract unreadable marks. Keep the sheet present. | Follow the same sheet back toward the warning; no chart cutaway. | Document; glyph field; W02/W03 |
| 4. DEFINE RANSOMWARE | 1:05–1:18 | Locked document and payment demand share the monitor composition. Define malware briefly as harmful software, without adding narration. | Follow the monitor edge to its physical connection. | Warning; W02 |
| 5. THE NEXT SURPRISE | 1:18–1:32 | Pull back to the next workstation, retaining the original screen at one side. | A cable leads to the next environment rather than a disembodied node cloud. | Workstations; W04 |
| 6. WHAT A NETWORK IS | 1:32–1:48 | Show a small group of recognizable machines communicating; paths simplify only after physical context is clear. | Follow one path out of the original workstation. | Network environments; W04 |
| 7. ONE COMPUTER REACHES ANOTHER | 1:48–2:06 | Travel along the path; another vulnerable machine changes, then a third. No operational exploit detail. | Hold the path and isolate a machine for the update explanation. | Connection sequence; W04/W05/W08 |
| 8. THE UPDATE | 2:06–2:28 | Reveal March 14 on a dated update package and a bounded gap in the system. Temporal shift is clearly labelled. | Update closes only that gap, retaining the same device. | Update/gap motif; W06/W07 |
| 9. WHAT AN UPDATE REALLY CAN DO | 2:28–2:40 | Show the repaired opening; one conceptual path stops there. No universal protection bubble. | Return along the original path to still-vulnerable systems. | Update detail; W07 |
| 10. SCALE BUILDS | 2:40–2:56 | Workstations become departments and organizations through nested architecture, not inbox/map repetition. | One organizational connection resolves into the opening hospital's cable. | Organization assets; W04/W17 |
| 11. RETURN TO THE HOSPITAL | 2:56–3:14 | Same hospital; administrative screen unavailable; paper schedules and telephone show disrupted work without people. Define NHS as National Health Service in a small label. | Pull back from a workstation to institutional silhouettes. | Disruption state; W12 |
| 12. NHS SCALE REVEAL | 3:14–3:32 | Sequential counts, never a dashboard. Define NHS trusts as organizations running services; GP practices as local doctors' practices. Distinguish affected from infected. | One institution resolves back into a staff workspace. | Three typographic reveals; W09/W10/W11 |
| 13. HUMAN CONSEQUENCES | 3:32–3:45 | Illustrative paper/telephone coordination with objects only; no victim quotes, emergency performance or fabricated patient outcome. | Telephone/cable line reconnects to the spreading network. | Object-led coordination artwork; W12 |
| 14. SOMETHING UNEXPECTED | 3:45–4:00 | Follow a still-active path until one conceptual internet check comes into focus. | Stay on the check as a reachable destination appears. | Internet-check asset; W13 |
| 15. THE KILL SWITCH | 4:00–4:18 | Use an inert invented address if any label is needed. Reachability changes; new paths stop. Do not depict exact DNS or technical controls. | Keep old locked machines within the same composition. | Reachability sequence; W13/W14 |
| 16. IMPORTANT DISTINCTION | 4:18–4:30 | Hold new stopped paths beside old locked screens. Do not unlock or erase them. | Camera follows an already-affected workstation toward recovery. | Locked-state hold; W14/W15 |
| 17. RECOVERY | 4:30–4:48 | Quieter visual rhythm; conceptual secure rebuild, restoration where possible, then service availability. No commands. | A recovered computer recalls the earlier update reveal. | Recovery variants; W15 |
| 18. THE PATCH WAS ALREADY THERE | 4:48–5:04 | Revisit March 14, distinguish patch availability from deployment and legacy constraints. Not all systems had the same support/update schedule. | Specific gap/update motif returns, not a blame image. | Timeline/update; W06/W07/W16 |
| 19. WHAT THE UPDATE MEANS | 5:04–5:18 | Preparation precedes incident; show the same repaired weakness and stable communication, not a checklist or invulnerable shield. | Connection returns to the opening desk. | Preparation motif; W07/W16 |
| 20. RETURN TO THE ORDINARY DAY | 5:18–5:34 | Exact same people-free hospital viewpoint and desk objects. Work becomes possible again; not an assertion that all lost data returned. | Room dims, leaving one functional display. | Recovered vector hospital; W15 |
| 21. ENDING | 5:34–5:50 | Owner-approved WORLDWIDE WARNING alternative, then frozen title and subtitle. No unsupported global count. | Quiet fade after natural spoken ending. | Title typography; W17 |

## Visual proof

35 seconds, 1920×1080, 30 fps, silent H.264.
0–6 s: wide bright hospital, small date/ordinary-morning caption.
6–10 s: approach synthetic administrative interface and its open record.
10–15 s: local coral warning enters; printer/cursor activity stops.
15–20 s: camera passes through the monitor into that same fixed record.
20–23 s: readable administrative fields fill the picture; room is unmounted.
23–29 s: letters separate along distinct curves and become abstract pieces.
29–35 s: reverse through the file; a warning panel covers it before removal.

This is a condensed visual proof, not the first 35 seconds of the full film.
The room, times and fields are synthetic; no patient identity appears. The
transformation is a visual metaphor, not an encryption algorithm. Camera entry
does not imply that opening the record caused the historical infection.

### Assets and visual continuity (R4 supersedes R1–R3)

All visible assets are original editable vector artwork. `Hospital.tsx` has
a grounded counter/workstation, printer, wired keyboard/mouse, phone, clipboard,
tray, waiting chairs, storage, daylight windows, clock and directional signs.
`Objects.tsx` provides the synthetic screen and non-operational warning.
`TransformingRecord.tsx` and `documentMotion.ts` form a reusable per-letter
readable-to-abstract transformation. `state.ts` owns timing, camera, occlusion,
reduced-motion states and the exact ten owner caption lines. `Proof.tsx`
composes them in one SVG world; no floating document overlay or dark-room layer.

The document remains at its original screen coordinates throughout. The camera
grows its boundary beyond the viewport before the room stops rendering. On
return the room reappears only at the paper edge; the warning covers the file
before it unmounts. Final captions use a small local contrast backing, not a
recurring side-by-side layout or a permanent caption strip.

ILOVEYOU remains dark/retro/cream-serif and untouched; this proof is bright,
physical/institutional, sans-serif and object-led. Existing licensed Roboto
fonts are reused. No raster artwork, external media, people, audio or new
dependency is used.

Reduced motion uses six held viewpoints with 0.65-second fades and the identical
caption schedule. The written visual explanation covers all seven beats.

## Acceptance and continuation boundary

At this checkpoint: research/claim linkage, frozen-script correction, source
asset provenance, deterministic motion, frame-by-frame checks within four bounded
transition windows covering the four required transitions and warning reveal (not every frame in the complete proof), silent
proof playback and equivalent reduced-motion frames. Owner decides movie feel,
illustration quality, comprehension and visual continuity.

After proof approval only: all remaining scene art and motion, Max recording,
timing, spoken captions, transcript, full reduced-motion film, shared Flutter
player integration and Web/Android regression, then one final owner review.
No extra scene-by-scene approval gates.

Planning estimate after proof approval: 2–3 substantial production workdays for
the remaining unique environments/sequences, plus 1–2 for supplied-audio timing,
exports, integration and verification. This is a provisional effort estimate,
not a guaranteed delivery date; rendering and owner-provided narration affect it.

## Explicit limitations / decisions

- ILOVEYOU remains frozen; separate Remotion entry prevents accidental edits.
- The proof is not a production feature, training simulation or completion credit.
- Existing ILOVEYOU playback has **no saved completion event**. Preserve that
  behavior; no new database/progress migration is included. Report any future
  owner request for completion tracking separately.
- Max display name / owner-reported Eleven v4 are known; exact voice-library ID
  and complete settings are not verified in the ILOVEYOU closure record.
  Resolve before generation; no new narrator selection.
- Free-plan rights/attribution and competition distribution clearance remain
  unresolved. Do not spend narration credits before checking the intended use.
- No sound/music/SFX. No external AI/provider use at runtime. Image generation
  is offline asset authoring with synthetic production instructions only.
- Full film, Android hardware playback, human accessibility and public release
  are not accepted merely because the proof renders.

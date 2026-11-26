# Learning Game Audit

## 2026-10-03 expansion checkpoint

Ten remaining Spot scenarios now have scenario-specific interfaces, integrated
clue selection and inline feedback; the two approved prototypes are preserved.
See `V2_GAMES_BATCH_1.md` for current evidence and pending human review. The
remaining branching-story expansion and cross-game scoring pass are separate
batches. In particular, speed stars still need to require a correct answer.
This checkpoint does not declare every historical game-readiness row complete.

Status: **IMPLEMENTATION REVIEWED / HUMAN ACCEPTANCE PENDING**

Date: 2026-09-24

The audit covers the four Sprint 6B learning games. The unfinished history
games are intentionally outside this correction and remain unchanged.

| Game | Challenges | Primary interaction | Visual scene and animation | Language and distractors | Color and state | Accessibility and offline behavior | Score, XP, replayability | Human-review readiness |
| --- | ---: | --- | --- | --- | --- | --- | --- | --- |
| Phish or Legit? | 24 | Timed or untimed three-way classification followed by clue reveal | Distinct message/verdict preview; synthetic SMS, email, QR, and notification surfaces; timer and clue transitions teach pace and evidence | Short beginner wording; realistic mistakes rather than joke answers; “Likely Benign” preserves uncertainty | Risk remains coral/red even when correctly identified; correctness also uses icons and text | Keyboard controls, named semantics, reduced-motion state, and offline catalog fallback | Six-case sessions, optional speed stars, bounded XP, varied corpus supports replay | Ready for human review |
| Spot the Red Flags | 12 | Direct selection of semantic regions in the scene | Phone, email/computer, login/notification, screenshot, and QR-poster scenes; selected and missed regions receive visible labels | Authored clue counts vary; benign controls include a real “No suspicious clue” choice; concise feedback explains the clue | Suspicious clues remain coral/red; correct selection uses a check/label; unnecessary selections use caution yellow | Direct scene buttons plus an expandable keyboard/screen-reader clue list; no drag-only action; offline | Multi-clue score, bounded XP, varied environments and clue counts | Ready for human review |
| URL Detective | 12 | Interactive URL structure and ownership decisions | Segmented URL preview and labeled ownership path; relevant segments highlight while less useful ones dim | Beginner rounds use plain ownership language; advanced rounds cover believable deception without trick wording | Domain/risk signals retain meaning; result state adds icons and labels | Keyboard-operable controls, semantic labels, reduced motion, 320 px coverage, offline | Beginner and advanced modes, bounded XP, varied URL patterns | Ready for human review |
| What Would You Do? | 8 | Two-step branching scenario decision with governed endings | Complete professional figures, facial reactions, environment changes, safer-route redirection, and conceptual defensive consequences | Natural feedback; risky choices say “There’s a safer option”; plausible mistakes; no attack instructions | Risk routes stay coral/red and protective routes green; verdict is not shown until the terminal outcome | Keyboard controls, screen-reader labels, non-color verdicts, reduced-motion final state, offline | Three opening routes, two follow-ups per route, 48 governed endings, bounded XP | Ready for human review |

## Cross-game findings

- The four games have different primary mechanics and visual identities.
- Spot the Red Flags no longer uses a checklist as its primary visual mechanic.
- Shared character art now includes eyes, facial expressions, hair, clothing,
  complete limbs, and natural poses and reactions.
- Suspicious content never turns green merely because the learner selected it
  correctly.
- Zero and singular counters use natural language, including `Ready to score`,
  `1 point`, and `1 clue`.
- No sound is required. Reduced-motion alternatives preserve every result and
  explanation.
- All content is synthetic, inert, and available through the bundled offline
  catalog.

Subjective illustration quality, animation pacing, screen-reader experience,
and enjoyment remain human-review items. This audit does not approve them on
the project owner's behalf.

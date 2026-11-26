# V2 Sprint 6B Human Review

Status: **LESSONS, SPOT AND CURRENT DECISION STORIES OWNER-APPROVED — LIVE PRODUCT/DATABASE VERIFICATION REMAINS OPEN**

2026-10-09: After reviewing the ensemble and corrected workstations, the owner
explicitly requested incorporating these stories into the actual website and
starting History Lab planning. This supersedes the earlier decision-story visual
review hold for these eight stories only. It does not certify every historical
accessibility row or waive the database gate. The actual main-app route already
shares the approved story components; additional product-flow regressions and a
main-entrypoint build are recorded in `V2_DECISION_STORIES_ENSEMBLE.md`.
Docker/browser-tool blockers remain explicit. No History Lab implementation or
blanket Sprint 6 release acceptance is claimed.

2026-10-04: The owner explicitly approved Spot the Red Flags after the video
follow-up, then authorized the six remaining What Would You Do stories. Review
this new batch using `V2_GAMES_BATCH_2.md`. Its implementation/testing does not
constitute human approval. The two decision pilots remain approved and unchanged.
The database gate remains open; historical pending rows below are not blanket
approval of unreviewed experiences or unrelated closure items.

2026-10-03 follow-up: the owner approved all 24 lessons and the game expansion
plan. The two previously approved Spot scenes and two branching story pilots
remain approved. The ten new Spot scenes require review using
`V2_GAMES_BATCH_1.md`. Approval of the plan is not approval of these unseen
scenes or of the six later branching-story expansions. Earlier rows below
remain historical; the database gate has not been waived.

2026-10-03: The owner approved the seven specifically reviewed lesson pilots and
the specifically modified game scenarios. Preserve those experiences. This is
not a blanket pass for every row below. Review the 17 new lessons using
`V2_LEARNING_CLOSURE.md`; the older checklist is retained as historical context.

Review URL: `http://127.0.0.1:7357/?review=20260924-s6ab-hr#/learn`

This review covers the corrected Learning Studio lessons and four Sprint 6B
games. The unfinished history games were explicitly excluded from this
correction and should not be reviewed or changed here.

## Corrective walkthrough

### Earlier corrective-build checklist (historical)

Open at least one standard lesson from each path, including `What phishing is`,
`Payment scams`, `QR phishing`, `Domain structure`, `Network security basics`,
and `Incident response basics`.

1. Confirm the visual scenes use complete, professional people with eyes,
   expressions, hair, clothing, natural proportions, and understandable poses.
2. Confirm the first stage is a visual interaction with a concrete event,
   visible effect, and defensive response—not moving text.
3. Open all three visual-story moments and confirm they teach the concept
   directly before later questions test it.
4. Confirm the visual changes meaningfully between the named lessons.
5. Confirm practice and the final check use different examples and answer sets.

### Game Home and Quick Challenge

1. Confirm all four games look distinct and every button opens real gameplay.
2. Use Quick Challenge from Learn Home and confirm the feedback teaches why,
   not only whether the answer is correct.
3. Confirm score and XP language feels encouraging rather than manipulative.

### Phish or Legit

Complete at least one phishing, suspicious, and likely-benign case. Confirm
that uncertainty is preserved, `likely benign` never means guaranteed safe,
and the clue explanation supports the classification. Play rapid mode and
confirm the 75-second clock visibly advances and fast correct calls earn speed
stars without reducing accuracy. Also confirm untimed Learning mode works.

### Spot the Red Flags

Complete at least four different environments, including a phone notification,
computer/email, and hallway QR poster. Confirm the opening action unfolds before
the evidence choices appear. Play the two benign controls and confirm `No
suspicious clue` is a real answer. Confirm scenarios do not all contain the
same number of red flags and that missed clues are explained without color
alone.

### URL Detective

Complete one beginner and one advanced round. Confirm the beginner view teaches
URL ownership directly and the advanced view adds useful difficulty without
becoming a trick question.

### What Would You Do

Complete at least two scenarios and deliberately follow one risky path. Confirm
the full person walks or reacts in a real environment, the first choice visibly
changes the scene, no verdict appears yet, a second choice follows, and the
ending says `SAFER PATH` or `THERE IS A SAFER OPTION` with a clear explanation. Confirm
success confetti appears only on success and reduced motion uses a static
equivalent. The game must never encourage contact through supplied details.

## Accessibility and responsive review

| Check | Status | Notes |
| --- | --- | --- |
| Game Home is understandable and inviting | PENDING | |
| All four games feel meaningfully different | PENDING | |
| Feedback teaches rather than merely grades | PENDING | |
| XP feedback is clear and not pressure-based | PENDING | |
| Keyboard-only play and visible focus | PENDING | |
| Screen-reader names, state, feedback, and progress | PENDING | |
| 320 CSS-pixel layout | PENDING | |
| 200% browser zoom/text scale | PENDING | |
| Reduced-motion flow remains complete | PENDING | |
| Non-color correct/incorrect feedback | PENDING | |
| Touch targets and mobile flow | PENDING | |
| Experience is complete without sound | PENDING | No sound or mute control was implemented by design. |
| People look complete, professional, and age-appropriate | PENDING | Check eyes, expressions, clothing, proportions, poses, and reactions. |
| All 17 closure lessons teach clearly with topic-specific interactions | PENDING | Seven approved pilots are excluded; see the closure review playlist. |
| Rapid timer and untimed mode are both understandable | PENDING | |
| Spot scenes vary environment and clue count | PENDING | |
| Decision stories visibly branch before showing a verdict | PENDING | |

## Game acceptance rows

| Required case | Status | Notes |
| --- | --- | --- |
| Phish or Legit — phishing | PENDING | |
| Phish or Legit — suspicious | PENDING | |
| Phish or Legit — likely benign | PENDING | |
| Spot the Red Flags — scenario 1 | PENDING | |
| Spot the Red Flags — scenario 2 | PENDING | |
| URL Detective — beginner | PENDING | |
| URL Detective — advanced | PENDING | |
| What Would You Do — scenario 1 | PENDING | |
| What Would You Do — scenario 2 | PENDING | |

Sprint 6C remains blocked until the project owner explicitly approves this
human gate.

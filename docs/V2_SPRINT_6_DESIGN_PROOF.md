# Sprint 6 Design Proof: Human Review

Status: **BOUNDED PILOTS HUMAN-APPROVED — CLOSURE CONTENT REVIEW PENDING**

On 2026-10-03 the owner approved all seven lesson pilots and the specifically
modified game scenarios. The following evidence describes that earlier bounded
checkpoint. The newly authorized 17-lesson expansion is tracked separately in
`V2_LEARNING_CLOSURE.md`; approval is not inferred for unseen content or every
accessibility row.

This checkpoint changes only five lesson presentations and two governed game
scenarios per corrected game. It does not propagate a new design language to
the other lessons and it does not begin Sprint 6C.

## Instructional-depth revision — 2026-09-27

The five bounded lesson prototypes now follow an explicit teaching sequence:

1. define the concept in plain language;
2. show a concrete visual example before asking for an answer;
3. guide the learner through one observation or contrast case; and
4. ask for a final decision in a new situation.

This replaces the earlier too-fast pattern of presenting a concept and moving
straight to application. Each prototype is estimated at six or seven minutes
because the added contrast and evidence-boundary steps are part of the lesson,
not filler.

Where a learner appears, the shared professional-character renderer uses the
single fixed `stableLearnerCharacterVariant`. Pose and expression can change to
show what is happening, but the person’s skin tone, hair, and clothing cannot
change between states. The review must still confirm that this reads as one
consistent person in the real browser.

Automated verification for this correction passed: the focused prototype suite
ran 10 tests, the prototype-plus-anchor regression suite ran 19 tests, Flutter
analysis found no issues, and the complete Flutter suite ran 189 tests. The
browser review remains a human acceptance requirement.

## Experience comparison

| Lesson | Primary mechanic | Secondary mechanic | Visual scene | State-change animation | Questions | Learner action | Final transfer |
|---|---|---|---|---|---|---|---|
| Social Engineering Basics | Define persuasion, then select message clues | Contrast pressure with an ordinary reminder | Phone message, then email | Clues highlight and the message separates into hook, pressure, action, and goal | Define persuasion; find pressure; find action; distinguish a trusted route | Tap message words, then explain why the ordinary reminder differs | A new storage email asks the learner to leave the message and open the trusted app |
| URL Encoding / URL Safety | Define a URL and its host before encoding | Distinguish a familiar word from the website name | Browser-style URL workbench | A `%20` code becomes a readable space | Define the connection host; identify the website name; explain percent encoding; compare new addresses | First identify the fictional host, then reveal a code in a page path | Spot a city-service lookalike and choose an independent official route |
| MFA | Define two distinct checks, then build a login path | Respond to an unexpected code | Animated account login sequence | A second barrier appears and blocks the password-only path | Define MFA; add another check; observe the blocked path; react to a code | Advance the login flow and see one consistent account owner stop an unrequested approval | Decide what to do when a code arrives for a sign-in the learner did not start |
| QR Phishing | Define the hidden-destination problem, then inspect context | Compare independent verification routes | Campus parking poster | The destination appears as plain text after context inspection | Define QR risk; check poster details; compare routes; choose a route | Tap details on the poster before revealing the destination | Choose an independent official route instead of continuing from the poster |
| Malware vs. Phishing | Define both terms, then compare visible behaviors | Separate evidence of risk from proof of execution | Side-by-side message and device scenes | The relationship reorganizes into trick, user action, and possible exposure | Define both terms; classify behaviors; judge a partial case; judge an unproven outcome | Place the concepts by behavior, then state what the available evidence proves | Recognize that a phishing lure can lead to malware exposure without proving malware ran |

Could any two lessons reasonably be described as the same interaction template
with different content? **No.** They share navigation, typography, feedback,
motion settings, and design tokens, but their primary learner actions and visual
state changes are different.

## Corrected game prototypes

### Spot the Red Flags

- `rf_delivery`: a delivery SMS presents tappable sender, deadline, action, and
  credential-request regions inside the message surface.
- `rf_school`: a school-support email presents tappable sender, subject,
  deadline, sign-in action, and account request inside an email surface.
- The visible content is the primary interaction. The existing semantic clue
  list remains available as the keyboard and screen-reader equivalent.
- Selection does not recolor a risky clue as safe. Risk colors remain semantic;
  outlines, labels, and checkmarks communicate identification.

### What Would You Do?

- `wwyd_package`: the learner chooses between the message route, an official
  delivery route, and replying. The message and verification route visibly
  react to the choice.
- `wwyd_school`: the learner chooses how to handle a school account alert. The
  scene changes to show either continued control by the message or an
  independent trusted route.
- The opening decision still does not reveal a verdict. The governed follow-up
  and terminal path remain authoritative for scoring.
- All distractors are plausible mistakes; none is a joke or an obviously
  impossible choice.

## Accessibility and language audit

- Direct visual selections have semantic button labels and keyboard-operable
  controls.
- Touch targets are at least 48 logical pixels where appropriate.
- Every teaching state has a reduced-motion equivalent.
- State is never communicated by color alone.
- The five lessons pass the 320 CSS-pixel and 200% text widget gate.
- Visible copy was reviewed for short sentences, everyday words, and concrete
  actions. Internal phrases such as `authored safe reference`, `semantic
  region`, `evidence capacity`, and `controlled example` do not appear.
- Prototype metadata and tests confirm distinct primary mechanics, question
  sets, and final answer sets.

## Direct review routes

Use the local Web review base and open these hash routes:

1. `#/learn/lesson/social_engineering_basics`
2. `#/learn/lesson/url_encoding`
3. `#/learn/lesson/mfa_basics`
4. `#/learn/lesson/qr_phishing`
5. `#/learn/lesson/malware_vs_phishing`
6. `#/learn/games/spot_the_red_flags?scenario=rf_delivery`
7. `#/learn/games/spot_the_red_flags?scenario=rf_school`
8. `#/learn/games/what_would_you_do?scenario=wwyd_package`
9. `#/learn/games/what_would_you_do?scenario=wwyd_school`

## Human review questions

### Lessons

- Does each lesson feel intentionally designed for its topic?
- Does the lesson define and visually demonstrate its idea before it asks you
  to apply it?
- Does the added teaching and contrast case make the lesson feel substantively
  deeper rather than padded?
- Do the five lessons genuinely feel different?
- Does any pair feel like the same template?
- Is the wording immediately understandable to beginners and older adults?
- Does the learner interact with the content instead of detached quiz buttons?
- Do animations explain the concept and make important information obvious?
- When the same learner appears in two states, do their skin tone, hair, and
  clothing remain visibly consistent?
- Would you voluntarily continue?

### Games

- Does Spot the Red Flags feel like spotting clues inside realistic content?
- Does What Would You Do feel like a scenario rather than a quiz?
- Do decisions visibly affect the scene?
- Are wrong choices believable and is the feedback useful?

## Preserved boundaries

- The remaining lessons were not mass-redesigned.
- The catalog, backend contracts, ownership, progress, offline fallback,
  analyzer, and Investigator behavior are unchanged.
- Phish or Legit, its approved timer, and URL Detective were not redesigned.
- External AI remains closed under `TERRA_NOT_QUALIFIED_FOR_CURRENT_V2`.
- The Sprint 4B physical-device gate remains pending.
- Sprint 6C remains blocked.

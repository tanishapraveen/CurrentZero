# V2 Sprint 6A/6B-HR Correction Report

Status: **AUTOMATED CORRECTION PASS / HUMAN ACCEPTANCE PENDING**

Date: 2026-09-24

Sprint 6C is blocked. This correction preserves the Learning Studio and game
architectures, detector and Investigator behavior, ownership and privacy
controls, and V1 compatibility. The unfinished history games were explicitly
excluded by the project owner and remain unchanged.

## Root causes

The lesson catalog reused one multiple-choice practice pattern and, in many
lessons, repeated essentially the same scenario and answer set in the final
Knowledge Check. This made otherwise distinct topics feel cloned. Several game
screens also used generic card layouts, developer-like status copy, checklist
selection, semantically incorrect success colors, and very simple human figures
without complete facial or clothing detail.

## Lesson audit and corrections

- Audited: **24 of 24 lessons**.
- Remaining duplicate question flags: **0**.
- Remaining duplicate answer-set flags: **0**.
- Remaining duplicate scenario flags: **0**.
- Remaining catalog audit blockers: **0**.
- Every final Knowledge Check now uses a new transfer scenario and a distinct
  answer set.
- Guided practice now uses clue reveals, comparisons, diagrams/sequences, and
  flashcards where those formats fit the concept.
- Beginner copy uses shorter sentences, common words, and direct actions.
- Technical terminology remains optional or follows the plain explanation.
- Generated catalog snapshots and their digests remain synchronized.

Interaction inventory produced by the audit:

| Interaction family | Count |
| --- | ---: |
| Multiple choice, including transfer checks | 25 |
| Visual-region or clue reveal | 21 |
| Comparison | 8 |
| Sequence | 9 |
| Interactive diagram | 9 |
| Scenario decision | 9 |
| Reveal or flip | 5 |

Example wording correction:

- Before: “The display name is a claim, not verified identity.”
- After: “A sender name can be faked.”

The machine-generated, human-readable 24-lesson table is in
`docs/LEARNING_CONTENT_AUDIT.md`.

## Visual and gameplay corrections

- Added one reusable professional vector-character system for anchor lessons,
  standard lessons, and games. People now have visible eyes, irises, brows,
  expressions, hair, ears, necks, clothing, hands, legs, shoes, and natural
  poses. Characters visibly react with calm, concern, surprise, focus, and
  relief states.
- Spot the Red Flags now places the primary controls over the meaningful region
  in the synthetic scene. Its accessible clue list remains available as an
  expandable alternative.
- What Would You Do shows a visual clue-to-choice-to-consequence path and uses
  “There is a safer option” instead of labeling the learner or path a failure.
- The Games Home cards have distinct message, target, URL, and branching-path
  previews.
- Lesson and game animations remain purposeful and support reduced motion.
- Risky content stays coral/red after a correct answer; success is communicated
  with a separate check, border, icon, and label.
- Game counters and completion copy now handle zero, one, and multiple items.
- Learn Home explains anonymous persistence once and labels skills as
  Exploring, Practicing, or Strong with concrete completion counts.
- Flashcard status uses natural singular/plural text and no longer repeats the
  session-only explanation.

The four-game audit is in `docs/LEARNING_GAME_AUDIT.md`.

## Verification

| Gate | Result |
| --- | --- |
| Machine-generated lesson/game audit | PASS — 24 lessons, 4 games, 0 findings, 0 blockers |
| Catalog digest parity | PASS — lesson and game sources match backend and Flutter snapshots |
| Focused backend catalog tests | PASS — 76 passed, 1 upstream warning |
| Complete backend no-database regression | PASS — 1,031 passed, 45 approved environment/opt-in skips, 1 upstream warning |
| Backend Ruff | PASS |
| Backend strict mypy | PASS — 123 source files |
| Backend Bandit | PASS — no security finding; existing annotation warnings only |
| Focused Flutter regression | PASS — 33 passed |
| Complete Flutter regression | PASS — 175 passed |
| Dart formatting | PASS — 107 files, 0 changed |
| Flutter analysis | PASS — no issues |
| Web release build | PASS — approved Learning Studio flags, existing Cupertino-font warning |
| Android debug APK | PASS — 179,103,047 bytes, existing SDK XML-version warning |
| APK signature | PASS — one signer, APK Signature Scheme v2 |

Docker Desktop was not running during this focused human-review correction, so
the disposable-PostgreSQL coverage gate was not rerun. The current complete
no-database regression passed, and the last full Sprint 6B PostgreSQL gate
remains historical evidence rather than being misreported as a fresh result.
No database or authentication code changed in this correction.

## Commits and review

- `269289f` — diversify lessons and enforce the content audit.
- `92142eb` — add professional people and polish scenes/game feedback.
- The audit/report documentation is committed separately at handoff.

Human-review URL:
`http://127.0.0.1:7357/?review=20260926-s6ab-hr#/learn`

The accounts-disabled FastAPI and static Web review stack are intentionally
left running for the project owner's review. Account persistence is not claimed
in this anonymous visual review profile.

## Release boundary

No external AI work, live QR work, detector change, Investigator change, or
Sprint 6C implementation is part of this correction. Human acceptance remains
pending until the project owner reviews the local build.

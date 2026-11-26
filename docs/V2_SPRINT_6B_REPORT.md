# V2 Sprint 6B Automated Acceptance Report

Status: **AUTOMATED ACCEPTANCE PASS / HUMAN ACCEPTANCE PENDING**

Date: 2026-09-20

Sprint 6A closure is fixed at commit `7b9c1d7` with the original automated
pass/human fail and the later HR1 human acceptance both preserved. Sprint 6B
implements only the approved Interactive Games scope. Sprint 6C has not begun.

## Product result

The Learning Studio now has one strict, deterministic game platform shared by
four complete games:

| Game | Content | Behavior |
| --- | ---: | --- |
| Phish or Legit | 24 challenges | Eight phishing, eight suspicious, and eight likely-benign synthetic cases; classification is followed by clue-based feedback and a safe habit. |
| Spot the Red Flags | 12 scenarios | Learners select multiple meaningful regions directly on the message surface; explanations distinguish decisive, supporting, and reassuring clues. |
| URL Detective | 12 challenges | Beginner rounds teach URL parts; advanced rounds compare deception patterns, ownership, encoding, user-info, IP hosts, and redirect boundaries. |
| What Would You Do | 8 branching scenarios | Learners choose a response, see its consequence, and compare it with the safest independently verified action. |

All 56 challenges are inert, synthetic, versioned, and validated. After the
HR1 corrective redesign, the canonical catalog is
`learning-games-catalog-1.1.0`, schema `1.1.0`, with SHA-256
`8729f570cf5ad3cf233e6ca3625b37904ab2ef6b8ed8c5dcd2be41188b0127b7`.
The lesson catalog remains a separate governed source and now truthfully marks
the four game destinations available.

## Sprint 6B-HR1 corrective build

Human review of the initial build rejected the generic remaining-lesson
presentation and three game mechanics. The corrective build now:

- adds a human-centered visual cause/effect/defense story to all 21 non-anchor
  lessons, with three required interactive explanation beats;
- gives `Phish or Legit?` a default 75-second rapid mode, separate untimed
  learning mode, and non-punitive speed stars;
- replaces the generic clue card with illustrated phone, email/computer,
  screenshot, and QR-poster scenes and varies authored clue counts;
- replaces one-tap `What Would You Do?` feedback with eight scenario-specific
  animated stories, three opening routes per scenario, two follow-up endings
  per route, and 48 governed terminal outcomes;
- shows full human figures, visible reactions, environment changes, recovery
  paths, terminal explanations, and success confetti without adding sound or
  external media assets.

This corrective build is **AUTOMATED FOCUSED PASS / HUMAN REVIEW PENDING**.
The original acceptance evidence above remains historical; the fresh full gate
and human rows must pass before Sprint 6B can close.

## Architecture and state

Flutter loads the typed remote game catalog through the Learning Studio client,
validates it, and falls back to the generated bundled snapshot when offline.
`LearningGameEngine` uses the explicit state sequence `ready -> answering ->
evaluated -> explanation -> next -> complete`. The four presentations share
that engine, progress treatment, feedback, motion primitives, and result
summary while retaining game-specific interactions.

FastAPI exposes two additive public, cacheable endpoints:

- `GET /api/v2/learning/games/catalog`
- `GET /api/v2/learning/games/{game_id}`

Authenticated answer/completion evidence reuses the existing private,
CSRF-protected `/api/v2/learning/progress/events` route. The server looks up
answer authority in its validated snapshot and derives correctness, score, XP,
and concept evidence; it never trusts a client-supplied score. Best-result
semantics, event idempotency, and bounded game XP prevent replay farming.
Anonymous state remains memory-only and disappears with the session; it is not
silently attached at registration. Account deletion continues to cascade owned
learning rows.

## UX, accessibility, and assets

Game Home and Learn Home provide working routes for every game plus a Quick
Challenge entry. The remaining non-anchor lessons now use the approved staged
player while preserving their governed lesson content. Flutter-native feedback
and short microinteractions reuse the approved Sprint 6A-HR1 visual language.
No sound, haptic, video, 3D, external asset host, or heavy animation dependency
was added.

Automated coverage includes keyboard activation, semantic names/statuses,
direct selectable red-flag regions, reduced-motion final states, 320 CSS-pixel
layout at 200% text scale, non-color correctness feedback, all four complete
rounds, and route navigation. Screen-reader quality and the subjective human
experience remain pending in `V2_SPRINT_6B_HUMAN_REVIEW.md`.

- Bundled game snapshot: **112,006 bytes**.
- Web release output: **43,323,359 bytes** across 40 files.
- Android debug APK: **179,019,737 bytes**.
- No new bitmap, video, audio, model, executable, or remote runtime asset.

## Automated gate

| Gate | Result |
| --- | --- |
| Focused backend/game/API tests | PASS — 73 tests |
| Complete PostgreSQL backend suite | PASS — 1070 passed, 3 approved skips, 1 upstream warning |
| Backend branch coverage | PASS — exact branch-aware 95.59% |
| Explicit Mailpit integration | PASS — 1 test |
| Learning migration/drift | PASS — absent, upgrade, downgrade, re-upgrade, clean head `9d2e8f4c7a10` |
| Flutter focused game/navigation tests | PASS — 44 tests |
| Complete Flutter suite | PASS — 169 tests |
| Flutter format/analyze | PASS — no formatting change and no analyzer issue |
| Web release build | PASS |
| Android debug build | PASS |
| APK signature | PASS — APK Signature Scheme v2, Android Debug signer |
| Catalog/OpenAPI reproducibility | PASS |
| Live release-browser game smoke | PASS — Game Home, four named routes, round start, answer, and immediate feedback |
| Python type/lint/security | PASS — strict mypy (123 source files), Ruff, Bandit |
| Dependencies | PASS — `pip check`, backend/ML `pip-audit`, Dart OSV (77 hosted packages, 0 advisories) |
| Privacy/secret/artifact/history scan | PASS — 661 tracked files, no secret or executable-model finding |

The Web build retains the existing Cupertino-font warning and the Android build
retains the existing SDK XML-version warning. Neither changed behavior or
blocked its artifact. One full-repository Ruff run wrapped an existing boolean
expression in `grounded_ai/controls.py`; this was formatting-only and did not
change prompts, provider configuration, validators, or runtime behavior.

A final focused controls invocation passed all 10 selected tests but initially
returned nonzero because the repository-wide 95% coverage option was applied to
that deliberately partial selection (52.07%). Re-running the same focused tests
with coverage disabled passed 10/10. This is not a product failure; the
authoritative complete-suite coverage result remains 95.59% above the gate.

## Compatibility and frozen work

- `/api/v1`, V1 result/feature/policy schema versions, saved historical
  metadata, analyzers, detector behavior, and Investigator behavior are
  unchanged.
- External AI remains disabled and Terra remains
  **TERRA_NOT_QUALIFIED_FOR_CURRENT_V2**.
- Live QR remains **TECHNICALLY_QUALIFIED / PHYSICAL_DEVICE_GATE_PENDING**.
- Sprint 6C is **NOT STARTED**. The game primitives may be reused later, but no
  historical incident or simulation was implemented.
- No private Sprint 3 data, normal-user submission, destination contact, or
  provider call entered Sprint 6B.

## Commits and files

- `d094d7f` — `feat(learning): add governed interactive games`
- `1854224` — `test(api): freeze learning game contracts`
- Final documentation/gate-evidence commit: recorded in the final handoff.

The implementation commit contains the game schemas/catalog/snapshots, backend
catalog and progress authority, typed Flutter models/client/engine/screens,
remaining-lesson staged player, catalog synchronizer, and focused tests. The
contract commit contains the additive V2 OpenAPI and frozen route expectation.

## Review handoff and schedule

The local review route is
`http://127.0.0.1:7357/?review=20260920-s6b#/learn/games`. Review the four games
using `V2_SPRINT_6B_HUMAN_REVIEW.md`. Human rows are intentionally not
auto-passed. The current review profile is anonymous: real gameplay and
session-only progress are enabled, while account persistence is accurately
unavailable. With 28 days remaining until October 18, the implementation is on
schedule; Sprint 6B closes only after explicit human acceptance.

Disposable test/build/browser processes were stopped after their gates. Docker
Desktop was stopped after a Windows host runtime-socket failure; its old socket
directories were moved to recoverable quarantine names without deleting images,
volumes, credentials, or project data. The final handoff intentionally leaves
only the accounts-disabled FastAPI/Web review stack running. All tracked Sprint
6B files are committed at handoff. Unrelated user changes remain preserved and
unstaged.

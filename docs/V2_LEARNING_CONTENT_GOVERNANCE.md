# V2 Learning Content Governance

## Current closure status — 2026-10-03

The seven pilots and specifically revised game scenarios are owner-approved.
The 17 remaining lesson rewrites are implemented for human review, not yet
human-approved. See `V2_LEARNING_CLOSURE.md` for the current scope and evidence;
the original Sprint 6A descriptions below record the earlier baseline.

The canonical catalog remains the authority for IDs, versions, scored answers,
prerequisites, and persisted progress. Topic-specific teaching prose, chapter
arrangement, and guided visual activities for the 17 rewrites are additionally
authored in Flutter's `presentation/closure/lesson_plans.dart`,
`lesson_workshops.dart`, and `lesson_scenes.dart`. These are reviewed source
content, not runtime-generated prose. The catalog digest alone does not audit
these presentations; their widget tests and human review are separate gates.

All 17 revised lessons are version `1.1.0`. The seven approved pilots retain
their existing `1.0.0` identities. Historical progress is preserved, but a
completion or resume record must match the current lesson version. Existing
catalog/API schema versions and governed final-question semantics are unchanged.

## Original Sprint 6A boundary

Learning Studio content is original, project-owned educational material. It is
not generated at runtime and does not require external AI, browsing, a third-
party API, or a network connection. Human acceptance is pending until the
Sprint 6A review is completed.

The canonical source is `shared/content/learning/v2/catalog.json`. The sync
script validates that source and writes byte-identical catalog payloads inside
signed snapshot envelopes for FastAPI and Flutter. A release fails if either
snapshot is stale or its SHA-256 digest differs from the canonical catalog.

## Versions and provenance

- API and content-schema version: `2.0.0`
- Catalog version: `learning-studio-catalog-2.0.0`
- Individual content versions: semantic versions stored with each lesson and
  flashcard deck
- Locale: `en-US`
- Author: Security Analyzer project
- Implementation reviewer: Sprint 6A implementation review
- Human review: pending
- Source kind: original educational content
- License: project owned

Content changes require a content-version review. A materially changed lesson
must receive a new lesson version so old progress is not silently treated as
evidence for changed learning content.

## Curriculum map

| Path | Concepts and lessons |
| --- | --- |
| Foundations | phishing basics; social engineering; Risk vs Confidence; safe verification; password/account security; MFA; personal-information safety |
| Detection Skills | suspicious URLs; lookalike domains; urgency/pressure; credential requests; payment scams; delivery scams; QR phishing; email/SMS impersonation; screenshot scams |
| Advanced | domain structure; URL encoding; homoglyphs/IDN; redirect concepts; supply-chain risk; malware vs phishing; network security; incident-response basics |

The catalog contains 24 concepts and 24 complete lessons. Each lesson has a
stable ID, path/order, concepts, accessibility summary, authorship metadata,
at least one meaningful interaction, a Knowledge Check, and a summary or
Remember card. Advanced lessons are intentionally more concise than the core
Foundations and Detection Skills material.

## Anchor lessons

- `social_engineering_basics` proves a typed sequence diagram, red-flag reveal,
  Technical Deep Dive, Try This Skill, Knowledge Check, and text alternative.
- `suspicious_urls` and its adjacent `lookalike_domains` lesson prove URL
  anatomy, destination reasoning, interactive decisions, and safe analyzer
  navigation without making a URL clickable.
- `supply_chain_risk` proves a multi-party trust-flow diagram, historical
  connection hook, Technical Deep Dive, Try This Skill, and quick check.

Human review of lesson clarity, depth, diagram comprehension, and interaction
usefulness remains pending.

## Validation rules

Startup and the synchronization gate reject:

- an unknown field or component type;
- duplicate concept, path, lesson, deck, component, game, or incident IDs;
- missing/orphan concepts and content;
- invalid, missing, or cyclic prerequisites;
- lessons assigned to zero or multiple paths;
- broken internal lesson, flashcard, analyzer, game, or incident references;
- external URLs, unfinished markers, or authored executable code;
- invalid diagram nodes/edges or missing text alternatives;
- duplicate answer IDs or answer authorities that do not reference an option;
- lessons without an interaction, Knowledge Check, and takeaway;
- a stale backend/Flutter snapshot or digest mismatch.

Flutter independently rejects unknown component types and fields before
rendering. The backend remains the authority for scored answers and persisted
progress.

## Content safety and terminology

Examples are synthetic, inert text. They contain no clickable suspicious
destination and do not cause DNS, HTTP, browser, or provider contact. “Low
Risk” is not rewritten as “Safe.” Risk remains separate from confidence.
Lessons distinguish observations from inferences and explain image/OCR limits
without treating visible appearance as identity proof.

Terms use plain language first. Technical Deep Dive components add bounded
detail without making that detail necessary to complete the lesson.

## Progress and privacy

Opening a lesson creates no database record. A signed-in user creates progress
only by answering a scored activity or explicitly completing a lesson. The
server derives correctness from the catalog; the client cannot award itself
points. Completion awards at most 20 XP for the current lesson version, so
replay does not farm XP.

Anonymous answers, reveals, visited lessons, flashcard position, and completion
live only in the in-memory controller. They are cleared at the account boundary
and are never automatically attached to a newly signed-in account. Explicit
transfer is deferred to Sprint 6D.

## Later-sprint boundary

The four Game and four Cyber History entries are typed destination previews
with `upcoming` availability. They are not game sessions, scoring systems,
simulations, animated history scenes, or incident decisions. Those experiences
remain Sprint 6B and 6C work. Weak-concept personalization and explicit
anonymous transfer remain deferred to Sprint 6D/Sprint 7 as approved.

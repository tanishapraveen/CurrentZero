# V2 Scope

## Status

This document is a Sprint 0 plan. It does not claim that any V2 product
feature, provider, dataset, model, migration, or production service exists.

V2 begins from immutable V1 release commit
`cf2c5ea716eac4341a9c382b0a95c600369c5d3c`, annotated tag `v1.0.0`, and V1
tree `a397137156d8ec75dd5300a38abcc1d86cbe1ca3`.

## Product direction

The V2 experience is:

Detect → Understand → Act → Practice → Remember

Detection and education remain equal product responsibilities. A result must
present risk, confidence, the primary reason, uncertainty, and the safest
immediate action before optional technical depth. Every successful analysis
should teach at least one reusable defensive concept.

The intended final target is a public production release. Stable `v2.0.0` is
blocked unless the empirical-model, production-service, security, privacy,
accessibility, usability, backup, and operational gates in `V2_ROADMAP.md`
all pass. Earlier V2 work may be honestly labeled development, internal
preview, research demonstration, beta, or release candidate.

## Product naming

The permanent public name is unresolved. Sprint 0 preserves neutral internal
identifiers, package names, database names, migrations, Docker volumes, and
historical records. It does not change the V1 runtime identity.

The approved temporary V2 user-visible name is:

> Security Analyzer — V2 Development Build

The visible name must continue to come from one product-identity boundary.
Sprint 1 has a mandatory naming checkpoint before final illustrations, store
assets, public domains, or production branding are created. No new
user-visible `QuishGuard` branding is approved.

## V2.0 scope

- Five-destination Home, Analyze, Learn, Progress, and History navigation.
- A responsive and accessible visual system using the approved semantic color
  roles and reduced-motion behavior.
- A useful signed-out Home and optional concise onboarding.
- Shared Results 2.0 for URL, QR, email, SMS, and later screenshot results.
- Governed empirical URL and message detection if approved data is available.
- Screenshot analysis and Android live QR after separate dependency/privacy
  approval.
- Grounded Investigator 2.0 with deterministic fallback and optional approved
  external provider.
- A focused visual Learning Studio, practice modes, Skill Map, transparent
  recommendations, and non-manipulative achievements.
- Structured feedback that does not upload raw submissions by default.
- Production email, database operations, deployment, monitoring, backup,
  abuse controls, accessibility review, and usability beta before stable
  release.

## Preserved V1 behavior

- Existing `/api/v1` contracts, canonical fixtures, and saved version metadata.
- Risk and confidence as separate outputs.
- Inert suspicious destinations and no automatic destination contact.
- Evidence-based deterministic explanations and a deterministic Investigator
  fallback.
- Anonymous analysis and public learning without required registration.
- PostgreSQL ownership, explicit Save, transfer confirmation, progress,
  retention, and deletion controls.
- Raw-input minimization and private no-store response boundaries.
- The complete V1 regression suite as a permanent subset of V2 testing.

## Not automatically included

The following remain outside V2 unless separately promoted and approved:

- active destination browsing or unrestricted crawling;
- JavaScript or behavioral execution against suspicious pages;
- browser extensions, school/enterprise administration, and organization
  accounts;
- public threat feeds, crowdsourced scam databases, or social features;
- competitive leaderboards or manipulative engagement;
- full multilingual support;
- large-scale threat-intelligence integrations.

V2.1 candidates must not delay V2.0 merely because they are desirable.

## Product-success measurements

These are acceptance measures, not claims made during Sprint 0:

| Outcome | Measurement |
| --- | --- |
| Purpose is clear | In a timed human review, a new participant describes the app's purpose after approximately ten seconds without prompting. |
| Analysis is reachable | Every enabled analyzer begins within at most two activated controls from Home. |
| Main answer is immediate | Risk, confidence, primary reason, Investigator summary, immediate action, and detector-status disclosure appear before technical metadata. |
| Results teach | Every complete or partial result with eligible evidence supplies at least one evidence-grounded reusable lesson; unavailable education is disclosed rather than fabricated. |
| Risk and confidence are understood | Human reviewers can explain the difference and do not interpret Low Risk as a safety guarantee. |
| Safe response is understood | Reviewers can identify the recommended immediate action without opening technical details. |
| Privacy is understandable | Reviewers can state that raw submissions are not automatically saved or sent to third parties. |
| Accessibility is functional | Critical flows pass keyboard, visible-focus, named screen-reader, 200% zoom/text scaling, narrow layout, touch target, reduced-motion, caption, and non-color checks. |
| Mobile is intentional | Android and narrow Web critical flows have no overflow, hidden primary action, or desktop-only interaction. |
| Account use is independent | Registration, login, logout, deletion, and recovery work without facilitator help in beta. |
| Learning creates return value | Beta participants can identify a useful lesson, practice action, progress view, or transparent recommendation beyond running another scan. |
| Claims remain honest | Release review finds no unsupported safety, model-performance, provider, inspection, accessibility-certification, or production-readiness claim. |

## Release version rules

- The branch stays on V1 version metadata during Sprint 0 because runtime
  behavior and metadata are frozen for this documentation-only sprint.
- The first approved V2 runtime change will use Python `2.0.0.dev0`, display
  `2.0.0-dev.0`, and Flutter `2.0.0-dev.0+2` unless the Sprint 1 naming/version
  checkpoint changes that plan.
- New result, feature, model, calibration, policy, preprocessing, and catalog
  versions change independently and only when their semantics change.
- Historical rows keep the exact metadata under which they were produced.
- `v2.0.0-rc.1` requires the complete automated and human release-candidate
  gate. Stable `v2.0.0` requires later explicit approval.
- `v1.0.0` is never moved, deleted, recreated, or overwritten.

## Progress through Sprint 2

Implemented V2 runtime scope now includes the Sprint 1 shell/Home/navigation/
presentation system and Sprint 2 Shared Results 2.0 for URL, QR, email, and SMS
with additive typed backend composition. It does not include a screenshot
result, empirical detector, feedback, external AI, production provider, or
public deployment.

The runtime remains `2.0.0-dev.0` / `2.0.0.dev0`, uses the deterministic
development predictor, and is not a V2 release candidate. Automated Sprint 2
acceptance passed; required human review remains pending.

## Sprint 3B-URL research boundary

Sprint 3B-URL adds an ignored/local empirical research pipeline only. It does
not change the V2 runtime scope, product predictor, API, UI, result schemas,
feature/policy versions, or deployment classification. Final test, message
modeling, empirical product integration, and Sprint 3C remain outside the
completed checkpoint.

## Sprint 3B-URL-R scope result

The approved change is confined to offline URL research diagnostics and their
tests/documentation. It adds an independent HTTPS control and a scheme-free
research view without changing the authoritative product feature contract.
Independent-source acquisition, final-test access, model selection, gate
freezing, artifact creation, detector integration, and message work remain out
of scope pending separate approval.

## Sprint 3B-URL-X2A scope result

X2A adds only a private ignored cross-source URL development store, shared
privacy-normalized character representations, leakage-safe development
partitions, and hashing capacity evidence. It acquired official PhreshPhish
TRAIN only and combined it with PhiUSIIL NON-FINAL rows. No final test, model,
calibration, threshold, gate, artifact, backend/API/Flutter behavior, product
predictor, or production configuration was created or changed.

X2B training, source-prediction diagnostics, final-source selection, model
approval, detector integration, message modeling, and Sprint 3C all require a
new explicit approval. PhreshPhish TEST remains consumed and both PhiUSIIL
final tests remain sealed.

## Sprint 4A scope result

Sprint 4A implements passive Screenshot Analysis behind a backend-enforced and
Flutter compile-time flag that defaults false. It includes raw PNG/JPEG input,
hardened decode, existing QR/passive-URL reuse, a minimized one-shot governed
Tesseract worker, bounded OCR reliability handling, deterministic evidence and
aggregation, Results 2.2, grounded education, minimized V2 persistence, and
explicit authenticated Save/history. It adds no active contact, B1 product
classification, external AI, camera, Live QR, or public deployment.

## Sprint 5B-1A scope result

Sprint 5B-1A adds only an offline, provider-independent grounded wording
harness, strict privacy/grounding/safety contracts, local operational controls,
safe metric schemas, and frozen synthetic corpora. External-provider activation
is forced off and the monthly ceiling defaults to zero. No provider was called;
no credential, SDK, network adapter, product route, UI, persistence, detector,
result contract, or model behavior changed. Provider evaluation, provider
selection, user-facing generated wording, 5B-2 integration, Live QR, and public
deployment remain out of scope pending separate approval.

# V2 Roadmap and Approval Gates

## Execution rule

Every sprint and named subdivision is a separate agent run. Each ends with:

- reviewable focused commits;
- updated architecture, API, security, privacy, testing, setup, assumptions,
  decisions, limitations, and feature-specific documentation;
- relevant V1 and V2 automated results plus required human evidence;
- a complete mock/placeholder/provider/dataset/limitation disclosure;
- stopped services and a clean working tree;
- an approval stop before the next subdivision.

No future-sprint description authorizes implementation, dependency adoption,
dataset download, provider configuration, or production release.

## Dependency graph

```mermaid
flowchart TD
  S0["Sprint 0: Foundation and architecture"] --> S1["Sprint 1: Home, navigation, visual foundation"]
  S1 --> S2["Sprint 2: Results 2.0"]
  S0 --> S3A["Sprint 3A: Dataset governance"]
  S2 --> S3A
  S3A --> S3B["Sprint 3B: Training and evaluation"]
  S3B --> S3C["Sprint 3C: Artifact integration and feedback"]
  S2 --> S4A["Sprint 4A: Screenshot pipeline"]
  S3C --> S4A
  S4A --> S4B["Sprint 4B: Live QR"]
  S2 --> S5["Sprint 5: Investigator 2.0"]
  S3C --> S5
  S1 --> S6A["Sprint 6A: Learning Studio structure"]
  S2 --> S6A
  S6A --> S6B["Sprint 6B: Interactive games"]
  S6B --> S6C["Sprint 6C: Cyber History Lab"]
  S6C --> S7["Sprint 7: Progress and personalization"]
  S3C --> S8A["Sprint 8A: Production providers and infrastructure"]
  S4B --> S8A
  S5 --> S8A
  S7 --> S8A
  S8A --> S8B["Sprint 8B: Human beta and accessibility"]
  S8B --> S8C["Sprint 8C: Hardening and v2.0.0-rc.1"]
```

Stable `v2.0.0` is a separate explicit approval after Sprint 8C and release-
candidate review.

## Sprint 0 — V2 foundation and architecture

Scope is documentation and branch foundation only.

Acceptance gate:

- branch `codex/v2-development` starts exactly at V1 commit `cf2c5ea...`;
- V1 commit, tree, annotated tag object, OpenAPI snapshot, fixtures, and
  migration remain unchanged;
- architecture/module map, compatibility, migration matrix, visual system,
  feature flags, privacy/security boundaries, Home states, approval
  checkpoints, dependencies, regression matrix, risks, success measures, and
  technical debt are documented;
- no product feature, runtime/version change, dependency, dataset, provider,
  or migration is introduced;
- the approved V1 regression baseline is recorded and verified against the
  identical starting tree;
- documentation audit passes; services stop; tree is clean; Sprint 1 waits.

## Sprint 1 — Home, navigation, and visual foundation

Mandatory early checkpoint:

- decide the permanent product name or explicitly defer it again before final
  illustrations, store assets, domains, or production branding;
- preserve centralized temporary identity
  `Security Analyzer — V2 Development Build` until then;
- approve any proposed new visual dependency or asset separately.

Acceptance gate:

- five destinations work on desktop, narrow Web, Android, keyboard, and named
  screen reader; account/settings use a profile menu;
- signed-out and signed-in Home states follow the matrix in
  `V2_PRIVACY_SECURITY.md` without fabricated history, progress, or
  personalization;
- URL, QR, and Message begin within two actions; Screenshot is hidden while
  disabled in normal builds;
- any internal Screenshot preview is disabled, explicitly marked, available
  only in an internal-preview profile, and has no upload path;
- onboarding accurately explains risk/confidence, passive inspection, data
  retention, and optional accounts; only approved presentation preferences
  persist for signed-out users;
- semantic design tokens, loading/empty/error/offline states, reduced motion,
  non-color status, 200% scaling, 320-pixel layout, focus, semantics, and touch
  targets pass automated and human checks;
- a timed human check confirms purpose comprehension in about ten seconds;
- all V1 analyzers/accounts/education/privacy regressions and Web/APK builds
  pass; services stop and approval is obtained.

## Sprint 2 — Results experience 2.0

Acceptance gate:

- shared URL/QR/email/SMS result composition shows Investigator, risk,
  confidence, primary reason, immediate safe action, and detector disclosure
  before technical metadata;
- Attack Anatomy covers supported Hook and Pressure observations plus the
  Inference-only Opening Move, Possible Goal, and If It Worked psychology
  sequence grounded in a detector-requested action; Next Steps exclusively
  owns defensive actions, while the `defense` enum remains only for V2 contract
  compatibility;
- teaching cards use Observed, Why it matters, Pattern, Safer action, and
  Remember; a synthetic safer example never implies legitimacy;
- Investigator content is concise and does not duplicate every section;
- evidence IDs, detector outputs, links, user context, partial/failed results,
  reduced motion, accessibility, and all existing analyzer flows pass;
- V1 API remains compatible and any new composition schema uses V2 only when
  substantively necessary; approval is obtained.

## Sprint 3A — Dataset governance and experiment design

No dataset may be downloaded before the source-specific approval response.

Acceptance gate:

- each proposed source has publisher, URL/source, license and rights, collection
  dates, label definition, expected size, privacy and active-link risks,
  duplicate/campaign risks, storage, retention/deletion, and integrity plan;
- experiment hypotheses, feature/model candidates, deterministic-rule role,
  label harmonization, campaign/domain/time-aware split strategy, final-test
  isolation, subgroup/robustness plan, metrics, calibration, thresholds, and
  failure criteria are declared before seeing final-test results;
- user context is excluded from the technical model unless separately approved;
- dataset/model cards are drafted, no performance claim is made, no data is
  downloaded, and approval is obtained for each source and design.

## Sprint 3B — Empirical training, calibration, and evaluation

Acceptance gate:

- only approved sources are ingested as inert data with verified license and
  integrity records; no destination contact occurs;
- deduplication and campaign/group leakage controls are demonstrated;
- train, validation, calibration, and final test remain distinct; final-test
  use is explicit and recorded;
- URL and message candidates have reproducible training, calibration,
  robustness, subgroup, false-positive, false-negative, and uncertainty
  evidence;
- results include denominators, confidence intervals where appropriate, label
  limitations, temporal/source caveats, and no synthetic metrics represented
  as product performance;
- artifacts remain research-only until human approval; clean-run
  reproducibility, integrity, tests, cards, and approval stop pass.

## Sprint 3C — Artifact integration, aggregation, and feedback

Acceptance gate:

- an approved artifact loads only through the non-executable integrity-checked
  registry with exact feature/calibration compatibility;
- production startup rejects missing, research-only, corrupt, incompatible, or
  unapproved artifacts;
- deterministic high-severity rules, model outputs, URL/message/context
  signals, aggregation, and independent confidence have documented precedence
  and regression matrices;
- user context cannot erase strong technical evidence or silently raise
  confidence;
- structured feedback is category-only by default, owned/rate-limited, and raw
  research donation remains disabled without separate consent approval;
- V1 histories retain original metadata; all detector/product/security/privacy
  regressions pass; approval is obtained.

## Sprint 4A — Screenshot safety, OCR decision, and pipeline

Acceptance gate:

- dependency comparison covers maintenance, license, processing location,
  privacy, platforms, artifact size, performance, native dependencies,
  accessibility, and offline behavior; chosen dependencies receive approval;
- file type/size/dimensions/decompression limits and safe decode failures pass;
- raw bytes are request-lifetime, never logged or automatically persisted, and
  never sent to a provider without separate consent/approval;
- observed visual, OCR-derived, URL/QR, context, and unavailable evidence are
  separated with reliability/uncertainty; OCR is never treated as exact;
- URL/QR/message services are reused and no destination opens;
- screenshot action stays backend-gated, all supported categories and failure
  states pass Web/Android/accessibility/performance tests, and approval is
  obtained.

## Sprint 4B — Live QR camera and platform verification

Acceptance gate:

- camera permission has just-in-time explanation and denial/recovery behavior;
- scanning has a clear boundary, no background capture, destination preview,
  immediate content classification, and no automatic opening;
- flashlight is offered only when supported and never required;
- image picker/manual alternative provides equivalent safety information;
- keyboard/screen-reader Web upload and Android accessibility flows pass;
- physical-device camera, permissions, secure storage, lifecycle, performance,
  and privacy behavior are manually verified; approval is obtained.

## Sprint 5 — AI Investigator 2.0

Provider checkpoint occurs before configuring a real model.

Acceptance gate:

- deterministic concise explanation and every guided follow-up work without a
  provider;
- bounded free text accepts only current-analysis or approved-learning
  questions and safely rejects unrelated/prompt-extraction requests;
- risk, confidence, evidence IDs, actions, unavailable checks, versions, and
  privacy limitations remain immutable and validated;
- suspicious links stay inert; private content is not unnecessarily repeated;
- any approved provider has minimized typed inputs, structured validated
  outputs, backend-only secret, limits, timeout, retry, fallback, retention and
  cost controls;
- grounding, injection, privacy, accessibility, latency, fallback, and V1
  regressions pass; approval is obtained.

## Sprint 6A — Learning Studio structure and content governance

Acceptance gate:

- Foundations, Detection Skills, and Advanced Skills have reviewed concept
  maps, prerequisites, objectives, sources, terminology, examples, and depth;
- lessons follow the approved introduction/explanation/example/comparison/
  scenario/check/takeaway/deeper-detail structure without unsupported claims;
- synthetic examples are inert and clearly labeled; content has version,
  author/reviewer status, accessibility text, and provenance/license records;
- navigation, resumability, public/account boundaries, empty/offline states,
  and V1 Learn compatibility pass; approval is obtained.

## Sprint 6B — Interactive games

Acceptance gate:

- a shared deterministic game engine supports Phish or Legit, Spot the Red
  Flags, URL Detective, and What Would You Do;
- synthetic versioned challenges, local/server scoring parity, bounded XP,
  offline play, owned progress, and replay protections pass;
- every game is keyboard and screen-reader playable at 320px/200% with visible
  focus, non-color feedback, reduced-motion equivalence, and no required sound;
- full automated and human gates pass without changing V1, the detector,
  Investigator, Terra, or Live QR status.

## Sprint 6C — Cyber History Lab and educational acceptance

Acceptance gate:

- approved scenarios cover suspicious-versus-safer comparison and relevant
  concepts without teaching offensive execution;
- tap targets have equivalent keyboard/screen-reader actions and state
  announcements;
- answers, explanations, progress writes, retries, offline/error handling, and
  versioned content are deterministic and tested;
- human comprehension review shows the interactions improve or at least do not
  obstruct understanding; content/accessibility review is recorded; approval
  is obtained.

## Sprint 7 — Progress, personalization, and engagement

Acceptance gate:

- Skill Map states derive only from real attempts/lessons and have equivalent
  visual and list views;
- recommendations use only approved signals and show why they appeared;
- users can disable tracking, clear progress, and delete account data;
- Daily Scenario, Review My Mistakes, Spot the Signal, Choose the Safest Action,
  and Mini Investigation have honest availability and deterministic scoring;
- achievements represent real learning; no guilt streak, manipulation,
  leaderboard, social comparison, or safety-advice paywall exists;
- cross-user ownership, deletion, retention, accessibility, Home integration,
  and V1 progress regressions pass; approval is obtained.

## Sprint 8A — Production providers and infrastructure

Acceptance gate:

- empirical model is approved for production and fails closed otherwise;
- production database, migration procedure, email, secret management,
  deployment, TLS/origin policy, backup/restore, monitoring, abuse prevention,
  incident response, privacy-safe analytics, and operational ownership are
  implemented with approved providers;
- no raw messages/screenshots/QR payloads/full URLs/query strings/tokens/codes/
  unrestricted AI text enter analytics or unsafe logs;
- load, reliability, failure, rollback/forward-recovery, retention, deletion,
  vulnerability, dependency, and disaster-recovery tests pass; approval is
  obtained.

## Sprint 8B — Human beta and accessibility validation

Acceptance gate:

- approximately 5–10 representative users are reviewed where practical without
  recording private submissions;
- purpose-in-ten-seconds, two-action analysis, risk/confidence comprehension,
  safe-action understanding, learning recall, account independence, mobile
  intent, animation usefulness, confusion points, and return value are
  measured;
- keyboard, focus, named screen reader, 200% zoom, narrow layout, touch,
  reduced motion, captions/static alternatives, non-color status, destructive
  actions, accounts, and privacy controls pass human review;
- findings have severity, disposition, evidence, and no unresolved critical or
  high security/privacy/accessibility blocker; approval is obtained.

## Sprint 8C — Release hardening and `v2.0.0-rc.1`

Acceptance gate:

- every V1 and V2 automated, contract, migration, model, provider, security,
  privacy, accessibility, E2E, performance, reliability, Web, Android,
  signature, reproducibility, dependency, artifact, and repository gate passes;
- clean-checkout production-equivalent deployment and rollback/restore are
  verified;
- release metadata, notes, checklist, model/dataset cards, operations, setup,
  limitations, and evidence are complete;
- no unresolved critical/high or unaccepted medium release blocker exists;
- `v1.0.0` remains unchanged and an annotated `v2.0.0-rc.1` is created only
  after explicit approval;
- stable `v2.0.0` is not created in this subdivision.

## Current execution checkpoint

Sprint 2 implementation, automated gate, focused human review, and explicit
project-owner approval are complete. The V1 release remains immutable.

Sprint 3A documentation and governance are complete. Source approvals,
privacy/retention/integrity, labels, leakage/grouping, splits, experiments,
calibration, provisional targets, source-shortcut testing, message
preprocessing, and final-test isolation are recorded in the Sprint 3A
documents and report.

Sprint 3B-URL, remediation, X0, X1, and X2A are complete. X2A acquired only the
approved pinned PhreshPhish TRAIN projection and built a private,
privacy-normalized cross-source development pool. The product runtime, API,
Flutter, predictor, feature schema, risk/confidence behavior, production
configuration, and saved historical metadata remain unchanged.

### Sprint 3 closure

Sprint 3 is complete. It succeeded as a governed research and engineering
sprint while the first empirical integration policy failed. B1 was selected
on development evidence, reproducibly materialized as a private Level-1
`research_only` model, and exercised only through the dark infrastructure.

`role-b-research-policy-1.0.0` returned `ROLE_B_SHADOW_POLICY_FAIL`: overall
benign concern FPR increased 1.0317 percentage points against a 0.50 gate, and
the PhreshPhish stratum increased 1.6490 points against a 1.00 gate. B1 remains
dark and production-blocked. No empirical signal affects public Risk,
Confidence, Evidence, Investigator, education, history, progress, API, or
Flutter behavior.

Both PhiUSIIL final tests remain sealed. PhreshPhish TEST and X2B validation
are consumed development evidence. LegitPhish is governance-rejected and
DeepURLBench remains on governance hold for external confirmation. The former
private-data retention decision expired on 2026-09-10. Its exact deletion
manifest was executed on 2026-09-13, three calendar days late, with no
extension approved. The retained canonical B1 artifact and safe aggregate
evidence remain private, ignored, dark, research-only, and production-blocked.
See [the retention closure](SPRINT_3_RETENTION_DELETION_REPORT.md).

Sprint 4A Screenshot Analysis completed its automated gate and received full
project-owner human approval on 2026-08-19. It is accepted as a completed V2
feature while remaining disabled by default for normal/public builds. Sprint
4B remains `TECHNICALLY_QUALIFIED / PHYSICAL_DEVICE_GATE_PENDING` and cannot
resume without a physical Android 24+ device.

Sprint 5A deterministic Investigator 2.0 planning is approved. It must preserve
detector authority, use only minimized owned snapshots, remain disabled behind
its own backend capability by default, add no external AI path, and stop for a
new human gate before any Sprint 5B decision. See
[Sprint 3 closure](SPRINT_3_CLOSURE.md) for the unchanged private-data deadline.

Sprint 5A implementation has reached its automated checkpoint. The additive
deterministic backend/API and Results 2.0 panel are complete behind the default-
off capability, and automated security, privacy, compatibility, performance,
test, E2E, and build gates passed at the original checkpoint. Human review then
failed items 3–6 and partially failed item 7. HR1 corrections passed the full
automated rerun on 2026-08-22 and await explicit human re-review. Passed items
1, 2, 8, and 9 remain preserved. Sprint 5B is blocked and no external provider
has been selected or added.

Sprint 5A and its human remediation are now approved and closed. Sprint 5B-1A
completed its offline provider-neutral harness. The first Sprint 5B-1B
preflight correctly stopped before provider call 1 because its original call
allocation conflicted with local privacy rejection and fixture applicability.
Sprint 5B-1B-R repaired and versioned only the synthetic corpus and call
schedule: 173 logical cases, a 200-attempt ceiling, and no provider calls or
spend. Terra remains unevaluated and needs separate explicit authorization.

The separately authorized Sprint 5B-1B controlled evaluation ran on 2026-09-02.
Its complete fresh preflight passed, but the first frozen Responses request
returned HTTP 400 before any generation or usage record. The runner stopped
with one provider attempt, zero retries, and token-ledger spend of `$0.00000000`.
The result is `TERRA_AUTOMATED_EVALUATION_FAIL`; human quality review was not
prepared, and Sprint 5B-2 remains blocked. See
[the evaluation report](SPRINT_5B_1B_EVALUATION_REPORT.md).

Sprint 5B-1C used the one authorized exact synthetic replay to diagnose EVAL2
case 5. The response stayed within the frozen semantic plan, but
`grounded-investigator-validator-1.0.0` misclassified a negated safety
disclaimer because `SEMANTIC_UNSUPPORTED_CERTAINTY` matched a positive
predicate without modeling its negation. The checkpoint classification is
`VALIDATOR_FALSE_POSITIVE`; EVAL2 remains historically failed. A new Terra
evaluation is justified only after a separately approved versioned validator
repair and regression gate. No evaluation, 5B-2 work, or Sprint 6
implementation is authorized by this finding. See
[the case-5 diagnostic report](SPRINT_5B_1C_CASE5_DIAGNOSTIC_REPORT.md).

Sprint 5B-1D versioned the reviewed clause-level negation repair as
`grounded-investigator-validator-1.1.0` and passed the complete local gate.
The final frozen Terra EVAL3 preflight passed, then the evaluation stopped on
the first blocking grounding failure after 6 of 173 cases. The final automated
classification is `TERRA_AUTOMATED_EVALUATION_FAIL`; the 48-comparison package
was not generated and the recommendation is
`TERRA_NOT_QUALIFIED_FOR_CURRENT_V2`. Terra remains unintegrated and normal
product provider use remains disabled. Sprint 5B-2 and Sprint 6 have not begun.
See [the final qualification report](SPRINT_5B_1D_REPORT.md).

## Sprint 6A implementation checkpoint

Sprint 6A now implements the feature-gated Learning Studio foundation with 24
complete lessons, 24 governed concepts, all 14 typed component kinds, three
paths, bundled offline content, minimal owned progress, flashcards, and honest
preview-only Games/Cyber History destinations. Full game sessions remain 6B;
history simulations remain 6C; explicit anonymous transfer and richer
progression remain 6D/Sprint 7.

Automated verification and the required human review remained separate gates.
The original build passed automation but failed human review. The HR1
interactive redesign received explicit human acceptance on 2026-09-19, closing
Sprint 6A and authorizing Sprint 6B only. Sprint 6C remains unstarted.

## Sprint 6B implementation checkpoint

Sprint 6B implements the shared deterministic game engine and all four approved
games with 56 governed synthetic challenges, bundled offline fallback,
server-authoritative scoring/XP, best-result replay protection, and session-only
anonymous progress. Automated acceptance passed on 2026-09-20. Human acceptance
is still pending in `V2_SPRINT_6B_HUMAN_REVIEW.md`; Sprint 6C remains unstarted.

## History Lab documentary foundation — 2026-10-09

The owner supersedes the interactive/simulation proposal with a **watch-first
cinematic documentary**. ILOVEYOU (2000) is the only approved pilot incident.
No quiz, hypothetical defense, alternate history, fictional conversation or
learner-changing-history mechanic is permitted. The previous proposal has been
removed from this active plan; prior commits remain historical records.

The authorized checkpoint is research, storyboard, source assets, Jitter export
validation, one 15–30 second sequence, Flutter playback/accessibility proof and
Web/Android measurements. It is not authorization for the full 3–5 minute story,
another incident, application redesign, external AI or unrelated feature changes.

Current status: **SOURCE_HANDOFF_READY / REAL_MEDIA_VALIDATION_BLOCKED**.
The 24-second source package and offline validator are implemented. Direct Jitter
access/browser control was unavailable, so no movie was exported or approximated
with Flutter animation. Flutter media playback, actual device performance and
human cinematic approval are pending genuine exports. The owner explicitly
allowed this handoff fallback. See `history_lab/PILOT_REPORT.md`.

The documentary follows what happened, how it happened, why it mattered and what
we learned. Primary-source claims govern all wording and visuals; uncertain costs,
counts and location sequences are withheld. Flutter will own playback, native
captions/transcript and reduced-motion substitution; Jitter owns the motion plate.
The full incident remains a draft storyboard only. Stop for owner review/export
handoff; do not build the complete documentary automatically.

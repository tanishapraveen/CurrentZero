# V2 Architecture Plan

## Status and constraints

This Sprint 0 document describes planned extensions to the V1 monorepo. No
listed V2 module or feature is implemented merely because it appears here.
Sprint 0 does not redesign screens or change runtime behavior.

The architecture preserves thin FastAPI routes, typed service boundaries,
SQLAlchemy repositories, Alembic migrations, Pydantic/OpenAPI contracts,
feature-organized Flutter code, and the governed offline ML package.

## Planned system shape

```mermaid
flowchart TD
  subgraph Client["Flutter Web and Android"]
    Shell["Responsive V2 shell"]
    Design["Semantic design system"]
    Home["Home and onboarding"]
    Analyze["URL, QR, message, screenshot entry"]
    Results["Shared Results 2.0"]
    Learn["Learning Studio and practice"]
    Progress["Progress, Skill Map, recommendations"]
    Clients["Typed V1 and V2 API clients"]
    Vault["Existing Web cookie / native secure-session boundary"]
    Shell --> Home
    Shell --> Analyze
    Shell --> Learn
    Shell --> Progress
    Design --> Shell
    Analyze --> Results
    Home --> Clients
    Results --> Clients
    Learn --> Clients
    Progress --> Clients
    Vault --> Clients
  end

  subgraph API["FastAPI"]
    V1["Frozen-compatible /api/v1 routes"]
    V2["Substantively new /api/v2 routes"]
    Composition["Experience composition: immutable detector output to teaching structures"]
    Existing["Existing URL, QR, message, education, account, ownership services"]
    Screenshot["Planned screenshot orchestration"]
    Feedback["Planned structured feedback and consent"]
    Recommend["Planned transparent recommendations"]
    Adapters["Approved mail, OCR, AI, analytics provider ports"]
    V1 --> Existing
    V2 --> Composition
    V2 --> Screenshot
    V2 --> Feedback
    V2 --> Recommend
    Composition --> Existing
    Screenshot --> Existing
    Screenshot --> Adapters
    Composition --> Adapters
  end

  subgraph Detection["Authoritative detection boundary"]
    Features["Feature extraction"]
    Predictor["Replaceable deterministic or approved empirical predictor"]
    Calibration["Independent calibration"]
    Confidence["Evidence quality and coverage confidence"]
    Evidence["Deterministic evidence and result builder"]
    Features --> Predictor --> Calibration
    Features --> Confidence
    Calibration --> Evidence
    Confidence --> Evidence
  end

  subgraph Persistence["PostgreSQL authority"]
    Repositories["Transaction-scoped repositories"]
    V1Tables["Existing V1 accounts, sessions, analyses, attempts, progress, tokens, transfers, limits, audits"]
    V2Tables["Planned additive V2 preferences, feedback, consent, practice and recommendation data"]
    Migrations["Append-only Alembic history"]
    Repositories --> V1Tables
    Repositories --> V2Tables
    Migrations --> V1Tables
    Migrations --> V2Tables
  end

  subgraph ML["Offline governed ML"]
    Sources["Approved governed source adapters"]
    Splits["Leakage-safe train / validation / calibration / final test"]
    Evaluation["Calibration, robustness, subgroup and error analysis"]
    Registry["Integrity-checked research / approved / production registry"]
    Sources --> Splits --> Evaluation --> Registry
  end

  Clients --> V1
  Clients --> V2
  Existing --> Detection
  Existing --> Repositories
  Feedback --> Repositories
  Recommend --> Repositories
  Registry --> Predictor
```

AI, OCR, presentation, user context, and feedback cannot alter a completed
detector result. No external provider belongs in the classification decision.

## V1 module map

| V1 component | V2 treatment | Planned connection |
| --- | --- | --- |
| `analysis/url/*` | Reuse directly; extend only under new feature/model versions | Authoritative URL normalization, features, evidence, prediction interface, calibration, confidence, and result construction |
| `analysis/qr/*` | Reuse directly | File/live-camera frames enter the same safe decoder and decoded URLs reuse the URL service |
| `analysis/message/*` | Reuse and extend | Preserve URL extraction/evidence; add empirically governed content features and aggregation without letting wording alone prove phishing |
| `schemas.py` | Preserve V1 types; add separate V2 schemas for breaking shapes | V2 composition references immutable V1 analysis fields and evidence IDs |
| `education/*` | Reuse grounding, catalog, fallback, checks, and references; extend schemas | Attack Anatomy, safer examples, guided follow-ups, and new lessons remain evidence/catalog grounded |
| `accounts/*` | Reuse directly | Existing authentication, CSRF, hashing, recovery, deletion, audit, and rate-limiting controls remain authoritative |
| `ownership/*` | Reuse directly; extend for new minimized result kinds | Every private analysis, feedback, attempt, and recommendation verifies ownership |
| `persistence/*` | Reuse repositories and transaction boundary; add repositories additively | No reset or V1-table rewrite |
| `modeling/*` | Reuse artifact integrity and inference interfaces; replace only the predictor artifact after approval | Research artifacts cannot become production-approved through configuration alone |
| `ml/src/*` | Reuse pipeline mechanics; extend governed sources, evaluation, robustness, and message training | Offline only; never train at API startup |
| Flutter `core/network/*` | Reuse and extend | Separate typed V1/V2 clients share secure platform transport |
| Flutter session vault | Reuse directly | Browser credentials remain HttpOnly; native credentials remain in secure storage |
| Flutter analyzer controllers/data/domain | Reuse directly | Unified Analyze navigation and Results 2.0 wrap working features rather than rewrite them |
| Flutter analyzer result widgets | Extract shared primitives incrementally | Preserve inert URLs, risk/confidence separation, loading/error states, and semantics |
| Flutter education experience | Decompose and extend | Investigator summary, teaching, evidence, Knowledge Check, and Today You Learned become shared sections |
| `AppTheme` / `AppColors` | Extend into design-system modules | Central authority for semantic tokens; no scattered feature palettes |
| OpenAPI/fixtures/audit/E2E scripts | Reuse and extend | V1 snapshots remain permanent; V2 checks add coverage rather than replace V1 checks |
| Fixture provider | Retain for deterministic tests only | Never replace real analyzers in user-facing V2 builds |
| Deterministic development predictor | Retain for labeled development/research fallback; replace for production classification | Stable V2 is blocked until an empirical artifact is approved |
| Mailpit | Retain only for development/testing | Production mail uses a separately approved provider adapter |

## Planned repository extensions

Exact paths are proposals and require their implementing sprint approval:

- Flutter: `core/design_system`, `core/navigation`, `features/home`,
  `features/onboarding`, `features/shared_results`, `features/screenshot`,
  `features/practice`, and `features/progress`.
- FastAPI: `api/v2`, `experience`, `feedback`, `recommendations`, and
  `analysis/screenshot`, with provider implementations under explicit adapter
  boundaries rather than domain services.
- ML: governed empirical source descriptors, message feature/training modules,
  robustness evaluation, and approval-aware registry metadata.
- Shared: `openapi/v2.json`, V2 canonical fixtures, reviewed learning content,
  and asset/license manifests.

## Design-system architecture

Sprint 1 should extend the existing centralized theme into semantic layers:

| Token group | Planned roles |
| --- | --- |
| Canvas and surfaces | black canvas; base, raised, inset, interactive, and disabled dark surfaces |
| Text | primary, secondary, muted, disabled, inverse, and link text |
| Blue | primary action, navigation, link, structural trust, and selected navigation |
| Pink | Investigator, learning personality, explanatory visuals, and selected lesson accents |
| Green | Low Risk, protective evidence, correct answer, completion, and progress |
| Yellow | Caution, uncertainty, reminder, learning highlight, educational selection, and daily challenge |
| Coral/red | High Risk, destructive warning/action, and critical error |
| Borders | subtle, strong, selected, status-specific, and destructive borders |
| Focus | high-contrast focus ring independent of hover and selection |
| Disabled | explicit surface, border, icon, and text roles that remain readable |
| Overlays | scrim, modal barrier, tooltip, and narrowly bounded glow roles |
| Gradients | named, soft, low-area hero or education gradients; no rainbow gradient and no status encoded only by a gradient |
| Motion | instant, fast, standard, and explanatory durations with named curves and interruption behavior |
| Reduced motion | no required autoplay; remove translation/scale and decorative glow; use immediate state changes or short fades while preserving all information |

Widgets consume semantic roles rather than choosing a raw accent. Bright
colors are accents, not card-by-card backgrounds. Every state also has text,
icon, shape, or semantic identification. Sprint 0 adds no font, illustration,
animation, or third-party visual dependency.

## Architecture invariants

- V1 services remain callable and regression tested.
- Routes stay thin; composition and provider logic live in typed services.
- Provider adapters receive minimized typed payloads and no Flutter secret.
- Disabled backend capabilities fail closed with typed unavailable responses.
- Screenshot and QR processing never opens a decoded destination.
- User context remains separately labeled and cannot erase strong technical
  evidence or silently raise confidence.
- Raw submissions are request-lifetime by default.
- Every stored private record has an owner, retention rule, and deletion path.
- Historical result metadata is immutable.
- Full-page features must work without color, motion, mouse input, or a
  particular viewport size.

## Implemented through Sprint 2

Sprint 1 implemented the responsive shell, semantic design system, Home,
navigation, onboarding/presentation preferences, and shared analyzer entry.
Sprint 2 implements Shared Results 2.0 for URL, QR, email, and SMS plus the
backend `experience` composition boundary.

The implemented backend path is thin route → existing ownership dependency →
trusted minimized snapshot → deterministic composition service → grounding,
provenance, privacy, and duplication governance → typed V2 response. The
service reuses V1 detector/education authorities and never invokes detection.

The implemented Flutter path is analyzer response → thin safe-fact adapter →
immutable Layer A plus typed V2 gateway/controller → optional Layer B → one
shared result view. Layer B cannot delay, hide, or mutate Layer A. No planned
Sprint 3A+ dataset, empirical model, screenshot, feedback, external provider,
or persistence module is implemented by this status update.

## Sprint 3A offline research design

Sprint 3A adds documentation, not runtime modules. A future Sprint 3B
implementation must preserve this offline flow:

```mermaid
flowchart LR
  Approval["Source-specific human approval"] --> Manifest["Immutable source and rights manifest"]
  Manifest --> Inert["Ignored local inert bytes"]
  Inert --> Adapter["Bounded source adapter and privacy transform"]
  Adapter --> Groups["Cross-source leakage components"]
  Groups --> Split["Train / validation / calibration / sealed final test"]
  Split --> Candidates["Transparent bounded candidates"]
  Candidates --> Calibration["Held calibration"]
  Calibration --> Freeze["Frozen model, thresholds, criteria, and digests"]
  Freeze --> Approval2["Final-test unseal approval"]
  Approval2 --> Evaluation["One experiment-level final evaluation"]
  Evaluation --> Research["Research-only artifact and cards"]
  Research -. separate later gate .-> Runtime["Product integration"]
```

The application backend, API, Flutter client, PostgreSQL data, and historical
analysis metadata are outside this pipeline. Research records make no network
request and never enter normal API startup. Pipeline correctness, empirical
performance, product behavior, and production readiness remain separate
claims.

## Sprint 3B-URL-X2A implemented offline architecture

```mermaid
flowchart LR
  Phi["PhiUSIIL NON-FINAL adapter"] --> Shared["Shared application parser + url-lexical-1.0.0 + url-text-normalized-1.0.0"]
  Phresh["Pinned PhreshPhish TRAIN sparse adapter"] --> Shared
  Shared --> Private["Ignored privacy-normalized SQLite rows"]
  Private --> Graph["Exact / normalized / template / near-duplicate graph"]
  Graph --> Domain["Cautious domain partition units"]
  Domain --> Split["70% train / 15% validation / 15% calibration"]
  Private --> Representations["2 domain modes x 3 suffix modes"]
  Representations --> Capacity["3-5 character hash capacity at 2^18 / 2^19 / 2^20"]
  Capacity --> Stop["X2A stop: no matrix or model training"]
  Split --> Stop
```

`url_text_normalization.py` owns the shared privacy-safe text contract;
`x2a_dataset.py` owns bounded source-independent row construction and the
private schema; `x2a_leakage.py` owns hierarchical relationships and partition
isolation; `character_hashing.py` owns deterministic n-gram hashing/capacity;
`x2a_analysis.py` owns safe aggregate concentration, privacy, balance, and
capacity reports; `scripts/phreshphish_x2a.py` is the governed orchestration
boundary. Source adapters may map identifiers, labels, dates, and targets but
cannot fork the shared transform.

This architecture is offline and excluded from application startup. It does
not change FastAPI, Flutter, PostgreSQL application data, the product predictor,
or historical result metadata.

## Sprint 5B-1B-R offline provider qualification

```mermaid
flowchart LR
  Frozen["Frozen synthetic analysis fixtures"] --> Eligibility["Evidence + intent eligibility"]
  Eligibility -->|eligible| Plan["Deterministic Investigator plan"]
  Eligibility -->|insufficient evidence| Local["Deterministic-only local result"]
  Plan --> Guard["Question privacy and applicability guard"]
  Guard -->|rejected| LocalReject["Local rejection; no provider attempt"]
  Guard -->|accepted| Projection["Allowlisted privacy projection"]
  Projection --> Qualified["Frozen provider-qualified logical case"]
  Qualified -. "separate future approval required" .-> Provider["OpenAI / gpt-5.6-terra"]
  Provider -.-> Validator["Strict schema + grounding + safety validator"]
  Validator -->|valid| Wording["Optional grounded wording"]
  Validator -->|any failure| Fallback["Unchanged Sprint 5A deterministic answer"]
  Fake["Local fake-provider output corpus"] --> Validator
```

The repaired offline qualification module validates corpus hashes and all
provider-bound projections, but contains no network, SDK, credential, product
route, or runtime feature path. `ENABLE_EXTERNAL_AI_PROVIDER=false` remains the
normal product authority.

## Sprint 6A Learning Studio implementation

```mermaid
flowchart TD
  Source["shared/content/learning/v2/catalog.json\ncanonical reviewed content"]
  Sync["scripts/sync_learning_catalog.py\nstrict validation plus SHA-256"]
  BackSnap["backend catalog.v2.snapshot.json"]
  FlutterSnap["Flutter catalog.v2.snapshot.json"]
  Catalog["LearningCatalogService\nvalidated public catalog"]
  Public["GET catalog / content\npublic cache plus ETag"]
  UI["Flutter Learning Studio\nLearn, paths, lessons, flashcards, previews"]
  Typed["Strict Dart catalog models\n14 component renderers"]
  Fallback["Bundled offline gateway"]
  Controller["LearningStudioController\nsession state plus deterministic next lesson"]
  Private["GET progress / POST events\nprivate no-store, ownership plus CSRF/bearer"]
  Service["LearningProgressService\nserver answer authority plus bounded XP"]
  Repo["LearningProgressRepository"]
  DB["PostgreSQL\nactivity progress plus concept evidence"]

  Source --> Sync --> BackSnap --> Catalog --> Public --> Typed --> UI
  Sync --> FlutterSnap --> Fallback --> Typed
  UI --> Controller --> Private --> Service --> Repo --> DB
  Controller -. "anonymous session only; no request" .-> UI
```

The Flutter controller lives for the application session so anonymous lesson
state survives route changes but not app termination. An account-state boundary
clears that anonymous state and loads only owned server progress; it never
replays anonymous events. Catalog failure selects the generated bundled
snapshot, while progress failure leaves lessons usable and reports that only
synchronization is unavailable.

The public V2 catalog is additive. The six V1 Learn topics and V1 progress
records remain behind their original API and enum. A server-side adapter maps
those fixed V1 concepts into the V2 registry only while composing an owned V2
progress summary.

## Sprint 6A-HR1 anchor presentation overlay

```mermaid
flowchart LR
  Catalog["Validated catalog and 24 lesson bodies"] --> Route["Learning Studio route"]
  Route -->|three approved anchor IDs| Plans["AnchorLessonPlan\n8 typed stages per anchor"]
  Plans --> Player["AnchorLessonPlayer\none stage at a time"]
  Motion["Learning motion layer\nstage, reveal, attention"] --> Player
  Demos["Finite four-beat visual stories\nevent, influence, consequence, defense"] --> Player
  Player --> State["Choice and scene state\nfeedback plus gated Continue"]
  Route -->|remaining 21 IDs| Existing["Existing typed catalog renderer"]
  Preferences["Reduced-motion and responsive context"] --> Motion
  Preferences --> Player
```

HR1 is deliberately a Flutter presentation overlay. It does not alter the
shared catalog, catalog digest, API contracts, progress records, backend
services, or V1 adapter. The three anchor plans establish a human-review quality
bar before any propagation to the remaining 21 lessons. Animations are finite,
replayable, and immediately resolve to their final state under reduced motion.
They model an interaction and its consequence rather than merely moving labels:
each story uses an illustrated person with changing expression or posture,
natural device surfaces, nearby action captions, and a four-step progress strip.
The Social scene shows pressure narrowing choices and a pause restoring them;
the URL scene shows familiarity drawing a credential toward a different site's
form before the owner check stops the handoff; the Supply-Chain scene shows a
trusted update entering a computer, triggering visible harm, and spreading
through one supplier relationship. Lesson sound infrastructure was removed
after human review; the overlay has no audio dependency or sound control.

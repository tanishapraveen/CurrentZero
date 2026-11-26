# Architecture

## Guided detector learning correction — 2026-10-14

`guided_changes.dart` constructs bounded click choices from the original local
URL/message. `ResultInputComparison` displays an inert preview and sends only
content-changing choices through its existing gateways; visual-only changes do
not send requests. Request sequencing ignores stale completions. Missing image
originals use explicit teaching examples without comparison scores.

Investigator recognition and ranking now have distinct renderers. Lesson
selection matches concrete evidence IDs to existing shipped lessons before broad
concept fallback. Knowledge Check fallback is a reserved general teaching item,
not fabricated evidence; its recap appears before the question and it is graded
by the normal owned backend service. No detector or provider pipeline changes.


## Shared detector clarity and comparison — 2026-10-14

`ResultComparisonScope` supplies the existing URL and message gateways to the
shared results view. `ResultInputComparison` holds a route-local working copy,
submits the edit through the typed API client, then compares real evidence IDs
and risk/confidence separately. It never changes the original detector result.
Image and historical results use an explicit pasted-text baseline instead of
reconstructing unavailable raw input. The analyzer picker uses the Home palette.

Backend `education/evidence_questions.py` selects reviewed questions for an
explained evidence ID. Answers are reconstructed and graded server-side through
the existing education service. Investigator plain-language adapters affect only
the deterministic educational response, not the detector or grounding rules.
The product display name is Cyber Investigator; API route names remain stable.


## History Lab documentary foundation — 2026-10-09

`shared/content/history_lab/iloveyou_2000` contains the source-only claim ledger,
24-second timeline, seven SVG components, six storyboard keyframes and an inert
static reviewer. `scripts/validate_history_pilot.py` validates evidence bindings,
scope restrictions, timings, safe local SVGs and transcript parity offline.
There is no runtime media asset or Flutter player integration yet.

The intended path is storyboard/vector sources -> Jitter -> validated Lottie or
video -> a distinct Flutter documentary player with native captions and static
reduced-motion equivalents. No game engine, quiz or alternate outcome belongs
in this feature. The detailed design and unpassed media gates are in
`history_lab/PIPELINE_AND_PLAYER.md`. No other architecture or schema changed.

## Approved story product path — 2026-10-09

The main entrypoint `lib/main.dart` constructs the existing remote-plus-bundled
Learning Studio gateway. `LearningStudioPage` routes Games to
`LearningGamePlayPage`, which selects `DetailedDecisionStory` for all eight
approved IDs. The bank uses `BankStoryScene`; the other seven use `EnsembleScene`.
Only a terminal choice reaches the game engine and `LearningStudioController`;
account saves continue through the existing HTTP gateway, CSRF/ownership checks,
server-authoritative catalog scoring and PostgreSQL. No new storage path exists.
Anonymous play is session-only. The bundled fallback supplies content, never
pretend account saves. The standalone review gallery is not the product entrypoint.

This rollout verifies and builds the already-wired product path; it introduces no
runtime, catalog, API or database changes. History Lab remains planning-only.

## Decision-story motion corrections — 2026-10-09

`DetailedDecisionStory` uses `ensemble_motion.dart` for scene-specific durations.
`EnsemblePainter` consumes its deterministic poses; the courtyard's seated legs
and bounded torso lean preserve fixed bone lengths and rigid phone grip.
The painter supplies grounded scenery and angled devices. Accessible message
text remains in `EnsembleScene`; catalog-owned terminal IDs still drive scoring.
The versioned copy-only catalog revision does not change this data flow.

## Detailed game scenes — 2026-10-03

`LearningGamePlayPage` retains challenge state through answer evaluation and
passes catalog-owned choices to `SpotRedFlagScene`. Two approved IDs keep the
pilot renderer; ten IDs route to `DetailedSpotScene`. Its `spot_scene_plans`
module supplies setting, direct definitions and orientation. Its device frames,
paper/sticker layers and inspectable controls remain native Flutter widgets;
decorative painters never contain clue text. The existing engine and backend
catalog remain authoritative for answers, points and progress.

Only Spot content advances to `1.2.0`. The controller filters current completion
by content version, while preserving older records. No migration, new network
service, external destination, storage mechanism or detector change is required.
See `V2_GAMES_BATCH_1.md` for the review boundary and verification evidence.

## Learning closure presentation — 2026-10-03

`LearningStudioPage` routes approved prototype/anchor IDs to their unchanged
players and the other 17 IDs to `ClosureLessonPlayer`. Typed `lesson_plans`
provide teaching chapters; `lesson_workshops` provide distinct local activities;
`lesson_scenes` provides bounded visual consequences using the existing fixed
character renderer. The final `LearningComponentView` uses the canonical
Knowledge Check and current `LearningStudioController`/gateway for scoring and
explicit completion. No guided activity sends personal data or network traffic.

Catalog snapshots retain their existing schema. Revised lesson versions are
`1.1.0`, and current progress/resume is filtered by `(activity_id, content_version)`.
Old owned records remain stored. There is no migration or anonymous transfer.

## V2 Sprint 0 planning boundary

V2 development branches directly from immutable `v1.0.0`. Sprint 0 introduces
no runtime architecture change; the existing diagrams below remain the
implemented V1 authority. Planned V2 modules, direct-reuse/extension/replacement
decisions, design-system layers, provider ports, and invariants are documented
in `V2_ARCHITECTURE.md`. API/database compatibility is documented in
`V2_COMPATIBILITY.md`, and gated sequencing is documented in `V2_ROADMAP.md`.

The permanent public product name remains undecided. Stable neutral package,
database, migration, Docker, and historical identifiers are not branding
surfaces and will not be renamed for V2.

## Sprint 5 account and ownership runtime

The account-enabled runtime keeps credential delivery explicit by transport.
Browser Dart never receives the Web session or anonymous credential: the
browser manages HttpOnly cookies and Dart retains only the session-bound CSRF
token in memory. Android calls the native routes and keeps opaque credentials
behind `NativeSessionVault` and the pinned secure-storage plugin. A native
Authorization header takes the native path and never falls back to Web cookies.

```mermaid
flowchart TB
  subgraph Flutter["Flutter Web and Android"]
    UI["Account, History, Progress, Settings UI"] --> Controller["AccountController"]
    Results["Analysis Results + explicit Save"] --> Controller
    Controller --> Gateway["HttpAccountGateway"]
    Gateway --> Client["AnalysisApiClient"]
    WebClient["Web BrowserClient with credentials"] --> Client
    NativeVault["NativeSessionVault"] --> SecurePort["SecureStore interface"]
    SecurePort --> Plugin["flutter_secure_storage 10.3.1"]
    NativeVault --> Gateway
  end

  subgraph FastAPI["FastAPI account-enabled runtime"]
    Client --> AccountRoutes["accounts/api.py: explicit Web/native routes"]
    Client --> AnalysisRoutes["main.py: URL, QR, message routes"]
    Client --> OwnershipRoutes["ownership/api.py: Save, transfer, history, progress"]
    Client --> EducationRoutes["education/api.py: Investigator and Knowledge Check"]
    AccountRoutes --> AccountService["AccountService"]
    AccountRoutes --> RateLimiter["PostgreSQL fixed-window limiter"]
    AccountService --> Mailer["MailProvider → local Mailpit"]
    AnalysisRoutes --> Detector["Existing passive analysis services"]
    Detector --> OwnershipService["OwnershipService + minimized snapshot builder"]
    OwnershipRoutes --> OwnershipService
    EducationRoutes --> OwnershipService
    EducationRoutes --> Learning["Grounded education services"]
  end

  subgraph Persistence["PostgreSQL 17 authority"]
    AccountService --> Repositories["Transaction-scoped repositories"]
    RateLimiter --> Repositories
    OwnershipService --> Repositories
    Learning --> Repositories
    Repositories --> Tables["users, sessions, analyses, attempts, progress,<br/>account tokens, transfer operations, rate windows, audit events"]
    Migration["Alembic migration"] --> Tables
    Retention["Bounded retention cleanup"] --> Tables
  end
```

Analysis rows use exactly one of three database-enforced ownership states:
anonymous-session temporary, authenticated-session temporary, or saved user.
An authenticated session can save only its own temporary row. Saved history is
then available to any valid session for that user. Transfer validates both the
authenticated session and the still-active anonymous session, shows an
unselected preview, hashes its idempotency key, and moves only selected rows in
one transaction.

## Sprint 5 persistence foundation

Sprint 5 introduces one PostgreSQL authority through SQLAlchemy 2 and Alembic.
The FastAPI application constructs the database boundary only when the account
system is enabled; account-disabled development remains usable without fake
authentication secrets or a database fallback.

```mermaid
flowchart LR
    API["FastAPI services"] --> DB["Database transaction boundary"]
    DB --> Repos["Transaction-scoped repositories"]
    Repos --> Models["SQLAlchemy records"]
    Models --> PG["PostgreSQL 17"]
    Migration["Alembic migration"] --> PG
    Runner["Disposable integration-test runner"] --> Migration
    Runner --> PG
```

The `analyses` table has three mutually exclusive owner columns: anonymous
session, authenticated session, or saved user. PostgreSQL enforces exactly one
with `ck_analyses_exactly_one_owner`; temporary records require an expiry and
saved records require a save timestamp with no expiry. Repository checks are an
additional authorization layer, not a substitute for these constraints.

## Repository boundaries

- `frontend/`: Flutter Web and Android application.
- `backend/`: FastAPI HTTP API and application services.
- `ml/`: Versioned feature, predictor, calibration, evaluation, and registry
  boundaries.
- `shared/`: Canonical cross-client contracts and fixtures.
- `docs/`: Product and engineering documentation.
- `scripts/`: Platform-neutral verification entry points where practical.

## Sprint 1 request flow

1. Flutter validates that the form is nonblank and submits JSON over HTTP.
2. FastAPI validates the versioned request without contacting the destination.
3. The development provider builds a deterministic, visibly disclosed result.
4. Pydantic serializes the response against the authoritative schema.
5. Handwritten immutable Dart DTOs parse every enum exhaustively.
6. Flutter renders the destination as inert text and displays limitations.

```mermaid
flowchart TB
  subgraph Flutter["Flutter Web and Android — frontend/"]
    Main["Bootstrap<br/>lib/main.dart"] --> App["Application shell<br/>lib/app.dart"]
    Identity["Product identity<br/>core/config/product_identity.dart"] --> App
    Theme["Accessible theme<br/>core/theme/app_theme.dart"] --> App
    App --> UI["Flutter UI<br/>url_analysis_page.dart"]
    UI --> Controller["Presentation state<br/>url_analysis_controller.dart"]
    Controller --> Client["Typed API client<br/>url_analysis_api.dart"]
    Models["Immutable result DTOs<br/>analysis_models.dart"] --> Controller
    Models --> Client
  end

  subgraph Backend["FastAPI service — backend/"]
    Client -->|"POST /api/v1/analyses/url"| API["FastAPI<br/>main.py"]
    Config["Typed safety settings<br/>config.py"] --> API
    Logging["Privacy-safe logging<br/>logging_config.py"] --> API
    Schemas["Versioned Pydantic contracts<br/>schemas.py"] --> API
    API --> Provider["Fixture provider<br/>services.py"]
    Provider --> Builder["Result builder<br/>deterministic construction in services.py"]
    Schemas --> Builder
    Builder --> Response["Versioned AnalysisResult response"]
  end

  Response --> Client

  subgraph Shared["Cross-client contracts — shared/"]
    OpenAPI["OpenAPI snapshot<br/>openapi/v1.json"]
    Fixtures["Canonical JSON fixtures<br/>fixtures/*.json"]
  end

  Schemas --> OpenAPI
  Schemas --> Fixtures
  OpenAPI -.->|contract validation| Client
  Fixtures -.->|backend and Dart tests| Models

  subgraph Verification["Verification and project boundaries"]
    BackendTests["Backend tests<br/>backend/tests/"]
    FlutterTests["Dart/widget/E2E tests<br/>frontend/test/ + integration_test/"]
    Export["OpenAPI exporter<br/>scripts/export_openapi.py"]
    E2E["Browser-flow runner<br/>scripts/run_web_e2e.py"]
    ML["Future model boundary<br/>ml/README.md"]
    Docs["Engineering records<br/>docs/"]
  end

  Export --> OpenAPI
  E2E -.->|starts and drives| UI
  E2E -.->|starts| API
  BackendTests -.->|verify| API
  FlutterTests -.->|verify| UI
  ML -.->|Sprint 2+ predictor boundary| Provider
  Docs -.->|documents| App
  Docs -.->|documents| API
```

The vertical request path is therefore: **Flutter UI → typed API client →
FastAPI → fixture provider → result builder → response**. The response returns
through the same typed client before the controller updates the UI. Dashed
connections in the diagram are build-time, test-time, or documentation
relationships rather than runtime calls.

## Analysis boundary evolution

The passive pipeline separates validation/normalization, feature extraction,
feature-vector construction, prediction, calibration, deterministic evidence,
confidence, and result building. QR and message analysis must call the URL
service rather than duplicate it.

Sprint 5 adds the PostgreSQL account/ownership boundary shown above. It does not
change the passive detector stages or permit persistence of raw analysis input.

## Sprint 2 passive URL pipeline

The backend now implements the previously reserved boundary as independent
components under `backend/src/security_analyzer_v1/analysis/url/`:

```mermaid
flowchart LR
  Request["Validated URL request"] --> Normalize["normalization.py"]
  Normalize --> Extract["features.py"]
  Extract --> Vector["vector.py"]
  Vector --> Predict["predictor.py"]
  Predict --> Calibrate["calibration.py"]
  Extract --> Evidence["evidence.py"]
  Extract --> Confidence["confidence.py"]
  Evidence --> Confidence
  Calibrate --> Builder["result_builder.py"]
  Evidence --> Builder
  Confidence --> Builder
  Builder --> Result["Versioned AnalysisResult"]
  Service["service.py orchestration"] -.-> Normalize
```

The predictor receives only the numeric versioned vector. The confidence
calculator does not receive the risk output. Evidence generation cannot alter
classification, and the result builder only assembles completed artifacts.

## Sprint 2 Flutter result boundary

The typed Dart client parses the real passive result before presentation state
can expose it to the page. The page renders risk and confidence independently,
then renders suspicious evidence, protective evidence, unavailable checks,
uncertainty, the recommended action, scope/finality notices, and version
metadata. URLs and observed values are text-only; the result view creates no
destination link or launch action.

```mermaid
flowchart LR
  API["Passive FastAPI response"] --> DTO["Exhaustive Dart DTO parser"]
  DTO --> State["URL analysis controller state"]
  State --> Summary["Separate risk and confidence cards"]
  State --> Evidence["Structured evidence sections"]
  State --> Scope["Passive scope and finality notices"]
  State --> Action["Recommended action and versions"]
```

## Sprint 3 QR backend flow

```mermaid
flowchart LR
  Input["Bounded JSON/base64 QR input"] --> Limit["Early ASGI body limit"]
  Limit --> Decode["Pillow validation + QR-only ZXing decode"]
  Decode --> Classify["Safe content classification"]
  Classify -->|"URL or conservative schemeless URL"| URL["Existing passive URL service"]
  Classify -->|"Non-URL"| NoScore["Content result without URL score"]
  URL --> Builder["QR response builder"]
  NoScore --> Builder
  Builder --> Response["Typed QR response; no decoded payload"]
```

The QR classifier calls the existing URL normalizer to decide whether a
schemeless payload is URL-like. It does not maintain a second domain parser or
feature pipeline. Decoded content is request-lifetime data and no QR action is
executed.

## Sprint 3 message backend flow

```mermaid
flowchart LR
  Input["Bounded email or SMS text + optional metadata"] --> Limit["Early ASGI body limit"]
  Limit --> Technical["TechnicalMessageInput without user context"]
  Technical --> Extract["Linear URL extraction"]
  Extract --> URL["Existing passive URL service"]
  Technical --> Evidence["Deterministic message evidence"]
  URL --> Evidence
  Evidence --> Risk["Development decision table"]
  Evidence --> Confidence["Independent confidence calculator"]
  Risk --> Builder["Message result builder"]
  Confidence --> Builder
  Context["Optional user context"] -.->|"builder only; cannot change risk"| Builder
  Builder --> Response["Typed MessageAnalysisResult"]
```

The scanner and evidence generator retain message content only for the bounded
request lifetime. URL sub-analyses preserve textual occurrence order and reuse
the passive URL pipeline unchanged. Public evidence contains safe categories,
counts, and evidence IDs rather than message excerpts. The technical decision
table receives no user context, and the result builder represents context as a
separate caution after technical risk and confidence are complete.

## Sprint 3 Flutter analysis workspace

```mermaid
flowchart TB
  Shell["Responsive analyzer workspace"] --> URLUI["URL feature"]
  Shell --> QRUI["QR feature"]
  Shell --> MessageUI["Email/SMS feature"]
  URLUI --> URLController["URL controller"]
  QRUI --> QRController["QR picker + controller"]
  MessageUI --> MessageController["Message controller"]
  URLController --> Client["Shared typed HTTP client"]
  QRController --> Client
  MessageController --> Client
  Client --> FastAPI["FastAPI /api/v1/analyses/*"]
  FastAPI --> DTO["Exhaustive typed response models"]
  DTO --> Results["Shared structured Results UI"]
  Results --> URLUI
  Results --> QRUI
  Results --> MessageUI
```

The workspace switches between feature pages rather than retaining off-screen
forms. QR selection uses the platform picker abstraction, keeps a bounded
in-memory preview until submission, then best-effort clears the application
byte buffer. Message forms clear the body and optional private fields after a
successful response. QR URL and message URL sub-results reuse the same result
renderer as direct URL analysis; suspicious destinations are never link
widgets or launch actions.

## Sprint 4 temporary ownership boundary

```mermaid
flowchart LR
  Client["Typed Flutter API client"] -->|"analysis request + optional in-memory session"| API["FastAPI analyzer"]
  API --> Minimize["Allowlisted structured-result minimizer"]
  Minimize --> Store["Bounded in-memory FIFO reference store"]
  Session["256-bit opaque temporary session"] --> Digest["SHA-256 owner digest"]
  Digest --> Store
  Store -->|"same session digest + analysis ID only"| Education["Sprint 4 education services"]
  Other["Missing, expired, evicted, or other session"] -.->|"same not-found outcome"| Education
```

The client holds the temporary token only in memory. The store holds its digest
and a serialized immutable snapshot containing risk, confidence, safe evidence
text and IDs, unavailable checks, uncertainty, approved actions, input type,
and version metadata. Raw messages, QR bytes or payloads, full URLs, query
values, fragments, evidence observed values, and user context text are not
copied into this store. Fixed expiration and FIFO eviction are protected by a
process-local lock; restart intentionally clears every reference.

## Sprint 4 catalog relationships

```mermaid
flowchart LR
  Evidence["Trusted evidence + educational concept"] --> Concept["Versioned concept definition"]
  Concept --> Explanation["Plain-language explanation + safe action"]
  Concept --> Check["Deterministic Knowledge Check template"]
  Concept --> Topic["Required Learn topic reference"]
  Evidence --> Learned["Today You Learned selection"]
  Topic --> Practice["Optional safe practice item"]
```

The catalog is parsed through Pydantic during application startup. It contains
all seven currently supported concepts and exactly the six approved V1 Learn
topics. Detector evidence selects a concept only when both its concept ID and
evidence category are eligible; the catalog never enters feature extraction,
prediction, calibration, evidence generation, risk, or confidence.

Catalog updates must change the explicit catalog version, keep examples on
IANA documentation domains or synthetic text, retain at least three unique
answer options, and update affected fixtures and Dart models. Before review,
run catalog validation, all concept/topic relationship tests, privacy/link
scans, OpenAPI/fixture regeneration, backend tests, and Flutter tests. An
unpinned or runtime-downloaded catalog is not accepted.

## Sprint 4 deterministic Investigator

```mermaid
flowchart LR
  Result["Trusted minimized analysis snapshot"] --> Risk["Risk explanation"]
  Result --> Confidence["Separate confidence explanation"]
  Result --> Findings["Bounded evidence selection"]
  Catalog["Validated education catalog"] --> Findings
  Result --> Limits["Uncertainty + unavailable checks"]
  Result --> Action["Detector-owned recommended action"]
  Risk --> Builder["Deterministic Investigator builder"]
  Confidence --> Builder
  Findings --> Builder
  Limits --> Builder
  Action --> Builder
  Builder --> Report["Versioned grounded report"]
```

`education/investigator.py` receives only a `TrustedAnalysisSnapshot`, never a
raw URL, message, QR image, decoded QR payload, or context text. It copies the
detector's risk, confidence, recommended action, and analysis versions without
alteration. Evidence explanations are limited to three suspicious findings,
one informational finding, and one genuinely observed protective finding.
Each selected finding must match its catalog concept and eligible evidence
category or report construction fails closed.

When an external provider is disabled, this deterministic report is the normal
Investigator experience, not an error path. Its typed metadata records
`provider_mode=deterministic`, `grounding_status=not_required`, and
`fallback_reason=provider_disabled`; provider-failure fallback behavior is a
separate boundary added later in Sprint 4.

## Sprint 4 optional provider grounding boundary

```mermaid
flowchart LR
  Snapshot["Trusted minimized snapshot"] --> Baseline["Deterministic report"]
  Baseline --> Reduce["IDs + enums only"]
  Reduce --> Provider["Optional external provider interface"]
  Provider --> Parse["Strict selection schema"]
  Parse --> Validate["Grounding validator"]
  Baseline --> Validate
  Validate -->|"all claims match"| Controlled["Server-rendered external-mode report"]
  Provider -.->|"timeout / unavailable / exception"| Fallback["Typed deterministic fallback"]
  Parse -.->|"malformed"| Fallback
  Validate -.->|"ungrounded / unsafe"| Fallback
  Baseline --> Fallback
```

The external boundary accepts and returns identifiers and authoritative enums,
not free-form evidence or action text. The provider may select among known
claims, but the server renders the final copy from the deterministic report.
Risk, confidence, action ID, evidence references, uncertainty references, and
required report sections are validated before external mode can be reported as
grounded. Output order is ignored and the server restores canonical order.

Calls have a configurable timeout capped at 30 seconds. Only timeout and typed
temporary-unavailability failures may retry, at most once. Malformed output,
grounding failures, unsafe claims, and unexpected exceptions do not retry.

## Sprint 4 analysis-derived learning services

```mermaid
flowchart LR
  Snapshot["Trusted minimized snapshot"] --> Select["Eligible evidence selector"]
  Catalog["Validated concept catalog"] --> Select
  Select --> Check["One deterministic Knowledge Check"]
  Request["Check ID + selected answer ID"] --> Rebuild["Reconstruct authoritative check"]
  Snapshot --> Rebuild
  Catalog --> Rebuild
  Rebuild --> Answer["Correctness + catalog explanation"]
  Select --> Today["Up to three distinct learned concepts"]
  Catalog --> Today
```

The selector prefers suspicious evidence, then informational evidence, then
protective evidence. Within each group it uses explicit catalog priority and
stable result order. User-provided evidence is excluded, and any non-user
evidence whose category is not eligible for its declared concept fails closed.
The check and Today summary return catalog-controlled text and known evidence
IDs only; evidence prose and raw submission data are not copied.

Answer evaluation is stateless. The server recreates the check from the owned
snapshot and current versioned catalog, verifies both submitted IDs, and only
then returns correctness and the authoritative explanation. No client-supplied
correct answer, evidence set, concept, or explanation enters the service.

## Sprint 4 education API boundary

```mermaid
flowchart TB
  Client["Temporary-session client"] -->|"analysis ID + session header"| Lookup["Owned snapshot dependency"]
  Lookup --> Investigator["Investigator coordinator"]
  Lookup --> Check["Knowledge Check service"]
  Lookup --> Today["Today You Learned service<br/>explained concepts only"]
  Lookup -.->|"missing / cross-session / expired / evicted"| Same404["One analysis-not-available response"]
  Catalog["Public versioned catalog"] --> LearnList["Learn topic list"]
  Catalog --> LearnDetail["Learn topic detail"]
```

Private education routes share one dependency that combines the UUID path
reference with the temporary-session header before returning a snapshot. The
route functions receive no raw analyzer input. Dynamic analysis-reference path
segments are replaced with `{analysis_id}` before structured request logging.

Private responses are non-storable and vary by temporary session. Static Learn
responses are independent of analysis/session state and may be cached publicly
for one hour; missing topic responses have a short one-minute public cache.

## Sprint 4 Flutter education experience

```mermaid
flowchart TB
  URL["URL result"] --> Entry["AI Investigator entry card"]
  QR["QR result — outer analysis reference"] --> Entry
  Message["Message result — outer analysis reference"] --> Entry
  Entry --> Controller["EducationController"]
  Controller --> Gateway["Typed EducationGateway"]
  Gateway --> Client["Shared AnalysisApiClient"]
  Client -->|"analysis reference + in-memory temporary session"| API["Private education API"]
  API --> Report["Grounded Investigator report"]
  API --> Check["Knowledge Check"]
  API --> Today["Today You Learned"]
  Report --> Guided["Guided, non-chat UI"]
  Check --> Answer["Submit check ID + selected answer ID"]
  Answer --> Feedback["Backend-authoritative feedback"]
  Today --> Guided
```

The result pages never send raw URLs, QR payloads, or message bodies to the
education endpoints. QR and message pages deliberately use their outer
analysis reference; nested URL analyses are evidence within that owned result,
not separately exposed temporary records. Risk and confidence are rendered in
separate cards, provider fallback is disclosed in neutral language, and the UI
offers retryable missing/expired-reference errors. Reduced-motion users receive
a static loading status, while answer controls retain keyboard and semantic
selection behavior.

## Sprint 4 public Learn boundary

```mermaid
flowchart LR
  Nav["Flutter Learn destination"] --> Page["Responsive LearnPage"]
  Page --> Controller["LearnController"]
  Controller --> Gateway["Typed public LearnGateway"]
  Gateway -->|"GET without temporary-session header"| PublicAPI["Public Learn API"]
  PublicAPI --> Catalog["Validated six-topic catalog"]
  Catalog --> List["Topic summaries"]
  Catalog --> Detail["Lesson + optional practice"]
  Detail --> Page
```

Public Learn intentionally does not reuse the private education request method.
The API client has a dedicated public GET path that omits the in-memory
temporary-session token. On narrow screens the topic list navigates to a lesson
with an explicit back action; on wider screens the list and lesson appear side
by side. Practice feedback is local to the public, versioned catalog content
and is not recorded as account progress. Evidence-grounded Knowledge Checks
from owned analyses are recorded for authenticated users in Sprint 5.

## Sprint 6 research pipeline boundary

Sprint 6 adds an offline scientific pipeline without changing the public
analysis API or Flutter result contract. The ML package depends on the backend's
authoritative passive URL feature implementation; the backend production
runtime does not depend on scikit-learn, NumPy, SciPy, joblib, narwhals, or
threadpoolctl.

```mermaid
flowchart TD
  Config["ml/config.py + synthetic_pipeline.toml"] --> Pipeline["ml/pipeline.py orchestration"]
  Fixture["fixtures/synthetic manifest + JSONL"] --> Data["ml/data.py strict ingestion"]
  BackendURL["backend URL normalization + lexical features"] --> Data
  Contract["backend url/vector.py authoritative 26-feature contract"] --> Data
  Data --> Split["ml/splits.py relationship-aware four-way split"]
  Split --> Train["ml/training.py train-only candidates + validation-only selection"]
  Metrics["ml/metrics.py shared binary calculations"] --> Train
  Train --> Calibrate["ml/calibration.py held-out sigmoid"]
  Split --> Calibrate
  Frozen["fixed thresholds + frozen evaluation config"] --> Evaluate["ml/evaluation.py one-time final test"]
  Calibrate --> Evaluate
  Split --> Evaluate
  RunState["ml/run_state.py operational consumption record"] --> Evaluate
  Evaluate --> Package["ml/packaging.py canonical research_only package"]
  Train --> Package
  Calibrate --> Package
  Json["backend modeling/json_io.py canonical + duplicate-safe JSON"] --> Package
  Package --> Artifact["manifest + model + calibration + evaluation JSON"]
  Pipeline --> Scientific["scientific reports + reproducibility manifest"]
  Pipeline --> Operational["operational final-test state; digest-excluded"]
```

The split boundary is mechanically isolated:

```mermaid
flowchart LR
  Records["40 inert authored records"] --> Components["Union related group, mutation, duplicate, domain identities"]
  Components --> TrainSplit["Train 16"]
  Components --> ValidationSplit["Validation 8"]
  Components --> CalibrationSplit["Calibration 8"]
  Components --> TestSplit["Final test 8"]
  TrainSplit --> Fit["Fit scaler + candidates"]
  ValidationSplit --> Select["Freeze candidate via declared rule"]
  Fit --> Select
  Select --> Cal["Fit sigmoid"]
  CalibrationSplit --> Cal
  Cal --> Freeze["Freeze model, calibration, thresholds, evaluation"]
  Freeze --> Once["Explicit one-time evaluation"]
  TestSplit --> Once
```

## Sprint 6 artifact runtime and production gate

```mermaid
flowchart TD
  Settings["typed Settings: artifact root/path/expected digest"] --> Factory["modeling/factory.py"]
  Factory --> Registry["modeling/artifacts.py LocalArtifactRegistry"]
  Registry --> Bounds["root, traversal, symlink, file and package size checks"]
  Bounds --> Manifest["manifest digest before referenced files"]
  Manifest --> Schemas["strict typed schemas; unknown/duplicate/nonfinite rejected"]
  Schemas --> Digests["all referenced digests + exact file set"]
  Digests --> Approval{"verified production approval?"}
  Approval -->|"research_only"| Blocked["Production startup fails closed"]
  Approval -->|"ordinary relabel attempt"| Blocked
  Approval -->|"future separately reviewed record"| Runtime["dependency-light JSON runtime"]
  Runtime --> Predictor["modeling/inference.py transparent logistic predictor"]
  Runtime --> Calibrator["artifact sigmoid risk calibrator"]
  Predictor --> URLService["PassiveUrlAnalysisService"]
  Calibrator --> URLService
  URLService --> Evidence["deterministic evidence remains authoritative"]
  URLService --> Result["existing result builder and versioned response"]
```

Sprint 6 always takes the blocked branch: packaging hardcodes
`research_only`, and the production loader has no human-approval verifier.
Internal coefficient terms are bounded diagnostics only and do not feed the
evidence builder or Flutter UI.

## Sprint 6 major module map

```mermaid
flowchart LR
  subgraph Backend["backend/security_analyzer_v1"]
    URLModules["analysis/url: normalization, features, vector, predictor, calibration, result_builder, service"]
    JsonIO["modeling/json_io"]
    Artifacts["modeling/artifacts"]
    Inference["modeling/inference"]
    FactoryModule["modeling/factory"]
    AppConfig["config + main"]
  end
  subgraph ML["ml/security_analyzer_v1_ml"]
    MLConfig["config"]
    MLData["data"]
    MLSplits["splits"]
    MLMetrics["metrics"]
    MLTraining["training"]
    MLCalibration["calibration"]
    MLEvaluation["evaluation"]
    MLRunState["run_state"]
    MLPackaging["packaging"]
    MLPipeline["pipeline"]
  end
  subgraph Shared["shared"]
    FeatureFixture["url_feature_vector_contract.json"]
  end
  URLModules --> MLData
  URLModules --> FeatureFixture
  FeatureFixture --> MLData
  JsonIO --> MLPackaging
  Artifacts --> MLPackaging
  MLConfig --> MLPipeline
  MLData --> MLSplits --> MLTraining --> MLCalibration --> MLEvaluation --> MLPackaging
  MLMetrics --> MLTraining
  MLMetrics --> MLEvaluation
  MLRunState --> MLEvaluation
  MLPipeline --> MLPackaging
  AppConfig --> FactoryModule --> Artifacts --> Inference --> URLModules
```

## Sprint 7 release-verification architecture

Sprint 7 adds no production runtime tier. Release tooling remains separate from
API startup and uses only bounded synthetic/reserved-domain inputs.

```mermaid
flowchart TB
  Source["Versioned monorepo source and exact locks"]
  Config["Typed development, testing, research, production gates"]
  API["FastAPI passive services"]
  Flutter["Flutter typed client and UI"]
  DB["Loopback PostgreSQL 17.10"]
  Mail["Loopback Mailpit 1.30.6"]
  Tests["Backend, ML, Flutter, contract, security suites"]
  E2E["Local browser critical-flow runner"]
  Recovery["Synthetic retention and backup/restore drill"]
  Bench["Bounded performance runners"]
  Audit["Version, dependency, history, Gradle, artifact audits"]
  Builds["Flutter Web release and Android debug APK"]
  Human["Human accessibility and manual acceptance gate"]
  Tag["Annotated v1.0.0 tag"]

  Source --> Config --> API
  Source --> Flutter
  API --> DB
  API --> Mail
  Source --> Tests
  Tests --> API
  Tests --> Flutter
  Flutter --> E2E --> API
  DB --> Recovery
  API --> Bench
  Flutter --> Bench
  Source --> Audit
  Source --> Builds
  Tests --> Human
  E2E --> Human
  Recovery --> Human
  Bench --> Human
  Audit --> Human
  Builds --> Human
  Human -->|"only after every row passes or is explicitly accepted"| Tag
```

Production is intentionally not a reachable classification branch: the
development predictor and every Sprint 6 artifact fail the approval gate. The
tag node becomes reachable only after the completed human gate and the final
technical/isolated-copy verification.

## Focused pre-RC correction flow

The correction adds no new runtime tier and no destination contact. Flutter
keeps presentation, typed transport, and detector-owned result data separate;
FastAPI keeps message extraction, decision policy, grounding, and persistence
behind thin routes.

```mermaid
flowchart TD
  AccountUI["Flutter account Form and signed-out confirmation"]
  ResultUI["Flutter first-viewport result and teaching sections"]
  TypedClient["Typed credentialed API client"]
  FastAPI["FastAPI /api/v1 routes"]
  Accounts["Account service, Argon2id, sessions, CSRF"]
  Message["Message indicators and sender-context boundary"]
  Policy["Deterministic message decision policy 1.1.0"]
  Education["Evidence snapshot and deterministic Investigator 1.1.1"]
  Postgres["PostgreSQL ownership and saved history"]
  Mailpit["Mailpit development verification/reset delivery"]

  AccountUI --> TypedClient
  ResultUI --> TypedClient
  TypedClient --> FastAPI
  FastAPI --> Accounts --> Postgres
  Accounts --> Mailpit
  FastAPI --> Message --> Policy
  Policy --> Education
  Education --> ResultUI
  Policy --> Postgres
```

The browser path uses `127.0.0.1` consistently for Flutter and FastAPI. Web
sessions remain HttpOnly host cookies with explicit credentialed CORS and CSRF
headers; no bearer credential is exposed to Flutter Web. The Investigator can
explain only evidence IDs captured in the trusted result snapshot and cannot
alter Risk, Confidence, or recommended actions.

## V2 Sprint 6B Interactive Games architecture

```mermaid
flowchart TD
  Source["Governed synthetic games.json"] --> Sync["Digest and snapshot synchronizer"]
  Sync --> BackendSnapshot["Validated FastAPI game snapshot"]
  Sync --> FlutterSnapshot["Bundled Flutter offline snapshot"]
  BackendSnapshot --> PublicAPI["Public cacheable game catalog routes"]
  PublicAPI --> TypedClient["Typed Learning Studio API client"]
  FlutterSnapshot --> Fallback["Validated offline fallback"]
  TypedClient --> Controller["Learning Studio controller"]
  Fallback --> Controller
  Controller --> Engine["Shared deterministic game engine"]
  Engine --> Phish["Phish or Legit"]
  Engine --> Flags["Spot the Red Flags"]
  Engine --> URL["URL Detective"]
  Engine --> Action["What Would You Do"]
  Engine --> ProgressAPI["Owned CSRF-protected progress event"]
  ProgressAPI --> Authority["Server catalog answer and XP authority"]
  Authority --> PostgreSQL["Best owned result and concept evidence"]
```

The local engine provides immediate educational feedback and offline play; it
does not create authoritative account progress. Authenticated persistence is
accepted only after the backend re-evaluates identifiers against its own
validated snapshot. Anonymous progress stays in the current Flutter session.

Sprint 6B-HR1 adds two deliberately different visual systems on top of this
shared authority:

```mermaid
flowchart LR
  Lessons["21 non-anchor lessons"] --> Story["Authored human-centered visual story"]
  Story --> Beats["Arrival -> effect -> take control"]
  Beats --> Existing["Governed lesson activities and checks"]

  Timer["Phish or Legit 75-second rapid clock"] --> Engine
  Spots["Phone / computer / poster clue scenes"] --> Engine
  Decisions["Narrative person-and-environment scene"] --> First["Opening choice"]
  First --> Consequence["Visible consequence"]
  Consequence --> FollowUp["Follow-up choice"]
  FollowUp --> Terminal["SUCCESS or THIS PATH FAILED"]
  Terminal --> Engine
  Engine --> Server["Server validates terminal option ID"]
```

Lesson visuals reuse only low-level motion, color, and accessibility
primitives; game scenes have separate higher-level renderers so they do not
look like lesson slides. All figures, environments, device screens, paths, and
confetti are Flutter-native drawings. Reduced-motion mode resolves each scene
to its informative final state without sound or a motion-only dependency.

## V2 Sprint 2 shared result architecture

```mermaid
flowchart TD
  URL["URL analyzer"] --> Adapter["Typed safe detector adapter"]
  QR["QR analyzer"] --> Adapter
  Email["Email analyzer"] --> Adapter
  SMS["SMS analyzer"] --> Adapter
  Adapter --> LayerA["Layer A: immutable detector result"]
  Adapter --> Controller["ResultExperienceController"]
  Controller --> Client["Typed result-experience gateway"]
  Client --> Route["POST /api/v2/analyses/{analysis_id}/result-experience"]
  Route --> Ownership["Existing session, CSRF, and opaque ownership check"]
  Ownership --> Snapshot["Trusted minimized analysis snapshot"]
  Snapshot --> Service["Deterministic ResultExperienceService"]
  Catalog["Reviewed education catalog"] --> Service
  Governance["Grounding, provenance, duplication, and privacy governance"] --> Service
  Service --> Schema["result-experience-2.1.0"]
  Schema --> Client
  Client --> LayerB["Layer B: optional educational composition"]
  LayerA --> Shared["Shared ResultExperienceView"]
  LayerB --> Shared
  Failure["Layer B loading, expiry, or failure"] -.-> LayerA
```

The backend package contains `schemas.py`, `catalog.py`, `governance.py`,
`service.py`, and thin `api.py`. Flutter contains typed domain models, a data
gateway, an application controller, and the shared presentation view. The
analyzer adapters may expose only already-returned safe facts; they do not
extract features, create evidence, change risk/confidence, or retain raw
submissions.

The loaded view orders Investigator, Risk, Confidence, Primary Reason,
Immediate Safe Action, and development-model disclosure before deeper content.
Layer A renders immediately and independently, so education cannot become a
classification dependency.
# Sprint 3C-A dark empirical URL path

The normal deterministic analysis path remains authoritative. When the
backend-only `ENABLE_EMPIRICAL_PREDICTOR` flag is enabled in a non-production
research environment, the returned `AnalysisResult` is built first and then
passed through an observation-only wrapper:

```mermaid
flowchart TD
    R["URL request"] --> D["Passive deterministic URL service"]
    D --> A["Authoritative AnalysisResult"]
    R --> P["url-text-normalized-1.0.0"]
    P --> H["url-character-hashing-1.0.0"]
    H --> S["Versioned research-only scorer and probability-domain calibration"]
    S --> E["Internal EmpiricalResearchSignal"]
    A --> B["role-b-research-policy-1.0.0"]
    E --> B
    B --> X["Privacy-safe diagnostic sink / discarded decision"]
    A --> O["Unchanged API response, education, snapshots, and persistence"]
```

`backend.analysis.url.empirical_preprocessing` is the one canonical pure
implementation. ML code imports/re-exports it; backend code never imports the
ML package or scikit-learn/SciPy. The artifact loader accepts only fixed,
non-executable, explicitly versioned research data. No empirical signal is included in public
schemas, history, temporary snapshots, Investigator input, or Knowledge Check
generation.

# Sprint 3C-B1M-R reconstruction boundary

`ml.security_analyzer_v1_ml.x2b_reconstruction` contains explicit frozen
scikit-learn factories, a synthetic native-dtype probe, probability-domain
calibration helpers, and a pre-training database gate. It does not contain a
training/materialization entry point.

```mermaid
flowchart TD
    P["Committed B1 reconstruction protocol"] --> I["File byte count + SHA-256"]
    I --> R["SQLite mode=ro, immutable=1, query_only=ON"]
    R --> S["Canonical schema + metadata fingerprint"]
    S --> C["Partition / source / class aggregate counts"]
    C --> H["Recheck file identity + SHA-256"]
    H --> G["Future B1M training-field gate"]
    G -. "requires new approval" .-> T["Two deterministic reconstruction runs"]
    T --> A["Non-executable artifact schema v2"]
    A --> L["Existing dark research loader"]
    L --> O["Discarded internal observation only"]
```

Runtime inference distinguishes `linear_decision_score`,
`uncalibrated_probability`, and `calibrated_probability` internally. The
operating threshold is compared only with the uncalibrated probability. The
global calibrator also receives the uncalibrated probability directly, matching
the committed X2B implementation. This internal change does not alter public
API schemas or deterministic detector behavior.

# Sprint 3C-B1M private reconstruction architecture

```mermaid
flowchart TD
    P["Frozen B1M-R protocol"] --> G["Read-only SQLite integrity gate"]
    G --> A["Independent Run A: partial_fit x 3 epochs"]
    G --> B["Independent Run B: partial_fit x 3 epochs"]
    A --> PA["Calibration + aggregate parity + package A"]
    B --> PB["Calibration + aggregate parity + package B"]
    PA --> I["Byte-for-byte reproducibility gate"]
    PB --> I
    I --> C["Ignored canonical five-file B1 package"]
    C --> L["Strict validated research artifact loader"]
    L --> R["Float32 sparse scorer + float64 calibrator"]
    R --> D["Dark EmpiricalResearchSignal"]
    D --> Q["Role-B research policy"]
    Q --> X["Discarded internal diagnostic"]
    X --> U["Unchanged public deterministic AnalysisResult"]
```

`ml.security_analyzer_v1_ml.b1_materialization` performs the approved private
preflight, streaming reconstruction, calibration, metric comparison, package
writing, safe parity-reference construction, and independent-run comparison.
`scripts/b1_materialize.py` exposes only Run A, Run B, and finalize operations.
`scripts/benchmark_b1_runtime.py` reports aggregate inert-fixture timing and
memory. Normal API startup still performs no training and does not load B1.

# Sprint 3C-B offline shadow architecture

```mermaid
flowchart TD
    P["Frozen protocol + 148 inert cases"] --> G["Truth-table, privacy, artifact, and parity gates"]
    G --> L["One validated immutable B1 service"]
    L --> A["Authored URLs: full passive service + dark wrapper"]
    L --> V["Private validation: read-only one-pass adapter"]
    V --> R["Vector-only deterministic reconstruction"]
    V --> B["Privacy-normalized B1 scoring"]
    R --> Q["Frozen Role-B policy"]
    B --> Q
    Q --> M["In-memory aggregate metrics"]
    A --> E["Public-result identity gate"]
    M --> O["Privacy-checked aggregate report"]
    E --> U["Unchanged public product"]
    O -. "no API, Flutter, startup, or production path" .-> U
```

The adapter never reconstructs a raw URL. Private claims are limited to exact
vector-encoded deterministic risk/confidence semantics; inert authored URLs
separately cover full live-service and public-result parity.

# Sprint 4A screenshot architecture

Screenshot Analysis is an additive V2, passive-only pipeline. The public flag
remains off; an explicitly configured local development process may enable it.

```mermaid
flowchart TD
    F["Flutter /analyze/screenshot"] --> C["Typed raw-byte API client"]
    C --> A["FastAPI V2 route + ownership, CSRF, rate and capacity gates"]
    A --> I["8 MiB stream cap + hardened Pillow decode"]
    I --> Q["Existing ZXing-C++ QR extraction"]
    I --> P["Canonical bounded grayscale PGM"]
    P --> B["Narrow local OCR broker"]
    B --> T["One-shot pinned Tesseract 5.5.3 container"]
    T --> O["Bounded TSV parser + OCR reliability policy"]
    Q --> U["Existing passive URL analyzer"]
    O --> V["Shared VisibleTextSignalEngine"]
    O --> U
    U --> D["Deterministic screenshot precedence policy"]
    V --> D
    D --> S["Minimized trusted screenshot snapshot"]
    S --> R["Screenshot Results 2.2 + grounded education"]
    S --> H["Explicit authenticated V2 Save / history"]
```

FastAPI cannot choose the image, command, arguments, mounts, network, resource
limits, paths, environment, language, or model used by the OCR worker. The
broker accepts only a version, canonical PGM byte count, PGM bytes, and an
opaque request token. The trusted broker fixes the immutable image digest and
starts a new network-none, read-only, non-root container for every request.
Admission is bounded to two active workers and four waiting requests.

# Sprint 5A Investigator 2.0 architecture

Investigator 2.0 is an additive, deterministic explanation layer inside Results
2.0. It never participates in detector classification and cannot mutate Risk,
Confidence, evidence, analyzer versions, or saved snapshots.

```mermaid
flowchart TD
    R["Owned trusted analysis snapshot"] --> C["investigator-context-2.0.0 minimizer"]
    C --> I["Server-authoritative intent and applicability resolver"]
    I --> P["Typed InvestigatorResponsePlanV2"]
    P --> G["Grounding validator"]
    G --> E["Reviewed deterministic catalogs and renderer"]
    E --> V["Final structural and prose-safety validator"]
    V --> A["One bounded answer plus 3–5 applicable follow-ups"]
    G -->|"validation failure"| F["Existing static deterministic Investigator"]
    F --> A
    F -->|"fallback failure"| U["Investigator panel unavailable; detector Result remains"]
```

The backend capability is authoritative. `ENABLE_INVESTIGATOR_V2` defaults
false and is independent of both historical `ENABLE_AI_INVESTIGATOR` and any
future external-provider boundary. The Flutter compile flag can hide the panel
but cannot make disabled backend routes available.

The V2 package separates context minimization, strict schemas, catalog content,
intent selection, request admission/rate limits, plan construction, grounding,
rendering, fallback service, and thin API routes. Flutter mirrors the public
schemas through a typed gateway/controller and renders one current answer, not
a transcript. Neither side contains a provider client or general chat loop.

## Sprint 5A-HR1 response placement and detector boundaries

The Flutter controller retains the active question and serializes response
requests. A depth selection queues regeneration for that same question; the
latest selection supersedes older queued work, and sequence/depth validation
prevents a late response from replacing the selected answer. The prior valid
answer remains until a successful replacement. Presentation places the single
loading/completion region and resulting answer immediately after the controls
that initiated it, in logical reading order, without moving focus.

Insufficient-evidence results bypass normal Investigator questions and show a
bounded explanation while leaving detector cards visible. This is a UI
boundary only: Investigator context, grounding, classification authority, and
default-off flags are unchanged.

Screenshot OCR uses the shared message URL extractor in an explicit
`include_bare_domains` mode. Valid independent URL evidence flows through the
existing passive URL analyzer even when surrounding-language semantics are
unsupported; the screenshot result is partial and language interpretation is
unavailable. Message analysis keeps the narrower default mode. Delivery scam
evidence is owned by the deterministic message evidence/policy pipeline, never
by Investigator wording.

# Sprint 5B-1A offline grounded-AI boundary

Sprint 5B-1A adds a provider-independent wording harness without connecting it
to product routes or any external service. The already validated deterministic
plan remains the only authority for claims and actions.

```mermaid
flowchart TD
    D["Detector result — unchanged"] --> C["Minimized InvestigatorContextV2"]
    C --> I["Server intent and applicability resolution"]
    I --> P["Validated InvestigatorResponsePlanV2"]
    P --> X["Catalog-only privacy projection"]
    X --> Q["GroundedInvestigatorRequestV1"]
    Q --> H["Provider-neutral harness"]
    H --> F["Scripted in-memory fake provider"]
    F --> S["Strict generation parser"]
    S --> G["ID, grounding, immutability, and semantic safety validator"]
    G -->|"all gates pass"| W["Optional validated wording"]
    H -->|"disabled, limited, timeout, refusal, or failure"| B["Sprint 5A deterministic answer"]
    G -->|"any validation failure"| B
```

The `grounded_ai` package separates reviewed provider catalogs, strict schemas,
privacy/question controls, prompt compartments, fake-provider protocol,
token/rate/cost/concurrency/circuit controls, safe operational events, frozen
corpus loading, predeclared evaluation math, and orchestration. It contains no
provider SDK, socket client, credential field, product route, or persistence
adapter. `ENABLE_EXTERNAL_AI_PROVIDER=false` is both the default and a forced
pre-call configuration gate during 5B-1A.

## Detailed decision stories (2026-10-04)

`LearningGamePlayPage` selects the six new IDs through `decisionStoryPlans`.
`DetailedDecisionStory` controls finite motion and two-step choices;
`DecisionScenePainter` composes the selected setting/action with the joint-based
`paintStoryActor`. Actor identity is a fixed plan property, not an outcome effect.
The approved two pilot IDs still use `BranchingDecisionStory` unchanged.

Only the terminal outcome ID goes back to the existing game engine/controller
for scoring and optional authenticated persistence. Visual plans neither score
answers nor send network traffic. Catalog schemas, ownership and progress APIs
remain unchanged. See `V2_GAMES_BATCH_2.md` for verification and limitations.

### Approved bank motion and remaining ensemble (2026-10-07)

The current product renderer supersedes the preceding prototype selection:
`LearningGamePlayPage -> DetailedDecisionStory -> BankStoryScene` for the approved
bank story, or `EnsembleScene` for the other seven. The ensemble combines explicit
`StoryBeat` content, a separately drawn `EnsemblePainter` setting, accessible native
device text and `WalkPhonePainter` with immutable `WalkPhoneAppearance`. Motion is
controlled by the existing finite story controller; scoring remains in the
existing game engine. `decision_story_preview.dart` is a backend-free visual
review entrypoint using the same catalog/components, not a persistence substitute.
See `V2_DECISION_STORIES_ENSEMBLE.md` for scope and pending human review.

## Narrated History Lab platform integration — 2026-10-10

`LearningStudioPage` links to `/learn/history`. `AppRoute` recognizes this
library and its film subpath; `AppShell` renders `HistoryLabPage` directly under
the existing Learning Studio gate, independent of catalog/account availability.
The `/history` saved-analysis feature is separate and unchanged.

`HistoryLabPage -> NarratedFilmPlayer -> NarratedManifest + bundled MP4` is the
entire media path. The preview entry point wraps that same player. Normal and
reduced-motion movies contain the same narration packets; captions read the
video's position. Route visibility and lifecycle pause playback, and disposal
releases the decoder. No API, provider, new schema, migration or progress write
is added. `bundle-approved-film.mjs` validates retained export hashes before
copying media and can check the product bundle without altering it.
Only the History Lab body uses a stable subtree key across the shell's responsive
rail layout, preventing decoder recreation when the window changes size.

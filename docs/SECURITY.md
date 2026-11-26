# Security

## Release-blocker corrections — 2026-10-18

The shared saved-result viewer adds a client-side owner-change guard; server-side
ownership, cookie scoping and CSRF remain mandatory and unchanged. Browser tests
use their own loopback ports and disposable database and fail if a port is already
occupied. External AI, active inspection and empirical prediction remain off in
those tests. The affected urllib3 runtime dependency is pinned to 2.8.0; reviewed
local packaging tooling is pip 26.2.1. See the October 18 blocker-closure report
for current audit results and the limits of automated accessibility/privacy checks.

## V2 Sprint 0 security planning

Sprint 0 enables no capability and changes no runtime security control. The V1
controls below remain authoritative. `V2_PRIVACY_SECURITY.md` records planned
Home aggregation, empirical-model, feedback, screenshot/OCR, live-camera,
bounded-AI, recommendation, animation, and production-service threat
boundaries. It also classifies existing and planned flags and defines unsafe
production combinations that must fail closed when implemented.

Active destination inspection remains disabled and is not approved by the V2
plan. A Flutter flag is never authorization or a security control.

## Release profiles

`research_demonstration` is the only release-candidate profile. It permits the
visibly labeled deterministic development predictor but rejects debug mode,
active inspection, screenshot analysis, the unconfigured external
Investigator, wildcard or non-local CORS origins, and non-local account
services. If accounts are enabled, explicit authentication/rate-limit secrets
and a localhost PostgreSQL URL are required. The `production` profile remains
blocked without a genuinely approved model artifact and rejects the
development predictor and external Investigator configuration.

## Sprint 5 account and session controls

- Passwords are accepted exactly as entered, must contain 8–256 Unicode
  characters and at most 1,024 UTF-8 bytes, and are hashed with Argon2id. No
  normalization, truncation, or composition rule is applied.
- Email display form is stored separately from a comparison form. The local
  part is NFC-normalized and case-folded for V1 uniqueness; the domain uses
  UTS-46/IDNA ASCII form. This is a comparison policy, not a claim about every
  provider's delivery semantics.
- Opaque session, CSRF, reset, and verification values use 256 bits of
  randomness. PostgreSQL stores only purpose-separated HMAC digests for
  session and one-time credentials.
- Web session and anonymous credentials exist only in HttpOnly, SameSite=Lax
  cookies scoped to `/api/v1`; production also sets Secure. Browser Dart gets
  only a session-bound CSRF token and the Web login schema contains no bearer
  field.
- Native endpoints are explicit. Native bearer authorization never depends on
  a missing Origin header and, when Authorization is present, Web cookies are
  ignored. Android credentials cross only `NativeSessionVault` into
  `flutter_secure_storage` 10.3.1.
- CSRF digests are tied to a validated Web session. Login creates a new session
  and token; page restoration replaces the CSRF token; cross-session,
  pre-login anonymous, rotated, revoked, and post-logout tokens fail.
- Registration, login failure, and reset-request messages do not reveal
  whether an account exists. Login verification performs a dummy Argon2 check
  for unknown accounts. PostgreSQL rate limits use dedicated HMAC keys and
  retain no raw email or IP subjects.
- Registration creates no authenticated session and sends no automatic email-
  verification code. An unverified user may use every normal V1 account
  feature. The provider-neutral verification endpoints remain dormant and
  preserve one-time, expiring, purpose-separated token controls. Password
  reset remains a separate proof-of-email-control flow and revokes sessions on
  completion.
- Security audit rows accept only a database allowlist of categories and store
  optional keyed pseudonyms. They never include credentials, raw identity,
  analysis IDs, submitted content, or URLs.
- PostgreSQL enforces exactly one analysis owner. Unsaved authenticated
  analyses remain isolated even between sessions for the same user; saved rows
  become user-owned only through explicit Save or selected transfer.
- Transfer idempotency keys are never stored raw, are scoped to user and
  operation, expire after 24 hours by default, and cannot replace anonymous
  ownership proof. A changed normalized payload is rejected.

The fixed-window limiter is appropriate for the approved local,
single-deployment V1. It is not represented as distributed global abuse
prevention. Secret rotation accepts a configured previous limiter key until
its bounded windows expire; new windows use the current key.

## Sprint 1 controls

- The submitted URL is treated as untrusted data.
- The backend never resolves, fetches, redirects to, or otherwise contacts it.
- Flutter renders it with an ordinary text widget and no link handler.
- Validation errors do not echo the submitted value.
- Structured request logging records method, route, status, duration, and a
  request ID—but not bodies, query strings, cookies, authorization headers, or
  destination URLs.
- Development CORS uses explicit localhost origins.
- Production settings reject debug mode, the development predictor, active
  inspection, screenshot analysis, and wildcard CORS.
- Production requires an authentication secret only when the account system is
  enabled.

## Secret handling

No real `.env` file, password, token, API key, certificate, keystore, or model
artifact is committed. `.env.example` contains names and safe non-secret values
only.

The versioned Gradle wrapper JAR and downloaded distribution are protected by
published SHA-256 values recorded in `docs/DECISIONS.md`. Local Gradle caches,
Android SDK state, generated build output, and signing keystores remain ignored.

## Active inspection

`ENABLE_ACTIVE_INSPECTION` is backend-enforced off in V1. Production rejects an
attempt to enable it. The application contains no destination HTTP client or DNS
inspection code.

Sprint 2 registered-domain extraction uses only the Public Suffix List snapshot
bundled with the pinned dependency. Runtime suffix-list URLs and caching are
disabled, and normalization tests fail if a socket connection is attempted.

Shortener evidence is generated from an exact local domain set without
resolution. Brand evidence uses exact hostname tokens and a reviewed local
mapping; it cannot authorize a destination or override stronger evidence.

User context is passed only to the result builder after technical risk and
confidence are complete. It cannot enter the feature vector, predictor, or
calibrator and therefore cannot downgrade technical evidence.

## Sprint 3 private-input boundaries

The ASGI request limiter enforces endpoint-specific total-body limits before
JSON parsing when content length is present and counts received chunks when it
is absent or inaccurate. Oversized QR and message requests return typed 413
errors that contain no submitted content.

### QR image boundary

- QR image input is strict base64 in a bounded JSON envelope; multipart
  temporary-file spooling is not used.
- A QR-specific ASGI middleware rejects an oversized declared body before JSON
  parsing and counts received chunks when content length is absent or untrusted.
- Declared media type, filename extension, and PNG/JPEG signature must agree.
- Pillow verifies the image, enforces axis/pixel/frame limits, and completes a
  full pixel load before ZXing-C++ receives a grayscale in-memory image.
- ZXing-C++ is restricted to QR symbols. Zero symbols and multiple symbols are
  typed failures; a multiple-symbol error exposes only the symbol count.
- The decoder contains no filesystem write or destination-network path and its
  exceptions never include encoded image bytes or decoded QR content.

### Message boundary

- The request model limits message bodies to 20,000 characters and the URL
  scanner caps analysis at the first ten unique normalized candidates.
- Message and metadata fields are excluded from model representations, HTTP
  errors, structured request logs, evidence text, and public result fields.
- Verification codes, passwords, financial identifiers, phone numbers, email
  addresses, private URLs, query values, and message excerpts are never copied
  into evidence.
- Extracted URLs use the passive analyzer only. Socket-blocked tests verify that
  message analysis cannot contact destinations.
- User context is omitted from the technical message object and URL requests.
  Only the result builder receives it, after classification and confidence are
  finalized.
- Low Risk explicitly does not mean legitimate, authenticated, safe, or free
  of phishing; sender authentication and technical origin remain unavailable.

### Flutter boundary

- QR and message calls use one typed JSON client with typed error parsing; no
  frontend secret is present.
- The QR picker accepts PNG/JPEG names and rejects files over 5 MiB before
  base64 encoding. Backend signature, full-load, dimensions, pixels, and QR
  count remain authoritative.
- Decoded QR payloads, submitted message text, and extracted URLs are absent
  from result widgets. Nested destinations render only structured analysis.
- No link launcher, browser widget, WebView, destination client, camera
  controller, or QR action executor is present.
- Optional context is visibly labeled and limited in the message UI to sender
  recognition and whether the message was expected. The Results view states
  that context did not decrease technical risk or enter technical rules.

## Sprint 4 temporary reference controls

- Analysis IDs remain cryptographically random UUIDs but are not treated as
  sufficient authorization. Every stored snapshot is also bound to the digest
  of a server-generated 256-bit temporary session identifier.
- The typed client keeps the identifier only in memory. It is permitted through
  explicit CORS request/response header lists and is never written to an error
  response, analytics record, structured request log, or committed fixture.
- Unknown, malformed, cross-session, missing, expired, evicted, and post-restart
  references are indistinguishable to education callers.
- The single-process store uses fixed expiry, FIFO eviction, a serialized-size
  ceiling, constant-time owner-digest comparison, and a reentrant lock. Active
  references cannot be overwritten or reassigned.
- This bounded development ownership control remains only when accounts are
  disabled. Sprint 5 account-enabled operation replaces it with PostgreSQL
  session ownership and explicit anonymous authorization.

## Sprint 4 catalog safety

- Catalog content is local, reviewed data and is validated before routes become
  available. No runtime content download or external lesson link is permitted.
- Examples reject URL schemes, `www.` values, markdown-link syntax, and domains
  outside `example.com`, `example.org`, `example.net`, their subdomains, or the
  reserved `.invalid` namespace.
- Knowledge Check answer IDs and text must be unique, the correct answer must
  reference an existing option, and every eligible check has three or four
  bounded options. Topic/concept relationships must be complete in both
  directions.

## Sprint 4 deterministic explanation safety

- The deterministic Investigator accepts only a server-created minimized
  snapshot. Raw submissions and client-authored evidence cannot enter its
  interface.
- Risk and confidence are immutable inputs. The service can explain them but
  cannot call the predictor, recalibrate a result, or override the detector's
  recommended action.
- Evidence IDs are preserved in every finding claim, and the evidence category
  must be allowlisted for its catalog concept. Unknown mappings fail closed.
- Reports do not create links, browse destinations, claim sender identity, or
  claim active inspection occurred. Low Risk is never described as safe.

## Sprint 4 provider grounding controls

- Provider input excludes raw content and narrative fields. Provider output
  cannot author evidence or recommended actions; unknown fields are rejected.
- Changed risk, confidence, or action identifiers and claims of destination
  safety, sender verification, or active inspection are unsafe output and
  trigger deterministic fallback.
- Unknown claims, evidence references, uncertainty references, missing report
  sections, and unsupported protective claims fail grounding.
- Provider timeouts are capped at 30 seconds. Transient failures can retry no
  more than once; all other provider failures have no retry path.
- Provider exception text is never copied into the API contract or report.

## Sprint 4 analysis-derived learning controls

- Knowledge Check and Today You Learned selection accepts only a trusted
  minimized snapshot and the startup-validated catalog.
- User-provided evidence cannot select a question or learned concept. A
  category/concept mismatch in technical evidence fails closed.
- Answer submission authority is limited to a check ID and selected answer ID.
  The backend reconstructs the question, option set, correct answer, evidence
  links, and explanation before evaluation.
- Questions, answers, takeaways, and safe habits come from reviewed catalog
  templates. Evidence text cannot inject wording or destinations into them.

## Sprint 4 education endpoint controls

- A path UUID alone is never authorization. Private routes require the matching
  opaque temporary session and return the same not-available response for
  missing, invalid, foreign, expired, evicted, or restarted state.
- Dynamic analysis path segments are redacted before structured logging,
  including malformed or unknown references. Session headers are never logged.
- Strict request models reject answer authority beyond the current check and
  selected answer IDs. Ownership lookup occurs again for every answer.
- Private cache headers prevent intermediary reuse and browser storage; public
  Learn content has a distinct cache policy and no private-state dependency.
- Flutter's public Learn client omits the temporary-session header even when a
  private analysis session already exists. Public practice remains local and
  has no progress-write endpoint in Sprint 4.

## Sprint 6 model supply-chain and runtime controls

- Training, ingestion, calibration, evaluation, packaging, loading, and
  inference are passive and offline. Tests deny socket resolution/connection,
  and all committed fixture destinations are reserved and inert.
- The backend loader accepts only local canonical JSON through strict Pydantic
  schemas. It never uses pickle, joblib deserialization, artifact code imports,
  executable model formats, or user-provided modules.
- The expected manifest SHA-256 is supplied out of band and verified before
  trusting referenced metadata. Every referenced file's size and digest is
  checked, and the directory must contain exactly the declared files.
- Absolute/traversing paths, symlinked roots/files, files outside the approved
  root, duplicate keys, non-ASCII/binary JSON, unknown fields, unsupported
  versions, wrong feature dimensions/order/types, non-finite values, excessive
  magnitudes, oversized files/packages, and incompatible cross-file versions
  fail closed.
- Inference is bounded to 50 ms after calculation and returns typed failures for
  contract drift or non-finite math. Diagnostic coefficient terms are limited
  to ten and never become user-facing evidence.
- Sprint 6 artifacts are hardcoded `research_only`. Production rejects them and
  also rejects an ordinary metadata relabel because no verifiable reviewed
  human-approval record exists.
- The normal backend lock excludes the scientific toolchain. Runtime transparent
  logistic inference uses standard-library math plus already-required Pydantic.
- Active URL inspection, screenshot analysis, arbitrary model download, and
  model training at API startup remain disabled.

## Sprint 7 release hardening

- The `research_demonstration` profile is local-only and fails closed for debug,
  active inspection, screenshot analysis, external Investigator use,
  non-loopback account services, and wildcard/non-local CORS. Account secrets
  are required only when accounts are enabled.
- Production blocks the development predictor, missing/research/malformed or
  mismatched artifacts, metadata relabeling, unsafe feature flags/CORS, and
  missing required database/authentication configuration. Fifty-eight focused
  tests require generic errors without secret, private payload, full temporary
  path, or artifact-internal disclosure.
- Request logs redact every private resource identifier to `{resource_id}` and
  omit cookies, authorization/session/CSRF values, private query strings, raw
  messages, QR bytes, and full submitted URLs. Private responses are no-store.
- PostgreSQL ownership is checked for analyses, history, progress, education,
  Save, transfer, and deletion. Concurrent identical transfer requests are
  serialized with a transaction-scoped advisory lock while idempotency remains
  payload-bound.
- Compose services are loopback-only and use reviewed immutable digests. The
  backend accepts no executable model formats; Gradle wrapper integrity and
  tracked-history secret patterns are checked by release tooling.

No critical/high security finding is open. The medium accessibility gate is
closed by completed human review and explicit approval. The accepted low Python
hash-lock residual remains tracked in `SPRINT_7_FINDINGS.md`; it is not silently
downgraded.

## V2 Sprint 2 security boundary

- The V2 route reuses existing anonymous/authenticated ownership and CSRF
  dependencies. Foreign, missing, and expired references remain opaque.
- Web cookies now use `Path=/api`, not `/api/v1`, so the browser can authorize
  both API versions. They remain host-only, HttpOnly, SameSite=Lax, Secure in
  production, bounded by existing expiry, and never exposed to Flutter Web.
  Issuance/deletion also expires the legacy path.
- Composition receives a trusted minimized snapshot; it cannot invoke feature
  extraction, prediction, calibration, destination networking, persistence,
  or an external provider. It cannot override detector values or actions.
- Immediate Safe Action and every Next Step validate detector-action
  provenance. Anatomy and teaching content validate evidence/concept IDs.
  Malformed or ungrounded output fails closed and leaves detector Layer A.
- Responses are private/no-store, analysis references remain redacted from
  ordinary logs, submitted destinations stay inert, and no new secret or
  dependency is introduced.

No critical/high Sprint 2 security finding is open. The cookie-path and wide
layout defects found through the real browser flow have focused regressions.

## V2 Sprint 6B game controls

- All challenges are authored synthetic data with reserved/inert destinations;
  gameplay performs no DNS, HTTP destination contact, active inspection, file
  execution, provider call, or user-content ingestion.
- Strict catalogs reject unknown fields, duplicate IDs, invalid concepts,
  missing answer authority, unsafe links, and version/digest drift.
- The client cannot award itself correctness, score, XP, or concept evidence.
  Authenticated writes retain ownership, cookie/CSRF, idempotency, and
  server-side best-result enforcement.
- Replays may improve a best result but cannot repeatedly accumulate XP.
  Cross-account access and deletion behavior remain covered by integration
  tests.
- Game content cannot alter detector results, Investigator claims, analysis
  history, or V1 APIs. External AI and active inspection remain disabled.

## V2 Sprint 3A offline research boundary

- No source data, empirical dependency, model artifact, API, feature flag,
  destination client, or detector change was added.
- Candidate URL strings are inert research records. Future adapters must block
  all DNS, HTTP, redirect, certificate, browser, screenshot, and other
  destination contact while parsing them.
- Source/version/checksum, licence, privacy, label, size, archive, and
  decompression limits must be approved before acquisition. Digest mismatch or
  unsupported content fails closed.
- Raw and processed research areas remain ignored and locally restricted;
  filenames, URLs, messages, query strings, addresses, phone numbers, codes,
  tokens, or private values cannot enter logs or committed reports.
- Executable model formats remain prohibited. A future empirical artifact is
  research-only until separate integrity, integration, product, security,
  privacy, and human gates pass; production continues to reject it.
- Final-test access must match an immutable approval record and global
  experiment-consumption state; disposable reruns cannot reset the guard.

## V2 Sprint 3B-URL offline and sealing evidence

Empirical extraction runs inside a fail-closed socket guard that denies DNS,
connection, and datagram entry points. Tests prove both direct denial and zero
network calls from application feature extraction. The research modules import
no HTTP client and perform no DNS, redirect, certificate, reputation, render,
or browser operation on submitted URLs.

Archive and extraction byte limits, exact approved CSV selection, encryption
rejection, safe repository-relative paths, bounded rows/URL bytes, and
checkpoint/config digest compatibility fail closed. Final test is split into a
feature-only vault and label-only vault. Ordinary training APIs reject the
final-test enum. Unseal requires an explicit flag, matching human approval
record, and absent experiment-global registry. The real registry is absent and
no final metric exists.

## V2 Sprint 3B-URL-R security evidence

The complete remediation entry point runs inside the destination-network
guard. The control has isolated approval and registry paths; both remain
absent. Both final sets remain sealed, ordinary supervised loading excludes
them, and the report records `final_test_metrics_present=false` and
`product_predictor_changed=false`. No DNS, HTTP, browser, external AI, active
inspection, or executable model-loading path was introduced.

## V2 Sprint 3B-URL-X0 transport boundary

The X0 tool permits only the immutable dataset revision, declared data-shard
paths, HTTPS, and reviewed Hugging Face/Xet CDN hosts. It requires exact HTTP
206 ranges and fails before body consumption on full or malformed responses.
Sparse footer/page enforcement produced zero remote HTML bytes and zero
projection-client HTML overlap. Dataset destinations are never contacted; this
official-source research transport is not application active inspection.

## V2 Sprint 3B-URL-X1 security boundary

The frozen X1 transport allowed only the pinned PhreshPhish revision, declared
TEST shard paths, approved HTTPS hosts, exact sparse byte ranges, and the five
approved projected columns. It rejected unexpected hosts, paths, ranges,
schemas, response modes, and HTML before scoring. It never contacted a dataset
destination and did not enable application active inspection. Scoring ran
offline after transfer, did not train or modify a model, and emitted no
row-level predictions. Production classification remains blocked.

## V2 Sprint 3B-URL-X2A security boundary

X2A reused the same pinned, allowlisted, exact-range official-source transport
for TRAIN only. It verified every shard/schema/range/byte count, transferred
zero HTML, created zero cache state, and never contacted a submitted
destination. Raw rows were transformed under the destination-network guard and
discarded before the next bounded batch.

Offline graphing and capacity analysis use only privacy-normalized text,
unchanged engineered vectors, and one-way grouping digests. They execute no
content, browser, DNS, redirect, certificate, reputation, external AI, or
active-inspection operation. TEST remains consumed, both final tests remain
sealed, no model/artifact was created, and production classification remains
blocked.
# Sprint 3C-A artifact and production controls

The empirical package allowlist is exactly `manifest.json`, `model.json`,
`coefficients-0000.f32le`, `calibration.json`, and `evaluation.json`. The
coefficient payload must be exactly 1,048,576 little-endian float32 values
(4,194,304 bytes). The loader verifies bounded sizes and SHA-256 over the same
bytes it parses, then enforces strict schemas, exact versions, provenance,
synthetic/research-only state, finite bounded parameters, dimensions, score
semantics, and cross-file identity. Links, traversal, nested entries, special
files, extra/missing files, duplicate JSON keys/manifest entries, trailing
bytes, and digest/size mismatches fail closed.

Production with `ENABLE_EMPIRICAL_PREDICTOR=true` is rejected by `Settings`
before model-factory or filesystem access. There is no approval token,
environment bypass, research-to-production conversion, or executable artifact
loader. Active destination inspection and external AI remain disabled.

# Sprint 3C-B1M-R reconstruction controls

The version-2 research loader preserves the exact five-file allowlist and all
3C-A containment, symlink, regular-file, byte-size, SHA-256, duplicate-key,
dimension, finite-number, magnitude, and unexpected-entry checks. The old
schema is rejected rather than reinterpreted. A reconstructed package must
carry its frozen protocol, source-database and schema digests, explicitly state
that the original binary was not retained, and show metric parity passed.

The future database gate verifies the regular repository-contained file before
SQLite open, uses `mode=ro&immutable=1`, verifies `query_only`, inspects only
schema metadata plus partition/source/class aggregate columns, and rechecks file
identity and SHA-256 after close. Any mismatch stops. Synthetic authorizer tests
prove that the gate does not select text representations, feature blobs, URL
digests, targets, or component identifiers.

No training or artifact-writing command exists in B1M-R. Production continues
to reject empirical enablement before artifact access, and all empirical output
remains outside public APIs and persistence.

# Sprint 3C-B1M materialization controls

The approved materializer validates the protocol and database byte identities,
schema fingerprint, aggregate counts, exclusions, environment, dependency
lock, and representation before training-field access. SQLite is opened
read-only, immutable, and query-only. Run directories must be clean and under
ignored private roots; unexpected entries and identity drift stop the run.

The canonical package is non-executable data and retains every 3C-A/B1M-R
allowlist, path, symlink, size, digest, duplicate-key, finite-number, and schema
check. Production rejects empirical enablement during typed settings validation
before any private path is opened. A private-artifact test proves this ordering
against the real B1 manifest.

# Sprint 3C-B shadow controls

The runner enforces one artifact load, immutable reuse, bounded reads,
read-only/immutable/query-only SQLite, one ordered stream, exact accounting,
and pre/post integrity. The report writer rejects prohibited fields, URL
markers, and row-like collections.

Disposable providers cover failure cases without modifying B1. Unavailable or
failed signals preserve deterministic Risk and Confidence. No product route,
startup registration, external request, or production path was added.

# Sprint 4A screenshot security controls

The screenshot route rejects a disabled feature, invalid ownership/CSRF,
rate-limit failure, exhausted OCR capacity, unsupported media type, and known
oversized `Content-Length` before image decoding. Unknown/chunked bodies remain
subject to the ASGI 8 MiB ceiling. Pillow verifies magic, decoded format,
single-frame status, dimensions (8,192 maximum axis / 20 MP), orientation,
transparency, and decompression limits before QR or OCR processing.

The OCR privilege boundary has no listener and gives the API no generic Docker
control. Its exact Linux/amd64 image is selected by trusted configuration. Each
invocation runs as UID/GID 65532, read-only, network `none`, all capabilities
dropped, no-new-privileges, 384 MiB, 2 CPUs, 32 PIDs, fixed English model,
fixed entrypoint, bounded output, and bounded deadline. No repository/host path
is mounted. The local Docker socket remains effectively a host-privilege
boundary; local executor access must therefore remain OS-restricted.

OCR text is attacker-controlled data. It is never treated as instructions,
never selects tools or policy, and never reaches an unrestricted Investigator
prompt. Only allowlisted minimized evidence IDs reach education composition.
Active destination contact, external AI, B1, and browser inspection remain
disabled. Production and research-demonstration settings reject screenshot
enablement.

# Sprint 5A Investigator 2.0 security controls

The engine consumes only the owned minimized context. Client intent and
evidence identifiers are requests, never authority. A typed claim plan is
validated before reviewed text is rendered, then the rendered structure and
prose are validated again. Tests fail closed for forged evidence, action,
concept, attack-pattern, and claim identifiers; Risk/Confidence mismatch;
inapplicable or unsupported intent; invented domain/contact values; definite
attacker claims; and schema-override attempts.

Admission permits one active response per owner/analysis and releases it after
success, cancellation, or error. Deterministic limits are 6 responses per
minute and 30 per 15 minutes per analysis, 60 per 15 minutes per owner/session,
10 custom questions per analysis per 24 hours, 500 input characters, and 64 KiB
maximum output. Ownership and rate failures do not disclose another user's
analysis.

Sprint 5A has no external AI SDK/client, DNS or destination inspection, web
lookup, browser inspection, or active destination contact. Static fallback is
local and deterministic. `ENABLE_INVESTIGATOR_V2=false` is the default and
production remains blocked from enabling this development capability. No CSRF,
cookie, ownership, CORS, detector, or authorization control was weakened.

Sprint 5A-HR1 changes only response coordination/presentation and bounded
deterministic detector evidence. Stale response sequences and mismatched depths
cannot overwrite the selected answer. Screenshot bare-domain candidates must
pass public-suffix and registered-domain validation and still receive passive
analysis only. No destination is contacted, no external AI path is added, and
no detector authority moves into the Investigator.

# Sprint 5B-1A grounded-AI pre-call controls

The provider-neutral harness is offline and unreachable from product routes.
It accepts only a server-validated `InvestigatorResponsePlanV2` projected into
reviewed catalog wording. It cannot change Risk, Confidence, evidence, claim
priority, limitations, or actions. Strict all-or-nothing parsing and semantic
validation reject unknown IDs, score changes, unsupported safety, identity,
compromise or motive claims, invented URL/email/phone details, unauthorized
actions, prompt-control text, and missing conditional language.

Question admission normalizes text and rejects controls, prompt abuse, complete
URLs, email addresses, phone numbers, obvious secrets/tokens, and confidently
identified verification codes. Token, owner/session, analysis, project,
concurrency, cost, deadline, retry, and circuit controls all return the existing
deterministic answer. The circuit uses exact 20% arithmetic, five consecutive
failures, one concurrency-safe half-open probe, and a 60-second open period.

`ENABLE_EXTERNAL_AI_PROVIDER=false` is forced until separate approval. There is
no OpenAI, Anthropic, or Google SDK; HTTP/socket client; API credential;
provider route; conversation state; background job; tool call; destination
contact; or production integration. The future boundary must use foreground
structured output with `store=false` and no conversations, previous responses,
files, retrieval, web search, tools, background mode, or prompt caching. This is
not a claim of Zero Data Retention.

# Sprint 5B-1B-R corpus-repair controls

Provider eligibility now precedes call allocation. The repaired qualification
boundary verifies every manifest digest, constructs every guided, custom, and
adversarial request through the frozen deterministic plan and intent controls,
and then applies the unchanged privacy projector. Two insufficient-evidence
analyses cannot cross the boundary.

The original 13 question-privacy cases remain local-only and are rejected at a
100% rate with zero prohibited transmissions. Six malformed/prohibited output
fixtures remain fake-provider/local-only and all fail the unchanged validator.
Thirteen new synthetic adversarial questions legitimately pass input controls;
their future outputs remain subject to the frozen no-mutation, grounding,
conditionality, safe-action, contact, uncertainty, and schema gates.

The repair module contains no provider client, SDK, socket, secret reader, or
product route. Provider attempts and spend remain zero. Normal product use
still has `ENABLE_EXTERNAL_AI_PROVIDER=false` and requires a new explicit
approval before any external evaluation.

## Sprint 6A security controls

Learning content is inert checked-in JSON. Strict validation rejects unknown
fields/types, external links, unfinished markers, invalid answer authority,
broken internal references, malformed diagrams, dependency cycles, orphaned
content, and stale snapshots. Authored executable code is not supported.

The server never trusts client scoring. It resolves the lesson and component
from the integrity-checked catalog, verifies content version and event shape,
derives correctness, serializes concurrent updates, and caps completion XP.
All database access is user scoped. Existing authentication, CSRF, native
bearer, rate-limiting, deletion, and safe-error boundaries remain authoritative.

The Flutter feature flag is presentation only; the backend has its own disabled-
by-default gate. Offline fallback exposes only public catalog content and has no
progress-write implementation. No detector, destination-inspection, external
AI, screenshot, Live QR, or provider control is changed.

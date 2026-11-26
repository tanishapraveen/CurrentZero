# API Contracts

## General-guidance Knowledge Check — 2026-10-14

The wire fields and OpenAPI snapshots are unchanged. The reserved returned ID
`check_v2_safe_verification_guidance` with concept `safe_verification` permits
empty `evidence_ids`: it tests a visible teaching habit, not a detection claim.
All other available questions still require detection evidence. The service
reconstructs the authoritative question and answer from the owned analysis;
clients cannot request this ID to bypass another selected check. Historical
answers remain unchanged. Legacy `no_check_available` remains parseable, but the
current service supplies the general question when no reviewed evidence quiz fits.


## Detector clarity refinement — 2026-10-14

No route, OpenAPI shape, detector-result schema, feature schema or risk policy
changes. New evidence-specific Knowledge Checks use `check_v2_<evidence-key>`
IDs and existing option/answer contracts. Clients must use returned IDs rather
than hardcoded option values. Historical attempts retain their stored metadata.
The custom Investigator endpoint remains compatible although the current UI
offers guided questions only. Comparisons call the existing URL/message APIs.


## Game content revision — 2026-10-03

`LearningGameDefinition.version` additionally accepts `1.2.0` for the expanded
Spot the Red Flags presentation. Its ID and all clue IDs, answer keys, scoring
and progress request fields remain unchanged. Other game versions are unchanged.
The V2 OpenAPI snapshot changes only that enum; catalog schema `1.1.0` and V1
OpenAPI are unchanged. Historical progress keeps its original content version;
current completion is derived only from a matching version. The content digest
is regenerated from the canonical game catalog, not hardcoded around a failure.

## V2 Sprint 0 compatibility policy

Sprint 0 does not change an API. Existing `/api/v1` routes, this document's V1
contracts, `shared/openapi/v1.json`, canonical fixtures, and historical result
metadata remain the compatibility authority. `V2_COMPATIBILITY.md` defines the
planned API matrix and semantic-diff gate. `/api/v2` will be used only for
genuinely breaking or substantively new contracts, not to duplicate working V1
analyzers under a new prefix.

## Sprint 5 account and ownership contracts

All Sprint 5 responses remain strict Pydantic models and are recorded in
`shared/openapi/v1.json`. Account routes are available only when
`ENABLE_ACCOUNT_SYSTEM=true`; otherwise they return a typed disabled response.

Explicit transport endpoints:

- `POST /api/v1/anonymous/web`: sets only `qg_anonymous` as an HttpOnly cookie
  and returns a CSRF token; it never returns the cookie credential.
- `POST /api/v1/anonymous/native`: returns only a typed native bearer token and
  does not establish Web authentication.
- `POST /api/v1/anonymous/web/session`: restores an existing Web anonymous
  session and replaces its in-memory CSRF token without changing ownership.
- `POST /api/v1/auth/register`: always returns the same generic `202` message
  and never logs in automatically. A newly created, unverified account may sign
  in immediately; registration does not automatically issue or send a
  verification code.
- `POST /api/v1/auth/web/login`: sets only the HttpOnly authenticated cookie
  and returns user, CSRF, and expiry fields—never `access_token`.
- `POST /api/v1/auth/native/login`: returns the typed native bearer credential
  and never uses Origin absence or a client platform label.
- `POST /api/v1/auth/web/session`: restores a Web authenticated session and
  replaces its in-memory CSRF token.
- `GET /api/v1/auth/{web|native}/me` and
  `POST /api/v1/auth/{web|native}/logout`: transport-specific current-user and
  revocation routes.
- `POST /api/v1/auth/password-reset/{request|complete}`: generic request and
  one-time reset-code completion contracts.
- `POST /api/v1/auth/email-verification/{request|complete}`: dormant,
  provider-neutral architecture that is not used by V1 onboarding or exposed
  in the Flutter V1 UI.
- `POST /api/v1/auth/{web|native}/account-deletion`: password-confirmed account
  deletion using the selected transport's authorization source.

Ownership and learning endpoints:

- `POST /api/v1/analyses/{analysis_id}/save` promotes only a temporary analysis
  owned by the requesting authenticated session.
- `GET /api/v1/history` and `GET /api/v1/history/{analysis_id}` expose only the
  requesting user's minimized saved snapshots.
- `GET /api/v1/transfer/preview` returns eligible anonymous-session analyses
  with `selected_analysis_ids=[]`.
- `POST /api/v1/transfer` requires authenticated authorization, the matching
  anonymous authorization context, CSRF for Web, and a 32–128 character
  `Idempotency-Key`. Reuse with a different normalized selection returns `409`.
- `GET /api/v1/progress` returns attempt totals, per-topic totals, and bounded
  recent attempts for the authenticated user.

With accounts enabled, the existing URL, QR, message, and analysis-derived
education routes resolve either a native Authorization bearer or Web cookie.
An Authorization header selects native validation and cookies are ignored.
Mutating Web requests require `X-CSRF-Token` bound to that validated Web
session. The Sprint 4 temporary header remains only for account-disabled
development compatibility.

Account contract version `1.1.0` changes the password minimum to 8 characters
while retaining the 256-character and 1,024-UTF-8-byte maxima. Password strings
are neither stripped nor normalized. Email verification state is informational
backend metadata only in V1 and does not authorize or block normal features.

## Authority and drift prevention

Pydantic models are authoritative. The backend generates `shared/openapi/v1.json`
with stable ordering. A contract test regenerates the document in memory and
fails on any difference. Canonical JSON fixtures are validated by Pydantic and
parsed by Dart tests. Dart enum parsing rejects unknown values rather than
silently choosing a fallback.

## Account-disabled Sprint 4 compatibility context

When `ENABLE_ACCOUNT_SYSTEM=false`, successful analysis endpoints issue the
legacy cryptographically random
`X-QuishGuard-Temporary-Session` response header. A client returns the same
value in that header when requesting later analysis-derived education. The
header is explicitly allowlisted and exposed for the reviewed Flutter Web
origin; its value is never part of an error body or log.

In that compatibility mode, the backend binds each analysis ID to the one-way digest of the creating
temporary session. Missing, malformed, expired, evicted, and cross-session
references will use the same not-found-style educational error. Knowing an
analysis ID alone is insufficient. The header is a temporary development
ownership mechanism, not an account, durable session, or production
authorization boundary.

Sprint 4 education contracts use schema version `1.0.0` and include typed
Investigator, grounding/fallback metadata, Knowledge Check, answer submission,
answer result, Today You Learned, and Learn topic models. Answer submissions
contain only `check_id` and `selected_answer_id`; extra client-supplied correct
answers, concepts, evidence, or explanations are rejected.

The Investigator response carries the unchanged analysis risk and confidence,
detector-owned `recommended_action`, a fixed recommended-action ID, analysis
version metadata, evidence-linked explanation claims, provider mode, grounding
status, fallback metadata, and catalog version. The deterministic service is
implemented and exposed through the owned analysis-reference route below.

Knowledge Check creation returns either one `available` check tied to actual
evidence IDs or an explicit `no_check_available` response with no invented
question. Answer requests contain exactly `check_id` and `selected_answer_id`;
the server reconstructs the option set and correct answer. Answer responses
return the selected and correct IDs, correctness, concept ID, and catalog-owned
explanation. Today You Learned returns up to three distinct evidence-linked
concepts already selected for the explanation and one catalog-owned safe habit.
It uses up to three suspicious evidence items; only when none exist does it
fall back to one informational item, then one protective item. It never fills
unused summary slots from a lower evidence tier.

## Education endpoints

Analysis-derived routes require the creating client's
`X-QuishGuard-Temporary-Session` header:

- `POST /api/v1/analyses/{analysis_id}/investigator`
- `GET /api/v1/analyses/{analysis_id}/knowledge-check`
- `POST /api/v1/analyses/{analysis_id}/knowledge-check/answer`
- `GET /api/v1/analyses/{analysis_id}/today-you-learned`

They retrieve only the backend-owned minimized snapshot. Missing headers,
malformed or unknown sessions, unknown IDs, cross-session IDs, expired IDs,
evicted IDs, and IDs lost on restart all produce HTTP 404 with the same
`analysis_not_available` code, message, and empty details. A request ID still
differs for operational correlation. Every success and safe error uses
`Cache-Control: private, no-store, max-age=0`, `Pragma: no-cache`, and varies
on the temporary-session header.

The answer body contains exactly `check_id` and `selected_answer_id`. A current
but unknown check or answer returns `invalid_knowledge_check_answer`; attempts
to submit correct-answer, concept, evidence, or explanation fields fail strict
request validation. Expired or evicted analysis references fail ownership
lookup first and retain the indistinguishable not-available response.

Public learning routes require no session:

- `GET /api/v1/learn/topics`
- `GET /api/v1/learn/topics/{topic_id}`

Successful static catalog responses use `Cache-Control: public,
max-age=3600`. Missing public topics use a short `public, max-age=60` policy.
They never vary on or expose the temporary-session header.

## URL analysis endpoint

`POST /api/v1/analyses/url`

The request contains a URL and optional clearly labeled user context. The
backend validates and normalizes the URL, extracts versioned lexical features,
and classifies it with the configured replaceable predictor. It does not
contact, resolve, expand, redirect to, or browse the destination.

Successful responses use only `Low Risk`, `Caution`, or `High Risk`, with a
separate confidence assessment. They include deterministic suspicious and
protective evidence, unavailable checks, uncertainty, recommended action, and
predictor/feature/policy versions. The development predictor version is visibly
labeled and rejected by production configuration.

Invalid input returns a versioned typed error envelope. It does not return an
analysis result and therefore contains no risk or confidence.

Exact field definitions and enum values are recorded in the committed OpenAPI
snapshot and canonical fixtures.

The canonical passive-development fixture analyzes a known shortener and is
regenerated by `scripts/export_contract_fixtures.py`. It is a deterministic
contract sample, not a special API response path.

## QR analysis endpoint

`POST /api/v1/analyses/qr`

The request is a strict JSON envelope containing a PNG/JPEG filename, declared
media type, bounded base64 image, and optional user context. Total request,
encoded, decoded, dimension, and pixel limits are independently enforced.

The response identifies the QR content type without returning the decoded
payload. URL content contains one nested, unchanged URL `AnalysisResult` from
the passive URL service. `scheme_assumed=true` means the decoded value was
schemeless and the existing URL normalizer assumed HTTPS. Non-URL content has
`url_analysis=null` and therefore no URL risk or confidence assessment.

Owner-approved October 18 extension: `content.website_address` is optional/null
for backward compatibility. When present it is an object with
`schema_version="qr-website-address-1.0.0"` and `address` (maximum 300 characters).
It contains only HTTP(S) scheme, registered domain or numeric address, optional
port and root slash. Credentials, subdomains, path, query and fragment are not
returned. Non-URL content cannot carry it. This request-lifetime preview is
excluded from the trusted snapshot used for history, progress and Investigator.
Existing result and detector schema identifiers are preserved; this additive
preview has its own explicit schema version. Current OpenAPI records the new
optional field; the immutable tagged V1 release is not altered.

Typed 413, 415, and 422 errors cover oversized, mismatched, malformed,
unreadable, zero-symbol, and multiple-symbol inputs. A multiple-symbol error
may return only the detected symbol count.

## Email and SMS analysis endpoint

`POST /api/v1/analyses/message`

The strict request identifies `email` or `sms`, contains a body of at most
20,000 characters, and may include bounded displayed-sender, subject,
claimed-organization, and user-context fields. SMS requests cannot include an
email subject. An early 300,000-byte HTTP envelope limit bounds JSON parsing
while permitting worst-case JSON Unicode escapes for the valid fields.

The response extends the common `AnalysisResult` contract with the message
type, requested actions linked to returned evidence IDs, bounded URL-processing
counts, ordered nested URL results or safe failures, and a separate optional
contextual caution. Risk is an ordinal result from a labeled deterministic
development decision table. Confidence describes observation specificity and
coverage independently; neither is a probability.

Message evidence reports safe indicator categories and counts, not submitted
excerpts. URL results are returned unchanged from the existing passive service
and do not contain the extracted URL. Results explicitly report missing sender
authentication, missing technical headers/origin verification, passive-only
URL scope, and limited bare-domain extraction. Message analysis recognizes full
HTTP(S) links, `www.` links, and reviewed shortening domains; other bare domains
may be missed. Screenshot analysis may additionally pass a
public-suffix-validated bare domain through the same passive URL analyzer while
reporting unsupported semantic-language analysis separately. More than ten
unique links or a failed selected URL sub-analysis produces a `partial` result
without fabricating a sub-result.

Optional user context never enters URL extraction, message rules, the decision
table, or confidence calculation. The response states when it was supplied and
may add independent verification guidance, with
`affects_technical_risk=false`.

The Flutter email/SMS form intentionally collects only the discrete
`sender_recognition` and `expected` context values. It does not ask users to
repeat the sender's claim, requested action, or an ambiguous source
description. The versioned request schema retains those bounded optional
fields for compatibility and for other input flows; this UI minimization does
not change `/api/v1`.

## Canonical Sprint 3 fixtures

The contract exporter generates canonical URL, QR URL, and message JSON under
`shared/fixtures/`. Pydantic validates every committed fixture, and Dart parses
the same files exhaustively. The QR fixture's decoded value is a documentation
domain and is intentionally absent from its public response; the message
fixture's unmistakably fake raw body is also absent from its public response.
The accompanying PNG is bounded, deterministic, and used only by tests.

## Sprint 6 model and artifact contracts

Sprint 6 does not add or change a public endpoint. The versioned analysis result
schema remains authoritative, deterministic evidence remains the explanation
source, and historical saved results retain the model/feature/policy versions
present when created. Failed analysis responses still receive no fabricated
scores.

The internal feature contract is `url-lexical-1.0.0` with preprocessing
`url-numeric-identity-1.0.0`: exactly 26 ordered float values, typed logically as
boolean or non-negative count. The canonical cross-package fixture is
`shared/fixtures/url_feature_vector_contract.json` and is validated by backend,
ML, and artifact-inference tests.

The internal artifact contract consists only of canonical JSON:

- `manifest.json`: approval state, versions, exact feature names/types,
  preprocessing, data/split/calibration/threshold provenance, dependency
  inventory, limitations, and referenced file sizes/digests;
- `model.json`: exact names/dimensions plus scaler means/scales, coefficients,
  and intercept;
- `calibration.json`: sigmoid method, parameters, clipping epsilon, and minimum
  class support;
- `evaluation.json`: mandatory synthetic disclaimer, final-test identity,
  summarized calculation output, and limitations.

All schemas forbid unknown fields and unsupported versions. These are local
artifact contracts, not user upload endpoints. There is no API or configuration
field that grants production approval.

## Sprint 7 and pre-RC contract status

The initial Sprint 7 hardening changed no public schema. The approved pre-RC
correction then advanced the common analysis/message result and Investigator
response schemas to `1.1.0`, the message feature schema to
`message-indicators-1.1.0`, the message decision policy to
`message-policy-1.1.0`, the development message predictor to
`development-message-decision-table-1.1.0`, and the education catalog to
`education-catalog-1.2.0`. The deterministic Investigator implementation is
`deterministic-investigator-1.2.0`. The account schema is `1.1.0`.
`/api/v1` remains stable.

Typed additions cover sender recognition, contextual concern and verification
guidance, a concise primary explanation, evidence-ID-grounded teaching
findings, defensive strategy insights, and reusable lessons. Sender recognition
is explicitly user-provided, does not enter the technical feature vector, does
not increase confidence, and cannot lower detector risk. Historical saved
results retain their original model, feature, policy, and schema versions and
are not silently recalculated. OpenAPI and deterministic shared fixtures
regenerate without drift after the correction.

Private responses consistently carry `Cache-Control: private, no-store,
max-age=0` and `Pragma: no-cache`. Dynamic path identifiers are logged only as
the generic `{resource_id}` placeholder. Production startup errors are
configuration failures, not result objects; they never receive fabricated risk
or confidence values.

## V2 result-experience contract

`POST /api/v2/analyses/{analysis_id}/result-experience` composes a private,
non-persistent educational view from the owned trusted snapshot. The operation
is logically idempotent and does not consume the reference. It returns
`Cache-Control: private, no-store, max-age=0` and `Pragma: no-cache`.

Successful responses use `result-experience-2.1.0` and include input type,
provider/grounding/fallback state, immutable risk and confidence, deterministic
primary explanation, detector-action provenance, one to four Next Steps,
typed Attack Anatomy (available or honest empty), evidence-grounded Strategy
where applicable, optional Safer Example, reusable lessons, recommended
action, source detector versions, catalog version, and
`result-composition-policy-2.1.2`. A scored Low Risk URL, QR URL, email, or SMS
may use protective evidence for a `Pattern to Notice` explanation of why a
specific warning pattern did not match. It still cannot claim legitimacy or
safety. `Why This Was Flagged` renders at most one teaching card per educational
concept and grounds that card with all contributing evidence IDs, preventing
identical cards when distinct detector findings teach the same concept. The body
omits `analysis_id` and all raw submission material.

The Attack Anatomy schema retains the `defense` category for compatibility,
but the current composer does not generate it because the separately grounded
Next Steps section exclusively owns user actions. Version 2.1 adds the
`potential_outcome` category. Grounded message actions produce the deterministic
Inference-only sequence `Opening Move`, `Possible Goal`, and `If It Worked`;
each item cites both detector evidence and its source requested-action ID.

Existing opaque lookup behavior supplies typed not-found/expired/unauthorized
errors without ownership disclosure. V2 adds
`result_experience_unsupported_state` (409),
`result_experience_grounding_failed` (503),
`result_experience_malformed` (503), and
`result_experience_unavailable` (503). Failed composition has no risk or
confidence object of its own; Flutter continues to display the detector result.

`shared/openapi/v2.json` is the separate V2 snapshot, and
`shared/fixtures/result_experience_url_v2.json` is its canonical example. V1
OpenAPI and fixtures regenerate byte-for-byte unchanged.
# Sprint 3C-A compatibility statement

Dark empirical evaluation adds no V1 or V2 API field, route, schema version,
result metadata, or persistence contract. Canonical response tests prove the
serialized `AnalysisResult` remains identical with the flag disabled, a valid
synthetic positive or negative signal, an unavailable artifact, and an
inference failure. `EmpiricalResearchSignal` and the Role-B research decision
are backend-internal types and are absent from OpenAPI.

# Sprint 4A additive screenshot contracts

`POST /api/v2/analyses/screenshot` accepts a raw `image/png` or `image/jpeg`
body and optional `was_expected=yes|no|unsure`. It returns
`screenshot-analysis-2.0.0`. The endpoint has typed 403, 413, 415, 422, 429,
and 503 errors, including `analysis_capacity_reached` and
`screenshot_analysis_disabled`. No failed or `insufficient_evidence` result
contains fabricated Risk or Confidence.

The result uses:

- feature schema `screenshot-features-2.0.0`;
- detector policy `composition-policy-2.2.0`;
- deterministic model label
  `development-screenshot-decision-table-2.0.0`;
- snapshot `trusted-screenshot-snapshot-2.0.0`;
- result experience `result-experience-2.2.0` and composition policy 2.2.1.

Composition policy 2.2.1 keeps Low Risk URL and non-URL QR anatomy honestly
empty, while allowing a Caution or High Risk URL/QR-URL to produce conditional
Attack Anatomy when trusted evidence identifies either brand/domain mismatch
or `@`-userinfo host deception. The three Inference items cite that evidence,
do not require or invent a message requested-action, and state that passive
analysis did not open the destination.

Screenshot education uses additive V2 Investigator, Knowledge Check, answer,
Today You Learned, and result-experience routes. Explicit screenshot Save,
history list, and history detail are also V2. The V1 transfer preview filters
out screenshot records because V1's frozen `InputType` cannot represent them;
a direct attempt to transfer a screenshot through V1 returns the existing
opaque not-available error. V1 OpenAPI and canonical fixtures remain unchanged.

# Sprint 5A Investigator 2.0 compatibility decision

The route inventory at the Sprint 5A baseline found an existing screenshot-
specific static operation at
`POST /api/v2/analyses/{analysis_id}/investigator`. Reinterpreting that method
or making `GET` on the same resource mean a different interactive session would
create an avoidable semantic ambiguity. Sprint 5A therefore preserves every
existing V1 and V2 static Investigator operation and adds only:

- `GET /api/v2/analyses/{analysis_id}/investigator/session` for the current
  deterministic overview, applicable guided follow-ups, explanation depths,
  and capability/version metadata;
- `POST /api/v2/analyses/{analysis_id}/investigator/respond` for one bounded,
  analysis-scoped deterministic response.

Both operations are disabled unless the backend-authoritative
`ENABLE_INVESTIGATOR_V2` capability is true. The setting defaults false and is
independent of the historical `ENABLE_AI_INVESTIGATOR` setting. A Flutter
compile-time surface can hide the panel but cannot authorize either route.

The response contracts are additive V2 schemas. Risk, Confidence, evidence,
versions, recommended action, and snapshot data remain immutable detector
inputs. The operations are private/no-store, ownership-scoped, non-persistent,
and cannot retrieve arbitrary history. V1 schemas and the existing static
fallback remain unchanged.

## Investigator 2.0 contracts

`InvestigatorContextV2` is versioned as `investigator-context-2.0.0`. It holds
only analysis type/status, immutable Risk and Confidence summaries, bounded
allowlisted evidence metadata, unavailable-check metadata, uncertainty,
recommended-action metadata, approved requested-action categories, safe
educational concept IDs, analyzer/version identities, and typed optional
`was_expected = yes | no | unsure`. It structurally has no field for raw input,
screenshots, OCR text/geometry, QR payload, full URL, query/fragment,
credentials/codes/tokens/cookies, or arbitrary history/account content.

`InvestigatorRespondRequestV2` accepts one requested intent, `simple`,
`detailed`, or `technical` depth, an optional owned evidence ID for the
evidence-explanation intent, and at most 500 characters of custom text only for
the custom-question intent. The server derives the effective custom intent.

Before prose, `InvestigatorResponsePlanV2` binds the effective intent, immutable
Risk and Confidence, allowed claim IDs, owned evidence IDs, approved attack-
pattern IDs, concept IDs, safe-action IDs, limitation IDs, conditionality,
depth, and response-section IDs. Strict validation rejects extra fields and any
identifier or score not supported by the minimized context and reviewed
catalogs. The final response returns one answer, structural evidence/action/
concept/limitation references, grounding metadata, relevant next questions,
response mode, fallback state, and generator/catalog/validator versions.

Unknown, expired, and foreign analysis IDs retain the unified non-enumerating
ownership response. Unsupported intents return a bounded supported alternative;
they do not cause invented context. Responses use private/no-store semantics.

## Sprint 5A-HR1 compatible detector metadata

The general delivery-problem plus requested-action correction advances newly
created message results to `message-indicators-1.2.0`,
`message-policy-1.2.0`, and
`development-message-decision-table-1.2.0`. Existing `/api/v1` request and
response shapes, result-schema versions, and historical saved metadata remain
unchanged. The correction adds evidence; it does not alter B1, Role-B,
thresholds, or calibration.

# Sprint 5B-1A internal grounded-AI contracts

These are strict internal contracts, not public API routes.

- `GroundedInvestigatorRequestV1` / `grounded-investigator-request-1.0.0`
  contains a random request ID, input type, depth, resolved intent, immutable
  Risk and Confidence, catalog summaries for selected evidence, concepts,
  actions and limitations, uncertainty, approved claim plan, typed
  expectedness, a privacy-approved bounded question, and allowlisted follow-up
  IDs.
- `GroundedInvestigatorGenerationV1` /
  `grounded-investigator-generation-1.0.0` contains bounded wording plus exact
  evidence, concept, action, limitation, conditional-claim, and follow-up IDs.
- `ProviderInvocationV1` contains only the minimized request, an HMAC-derived
  provider safety pseudonym, and the server-selected output-token maximum.
- `ProviderCallResultV1` represents success, refusal, rate limit, transient
  failure, or unavailability. Refusal prose is never a product answer.
- `GroundedHarnessOutcomeV1` is exclusively either one fully validated
  generation or a typed deterministic fallback reason. Partial salvage is not
  representable.

Extra fields, duplicate IDs, unsupported references, missing required
references, schema drift, score mutation, unauthorized actions, invented
contacts or destinations, unsupported identity/compromise/certainty, and
unconditional attack-motive claims fail closed. No V1/V2 public response
schema, `/api/v1`, result-schema version, feature-schema version, policy
version, or historical record changes in 5B-1A.

Sprint 5B-1B-R does not revise these contracts. It versions only offline
evaluation manifests and call eligibility. The request/generation schemas,
typed-plan authority, provider catalog, validator behavior, public APIs, and
saved historical metadata remain unchanged.

## Sprint 6A Learning Studio contracts

Learning Studio adds four V2 routes:

- `GET /api/v2/learning/catalog` returns schema version, catalog digest, and
  the strict catalog; it is public, cacheable, and carries a digest ETag.
- `GET /api/v2/learning/content/{content_id}` returns one strict lesson without
  changing progress; it is public and cacheable.
- `GET /api/v2/learning/progress` returns only the authenticated user's bounded
  activity/concept summary and deterministic recommendation; it is private and
  no-store.
- `POST /api/v2/learning/progress/events` accepts one UUID-idempotent answer or
  completion event and returns server-derived correctness and bounded progress;
  it is authenticated, ownership scoped, CSRF protected on Web, and no-store.

The schema version is `2.0.0`; the catalog version is
`learning-studio-catalog-2.0.0`. Components use a strict discriminated union.
The client supplies only answer IDs; correctness, explanation, available
points, and XP authority remain in the validated server catalog. V1 contracts
and result/model/feature/policy versions do not change.

## Sprint 6B Interactive Games contracts

`GET /api/v2/learning/games/catalog` returns the strict game catalog, digest,
and schema identity. `GET /api/v2/learning/games/{game_id}` returns one validated
game or the existing safe not-found error. Both routes are public, cacheable,
ETag-backed, and contain only authored synthetic content.

Game schema `1.1.0` and catalog `learning-games-catalog-1.1.0` define exactly
four game kinds, bounded challenge/options/text fields, difficulty and surface
enums, correct-option authority, feedback, safe habits, and governed concept
IDs. Existing private `POST /api/v2/learning/progress/events` adds the
`game_challenge_answered` and `game_completed` event kinds. Clients submit IDs,
not trusted scores; the backend validates catalog/version/challenge/answer
relationships and derives correctness, points, explanation, XP, and progress.
The additive contract does not alter `/api/v1` or any detector/result schema.

The `1.1.0` minor contract adds typed `decision_branches` for
`What Would You Do?`. Each of three opening choices has a narrated consequence
and exactly two terminal options: one `SUCCESS` and one `FAIL`. Only a terminal
option ID may be submitted for authoritative scoring. The server rejects an
opening-choice ID as an answer, derives the ending from the catalog, and never
trusts a client-supplied success flag. `FIND_CLUES` authority may contain one or
more IDs so authored scenes can vary from a single decisive clue through four
clues; zero-red-flag controls use an explicit `No suspicious clue` answer.

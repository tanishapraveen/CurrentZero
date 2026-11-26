# V2 Privacy and Security Plan

## Status

This is a Sprint 0 threat and data-boundary plan. It does not enable a feature,
provider, dataset, or new collection practice.

## Preserved controls

- Raw URLs, messages, QR images/payloads, screenshots, credentials, tokens, and
  unrestricted AI conversations remain excluded from logs.
- Web authentication stays in HttpOnly cookies with CSRF protection; native
  bearer credentials stay in the secure-session vault.
- Every private lookup and mutation verifies ownership on the backend.
- Suspicious destinations remain inert and are never automatically contacted.
- Private results use no-store response controls.
- Account deletion and retention cleanup extend to every new owned record.
- Production fails closed for placeholder classification and unsafe settings.

## Signed-out device storage

Approved local persistence is limited to:

- onboarding dismissed/completed state;
- reduced-motion preference;
- another strictly presentational accessibility preference only after it is
  documented and justified.

Signed-out analyses, analysis history, Knowledge Check history, Skill Map,
learning progress, recommendation profiles, screenshots, QR payloads, messages,
URLs, and behavioral analytics remain session-only by default. No later sprint
may expand this list through a generic preferences store.

Account-owned progress continues in PostgreSQL under existing ownership,
retention, and deletion controls.

## Home data-state matrix

| Home area | Signed out | Signed in, no activity | Signed in, with activity |
| --- | --- | --- | --- |
| Welcome / Analyze | Immediate enabled Analyze action; no account requirement | Same action | Same action |
| Analyzer shortcuts | URL, QR, and Message; Screenshot hidden while backend flag is false | Same | Same |
| Screenshot preview | Absent in normal builds; explicitly marked disabled preview only in internal preview mode | Same | Same |
| Trust statement | Explain passive checks, uncertainty, no safety guarantee, and no automatic raw persistence/provider upload | Same | Same |
| Continue Learning | Public starter lesson, explicitly not personalized | Honest “not started” state and a starter lesson | Actual unfinished lesson or omitted if none |
| Skill Map preview | Explain account benefit without fabricating state; no locally persisted progress | `New`/not-started state derived from real empty account progress | Actual account-owned skill summary |
| Recent Analyses | Not shown as persistent history; current-session return navigation may retain in-memory state only | Helpful empty state; no fake record | Minimized owned previews only: analysis ID, input type, risk label, time, and safe non-raw descriptor |
| Daily scenario | Optional public deterministic scenario; no persistent attempt | Same, unless an account attempt contract is approved | Same content with account-owned completion only when implemented |
| Recommended lesson | Public starter recommendation labeled as general | General starter suggestion, never labeled personalized | Actual recommendation plus a controlled reason such as “Based on a missed URL-structure check” |
| Safety tip | Reviewed public content | Same | Same |
| Review missed | Omitted or explains that sign-in enables saved learning; no invented mistake | Helpful empty state | Only real incorrect attempts owned by the account |
| Sign-in benefit | Gentle, non-blocking explanation | Not applicable | Not applicable |

Home orchestration must not receive or display raw submitted content. Recent
previews use categorical/minimized data; a full owned result is retrieved only
after explicit navigation.

## Home failure-state plan

| State | Required behavior |
| --- | --- |
| Loading | First viewport and Analyze actions render immediately. Independent lower cards use named, non-flashing progress semantics and do not fabricate values. |
| Unavailable capability | Hide its normal action. An internal preview may show a disabled, explicitly unavailable card. Backend rejects direct calls with a typed response. |
| Offline | Explain that analysis needs the local/service connection. Show only genuinely cached or bundled public learning content. Never show stale progress as current without a label. |
| Expired anonymous session | Begin a new anonymous session safely; do not claim prior session history or transfer eligibility. |
| Expired authenticated session | Keep public Home content and Analyze entry available; account-owned cards request sign-in again without turning logout into an error. |
| Partial data | Render successful cards and a local retry on failed cards. Do not block Home or merge partial values into a fabricated summary. |
| Error | Calm typed message, local retry, no private payload, status code, stack trace, or existence disclosure. |
| Empty | Describe what will appear after real activity and provide an appropriate next action. Never synthesize progress, history, or personalization. |

## Feature-flag classification

The classifications are cumulative. “Planned” means the flag does not exist in
Sprint 0.

| Flag | State | Classification | Enforcement and default |
| --- | --- | --- | --- |
| `ENABLE_ACCOUNT_SYSTEM` | Existing | backend capability; security/privacy boundary; production-gated | Backend controls routes/credentials; false allowed; production secrets required only when true |
| `ENABLE_AI_INVESTIGATOR` | Existing | backend capability; experimental | Currently controls the optional external boundary; deterministic fallback remains available |
| `ENABLE_ACTIVE_INSPECTION` | Existing | security boundary; experimental; production-gated | Must remain false; V2 does not approve the active-inspection gate |
| `ENABLE_SCREENSHOT_ANALYSIS` | Existing | backend capability; security/privacy boundary; experimental | False until Sprint 4A passes; direct disabled calls fail closed |
| `ENABLE_V2_SHELL` | Planned | presentation-only; experimental | False until Sprint 1; Flutter value is not authorization |
| `SHOW_INTERNAL_PREVIEW_CARDS` | Planned | presentation-only; experimental | False; forbidden outside explicit development/internal-preview profile |
| `ENABLE_V2_RESULTS` | Planned | presentation plus backend capability; experimental | False until Sprint 2 composition contracts pass |
| `ENABLE_EMPIRICAL_PREDICTOR` | Planned | backend capability; security boundary; production-gated | False; requires integrity-valid approved artifact and matching schemas/calibration |
| `ENABLE_LIVE_QR` | Planned | presentation plus device/privacy capability; experimental | False until Sprint 4B; camera permission never inferred from Flutter flag |
| `ENABLE_EXTERNAL_AI_PROVIDER` | Planned | backend capability; privacy boundary; experimental; production-gated | False; requires approved provider, backend credential, minimized payload, timeout, and fallback |
| `ENABLE_V2_LEARNING_STUDIO` | Planned | presentation plus content capability; experimental | False until Sprint 6A |
| `ENABLE_V2_PERSONALIZATION` | Planned | backend capability; privacy boundary; experimental | False until Sprint 7; requires progress controls and recommendation reason |
| `ENABLE_STRUCTURED_FEEDBACK` | Planned | backend capability; privacy boundary; experimental | False until Sprint 3C; category-only by default |
| `ENABLE_RESEARCH_DONATION` | Planned | security/privacy boundary; experimental; production-gated | False; requires separate unselected consent, terms, retention, withdrawal, and deletion |
| `ENABLE_PRODUCT_ANALYTICS` | Planned | privacy boundary; production-gated | False; requires approved event schema/provider and excludes private analysis data |
| `ENABLE_PRODUCTION_EMAIL` | Planned | backend capability; production-gated | False; requires approved provider, secret, domain, retention, failure, and abuse review |

Sprint 5 must decide whether `ENABLE_AI_INVESTIGATOR` becomes a compatibility
alias for `ENABLE_EXTERNAL_AI_PROVIDER`; it must never disable the deterministic
fallback or ambiguously authorize provider use.

## Valid and invalid combinations

- V1 compatibility: every planned V2 flag false; existing V1 account behavior
  remains independently configurable.
- Internal V2 UI preview: V2 shell may be true and preview cards may be true
  only in a non-production internal-preview profile. Screenshot backend stays
  false and no upload path exists.
- Screenshot enabled: the backend capability and approved client surface must
  both be available. A Flutter-only true value never bypasses the server.
- Empirical classification: requires an approved, integrity-valid artifact,
  exact feature/calibration compatibility, and a non-placeholder production
  profile. Missing or research-only metadata blocks startup.
- External AI: requires the provider flag, approved adapter/configuration, and
  deterministic fallback. It never enables classification.
- Research donation: requires structured feedback plus explicit per-donation
  consent. Analytics consent cannot substitute for research consent.
- Production analytics/mail: each requires its own approved provider and
  secrets. Neither may be silently enabled because a production environment is
  selected.
- Public production: rejects internal preview cards, debug, development
  predictor, unapproved empirical artifact, missing database/auth secrets,
  unsafe credentialed CORS, unapproved providers, and active inspection.

## New threat boundaries

| Boundary | Primary risks | Required controls before enablement |
| --- | --- | --- |
| Home aggregation | existence leakage, stale identity, overcollection | ownership-scoped minimized DTOs, independent partial failures, no raw preview |
| Empirical data/model | license breach, live-link contact, leakage, poisoning, false claims | source approval, inert storage, campaign-aware splits, final-test isolation, integrity, model/dataset cards |
| Structured feedback | raw-content leakage, retaliation/existence inference | fixed categories, ownership, rate limits, no raw default, deletion/retention |
| Screenshot/OCR | private images, decompression, malicious files, OCR errors, provider upload | file limits, safe decode, request-lifetime bytes, confidence/source labels, local-first review, no logs |
| Live camera | permission surprise, background capture, inaccessible camera-only flow | just-in-time explanation, explicit capture boundary, no background recording, picker/manual alternative |
| Investigator free text | prompt injection, private reproduction, unrelated use, provider retention | bounded topics, evidence-ID validation, input/output limits, redaction/minimization, timeout/fallback |
| Learning animations | flashing/motion harm, inaccessible information | no flashing/required autoplay, controls/captions, reduced-motion and static equivalent |
| Recommendations | opaque profiling, manipulation, stale inference | approved signals only, visible reason, disable/clear controls, no guilt/competition |
| Production services | secret leakage, account abuse, data residency, loss | approved providers, secrets manager, monitoring, backups, restore tests, abuse controls, incident runbooks |

## External approval checkpoints

Before adoption, the sprint report must return for explicit approval with:

- dataset source/publisher/license/rights/dates/labels/privacy/size/live-link,
  duplication, storage, deletion, and leakage-control plan;
- OCR/vision/camera/image library maintenance, license, local/provider
  processing, privacy, platform support, binary size, performance, native
  dependencies, accessibility, and offline behavior;
- AI provider/model, cost, region, retention, training/data-use policy, safety,
  structured output, timeouts, exact sent/never-sent data, and fallback;
- production mail, analytics, deployment, secret, monitoring, backup, error
  reporting, or signing provider terms and data flow;
- third-party font, illustration, animation, or learning asset provenance and
  license.

No ordinary feature approval implicitly approves an external provider or raw
research donation.

## Sprint 2 implemented boundary

The V2 composition route is private/no-store, ownership-scoped, CSRF-protected
for Web mutations, deterministic, and non-persistent. It receives only a
trusted minimized snapshot and returns no analysis/session reference. A tested
deny-list prevents raw message, address, phone, credential, verification-code,
QR image/payload, full private URL/query/fragment, user-email, cookie, token,
or session data from entering the response.

Action provenance and evidence-ID grounding prevent the composition layer from
inventing a conflicting action or unsupported claim. Catalog-only synthetic
Safer Examples never transform private submissions. Ordinary logs template the
resource path and exclude the reference. The Web cookie path is `/api`, while
HttpOnly, SameSite, production Secure, CSRF, explicit credentialed CORS,
expiry, and deletion controls remain enforced.

No provider, dataset, migration, analytics event, persistent record, external
AI call, active inspection, screenshot, or destination request was added.

## Sprint 3A documented boundary

`V2_DATASET_GOVERNANCE.md`, `V2_EXPERIMENT_PLAN.md`, and
`V2_MESSAGE_PREPROCESSING.md` define the pre-download research boundary. Every
source remains unapproved for acquisition until its specific rights,
provenance, privacy, label, grouping, retention, and integrity questions pass.

Message placeholders preserve category presence while excluding literal
private values. User context is not a model feature. Dataset records cannot
trigger destination traffic, and learned coefficients/importances cannot
replace deterministic user-facing evidence. No runtime control, provider,
dataset, dependency, secret, migration, or API contract changed.

## Sprint 3B-URL implemented research boundary

Only the approved official PhiUSIIL archive was acquired. Ingestion was
offline and inert: no URL was requested, resolved, rendered, followed, or
submitted to a third party. Raw URLs remain confined to the ignored source
archive and transient processing memory. The processed store contains only
the exact `url-lexical-1.0.0` feature vector, label, safe grouping identifiers,
and one-way source-record identifiers. Quarantine records contain a one-way
raw-value digest and reason codes, not the rejected value.

Privacy screening excluded 8,472 records, including matches for phone numbers,
email addresses, token-like strings, sensitive query names, private-network
identifiers, embedded credentials, and verification codes. A further 11 rows
were excluded because their approved feature vector could not be reproduced.
Repository and processed-store scans found no tracked dataset, raw URL, private
query, credential, or generated empirical artifact.

The final-test partition remains split between an unlabeled feature vault and a
separate label vault. No training or evaluation path joins them, the unseal
registry is absent, and no final-test score was produced. The research
candidate is blocked from artifact approval because the source-format shortcut
diagnostic materially changed validation performance. No runtime detector,
production configuration, API contract, active inspection, external AI, or
message analyzer changed.

## Sprint 3B-URL-R controls

The remediation run is fail-closed under the destination-network guard and
uses only minimized derived fields. Its final approval/registry paths are
isolated from the original experiment and remain absent. Privacy-safe domain
ranks replace domain values. Generated databases, arrays, reports, and source
files remain ignored. The independent-source proposal does not authorize a
download and will require a new raw-URL quarantine and deletion approval.

## Sprint 3B-URL-X2A controls

The approved PhreshPhish TRAIN acquisition projected only five reviewed
columns from the pinned revision through exact sparse ranges. It transferred
zero HTML, produced no transport cache, retained no raw URL, and contacted no
submitted destination. PhiUSIIL NON-FINAL and PhreshPhish TRAIN then shared
the same application parser, unchanged lexical extractor, privacy redaction,
representation, grouping, and network-denial path.

The ignored derived database contains no raw URL component and is private-
research-only. A component-aware audit found no residual query, fragment, or
userinfo value in six character representations. Mixed labels are quarantined,
source/target are diagnostics only, no source is a classifier feature, and no
model or product code was changed.

## Sprint 6A Learning Studio boundary

Public catalog content is project-owned, synthetic, non-personal, cacheable,
and usable from the bundled snapshot. It contains no submitted URL, message,
QR image, screenshot, analysis ID, account identifier, or external link.

Anonymous visited lessons, answers, reveals, flashcard position, and completion
are memory-only. They are cleared at an account-state change and are never
silently attached to an account. Opening a lesson creates no database row.

Authenticated progress is limited to stable activity/content/component and
concept IDs, earned/available point counts, bounded XP, status, and timestamps.
It excludes question text, answer text, raw analysis content, and account
credentials. Web mutations use the existing CSRF-protected HttpOnly-cookie
boundary; native requests use the existing bearer vault. Repository queries
scope every row to the authenticated user, and existing account deletion
cascades cover both new tables.

Public catalog responses are cacheable with an ETag. Owned progress responses
remain `private, no-store`. Dynamic content identifiers are templated in safe
request logging. No destination contact, external provider, analytics, AI, or
new secret is introduced.

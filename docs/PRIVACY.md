# Privacy

## Saved-result viewer — 2026-10-18

Main History reuses the minimized owned-result response, not a reconstruction of
the submitted message/image. The viewer captures the signed-in owner and drops an
in-flight result if that owner changes or signs out. No new storage, logs, external
transmission, or anonymous-to-account transfer is introduced.

## Guided choices correction — 2026-10-14

The current exercise replaces both editable text fields with reviewed clickable
transformations of the route-memory original. No extra raw-content retention or
external contact is introduced. Styling choices cause no analyzer request.
Text-changing choices use the existing passive analyzer/security path. Image or
historical inputs without a retained original use a labeled teaching example;
they neither prompt for private text nor pretend to rescore the original image.
Out-of-order responses cannot overwrite the currently selected choice.


## Detector comparison working copy — 2026-10-14

The owner approved temporary route-memory retention of the successful URL or
message submission for Try a change. No local/session storage, preference,
analytics, history or log write is added. Text controllers are cleared/disposed
on unmount; leaving/refreshing loses the working copy. Edited submissions use
the existing analyzer API and its existing minimization and ownership controls.
Comparison does not automatically save either analysis to account history.
QR images and screenshots are not retained for comparison; users explicitly
paste two text versions, labeled as text-only analysis. No new external contact
or provider transmission is introduced.


## V2 Sprint 0 privacy planning

Sprint 0 collects or persists no new data. Signed-out device persistence is
planned only for onboarding completion, reduced-motion preference, and a later
explicitly justified presentational accessibility preference. Signed-out
analyses, history, learning/Knowledge Check/Skill Map progress,
recommendations, screenshots, QR payloads, messages, URLs, and behavioral
analytics remain session-only by default.

The complete Home-state matrix, new threat boundaries, feature-flag privacy
classification, and provider/research-consent checkpoints are documented in
`V2_PRIVACY_SECURITY.md`. All V1 minimization, ownership, retention, deletion,
logging, and no-store controls below remain in force.

## V2 Sprint 6B game-data boundary

Game catalogs contain only committed synthetic educational content. Anonymous
answers, scores, and progress remain in Flutter memory for the current session
and are not silently transferred to an account. Authenticated progress stores
only versioned game/challenge/answer identifiers, derived correctness/best
result, bounded XP, and governed concept evidence through the existing owned
Learning Studio tables. It stores no pasted message, URL, QR image/payload,
screenshot, free-text answer, provider prompt, or behavioral analytics. Account
deletion retains the existing database cascade. No external provider or
destination receives game data.

## Sprint 5 persisted-data boundary

PostgreSQL stores normalized account identity, password hashes, opaque-token
digests, minimized structured analysis snapshots, saved-history metadata,
Knowledge Check outcomes, aggregate topic progress, bounded idempotency hashes,
rate-limit counters, and allowlisted audit categories. It does not store raw
passwords, session credentials, CSRF tokens, full email/SMS bodies, QR images,
decoded QR payloads, private query strings, or full submitted URLs.

Temporary analysis rows have a fixed expiry and remain session-owned. Saved
rows exist only after explicit Save or an explicit selected transfer. Account
deletion uses cascading foreign keys for sessions, saved analyses, attempts,
progress, account tokens, and transfer records. Rate-limit and security-audit
rows retain only purpose-separated keyed pseudonyms and have independent
bounded expiry.

Default Sprint 5 retention is:

- anonymous and unsaved authenticated structured analyses: 24 hours;
- anonymous sessions: 24 hours;
- authenticated sessions: 30 days;
- optional dormant verification codes, only if explicitly requested: 24 hours;
- password-reset codes: 30 minutes;
- transfer idempotency records and rate-limit windows: 24 hours;
- allowlisted security audit rows: 90 days;
- explicitly saved minimized analyses and aggregate progress: until account
  deletion.

`scripts/cleanup_retention.py` deletes expired rows transactionally and emits
only category names and counts. PostgreSQL cascading deletes remove a deleted
user's sessions, saved analyses, Knowledge Check attempts, topic progress,
one-time tokens, and transfer records. An unlinked anonymous session may live
until its ordinary expiry; it is not silently attached to the account.

Web cookies and Android bearer credentials are never placed in URLs, response
logs, analytics, ordinary preferences, or repository files. The Android
adapter stores them only through its secure-storage interface. The Web app
retains CSRF tokens in memory and cannot read HttpOnly credentials.

Registration does not generate a verification token or development email.
This removes unnecessary account-token and Mailpit data from normal onboarding.
Password reset still creates one expiring, one-time digest and a development
Mailpit message when the user explicitly requests recovery.

## Data minimization

Through Sprint 2, URL input exists only for the HTTP request lifetime. It is
not persisted, sent to an external service, included in structured logs, or
returned as a clickable action. Normalized URL data and extracted features also
remain request-lifetime data.

Approved configurable V1 retention targets are:

- Raw QR bytes, message bodies, and full URLs: request lifetime only.
- Anonymous structured results: 24 hours.
- Explicitly saved authenticated structured results: until deletion.
- Privacy-safe operational/security logs: 30 days.
- Expired session, reset, and verification records: periodic deletion.

History must never persist raw messages, images, private decoded QR text, query
strings, fragments, full private URLs, passwords, or verification codes.

Sprint 2 has no persistence, user accounts, analytics, LLM provider, or third-
party analysis service.

Sprint 2 lexical extraction uses query length, parameter count, and matched
reviewed query-key tokens only. Query values, user-information values, and the
full URL are not copied into features or evidence. Evidence may include the
registered domain when it is necessary to explain a domain-level observation.

Sprint 3 QR bytes are base64-decoded into a bounded request-local buffer. Image
streams and decoded pixel objects remain in memory, are closed promptly, and
are never intentionally persisted or logged. The application overwrites its
owned mutable byte buffer on exit as a best effort, but Python, Pillow,
ZXing-C++, and memory allocators may create other copies; forensic zeroization
is not guaranteed. The enforceable privacy boundary is no intentional
persistence, no temporary-file creation, no raw-input logging, and prompt
release of references after request processing.

Base64 increases the HTTP representation relative to the decoded image and can
temporarily coexist with decoded bytes, loaded pixels, grayscale input, and
native decoder copies. Encoded-body, decoded-byte, dimension, pixel, frame, and
decoded-text limits bound the request-processing lifetime; they do not imply a
single-copy memory guarantee.

Message URL candidates and normalized deduplication keys are request-lifetime
internal objects whose representations hide raw values. Public URL sub-results
contain structured passive findings, never the extracted full URL, private
query value, or fragment. Safe failures expose a category and occurrence index
only.

Email/SMS bodies and bounded displayed-sender, subject, organization, and the
two discrete context selections exist only during request processing. The
Flutter message form does not collect free-text source, sender-claim, or
requested-action context. Submitted values are not persisted or logged. The
technical message object hides private fields from its
representation, and the public response contains only safe indicator counts,
categories, action summaries, evidence IDs, structured URL findings, and a
generic statement that context was supplied. Returned evidence does not
include full codes, credentials, financial identifiers, phone numbers, email
addresses, private URLs, or message excerpts.

Flutter holds a selected QR image only while previewing and submitting it. The
QR controller overwrites its mutable byte list as a best effort and releases it
after either success or failure; leaving the QR page also clears a pending
selection. A successful email/SMS analysis clears the message body, displayed
sender, subject, organization, and optional context selections from the form.
Switching away disposes that feature page and its controllers. These controls
prevent intentional retention but cannot erase framework, renderer, encoded
HTTP body, plugin, or native-library copies with forensic guarantees.

Sprint 4 analysis references retain a minimized structured snapshot for at
most 30 minutes in process memory. The snapshot excludes evidence observed
values, raw input, user-context text, QR payloads and images, full URLs, query
values, fragments, and nested message URL data. The temporary client token is
returned to the client but the store retains only its SHA-256 digest. Neither
analysis IDs nor temporary session identifiers are allowed logging fields.
Capacity eviction and backend restart remove snapshots without persistence.

The deterministic Investigator operates only on that minimized snapshot and
local catalog text. It sends nothing to an external provider and does not
reintroduce omitted observed values, raw inputs, decoded content, user-context
text, or destination strings into its report.

The optional-provider payload is smaller still: it contains IDs and enums but
not the analysis ID, temporary session ID, evidence title/explanation,
unavailable-check reason, uncertainty prose, recommended-action prose, raw
content, or destination. Sprint 4 includes no real external provider, so no
analysis-derived data leaves the backend in the delivered configuration.

Knowledge Checks and Today You Learned use only catalog text plus allowlisted
concept and evidence IDs from the minimized snapshot. They do not return raw
inputs, evidence observed values, evidence prose, private user-context text,
decoded QR content, or destination strings. Answer evaluation is stateless and
does not persist an attempt during Sprint 4; authenticated progress storage is
Sprint 5 scope.

Private educational responses carry `private, no-store, max-age=0` plus
`Pragma: no-cache` and vary on the temporary session. This prevents shared
cache reuse and instructs browsers not to store the temporary report or answer.
Static Learn content contains only reviewed catalog material and is separately
cacheable for one hour. Flutter uses a dedicated public request path for Learn
and does not send the in-memory temporary-session token to those endpoints.

Analysis IDs in education route paths are replaced with the generic literal
`{resource_id}` before request logging. Temporary session headers, answer
values, report content, concept content, and learned summaries are absent from
normal request logs.

## Sprint 6 research-data boundary

The only committed research input is a 40-record, locally authored inert URL
fixture. It has no personal data, private message, QR image, credential,
verification code, tracking value, or active destination. Its manifest records
origin, ownership, permitted use, labels, limitations, privacy review, and
digest.

`ml/data/raw`, `ml/data/external`, `ml/data/processed`, `ml/runs`, and generated
artifact directories are ignored. No external dataset is approved or present.
Any future source requires separate governance, license, consent/privacy,
retention, access-control, deletion, and redistribution review before ingestion.

The pipeline does not log raw URLs or make network requests. Reproducible
scientific outputs contain nonprivate record IDs, feature values, relationship
identities, metrics, parameters, versions, and digests. They contain no account
or anonymous-session identity and cannot be attached to a user. Generated
acceptance artifacts/runs were removed after their hashes were recorded.

## Sprint 7 lifecycle verification

- URL query/fragment values, message bodies, decoded QR content, QR bytes,
  passwords, one-time codes, cookies, bearer credentials, CSRF values, and
  external-provider keys are excluded from normal structured logs.
- Anonymous and authenticated private responses use centralized no-store
  headers. Public Learn responses remain separately cacheable because they
  contain only reviewed static content.
- QR image state is bounded and released promptly without application-created
  files; raw message bodies and full private URLs are not stored by default.
  Saved records retain minimized structured outcomes/version metadata.
- Anonymous sessions, account sessions, one-time codes, idempotency records,
  audit events, and rate-limit windows are covered by bounded retention.
  Account deletion revokes sessions and removes/anonymizes owned personal data
  under tested foreign-key and concurrency behavior.
- The synthetic backup/restore drill first proves its source contains no real
  email, private URL/message/QR content, credential, active secret, or
  production data. Its temporary dump and databases are removed.

No analytics, external AI provider, threat-intelligence service, active URL
fetch, screenshot store, or production research dataset receives user data in
the candidate configuration.

## V2 Sprint 2 result composition

The result-experience service receives only the existing minimized trusted
snapshot. It stores nothing, consumes no reference, sends nothing to an
external service, and returns no analysis/session reference. Flutter adapters
use already-returned safe detector facts and do not retain or reconstruct URL,
message, or QR submissions.

Privacy tests reject any response containing a raw message body, submitted
address or phone number, credential, verification code, QR payload/image data,
full private URL, query string, fragment, user email, session identifier,
cookie, or token. Evidence IDs, concept IDs, bounded observed values, and
source detector versions remain allowed. Safer Examples come from reviewed
synthetic catalog text rather than transformed user input.

Repository scans found no tracked sensitive environment file, secret-history
match, executable model artifact, or missing ignore probe. Normal logs retain
only templated resource paths and privacy-safe request metadata.

## V2 Sprint 3A research-data governance

No candidate source was downloaded. Future approved external/raw/processed
data, runs, and private/generated artifacts remain in the existing ignored
`ml/` locations, locally access-controlled and excluded from ordinary logs and
source control. Source-specific retention ends with its approved research or
rights window; deletion includes temporary extraction, caches, and derived raw
copies.

Raw URLs are never contacted. Literal URL/query/path values, addresses, phone
numbers, codes, account/reference identifiers, message IDs, and tracking
values must not enter learned message text, ordinary reports, or artifacts.
The draft message contract uses `<URL>`, `<EMAIL>`, `<PHONE>`, `<CODE>`, and
identifier-category placeholders so scientifically relevant presence remains
without the private value.

Every source requires explicit provenance, licence, privacy, duplicate/group,
storage, retention/deletion, and integrity approval before acquisition. No
private/leaked correspondence, credentials, malware binaries, or phishing kits
are admissible.

## V2 Sprint 3B-URL privacy outcome

Privacy scanning occurs on each raw URL before ordinary feature extraction.
From 235,795 PhiUSIIL rows, 8,472 were quarantined for apparent email/phone,
credential, token, verification-code, sensitive-query, or private-identifier
patterns; 11 more failed transformation. Quarantine storage contains only a
safe record ID, source label name, reason codes, and raw-value SHA-256.

The processed store contains no raw URL, path, query, fragment, user info, or
source filename. It holds derived vectors, safe label values, structure flags,
TLD category, and one-way digests. A literal URL-marker scan passed. Raw CSV,
processed databases, memory maps, reports, and candidate artifacts remain
ignored and local. Only aggregate counts/digests enter Git.

## V2 Sprint 3B-URL-R privacy evidence

The HTTPS control was derived from the already minimized feature database and
did not reconstruct raw URLs. Binary-safe scans found no URL-scheme marker in
the original or control minimized database or in the remediation report.
Domain concentration uses rank labels and aggregate shares only. The proposed
LegitPhish source was not downloaded; any future approval must separately
define raw-URL quarantine, local retention, and deletion.

## V2 Sprint 3B-URL-X0 privacy evidence

The safe manifest/evidence retain only paths, object/dataset digests, sizes,
aggregates, ranges, and measurements. Probe URLs were transient in memory and
never printed or persisted. HTML transfer and isolated cache/temp creation were
zero; review temporaries were deleted. Any full acquisition requires a new raw-
URL retention, quarantine, and deletion approval.

## V2 Sprint 3B-URL-X1 privacy evidence

X1 processed the approved URL projection transiently and applied the frozen
privacy quarantine before feature extraction and scoring. Of 168,060 observed
rows, 15,938 were quarantined for one or more declared patterns and 103 were
excluded for transform failure; their raw values were never logged or
persisted. The run retained only aggregate counts, digests, metrics, and safe
anonymous rank summaries. It created zero cache files, transferred zero HTML,
persisted no raw or derived row dataset, and removed its isolated runtime
directory. The local ignored consumption registry contains no raw URL.

## V2 Sprint 3B-URL-X2A privacy evidence

The shared `url-text-normalized-1.0.0` transform processed both PhiUSIIL
NON-FINAL and PhreshPhish TRAIN URLs in bounded row lifetimes. It replaced
userinfo, private host forms, emails, phones, UUIDs, codes, long identifiers,
tokens, high-entropy private identifiers, query values, embedded URLs, and
fragment content before text persistence or hashing. Arbitrary query keys were
reduced to six reviewed categories.

PhreshPhish processing accepted 492,445 of 498,255 observed rows, privacy-
quarantined 5,541, and excluded 269 transformation failures. PhiUSIIL
NON-FINAL processing accepted 191,818 of 192,109 and privacy-quarantined 291.
Safe aggregate reason categories only are reported.

The final 684,263-row private SQLite store has no raw URL/query/fragment/
userinfo or HTML column. Its component-aware audit found zero residual query,
fragment, or userinfo values across all six representations, and no vocabulary
artifact exists. Hashing is explicitly not treated as anonymization or
encryption; privacy is established by redaction before hashing.

The ignored roughly 1.32 GB derived store is retained locally only for the
approved private X2B research window. It is not publicly redistributable and
must be deleted when that research/rights window ends. Transport caches were
not created, raw URLs were not logged, and submitted destinations were never
contacted.

## V2 Sprint 3B-URL-X2B privacy evidence

Only aggregate reports were added; no raw/readable URL, query value, fragment,
credential, token, row prediction, n-gram vocabulary, coefficient, or model
binary was persisted. Retain the ignored X2A database and X2B aggregates only
through 2026-09-10 unless explicitly extended; then delete them.
# Sprint 3C-A dark-inference privacy boundary

Raw URLs remain request-lifetime inputs. The canonical transform redacts
userinfo, query values, embedded destinations, emails, phone numbers,
verification-like codes, UUIDs, long numeric identifiers, and high-entropy
private identifiers before hashing. Sparse hash vectors and model signals are
not persisted.

The dark diagnostic allowlist contains only availability/status, duration,
threshold-trigger state, deterministic/research bands, bounded disagreement,
and research policy version. It excludes URL text, scores, probabilities,
thresholds, artifacts paths, evidence, and user identity. Application logging
does not enable this diagnostic sink by default. Tests prove no empirical field
enters PostgreSQL history, temporary snapshots, API responses, Investigator,
Knowledge Checks, or OpenAPI.

# Sprint 3C-B1M-R private-data boundary

No private SQLite training row was selected during reconstruction-protocol
development. Dtype discovery used only a locally constructed six-row sparse
matrix. The expected schema fingerprint was derived from committed schema code,
not the private database.

After the protocol commit, the permitted preflight is limited to SQLite schema
metadata, the seven dataset metadata key/value pairs, and aggregate
partition/source/class counts. It may not select URL-text representations,
feature blobs, record/digest fields, targets, or component IDs. It produces
only digests, byte count, schema metadata, and aggregate counts. B1 training
rows remain unavailable until separate approval.

The internal signal now distinguishes a linear decision score, uncalibrated
probability, and calibrated probability, but the existing diagnostic sink still
retains none of them. Public responses, PostgreSQL history, temporary snapshots,
Investigator, Knowledge Checks, and logs remain unchanged.

# Sprint 3C-B1M private-data boundary

B1 reconstruction streams only authorized development partitions and persists
no raw URL, normalized text, query value, fragment, credential, token, private
identifier, or row prediction. The private parity reference contains opaque
record IDs, sparse indices/values, expected probabilities, and threshold
outcomes only. Ordinary command output contains aggregate identities and
metrics, not coefficients, distributions, calibration parameters, private
paths, or parity rows.

The canonical artifact (4,198,832 bytes) and private parity/reproducibility
evidence remain ignored. The former retention-through-deadline decision for
the 1,323,446,272-byte development database and associated B1M private
evidence expired on 2026-09-10. The approved 52-file deletion was completed on
2026-09-13, three calendar days late, with no extension approved. The 27-file,
5,106,934-byte canonical artifact and aggregate-evidence inventory remains
private and ignored. See `SPRINT_3_RETENTION_DELETION_REPORT.md`.

# Sprint 3C-B shadow privacy boundary

The one-pass adapter emitted no row-level file. Exact probabilities existed
only in process memory for aggregate metrics. The report contains aggregates,
bins, intervals, digests, and gates only—no readable destination,
query/fragment, private identifier, feature blob, row score, or row probability.

Pre/post database SHA-256 and size matched at the historical shadow checkpoint.
The aggregate-only correction did not reopen the database. The database was
subsequently deleted under the September 13 retention closure.

# Sprint 4A screenshot privacy boundary

Raw screenshot bytes exist only for the current request and Flutter preview.
Flutter overwrites its selected byte buffer after Remove, successful/failing
analysis, navigation disposal, or controller disposal. The backend does not
write screenshots, OCR transcripts, OCR words/lines, geometry, EXIF, QR
payloads, full URLs, queries, fragments, credentials, codes, contact details,
or payment identifiers to the database or application logs.

Temporary and saved records contain only
`trusted-screenshot-snapshot-2.0.0`: bounded structured risk/confidence,
allowlisted evidence metadata, counts, stage outcomes, limitations, version
identities, and safe action metadata. Anonymous records retain the existing
expiry. Authenticated persistence happens only after explicit V2 Save. Account
deletion and existing ownership/retention controls cover saved screenshot
records. The OCR container receives only canonical grayscale PGM bytes and the
fixed minimal runtime environment, never application secrets.

# Sprint 5A Investigator 2.0 privacy boundary

Investigator requests and answers are request-local. Sprint 5A adds no
conversation table, transcript field, question/answer record, grounding-trace
record, or implicit learning event. Custom/guided question text, rendered
answers, analysis IDs, raw evidence values, and private analyzed content are
not ordinarily logged.

The minimized context structurally excludes screenshots, OCR transcript and
geometry, raw email/SMS bodies, unrestricted QR content, complete URLs,
query/fragment values, credentials, verification codes, cookies, tokens, and
unrelated account/history data. Screenshot education consumes only the
allowlisted derivative of `trusted-screenshot-snapshot-2.0.0`. Optional context
is limited to the typed expectedness value and cannot carry arbitrary prose.

Viewing or asking a question does not save progress. Existing explicit Learn,
Save, retention, ownership, and account-deletion boundaries remain unchanged.

Sprint 5A-HR1 adds no persistence or logging fields. Active questions exist
only in Flutter process memory for same-question depth regeneration. Screenshot
bare-domain extraction retains only the bounded domain candidate required for
passive subanalysis; it does not retain a bare path, query, OCR transcript, or
raw screenshot. The private Sprint 3 research area remains outside this flow.

# Sprint 5B-1A provider privacy projection

The optional wording boundary receives no raw analyzer submission, URL,
query/fragment, message body, screenshot, OCR text, QR payload, contact detail,
credential, verification code, account data, analysis ID, history, or device
identifier. Evidence prose is replaced with generic reviewed catalog text.
Only a question that passes normalization and the narrow privacy filter may be
included; it is marked non-representational, is not persisted, and is excluded
from ordinary metrics.

The future `safety_identifier` is `sid1_` plus a base64url SHA-256 HMAC over the
typed owner/session scope using a dedicated server-held key. It is separate
from authentication and ordinary telemetry. Anonymous scope is limited to the
existing anonymous session, so it creates no cross-session identifier. Key
rotation breaks provider-side continuity by design and must be coordinated as
a privacy/security event; the raw scope and pseudonym are never logged.

No external request occurs in 5B-1A. A later authorized OpenAI evaluation would
still be subject to ordinary abuse-monitoring retention of up to 30 days under
the documentation retrieved 2026-08-27. `store=false` is not ZDR. Institutional
or minor-facing activation remains a separate legal/governance checkpoint.

# Sprint 5B-1B-R corpus privacy result

All repaired artifacts are synthetic. The 173 potential provider-bound cases
exclude user submissions, raw analyzed content, complete URLs, screenshots,
OCR, message bodies, QR payloads, contacts, credentials, codes, tokens,
account/history data, device identifiers, and Sprint 3 private data. Every
materialized request passes the unchanged allowlisted privacy projector.

The 13 questions intentionally containing prohibited patterns remain local and
are never projected. The six output fixtures are local fake-provider data. The
qualification path reads neither provider credentials nor runtime secrets and
makes no external request. Provider attempts remain zero and no evaluation
payload, response, identifier, or secret was logged or persisted.

# Sprint 5B-1C diagnostic privacy result

The one authorized case-5 replay used only the frozen synthetic evaluation
fixture. No real-user, production, Sprint 3 row-level, sealed-test, private
URL/message/screenshot/QR, credential, or B1 reconstruction data entered the
request. Normal product provider use remained disabled.

The ignored local diagnostic retains only the parsed synthetic response,
returned IDs, validator trace/rule IDs, usage, and a value-blind request-shape
audit. It contains neither credential value, authorization header, safety
identifier, arbitrary provider header, nor real-user data. Generated provider
prose is not committed. This single diagnostic does not authorize continued
provider evaluation or product activation.

# Sprint 5B-1D EVAL3 privacy result

EVAL3 used only the frozen synthetic provider projection and stopped after six
calls on the first blocking grounding failure. No normal-user, production,
Sprint 3 private, sealed-test, raw URL/message/screenshot/QR, account, history,
credential, or verification-code data entered the provider path. Normal product
provider use remained disabled.

The evaluation process cleared its process-local credential references and
stopped. The user's approved server-side environment remains outside repository
control and was not modified. Exact-secret, authorization-header, and retained
safety-identifier scans returned zero matches in tracked files and generated
EVAL3 evidence. The ignored evidence contains synthetic generated wording for
local audit; no provider wording is committed.

## Sprint 6A learning data

The bundled/public catalog contains only reviewed project-authored educational
content. Anonymous learning activity is held only in Flutter memory and is not
written to browser storage, device storage, logs, or PostgreSQL. It is cleared
across sign-in/sign-out boundaries rather than transferred.

Owned progress stores categorical IDs, status, numeric evidence/XP, and
timestamps. It stores no raw message, URL, QR image/payload, screenshot,
question wording, answer wording, credential, token, or arbitrary free text.
Opening content is not persisted. Account deletion cascades to Learning Studio
progress. Private responses use no-store; public content may be cached.

## Guided-answer reuse and teaching changes — October 17, 2026

Previously received guided Investigator answers are retained only in the current
controller's memory (maximum 45), scoped to one analysis. They are cleared on
controller disposal and are never written to browser/device storage. Custom
questions are excluded. Hidden result activities are not focusable or exposed
through accessibility while hidden.

Click-only teaching rewrites use the existing in-memory input and existing local
analysis endpoint. Message URL/email tokens are preserved, never opened. No
new raw-input retention, outbound destination request or external AI is added.
Missing QR/screenshot/history originals stay missing and are labeled as examples.

## Clue-scene input labels — October 17, 2026

The current result's clue scene displays the URL/message already held in that
page's memory as inert text. It is not written to browser storage, logs, saved
history, or a new API field. QR/screenshot results retain only the selected
filename locally until replacement, removal or controller disposal. Image bytes
are still zeroed and released as soon as analysis finishes. A saved result with
no original input says it is unavailable; extracted evidence never substitutes
for the original submission. This display change adds no provider transmission.

## QR website-address exercise — October 18, 2026

The owner approved returning a minimized website address for the QR exercise.
It includes scheme, registered domain or numeric address, and port; subdomains,
paths, user-information, query and fragment are removed. Unknown unregistered
hostnames have no preview. The UI labels it “Website address from your QR,” not
the full link. It is held only in the current result's memory and is omitted
from `TrustedAnalysisSnapshot`, saved history and Investigator inputs. Exercise
changes go only to the existing passive URL analyzer, never to the destination.
No image retention or browser storage is introduced. New-analysis replacement
or page disposal discards the preview. Non-link/old saved QR results have no
exercise. First quiz attempts remain authoritative; retries are local practice
and send no new progress records.

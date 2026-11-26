# Privacy data-flow inventory

The Development V1 research-demonstration release minimizes raw inputs and
persists structured outcomes.
Values marked **never persisted** can still exist briefly in process memory and
transport buffers; this is not a claim of forensic memory erasure.

| Data | Entry | Processing | Persistence | Logging | Expiry/deletion |
|---|---|---|---|---|---|
| URL | analysis request | passive normalization and lexical features | raw URL and query are never stored; minimized evidence snapshot only | path template, status, duration, request ID only | anonymous snapshot expires; saved snapshot removed with account |
| QR image | base64 request | bounded decode in memory; decoded URL reuses URL analyzer | image and decoded payload never stored; classification/evidence only | image/payload never logged | references released after request; snapshot follows ownership policy |
| Screenshot image | raw PNG/JPEG request body | bounded decode and normalization in the API; QR locally decoded; canonical PGM sent to a one-shot, network-disabled OCR worker | image, PGM, OCR text, and extracted URLs are never stored; authenticated explicit Save retains only a minimized trusted snapshot | image, OCR text, extracted URLs, and private request content are never logged | Flutter overwrites its byte buffer after removal, analysis, navigation, or disposal; backend references are released after the request; saved snapshot follows ownership policy |
| Email/SMS text | analysis request | bounded phrase and URL analysis in memory | body, sender text, subject, and extracted URLs are never stored; minimized evidence only | body and metadata never logged | snapshot follows ownership policy |
| Optional user context | analysis request | creates explicitly user-provided caution/summary | raw context is not stored; only a boolean and safe evidence where applicable | never logged | snapshot follows ownership policy |
| Password | registration/login/reset/deletion | bounded validation and Argon2id verify/hash | Argon2id hash only | never logged or rendered in errors | deleted with account |
| Session/access credential | cookie or header | HMAC digest lookup | digest only | never logged | expiry, logout/revocation, reset, deletion, retention cleanup |
| CSRF credential | response/header | HMAC comparison to session-bound digest | digest only | never logged | session expiry/revocation/deletion |
| Verification/reset code | email/request | purpose-separated HMAC lookup | digest, purpose, expiry, consumed timestamp | never logged | single use, replacement, expiry, retention, deletion |
| Email address | account form | normalized comparison plus display value | required account identifier | never included in request log or audit subject | deleted with account |
| Saved analysis | explicit save/transfer | immutable trusted snapshot | structured evidence, result metadata, no raw input | analysis ID is not in normal request path logs | retained until account deletion |
| Anonymous analysis | analysis request | same minimized snapshot | session-owned, explicit expiry | no raw input | default 24 hours, then retention cleanup |
| Knowledge attempt/progress | answer submission | server-grounded correctness and counters | selected option, concept, correctness, timestamps | not in normal request logs | deleted with account |
| Security audit event | security-sensitive action | purpose-separated pseudonymous subject | category, outcome, pseudonym, timestamp, expiry | not duplicated with personal values | default 90 days, then cleanup; account deletion does not reverse a non-identifying security event |
| Rate-limit bucket | bounded account action | atomic PostgreSQL window counter | purpose-separated HMAC subject and counts | only activation category is audited | default 24 hours, then cleanup |
| Development email | explicit password reset; dormant verification only if directly requested | local SMTP to Mailpit | Mailpit local development store | application does not log body/code | clear local Mailpit data/Compose volume during cleanup |

All analysis, account, history, progress, and transfer responses use
`Cache-Control: private, no-store, max-age=0` and `Pragma: no-cache`, including
structured error responses. UUID resource identifiers are replaced with
`{resource_id}` before request paths reach structured logs.

## Trust boundaries

1. Flutter treats everything bundled into the app as public and stores native
   bearer credentials only in process memory in V1.
2. FastAPI validates size and schema before analysis, authorizes ownership on
   the backend, and never trusts client-supplied result evidence.
3. PostgreSQL stores account records and minimized snapshots. Repository
   predicates and database constraints enforce ownership invariants.
4. Mailpit is localhost-only development infrastructure. It is not a delivery
   provider and must not contain real user messages.
5. The deterministic Investigator receives only trusted minimized snapshots.
   No external LLM provider is configured in the release profile.
6. Screenshot OCR crosses a narrow local broker boundary into a one-shot,
   network-disabled, read-only, non-root container. The worker receives only
   canonical PGM bytes and returns bounded text; it has no primary-database
   access and cannot retain the submitted image after container removal.

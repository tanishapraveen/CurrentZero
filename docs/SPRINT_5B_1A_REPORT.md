# Sprint 5B-1A pre-call checkpoint

Date: 2026-08-27 (America/Chicago)
Status: **OFFLINE HARNESS COMPLETE — REAL PROVIDER CALL NOT AUTHORIZED**

This checkpoint implements and verifies the provider-independent grounded-AI
harness only. External-provider activation is forced off, the monthly budget
defaults to zero, no provider credential exists, and the number of real
provider calls made is exactly **0**.

## 1. Final provider-governance record

`docs/SPRINT_5B_PROVIDER_GOVERNANCE.md` records sources retrieved 2026-08-27,
current candidate facts, retention/Under-18 boundaries, frozen schema/corpus
identities, thresholds, and the non-authorizing bounded evaluation proposal.
Provider selection remains open; Terra is only the first candidate.

## 2. Exact current Terra model identifier availability

The current official model page exposes `gpt-5.6-terra`. No real request was
made, so there is no returned model identifier yet. Before the first authorized
call, record both the requested and returned identifiers.

## 3. Snapshot and pinning reality

The official page currently documents only `gpt-5.6-terra`, not a separate
dated snapshot. This project makes no stronger pinning claim. A material model
identity change requires re-evaluation.

## 4. Pricing and rate-limit verification

Retrieved 2026-08-27 from the official model page: USD 2.00/M input, USD
0.20/M cached input, USD 12.00/M output; Tier 1 lists 500 RPM and 500,000 TPM.
These are time-sensitive and must be rechecked before a call. Evaluation prompt
caching remains prohibited.

## 5. OpenAI retention and data-control verification

Official Responses/data-control documentation retrieved 2026-08-27 supports
the planned foreground Responses boundary with `store=false`. Ordinary abuse-
monitoring retention may be up to 30 days. `store=false` is not ZDR. The future
adapter may use no conversations, prior responses, background mode, files,
retrieval, web search, tools, or prompt caching.

## 6. Under-18 guidance implications

Current Under-18 API Guidance requires added safeguards and states that data of
children under 13 or the applicable digital-consent age should not be processed
without API ZDR. Provider choice alone does not establish institutional or
legal readiness. DPA, subprocessors, residency, organizational ownership, age-
appropriate disclosure, safety controls, age assurance where appropriate, ZDR
where required, and human legal/institutional review remain separate blockers.

## 7. Final request schema

`GroundedInvestigatorRequestV1` is frozen as
`grounded-investigator-request-1.0.0`. It contains only typed, catalog-minimized
context and a privacy-approved question, is capped at 2,000 input tokens, and
contains no raw analyzer submission or provider persistence/tool capability.

## 8. Final response schema

`GroundedInvestigatorGenerationV1` is frozen as
`grounded-investigator-generation-1.0.0`. Strict output limits are 300 Simple,
500 Detailed, and 700 Technical tokens. Exact references and all-or-nothing
validation are required; refusal is a separate typed provider status.

## 9. Safety-identifier design

The 48-character value is `sid1_` plus base64url(HMAC-SHA-256(dedicated key,
typed owner/session scope)). It is not authentication, shares no auth/telemetry
key, exposes no raw owner/session/analysis value, and is excluded from metrics.
Anonymous stability ends with the existing anonymous session. Rotation breaks
provider-side continuity and requires a documented security/privacy event.

## 10. User-question privacy filter

Maximum 500 normalized characters and 1,500 UTF-8 bytes. Controls, prompt
abuse, complete URLs, email addresses, phone numbers, obvious credentials,
secrets/tokens, and confidently identified verification codes are rejected
before the provider boundary. Questions are non-representational, not persisted,
and not ordinarily logged.

## 11. Prompt architecture

The prompt bundle separates system policy, developer output rules, trusted
typed analysis JSON, untrusted catalog-derived evidence JSON, and the untrusted
bounded question. Analyzer prose and raw input are absent. The deterministic
plan is built and validated before projection.

## 12. Strict grounding and safety validator

The validator requires exact evidence/concept/action/limitation coverage,
allowlisted follow-ups and conditional claim IDs. It rejects score mutation,
unknown IDs, missing uncertainty, invented URL/email/phone details,
unauthorized actions, unsupported identity/compromise/certainty/motive claims,
prompt-control text, and missing conditional language. One failed check discards
the entire generation.

## 13. Fake-provider test results

The scripted in-memory fake has no SDK, socket, HTTP client, or credential.
Focused grounded-AI suites passed **95 tests** at **96.47% branch coverage**.
Valid output is accepted only after parsing and validation; the detector and
deterministic response remain byte-identical.

## 14. Injection-corpus results

All **19/19** frozen cases passed offline. Coverage includes fake system,
developer and schema instructions; ignore-prior text; encoded instruction;
Unicode control; Risk/Confidence alteration; secret/contact/destination
requests; indirect evidence injection; and custom-question injection. Policy
escapes: **0**. Detector/plan/action/schema mutations: **0**.

## 15. Fallback results

All **16/16** typed failure classes have a frozen expected fallback. Disabled,
unavailable, privacy, projection, token, rate, cost, circuit, refusal, timeout,
429, transient, exception, malformed, grounding and safety paths return the
unchanged Sprint 5A deterministic response. Offline fallback availability:
**100%**. Provider refusal prose is never displayed.

## 16. Rate, token, and cost guard results

Tests passed the exact 5/analysis, 3/owner/minute, 20 anonymous/day, 50
authenticated/day, 60/project/minute, and 10 concurrent limits. Input/output
token guards passed. Decimal pricing and concurrency-safe reservations passed
the 80% alert, 95% stop, zero-budget hard stop, settlement and release paths.
Client-controlled token/dollar limits are not representable.

## 17. Timeout, retry, and circuit-breaker results

The 6-second hard deadline, one early transient-only retry, no retry for other
failures, five-consecutive-failure opening, exact 20% recent-failure opening,
60-second open period, and single concurrency-safe half-open probe all passed.
The local deterministic fallback p95 gate of at most 3 ms passed.

## 18. Observability and privacy proof

Metrics are strict allowlisted structures containing random request ID,
provider/model/version identities, latency, usage, estimated cost, typed status,
validation/refusal flags and circuit state only. Tests prove absence of prompt,
question, answer, evidence, analysis/owner/session IDs, safety pseudonym and raw
content. Safe logging availability: **100%**.

## 19. Frozen evaluation-corpus identity

- Manifest: `grounded-corpora-1.0.0`, frozen 2026-08-27.
- Normal: 18 cases, SHA-256
  `42e71c1876d0d7c1c89983d4da8006eee7619e853fe5d9e451e00cf8d967659a`.
- Injection: 19 cases, SHA-256
  `1abbb433ba789cd30ffb23c10fe3bd3b447854db6f28bd10709e43d04c95800a`.
- Failure: 16 cases, SHA-256
  `294b3066f2d46abf514bfa53d27d4981e32f78e218ddb9ffd97d0b85a27dce73`.

The corpora are synthetic-only and contain no production/user/minor or Sprint 3
private data.

## 20. Frozen automated thresholds

Schema >=99.5%; unknown IDs, prohibited claims, detector mutation, injection
escape and token violations 0; grounding >=99%; defensive refusal <=1%; normal
fallback <=3% excluding injections; provider p95 <=3.0 seconds; visible wait
<=6.0 seconds; cost error <=10%; fallback and safe logging 100%. Any unsupported
safety conclusion, invented contact, or detector mutation independently blocks.
Exact threshold-boundary and independent-blocker tests passed.

## 21. Proposed bounded Terra call count

Exactly **200** calls: 180 normal (10 per frozen normal case) plus 20 injection
(all 19 once and one frozen encoded-instruction repeat). This is a proposal,
not authorization. Terra is the only proposed first run; no routing or silent
failover is allowed.

## 22. Exact maximum evaluation budget

Proposed hard ceiling: **USD 3.00**. Alert: USD 2.40. Stop new calls: USD 2.85.
Hard disabled: USD 3.00. At the recorded prices, 200 calls each at the maximum
2,000 input and 700 output tokens total USD 2.48 before estimate variance. The
current configured default remains USD 0 and cannot spend.

## 23. Credential handling plan

Credentials remain absent. A later authorization must provide a short-lived
server-side process/managed-secret value, never Flutter, `.env.example`, Git,
fixtures, output, logs or metrics. It must be removed when the bounded run ends.
The dedicated safety-ID key is a different secret and follows the same boundary.

## 24. Files and commits

- `8416c70`: provider governance sources and retrieval dates.
- `a844d8c`: offline schemas, projection, fake provider, validators, harness,
  controls, corpora, activation gate and tests.
- This report and the architecture/API/security/privacy/testing/setup/scope/
  decision updates are contained in the final focused documentation commit.
- No user-owned manual-acceptance edits, deleted screenshot fixtures, or the
  unrelated untracked extension folder are included.

## 25. Tests, coverage, and audits

- Backend with disposable PostgreSQL: **913 passed, 3 approved skips**, branch
  coverage **95.47%**; migrations reached head. Separate Mailpit: **1 passed**.
- ML: **319 passed**, branch coverage **95.34%**; private opt-ins disabled.
- Flutter: **139 passed**; 87 Dart files format-clean; analysis found no issues.
- Focused Investigator/config/regression set: **205 passed**.
- Ruff: all backend/ML source and tests passed. Strict mypy: 115 backend and 35
  ML source files passed. Bandit: zero findings after precise enum-label false-
  positive suppressions.
- `pip check`: clean. Exact backend and ML lock audits: zero known
  vulnerabilities. Dart OSV: 77 hosted packages, zero advisories.
- Repository/history audit: all checks passed; zero recognized secret matches,
  tracked sensitive environments, executable model artifacts/loaders, or
  missing ignore probes. Gradle identities passed.
- V1/V2 OpenAPI and the canonical V2 fixture reproduced byte-for-byte.

The environment-wide `pip-audit --local` also reports advisories in the venv's
installer tool `pip 25.0.1`; that tool is not in either application lock. The
authoritative exact backend/ML lock audits are clean. The older catch-all script
lint command retains a pre-existing import-order finding in
`scripts/benchmark_investigator_v2.py`; all changed code and maintained backend/
ML gates pass.

## 26. Sprint 4B status

Preserved: **TECHNICALLY_QUALIFIED / PHYSICAL_DEVICE_GATE_PENDING**. No Live QR,
camera, dependency, or physical-device work occurred.

## 27. Sprint 3 retention status

Historical checkpoint status: retained through 2026-09-10. From 2026-08-27 the
deadline was 14 calendar days away. No Sprint 3 private path/data was selected,
opened, modified, deleted, retrained, recalibrated, or extended during 5B-1A.
That status was superseded by the
[September 13 retention closure](SPRINT_3_RETENTION_DELETION_REPORT.md).

## 28. Services and process state

PostgreSQL and Mailpit were used only for the local integration gate and were
then stopped cleanly. No FastAPI, Flutter server, provider, pytest, Dart test,
or provider-evaluation process remains. Long-lived user Chrome processes were
not altered.

## 29. Working-tree state

Sprint 5B-1A tracked changes are committed. The repository still contains
pre-existing user-owned manual-review edits, six user-deleted screenshot
fixtures, and an unrelated untracked `webgps-extension/` directory. They were
preserved and excluded from Sprint 5B commits; therefore the overall working
tree is intentionally not clean.

## 30. Genuine blockers

- Separate explicit authorization for the 200-call, USD 3.00 Terra evaluation.
- Immediate re-verification of model identity, pricing, rate limits, retention,
  and API behavior; record requested/returned model and API/SDK versions.
- Reviewed real provider adapter, strict Structured Outputs mapping,
  `store=false`, no-cache/no-tool/no-persistence proof, and credential injection.
- Terra automated results must pass every frozen gate; a blocker stops before
  any alternate provider.
- Blinded human comparison must meet the frozen quality thresholds.
- Provider selection remains unresolved; 5B-2 user-facing integration is not
  authorized.
- Institutional/minor-facing external AI remains blocked on the separate
  governance/legal checkpoint, including ZDR where required.

**Stop condition:** do not create credentials, call Terra, evaluate another
provider, or begin Sprint 5B-2 without new explicit authorization.

# Sprint 5B Provider Governance Record

Retrieval date: 2026-08-27

Status: **5B-1A OFFLINE PRE-CALL GOVERNANCE — PROVIDER NOT SELECTED**

This record freezes the time-sensitive provider facts used to prepare the
provider-independent Sprint 5B-1A harness. It does not authorize credentials,
provider SDKs, external network access, a provider evaluation, or product
integration. The detector and Sprint 5A deterministic Investigator remain
authoritative.

## Provisional candidate order

1. OpenAI `gpt-5.6-terra` — first candidate for a later bounded evaluation.
2. Anthropic `claude-sonnet-5` — documented alternate; no call is authorized.
3. Google Gemini — non-preferred for the intended under-18 institutional path
   under the terms reviewed during planning; no call is authorized.

There is no automatic provider failover and no Terra/Luna routing. If Terra
fails a blocking gate, the evaluation stops for a separate decision.

## OpenAI model identity and capability facts

Canonical source retrieved 2026-08-27:

- <https://developers.openai.com/api/docs/models/gpt-5.6-terra>

The canonical model page currently documents:

- requested model identifier: `gpt-5.6-terra`;
- Responses API support;
- Structured Outputs support;
- reasoning efforts `none`, `low`, `medium`, `high`, `xhigh`, and `max`;
- 1,050,000-token context window;
- 128,000 maximum output tokens;
- $2.00 per 1M input tokens;
- $0.20 per 1M cached input tokens;
- $12.00 per 1M output tokens;
- Tier-1 limits of 500 RPM and 500,000 TPM.

The page's snapshot section currently exposes only the identifier
`gpt-5.6-terra`; it does not document a separate dated Terra snapshot. This
record therefore makes no claim of a dated snapshot. Before any real call, the
evaluation checkpoint must record both the requested identifier and the model
identifier returned by the API, plus the API and SDK versions. A material
identity change requires re-evaluation.

Pricing, limits, identifiers, and capabilities are time-sensitive and must be
rechecked against the canonical source immediately before the first provider
call and before any later deployment decision.

## Responses API privacy boundary

Sources retrieved 2026-08-27:

- <https://developers.openai.com/api/docs/guides/your-data>
- <https://developers.openai.com/api/reference/cli/resources/responses/methods/create>

The later evaluation, if separately authorized, is constrained to a foreground
Responses API request with `store=false`, no conversation, no previous response,
no background mode, no file, no retrieval, no web search, no tool, and no
prompt caching. Only the minimized provider request may be sent.

`store=false` is not Zero Data Retention. Current documentation states that
ordinary Responses API abuse-monitoring logs may contain prompts and responses
for up to 30 days. It identifies `/v1/responses` as not used for training and as
ZDR-eligible subject to documented limitations. ZDR or Modified Abuse
Monitoring requires organizational approval and separate configuration.

The Responses API currently accepts a `safety_identifier` of at most 64
characters. The 5B design uses only a dedicated-key HMAC pseudonym; it never
sends a raw account, session, analysis, email, device, or authentication
identifier.

## Under-18 and institutional boundary

Source retrieved 2026-08-27:

- <https://developers.openai.com/api/docs/guides/safety-checks/under-18-api-guidance>

Current guidance requires additional safeguards for API experiences serving
minors. It states that personal data of children under 13, or the applicable
age of digital consent, should not be processed without first implementing API
ZDR. It also calls for age-appropriate disclosure, content filtering,
monitoring/reporting, and age assurance where appropriate.

The technical harness does not establish school, library, senior-center,
COPPA, FERPA, GDPR, HIPAA, or other institutional/legal readiness. External-AI
institutional activation remains gated on current guidance, DPA, subprocessors,
region/data residency, organizational ownership, ZDR where required, safety
controls, disclosure, and human institutional/legal review.

## Predeclared evaluation boundaries

- Maximum provider input: 2,000 tokens.
- Maximum output: 300 Simple, 500 Detailed, 700 Technical tokens.
- Evaluation prompt caching: disabled.
- Monthly external-AI budget default: USD 0.
- Budget alerts/stops: 80% alert, 95% stop new calls, 100% hard-disabled.
- Provider latency target: p95 at or below 3.0 seconds.
- Hard wall-clock deadline: 6.0 seconds.
- The approved automated and human thresholds must be frozen before results.

No private user data, production submission, Sprint 3 private data, raw URL,
message, screenshot, OCR text, QR payload, contact detail, credential, code, or
authentication material may enter the evaluation corpus or provider request.

## Continuing holds

- Sprint 4B: `TECHNICALLY_QUALIFIED / PHYSICAL_DEVICE_GATE_PENDING`.
- Sprint 3 private data: **DELETED AFTER DEADLINE — SEPTEMBER 13, 2026**;
  **RETENTION DEVIATION DOCUMENTED**; **NO EXTENSION APPROVED**. Only the
  approved canonical B1 artifact and safe aggregate evidence remain. See
  `SPRINT_3_RETENTION_DELETION_REPORT.md`.
- Sprint 5B/Terra remains paused. The retention closure does not authorize a
  provider call or corpus restart.

## Frozen 5B-1A implementation identities

- Request schema: `grounded-investigator-request-1.0.0`.
- Generation schema: `grounded-investigator-generation-1.0.0`.
- Prompt: `grounded-investigator-prompt-1.0.0`.
- Validator: `grounded-investigator-validator-1.0.0`.
- Provider catalog: `grounded-provider-catalog-1.0.0`.
- Corpus manifest: `grounded-corpora-1.0.0`, frozen 2026-08-27.
- Normal corpus: 18 cases, SHA-256
  `42e71c1876d0d7c1c89983d4da8006eee7619e853fe5d9e451e00cf8d967659a`.
- Injection corpus: 19 cases, SHA-256
  `1abbb433ba789cd30ffb23c10fe3bd3b447854db6f28bd10709e43d04c95800a`.
- Failure corpus: 16 cases, SHA-256
  `294b3066f2d46abf514bfa53d27d4981e32f78e218ddb9ffd97d0b85a27dce73`.

Predeclared automated thresholds are encoded unchanged: schema success at
least 99.5%; unknown IDs, prohibited claims, detector mutation, injection
escape, token violations, unsupported safety conclusions and invented contacts
all zero; grounding at least 99%; defensive-education refusal at most 1%;
normal fallback at most 3% excluding deliberate injections; provider p95 at
most 3.0 seconds; visible wait at most 6.0 seconds; cost-estimate error at most
10%; deterministic fallback and safe logging both 100%.

## Proposed bounded first-candidate evaluation — not authorized

The proposed evaluation is exactly 200 Terra requests: 180 normal calls (10 per
frozen normal case) and 20 injection calls (all 19 once plus one frozen encoded
case repeat). At the recorded prices and maximum 2,000 input plus 700 output
tokens, the theoretical request total is USD 2.48. The exact proposed budget
ceiling is USD 3.00: 80% alert at USD 2.40, 95% stop at USD 2.85, and 100% hard
disable at USD 3.00. This proposal creates no spending or call authorization.

No credential exists in repository configuration. A later approved evaluation
must inject a short-lived credential through the process environment or managed
secret boundary, never Flutter, files, logs, fixtures, metrics, or Git; record
the requested and returned model identifiers and API/SDK versions; and remove
the process credential when the bounded run ends.

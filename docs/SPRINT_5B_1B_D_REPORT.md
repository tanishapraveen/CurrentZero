# Sprint 5B-1B-D Responses request-contract diagnostic

Date: 2026-09-02

Classification: **`PROVIDER_ACCESS_REPAIR_REQUIRED`**

The diagnostic did not evaluate Terra quality. D1 reproduced the frozen first
case and D2 removed Structured Outputs while preserving the frozen model,
storage, reasoning, caching, and safety-identifier controls. Both received HTTP
400 before any generation, model identity, or usage. Neither sanitized response
contained an OpenAI error field or request ID. A value-blind environment audit
then established that `OPENAI_API_KEY` was nonempty but only one character
long—an unusable provider credential that the frozen presence-only preflight
did not reject. Because D2 did not succeed, the approved sequence prohibited
D3.

## 1–5. Sanitized HTTP error

Both diagnostic responses produced the same bounded projection:

- HTTP status: `400`.
- `error.type`: unavailable (`null`).
- `error.code`: unavailable (`null`).
- `error.param`: unavailable (`null`).
- sanitized `error.message`: unavailable (`null`).
- OpenAI request-id header: unavailable (`null`).

No raw response body or arbitrary header was retained. Absence from the
allowlisted projection does not establish whether the response body was empty,
non-JSON, or used an undocumented envelope.

## 6. Offline serialized-request audit

The request contained exactly `model`, `store`, `reasoning`,
`prompt_cache_options`, `max_output_tokens`, `safety_identifier`, `input`, and
`text`. It contained no `messages`, `response_format`,
`max_completion_tokens`, `max_tokens`, or deprecated `user` field. Input roles
were exactly system, developer, and user. The frozen schedule SHA-256 remained
`c453b26d9e353c6a3a99056207542f44ca54ecc6f0920559c0f85bbf5e547f95`.

D1 reconstructed the same frozen first logical case and serialization. A
byte-for-byte replay was impossible because the privacy controls deliberately
did not retain the original request body and the internal request UUID is
regenerated. No scientific field, prompt, corpus case, or provider control was
changed.

## 7–11. Structured Outputs and parameter audit

The provider-facing schema had an object root, no root `anyOf`, every object was
closed with `additionalProperties=false`, and every property was required.
Nullable fields used nested `anyOf`; `$defs`/`$ref` carried the enum definition.
No unsupported composition keyword (`allOf`, `not`, `dependentRequired`,
`dependentSchemas`, `if`, `then`, or `else`) appeared. The wire-schema SHA-256
was `aad068c36baab5f27248480356983f901fef20633084bd85171dcd674beab0b2`.

Current official OpenAI documentation confirmed:

- `gpt-5.6-terra` supports Responses, Structured Outputs, and
  `reasoning.effort=none`;
- `reasoning.context=current_turn` is supported;
- `store=false`, `prompt_cache_options.mode=explicit`, and
  `safety_identifier` are current Responses fields;
- Responses Structured Outputs use
  `text.format={type,name,strict,schema}` and require an object root, required
  fields, and `additionalProperties=false`.

The D1 encoding used `text.format.type=json_schema`, name
`grounded_investigator_generation_v1`, and `strict=true`. D2 omitted the entire
Structured Outputs `text` field and still returned HTTP 400. Therefore the wire
schema is not the demonstrated cause. D2 preserved the exact frozen reasoning,
prompt-cache, storage, and safety-identifier settings; its aggregate rejection
does not identify one of those supported fields individually.

Primary sources:

- <https://developers.openai.com/api/docs/models/gpt-5.6-terra>
- <https://developers.openai.com/api/docs/guides/latest-model>
- <https://developers.openai.com/api/reference/cli/resources/responses/methods/create>
- <https://developers.openai.com/api/docs/guides/structured-outputs>

## 12–14. Calls, ceilings, and spend

- Additional attempts: 2 (`D1=1`, `D2=1`, `D3=0`).
- Total lifetime provider attempts: 3, including the original failed attempt.
- Retries: 0.
- Diagnostic token-ledger spend: `$0.00000000`; both 400 responses supplied no
  usage.
- Total known lifetime token-ledger spend: `$0.00000000`.
- The 200-attempt and `$3.00` ceilings were preserved and not reset.

The diagnostic attempts are excluded from all scientific quality, grounding,
fallback, refusal, latency, and human-review metrics.

## 15–17. Root cause and repair boundary

Root-cause classification: **`PROVIDER_ACCESS_REPAIR_REQUIRED`**.

Evidence: the provider path returned a non-diagnostic HTTP 400 for both the
full frozen request and the schema-free minimal D2 request. The configured
`OPENAI_API_KEY` was present but only one character long. This explains why the
presence-only preflight passed while provider access could not succeed. The
credential value was never printed or retained. The dedicated safety-identifier
HMAC key remained present and passed its existing minimum 32-byte gate.

Exact proposed repair: replace the one-character `OPENAI_API_KEY` environment
entry with a real scoped server-side OpenAI API credential, without committing
or logging it. A separately approved repair should also make the preflight fail
closed on this known placeholder/unusable-credential condition while avoiding
assumptions about undocumented future key formats. Then rerun the unchanged D2
access check under a new approval. Do not change the frozen request or wire
schema unless a conforming OpenAI error specifically identifies such a defect.
The scientific request may not be restarted before a new approval.

The application-level `GroundedInvestigatorGenerationV1`, grounding validator,
allowed evidence/actions/concepts, response plan, fallback behavior, safety
invariants, detector outputs, and public API were unchanged.

## 18–21. Prompts, tests, privacy, and files

Prompts, model, corpus, reasoning effort, thresholds, privacy projection, and
deterministic claims were unchanged.

Focused tests cover:

- exact Responses payload controls and absence of legacy fields;
- value-blind request/schema audit;
- D2 plain-text payload isolation;
- 4xx allowlist extraction and bounded fields;
- removal of credentials, safety IDs, provider-bound content, URLs, email
  addresses, arbitrary headers, and non-allowlisted body fields;
- non-4xx rejection and malformed diagnostic bodies.

The completed focused no-network regression run passed 245 tests. Ruff format
and lint checks passed, strict mypy passed, and Bandit reported no findings. One
existing Starlette/httpx deprecation warning remains.

The diagnostic runner persists only the value-blind request audit, attempt
metadata, booleans indicating model/usage presence, and sanitized error
projection under ignored `reports/generated/terra_request_diagnostic_5b1b/`.
It never persists request bodies, prompts, synthetic questions, credentials,
safety identifiers, arbitrary headers, provider output, or credential length.
The temporary tokenizer dependency is removed after verification.

Changed files are limited to:

- `scripts/terra_evaluation.py`;
- `scripts/run_terra_request_diagnostic.py`;
- `backend/tests/test_terra_evaluation_runner.py`;
- `docs/SPRINT_5B_1B_EVALUATION_REPORT.md`;
- this report.

## 22. Scientific recommendation

A fresh Terra evaluation is not scientifically valid while the provider
credential is unusable. If a later approved credential/preflight repair restores
conforming Responses behavior without changing the frozen scientific
configuration, a new run identity starting the 173-case corpus from the
beginning would be valid. D1–D2 must remain diagnostic-only and excluded.

## 23–26. Preserved checkpoints and shutdown

- Sprint 4B remains `TECHNICALLY_QUALIFIED / PHYSICAL_DEVICE_GATE_PENDING`.
- At this historical checkpoint, Sprint 3 data was retained through
  2026-09-10, with eight calendar days remaining. No Sprint 3 private data was
  accessed, transmitted, or changed. That status was superseded by the
  [September 13 retention closure](SPRINT_3_RETENTION_DELETION_REPORT.md).
- No evaluation corpus continuation, alternate model/provider, Sprint 5B-2
  work, or D3 call occurred.
- Provider/test processes are stopped after verification. Normal product
  provider use remains disabled.
- The repository retains unrelated user-owned working-tree changes; they were
  neither modified nor committed by this diagnostic.

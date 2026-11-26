# Sprint 4 Report

Status: complete on 2026-07-25. The Sprint 4 acceptance gate passes. Work stops
here pending approval for Sprint 5.

## 1. Delivered functionality

- Temporary, session-owned access to analysis-derived education for URL, QR,
  email, and SMS results.
- A deterministic AI Investigator report that preserves detector risk,
  confidence, action, evidence, uncertainty, unavailable checks, and version
  metadata.
- A strictly constrained optional-provider interface with evidence-ID and
  template-ID grounding, typed fallback reasons, bounded timeout/retry policy,
  and deterministic fallback. No real provider call or credential exists.
- One deterministic Knowledge Check tied to actual non-user evidence, stateless
  authoritative answer evaluation, and Today You Learned summaries.
- Six fail-fast validated public Learn topics with responsive list/detail UI
  and optional local practice.
- Flutter result entry points for URL, outer QR, and outer message results;
  separate risk/confidence cards; neutral fallback disclosure; reduced-motion,
  keyboard, semantics, retry, and small-screen behavior.
- Versioned Pydantic/OpenAPI and Dart contracts plus deterministic shared
  fixtures and a real browser flow covering analysis through education.

## 2. Reference store and temporary ownership

The server creates a 256-bit URL-safe temporary-session token and returns it in
`X-QuishGuard-Temporary-Session`. Flutter holds it only in memory. The backend
stores only its SHA-256 digest and compares owner digests in constant time. An
analysis UUID is never sufficient authorization.

The single-process store retains only minimized structured snapshots: no raw
URL, query, fragment, message body, QR image/payload, evidence observed value,
or user-context text. Defaults are a fixed 30-minute TTL, FIFO capacity of
1,000, and 256 KiB maximum serialized snapshot. Reads do not extend expiry.
Expiry, cleanup, FIFO eviction, restart loss, size rejection, concurrency,
mutation isolation, no overwrite/reassignment, and no resurrection are tested.

Missing, malformed, unknown, foreign-session, expired, evicted, and
post-restart references return the same `analysis_not_available` 404 contract.
Sprint 5 must replace or extend this temporary bearer mechanism with anonymous
and authenticated authorization before durable storage is introduced.

## 3. Test, check, and build results

- Backend: 305/305 passed; total branch-aware coverage 96.70% (2,454
  statements, 550 branches).
- Flutter: 42/42 unit, contract, API-client, controller, accessibility,
  responsive, and widget tests passed.
- Real browser E2E: passed in 77.6 seconds. It completed URL, message, and safe
  QR analyses; opened all three Investigator reports; answered all three actual
  checks; loaded the public Learn list; and opened a lesson. All 18 local HTTP
  calls returned 200.
- Ruff: 67 files formatted; lint clean. Strict mypy: 66 files, no issues.
- Bandit: 6,060 production lines and 299 script lines scanned, no issues.
- `pip check`: no broken requirements. Exact Python lock audit: no known
  vulnerabilities.
- Flutter packages: direct and dev dependencies current; four newer
  SDK-constrained transitive releases are not resolvable. OSV: 48 hosted locked
  Pub packages audited, no known vulnerabilities.
- Determinism: all 12 generated OpenAPI/JSON/PNG artifacts reproduced
  byte-for-byte.
- Web release: passed; `main.dart.js` is 2,767,403 bytes, SHA-256
  `429B3BC333DAE1996D4B2DDDC8F5442CE12593054CCC5DC50420DA377893B39A`.
- Android debug APK: passed; 162,998,790 bytes, SHA-256
  `1C7ACF16BD270B2A1CF69EB829EFED39B7B221DD173322D77A05599C6BA868D5`.
  Official `apksigner` reports `Verifies`, one 2,048-bit RSA signer, and v2
  signing true.
- Repository scan: 174 tracked files; no prohibited private/build/model
  artifact, credential pattern, production destination-network client, or
  Flutter provider-secret reference. Ports 8000, 4444, and 7357 had no
  remaining listeners.

One upstream Starlette TestClient deprecation warning remains. The Web build
repeats the optional Cupertino-font notice, although application code uses only
Material icons. Android reports the documented command-line-tools SDK XML
version warning. None caused a missing feature or failed check.

## 4. Feature commits

- `0f337c3` - bind trusted results to temporary sessions.
- `5bd761c` - validate concept and Learn catalogs.
- `b78cb19` - add deterministic grounded reports.
- `ab8af6e` - enforce provider grounding and fallback.
- `786affb` - ground checks and learning summaries.
- `5c785c4` - expose owned education and public Learn routes.
- `c52a76b` - add the grounded Flutter education experience.
- `e659315` - add the public Flutter learning experience.
- `c62ec5b` - cover education and Learn in the real browser flow.

The sprint-close documentation/formatting commit follows this report.

## 5. Assumptions and deviations

- The approved temporary ownership defaults are 30 minutes, 1,000 entries, and
  256 KiB. They are configurable but remain in-memory development controls.
- Public Learn practice is evaluated locally and is not persisted or described
  as progress. Authenticated attempt/progress persistence remains Sprint 5.
- `ENABLE_AI_INVESTIGATOR=false` selects the complete deterministic experience.
  Enabling it requires explicit injection of an approved provider; no provider
  or secret was added.
- The first full static gate caught one Python formatting drift and one import
  ordering drift in fixture files. Both were mechanically corrected and the
  complete static gate passed on rerun.
- No requirement deviation was made. PostgreSQL, SQLAlchemy, Alembic, accounts,
  authentication, external LLM calls, active inspection, and trained-model
  claims were not introduced.

## 6. Grounding and prompt-injection verification

The provider receives IDs and enums, not raw content, analysis/session IDs,
evidence prose, action prose, destinations, or user context. Its response may
select only approved claim/template, evidence, uncertainty, and action IDs and
must repeat unchanged risk/confidence. Unknown fields and IDs, changed detector
labels/actions, incomplete sections, ungrounded evidence, unsafe protective
claims, URL/link material, and safety/verification/active-inspection claims all
fall back deterministically.

Tests cover all seven typed fallback categories: disabled, timeout,
unavailable, exception, malformed output, grounding failure, and unsafe output.
Timeout and typed unavailability retry at most once; other failures never
retry. Every fallback returns the same valid report shape and stable neutral UI
while preserving its internal reason. Since Sprint 4 integrates no free-text
prompt or real provider, submitted message or evidence text cannot become an
LLM prompt; catalog/evidence mapping tests verify that hostile or user-provided
content cannot author questions or explanations.

## 7. Privacy, caching, and logging verification

- Private education success and error responses use `Cache-Control: private,
  no-store, max-age=0`, `Pragma: no-cache`, and session-aware `Vary`.
- Public Learn success uses one-hour public caching; missing topics use one
  minute. Flutter public Learn calls omit the temporary-session header.
- Normal logs contain route templates, not analysis IDs or session tokens.
  Browser logs visibly used `{analysis_id}` for all private education calls.
- Raw private inputs, images, decoded QR content, destinations, query values,
  tokens, report content, answer values, and provider internals are absent from
  normal logs, fixtures, and minimized snapshots.
- Cross-session access, answer-authority injection, expired/evicted answer
  attempts, deterministic eviction/concurrency, and catalog fail-fast behavior
  all have passing security tests.

## 8. Changed-file summary

- Backend education package: `references.py`, `catalog.py`, `investigator.py`,
  `provider.py`, `learning.py`, `schemas.py`, and `api.py`.
- Backend integration: typed configuration, result snapshot capture, route
  registration, CORS/session headers, logging redaction, and OpenAPI.
- Flutter education feature: typed analysis-education and public Learn models,
  gateways, controllers, guided report/check UI, responsive Learn UI, shared
  in-memory session client, and result-page/app-shell integration.
- Tests: reference ownership/store, catalog, schemas, Investigator/provider,
  learning, API/cache/logging, Dart contracts/client, Flutter widgets, and real
  browser flows.
- Shared artifacts: four analysis-derived education fixtures, two public Learn
  fixtures, and the regenerated versioned OpenAPI snapshot.
- Documentation/configuration: all required V1 documents, safe `.env.example`,
  fixture/E2E scripts, and this sprint report.

## 9. Manual verification

1. Follow `docs/SETUP.md` to start FastAPI and Flutter Web on the documented
   localhost origins with account, AI-provider, and active-inspection flags off.
2. Analyze `https://example.com/security-check`. Confirm Low Risk is not called
   safe, confidence is separate, active inspection is unavailable, and the URL
   is inert text.
3. Open AI Investigator. Confirm it is a guided report, not chat; risk and
   confidence remain separate; evidence/limitations/action appear; complete the
   URL-structure check and confirm explanatory feedback plus Today You Learned.
4. Analyze the fake message from `frontend/integration_test/url_flow_test.dart`.
   Confirm High Risk/Moderate confidence, cleared raw form, an outer-result
   Investigator, the credential-request check, and no clickable destination.
5. Upload `shared/fixtures/qr_url_example_com.png`. Confirm preview clearing,
   assumed-HTTPS disclosure, nested passive result, outer-result Investigator,
   and the QR-risk check.
6. Open Learn anonymously. Confirm six topics, narrow-screen list/detail/back,
   wide-screen split view, and local practice feedback.
7. Restart FastAPI after an analysis and retry its Investigator. Confirm the
   same calm not-available experience used for expired references.
8. Optionally inspect education response headers in browser developer tools:
   private routes must be `no-store`; public Learn must be publicly cacheable
   and its request must omit the temporary-session header.

## 10. Remaining placeholders and stop condition

The development URL and message predictors remain explicitly untrained
placeholders and are production-rejected. There is no real LLM provider,
database, account system, durable history/progress, password reset/verification,
live QR capture, active inspection, iOS validation, or production deployment.
These are documented limitations, not mocked completed features.

The working tree was verified clean after the sprint-close commit. Sprint 5 has
not started and requires explicit approval.

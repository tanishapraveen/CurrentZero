# Sprint 7 security checklist

This checklist is the release traceability record for **Development V1 /
Research Demonstration**. A checked item
means the control exists and has an identified automated or manual verification
path. It does not mean the application is approved for public production use.

## Runtime boundaries

| Control | Implementation | Verification | Status |
|---|---|---|---|
| Passive analysis only | `config.py`, URL/QR/message services | configuration and service security tests | Verified |
| Active inspection disabled | `Settings.enable_active_inspection` defaults false and production rejects true | `test_config.py` | Implemented |
| Screenshot analysis disabled | `Settings.enable_screenshot_analysis` defaults false and production rejects true | `test_config.py` | Implemented |
| No destination fetching | passive analyzers have no HTTP client dependency | dependency and source audit | Implemented |
| External Investigator optional and classifier-independent | `InvestigatorCoordinator`; deterministic fallback | provider grounding/fallback tests | Verified; external provider disabled |
| Structured, privacy-safe errors | FastAPI exception handlers and `ErrorResponse` | API and logging tests | Implemented |
| Request size limits | request middleware and Pydantic field bounds | request-limit, schema, QR, and message tests | Implemented |
| Private API responses are non-cacheable and resource IDs are log-redacted | request middleware and privacy-safe path formatter | API, account, CORS, and logging tests | Implemented |

## Authentication and sessions

| Control | Implementation | Verification | Status |
|---|---|---|---|
| Passwords stored only as Argon2id hashes | `accounts/security.py`, `accounts/service.py` | unit and PostgreSQL account tests | Implemented |
| Password input is bounded before hashing | schema maximum plus UTF-8 byte limit | `test_account_security.py`, account API tests | Implemented |
| Missing-user login performs a dummy hash verification | `PasswordService`, `AccountService.login` | account security/service tests | Implemented |
| Credentials use 32 random bytes and purpose-separated HMAC digests | `TokenSecurity` | `test_account_security.py` | Implemented |
| Web credentials are HttpOnly, SameSite=Lax cookies | `accounts/api.py` | PostgreSQL account API tests | Implemented |
| Secure cookie flag is required in production | `accounts/api.py` | configuration/account tests | Implemented |
| Web mutations require session-bound CSRF | `accounts/api.py`, `ownership/access.py` | account and ownership API tests | Implemented |
| Native bearer transport is separate from Web cookie transport | `accounts/api.py`, `ownership/access.py` | cross-transport tests | Implemented |
| Logout and password reset revoke sessions | `accounts/service.py` | PostgreSQL account API tests | Implemented |
| Reset and verification tokens are one-time and expiring | repositories and `AccountService` | PostgreSQL account API tests | Implemented |
| Login, registration, reset, and anonymous bootstrap are rate limited | `accounts/rate_limits.py`, `accounts/api.py` | rate-limit unit/integration tests | Implemented |
| Authentication secrets are required when accounts are enabled | `main.py`; production validation in `config.py` | configuration tests | Implemented |

## Authorization and persistence

| Control | Implementation | Verification | Status |
|---|---|---|---|
| Analyses are scoped to the creating session until explicitly saved | ownership service/repository | ownership API tests | Implemented |
| Saved history is selected by user ID | repository predicates | ownership API tests | Implemented |
| Cross-user detail access is indistinguishable from missing data | ownership API/service | authorization regression tests | Implemented |
| Anonymous-to-account transfer defaults to none and requires selected IDs | transfer schemas/UI/API | ownership API and widget tests | Implemented |
| Transfer verifies every selected row under a database lock | `AnalysisRepository.transfer_from_anonymous_session` | ownership/constraint tests | Implemented |
| Transfer idempotency is payload-bound and serialized per user/key scope | `OwnershipService.transfer`, `TransferOperationRepository.serialize_scope` | sequential and concurrent PostgreSQL ownership API tests | Implemented |
| Account deletion removes user-owned rows through constraints/cascades and remains safe under concurrent requests | account service/migration | deletion cascade and synchronized concurrency tests | Implemented |
| Retention preserves saved history and removes expired temporary data | `RetentionRepository` | retention integration tests | Verified |

## Model and explanation safety

| Control | Implementation | Verification | Status |
|---|---|---|---|
| Development predictor is visibly labeled and production-rejected | config, provider factory, Flutter warning | configuration/factory/widget tests | Implemented |
| Research-demonstration profile is local and fail-closed | typed settings, environment example, Flutter release identity | configuration and widget tests | Implemented |
| Research artifacts cannot be relabeled into production approval | local registry and approval verifier boundary | artifact registry tests | Implemented |
| Artifact paths, sizes, digests, schemas, preprocessing, calibration, and evaluation metadata are validated | modeling registry | artifact security tests | Implemented |
| Model files are inert canonical JSON, not executable pickle/joblib | artifact loader/packager | source, package, and supply-chain audit | Implemented |
| LLM output cannot alter risk or confidence | Investigator coordinator/contracts | grounding tests | Implemented |
| External explanations must cite supplied evidence IDs | Investigator validator | grounding and adversarial tests | Implemented |
| Deterministic fallback remains available | deterministic Investigator | fallback tests | Implemented |

## Release gates still open

- Close all blocking findings in `SPRINT_7_FINDINGS.md`.
- Add and verify the strict research-demonstration runtime profile.
- Complete concurrency, backup/restore, accessibility, performance, supply-chain,
  and clean-checkout evidence.
- Run the complete acceptance gate with services stopped and a clean tree.

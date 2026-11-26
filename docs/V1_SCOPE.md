# V1 Scope

## Purpose

Security Analyzer follows: Detect → Explain → Practice → Remember.

The completed development V1 will analyze suspicious URLs, QR codes, email, and
SMS; present risk separately from confidence; explain grounded evidence and
uncertainty; teach relevant concepts; and support anonymous and authenticated
learning flows.

## Included

- Passive URL analysis with versioned features and replaceable prediction.
- QR decoding that reuses URL analysis.
- Email and SMS social-engineering analysis.
- Structured results, deterministic Investigator, grounded optional-provider
  fallback, evidence-based Knowledge Checks, Today You Learned, focused Learn
  content, and an optional grounded provider adapter.
- Basic authenticated learning progress.
- Anonymous sessions, email/password accounts, explicit saving and transfer,
  ownership protection, retention, and deletion.
- Flutter Web and Android delivery.

## Excluded

- Active destination DNS, redirect, certificate, page, browser, DOM,
  JavaScript, screenshot, and behavioral inspection.
- Reputation and threat-intelligence APIs.
- Screenshot classification, browser extensions, public reporting, social or
  enterprise features, payments, advanced adaptive learning, and production-
  scale deployment infrastructure.

## Release terminology

A completed development V1 may retain a disclosed development predictor. A
production-ready V1 additionally requires an approved model artifact,
calibration, evaluation, reproducibility records, and operational review.

## Sprint 4 delivered scope

Sprint 4 delivers the explain, practice, and focused anonymous Learn portions:
temporary session-owned analysis references, deterministic grounded
Investigator reports, a constrained optional-provider boundary with typed
fallback, evidence-derived Knowledge Checks, Today You Learned, and six public
Learn topics in responsive Flutter UI. No account, durable progress, database,
external provider, active inspection, or production model was added.

## Sprint 5 delivered scope

Sprint 5 adds PostgreSQL-backed anonymous and authenticated sessions, exact
password hashing, normalized email identity, password-reset and dormant email-
verification architecture, explicit Web/native credential delivery, CSRF, ownership,
explicit Save, unselected anonymous transfer, saved history, persisted
Knowledge Check attempts, topic progress, settings/logout, account deletion,
bounded retention, local Mailpit delivery, and the corresponding responsive
Flutter account experience. It does not add a trained model, active
inspection, a production mail provider, a distributed limiter, or production
deployment architecture.

## Sprint 6 delivered scope

Sprint 6 Path B adds the offline feature-parity, ingestion, leakage-safe split,
baseline, held-out calibration, one-time synthetic evaluation, reproducible
canonical artifact, safe loader, bounded inference, and production-gating
pipeline. It does not add a production model claim or change the user-facing
detector.

Pipeline-ready means the mechanics are implemented and tested. It does not mean
the detector has been empirically validated. Only the project-authored inert
fixture is in scope. External data acquisition, real model selection,
production approval, deployment of a learned classifier, model-driven UI
evidence, and online retraining remain outside V1 until separately approved.

## Sprint 7 delivered scope

Sprint 7 freezes features and hardens the complete development V1: explicit
research-demonstration configuration, privacy-safe logging/cache behavior,
authorization and concurrency regressions, recovery/retention drills,
accessibility automation, bounded performance evidence, release builds,
production-block verification, and supply-chain/release documentation.

The current release remains a controlled research demonstration. Human
accessibility/manual acceptance is complete for the documented local scope. A
trained or empirically validated detector, public production deployment, active
destination inspection, external LLM operation, production mail delivery,
production Android signing/store distribution, and complete disaster recovery
remain outside the delivered V1.

## Focused pre-RC account and experience correction

V1 registration creates an account and then returns the user to Sign In. Email
verification is not required for login, Save, history, progress, transfer,
settings, deletion, or any other normal V1 account feature. Registration does
not automatically send a verification code. The provider-neutral backend
verification endpoints remain dormant for a future feature that genuinely
needs proof of email ownership; they are not exposed in the V1 Flutter UI.

Passwords accept 8–256 Unicode characters and at most 1,024 UTF-8 bytes.
Passwords are preserved exactly and have no composition requirement. The
separate expiring, one-time password-reset flow remains in scope.

Education text now puts the observation and safe action before supporting
detail. Yellow semantic tokens mark Caution, important takeaways, selection,
learning highlights, uncertainty, and focus without replacing the existing
blue, green, pink, or coral roles. Final human accessibility and manual
acceptance passed on 2026-08-02 without claiming complete WCAG conformance.

## Immutable V1 boundary during V2 Sprint 2

V2 Results 2.1 is additive and does not expand or revise the approved V1
release. `/api/v1`, V1 OpenAPI/fixtures, detector schemas and behavior,
Alembic history, saved metadata, and the immutable `v1.0.0` tag remain
unchanged. The sole shared runtime correction scopes existing secure Web
cookies to `/api` so the same ownership controls work for additive API
versions; it does not expose credentials or alter a V1 response schema.

## Immutable V1 boundary during V2 Sprint 4A

Screenshot Analysis is exclusively additive under `/api/v2` and a V2 Flutter
route. `/api/v1`, V1 OpenAPI/fixtures, detector semantics, result schema
versions, and the immutable `v1.0.0` release remain unchanged. The database
status-width migration preserves historical rows and does not rewrite their
metadata. The V1 transfer surface exposes only its original four input types.

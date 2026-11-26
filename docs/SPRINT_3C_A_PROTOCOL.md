# Sprint 3C-A Dark Empirical-Integration Protocol

Status: completed on 2026-08-11; the later B1M-R compatibility specification
does not authorize B1 materialization, so Sprint 3C-B1M remains blocked.

Sprint 3C-A builds observation-only engineering for a future empirical URL
signal. It does not approve B1 materialization, user-facing empirical output,
Level-2 beta use, production use, external-data acquisition, or sealed-test
access.

## Immutable boundaries

- `ENABLE_EMPIRICAL_PREDICTOR` defaults to `false` and is backend-controlled.
- Production rejects empirical enablement before any artifact path is opened.
- Only locally authored synthetic `research_only` artifacts may be used.
- The public API, Flutter UI, persistence, Investigator, Knowledge Checks,
  deterministic evidence, risk, confidence, and recommended actions remain
  unchanged.
- Dark inference may produce only internal, privacy-safe diagnostics.
- B1, B2, their coefficients, and their calibration parameters remain
  unmaterialized.
- Original and HTTPS-control PhiUSIIL final tests remain sealed. PhreshPhish
  TEST remains consumed and excluded. LegitPhish remains governance-rejected.
  DeepURLBench remains governance-held and unacquired.

## Frozen research-only policy

The internal aggregation policy version is
`role-b-research-policy-1.0.0`. It can never lower deterministic risk, increase
confidence, or create, remove, or rewrite evidence. Its output is discarded
before the normal `AnalysisResult` is returned. It is not approved as a future
Level-2 product policy.

## Runtime representation

The approved representation is `url-text-normalized-1.0.0` followed by
`url-character-hashing-1.0.0`: character 3-5 grams, 2^20 buckets, MurmurHash3
seed 0, `alternate_sign=false`, duplicate accumulation, and L2 normalization.
Runtime code must not import scikit-learn, SciPy, research databases, or ML
training code.

## Artifact boundary

The only approved 3C-A artifact is synthetic and non-executable. Its fixed file
set is `manifest.json`, `model.json`, `coefficients-0000.f32le`,
`calibration.json`, and `evaluation.json`. Every file has a declared exact byte
count and SHA-256. The coefficient payload contains exactly 2^20 little-endian
float32 values (4,194,304 bytes). Unknown files, directories, links, special
files, duplicate JSON keys, invalid dimensions, missing provenance or
calibration, unsupported versions, non-finite parameters, size mismatches, and
digest mismatches fail closed.

The later B1M-R compatibility correction explicitly migrates temporary
synthetic fixtures to the version-2 package schemas and rejects version 1. It
does not reinterpret this historical 3C-A format in place and does not create a
B1 artifact.

## Human retention checkpoint

The private X2B development database and required protocol/gate reports remain
retained without copying through 2026-09-10. Before that date, a human must
explicitly approve either `SPRINT 3C-B1M - B1 Reproducible Materialization and
Parity` or deletion of the private research data. There is no unattended
deletion task and Sprint 3C-A does not extend the deadline.

## Completion gate

Completion requires strict artifact and parity tests, dark response-equivalence
tests, production configuration-matrix rejection, fallback and privacy tests,
the full backend and ML 95% branch-coverage gates, PostgreSQL and Mailpit
integration, Flutter tests and builds, browser E2E, Android signature
verification, reproducible contracts, dependency/security/privacy/repository
audits, stopped services, a clean working tree, and explicit confirmation that
no B1 artifact or external dataset was created.

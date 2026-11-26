# Release version inventory

Target release identity: **Development V1 / Research Demonstration**, annotated
tag `v1.0.0` after every final gate passes.

| Component | V1 value | Status |
|---|---|---|
| Flutter package | `1.0.0+1` | aligned |
| Backend Python distribution / package | `1.0.0` | aligned (PEP 440) |
| ML Python distribution | `1.0.0` | aligned (PEP 440; research-only) |
| FastAPI metadata | `1.0.0` | aligned |
| API route prefix | `/api/v1` | preserved |
| Result schema | `1.1.0` | preserved |
| Ownership response schema | `1.0.0` | preserved |
| Account response schema | `1.1.0` | preserved |
| Education response schema | `1.1.0` | preserved |
| Trusted snapshot schema | `trusted-analysis-snapshot-1.0.0` | preserved |
| Alembic head | `410d5679314f` | preserved |
| URL feature schema | `url-lexical-1.0.0` | preserved |
| URL preprocessing | `url-numeric-identity-1.0.0` | preserved |
| Development predictor | `development-rule-predictor-1.0.0` | preserved and visibly labeled |
| Development calibration | `development-ordinal-calibration-1.0.0` | preserved |
| Passive URL policy | `passive-url-policy-1.0.0` | preserved |
| Message feature/policy/predictor | `message-indicators-1.1.0` / `message-policy-1.1.0` / `development-message-decision-table-1.1.0` | preserved |
| QR decoder/policy | `pillow-12.3.0+zxing-cpp-3.1.0` / `qr-content-policy-1.0.0` | verified from locks/runtime |
| Investigator/catalog | `deterministic-investigator-1.2.0` / `education-catalog-1.2.0` | preserved |
| Artifact manifest/model/calibration schema | `transparent-model-manifest-1.0.0` / `transparent-logistic-model-1.0.0` / `sigmoid-calibration-1.0.0` | preserved; research-only |
| PostgreSQL image | `postgres:17.10-bookworm@sha256:4f736ae292687621d4dbe0d499ffd024a36bd2ee7d8ca6f2ccd4c800f047b394` | immutable digest recorded |
| Mailpit image | `axllent/mailpit:v1.30.6@sha256:7f33095f80e901f6ad08028f06ca284aa58fe84942be5496008d041d3b9f4d4d` | immutable digest recorded |
| Gradle wrapper | `9.1.0` | distribution and wrapper checksums verified |

Release alignment changes only application/package display identity. No API
route, result schema, feature schema, preprocessing, predictor, calibration,
policy, decoder, artifact schema, migration, or saved historical result
metadata changes with this release finalization.

Final human approval was recorded on 2026-08-02. The `v1.0.0` tag remains
classified as **Development V1 / Research Demonstration**, not as a production
phishing-classification release.

## V2 development HR1 metadata

New message analyses created after Sprint 5A-HR1 use
`message-indicators-1.2.0`, `message-policy-1.2.0`, and
`development-message-decision-table-1.2.0`. This additive V2 development
metadata does not rewrite the immutable V1 inventory above or saved historical
results.

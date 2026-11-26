# Sprint 7 supply-chain review

This review is the release checkpoint for a local research
demonstration. It is not a legal opinion and does not claim platform-independent
bit-for-bit dependency reproduction.

## Immutable infrastructure inputs

| Component | Reviewed reference |
| --- | --- |
| PostgreSQL | `postgres:17.10-bookworm@sha256:4f736ae292687621d4dbe0d499ffd024a36bd2ee7d8ca6f2ccd4c800f047b394` |
| Mailpit | `axllent/mailpit:v1.30.6@sha256:7f33095f80e901f6ad08028f06ca284aa58fe84942be5496008d041d3b9f4d4d` |
| Gradle distribution | 9.1.0 complete distribution; SHA-256 `b84e04fa845fecba48551f425957641074fcc00a88a84d2aae5808743b35fc85` |
| Gradle wrapper JAR | SHA-256 `76805e32c009c0cf0dd5d206bddc9fb22ea42e84db904b764f3047de095493f3` |

The image references retain readable tags and add locally verified immutable
repository digests. Compose validation passes. Both services remain
development-only, bind only to loopback, and were stopped after verification.

## Python locks and advisories

`backend/requirements.lock` and `ml/requirements.lock` retain exact versions.
The backend runtime lock excludes NumPy, SciPy, scikit-learn, joblib, narwhals,
and threadpoolctl. On 2026-07-29, separate `pip-audit` checks of both exact locks
reported **no known vulnerabilities**.

The locks do not use `--require-hashes`. A Windows-wheel-only hash list would be
incomplete for a clean Linux installation, while an incomplete multi-platform
list would fail closed unpredictably. No approved cross-platform lock-generation
policy/tool is present, and introducing one during feature freeze would change
the installation authority. Exact versions, isolated clean installation,
advisory scans, package metadata, and runtime checks remain the tested controls.
This bounded low residual is accepted for the research release, not described
as complete supply-chain reproducibility.

### Direct runtime/research license checkpoint

| Packages | Version(s) | Declared license metadata |
| --- | --- | --- |
| Alembic | 1.18.5 | MIT |
| argon2-cffi | 25.1.0 | MIT |
| FastAPI | 0.139.2 | MIT |
| idna | 3.18 | BSD-3-Clause |
| Pillow | 12.3.0 | MIT-CMU |
| psycopg / psycopg-binary | 3.3.4 | LGPL-3.0-only |
| Pydantic / pydantic-settings | 2.13.4 / 2.14.2 | MIT |
| SQLAlchemy | 2.0.51 | MIT |
| tldextract | 5.3.1 | BSD-3-Clause |
| Uvicorn | 0.51.0 | BSD-3-Clause |
| zxing-cpp | 3.1.0 | Apache-2.0 |
| joblib | 1.5.3 | BSD-3-Clause |
| narwhals | 2.24.0 | MIT |
| NumPy | 2.5.1 | BSD-3-Clause plus bundled 0BSD/MIT/Zlib/CC0 notices |
| scikit-learn | 1.9.0 | BSD-3-Clause |
| SciPy | 1.18.0 | BSD-3-Clause plus bundled runtime notices |
| threadpoolctl | 3.6.0 | BSD-3-Clause |

Installed package metadata and bundled license files remain the authority for
full notices.

## Flutter lock and advisories

`frontend/pubspec.lock` retains versions and hosted-package SHA-256 values.
`flutter pub outdated` reported all direct and dev dependencies current; seven
SDK-constrained transitive packages have newer non-resolvable releases, so no
broad upgrade was made. An OSV batch query covered all 77 exact hosted packages
and returned zero known advisories.

Every one of the 77 hosted cache entries had a license file. Text classification
for inventory found 69 BSD-family, seven Apache-2.0, and one MIT license; none
were missing or required an unknown/manual bucket. Flutter SDK components use
the SDK's bundled notices. This inventory is a compliance aid, not legal advice.

## Repository and model-format audit

`scripts/audit_repository.py` scans tracked Git history in memory and prints
counts only. At the checkpoint it found zero private-key, AWS, OpenAI, GitHub,
or Slack token-shaped values; zero tracked private environment files; and all
private/generated probe paths ignored. Pattern scanning cannot prove that no
secret of an unknown format ever existed, so credentials must still never be
committed.

The same audit found zero tracked `.pkl`, `.pickle`, `.joblib`, `.onnx`, `.pt`,
`.pth`, `.h5`, or `.bin` model artifacts and zero executable-model loaders in
the backend. The runtime accepts only bounded, schema-validated canonical JSON
and still rejects every Sprint 6 artifact for production.

## Production fail-closed matrix

The focused gate passed 58 tests covering development predictor, missing
configuration/artifact files, research-only state, malformed/binary/duplicate
metadata, digest mismatch, feature schema, preprocessing, calibration, missing
evaluation metadata, ordinary relabeling, active inspection, screenshots,
external Investigator, debug, wildcard CORS, missing database/account secrets,
and forbidden provider injection. Errors are generic and tested not to include
temporary full paths, private artifact payload markers, database passwords, or
secret values.
# Sprint 3C-A supply-chain update

On 2026-08-11, exact backend and ML locks again returned zero known
vulnerabilities, and an OSV batch query returned zero known vulnerabilities for
all 77 hosted packages in `pubspec.lock`. Repository audit found zero
executable model artifacts/loaders and zero recognized history-secret matches.
The new empirical loader accepts only bounded data files and never imports
artifact-provided code. No usable synthetic or empirical model is committed.

# Sprint 4A OCR and dependency update

The adopted OCR runtime is built from frozen Debian snapshot inputs, Tesseract
5.5.3 source commit `db0ec62f81b0737fbbe184d8fea40af5738f8eef`, pinned
Leptonica source, and the exact English `tessdata_fast` artifact. Its selected
image ID is `sha256:7bddd0d9f417f6de4ee8066235de27bd6ee51d334a4c8d0628b7284ac7aee49a`;
the normalized rootfs and runtime SBOM reproduce exactly across two clean
builds.

The committed exact-version inventory contains 61 advisory records with 48
`NOT_APPLICABLE`, 13 application-reviewed `ACCEPTED_LOW_RISK`, zero
`REQUIRES_MITIGATION`, and zero `BLOCKING`. The engineering license/notices
inventory passes, while public redistribution remains blocked on
`HUMAN_LICENSE_REVIEW_REQUIRED`.

At final Sprint 4A acceptance, both pinned Python locks returned zero known
advisories. `scripts/audit_dart_osv.py` queried all 77 exact hosted Dart
packages and returned zero advisories. The repository/history audit again
reported zero recognized secret shapes, tracked private environment files,
executable model artifacts, or backend executable-model loaders.

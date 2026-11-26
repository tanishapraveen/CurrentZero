# Sprint 7 report

Release identity: **Development V1 / Research Demonstration**

Final source versions are aligned to `v1.0.0`; the annotated tag is created only
after the final working-tree and isolated-copy gates pass.

## Outcome

Sprint 7 hardening, final human approval, and release finalization are complete.
No production-ready detector claim is made: passive functionality is real, the
predictor is a disclosed deterministic placeholder, the ML pipeline and its
artifacts are research-only, no empirical model is approved, and production
classification startup fails closed.

## Delivered work

- Traceable security, privacy, authorization, and release findings.
- Serialized concurrent transfer idempotency and expanded ownership/deletion/
  expiry concurrency regressions.
- Explicit fail-closed `research_demonstration` profile and exact visible
  release disclosure.
- Central private-response no-store policy and identifier/log redaction.
- Synthetic retention and backup/restore acceptance with guaranteed cleanup.
- Accessibility semantics, keyboard-order/responsive/non-color automation, and
  account-dialog lifecycle correction.
- Bounded local performance and Web startup benchmarks without weakened
  controls.
- RC version alignment, production-gate matrix, immutable container digests,
  dependency/license/advisory review, Gradle and repository integrity audits.
- Release notes, changelog, acceptance matrix, checklist, and updated core V1
  documentation.

## Current automated results

| Gate | Result |
| --- | --- |
| Backend | 417 passed, 1 optional skip, 95.17% branch coverage |
| Explicit Mailpit | 1 passed |
| ML | 66 passed, 95.78% branch coverage |
| Python quality | 137 files formatted; Ruff clean; strict mypy 114 backend/script and 11 ML files; Bandit 0 findings; pip check clean |
| Flutter | 53 files formatted unchanged; analyze clean; 55 tests passed |
| Contracts | OpenAPI and deterministic fixtures regenerated with zero diff |
| Browser E2E | Passed real local Flutter Web-to-FastAPI critical flow |
| Web build | Release JavaScript build passed |
| Android | Debug APK built; official apksigner reports v2=true, one RSA-2048 debug signer |
| APK SHA-256 | Working build `36F0F1143EF776A7996BCA0BBBB946226AD190878D144D06B90929CFEBA47711`; clean build `699E6C67BCEC4D24780888D0D3D66B2D82B7F802D431B0E25229C783CE11BB3F`; debug-byte reproducibility not claimed |
| Production block | 58 focused cases passed with safe failures |
| Recovery | Alembic `410d5679314f`, 11 constraints, ownership/sessions/tokens/metadata and row counts verified; dump/databases removed |
| Performance | Every documented local regression budget passed |
| Supply chain | No known Python/Dart advisories in the reviewed exact locks; container/Gradle/repository checks passed |

The main backend run emits one upstream FastAPI/Starlette TestClient
deprecation warning. Flutter Web emits an optional Cupertino font notice while
the application uses Material icons. Android emits an SDK XML tool-version
warning. These bounded limitations are documented and did not invalidate the
artifacts.

## Findings

- No open critical or high finding.
- `S7-REL-001`, `S7-CONFIG-002`, and `S7-OPS-003`: medium, fixed and closed with
  regression/evidence.
- `S7-A11Y-004`: medium release gate, closed by completed human assistive-
  technology, keyboard, zoom, and manual review on 2026-08-02.
- `S7-SUPPLY-005`: low, accepted and documented; exact Python locks lack
  per-artifact hashes, so complete cross-platform supply-chain reproducibility
  is not claimed.
- `S7-REPRO-009`: medium, fixed and closed after corrected clean-check proof.
- `S7-BUILD-010`: low, accepted and documented; independent debug APK hashes
  differ, so each artifact is verified separately and byte reproducibility is
  not claimed.

See `SPRINT_7_FINDINGS.md` for full reproduction, impact, resolution, coverage,
residual limitation, and closure decisions.

## Performance host summary

Windows 11 build 26200; HP Pavilion x360 14-dy2xxx; Intel Core i5-1235U (10
physical/12 logical processors); 15.70 GiB RAM. Argon2id remained time cost 3,
memory 65,536 KiB, parallelism 4, hash length 32, salt length 16. All detailed
warmups, iterations, p95/single-operation results, cleanup, and interpretation
limits are in `PERFORMANCE.md`.

## Manual and accessibility status

Automated evidence does not substitute for human review. On 2026-08-02 the
project owner explicitly completed and approved every required row in
`ACCESSIBILITY_EVIDENCE.md` and `MANUAL_ACCEPTANCE.md`. No screenshot, personal
reviewer identifier, or exact assistive-technology version is retained; that
evidence-minimization boundary is explicitly accepted. Complete WCAG
conformance or certification is not claimed.

## Clean-checkout status

Passed against corrected isolated commit
`9507e66134cd07c72aabe263673d729ee4549786` with Windows
`core.autocrlf=true`.

The first isolated attempt correctly blocked on `S7-REPRO-009` when Windows
converted the byte-hashed governed JSONL to CRLF. The fix pinned that file to
LF without changing its content or approved manifest digest. A brand-new
worktree then checked out SHA-256
`2ef33bfbe0f328132b41bdff923b9c669a9b24db7ab77ffaeb5fb41d499bf99b`.

No `.env`, `.env.compose`, virtual environment, Flutter build, database volume,
research artifact, or private configuration was copied. Fresh Python/Flutter
dependencies came from committed locks; fresh random Compose credentials and
unique volumes were created. Digest-pinned PostgreSQL/Mailpit became healthy;
the backend migration created Alembic head `410d5679314f` from disposable empty
databases.

The isolated run repeated 417 backend tests/95.17%, explicit Mailpit delivery,
66 ML tests/95.78%, all Python static checks, 55 Flutter tests/analyze, contract
regeneration, release-version/repository audits, the real browser flow, and
development/testing/research health. Production failed for the intended absent
approved-artifact reason with redacted configuration errors. Web and Android
builds passed; the clean APK verified v2=true with one RSA-2048 debug signer
and had per-build SHA-256
`699E6C67BCEC4D24780888D0D3D66B2D82B7F802D431B0E25229C783CE11BB3F`.

The isolated tracked tree had no drift. Only the default empty
`quishguard_dev` database remained before teardown. Both unique volumes, the
worktree/credentials/environment/builds, pytest directories, ports 45432,
41025, 48025, 7357, 7358, 8000, 4444, and browser/server processes were removed
or verified absent. Normal development volumes were never reused or deleted.

## Release decision

Current readiness: **approved for `v1.0.0` as Development V1 / Research
Demonstration only**. The stable semantic version identifies the finalized
educational V1 codebase; it does not approve the placeholder predictor, research
artifacts, or public production deployment.

## Pre-RC correction addendum (2026-07-30)

Approved focused corrections now provide a real account `Form`, neutral
registration confirmation, centralized development mail identity, bounded
personal-information request recognition, sender-recognition context that
cannot lower technical risk, evidence-grounded teaching, a concise first
viewport, typed Web education concurrency, and password clearing after account
success. The corrected real browser flow and complete relevant gates passed.

The current evidence is 466 backend tests at 95.28% coverage, one explicit
Mailpit integration pass, 62 Flutter tests, clean Python/Dart static checks,
clean dependency/contract checks, passing Web and APK builds, verified APK v2
debug signing, and a passing ChromeDriver critical flow. This addendum does not
complete any human accessibility or manual acceptance row, and no RC tag has
been created.

## Human-review correction addendum (2026-07-31)

Four focused corrections are implemented after the prior gate: normal account
use no longer depends on email verification; the exact-input password minimum
is 8 characters; user-facing explanation and account language is shorter and
more concrete; and centralized semantic-yellow tokens now cover the approved
Caution, learning, takeaway, selection, uncertainty, and focus roles.

Account schema `1.1.0`, education catalog `1.2.0`, and deterministic
Investigator `1.2.0` identify the relevant contract/content changes. Backend
verification architecture remains dormant; password reset remains separate.
No active inspection, external model/provider, authorization bypass, or
credential-transport change was added. The full post-correction gate is
complete: 473 backend tests were collected (**472 passed, one optional Mailpit
test skipped**) at **95.28%** branch-aware coverage; the explicit Mailpit test
passed; Flutter passed **68 tests** with clean format/analyze and validation p95
**21.189 ms**; and the prior ML gate remains **66 passed / 95.78%**. Ruff,
strict mypy, Bandit, `pip check`, and `pip-audit` are clean.

The isolated ChromeDriver flow passed against migrated disposable PostgreSQL.
The Web release and Android debug APK rebuilt; APK v2 signing verified with one
RSA-2048 debug signer. A live implementation-side browser pass verified the
account-ready confirmation, immediate unverified login, explicit Save, owned
history, Knowledge Check progress, immediate progress refresh, logout,
Mailpit-backed reset, and new-password login. A separate release-bundle URL
flow produced no browser warning/error entries. Human accessibility/manual
acceptance remains pending and no RC tag exists.

## V1 release-finalization addendum (2026-08-02)

The project owner provided final human approval and completed every required
manual-acceptance and accessibility row. Final metadata is `1.0.0` for the
backend, ML distribution, and FastAPI display version and `1.0.0+1` for Flutter.
`/api/v1`, result/feature/preprocessing/policy/calibration/decoder/artifact
schema versions, Alembic history, and saved historical metadata are unchanged.

Final working-repository evidence:

- backend: **472 passed, one expected optional Mailpit skip**, one documented
  upstream warning, **95.28%** branch-aware coverage;
- explicit real Mailpit delivery: **1 passed**;
- ML: **66 passed**, **95.78%** branch-aware coverage;
- Flutter: **68 passed**, **55 files format-clean**, analysis clean;
- backend/scripts Ruff: **120 files format-clean**, lint clean; ML Ruff:
  **22 files format-clean**, lint clean; strict mypy: **117 backend/script** and
  **11 ML** source files;
- Bandit: zero findings across backend source and release scripts; `pip check`
  clean; both exact Python locks and all **77** hosted Dart packages returned
  zero known vulnerabilities; direct Flutter dependencies are current;
- Alembic current/head: `410d5679314f`; `alembic check` found no schema drift;
- OpenAPI plus 12 deterministic fixtures regenerated with zero hash drift;
- focused production/config/artifact suite: **64 passed**; production
  classification remains blocked without an approved empirical artifact;
- real ChromeDriver critical flow: passed; Web release build: passed;
- Android debug APK: built, embedded `versionName=1.0.0` / `versionCode=1`, and
  verified with APK Signature Scheme v2 plus one RSA-2048 Android Debug signer;
- repository audit: 301 tracked files, zero recognized history-secret matches,
  zero sensitive environment files, zero executable model artifacts/loaders,
  and verified Gradle wrapper integrity.

Equivalent isolated-copy evidence used a Git archive of pre-finalization HEAD
with only the approved finalization overlay, a fresh Python environment from the
exact locks, fresh credentials, and unique disposable PostgreSQL/Mailpit
volumes. It repeated backend/ML coverage, Mailpit, migrations/schema drift,
Python/Flutter static checks, all Flutter tests, E2E, Web/APK builds, signature
and embedded-version checks, and contract regeneration. All 301 tracked files
matched the intended final source after Git filters. Test listeners, containers,
volumes, credentials, environment, builds, and the isolated directory were
removed.

Working APK SHA-256:
`0C610D43CE9EC614BE1077F3795E6FCF6CAD01CB488C6DDB2B522E5C598C9577`.
Isolated APK SHA-256:
`48B6C111CE36804F8A030C748B55187C586C3452BAFA96B367E7EDFFDF9FA381`.
Debug APK byte reproducibility remains unclaimed.

An additional optional synthetic backup/restore-helper rerun stopped at its
superseded expectation that registration emits verification mail. Registration
correctly emitted no mail, the helper's `finally` cleanup removed its temporary
database, and no credential was printed. This local research-helper limitation
does not alter the enumerated final gate or claim production recovery.

Final readiness: **approved for `v1.0.0` as Development V1 / Research
Demonstration only**. Active destination inspection and external AI remain
disabled; Mailpit is development-only; the Android APK is debug-signed; public
production deployment is not part of V1.

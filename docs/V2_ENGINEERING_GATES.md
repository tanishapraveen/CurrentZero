# V2 Engineering Gates, Regression Baseline, and Risks

## V1 baseline authority

Sprint 0 recorded the following from exact `v1.0.0` before creating the V2
branch. The branch started from the identical commit and tree.

| Gate | Approved V1 result |
| --- | --- |
| Backend | 473 collected; 472 passed; one expected optional Mailpit skip; 95.28% branch-aware coverage |
| Explicit Mailpit | 1 passed against the local service |
| ML | 66 passed; 95.78% branch-aware coverage |
| Flutter | 68 passed; 55 files format-clean; analysis clean |
| Python quality | Backend/scripts and ML Ruff clean; strict mypy clean; Bandit zero findings; `pip check` clean |
| Database | PostgreSQL integration passed; Alembic current/head `410d5679314f`; no schema drift |
| Contracts | OpenAPI plus 12 deterministic fixtures regenerated with zero hash drift |
| Production fail-closed | 64 focused production/config/artifact cases passed; placeholder classification remained blocked |
| Browser | Real ChromeDriver URL/QR/email/SMS/education/account/save/history/progress/logout flow passed |
| Builds | Flutter Web release and Android debug APK passed |
| APK | Version `1.0.0` / code 1; v2 signature; one RSA-2048 Android Debug signer |
| Dependencies | Python lock audits and 77 hosted Dart package queries returned zero known vulnerabilities |
| Repository | 301 tracked files; zero recognized history-secret matches, sensitive environment files, or executable model artifacts/loaders |
| Isolation | Equivalent isolated source matched all 301 tracked files and repeated tests, services, migrations, E2E, builds, signing, and contract checks |
| Human | Required manual and accessibility rows passed by explicit final approval |

The finalization evidence is in `SPRINT_7_REPORT.md`, `RELEASE_CHECKLIST.md`,
and `RELEASE_NOTES.md`. The optional backup helper's obsolete registration-mail
assertion remains an accepted low finding and is not misreported as a passing
production recovery guarantee.

## Permanent V1 regression matrix

| Critical capability | Existing authority | Required in V2 |
| --- | --- | --- |
| Configuration and production rejection | `test_config.py`, production/artifact focused tests | Run every sprint that touches settings, flags, artifacts, or deployment; full release gate at RC |
| URL normalization/features/prediction/evidence | URL unit/service/schema/contract tests and URL fixtures | Never replace; run for any analyzer, result, model, or shared-schema change |
| QR safety and URL reuse | QR decoder/service/API/widget tests and safe PNG fixture | Run for Analyze navigation, results, screenshot QR, camera, and dependency changes |
| Email/SMS evidence and URL reuse | Message evidence/URL/service/API/widget tests | Run for results, empirical message model, screenshot OCR, feedback, and education changes |
| Risk/confidence separation and failed-result behavior | Schema, result, prediction, Investigator, and widget tests | Required for every result/model/AI sprint |
| Grounded Investigator/fallback | Deterministic, provider, reference, education API and widget tests | Add V2 guided/free-text tests without removing fallback coverage |
| Knowledge Check/Learn/Today | Education catalog/service/schema/API/Flutter tests | Required for Results, Learning Studio, progress, and personalization |
| Web/native sessions | Account security/API, HTTP client, secure vault, hostname tests | Required for navigation, Home aggregation, providers, and production |
| CSRF/cookies/CORS/ownership | API, temporary-session, PostgreSQL authorization, browser E2E | Required for every private route or deployment change |
| Save/history/transfer/deletion | Ownership repositories/APIs, account controller/page, E2E | Required for new input kinds, Home recent activity, progress, feedback, and migrations |
| Progress ownership/refresh | Education/progress integration and Flutter refresh regression | Required for Learning Studio, practice, Skill Map, and recommendations |
| Privacy/logging/cache | Logging, response-cache, repository audit and privacy scans | Required whenever payload, route, provider, persistence, or analytics changes |
| Database constraints/migrations/retention | PostgreSQL integration, Alembic drift, deletion/retention tests | Upgrade from V1 representative data for every migration sprint |
| Model integrity and scientific isolation | artifact/model factory/inference plus ML data/split/evaluation/packaging tests | Extend for empirical sources; never weaken research/production separation |
| Real browser flow | ChromeDriver critical flow | Preserve V1 flow and add enabled V2 critical paths incrementally |
| Web/Android builds and APK verification | release builds and apksigner | Run each UI/native dependency sprint and full RC gate |
| Human accessibility/manual acceptance | V1 evidence matrices | New/changed critical flows require new human rows; V1 approval is not reused as V2 proof |

V2 tests add to this matrix. A redesigned widget may replace an obsolete
widget-specific assertion only when equivalent user behavior remains covered
and the change is explicitly reviewed; critical-flow coverage cannot disappear.

## Standard sprint test gate

Select every relevant layer and report exact counts, coverage, warnings, skips,
and limitations:

- backend and ML unit/integration suites with branch coverage not below the V1
  95% floor;
- PostgreSQL/Mailpit integration, Alembic upgrade from V1, head/drift,
  constraints, ownership, retention, and deletion when persistence changes;
- OpenAPI V1 semantic compatibility, V1/V2 snapshots, typed fixture
  reproducibility, and Flutter DTO parsing;
- Ruff, strict mypy, Bandit, formatting, Flutter analysis, dependency/license/
  vulnerability checks, secret/privacy/raw-data/artifact/repository scans;
- Flutter widget tests at normal, narrow, and 200% scaling plus reduced motion,
  focus, semantics, loading, empty, partial, offline, and error states;
- real browser critical flows; Web build; Android build/signature and physical
  device checks when native behavior changes;
- clean-checkout or equivalent isolated verification for every release
  candidate and for migrations/model/provider changes where reproducibility is
  material;
- sprint-specific human accessibility, comprehension, content, beta, or
  operational evidence.

## V2 risk register

| ID | Severity | Risk | Required treatment / release effect |
| --- | --- | --- | --- |
| V2-RISK-001 | Critical | Unapproved or leakage-contaminated empirical data creates false performance claims | Dataset approval and group/time-aware splits before training; blocks empirical and stable production release |
| V2-RISK-002 | Critical | Research-only, corrupt, or incompatible model starts in production | Integrity/approval registry and fail-closed startup; blocks production |
| V2-RISK-003 | High | Screenshot/OCR exposes private images or treats incorrect OCR as observed fact | Request-lifetime raw bytes, local-first review, separated evidence/reliability, no logs/provider upload; blocks Sprint 4 |
| V2-RISK-004 | High | External AI invents evidence, modifies result, or leaks private content | Immutable grounding contract, evidence-ID validation, minimization, bounded topics, fallback; blocks provider enablement |
| V2-RISK-005 | High | V2 schema/migration damages V1 history or ownership | Append-only migrations, representative V1 upgrade fixture, metadata snapshots, cross-user/deletion tests; blocks migration sprint |
| V2-RISK-006 | High | Flag mismatch exposes disabled capability or weakens a security boundary | Backend capability authority, fail-closed combinations, production configuration validation; blocks feature enablement |
| V2-RISK-007 | High | Production providers/logging/analytics collect raw submissions or credentials | Approved event/payload allowlists, scans, provider review, secrets boundary; blocks production |
| V2-RISK-008 | High | Camera permissions or lifecycle capture more than the user expects | Just-in-time permission, explicit scan boundary, no background recording, alternative input; blocks live QR |
| V2-RISK-009 | Medium | Rich results and Home become cognitively dense | first-viewport hierarchy, progressive disclosure, timed comprehension and beta testing |
| V2-RISK-010 | Medium | Color/motion/interactive diagrams exclude users | semantic redundancy, reduced motion, static alternatives, keyboard/screen-reader tests and human review |
| V2-RISK-011 | Medium | Recommendations become opaque tracking or manipulative engagement | approved signals, visible reason, opt-out/clear/delete, no guilt/competition |
| V2-RISK-012 | Medium | Native OCR/camera/animation dependencies increase APK size and build fragility | dependency checkpoint, size/performance budgets, Web/Android/physical-device matrix |
| V2-RISK-013 | Medium | Product naming remains unresolved too long and leaks into stable identifiers/assets | mandatory Sprint 1 checkpoint and centralized identity; blocks final branded assets/domain/store work |
| V2-RISK-014 | Medium | Scope is too large for safe uninterrupted implementation | named sub-sprint gates, reviewable commits, approval stops, feature flags |
| V2-RISK-015 | Medium | Public production operations exceed a student project's support capacity | explicit operational ownership, runbooks, monitoring, abuse controls, backup/restore and beta gates; blocks stable release |
| V2-RISK-016 | Low | Existing large Flutter presentation files make change review difficult | extract tested shared components incrementally; no broad rewrite |

Critical/high risks block the associated capability and release until closed.
Medium risks require closure or explicit documented acceptance before release.

## Known technical debt

| Debt | V2 disposition |
| --- | --- |
| Deterministic development predictor | Retain for labeled development; replace only after Sprint 3 artifact approval |
| Synthetic research fixture and research-only artifacts | Retain as pipeline regressions; never cite as empirical performance |
| Large education/analyzer presentation widgets | Incrementally extract shared V2 components in Sprints 1–2 with widget regressions |
| V1 analyzer-oriented navigation | Replace at presentation layer in Sprint 1; preserve controllers/gateways |
| One broad existing `ENABLE_AI_INVESTIGATOR` meaning | Resolve compatibility/alias strategy in Sprint 5 without weakening fallback |
| Optional backup helper expects retired registration mail | Correct only in an approved operations/tooling task and add regression; not a Sprint 0 change |
| Exact Python locks lack per-artifact hashes | Reassess with production platform matrix in Sprint 8A |
| Debug-signed Android only; no physical-device secure-storage proof | Address in Sprint 4B/8A; blocks production distribution |
| No production email, deployment, monitoring, backup, or analytics | Address through separately approved Sprint 8A providers |
| No empirical dataset/model | Sprint 3A–3C; blocks stable public release |
| No screenshot/OCR/live camera | Sprint 4A–4B after dependency/privacy approval |
| Accessibility evidence covers V1 only | Preserve baseline and record new evidence for each changed V2 flow |

## Sprint 2 gate result

Automated gate: **Passed**. Backend: 515 passed, one optional skip, 95.14%
branch coverage; explicit Mailpit: 1 passed; ML: 67 passed, 95.27%; Flutter:
124 passed; ChromeDriver critical flow: passed; Web/APK builds and APK v2
signature: passed; static/type/security/dependency/repository/version/
contract/migration gates: passed.

Two real-browser findings were fixed and regressed: Web cookie scope across API
versions and unbounded wide Anatomy layout. No critical/high or unaccepted
medium automated blocker remains. The exact-lock hash residual and debug-sign
boundary remain previously accepted development limitations.

Human gate: **Approved 2026-08-07**. The project owner completed the focused
content, optional-state, error, keyboard, and visible-focus review and
explicitly accepted the recorded development-only assistive-technology/zoom
evidence gaps. This is not WCAG certification. Sprint 3A was separately
authorized.

## Sprint 3A gate result

Documentation/governance gate: **Passed**. Source states, licences, provenance
questions, labels, privacy/retention/integrity, leakage groups, four-way split,
final-test isolation, experiment matrices, calibration, source-shortcut tests,
provisional targets, claim boundaries, and message preprocessing are frozen as
pre-data plans.

Verification: ML 67 passed at 97.15% coverage; focused backend model/feature
boundary 95 passed; scoped formatting/Ruff, strict mypy, Bandit, pip check,
dependency audits, repository audit, ignore/data/privacy assertions, and
service shutdown passed. The repository-wide Ruff command disclosed three
pre-existing release-script import-order findings outside the documentation-
only diff; relevant ML lint is clean.

No source was downloaded and no empirical dependency, runtime, API, migration,
detector, feature schema, model, or artifact changed. Sprint 3B is not
authorized.

## Sprint 3B-URL pre-final gate result

Pre-final research execution is complete. Official-source acquisition,
privacy-first ingestion, exact feature-contract checks, conflict quarantine,
grouped four-way splitting, validation-only candidate comparison, independent
Platt calibration, bootstrap intervals, feature-family ablations, and explicit
source-shortcut diagnostics passed their fail-closed implementation gates.

The empirical candidate is **not approved**. Removing the source-format scheme
feature reduced validation PR-AUC by 0.2477, which triggers the frozen
source-shortcut block. The final test remains sealed and unscored; no frozen
threshold, artifact, or product predictor was approved. The required next
action is human review of the pre-final report, followed by an explicit
decision to revise the research design or authorize a separately scoped final
unseal. Sprint 3C and
message-model work remain unauthorized.

Verification: ML 93 passed at 95.04% branch coverage; focused empirical tests
26 passed; ML Ruff and strict mypy passed. Backend 499 passed with 37 optional
integration skips when PostgreSQL and Mailpit were stopped; backend Ruff and
strict mypy passed. Repository, ignore, tracked-data, processed raw-marker,
configuration, and deterministic-reproduction checks passed. No research,
backend, Flutter, ChromeDriver, database, or mail process remains running.

## Sprint 3B-URL-R gate state

The implementation gate passed: ML 104 tests/95.27% branch coverage; backend
535 passed plus one expected Mailpit skip/95.15%; explicit Mailpit test passed;
migrations are at `410d5679314f (head)` with no drift; dependency and repository
audits passed. Three unchanged root-script Ruff import-order findings remain
documented and outside this checkpoint's scope.

The scientific release gate is intentionally closed: source-shortcut
remediation did not authorize selection, gate freezing, final access, artifact
packaging, or predictor integration.
# Sprint 3C-A gate result

Automated gate: **Passed with one documented provisional performance-target
miss**. The observation-only empirical URL infrastructure meets strict
preprocessing/hash parity, artifact integrity, typed fallback, public-response
equivalence, no-persistence, production-before-filesystem rejection, mandatory
request/memory bounds, backend/ML coverage, PostgreSQL/Mailpit, Flutter, E2E,
build/signing, contract, dependency, and repository gates. The final synthetic
artifact-load p95 was 112.639 ms against the 100 ms target; no safety control
was weakened, and the approved protocol defers release-blocking judgment for
target misses.

The conditional 3C-A coverage item is closed: the complete ML suite passes 198
tests at exact branch-enabled aggregate coverage 95.15411241140596%, above the
unchanged >=95.00% requirement. The artifact-load result is classified **LOW /
NON-BLOCKING ENGINEERING PERFORMANCE TARGET MISS** and remains documented for
possible reassessment with a real B1 artifact during an approved 3C-B1M phase.

This result approves dark synthetic infrastructure only. It does not approve
B1 materialization, a trained model, external confirmation, a Level-2 Role-B
policy, production enablement, or Sprint 3C-B1M.

# Sprint 3C-B1M gate result

B1 deterministic reconstruction and private materialization passed its frozen
input, environment, two-run byte identity, X2B aggregate metric, three-way
prediction/threshold parity, dark Role-B, production-rejection, privacy, and
mandatory runtime/memory gates. Real B1 fresh-process load p95 was 888.001 ms,
so the provisional 100 ms engineering target remains a documented LOW /
NON-BLOCKING miss; no integrity control was weakened.

This checkpoint does not approve public empirical output, a Level-2 Role-B
policy, external confirmation, product beta, production, B2, or Sprint 3C
continuation. Private data retention remains awaiting the explicit human
decision required by the B1M authorization.

# Sprint 3C-B gate result

Infrastructure, privacy, accounting, artifact lifecycle, public equivalence,
X2B validation reproduction, and mandatory runtime gates passed. The proposed
Role-B policy failed the frozen overall and per-source concern-FPR gates.

Final classification: `ROLE_B_SHADOW_POLICY_FAIL`.

`LEVEL_2_READY` and `LEVEL_2_ENGINEERING_READY` are not claimed. Independent or
prospective confirmation, controlled-use rights, a separately approved policy,
and human approval remain necessary before any controlled beta.

# Sprint 4A gate result

Automated gate: **Passed; focused human review remains pending**. The screenshot
path passed governed OCR packaging, worker isolation, malformed-output and
timeout cleanup, backend/PostgreSQL/Mailpit, migrations and drift, ML, Flutter,
real Chrome E2E, Web/APK builds, APK v2 signing, dependency/advisory, privacy,
secret, artifact, repository, contract, and reproducibility checks. Exact
branch coverage is 95.09% for backend and 95.34% for ML.

The feature remains compile-time and backend disabled by default. Public
distribution remains blocked on the OCR notices/license human review, and all
focused screenshot accessibility/manual-acceptance rows remain Pending. Sprint
4B camera work remains separately gated and was not started.

# Sprint 5A-HR1 gate status

Human checklist items 1, 2, 8, and 9 are preserved as passed. Items 3–6 failed
and item 7 partially failed. The narrowly scoped Investigator, unsupported-
language screenshot, and delivery-action detector corrections passed the
complete automated gate on 2026-08-22 and now require explicit human re-review.
Automation cannot pass items 3–7. Sprint 5B remains blocked.

# V2 Sprint 0 Report

## Outcome

Sprint 0 is complete as a documentation-only foundation on branch
`codex/v2-development`. The branch was created directly from immutable V1
release commit `cf2c5ea716eac4341a9c382b0a95c600369c5d3c`.

No product feature, runtime behavior, version, dependency, dataset, provider,
migration, OpenAPI contract, canonical fixture, model, visual asset, font, or
service configuration was added or changed. Sprint 1 has not started.

## Frozen V1 verification

Before branch creation, the repository was on the exact clean V1 release and
all services were stopped. The following authorities were recorded:

- commit: `cf2c5ea716eac4341a9c382b0a95c600369c5d3c`;
- tree: `a397137156d8ec75dd5300a38abcc1d86cbe1ca3`;
- annotated `v1.0.0` tag object:
  `ac3b4a69d4961a1ce453d8745c24280f6a65972f`;
- OpenAPI V1 blob: `18651810192413418d2ff2ae5c82e5aa3be97aac`;
- canonical fixture tree: `a8e2d3bbd77102ece768534bb2b433da225b3ece`;
- V1 migration head: `410d5679314f`;
- V1 migration blob: `d1efd00f3aba6253bf29f589a651546e04ce7d82`.

The branch merge base with `v1.0.0` is the exact release commit. Post-branch
checks reconfirmed every identity. The V1 checklist contained zero unchecked
rows.

## Planning deliverables

- `V2_SCOPE.md`: product/release scope, neutral naming boundary, success
  measures, preserved V1 behavior, exclusions, and version rules.
- `V2_ARCHITECTURE.md`: planned system diagram, repository extensions, complete
  V1 reuse/extend/replace map, design-system tokens, and invariants.
- `V2_COMPATIBILITY.md`: API matrix, semantic V1 diff design, typed-client
  strategy, additive migration policy, upgrade matrix, and provisional schema
  groups.
- `V2_PRIVACY_SECURITY.md`: signed-out persistence, complete Home-state/failure
  matrix, flag classification/combinations, new threat boundaries, and external
  checkpoints.
- `V2_ROADMAP.md`: dependency graph and exact gates for Sprints 0–2, 3A–3C,
  4A–4B, 5, 6A–6C, 7, and 8A–8C.
- `V2_ENGINEERING_GATES.md`: approved/fresh V1 baseline, permanent regression
  matrix, standard gate, V2 risk register, and technical debt.
- Standing architecture, API, security, privacy, testing, setup, assumptions,
  decisions, and limitations documents now link to and constrain the V2 plan.

## Fresh regression and static results

The final V1 release evidence remains applicable because the Sprint 0 runtime
diff from `v1.0.0` is empty. Sprint 0 also reran the core baseline:

| Check | Result |
| --- | --- |
| Disposable PostgreSQL backend gate | 473 collected; 472 passed; one expected optional Mailpit skip; 95.28% branch coverage; disposable database migrated and dropped |
| Explicit Mailpit | 1 passed |
| ML | 66 passed; 95.78% coverage |
| Flutter format | 54 Dart files checked; zero changes |
| Flutter analysis | No issues |
| Flutter tests | 68 passed; local-validation p95 57.733 ms under the 100 ms budget |
| Backend/scripts Ruff | 120 files format-clean; lint clean |
| ML Ruff | 23 files format-clean; lint clean |
| Strict mypy | Backend/scripts: 117 source files; ML including tests: 22 source files; no issues |
| Bandit | Backend source and scripts: zero findings |
| Python environment | `pip check`: no broken requirements |
| Release versions | Python/API `1.0.0`; Flutter `1.0.0+1`, intentionally unchanged in Sprint 0 |
| Repository audit | All checks passed; no recognized history secrets, sensitive tracked environment files, or executable model artifacts/loaders |
| Documentation | All required Sprint 0 topic headings present; `git diff --check` clean; no non-documentation diff |

The complete immutable V1 gate also covers the unchanged ChromeDriver E2E,
Web release build, Android debug APK/v2 signature, OpenAPI/fixture regeneration,
dependency vulnerability audits, migration drift, production fail-closed
checks, clean-copy verification, and final human acceptance. Those expensive
artifact checks were not repeated for a docs-only diff; their exact authority
and results are preserved in `SPRINT_7_REPORT.md` and summarized in
`V2_ENGINEERING_GATES.md`.

One initial parallel test wrapper reached its ten-minute orchestration timeout
because the sandbox could not update the Flutter SDK's external lock file and
buffered the completed child outputs. No product failure was inferred. Backend,
ML, and Flutter were then rerun individually; Flutter received explicit access
only to its installed SDK lock boundary, and all results above passed.

The backend and explicit Mailpit runs emitted the already documented upstream
Starlette TestClient deprecation warning. Flutter reported eight newer
constraint-incompatible transitive packages. Locks were not changed.

## Commands executed

Commands were run from the repository root unless a directory is stated:

- `git rev-parse`, `git status`, `git show`, `git merge-base`,
  `git for-each-ref`, and `git cat-file` release/branch checks;
- `git switch -c codex/v2-development <exact V1 commit>`;
- repository file/module/route/migration/test/flag documentation inspection
  using `rg`, `Get-Content`, and `Get-ChildItem`;
- `python scripts/verify_release_versions.py`;
- `python scripts/audit_repository.py`;
- `powershell -ExecutionPolicy Bypass -File scripts/local_services.ps1 start`,
  `status`, and `stop`;
- `python scripts/run_postgres_tests.py tests`;
- explicit `RUN_LOCAL_SERVICE_TESTS=1` Mailpit pytest;
- `python -m pytest ml`;
- `dart format --output=none --set-exit-if-changed lib test integration_test`;
- `flutter analyze` and `flutter test`;
- Ruff format/check for backend/scripts and ML;
- strict mypy for backend/scripts and ML;
- Bandit for backend source and scripts;
- `python -m pip check`;
- documentation coverage, prohibited-diff, frozen-identity, process, port,
  container, and `git diff --check` audits.

No command downloaded a dataset, configured a provider, or contacted a
suspicious destination.

## Placeholders and unfinished work

Everything described as V2 behavior is planned and unimplemented. In
particular:

- the permanent product name is unresolved;
- temporary V2 visible identity and V2 version metadata are not yet applied;
- every planned V2 flag/module/route/migration is absent;
- empirical model/data, screenshot/OCR, live camera, Investigator provider,
  visual assets/animations, personalization, analytics, production mail,
  deployment, monitoring, backup, and production signing remain unavailable;
- the deterministic development predictor and all documented V1 limitations
  remain active.

The product-naming decision is the first Sprint 1 checkpoint. Every external
service, dataset, asset, and dependency remains subject to its named approval
gate.

## Manual verification

No screen changed, so Sprint 0 requires no new UI acceptance. A reviewer can
verify the foundation with read-only commands:

1. Confirm `git merge-base codex/v2-development v1.0.0` equals the V1 release
   commit.
2. Confirm `git rev-parse v1.0.0^{tag}` and `v1.0.0^{commit}` equal the recorded
   tag and commit identities.
3. Confirm the branch diff outside `docs/` is empty.
4. Review the six `V2_*.md` planning documents and this report.
5. Confirm Screenshot is still disabled, no V2 route/migration/dependency
   exists, all project service ports have no listener, and the tree is clean.

## Stop condition

Sprint 0 stops after its documentation commit and clean-state verification.
Sprint 1 requires explicit approval.

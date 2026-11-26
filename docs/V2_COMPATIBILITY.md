# V2 Compatibility and Migration Plan

## Frozen V1 authorities

| Authority | Frozen V1 identity |
| --- | --- |
| Release commit | `cf2c5ea716eac4341a9c382b0a95c600369c5d3c` |
| Release tree | `a397137156d8ec75dd5300a38abcc1d86cbe1ca3` |
| Annotated tag object | `ac3b4a69d4961a1ce453d8745c24280f6a65972f` |
| OpenAPI V1 blob | `18651810192413418d2ff2ae5c82e5aa3be97aac` |
| Canonical fixture tree | `a8e2d3bbd77102ece768534bb2b433da225b3ece` |
| Alembic V1 head | `410d5679314f` |
| V1 migration blob | `d1efd00f3aba6253bf29f589a651546e04ce7d82` |

These identities are regression authorities. V2 development never alters the
tag or commit. A V2 branch may add new contracts and migrations while retaining
the committed V1 snapshots for comparison.

## API compatibility policy

- Existing `/api/v1` route shapes, typed errors, ownership behavior, cache
  rules, and canonical fixtures remain supported.
- `/api/v2` is used only for a genuinely breaking or substantively new
  contract. Existing analyzers are not duplicated merely to change a prefix.
- V2 composition may call V1 domain services and return references to their
  immutable result/evidence objects.
- Additive implementation changes may fix security or reliability defects on
  the V2 branch, but any externally visible V1 contract change requires a
  documented compatibility decision and regression evidence.
- Saved results are never silently recalculated or relabeled.

## API compatibility matrix

| Contract area | V1 disposition | Planned V2 behavior | Compatibility gate |
| --- | --- | --- | --- |
| Health | Preserve `/api/v1/health` | Reuse; add capability information only through a new typed contract if needed | Existing status/schema tests pass |
| URL analysis | Preserve `/api/v1/analyses/url` | Reuse until a substantively new aggregate/result contract is needed | V1 fixtures and feature-vector parity remain exact |
| QR analysis | Preserve `/api/v1/analyses/qr` | Reuse decoder/result; live capture is a client input path, not a duplicate analyzer | Existing upload, decode, invalid-image, and URL-reuse tests pass |
| Email/SMS analysis | Preserve `/api/v1/analyses/message` | Reuse; empirical message output may be composed by a V2 endpoint if shape changes | Existing evidence/policy fixtures and regression corpus pass |
| Investigator | Preserve V1 grounded endpoints | New guided/free-text interaction requires V2 request/response schemas | Risk/confidence/evidence/version immutability and fallback tests pass |
| Knowledge Check / Today | Preserve V1 routes and schemas | Reuse where sufficient; new practice types use V2 contracts | Correct-answer authority remains server/catalog controlled |
| Learn | Preserve public V1 topic routes and caching | V2 learning paths may reference V1 topics or use new V2 content schemas | Public routes never receive private session credentials |
| Anonymous/auth | Preserve all Web/native V1 endpoints | Reuse security and ownership behavior | Web HttpOnly/CSRF and native bearer separation pass unchanged |
| History/save/transfer | Preserve V1 endpoints and ownership semantics | Reuse for V1 results; new result kinds require additive adapters or V2 schemas | Cross-user and concurrency regressions pass |
| Progress | Preserve `/api/v1/progress` | New Skill Map/preferences/recommendations use V2 contracts | V1 attempts/topics remain readable and owned |
| Screenshot | None | New `/api/v2` contract after Sprint 4A approval | Disabled state fails closed; no V1 enum is silently widened |
| Feedback/consent | None | New `/api/v2` structured contracts after Sprint 3C approval | Raw submission absent by default; consent version and ownership tested |
| Capabilities | None | A typed V2 capability response may coordinate backend capability and Flutter presentation | Client flag alone never authorizes a backend feature |

## Semantic contract-diff gate

Sprint 0 specifies, but does not implement, a future contract-diff check. The
check will compare generated current `/api/v1` OpenAPI with the immutable V1
snapshot and fail for:

- removed paths, operations, parameters, request properties, response fields,
  response codes, or referenced schemas;
- a previously optional field becoming required for requests, or a previously
  required response field becoming optional/absent;
- narrowed enum values or incompatible enum meaning;
- incompatible type, format, bounds, pattern, discriminator, or nullable
  changes;
- changed security requirements, credential transport, cache/ownership
  contract, or error-envelope behavior without an explicit reviewed exception;
- unexpected byte drift in the committed V1 OpenAPI or canonical fixtures.

Compatible additions still require explicit review because strict typed V1
clients can reject unknown enum values. The gate therefore distinguishes
provably compatible metadata changes from changes that require `/api/v2`.

## Typed-client strategy

- Keep V1 DTOs and gateways available and tested.
- Generate or maintain separate V2 DTOs for new schemas.
- Adapt immutable V1 analysis results into V2 presentation-domain models at a
  named composition boundary.
- Do not make Flutter infer server capability from an enabled button. Use an
  approved capability response plus presentation flags.
- Continue to prevent browser Dart from receiving Web session credentials.

## Database migration policy

- Migration `410d5679314f` is never edited, squashed, or regenerated.
- Every V2 schema change is an additive Alembic revision descending from the
  current V2 head.
- V1 rows and their original analysis/model/feature/policy/schema timestamps
  and identifiers remain unchanged.
- New private data must have an owner, minimization rule, retention rule,
  deletion path, and authorization tests before its migration is accepted.
- Sprint 0 creates no migration.

## Migration compatibility matrix

| Scenario | Required behavior | Verification |
| --- | --- | --- |
| Fresh V2 database | Apply V1 `410d5679314f` followed by every approved V2 revision in order; produce the same final schema as an upgraded database | Empty disposable PostgreSQL migration, `alembic current`, head comparison, and `alembic check` |
| Exact empty V1 database | Upgrade from revision `410d5679314f` without resetting or rewriting V1 tables | Start at exact V1 revision, upgrade to head, assert constraints/indexes/defaults |
| Representative V1 data | Preserve users, sessions, anonymous/saved analyses, attempts, progress, tokens, transfers, rate windows, audits, ownership, and historical versions | Synthetic V1 fixture snapshot; before/after row counts and semantic assertions; open saved histories through V1 contracts |
| Backfill | Bounded and deterministic; retry-safe or guarded; no fabricated progress/recommendation/consent | Run upgrade twice where safe, test interruption/retry design, record affected-row counts without raw content |
| Ownership | New rows must reference an authenticated user/session or approved public/catalog authority; no orphan or cross-user access | Constraint tests plus two-user API/repository regressions |
| Retention | New temporary/feedback/operational rows receive explicit expiry or documented durable purpose | Retention cleanup tests at boundary times and after account deletion |
| Account deletion | Delete or appropriately anonymize all new user-owned records without exposing another user or damaging public catalog data | PostgreSQL integration tests with concurrent sessions and related rows |
| Historical metadata | Never recalculate or replace original risk, confidence, evidence, model, feature, policy, schema, or timestamps | Snapshot before upgrade and exact field comparison after upgrade |
| Rollback | Downgrade is supported only when it can avoid losing accepted user data; irreversible steps must be marked and require backup/forward-recovery procedure | Migration review documents downgrade or explicit forward-only boundary; disposable downgrade test when implemented |
| Partial failure | Transactional DDL/data operations roll back together where PostgreSQL permits; long backfills use resumable stages | Forced-failure integration test and post-failure schema/data inspection |

## Provisional migration groups

These are candidates, not approved schema changes:

1. Sprint 1 may add account-owned onboarding/preferences only if cross-device
   persistence is required. Signed-out presentation preferences stay local.
2. Sprint 3C may add structured feedback categories and consent metadata. Raw
   submissions are absent unless a later research-donation design is approved.
3. Sprint 4A may add a new minimized screenshot result kind. It must not add a
   raw-image column.
4. Sprint 7 may add progress preferences, practice attempts, recommendation
   reasons, and learning achievements.
5. Sprint 8A may add approved operational consent or privacy-safe analytics
   records if those data are stored locally.

Each group receives its own design, privacy review, migration, tests,
documentation, reviewable commit, and approval stop.

## Sprint 2 compatibility result

- V1 OpenAPI remained byte-stable at SHA-256
  `452A5664734DB04D0EC559CE94E7D0703A2528746118E988C898567AF5B8D1A3`.
- All V1 fixtures regenerate with zero diff; `/api/v1` request/response models
  and detector semantics are unchanged.
- New contracts live only in `shared/openapi/v2.json` and
  `shared/fixtures/result_experience_url_v2.json`.
- Alembic remains at `410d5679314f`; no migration or stored-row recalculation
  occurred.
- The shared Web-cookie path correction is a security/reliability fix: the
  cookie attributes and V1 account contract remain unchanged while the same
  session can authorize additive `/api/v2` resources.
- Saved historical risk, confidence, evidence, action, model, feature, policy,
  schema, and timestamps remain untouched.

## Sprint 6A compatibility result

- `/api/v1`, all V1 request/response models, the fixed V1 Learn enum, and six
  public V1 topics are unchanged.
- The V1 OpenAPI file remains byte-identical at SHA-256
  `452a5664734db04d0ec559ce94e7d0703a2528746118e988c898567af5b8d1a3`.
- New Learning Studio routes and schemas exist only under `/api/v2/learning`.
- Existing V1 Knowledge Check/topic progress is not rewritten. A read-only
  adapter maps its fixed concept identifiers into V2 progress summaries.
- Migration `9d2e8f4c7a10` is additive and changes no analysis, detector, account,
  session, or historical result column.
- The Flutter `ENABLE_V2_LEARNING_STUDIO` flag defaults false. Disabled builds
  continue to render the original V1 Learn page at `/learn`.

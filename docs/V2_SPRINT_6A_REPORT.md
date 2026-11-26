# Sprint 6A — Learning Studio Foundation

Automated status: **PASS**

Human status: **BASELINE FAILED — HR1 HUMAN ACCEPTANCE PASS**

Date: 2026-09-14

The initial Learning Studio experience failed human acceptance for engagement,
interactivity, clarity, and visual experience. The preserved foundation and the
three-anchor corrective checkpoint are documented in
[`V2_SPRINT_6A_HR1_REPORT.md`](V2_SPRINT_6A_HR1_REPORT.md). This original report
remains historical evidence; it does not establish current human acceptance.
The later HR1 interactive redesign received explicit human approval on
2026-09-19 and formally closed Sprint 6A. The original build remains classified
as `AUTOMATED PASS / HUMAN FAIL`; that failure has not been rewritten.

## 1. Final 6A architecture

Flutter Learning Studio uses typed models, a session controller, and a V2 API
gateway. The gateway accepts a strictly validated remote catalog and falls back
to the checked-in bundled snapshot. FastAPI exposes a validated catalog service
and an owned progress service backed by PostgreSQL. The canonical source is
`shared/content/learning/v2/catalog.json`; a synchronization script generates
both runtime snapshots and verifies digest parity.

## 2. Final catalog schema/version

- Schema: `2.0.0`
- Catalog: `learning-studio-catalog-2.0.0`
- Digest: `8881bdaaa423bc6113c5c9cdbe03249ec4a8739d886a1a66776e2683a00e9add`
- Validation: strict fields, stable IDs and versions, reviewed accessibility
  and authorship metadata, closed component union, valid answer authorities,
  valid acyclic prerequisites, and no broken/orphaned content.

## 3. Concept registry

The registry contains 24 stable concepts: phishing foundations, social
engineering, risk and confidence, safe verification, account security, MFA,
personal-information safety, suspicious URL analysis, domain impersonation,
urgency and pressure, credential safety, payment scams, delivery scams, QR
security, message impersonation, screenshot scams, domain structure, URL
encoding, IDN/homoglyphs, redirect awareness, supply-chain security, malware
and phishing, network security, and incident response. Six V1 topic values map
through an adapter; the V1 enum itself is unchanged.

## 4. Completed lesson count

**24 polished lessons**: 7 Foundations, 9 Detection Skills, and 8 Advanced.

## 5. Deferred lesson count

**0.** No lesson shell or placeholder was shipped.

## 6. Curriculum coverage

All required Foundations, Detection Skills, and Advanced subjects are present.
Every lesson includes concise explanatory content, at least one meaningful
interaction, at least one quick check, and a summary or remember takeaway.

## 7. Anchor lesson results

`Social engineering basics`, `Suspicious URLs`, and `Supply-chain risk` prove
the shared renderer and richer component set. Automated tests validate their
diagrams, interactions, answer authority, accessibility alternatives,
technical deep dives, skill practice, and summaries. Human review is pending.

## 8. Interactive component implementation

All 14 approved kinds are typed and rendered: `TEXT_BLOCK`, `KEY_IDEA`,
`REMEMBER_CARD`, `DIAGRAM`, `INTERACTIVE_EXAMPLE`, `RED_FLAG_REVEAL`,
`MULTIPLE_CHOICE`, `SCENARIO_DECISION`, `FLASHCARD_SET`,
`TECHNICAL_DEEP_DIVE`, `TRY_THIS_SKILL`, `HISTORICAL_CONNECTION`, `SUMMARY`,
and `KNOWLEDGE_CHECK`. Flutter-native diagrams include text alternatives and a
reduced-motion equivalent. No authored code, arbitrary links, video, 3D, or
heavy animation framework is accepted by the schema.

## 9. Catalog digest parity

**PASS.** Shared source, backend snapshot, and Flutter bundled snapshot match
the digest above. `scripts/sync_learning_catalog.py --check` rejects drift.

## 10. Offline fallback

**PASS.** The client tries the validated backend catalog, then loads the bundled
snapshot and displays `Offline lessons`. Lesson use remains available; account
progress synchronization is accurately unavailable while offline.

## 11. API result

**PASS.** Additive routes provide public cacheable catalog/content responses
and private owned progress responses:

- `GET /api/v2/learning/catalog`
- `GET /api/v2/learning/content/{content_id}`
- `GET /api/v2/learning/progress`
- `POST /api/v2/learning/progress/events`

Private responses use `private, no-store`; Web mutations retain cookie/CSRF
controls and native access retains bearer ownership. The feature is disabled by
default behind `ENABLE_V2_LEARNING_STUDIO`.

## 12. Progress/database result

**PASS.** Additive `learning_activity_progress` and
`learning_concept_evidence` tables store minimized, versioned, user-owned
activity and answer evidence. Opening a lesson does not create mastery. Scores
and the maximum 20 XP are server-derived from catalog answer authority.
Cross-account isolation, idempotent updates, deletion cascade, and migration
upgrade/downgrade/re-upgrade/drift passed. Anonymous progress is memory-only and
is not silently transferred on registration.

## 13. V1 compatibility

**PASS.** `/api/v1`, its OpenAPI, result/feature/policy schema versions, V1
fixtures, six-topic enum, existing progress, analyzer behavior, and deterministic
Investigator remain unchanged. The real browser regression passed the existing
analysis and account flow.

## 14. Accessibility automation

**PASS.** Tests cover semantic labels, diagram text alternatives, keyboard
activation, visible controls, 48-pixel targets where appropriate, non-color
feedback, and reduced motion. Human screen-reader, 320px, and 200% zoom review
remain pending.

## 15. Performance/assets

- New non-font Learning Studio assets: **136,423 bytes** (one generated JSON
  snapshot), below the approximately 2 MB budget.
- Web release output: 43,154,011 bytes across 39 files.
- Android debug APK: 178,851,711 bytes.
- Web cold first-frame proxy: min 1507.416 ms, median 1847.054 ms, p95/max
  **1906.538 ms**, within the 3000 ms budget (one warmup, five measured fresh
  headless Chrome sessions).
- Local validation benchmark: p95 **22.864 ms**.

The Web build retained one pre-existing Cupertino-font bundling warning; the
Android build retained one SDK XML-version warning. Neither blocked the builds.

## 16. Backend tests/coverage

**PASS:** 1048 passed, 3 approved skips, 1 deprecation warning, exact branch
coverage **95.71%**. The Mailpit integration passed separately (1 passed).
Focused Learning Studio and migration tests passed. A flaky test-only secret
redaction matcher was corrected to recognize valid URL-safe tokens beginning or
ending with `-`, with two asserted regression cases; production behavior did
not change.

## 17. Flutter tests/builds

**PASS:** 149 tests; 94 Dart files format-clean; analyzer reported no issues;
Web release built; Android debug APK built; APK v2 signature verification
passed with the Android Debug signer. The real Flutter Web-to-FastAPI browser
regression E2E passed after installing official ChromeDriver 153.0.8010.36 to
match the auto-updated Chrome 153.0.8010.36. It covered the existing analyzers,
V1 education, authentication, transfer, save/history, and logout flow; the new
Learning Studio browser experience intentionally remains in the human gate.
No application assertion failed.

## 18. Audits

**PASS:** strict mypy (121 source files), Ruff, Bandit, `pip check`, backend and
ML lockfile vulnerability audits, Dart OSV audit (77 hosted packages),
repository/history privacy-secret-artifact scan, OpenAPI reproduction, fixture
reproduction, catalog reproduction, and version alignment. No secret was
printed or committed. No external destination, LLM, or other provider was
contacted by Learning Studio.

## 19. Files changed

- Backend: typed Learning Studio schemas/catalog/service/routes, feature flag,
  app integration, persistence models/repository, migration, and tests.
- Flutter: typed domain/gateway/controller, reusable renderer, Learning Studio
  screens/routes/shell integration, bundled snapshot, and tests.
- Shared/scripts: canonical catalog/digest, snapshot synchronizer, migration
  verifier, and V2 OpenAPI update.
- Documentation: architecture, contracts, security/privacy, compatibility,
  setup/testing, governance, assumptions/decisions, this report, and the human
  checklist.

## 20. Commits

Three focused commits are planned and recorded at closure: backend/shared
foundation, Flutter experience, and documentation/acceptance evidence. Their
exact IDs appear in the final handoff message and repository log.

## 21. Human-review build/location

- Web artifact: `frontend/build/web`
- Android artifact: `frontend/build/app/outputs/flutter-apk/app-debug.apk`
- Review checklist: `docs/V2_SPRINT_6A_HUMAN_REVIEW.md`
- Local review route after launching the documented same-host stack:
  `http://127.0.0.1:7357/#/learn`

## 22. 6B readiness

**READY AFTER 6A HUMAN APPROVAL.** Typed previews and reusable learning
components exist, but no game session, scoring engine, or fake gameplay was
implemented.

## 23. 6C readiness

**READY AFTER 6A HUMAN APPROVAL.** Typed incident previews and historical
connections exist, but no history simulation, decision engine, or animated
scene was implemented.

## 24. Schedule status against October 18 target

**ON TRACK.** All 24 target lessons were completed without consuming the 6B/6C
implementation scope. Sprint 6A now pauses for human review.

## 25. Sprint 5/Terra frozen status

Preserved: **TERRA_NOT_QUALIFIED_FOR_CURRENT_V2**. External provider integration
remains disabled; the approved deterministic Investigator 2.0 is unchanged.

## 26. Sprint 4B hold status

Preserved: **TECHNICALLY_QUALIFIED / PHYSICAL_DEVICE_GATE_PENDING**. Live QR did
not block or enter Sprint 6A.

## 27. Process/service shutdown

The disposable browser-test backend, Flutter process, ChromeDriver, and test
database stopped after the successful run. PostgreSQL and Mailpit were stopped
through the documented Compose helper at closure; Docker Desktop was closed
gracefully after verification.

## 28. Tracked Git state

All tracked Sprint 6A work is committed. The final handoff reports HEAD and a
path-scoped status check.

## 29. Unrelated preserved worktree status

Pre-existing user work was not overwritten or staged: edits to
`docs/KNOWN_LIMITATIONS.md` and `docs/MANUAL_ACCEPTANCE.md`; six user-removed
manual-review PNGs; and untracked `.tmp/`, `summer-programs-2027/`, and
`webgps-extension/` content. These remain outside Sprint 6A commits.

## Acceptance commands

The closure used the repository's documented Python environment, Flutter
3.44.8/Dart 3.12.2, PostgreSQL and Mailpit Compose services, and official
ChromeDriver 153.0.8010.36. Commands covered catalog synchronization; full
database-backed backend tests and coverage; Mailpit integration; Alembic
upgrade/downgrade/re-upgrade/drift; Ruff, mypy, and Bandit; Flutter test,
format, analyze, Web build, Android build, and APK verification; real browser
E2E; startup benchmark; OpenAPI/fixture exporters; version alignment; dependency
audits; and repository/privacy/secret/artifact scans.

Sprint 6A is closed. Sprint 6B is authorized. Sprint 6C and 6D have not begun.

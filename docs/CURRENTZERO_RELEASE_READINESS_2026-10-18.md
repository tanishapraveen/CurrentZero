# CurrentZero release-readiness assessment

Date: October 18, 2026

This is the original pre-fix assessment. Follow-up corrections and fresh results
are recorded in `CURRENTZERO_RELEASE_BLOCKER_CLOSURE_2026-10-18.md`; failures below
are retained as historical evidence, not silently rewritten as passes.

**Decision: NOT RELEASE-READY.** The broad automated gate and representative browser flows were exercised, but several gates failed and some end-to-end checks remain incomplete. This is not a new human-accessibility approval or a claim that every lesson and story branch was manually inspected.

## Scope and repository

- Tested HEAD: `7e579101c33cb5b9a312827536c2e4c70b91b7e9`, branch `codex/v2-development`.
- No application source, detector behavior, dependencies, release versions, prompts, security settings, or tags were changed.
- V1 remains immutable: tag object `ac3b4a69d4961a1ce453d8745c24280f6a65972f`, target `cf2c5ea716eac4341a9c382b0a95c600369c5d3c`.
- Existing modified `KNOWN_LIMITATIONS.md` and `MANUAL_ACCEPTANCE.md`, six deleted screenshot fixtures, and unrelated untracked projects were preserved.
- This report is the only new non-ignored repository file. Diagnostic helpers, outputs, downloaded matching ChromeDriver, and logs are under ignored `tmp/`; application builds are ignored.
- No external AI calls, suspicious-destination visits, private-dataset recovery, model materialization, or scientific evaluation were performed. Research tests used their fixtures; frozen-environment and missing-input guards were not bypassed.

## What needs attention first

| Priority | Finding | Evidence and smallest next step |
| --- | --- | --- |
| Before judge handoff | Main History page cannot reopen a saved analysis | Registration, login, explicit Save, and the history listing worked. Clicking the saved row did nothing. `HistoryPage` renders `_HistoryItem` without an opening action in `frontend/lib/features/accounts/presentation/private_summary_pages.dart`. Connect the row to an owned-analysis detail view and add a real browser regression. Display human-readable labels instead of `high_risk`. |
| Before release sign-off | Two backend frozen-regression failures | Deterministic response digest changed; repaired qualification's maximum prompt length is 3098, expected 3093. Review why the approved product changes affect historical fixtures. Do not simply replace expected values or rerun provider evaluations. |
| Before release sign-off | Fixture exporter fails | `KnowledgeCheckAnswerError: selected answer is not available`. Its catalog answer ID no longer matches the generated question. Repair export selection without changing question semantics; prove all fixtures regenerate reproducibly. |
| Before public hosting | Dependency advisories | Audit found 15 advisory rows across two packages, representing 9 distinct IDs. Separate build-tool exposure from runtime exposure, upgrade only supported affected dependencies, and rerun regression/security checks. |
| Before release sign-off | Automated browser E2E did not finish | First attempt hit ChromeDriver 150 versus installed Chrome 155. Matching official driver fixed that mismatch; the second run timed out after slow compilation. No completed automated E2E pass may be claimed. Update/pin the harness and establish a bounded, reproducible run. |
| Needs diagnosis | Intermittent result explanation failure | One anonymous email result on the normal app displayed explanation/Today You Learned retry errors. The same synthetic email passed in the isolated environment. Root cause was not proven; do not call it a confirmed detector defect or dismiss it as load without evidence. |
| Accessibility review | Game message missing from the observed accessibility tree | In Phish or Legit's Club room change scenario, the visible message was absent from the browser accessibility snapshot while the title and answer controls were present. Treat as a screen-reader concern requiring focused DOM/screen-reader verification, not a completed accessibility verdict. |
| Verification gap | Screenshot live processing, mobile, and remaining account cases | Upload automation stalled despite bounded timeouts; screenshot submission/OCR was not completed in the browser. Full mobile viewport/real-device, logout, password recovery, verification, deletion, and clean-checkout checks were not completed this turn. Backend test coverage does not replace these browser/device checks. |

## Automated results

| Check | Result |
| --- | --- |
| Full Flutter tests | **557 passed**; 1 min 59 sec |
| Dart formatting | **166 files, 0 changes** |
| Flutter analysis | **No issues found** |
| Flutter Web release build | **Passed**, 160.4 sec; local resources, accounts, Learning Studio, Investigator V2, screenshot feature compiled in |
| Android debug APK | **Passed**, 491.7 sec; 226,740,593 bytes; debug-signed, not a store release |
| APK signature | **Verified with APK Signature Scheme v2**, one signer |
| Backend complete suite with PostgreSQL/Mailpit enabled | **1231 passed, 2 failed, 2 skipped**, 589.19 sec |
| Backend coverage | Configured branch-aware combined coverage **95.55164229385193%**. Lines **96.86226182576547%**. Branches alone **90.04777070063695%** (2262/2512). The combined figure must not be represented as 95% branch-only coverage. |
| ML complete suite | **313 passed, 6 failed**, 179.25 sec; research/environment/harness issues detailed below |
| ML coverage | Corrected test invocation produced **line-only 96.5506072874494%** (5962/6175). Branch coverage was not collected in that run; its branch gate is **unverified**, not passed. |
| Backend mypy | Passed, 126 source files |
| ML mypy | Passed, 35 source files |
| Bandit backend/ML | Passed, no reported findings; tool warnings retained in logs |
| Ruff formatting | Passed |
| Ruff lint | Failed: normal recursive check found **8** import/noqa findings. An additional blanket backend-config check found **162** findings because configuration/source classification differed. These are separate runs, not additive totals. |
| Dependency consistency | `pip check` passed |
| Dart dependency advisory scan | **84 hosted packages, 0 advisories** |
| Python dependency advisory scan | **Failed**: pip 25.0.1 and urllib3 2.7.0 affected |
| Alembic migrations/schema drift | Passed upgrade/downgrade/re-upgrade, no drift; disposable database cleaned |
| Learning catalogs | Backend/frontend digest parity passed |
| Learning content audit | **24 lessons, 4 games, 0 findings/0 blockers** from the existing automated content audit; not a substitute for learner review |
| Bundled History Lab media check | Passed; two video variants, 251 sec. Existing ElevenLabs Free-plan attribution retained; commercial clearance remains false. |
| OpenAPI reproducibility | V1 and V2 byte-identical to committed snapshots |
| Fixture reproducibility | Failed during Knowledge Check answer export. The two fixtures emitted before failure matched. No tracked fixtures were overwritten. |
| Repository/privacy/secret/artifact audit | Passed existing scanner: 908 tracked files, 297 commits, zero recognized secret matches, no tracked sensitive environment files or executable model artifacts; ignored-path and Gradle-integrity checks passed |
| Version consistency | Passed for development versions: Python `2.0.0.dev0`, API `2.0.0-dev.0`, Flutter `2.0.0-dev.0+2`. Not a final-release version approval. |
| Automated browser E2E | Not passed: driver mismatch, then timeout. Both harnesses cleaned their disposable services/databases. |

### Failed backend tests

1. `test_grounded_ai_offline_boundary.py::test_existing_deterministic_response_is_byte_reproducible`
   - Expected digest `4a207a7ee00baf3974f71e9ad3c451d426704ee87f20bc2b954cc1f280c846ab`.
   - Actual digest `199ed02700bb938b2ef97ba4f32d9df921b6b63ec8be8c115429cbe2a86c3906`.
   - These are synthetic-response integrity digests, not credential hashes.
2. `test_grounded_ai_repaired_qualification.py::test_provider_bound_prompt_envelopes_are_synthetic_and_bounded`
   - 173 cases materialized offline; largest serialized prompt 3098 characters instead of 3093.
   - No provider traffic occurred.

The two skips are opt-in private-B1 runtime tests; private artifact environment bindings were not supplied. Retention decisions were not reversed to enable them.

### ML failures and test-run limitations

- Four tests require the frozen Python 3.12.13 research build; the installed interpreter is 3.12.14. Their failure is not evidence that the product's deterministic classification changed.
- `test_frozen_x2a_inputs_match_protocol` rejects unavailable frozen private inputs, consistent with the retention boundary. Do not recover deleted data to turn this test green.
- `test_pipeline_requires_new_output_inside_repository` assumes pytest's temporary directory is outside the repository. The sandbox workaround placed it inside the repository, so this failure is a **test-harness artifact**.
- Initial backend and ML runs encountered sandbox denial of pytest's default temporary directory: backend 1121 passed/2 failed/110 errors/2 skipped; ML 175 passed/3 failed/141 errors. They are not valid product pass/fail totals. The subsequent runs used fresh ignored repository-local temporary directories.
- The corrected ML invocation selected pytest settings with `-c`, but did not explicitly select the coverage configuration; this yielded line-only coverage. A future approved rerun must explicitly use the intended coverage config and a suitable temporary directory. Do not lower thresholds or exclude legitimate code.

### Python advisory details

- pip 25.0.1: six unique IDs (`PYSEC-2026-1795`, `1796`, `196`, `2875`, `2876`, `3721`), appearing as 12 rows in the audit output. pip is packaging tooling, not automatically an exposed web endpoint.
- urllib3 2.7.0: three IDs (`PYSEC-2026-4175`, `4176`, `4177`); audit lists 2.8.0 as fixed.
- Reachability/severity and the exact deployment dependency set still require triage. No upgrades were made during this assessment.

## Actual browser verification

The normal app was inspected at `127.0.0.1:7357`. Separate synthetic account/mutation checks ran on `localhost:7458` with API `localhost:8123`, a fresh disposable PostgreSQL database, consistent hostnames, and process-memory secrets. The ordinary user's saved data was not used for test mutations.

Confirmed:

- Anonymous URL `https://example.com/help`: Low Risk/Low confidence; evidence and teaching loaded.
- URL `https://user@paypal-login.example.com/verify`: High Risk/Moderate; meaningful at-sign clue, question-specific Investigator answer, depth change, and a selectable/correct Knowledge Check.
- Email `Send your verification code now so we can stop a payment.`: High Risk/Moderate, code-request and urgency evidence. Isolated run loaded explanation and learning successfully.
- SMS `USPS Notice: Your package cannot be delivered due to an incomplete address. Update info here: bit.ly`: High Risk/Moderate, delivery evidence and relevant Delivery scams lesson recommendation.
- Reserved-domain QR fixture: decoded successfully, Low Risk/Low; the exercise uses `https://example.com/` without private details. Switching to HTTP visibly changes the preview to `http://example.com/`, explains the connection change, and leaves the original result unchanged.
- Disposable registration and login succeeded. Explicit Save succeeded. History listed the saved result, but opening it from the main History page failed as noted above.
- Knowledge Check answer saved; progress showed one correct attempt and remained after reload.
- A full five-part phishing-basics lesson completed, with three interactive clues, answer feedback, and “Lesson complete — 20 XP saved.” The answer radio itself worked; one click on its containing semantic button initially only focused the radio.
- Phish or Legit: visible timer, answer feedback, explanation, and exit worked for the first scenario.
- Spot the Red Flags: opened a complete library reminder, accepted “No warning signs,” and explained the correct selection.
- URL Detective: accepted the mismatched-domain choice and returned relevant feedback.
- What Would You Do: animation, skip-to-choices, two safe choices, changed scenes, and SUCCESS ending worked in the bank-call story.
- History Lab: bundled film loaded, playback advanced to 0:17, captions toggled on, and transcript/visual descriptions expanded. Entire 4:11 audio sync was not re-reviewed.

Boundaries:

- Not every game scenario/branch, lesson, invalid input, rate-limit edge, screen size, browser family, or real Android device was exercised manually.
- Screenshot file selection worked, but browser upload automation twice stalled (roughly 11 and 55 minutes despite timeout requests). The isolated session's one-hour guard shut it down during the second stall. No screenshot analysis result was obtained in this run. Do not attribute these automation delays to the app without evidence.
- Browser logout/recovery/verification/deletion and full keyboard/screen-reader acceptance remain outstanding here, despite account/security unit and integration coverage.
- No final clean-checkout verification was performed because the release gate is already red and the source tree contains pre-existing owner changes.
- No full performance/load benchmark or backup/restore exercise was rerun. The SMS request took about 6.3 seconds under concurrent test/build load; this is one observation, not a latency distribution.
- Passing static privacy scans does not prove all possible private submissions are leak-free. Only synthetic inputs were used for this assessment.

## Commands and evidence

Commands below use repository-relative paths for reproducibility. Python means `.venv/Scripts/python.exe`; Flutter means `C:/Users/Rinay/Tools/flutter/bin/flutter.bat`; Dart means its bundled Dart executable. No secret values belong in command lines or reports.

```text
git status --short
git rev-parse HEAD
git rev-parse v1.0.0
git rev-parse v1.0.0^{}

# RUN_LOCAL_SERVICE_TESTS=1; root working directory
python scripts/run_postgres_tests.py tests -q --cov-report=json:../tmp/currentzero-release-backend-coverage.json
python scripts/run_postgres_tests.py tests -q --basetemp=../tmp/release-backend-20261018-b --cov-report=json:../tmp/currentzero-release-backend-coverage-b.json

# First from ml/, then corrected temp location from repository root
python -m pytest -q --cov-report=json:../tmp/currentzero-release-ml-coverage.json
python -m pytest -c ml/pyproject.toml ml/tests -q --basetemp=tmp/release-ml-20261018-b --cov-report=json:tmp/currentzero-release-ml-coverage-b.json

ruff check backend ml scripts
ruff check --config backend/pyproject.toml backend ml scripts
ruff format --check backend ml scripts
# mypy and Bandit run against backend and ML with their project settings
python -m pip check
python -m pip_audit --local --skip-editable --progress-spinner off -f json -o tmp/currentzero-release-pip-audit.json
python scripts/audit_dart_osv.py --dart <bundled-dart-path>
python scripts/audit_repository.py
python scripts/verify_release_versions.py
python scripts/verify_learning_studio_migration.py
python scripts/sync_learning_catalog.py --check
python scripts/audit_learning_content.py --check
node tools/history_lab_motion/scripts/bundle-approved-film.mjs --check
python tmp/currentzero_contract_audit.py

# From frontend/
flutter test --no-pub --reporter expanded
dart format --output=none --set-exit-if-changed lib test integration_test test_driver
flutter analyze --no-pub
flutter build web --release --no-pub --no-web-resources-cdn --no-wasm-dry-run --output build/web-release-audit --dart-define=API_BASE_URL=http://localhost:8123 --dart-define=ENABLE_ACCOUNT_SYSTEM=true --dart-define=ENABLE_V2_LEARNING_STUDIO=true --dart-define=ENABLE_INVESTIGATOR_V2=true --dart-define=ENABLE_SCREENSHOT_ANALYSIS=true
flutter build apk --debug --no-pub --dart-define=ENABLE_ACCOUNT_SYSTEM=true --dart-define=ENABLE_V2_LEARNING_STUDIO=true --dart-define=ENABLE_INVESTIGATOR_V2=true
java -jar <Android-SDK>/build-tools/36.0.0/lib/apksigner.jar verify --verbose frontend/build/app/outputs/flutter-apk/app-debug.apk
```

Browser E2E invoked the existing `scripts/run_web_e2e.py` module with process-local host/port overrides (`localhost`, web 7457, API 8100) to avoid disrupting the normal app. No tracked runner was edited. The second attempt used official ChromeDriver 155.0.8059.84 matching the installed Chrome 155 build family. Compilation consumed 226.3 seconds of its 240-second budget; the critical-flow test did not finish.

Ignored evidence: `tmp/currentzero-release-*.log`, coverage JSONs, `tmp/currentzero-release-pip-audit.json`, and `tmp/currentzero-contract-audit/`. These are diagnostics, not release assets.

## Cleanup and final state

- All test suites and build commands finished. Both automated E2E harnesses cleaned their temporary services and databases.
- The isolated browser-test session exited normally through its time guard and confirmed its disposable database was removed. Its account, saved analysis, and learning records were disposable and removed with that database; they are not recoverable or mixed with the user's account.
- Test ports 7457/8100 and 7458/8123 are no longer listening. No ChromeDriver or Dart test process remained at the cleanup check.
- The Gradle daemon started for this build was identified by start time and stopped.
- The user's existing app remains on 7357 and API on 8000. PostgreSQL and Mailpit remain healthy and bound only to localhost. These were intentionally not stopped.
- No credentials were printed, copied into documentation, or embedded in builds. Test session secrets existed in process memory only.
- No release commit, tag, publication, or hosting account was created. Working tree is not clean because of pre-existing work and this new report.

## Judge access: proposed next phase, not deployed

1. Close the confirmed History defect and failed reproducibility/lint/security gates. Finish the missing browser/device checks, then verify the intended release from an isolated clean copy.
2. Prefer a stable HTTPS Web demo so judges can open a link without installing an APK. Keep essential detector/learning use available without registration; demonstrate saved progress with a disposable review account only if needed.
3. Approve a dedicated limited judge-demo configuration first. The existing production configuration rejects the deterministic predictor, screenshot analysis, and Investigator V2; the research-demonstration configuration is explicitly local-only. **Do not publish the current development server or weaken these gates as a shortcut.**
4. For that deployment, use one public origin for the site and API, isolated PostgreSQL, stable server-only session secrets, secure cookies/CSRF, explicit CORS, bounded uploads and request rates, health checks, a tested restart path, and short test-data retention. Do not expose Mailpit or database ports. Decide real email delivery versus a deliberately limited review-account flow before deployment.
5. Bundle the approved media, verify caption/playback loading on the hosted build, and preserve the existing non-commercial narration attribution. Confirm distribution suitability before publishing; this assessment did not grant new licensing rights.
6. Test the final URL from a different device/network and a fresh browser, with no developer tools, localhost dependency, or manual service restart. Keep it available for the judging period. Include a short walkthrough and a recorded backup.
7. A Web app is an eligible platform; an app-store listing is not necessary merely to use that platform. The 2026 CAC rules call for a public 1–3 minute demonstration video. Source: [official rules](https://www.congressionalappchallenge.us/wp-content/uploads/2026/05/2026-CAC-Rules.pdf) and [platform rules](https://www.congressionalappchallenge.us/students/rules/). Hosting provider, spending limit, domain, access policy, and publication remain owner decisions.

Recommended order: **focused fixes → rerun red/incomplete gates → freeze candidate → approve judge-demo hosting → test the hosted link → record and submit.** No further feature expansion is needed for this sequence.

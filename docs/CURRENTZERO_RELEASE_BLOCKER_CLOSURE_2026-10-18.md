# CurrentZero — release-blocker closure

Date: October 18, 2026. Parent: `7e579101c33cb5b9a312827536c2e4c70b91b7e9`.

This supplements the initial readiness report; it does not erase its failed
runs or grant human accessibility, public hosting, or release-tag approval.

**Outcome: confirmed implementation and automated-release blockers corrected.**
The current local build passes the checks below. The earlier intermittent email
failure remains an unreproduced observation, not an invented resolved diagnosis.
Judge-access setup and the stated human/device checks are separate next steps.

## Focused corrections

1. **Saved History:** rows now open the same owned-result dialog as Account.
   Loading, retry, plain-language labels, and owner-change/logout protection are
   tested. No raw submissions are reconstructed or retained.
2. **Learn navigation:** the real browser test reproduced a framework exception
   caused by synchronously notifying retained sibling routes during page build.
   Loading/visit notifications now start after the frame. The new regression
   failed before the fix and passes afterward, including a lesson-route update.
3. **Game accessibility:** visible message lines now have readable, non-editable
   semantics rather than empty disabled textboxes. Selectable visual text remains.
4. **Current fixtures:** export answers the actual generated Knowledge Check;
   there must be exactly one correct option. All 11 fixture outputs are stable,
   UTF-8/LF, and support read-only `--check`. Existing additive QR website-address
   and message feature-version changes are reflected; the analyzer is unchanged.
5. **Archived qualification:** historical/current synthetic-response comparison
   proved that approved wording, duplicate-copy removal, limitation wording and
   follow-up presentation changed the response digest, not its evidence/action/
   concept IDs or typed plan. The current response test asserts those semantics.
   Archived follow-up ordering/copy is now isolated from product presentation;
   the frozen 173-case offline qualification again has its exact 3093-character
   maximum prompt. No external evaluation was resumed.
6. **Security dependencies:** `urllib3` 2.8.0 is locked; local `pip` tooling is
   26.2.1. The installed-environment re-audit reports no known vulnerabilities.
   Sources: [urllib3 changelog](https://urllib3.readthedocs.io/en/latest/changelog.html)
   and [pip changelog](https://pip.pypa.io/en/stable/news/).
7. **Research test hygiene:** synthetic guards assert the frozen environment's
   rejection behavior independently of the product Python patch version. Three
   historical real-environment/private-input checks are explicitly skipped, not
   bypassed. No deleted inputs were recovered or models materialized. The output
   containment test no longer assumes pytest temp directories are outside the repo.
8. **Verification harnesses:** browser tests use dedicated ports, bounded waits,
   matching ChromeDriver, the current UI, real accounts/CSRF and all five analyzers.
   A success receipt is mandatory. The backup seed now requests verification mail
   explicitly, matching the already-approved account flow instead of assuming
   registration sends it. Import/noqa lint findings were mechanically corrected.

## Results

| Gate | Result |
| --- | --- |
| Full backend/PostgreSQL/Mailpit suite | 1234 passed, 2 opt-in private-artifact checks skipped; 560.12 seconds |
| Additional backup/browser-gate regressions | 11 passed, including URL-safe verification-code boundaries |
| Backend configured branch-aware combined coverage | 95.53755635363338%; lines 10235/10567, branches 2268/2520 (90.0% branch-only) |
| Complete ML suite | 317 passed, 3 explicit historical-research skips; 106.61 seconds |
| ML configured branch-aware combined coverage | 95.34285346712981%; lines 5976/6175, branches 1435/1598 (89.79974968710889% branch-only) |
| Full final Flutter suite in isolated source copy | 563 passed; 4 min 13 sec; local validation interaction p95 71.236 ms |
| Learn/History focused regression after fix | 19 passed; new Learn regression failed before the fix |
| Isolated-copy backend contract/grounding regressions | 83 passed |
| Static checks | Ruff/format (339 files), backend mypy (127 files), ML mypy (35 files), Bandit passed; isolated Dart analysis clean and format check 168 files/0 changes |
| OpenAPI / current fixtures | Both OpenAPI snapshots and all 11 generated fixtures match |
| Migrations / schema drift | Upgrade, downgrade, re-upgrade passed; no drift |
| Synthetic backup/restore | Passed; 11 constraints, ownership, sessions, verification/reset, minimized metadata verified; dump and databases removed |
| Catalog / content / media | Catalog digest parity; 24 lessons/4 games, zero automated content findings; both approved 251-second film variants verified |
| Dependency audits | Python: no known vulnerabilities and `pip check` passed; Dart: 84 hosted packages, zero advisories |
| Repository audit | 915 staged/tracked files/297 historical commits scanned, zero recognized secrets or executable model artifacts |
| Staged changes / Web artifact scan | Zero recognized credential patterns in the staged diff and 22 built Web text artifacts |
| Browser E2E | Passed: all five real analyzers, guided follow-ups, quizzes, summaries, Learn navigation, registration/login, explicit transfer, authenticated Save, History detail, logout and cleared password field |
| Web release build from isolated copy | Passed, 109.6 seconds; self-hosted web resources; installed into the normal local review server |
| Android debug rebuild / signature | Passed, 291.0 seconds, 226746019 bytes; APK Signature Scheme v2 verified, one signer; debug-signed only |

The two 95% configured coverage gates combine statements and branches. Neither
number is a claim of 95% branch-only coverage. No threshold, rounding policy, or
coverage exclusion was changed. The existing upstream Starlette/httpx deprecation
warning is recorded, not a test failure.

## Verification boundaries

- Only synthetic, reserved-domain inputs were submitted. No suspicious site was
  contacted; external AI, active inspection, and empirical prediction stayed off.
- The image-picker boundary injects safe bytes in browser E2E; upload, QR decode,
  real sandboxed OCR, evidence/education, ownership and persistence are real.
  This does not verify the OS-native chooser, camera permissions, or a real phone.
- The earlier intermittent normal-app email explanation failure was not reproduced
  in subsequent manual and automated flows. No unsupported root-cause claim is
  made. Existing retry/rate-limit regression coverage is retained.
- No human manual/accessibility row is marked passed by this automated work.
  Complete screen-reader/audio-sync/real-device review remains a human check.
- A separate source copy excludes `.env`, caches, ignored private inputs and
  unrelated projects. The only copied ignored runtime assets are the two already
  approved, hash-verified History Lab videos. It is not a claim that proprietary
  or deleted research assets can be reconstructed from Git.
- All 169 tracked Flutter source/test/manifest files compared equal between the
  source worktree and isolated copy before build. The two new Dart files were
  copied explicitly and exercised by the isolated suite.
- Public judge hosting still requires an approved deployment configuration; this
  work does not weaken production startup gates or publish a development server.

## Commands and retained evidence

Commands run with the repository's `.venv/Scripts/python.exe` and reviewed Flutter
SDK. Exact non-secret runtime ports/flags and prerequisites are in `SETUP.md`.

```text
python scripts/run_postgres_tests.py tests --cov-config=pyproject.toml --cov-report=json:../tmp/currentzero-fix-backend-coverage-final.json --basetemp=../tmp/fix-backend-suite-final -o cache_dir=../tmp/fix-backend-cache
python -m pytest -c ml/pyproject.toml ml/tests --cov-config=ml/pyproject.toml --cov-report=json:tmp/currentzero-fix-ml-coverage-final.json --basetemp=tmp/fix-ml-suite-final
python scripts/run_postgres_tests.py tests/integration/test_backup_seed.py tests/test_web_runtime_hosts.py --no-cov
python scripts/export_contract_fixtures.py --check
python scripts/run_web_e2e.py
python scripts/verify_learning_studio_migration.py
python scripts/verify_backup_restore.py
python scripts/verify_release_versions.py
python scripts/sync_learning_catalog.py --check
python scripts/audit_learning_content.py --check
python scripts/audit_repository.py
python -m pip check
python -m pip_audit --local --skip-editable --progress-spinner off
ruff check backend ml scripts
ruff format --check backend ml scripts
flutter test --no-pub --reporter expanded
dart analyze --fatal-infos
dart format --output=none --set-exit-if-changed lib test integration_test test_driver
flutter pub get --offline
flutter test --no-pub --reporter expanded --concurrency=2
flutter build web --release --no-pub --no-web-resources-cdn --no-wasm-dry-run --output build/web-release --dart-define=API_BASE_URL=http://127.0.0.1:8000 --dart-define=ENABLE_ACCOUNT_SYSTEM=true --dart-define=ENABLE_V2_LEARNING_STUDIO=true --dart-define=ENABLE_INVESTIGATOR_V2=true --dart-define=ENABLE_SCREENSHOT_ANALYSIS=true
flutter build apk --debug --no-pub --dart-define=API_BASE_URL=http://127.0.0.1:8000 --dart-define=ENABLE_ACCOUNT_SYSTEM=true --dart-define=ENABLE_V2_LEARNING_STUDIO=true --dart-define=ENABLE_INVESTIGATOR_V2=true --dart-define=ENABLE_SCREENSHOT_ANALYSIS=true
apksigner verify --verbose frontend/build/app/outputs/flutter-apk/app-debug.apk
```

Ignored logs: `tmp/currentzero-fix-*.log`, coverage/audit JSONs, and the isolated
source copy. Earlier browser runs failed on stale test selectors/asynchronous
waits, then exposed the real Learn lifecycle defect; none is counted as a pass.
The first isolated run stalled under restricted execution; the next failed
because its temporary-directory parent was missing. The corrected run passed.
An extra mypy invocation from the wrong working directory was stopped without
a result; the correctly configured backend invocation passed (127 files).
The final browser receipt is `currentzero-fix-web-e2e-8.log` (all tests passed).
The successful run used a new disposable PostgreSQL database and preserved the
normal application's accounts and saved history. Test-only servers, ChromeDriver
and the database were shut down/removed by the harness.

## Rebuilt-site browser observations

- A fresh reload at `127.0.0.1:7357` submitted the synthetic verification-code
  email. High Risk/Moderate confidence, both code-request and pressure clues,
  the code-protection teaching summary, and the MFA lesson recommendation rendered.
  Result-experience, Knowledge Check and teaching-summary requests returned 200.
- Home/Learn navigation opened Learning Studio and then Phish or Legit without
  the prior framework exception. The actual browser accessibility tree now
  contains both complete Club room change message lines as text, not empty
  disabled inputs. Answer controls remain usable semantic buttons.
- At the 390 x 844 responsive override, the message and all three answer controls
  remained present with bottom navigation. The screenshot API temporarily failed
  while the override was active; after reset it captured the narrow layout and
  then the regular layout. This is a responsive check, not physical-phone testing.
- No warning/error entries were reported by the browser console for these fresh
  observations. Visual evidence: ignored `tmp/currentzero-fixed-game.jpg`.
- Web build retains the existing optional Cupertino-font warning; Material icons
  bundled successfully and the checked navigation/game controls rendered. This
  warning is not represented as a missing screenshot or a failed build.
- Android retains an SDK XML-version tooling warning. Packaging and signature
  verification succeeded. No device installation, release signing or store upload
  was performed. The local API address in this debug APK is not a judge-ready
  remote endpoint.

## Owner verification

1. Sign in, analyze a reserved-domain URL, choose Save, then open it from History.
   Confirm readable risk/confidence and Close; sign out and verify private data
   is no longer accessible.
2. Move from Home to Learn, open a lesson, return, and open a game. Confirm no
   blank/error screen. In Phish or Legit, check message reading with a screen reader.
3. Repeat one URL, email, SMS, QR and screenshot example. Open a guided question,
   choose a Knowledge Check answer, and check the teaching summary.
4. Repeat navigation and saved-history viewing on a phone-sized screen. Human
   approval remains separate from the automated results above.

The normal review backend was restarted on `127.0.0.1:8000`, with accounts,
Learning Studio, Investigator V2 and the approved digest-pinned local screenshot
processor enabled. Health returned `ok`. External AI, empirical prediction and
active inspection remain disabled. Secrets are generated only in process memory;
existing sessions end on restart, but the normal database and accounts are retained.

## Handoff and scope

- The verified Web build is served at `http://127.0.0.1:7357/`; FastAPI remains
  on loopback port 8000. PostgreSQL and Mailpit remain healthy on their documented
  loopback ports. These normal review services are intentionally left running.
- Browser-test servers/ChromeDriver and temporary test databases were stopped
  and removed. The final Android build helper is stopped after packaging.
- The previous Web bundle is recoverable in ignored
  `frontend/build/web-home-review-before-blocker-fix-20261018`.
- Changes are limited to the listed account/Learn/game fixes, regression and
  verification harnesses, fixture normalization, the security dependency, and
  release-check documentation. Detector scoring, thresholds, model artifacts,
  production startup restrictions and provider governance are unchanged.
- The focused commit excludes the owner's existing `KNOWN_LIMITATIONS.md` and
  `MANUAL_ACCEPTANCE.md` edits, six removed screenshot-review images, and unrelated
  untracked projects. The overall working tree therefore remains intentionally
  dirty; this is not a claim of a clean release checkout.
- V1 tag object remains `ac3b4a69d4961a1ce453d8745c24280f6a65972f`, pointing to
  `cf2c5ea716eac4341a9c382b0a95c600369c5d3c`. No tag or deployment was created.

# Sprint 3 Report

Date: 2026-07-24

Status: passed the automated Sprint 3 acceptance gate and awaiting approval.
Sprint 4 has not started.

## Delivered functionality

- Versioned QR and email/SMS request and response contracts, typed failures,
  OpenAPI output, and deterministic cross-client fixtures.
- In-memory PNG/JPEG QR validation with early HTTP-body, encoded-base64,
  decoded-byte, dimension, pixel, frame, full-load, decoded-text, and symbol-
  count limits. Exactly one QR is accepted; zero and multiple symbols produce
  typed, privacy-safe errors.
- QR classification for explicit HTTP(S) and conservative schemeless URLs via
  the existing URL normalizer. Assumed HTTPS is disclosed separately from
  observed QR content. Ambiguous content remains plain text or unsupported.
- Reuse of the passive URL service for QR and message destinations. No QR or
  message code duplicates URL analysis, contacts a destination, or makes a
  destination clickable.
- Bounded email/SMS scanning for explicit HTTP(S) and `www.` links, preserving
  normalized first-occurrence order, excluding email-address domains, and
  analyzing at most ten unique destinations.
- Deterministic message evidence for urgency, threats, rewards,
  impersonation, credential, payment, verification-code, secrecy, and other
  requested-action indicators without returning matched private text.
- A named development message decision table, independent confidence service,
  partial-result behavior, unavailable checks, uncertainty, conservative
  action guidance, and explicit Low Risk qualifications.
- Optional user context represented after classification. It may add separate
  verification guidance but cannot enter technical rules, change evidence, or
  reduce technical risk.
- A responsive Flutter workspace for URL, QR, email, and SMS analysis with a
  shared typed HTTP client, image selection/preview, structured results,
  nested passive URL results, typed failures, and best-effort input clearing.
- Real browser coverage of URL, message, and QR flows against a live local
  FastAPI process, plus stable OpenAPI, URL, QR, message, and image fixtures.

## Dependency decision and versions

- `Pillow==12.3.0` performs bounded PNG/JPEG verification and pixel loading.
  Its installed license expression is MIT-CMU.
- `zxing-cpp==3.1.0` is restricted to QR symbols and performs the authoritative
  decode. Its installed license expression is Apache-2.0. It is a native C++
  extension installed from a CPython 3.12 wheel on the verified Windows
  platform; reviewed manylinux wheels are the intended server path. An
  unsupported platform must fail installation rather than silently introduce
  an unreviewed native build.
- Both Python versions are exact pins in `backend/requirements.lock`. That
  lock records versions rather than artifact hashes, so wheel provenance must
  be reviewed during upgrades. Every upgrade must rerun malformed-image,
  decoder, security, and dependency-vulnerability tests.
- Flutter uses `image_picker==1.2.3`. The package declares Android, iOS, Linux,
  macOS, Web, and Windows implementations; Sprint 3 verifies Web and compiles
  Android only. Its bundled notices include the BSD 3-Clause license and an
  Apache-2.0 notice for `aFileChooser`. `frontend/pubspec.lock` records version
  `1.2.3` and SHA-256
  `d8402284df184bc05f4a2210c6c23983b0720f4cd87cbd05c5390a78af602667`.
- Live app-controlled camera capture remains postponed. The system picker is
  used so Sprint 3 adds no second decoder authority, camera permission, or
  app-created camera file.
- No PostgreSQL, SQLAlchemy, Alembic, authentication, mail, LLM, reputation,
  analytics, queue, active-inspection, or external destination service was
  added.

## Feature commits

- `222a8d1` - Sprint 3 contracts and security boundaries.
- `2d03607` - bounded in-memory QR validation and decoding.
- `fd162e5` - QR classification and passive URL-analysis reuse.
- `86af41b` - bounded message URL extraction and analysis.
- `9ffdeeb` - message evidence, aggregation, result building, and APIs.
- `e586f93` - responsive Flutter QR and message flows.
- `33d74f8` - reproducible fixtures and live browser flows.

Each major feature was committed separately as required. The final closure
commit contains only gate-driven corrections and maintained documentation.

## Complete test, check, and build results

- Backend: 183 tests passed with 97.21% branch-aware coverage, exceeding the
  95% gate. One documented upstream Starlette TestClient deprecation warning
  remains.
- Python formatting/linting: 51 files already formatted; Ruff reported no
  errors. Strict mypy checked 50 source, test, and script files with no issues.
- Bandit: no findings in production backend code or operational scripts.
  Pytest assertions are intentionally outside the production Bandit target.
- Python dependencies: `pip check` found no broken requirements;
  `pip-audit -r backend/requirements.lock` found no known vulnerabilities.
- Flutter: 28 source/test files required no formatting changes, static analysis
  reported no issues, and all 26 unit/widget tests passed.
- Flutter dependencies: all direct and development dependencies are current.
  Four Flutter-SDK-constrained transitive packages have newer upstream
  versions; the reviewed lock remains unchanged. A live OSV query audited all
  48 hosted package/version pairs in `frontend/pubspec.lock` and found no known
  vulnerabilities.
- Browser E2E: passed in 102.8 seconds against real local processes. Health,
  URL, message, and QR endpoints all returned HTTP 200, Flutter reported all
  tests passed, and no listeners remained on ports 8000, 4444, or 7357.
- Web release: the JavaScript release build passed and emitted `build/web`.
  `main.dart.js` SHA-256 is
  `9D47956B0A4CE74064F3354DC222CFB68A75C44E16B98D5935D6A2B0D39E9B7C`.
- Android: the debug APK build passed. The 162,937,380-byte APK SHA-256 is
  `C8E6DE79F95A9679125738193BE8E6743D95D8E06006ACB5A7B8E520C2BF891E`.
  Android `apksigner` verified one 2,048-bit RSA debug signer and a valid APK
  Signature Scheme v2 signature.
- Gradle integrity: the wrapper JAR SHA-256 is
  `76805E32C009C0CF0DD5D206BDDC9FB22EA42E84DB904B764F3047DE095493F3`;
  the pinned Gradle 9.1.0 distribution SHA-256 is
  `b84e04fa845fecba48551f425957641074fcc00a88a84d2aae5808743b35fc85`.
- Contracts: all six generated files under `shared/openapi` and
  `shared/fixtures`
  regenerated byte-for-byte.
- Repository scans found no tracked credentials, private keys, environment
  files, APK/build output, model binaries, production destination-network
  client, or raw-input logging path. Whitespace and ignore checks passed.

## Commands executed

The implementation and closure used these command families:

- `git status`, `git diff`, `git log`, `git add`, and one `git commit` at each
  feature boundary.
- `pytest`; Ruff format/check; strict mypy; Bandit for production source and
  scripts; `pip check`; and `pip-audit` against the exact Python lock.
- `dart format`, `flutter analyze`, `flutter test`, `flutter pub outdated`, an
  OSV batch query for all locked hosted Pub packages, Flutter Web release
  compilation, and Android debug APK compilation.
- Android SDK `apksigner` through the configured JDK, plus SHA-256 checks for
  the APK, Web bundle, Gradle wrapper JAR, and Gradle distribution pin.
- OpenAPI and contract-fixture exporters with before/after SHA-256 comparison.
- The checked-in local E2E runner with explicit Flutter and ChromeDriver
  executable paths.
- Targeted tracked-file, credential-pattern, model-artifact, sensitive-log,
  active-feature, destination-network-client, process, and listener scans.

## Corrected acceptance attempts and deviations

- Ruff found noncanonical casing for Windows `SYSTEMROOT` in E2E cleanup. The
  one-line issue was corrected and the complete backend gate was rerun.
- A Bandit run that included pytest files reported only expected assertion use.
  The authoritative security scan targets production backend code and
  operational scripts; both passed with no findings.
- The default Web release command stalled in Flutter's optional WebAssembly
  compatibility dry run. The orphaned compiler tree was identified and
  terminated. The required JavaScript release was rerun successfully with the
  supported `--no-wasm-dry-run` flag. WebAssembly compatibility is therefore
  not claimed or required for this V1 gate.
- The Web build repeated a non-blocking optional Cupertino-font notice even
  though application source uses only Material icons. No tested icon is
  missing.
- Android compilation emitted an SDK XML metadata-version warning caused by
  differing Android command-line tool vintages. Compilation and signature
  verification still passed; the toolchain should be aligned in maintenance.
- The `apksigner.bat` launcher lacked `JAVA_HOME` in the isolated shell. The
  official `apksigner.jar` was rerun directly with Flutter's configured JDK 17
  and passed.
- The first final E2E invocation omitted the documented executable environment
  variables and stopped before analysis when ChromeDriver was not on `PATH`.
  The complete flow was rerun with explicit reviewed paths and passed.
- Direct Flutter `-d chrome` attempts failed before application execution at
  the DWDS debug bridge. The committed headless runner uses the supported
  `web-server` device with ChromeDriver and passed the real flow.
- Bare-domain message extraction, live camera capture, multiple-QR selection,
  and forensic memory erasure are deliberately not claimed. These are approved
  scope decisions, not silently missing behavior.

## Privacy and security limitations

- QR and message analysis is passive. DNS, redirects, certificates,
  reputation, page content, JavaScript, screenshots, and destination behavior
  remain unavailable and backend-disabled.
- Pillow, ZXing-C++, Python, Dart, Flutter, JSON, HTTP, platform plugins,
  renderers, native libraries, and allocators may create bounded internal
  copies. Buffer overwriting is best effort, not allocator-level or forensic
  zeroization.
- QR base64 increases request size and temporarily creates encoded and decoded
  representations. Multilayer limits bound these representations but do not
  imply a single memory copy.
- Platform/system selection may create operating-system or plugin-managed
  temporary/cache data outside application control. The app itself creates no
  QR file and releases its reference promptly.
- The message decision table and URL predictor/calibrator are named
  development placeholders. They are not trained or statistically calibrated,
  and production configuration rejects development predictor mode.
- Low Risk is not proof of legitimacy, sender authentication, safety, or the
  absence of phishing. Text-only analysis cannot authenticate origin or
  inspect headers, carrier records, attachments, or destinations.
- The conservative brand registry is small, bare message domains are deferred,
  and multiple QR codes require a future explicit, privacy-reviewed selection
  experience.

## Raw-data lifecycle verification

- Raw QR bytes exist only in a bounded request-local base64/decoded/image
  pipeline. The backend creates no temporary file, persists nothing, logs no
  image or decoded payload, closes image objects, best-effort overwrites its
  owned mutable buffer, and promptly releases references on success or error.
- Zero-code and multiple-code errors return only a typed category; the latter
  may return the number of symbols. No decoded payload is returned or logged.
- Message bodies, displayed-sender data, subject, organization claim, optional
  context, extracted full URLs, query values, and verification codes remain
  request-local and are absent from logs, evidence, safe errors, and public
  structured results.
- The Flutter QR controller best-effort overwrites and releases selected bytes
  after success, error, page change, or disposal. Message and metadata
  controllers clear after success and dispose when their feature page leaves.
- Tests cover representations, serialized results, errors, and logs with fake
  private values; repository scans confirm no raw fixture is retained.
- There is still no database, analytics, LLM, or third-party analysis service,
  so Sprint 3 has no persistence path for submitted raw data.

## Changed-file summary

Across the seven feature commits, 70 files changed: 8,330 insertions and 382
deletions. The main groups are:

- backend schemas, body limiting, QR/message services, and dependency locks;
- backend unit, integration, contract, security, privacy, and regression tests;
- Flutter core HTTP/domain types, QR/message feature modules, shared Results
  presentation, responsive workspace, widget tests, and integration test;
- generated OpenAPI, canonical URL/QR/message JSON fixtures, and safe QR PNG;
- fixture export, E2E orchestration, setup, architecture, API, decision,
  assumption, security, privacy, testing, and limitation documentation.

## Manual verification

1. Follow `docs/SETUP.md` to start FastAPI and Flutter Web.
2. Open QR analysis, select `shared/fixtures/qr_url_example_com.png`, and confirm
   the local preview is cleared after submission; the nested passive URL result
   must disclose assumed HTTPS and must not be clickable.
3. Select a PNG/JPEG without a QR and confirm the typed no-code guidance. Use a
   test image with two QR symbols and confirm only the symbol count is exposed.
4. Paste a fake SMS containing urgency, a credential request, and an explicit
   documentation-domain URL. Confirm risk and confidence are separate,
   requested actions are grounded, the message is cleared after success, and
   no submitted text or URL is displayed.
5. Analyze an ordinary low-signal email and confirm Low Risk is accompanied by
   missing sender-authentication/origin checks and an explicit no-safety claim.
6. Provide optional context and repeat the same technical input. Confirm the
   technical result does not decrease and context is visibly user-provided.
7. Check URL, QR, email, and SMS flows at a phone-width viewport for overflow,
   readable status cards, and inert destination information.
8. Run every command in `docs/SETUP.md`, including the real browser flow, both
   builds, artifact regeneration, dependency audits, and APK signature check.

## Closure state

The final closure check confirms an empty `git status --short`; generated build
outputs remain ignored. No Sprint 4 implementation is present. Sprint 4
requires explicit approval.

# Known Limitations

## Game expansion batch 1 — 2026-10-03

- Ten detailed Spot scenes await human review. They are code-native device and
  message illustrations, not photographic renders or cinematic character work.
  The six remaining branching stories are not expanded in this batch.
- All 24 lessons are now owner-approved; this supersedes their earlier pending
  content-review status below. Database-backed progress integration remains
  blocked: Docker was inaccessible. Widget/service tests do not replace it.
- Cross-game closure still needs the planned speed-star correction: the existing
  Phish or Legit timing logic can award a speed star for a quick wrong answer.
  Scoring semantics were deliberately not changed during this visual batch.
- Crossing the desktop/mobile layout boundary restarted an unsaved game round
  during browser review. Preserve in-progress state in the cross-game closure
  pass; no saved-record loss was observed or inferred.
- Native screen-reader review and young-reader comprehension validation remain
  pending. Static preview progress lasts only for the anonymous session; no
  account-saving claim is made without the local backend/database.

## Learning closure — 2026-10-03

- All 24 lesson presentations were approved by the owner on 2026-10-03. The
  specifically revised game scenarios remain approved and unchanged.
- Beginner wording has been reviewed in code and browser, but not validated
  with young children. Early readers may need a trusted adult's help. Native
  screen-reader and human accessibility review remain pending.
- Docker's Linux engine did not become available during closure verification.
  PostgreSQL-backed progress integration must be rerun before automated closure
  can be declared complete. The static lesson preview uses session-only progress.
- The release Web build retains a pre-existing missing Cupertino font-family
  warning. The new lesson widgets use Material icons and rendered in review.
- No History Center expansion, detector simplification, or external AI work was
  performed. See `V2_LEARNING_CLOSURE.md` for exact tests and review scope.

## V2 Sprint 0 planning state

- V2 product features are not implemented. The V2 documents are plans and
  acceptance gates, not functionality claims.
- The permanent public product name is unresolved; no final V2 illustrations,
  store assets, public domain, or production branding is approved.
- No empirical dataset/model, screenshot/OCR, live camera, external AI,
  learning animation, recommendation, analytics, production mail, deployment,
  monitoring, backup, or signing capability has been approved or added.
- The V2 branch deliberately retains V1 runtime version/name behavior during
  the documentation-only Sprint 0.
- All current Development V1 / Research Demonstration limitations below carry
  forward until a named V2 gate replaces them with evidence.

## Current Development V1 release

- The approved source release and annotated tag are `v1.0.0`, classified as
  **Development V1 / Research Demonstration**. Final human accessibility and
  manual acceptance are complete, but the release is not production-ready.
- The phishing classifier remains the visibly labeled deterministic
  development predictor. It is not a trained model, and production rejects it.
- Active inspection, destination DNS/HTTP, screenshots, external threat
  intelligence, unrestricted browsing, and external LLM classification remain
  disabled.
- Mailpit captures local password-reset messages and explicitly requested
  dormant verification messages, but does not deliver production email.
  Normal registration sends no message. Production mail-provider selection and
  delivery operations are not included in V1.
- Password-reset delivery, and dormant verification delivery when invoked
  directly, is synchronous in the local V1. A mail failure rolls back token
  creation, but a mail accepted immediately before a later database commit
  failure could contain an unusable code.
- The PostgreSQL fixed-window limiter is local single-deployment protection,
  not a distributed global anti-abuse system.
- Retention cleanup is an explicit command that must be scheduled externally;
  there is no production scheduler or queue.
- The optional synthetic `verify_backup_restore.py` helper still expects
  registration to emit the now-retired automatic verification message. Its
  2026-08-02 finalization rerun stopped at that assertion and removed its
  temporary database. The required PostgreSQL integration, migrations, schema-
  drift, ownership, deletion, retention, and isolated-copy gates pass; this
  local research helper is not a production recovery guarantee.
- Android compilation, plugin registration, adapter tests, and the APK v2
  signature were verified. Actual Android Keystore behavior was not exercised
  on a physical device or emulator and remains release-hardening work.
- The Android debug APK uses the standard debug signing certificate. Release
  signing, a physical-device HTTPS endpoint, and store packaging are outside
  this sprint.
- Independent working-copy and clean-checkout debug APK builds had different
  SHA-256 values while both verified with the same RSA-2048 Android Debug
  certificate and APK v2 scheme. Hashes identify individual artifacts; byte-
  reproducible Android packaging is not claimed.
- iOS is not a tested V1 target. Windows and Linux desktop applications are not
  V1 targets.
- FastAPI's Starlette TestClient emits a documented upstream `httpx`
  deprecation warning. Flutter reports newer constraint-incompatible
  transitive test packages. Neither warning changed the verified lock files.
- The Web release still emits a non-blocking optional Cupertino icon-font
  notice; the application uses Material icons. WebAssembly compatibility is
  not claimed.
- Human keyboard-only, visible-focus, 200% browser zoom, and named screen-reader
  acceptance is complete for the documented local scope. Exact assistive-
  technology version details and screenshots are not retained, and complete
  WCAG conformance or certification is not claimed.

## Sprint 5 local environment

- Docker Compose is a local single-developer environment, not a production
  deployment architecture. Its named volumes are available to the local Docker
  user and require the explicit `clean` action for removal.
- Mailpit captures development messages without delivering them. No production
  mail provider is configured.

## Superseded Sprint 4 limitations

- The deterministic Investigator, Knowledge Check, answer feedback, and Today
  You Learned experience are available in Flutter for URL, QR, and message
  results. The strict provider grounding/fallback boundary is tested, but no
  real provider is integrated. The public Learn HTTP routes are available;
  their responsive Flutter list, lessons, and local practice are implemented.
  Sprint 5 replaced the temporary ownership boundary with PostgreSQL sessions,
  history, progress persistence, transfer, and deletion.
- Active inspection and all destination network access are disabled.
- External AI, threat intelligence, reputation services, analytics, Redis, and
  production queues are absent.
- iOS is not a tested target.
- Public deployment is outside the initial V1.
- Android is verified by a successful debug APK compile and signature check,
  not by runtime testing on an emulator or physical device.
- The temporary development product name and stock Flutter launcher artwork
  remain until permanent branding is approved.
- FastAPI's current Starlette TestClient emits one upstream deprecation warning
  about its `httpx` integration; it does not affect the passing tests, but the
  dependency transition must be reviewed in a later maintenance sprint.
- Flutter reports newer transitive test packages that are outside the current
  compatible dependency constraints. The resolved lock file is retained until
  an intentional compatibility update is tested.
- The Web release build emits a non-blocking notice that the optional Cupertino
  icon font is absent. Sprint 4 application source uses Material icons only;
  no rendered icon is missing in the tested flows.
- Flutter's optional WebAssembly compatibility dry run stalled on the verified
  Windows toolchain. The required JavaScript release build passes with
  `--no-wasm-dry-run`; WebAssembly compatibility is not claimed for V1.
- The Android debug build reports an SDK XML metadata-version warning caused by
  differing Android command-line tool vintages. The APK still compiles and its
  v2 signature verifies, but the local Android tooling should be aligned during
  maintenance.
- Windows desktop is not a V1 target and its Visual Studio toolchain is not
  installed.
- Registered-domain parsing uses a dependency-bundled Public Suffix List
  snapshot. It must be updated through a reviewed dependency upgrade rather
  than an untracked runtime download.
- The Sprint 2 brand/domain registry is intentionally conservative and covers
  only Apple, Google, Microsoft, and PayPal exact hostname tokens. It is not a
  general trademark or ownership database.
- Shortener detection recognizes a reviewed local domain set but does not
  expand shortened links, so the destination remains unavailable.
- The deterministic Sprint 2 rule predictor and ordinal calibrator are
  development placeholders. They are not trained, statistically calibrated, or
  approved for production, and production configuration continues to reject
  them.
- Sprint 3 QR input supports PNG/JPEG selection, not live camera capture.
- `zxing-cpp==3.1.0` ships a Python type stub whose `BarcodeFormat.None` member
  is invalid syntax for strict mypy. The native module is isolated behind the
  typed QR decoder boundary and exercised at runtime; no site-package file is
  patched locally.
- QR base64 increases request size and may temporarily create encoded,
  decoded, pixel, and native-library representations. Limits apply at each
  boundary, but only-one-copy memory handling is not guaranteed.
- QR buffer clearing is best effort. The guarantee is no intentional
  persistence, logging, or temporary-file creation and prompt reference
  release—not forensic memory erasure.
- Message URL extraction recognizes explicit HTTP(S) and bounded `www.` links;
  bare domains are not extracted in Sprint 3.
- Message detection is a bounded phrase/category decision table. It does not
  understand arbitrary language, authenticate the sender, inspect delivery
  headers or carrier records, analyze attachments, or prove that suspicious
  wording is phishing.
- The deterministic message predictor is a development placeholder and is not
  trained or statistically calibrated. Production configuration continues to
  reject development predictor mode.
- Organization/domain comparison is limited to the small reviewed local brand
  map. Unmapped organization claims remain explicitly uncertain.
- Android system selection can involve operating-system or plugin-managed
  temporary/cache behavior outside the Dart heap. The application creates no
  QR file itself and promptly releases its reference, but cannot guarantee
  forensic erasure of platform/native copies.
- Clearing Flutter text controllers and overwriting a Dart byte list are
  best-effort lifecycle controls, not allocator-level zeroization. Framework,
  renderer, HTTP, JSON, plugin, and native layers may hold bounded internal
  copies until garbage collection or platform cleanup.
- The E2E runner requires explicit Flutter and ChromeDriver executable paths
  when they are not already available on `PATH`. The checked setup commands
  provide those values.
- Sprint 4 temporary analysis references are single-process and memory-only.
  They expire after 30 minutes by default, use deterministic FIFO eviction at
  capacity, disappear on backend restart, and are not production persistence.
- The temporary session header is an in-memory bearer secret visible to the
  Flutter runtime. It is protected from normal logs and persistent storage but
  does not provide the HttpOnly protections of the Sprint 5 session design.
- The V1 educational catalog is English-only, contains seven concepts and six
  focused topics, and is updated through reviewed source changes rather than a
  content-management system. Adaptive curricula and personalization remain out
  of scope.
- The current Investigator is intentionally deterministic. No external LLM
  provider is integrated, and no generated narrative is claimed.

## Sprint 6 scientific and runtime limitations

- No approved empirical training dataset or production model artifact exists.
  The deterministic development predictor remains visible and production
  rejects it.
- The synthetic fixture proves pipeline mechanics only. Its perfect validation
  and final-test calculations do not estimate accuracy, false-positive/negative
  rates, calibration, robustness, or deployment readiness.
- The 40 authored URLs represent neither current campaigns nor real users,
  domains, prevalence, language, geography, temporal drift, or label noise.
- Mutation-family robustness, cross-source generalization, adversarial behavior,
  fairness, and public confidence calibration remain unevaluated.
- Only transparent logistic canonical JSON is implemented. The constrained tree
  comparison is not packaged or loadable by the production runtime.
- Strict byte-for-byte reproducibility is demonstrated only for two clean runs
  in the recorded Windows/Python/dependency environment; cross-platform bytes
  may differ.
- Model contributions are internal mathematical diagnostics, not causal or
  complete explanations, and are not exposed in Flutter.
- Sprint 6 has no verifiable human approval workflow. Even manually relabeled
  metadata is rejected, so every Path B artifact remains research-only and
  production startup remains blocked.

## Sprint 7 recoverability boundary

- Backup/restore evidence is limited to a bounded synthetic logical dump on the
  local PostgreSQL 17.10 container. Production disaster recovery, remote backup
  storage, encryption-at-rest, point-in-time recovery, cross-major restoration,
  and media-loss testing remain outside this research release.

## Sprint 7 accessibility boundary

- QuishGuard targets and tests applicable WCAG 2.2 Level AA behavior, but does
  not claim complete WCAG conformance or certification.
- Automated Flutter checks cover important semantics, keyboard, 200% text,
  responsive, non-color, and state-transition behavior. Required human
  keyboard, browser-zoom, visible-focus, and named screen-reader review is
  complete and recorded in `ACCESSIBILITY_EVIDENCE.md`; complete WCAG
  conformance or certification is not claimed.

## Sprint 7 performance boundary

- Performance evidence is a local regression baseline from one Windows laptop,
  not a capacity, concurrency, public-network, or production-sizing claim.
- QR memory uses a Windows process peak working-set high-water-mark delta. It
  is not allocator-level/native tracing and may not expose allocations below a
  peak established earlier in the process.

## Sprint 7 supply-chain boundary

- Python locks pin exact versions but do not include per-artifact hashes. Their
  identity therefore also relies on the configured package index and TLS. A
  platform-complete hash-lock policy/tool was not introduced during feature
  freeze; this release does not claim complete cross-platform supply-chain
  reproducibility.
- Automated license inventory is a compliance aid, not legal advice. Bundled
  upstream notices remain authoritative.

## V2 Sprint 2 limitations

- Results 2.0 is a deterministic presentation/education composition over the
  existing untrained development predictor. It adds no empirical classifier,
  accuracy claim, external AI, active inspection, or destination contact.
- Composition depends on a process-local temporary analysis snapshot. It can
  expire or disappear on restart; Flutter then keeps the immutable detector
  result and offers a Layer B retry without fabricating education.
- Attack Anatomy, Strategy, teaching cards, unavailable checks, and Safer
  Example are intentionally optional. Some URL, QR, partial, or low-evidence
  results have an honest empty/omitted section.
- The reviewed composition and education catalogs are bounded and English-only.
  They do not reconstruct attacker intent, sender identity, or arbitrary
  communication patterns.
- The Android output remains debug-signed. The Web build repeats an optional
  Cupertino-font notice, and Android reports differing SDK metadata-tool
  vintages; the tested Material icons render, both builds pass, and APK v2
  signing verifies.
- V2 Sprint 2 received explicit project-owner human approval on 2026-08-07.
  That approval and its recorded observations are not a WCAG certification or
  a general claim about every device/assistive-technology combination.

## V2 Sprint 3A limitations

- No external URL or message source is approved for download; no empirical
  model or product-performance evidence exists.
- PhiUSIIL does not currently supply verified row dates/campaign IDs or enough
  public provenance detail to rule out source/format/domain shortcuts before
  inspection.
- No message corpus currently clears all primary-use licence, provenance,
  phishing-label, privacy, date, and independent-template requirements. The
  leading Mishra/Soni source still needs component and row-level review.
- PhishTank derivative/public-model rights remain unclear; OpenPhish terms are
  research-only/noncommercial/no-sharing; Tranco is not a benign label source.
- The existing empirical loader is too small for PhiUSIIL and lacks streaming,
  near-duplicate discovery, temporal splitting, message preprocessing, and an
  experiment-global final-test guard.
- Provisional operating goals are not an approved numerical artifact gate.
  Actual independent-group support and uncertainty are unknown.
- Available sources do not support demographic fairness claims. Temporal
  generalization remains unestablished without an approved dated source.
- Sprint 3A changes only documentation. Deterministic development prediction,
  research-only artifact status, active-inspection prohibition, and
  production startup rejection remain unchanged.
- A repository-wide Ruff audit reports three pre-existing import-order
  findings in release scripts untouched by Sprint 3A. The relevant ML scope is
  clean; the documentation-only authorization did not permit unrelated source
  formatting.

## V2 Sprint 3B-URL limitations

- The single approved source contains a material scheme shortcut: every
  retained `legitimate_reference` row is HTTPS-formatted, versus about 51% of
  phishing-labelled rows. Scheme ablation drops PR-AUC by about 0.248.
- TLD total-variation distance is about 0.416 and phishing-labelled
  top-domain concentration is about 6.85%; cross-source behavior is unknown.
- Privacy quarantine removed 8,472 rows, mostly apparent phone/token/email
  patterns, and changes the evaluated population.
- Mixed-label grouping removed 1,302 rows. Conservative anchored SimHash skips
  oversized buckets and is not exhaustive campaign clustering.
- No reliable row-level time exists, so temporal generalization is not
  established.
- Validation/calibration figures are within-source pre-final evidence only.
  Final test remains sealed, gates are not frozen, and artifact approval is
  blocked.
- No message dataset/model, product predictor integration, API change, public
  model claim, or production artifact is part of this checkpoint.

## V2 Sprint 3B-URL-R limitations

- Removing direct scheme fields drops the fixed-reference PR-AUC to .741102;
  the independent HTTPS control reaches .929682 but retains .052181 FPR.
- Other lexical fields predict within-source format cohort extremely well, so
  the shortcut is broader than the two scheme fields.
- The phishing class has only 17.567 effective registered domains and the top
  ten domain ranks account for 44.1254% of validation phishing rows.
- One source cannot support genuine source prediction. LegitPhish is only a
  pending proposal and was not downloaded.

## V2 Sprint 3B-URL-X0 limitations

- X0 proves HTML-free transport on one 361-row train shard, not a complete
  77-shard acquisition.
- PyArrow metadata logically overreads before the footer; the sparse transport
  prevents remote HTML transfer. Unguarded PyArrow transport is not approved.
- The card's test phish count is 76 too high. `sha256`, target assignment,
  temporal generalization, and public/production rights remain unresolved.
- No model/test score, gate, artifact, detector change, or full acquisition is
  approved.

## V2 Sprint 3B-URL-X1 limitations

- The independent source-shift outcome is `C_POOR` for the development,
  original PhiUSIIL, HTTPS-control, and scheme-feature candidates. None is
  viable as a standalone production classifier on this evidence.
- PhreshPhish is now consumed for model-development decisions and cannot serve
  as an untouched evaluation source after any model, feature, threshold, or
  training-data change.
- The pinned source contains 76,800 observed TEST phishing rows while its
  published summary states 76,876; the 76-row metadata discrepancy remains
  unresolved and the pinned rows are authoritative for this run.
- Domain concentration, collection-format shift, anonymous target imbalance,
  and class-period differences constrain interpretation. No temporal or
  campaign-generalization claim is made.
- This phase authorizes no retraining, feature-schema revision, gate, artifact,
  product integration, message model, or Sprint 3C work. Both final tests
  remain sealed.

## V2 Sprint 3B-URL-X2A limitations

- PhreshPhish TRAIN and the private derived development rows are approved only
  for private anti-phishing research/model development. Public redistribution,
  a publicly distributed production model, commercial use, and production
  deployment remain unapproved because the CC BY declaration and dataset-card
  research wording have not been reconciled.
- Mixed-label hard-component quarantine removes 146,404 accepted source rows.
  This is conservative leakage protection and changes the future training
  population; it does not determine which source label was correct.
- PhreshPhish phishing rows remain highly concentrated: 37.942 effective
  registered-domain groups, 43.655% top-ten share, and 60.540% top-100 share.
  Anonymous target and collection-period concentration are also extreme.
- Character collision results use a 4,000-row source/class-balanced sample.
  The selected 2^20 dimension still has a 5.508% worst sampled collision
  fraction and has not been tested in a trained classifier.
- Estimated sparse storage reaches about 891 MB for one representation and
  about 4.26 GB for all six concurrently, before estimator/temporary overhead.
- Source-prediction diagnostics, pooled/balanced/capped models, held-source-out
  evaluation, calibration, thresholds, and X2B model selection have not run.

## V2 Sprint 3B-URL-X2B limitations

- B1 is selected only on development data. No untouched external confirmation,
  artifact approval, product threshold, or production use exists.
- Source identity remains predictable; single-source transfer is unstable;
  domain masking raises FPR materially; singleton recall is below pooled
  recall; calibration differs by source and class.
- Small rare/common and target-labelled subgroups cannot support broad claims.
- No calendar-independent right to retain or redistribute PhreshPhish-derived
  row data or a resulting public/commercial model has been established.
- PhreshPhish TEST is consumed and cannot independently confirm any future
  changed model. Both PhiUSIIL final tests remain sealed, and no separately
  approved untouched external confirmation source exists yet.
- No empirical artifact, performance claim, product detector change, message
  model, public deployment, or Sprint 3C work is approved by X2A.
# Sprint 3C-A limitations

- Dark empirical inference uses synthetic coefficients only. It validates
  engineering contracts and makes no empirical performance claim.
- B1/B2 coefficients and their real calibration parameters remain
  unmaterialized. B1 remains a development candidate, not a product model.
- The internal Role-B truth table has not received Level-2 product approval.
- No independent external confirmation is available. PhreshPhish TEST remains
  consumed, LegitPhish remains governance-rejected, and DeepURLBench remains
  unacquired.
- `ENABLE_EMPIRICAL_PREDICTOR` defaults off and is forbidden in production.
- The synthetic artifact loader recorded p95 112.639 ms on the final local
  benchmark against a provisional 100 ms target. The required SHA-256, schema,
  size, provenance, and full-vector numeric checks remain enabled. This is a
  startup-path performance limitation, not a per-request bound failure. Its
  classification is **LOW / NON-BLOCKING ENGINEERING PERFORMANCE TARGET MISS**;
  it may be reassessed against the real B1 artifact only during a separately
  approved 3C-B1M phase.
- Python dependency locks remain exact but not hash-complete across platforms;
  the existing accepted research-demonstration supply-chain limitation remains.

# Sprint 3C-B1M-R limitations

- The original X2B B1 coefficients and calibrator parameters were not retained;
  byte identity with that model cannot be established.
- The X2B commit records Python 3.12.13 and Windows 11 but not a run-specific
  full interpreter build. A future model is therefore a reconstruction in the
  newly pinned environment, not recovery of an original binary.
- The workspace virtual environment depends on a replaceable bundled CPython
  runtime. Its build timestamp changed during this phase. The final full build
  string and base-executable SHA-256 are now mandatory reconstruction gates.
- B1 remains unmaterialized and unapproved. No learned coefficient, intercept,
  calibrator parameter, empirical package, or product model exists from B1M-R.
- The expected SQLite schema fingerprint was derived from committed schema code
  before private-database access. It must match the metadata-only post-commit
  database gate before any future training-field query.
- The 3C-A artifact-load p95 miss remains accepted as LOW / NON-BLOCKING. It
  was not reassessed because no B1 artifact exists.

# Sprint 3C-B1M limitations

- B1 is now privately materialized, but it is still `research_only`, has no
  untouched external confirmation, and is not approved for product or
  production classification. Earlier statements that B1 was unmaterialized
  describe the historical B1M-R checkpoint.
- Byte identity was proved between reconstructed Run A and Run B, not against
  the original unretained X2B estimator.
- Real B1 fresh-process load p95 was 888.001 ms against the provisional 100 ms
  target. All mandatory request, concurrency, and memory bounds passed and no
  integrity control was weakened. This remains a **LOW / NON-BLOCKING
  ENGINEERING PERFORMANCE TARGET MISS**.
- Deleting the private development database would prevent reconstruction from
  the frozen source rows. The canonical artifact could still be loaded and
  checked, but the two-run training claim could not be independently repeated.
  The project owner selected retention through 2026-09-10; no automatic cleanup
  or deadline extension is implemented.

# Sprint 3C-B limitations

- Role B failed the overall and PhreshPhish benign concern-FPR-increase gates
  and is not approved for Level-2 activation.
- The validation partition participated in development; results are not
  independent/prospective evidence.
- Private rows support vector-only risk/confidence reconstruction, not every
  full live passive-evidence object.
- Fresh-load p95 was 849.707 ms against the provisional 100 ms target. All
  mandatory warm gates passed; this remains **LOW / NON-BLOCKING**.
- Private retention remains fixed through 2026-09-10.

# Sprint 3 closure limitations

- Sprint 3 produced no Level-2-approved empirical integration policy.
- B1 has no independent/prospective confirmation and remains private, dark,
  research-only, and production-blocked.
- The development validation partition is consumed for both model and Role-B
  decisions; it cannot confirm a revised policy.
- LegitPhish is governance-rejected for external confirmation and DeepURLBench
  remains on governance hold, leaving no approved unused confirmation source.
- Future Role-B ideas are research questions only; no follow-on experiment is
  scheduled in Sprint 3.

# Sprint 4A-D3 and 4B-P limitations

- D3 proved only a governed Linux/amd64 Tesseract package. No ARM64 or second-
  host build was tested, and the current Windows host lacks a governed native
  source-build toolchain.
- Runtime filesystem, executable, SBOM, and dependency bytes reproduced
  exactly, but OCI config/manifest/index bytes include differing BuildKit
  creation and attestation metadata. No byte-identical OCI-envelope claim is
  made.
- The 2026-08-16 OSV/Debian review returned 44 unimportant, one low, and 16
  not-yet-assigned records for the exact native source packages. The D3
  resource/format boundary contains them for feasibility testing; re-scan,
  reachability analysis, and human acceptance remain mandatory before product
  adoption.
- The measured native closure includes broader Leptonica codec dependencies
  and GPL-2+ `libjbig0`. Full 4A must decide whether to reduce that surface and
  must complete human redistribution/source-offer review before distributing
  an image.
- D3 container startup raised normal OCR wall time to 1.094 seconds. It remains
  within budget, but the final worker lifecycle and concurrency model are not
  implemented.
- Screenshot analysis remains disabled and unimplemented. A packaging pass is
  not OCR product adoption.
- No physical Android device was attached for 4B-P. Permission, persistence,
  orientation, real-camera decoding, lifecycle, UX, and performance remain
  unmeasured; Live QR remains unimplemented.

# Sprint 4A implementation limitations

- Screenshot Analysis is complete for automated private/local engineering but
  remains disabled by default and forbidden in production/research-
  demonstration configuration. It is not approved for public use.
- `HUMAN_LICENSE_REVIEW_REQUIRED` remains open. The engineering inventory and
  packaged notices pass, but the OCR container/binaries must not be publicly
  redistributed until a human redistribution review approves them.
- OCR semantic analysis is English-only. Multi-column text ordering retains
  the known 0.474747 authored-case accuracy weakness; the result reports
  uncertainty and never treats an unreadable screenshot as Low Risk.
- The governed image is Linux/amd64 only. Docker access is a local host-
  privilege boundary and requires OS-restricted local access.
- The runtime benchmark reports combined one-shot worker-startup plus OCR time,
  because the fixed worker exposes no internal timing control. Mandatory full
  request and cleanup gates pass; the benchmark used 2 warmups and 10 measured
  requests per normal/large class.
- V1 anonymous transfer intentionally excludes screenshot analyses to preserve
  the frozen V1 `InputType` contract. Screenshot persistence uses authenticated
  V2 explicit Save; an excluded anonymous screenshot expires normally.
- Human screenshot usability/accessibility rows—including 200% zoom,
  screen-reader output, narrow layout, and Android system picker—remain pending.
- Sprint 4B camera/Live QR remains `PHYSICAL_DEVICE_GATE_PENDING` and was not
  modified during Sprint 4A.

# Result-experience runtime-review limitations

- URL Attack Anatomy is intentionally limited to Caution/High Risk results
  with trusted brand/domain mismatch or `@`-userinfo host-deception evidence.
  HTTP, length, encoding, shortener use, action words, or an IP host alone do
  not establish a sufficiently specific interaction pattern. No generated
  anatomy claims to know page contents or actual attacker intent.

# Sprint 5A Investigator 2.0 limitations

- Investigator 2.0 is deterministic-only, English-only reviewed educational
  composition. It is not a general chatbot and cannot answer unrelated
  questions.
- Custom questions are resolved through bounded reviewed intent phrases rather
  than general-language understanding. Related wording that does not match a
  supported phrase may be redirected to the suggested questions. The project
  owner accepted this limitation for the Sprint 5A checkpoint on 2026-08-23;
  it does not claim that arbitrary related questions are supported.
- The capability remains disabled by default and production-blocked pending
  separate activation review. No external AI provider is present or approved.
- Explanations are limited by the passive detector's recorded evidence and
  unavailable checks. Historical records that cannot be faithfully adapted use
  the existing static fallback or a typed unavailable limitation.
- No Investigator transcript is saved. Closing or replacing the current answer
  loses the interaction by design.
- The local TestClient p95 target is an engineering measurement, not a remote-
  network, concurrency, model-quality, or security-quality claim.
- Sprint 5A human checklist items 1, 2, 8, and 9 passed. Items 3–6 failed and
  item 7 partially failed; HR1 corrections are implemented but remain pending
  explicit re-review. The broader accessibility matrix remains pending.
- Unsupported screenshot languages are not semantically interpreted. A result
  may now be partial when an independently detected domain can be analyzed, but
  that URL component does not establish what the surrounding words mean or
  that the destination is safe.
- Delivery evidence is a bounded deterministic phrase/action relationship. It
  improves reviewed delivery-scam coverage but is not a comprehensive natural-
  language or sender-authentication model.
- Several frozen Sprint 3 research CLI scripts retain pre-existing Ruff
  formatting debt, and forced mypy discovery over tests/scripts exposes a
  duplicate test-module path. They are outside the runtime/HR1 maintained lint
  scope and were not modified. Backend production/tests, full ML, active Sprint
  5A scripts, Bandit, and repository audits pass.
- Sprint 4B remains `TECHNICALLY_QUALIFIED / PHYSICAL_DEVICE_GATE_PENDING`.

## Spot game clarity correction — 2026-10-04

- All twelve scenes have automated coverage; representative browser checks
  passed. Owner comprehension and visual acceptance remain pending. Native
  screen-reader approval is not implied by automated semantics checks.
- Web inline-text focus is not reliable in every accessibility mode; the
  optional standard-checkbox phrase list provides keyboard/large-target access.
- This preview supports session-only play with the API stopped; authenticated
  database persistence was not retested. Existing cross-game speed-star scoring
  and resize/unsaved-round reset issues remain for the separate closure pass.
- See `V2_GAMES_SPOT_CLARITY.md` for results, review steps and retained boundaries.

## Spot video follow-up — 2026-10-04

- The wrapped-pointer overlap is addressed without relying on interactive Web
  RichText semantics. Screen readers hear the complete message and use the
  standard-checkbox phrase list; native screen-reader human approval is pending.
- This focused game correction does not establish authenticated persistence,
  resolve unrelated cross-game limitations, or close human acceptance.
- Recording inspection used a temporary local-only decoder under `output/`;
  neither the recording nor extracted frames are included in the commit.

## Decision stories batch 2 — 2026-10-04

- Six expanded stories have authored two-decision branches (36 endings), not an
  open-ended world. Native vector illustration is not photorealistic animation.
- New scenes await owner comprehension/visual approval and native screen-reader
  review. Decorative screen labels have equivalent resizable story narration.
- This preview supports session-only play with the API stopped. Authenticated
  database persistence was not retested; the prior database gate remains open.
- Approved pilots, Spot the Red Flags, lessons, detector behavior, History Center
  and existing separately tracked cross-game limitations are unchanged.

## Character movement study — 2026-10-04

- Owner review rejected the decision-story body mechanics: crossed-foot walking,
  unnatural hands, and identity changes in an older pilot. The previous test pass
  did not establish acceptable animation quality. Story rollout remains on hold.
- `V2_CHARACTER_MOTION_STUDY.md` documents a separate one-character review build.
  It does not fix or replace the existing game renderers yet. Human approval of
  walking, posture, hands, phone extraction and continuity is still required.

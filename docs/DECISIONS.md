# Decisions

## Release-blocker closure — 2026-10-18

- Share the saved-result viewer between main History and Account, with loading,
  retry, readable labels, and owner-change protection; keep backend ownership and
  cookie/CSRF authorization intact.
- Expose game-message text to accessibility tools while retaining visible
  selectable text. Do not change game scoring or lesson content.
- Keep the archived Sprint 5B follow-up wire identity separate from later product
  question wording. Prove historical digest changes before updating the current
  product regression; preserve the frozen synthetic 173-case qualification.
- Export answers from the actual generated Knowledge Check, and verify canonical
  fixtures without writing them. No result-schema or detector-policy version is
  changed by the exporter repair.
- Upgrade only the audited affected dependencies/tooling. Require an explicit
  browser-test success receipt and isolated ports/database rather than relying
  on a command finishing or a previously compiled preview.


## Guided detector learning correction — 2026-10-14

- Remove Pattern to Notice from shared results; retain Attack Anatomy and backend
  evidence/grounding contracts unchanged.
- Render recognition advice, clue ranking, and clue definitions separately in
  Cyber Investigator. Preserve intent IDs, trusted context and all safety validators.
- Use exact evidence-to-lesson mappings before broad concepts (encoding, IDNs,
  shorteners, domain structure, payment, delivery, codes, impersonation, pressure).
- Add one reserved general-guidance Knowledge Check, server-selected and graded,
  with empty detection evidence IDs and visible teaching text. No fake evidence.
- Supersedes the previous manual editor. Report: `DETECTOR_GUIDED_LEARNING_REVIEW.md`.


## Detector clarity refinement — 2026-10-14

- Match the analyzer picker to the approved navy/cream/blue/yellow homepage.
- Replace the generic synthetic exercise with real existing-analyzer requests;
  preserve the original result, ownership, CSRF and explicit-save behavior.
- Name the guided explanation layer Cyber Investigator; remove its free-text UI
  without removing the compatible backend endpoint or enabling an external model.
- Select Knowledge Checks by an actually explained evidence ID, with a short
  recap and plausible alternatives. Unknown evidence gets no unrelated question.
- Use new `check_v2_` question IDs; retain historical records unchanged.
- Human acceptance of this refinement remains pending. See
  `DETECTOR_CLARITY_REVIEW.md` for checks and remaining limitations.


## Workstation redraw — 2026-10-09

- Use one recognizable landscape desktop workstation across library, study and
  support settings. Remove the ambiguous laptop branch, library icon plaque and
  floor plant; preserve the remaining approved room details and all motion.
- Keep message text in the accessible close-up and depict only inert interface
  shapes on the computer. Preserve the remote-pointer effect inside the display.
- This is an art-only revision: no catalog/version, answer, API or data changes.
  Verification details and human review: `V2_WORKSTATION_REDRAW.md`.

## Decision-story corrections — 2026-10-09

- Separate ensemble timing/poses into `ensemble_motion.dart`; retain the accepted
  phone rig and fixed cast palettes. Courtyard seating plants the feet and adds
  a bounded upper-body lean without detaching the phone from the hand.
- Keep a single skip/jump control across playback states, with reduced-motion
  support and exact-once governed terminal-ID scoring.
- Version the 24 simplified FAIL explanations as What Would You Do `1.2.1`.
  Preserve choices, answer keys, other games, historical records and V1. Update
  both snapshots, the pinned digest and only the V2 content-version allowlist.
- No next game or sprint begins until this visual correction receives review.
  Details: `V2_DECISION_STORIES_SCENE_CORRECTIONS.md`.

## Game expansion batch 1 — 2026-10-03

- Route ten catalog IDs to typed, native Flutter scenes with five distinct
  settings: phone, mail, browser, poster, and document. Keep the two approved
  Spot pilot renderers and their governed answers. No new packages or assets.
- Actual message/sender/address/document regions are the answer controls;
  feedback appears beside the original detail. Synthetic controls never send,
  navigate, download, collect secrets, or alter settings. Animations are silent,
  finite and optional; the parking poster is deliberately static.
- Version Spot content as `1.2.0`; keep all challenge IDs, answers, point rules,
  other game versions and catalog schema unchanged. Extend only the allowed
  game-definition version enum in V2 OpenAPI. V1 is unchanged.
- Preserve historical completion records; only matching current game versions
  mark a current game complete. Keep inspected scene state during scoring; the
  real browser exposed a parent transition remount that unit scenes missed.
- Stop after this batch for owner review. See `V2_GAMES_BATCH_1.md`.

## Learning closure — 2026-10-03

- Author the 17 remaining lesson presentations as typed, topic-specific Flutter
  plans/workshops. Share navigation and accessible feedback, not one mandatory
  teaching sequence. Keep their governed catalog questions and scoring IDs.
- Version these 17 lessons as `1.1.0`; retain approved pilots at `1.0.0`.
  Preserve old progress, but use only matching content versions for current
  completion and resume. Frontend merges distinguish activity ID plus version;
  backend resume recommendations also use the current version.
- Use the existing professional character renderer with one fixed Maya identity
  across lesson states. Actions may change; skin, hair, and clothing do not.
- No new packages, migrations, detectors, providers, services, research inputs,
  or History Center features are introduced. Human review is still a gate.

## Sprint 5 account and ownership decisions

- PostgreSQL is the sole persistence authority. There is no SQLite path.
- Sessions are server-side rows addressed by random opaque credentials. Web
  receives credentials only as HttpOnly cookies; native receives credentials
  only from explicit native response contracts.
- Web/native analysis routes share one detector endpoint safely: a supplied
  Authorization header is validated only as native and prevents cookie
  fallback; otherwise the validated Web cookie and session-bound CSRF rules
  apply.
- Passwords use Argon2id and exact input. The approved bounds are enforced in
  both Pydantic and the password service.
- Three nullable foreign keys plus PostgreSQL `num_nonnulls(...)=1` enforce the
  anonymous-temporary, authenticated-session-temporary, or saved-user state.
- Login does not transfer or save anonymous activity. The anonymous context is
  retained separately so the user can view a preview with no defaults and
  select rows explicitly.
- Knowledge Check submissions are recorded only for authenticated users after
  the server reconstructs and validates the evidence-grounded answer.
- `flutter_secure_storage` 10.3.1 is pinned for the Android credential adapter.
  Web conditionally compiles a non-storage implementation so bearer
  credentials cannot be introduced into browser storage.
- Account email delivery uses local Mailpit through a replaceable `MailProvider`.
  No production mail delivery claim is made.
- The Web E2E uses `localhost` consistently for Flutter and FastAPI so
  SameSite cookies are tested under a valid same-site development topology.

## Product and platform

- Internal identifier: `security_analyzer_v1`.
- Temporary display name: **Security Analyzer — Development Build**.
- Required V1 targets: Flutter Web and Android.
- V1 language: English.
- Accessibility target: WCAG 2.2 AA.

## Sprint 1 boundaries

- Pydantic is the authoritative API schema source.
- The OpenAPI snapshot and canonical JSON fixtures are committed.
- Dart DTOs are handwritten and parse enums exhaustively.
- The URL response comes from a deterministic development fixture provider.
- No PostgreSQL, ORM, migration, authentication, LLM provider, active
  inspection, external reputation service, or trained-model artifact is part of
  Sprint 1.

## Configuration

- Production rejects debug mode, the development predictor, active inspection,
  screenshot analysis, and wildcard CORS.
- Authentication/session secrets are required in production only when
  `ENABLE_ACCOUNT_SYSTEM=true`.
- No production secret receives a committed default or generated placeholder.

## Sprint 5 local services

- Verified host tools: Docker Desktop 4.84.0.234817, Docker Engine/client
  29.6.2, Docker Compose 5.3.1, and WSL 2.7.10 using Linux/amd64 containers.
- The Docker Desktop installer SHA-256 was
  `fe54164c1ceb9e2004137e22e4013826baccf2352c1cedb27e8daa8e56230dd7`
  and its Authenticode signer was Docker Inc.
- `postgres:17.10-bookworm` resolved to registry digest
  `sha256:4f736ae292687621d4dbe0d499ffd024a36bd2ee7d8ca6f2ccd4c800f047b394`.
- `axllent/mailpit:v1.30.6` resolved to registry digest
  `sha256:7f33095f80e901f6ad08028f06ca284aa58fe84942be5496008d041d3b9f4d4d`.
- PostgreSQL is the only Sprint 5 application and integration database; no
  SQLite fallback is permitted.
- Docker Compose owns only PostgreSQL, Mailpit, their private network, and two
  explicitly named local volumes. It mounts no repository directory.
- Public image pulls use an isolated credential-free Docker CLI config. Exact
  version tags, recorded registry digests, localhost bindings, and health checks
  form the local service integrity boundary.
- Mailpit is local development mail capture only and is not a production mail
  delivery provider.

## Build integrity

- The Gradle wrapper scripts and JAR are versioned so Android builds work from
  a clean checkout.
- Gradle 9.1.0 uses the complete-distribution SHA-256
  `b84e04fa845fecba48551f425957641074fcc00a88a84d2aae5808743b35fc85`.
- The versioned wrapper JAR must retain Gradle's published SHA-256
  `76805e32c009c0cf0dd5d206bddc9fb22ea42e84db904b764f3047de095493f3`.

## Result semantics

- A complete Sprint 1 fixture result is complete for the explicitly promised
  fixture pipeline, not a real phishing classification.
- Failed or rejected input has no fabricated risk or confidence.
- Unsupported active inspection does not make a successful passive-only result
  partial.

## Sprint 2 URL normalization

- `urllib.parse` performs structural splitting, `idna` performs strict hostname
  normalization, and `tldextract` performs registered-domain extraction.
- `tldextract` is constructed with `suffix_list_urls=()` and no cache path, so
  analysis cannot download a newer Public Suffix List at runtime.
- User-information values are discarded after presence flags are extracted.
  They are never copied into the normalized URL object, evidence, or logs.
- Lexical feature schema `url-lexical-1.0.0` contains counts, booleans, matched
  reviewed tokens, and domain metadata. It excludes raw query values and
  user-information values.
- Shortener detection uses an exact local registered-domain set and never
  expands a destination.
- Brand mismatch detection is limited to exact brand tokens in hostname labels
  and a small reviewed local official-domain registry. It is supporting
  evidence with explicit uncertainty, not proof of impersonation.
- The Sprint 2 development predictor is an explicit named decision table. It
  emits an ordinal band and triggered rule IDs, not a probability or a claimed
  trained score.
- The development calibrator maps the ordinal band to the approved public risk
  enum. It is labeled as a placeholder and is not statistical calibration.
- Confidence describes signal reliability and check coverage. It never receives
  the calibrated risk value and cannot change classification.
- A passive result is `complete` when every configured passive component ran,
  while active, DNS, redirect, certificate, age, and reputation checks remain
  explicitly unavailable.

## Sprint 2 results experience

- Risk and confidence are rendered in separate status cards because they answer
  different questions and must not visually imply that one determines the
  other.
- Low Risk results include an explicit reminder that low observed risk is not a
  guarantee of safety.
- Suspicious and protective evidence use the same structured evidence model,
  including importance, reliability, source category, safe observed values,
  and the related learning concept.
- The result identifies passive-only scope, analysis finality, unavailable
  checks, and development predictor status without making suspicious URLs
  clickable.

## Sprint 3 QR dependencies

- The authoritative QR decode path is backend-side Pillow `12.3.0` for bounded
  PNG/JPEG validation followed by `zxing-cpp` `3.1.0` restricted to QR symbols.
- Pillow uses the MIT-CMU license. ZXing-C++ uses Apache-2.0. Both versions are
  exact pins in `backend/requirements.lock` and must pass the dependency audit
  plus the malformed-image regression suite before any upgrade is accepted.
- ZXing-C++ is a native C++ library delivered as a reproducible CPython 3.12
  wheel on the verified Windows development platform and as manylinux wheels
  for the intended backend deployment boundary. Unsupported platforms must
  fail installation rather than silently build an unreviewed binary.
- OpenCV was rejected because its broad computer-vision/codec surface and much
  larger binary distribution are unnecessary for QR-only V1. `pyzbar` was
  rejected because it relies on separately managed ZBar libraries outside
  Windows and its current package release is substantially older.
- Flutter uses the Flutter-published `image_picker` `1.2.3` package for Web
  upload and Android system image selection. Its resolved transitive packages
  and integrity hashes are recorded in `frontend/pubspec.lock`.
- The installed `image_picker` notice is BSD 3-Clause with an Apache-2.0 notice
  for its bundled `aFileChooser` component. The package declares Android, iOS,
  Linux, macOS, Web, and Windows implementations; this app verifies Web and
  compiles Android in Sprint 3, while iOS and desktop remain untested.
- `frontend/pubspec.lock` pins `image_picker` `1.2.3` with SHA-256
  `d8402284df184bc05f4a2210c6c23983b0720f4cd87cbd05c5390a78af602667`.
  The Python lock pins exact versions but not wheel hashes, so dependency
  upgrades require provenance review and the full malformed-image regression
  and vulnerability gates.
- Live app-controlled camera capture is postponed. This avoids a second decode
  authority, Web CDN decoder fallback, additional permissions, and app-created
  temporary camera files in Sprint 3.

## Sprint 3 bounded inputs

- QR requests use a typed JSON/base64 envelope rather than multipart upload so
  FastAPI does not spool an uploaded file to disk.
- Decoded images are limited to PNG/JPEG, 5 MiB, 4,096 pixels on either axis,
  and 16 million total pixels. Exactly one QR symbol is supported.
- Message bodies are limited to 20,000 characters. At most ten unique URL
  candidates are analyzed in normalized first-occurrence order.
- The bounded message scanner recognizes explicit HTTP, explicit HTTPS, and
  `www.` candidates only. It scans left-to-right without backtracking regex,
  normalizes internally with the existing URL normalizer, deduplicates by that
  normalized value, and retains the first occurrence.
- Email-address domains are excluded by the left-boundary rule. Bare-domain
  extraction is deferred rather than implying complete link discovery.
- Duplicate occurrences count toward `detected_count` but not `unique_count` or
  the ten-URL analysis limit. Excess unique candidates are reported as skipped.

## Sprint 3 message policy

- Message risk uses `development-message-decision-table-1.0.0`, a named
  deterministic placeholder rather than a trained or probabilistic model.
- A High Risk nested URL remains High Risk for the message. Sensitive requests
  combined with manipulation or a reviewed organization/domain mismatch are
  also High Risk. A sensitive request, Caution URL, reviewed mismatch, or two
  bounded indicators produces Caution; otherwise the result is Low Risk.
- Confidence is calculated without receiving risk. It is Moderate only when
  specific sensitive/threat/secrecy/domain-mismatch evidence or a Caution/High
  URL observation exists, Low for weak text evidence, and Low when any selected
  link failed or an excess link was skipped.
- Protective observations are deliberately weak. They may coexist with
  suspicious evidence and never erase a High Risk URL or sensitive request.
- Organization/domain alignment is evaluated only for the small reviewed local
  Apple, Google, Microsoft, and PayPal mapping already used by URL analysis.
  It does not authenticate a sender.
- User context is appended by the result builder only after technical risk and
  confidence are complete. It can add verification guidance but cannot lower
  risk, alter evidence, or enter a technical feature vector.

## Sprint 3 Flutter input lifecycle

- One responsive workspace owns URL, QR, and message navigation; each analyzer
  remains a separate feature with presentation, controller, data, and domain
  boundaries.
- A shared typed HTTP client owns JSON/error-envelope behavior. Feature
  gateways own endpoint payloads and exhaustive feature response parsing.
- QR selection uses `image_picker` gallery/system selection only. The app reads
  bytes into memory, shows a local preview, submits base64, then best-effort
  overwrites and releases its byte buffer whether analysis succeeds or fails.
- Email/SMS form controllers are the only UI holders of raw message text and
  optional metadata. They are cleared immediately after a successful result or
  when the feature page is left and disposed.
- Email/SMS optional context is limited in the Flutter UI to sender recognition
  and whether the message was expected. The form does not ask users to restate
  the sender's claim or requested action, and it omits an ambiguous free-text
  source prompt. Compatible backend fields remain available to existing typed
  clients and the separate QR context flow.
- Nested QR/message URL results reuse the direct URL Results component. The UI
  does not construct clickable links from submitted or decoded content.

## Sprint 3 browser verification

- The Web critical-flow runner uses Flutter Drive's headless `web-server`
  target on the allowlisted port with ChromeDriver. This is the supported path
  that does not require a browser debug extension.
- The runner injects the base64 form of the checked-in safe QR PNG as a test
  compile-time value. Production code receives only the picker abstraction and
  contains no hidden sample-selection path.
- Each subprocess has a bounded wait, captured output, and Windows process-tree
  cleanup so a failed browser connection cannot leave local listeners running.

## Sprint 4 temporary analysis ownership

- Temporary ownership uses a server-issued 32-byte URL-safe random token in a
  dedicated header because the existing shared Dart HTTP client can retain and
  return it consistently on Web and Android without persistent platform
  storage. Full cookie or account-session architecture remains Sprint 5 scope.
- Only a SHA-256 owner digest is retained. Comparison is constant-time, and
  missing, invalid, expired, evicted, restarted, and cross-session lookups have
  one indistinguishable absence result.
- Stored values are serialized `TrustedAnalysisSnapshot` objects built from an
  explicit allowlist. Evidence observed values, context text, nested message
  URLs, message bodies, QR bytes, and decoded QR payloads are excluded.
- References have fixed 30-minute expiry, deterministic FIFO capacity eviction,
  a 1,000-entry default capacity, and a 256 KiB minimized-snapshot ceiling.
  Retrieval reparses stored bytes so caller mutation cannot change the retained
  snapshot. A process-local reentrant lock protects cleanup, reads, and writes.

## Sprint 4 educational catalog

- The deterministic catalog is application-owned, versioned Python data
  validated into frozen Pydantic definitions at startup. It is not downloaded,
  model-generated, or coupled to detector scoring.
- Catalog version `education-catalog-1.0.0` defines every supported educational
  concept and exactly the six approved V1 Learn topics. Each concept owns its
  explanation, why-it-matters text, safe action, eligible evidence categories,
  deterministic quiz template, correct answer, distractors, answer explanation,
  priority, and Learn-topic reference.
- Validation rejects duplicate concepts or topics, unknown/missing references,
  orphaned concepts, empty evidence-category eligibility, invalid or duplicate
  answers, fewer than three options, unsupported versions, markdown links,
  URL schemes, `www.` links, and non-documentation domains in examples.
- QR content classification creates one minimized informational evidence item
  with concept `qr_code_risks`. It contains only the fact that one code was
  decoded and classified; the decoded payload remains absent.

## Sprint 4 deterministic Investigator

- The baseline Investigator is a deterministic renderer over a minimized,
  server-trusted snapshot and the validated education catalog. It is useful
  when no external provider is configured and is also the fallback authority
  for later provider failures.
- Detector risk, confidence, recommended action, and version metadata are
  copied into the response; the Investigator has no interface for changing
  classification or calibration.
- Reports keep risk and confidence in separate sections, explicitly list
  uncertainty and unavailable checks, and cap displayed evidence to keep the
  explanation understandable on small screens.
- Catalog eligibility is enforced at report construction. A concept/category
  mismatch is an application configuration error, not content that should be
  silently explained under the wrong lesson.
- `Low Risk` wording explicitly denies a safety or legitimacy guarantee, and
  non-URL QR content receives neither a fabricated risk nor confidence value.

## Sprint 4 provider grounding and fallback

- The optional provider receives a minimized selection payload containing only
  input type, unchanged risk/confidence enums, claim IDs, section enums,
  evidence/uncertainty IDs, concept IDs, action ID, and schema/catalog versions.
  It receives no report prose, raw submission, destination, analysis ID,
  session ID, unavailable-check prose, or recommended-action prose.
- Provider output is a strict claim-selection schema with no arbitrary finding,
  safety, or action text. The final narrative always comes from the
  deterministic server renderer.
- A grounded output must preserve detector risk, confidence, action ID, exact
  evidence and uncertainty references, and all required report sections.
- Timeout and typed temporary unavailability receive at most one retry.
  Unexpected exceptions, malformed output, grounding failures, and unsafe
  claims immediately use deterministic fallback with a typed public category.
- Sprint 4 defines and tests this boundary but integrates no real external LLM
  provider and stores no provider secret.

## Sprint 4 Knowledge Check and Today You Learned selection

- A Knowledge Check is selected from actual non-user evidence. Suspicious,
  informational, and protective groups are considered in that order; catalog
  priority and stable result order resolve ties.
- One selected concept supplies the question, three or four options, correct
  answer, and answer explanation. The response cites every eligible evidence
  ID for that concept, capped at 20.
- If no eligible non-user evidence exists, check creation returns the typed
  `no_check_available` shape without inventing a question. Today You Learned
  fails closed rather than fabricating a concept; all current successful
  analyzers provide at least one eligible technical or QR-classification item.
- Answer evaluation reconstructs the authoritative check from the snapshot and
  catalog. Unknown check IDs or answer IDs are rejected, and the client cannot
  submit answer authority.
- Today You Learned selects at most three distinct concepts only from evidence
  already selected for the explanation: up to three suspicious items, or when
  none exist, one informational item, or when neither exists, one protective
  item. It never backfills unused slots from a lower evidence tier and uses
  only catalog-controlled takeaway and safe-habit text. This refinement was
  approved during V2 Sprint 2 human review after protective evidence caused
  unrelated warning-topic lessons to appear in a Caution SMS recap.

## Sprint 4 education API and caching

- Investigator generation uses POST because a future configured provider may
  perform bounded generation work; Knowledge Check and Today retrieval use GET,
  and answer evaluation uses POST with the two-field body.
- All analysis-derived routes resolve the analysis ID and temporary-session
  header through one ownership dependency. Absence for any reason uses one 404
  contract to avoid an existence oracle.
- Private education responses use `private, no-store, max-age=0`, legacy
  `Pragma: no-cache`, and `Vary: X-QuishGuard-Temporary-Session` on successes
  and typed errors.
- Static Learn content uses `public, max-age=3600`; a missing topic uses
  `public, max-age=60`. It does not read or vary on temporary-session state.
- Request logs preserve the stable route template but redact every dynamic
  analysis-reference segment before formatting.

## Sprint 4 Flutter Investigator and Knowledge Check

- The Investigator is a guided report opened from a result card, not an open
  chat surface. The client has no free-text prompt field and cannot submit
  evidence, risk, confidence, explanations, or a proposed correct answer.
- One controller loads the Investigator, Knowledge Check, and Today You Learned
  contracts together for a consistent evidence snapshot. A failed or expired
  temporary lookup presents a calm retry state without exposing whether the
  reference belonged to another session.
- The temporary-session token remains only in the shared API client's memory.
  URL, QR, and message result pages inject the same typed education gateway;
  QR and message education calls use the outer result's analysis reference.
- The answer action sends exactly `check_id` and `selected_answer_id`. The
  backend remains authoritative for correctness and explanatory feedback.
- The UI honors reduced-motion preference, keeps risk and confidence visually
  separate, exposes selected answer semantics, and avoids clickable suspicious
  destinations and fear-based fallback language.

## Sprint 4 public Learn client

- Public Learn uses a separate `LearnGateway` and a dedicated public GET method
  that never sends the temporary-session header. This maintains the backend's
  public-cache boundary and avoids sharing an analysis-session bearer token
  where it is unnecessary.
- The six-topic catalog is presented as short lessons with examples, warning
  signs, safer actions, and optional catalog-defined practice. Practice is
  evaluated locally because the complete item is intentionally public; V1 does
  not pretend anonymous practice is persisted progress.
- The Learn destination is available before account creation. Its layout is a
  list-to-detail flow on narrow displays and a split view on wide displays.

## Sprint 6 Path B decisions

- Use the neutral permanent namespace `security_analyzer_v1_ml`; do not introduce
  `quishguard_ml` or propagate an undecided public name into new identifiers.
- Treat the backend URL normalizer/extractor/vector builder as the authoritative
  feature implementation. The ML package reuses it and canonical fixtures prove
  parity; feature semantics are not reimplemented.
- Harden `url-lexical-1.0.0` validation without changing semantics. Any future
  name/order/count/type/encoding/missing-value/normalization or semantic mapping
  change requires a new schema version and compatibility review.
- Keep four deterministic relationship-aware splits. Training, validation,
  calibration, and final test have distinct typed APIs; final-test use requires
  an explicit switch and one-time run state.
- Use validation F1 with a predeclared transparent-candidate tie order only to
  exercise selection mechanics. Fixed risk thresholds are declared before the
  final test and are not optimized on its labels.
- Package only transparent logistic parameters as canonical JSON. Reject
  executable formats and keep scientific dependencies out of the normal backend
  lock.
- Hardcode Path B artifacts to `research_only`. No Boolean, CLI switch, or
  ordinary config can assert human production approval.
- Keep deterministic evidence authoritative. Logistic coefficient terms are
  bounded internal diagnostics and never causal or Flutter-visible.
- Separate configured experiment timestamps from operational run state so two
  clean same-environment runs can produce byte-identical scientific content.

## Sprint 7 release and supply-chain decisions

- Use `1.0.0rc1` for Python package metadata, `1.0.0-rc.1` for FastAPI/display
  metadata, and `1.0.0-rc.1+1` for Flutter. Preserve every API, feature,
  preprocessing, policy, calibration, decoder, and artifact schema version.
- Retain readable PostgreSQL/Mailpit tags while pinning their locally reviewed
  immutable repository digests in Compose.
- Do not introduce an unreviewed hash-lock generator or an incomplete
  Windows-only hash set during feature freeze. Retain exact versions and record
  the bounded low residual alongside advisory, license, clean-install, and
  integrity checks.
- Continue to reject executable model formats; only bounded canonical JSON is
  loadable, and no research artifact can start production.
- Treat the human accessibility/manual acceptance matrix as a real release
  gate. Automated semantics and browser-flow tests support but never replace a
  named screen-reader, keyboard, focus, zoom, and critical-flow review.
- Prefer the research-qualified `v1.0.0-rc.1` prerelease after all gates pass.
  Do not create a stable `v1.0.0` while the predictor remains a development
  placeholder and empirical model approval is absent.
- Pin the governed synthetic JSONL fixture to LF in `.gitattributes`. Its
  manifest intentionally hashes exact bytes, so platform line-ending
  conversion must not silently change the approved input.

## Human-review pre-RC decisions

- Keep the provider-neutral email-verification service and routes dormant, but
  issue no verification token during registration and expose no verification
  control in V1 Flutter. Password reset remains visible and separate.
- Preserve enumeration resistance by using the same account-ready registration
  response for new and existing normalized addresses. Do not auto-login after
  registration.
- Version the password/onboarding contract as account schema `1.1.0`, the
  revised learning content as `education-catalog-1.2.0`, and its deterministic
  renderer as `deterministic-investigator-1.2.0`. The route prefix remains
  `/api/v1`.
- Centralize yellow roles in `AppColors` and keep color semantics stable: blue
  for primary actions/navigation, green for Low/protective, pink for AI,
  yellow for Caution/learning/selection/focus/uncertainty, and coral for High.
- Keep human accessibility and manual acceptance open. Do not create the RC tag
  based on automated implementation evidence.

## V1 release-finalization decisions

- Record the project owner's explicit 2026-08-02 final human approval as closing
  every required manual-acceptance and accessibility row, including explicit
  acceptance of the minimized evidence record without screenshots or an exact
  assistive-technology version.
- Finalize application/package metadata as `1.0.0` (`1.0.0+1` for Flutter) and
  create the immutable annotated `v1.0.0` tag only after the complete working-
  repository and isolated-copy gates pass.
- The stable semantic version identifies the approved educational codebase; it
  does not supersede the Development V1 / Research Demonstration classification
  or approve the deterministic predictor, research artifacts, active
  inspection, external AI, production mail, release-signed Android packaging,
  or public production deployment.
- Preserve `/api/v1`, all result/feature/preprocessing/policy/calibration/
  decoder/artifact schema versions, Alembic history, and saved historical
  metadata during finalization.

## V2 Sprint 0 decisions

- Create `codex/v2-development` directly from immutable release commit
  `cf2c5ea716eac4341a9c382b0a95c600369c5d3c`. Never move, replace, delete, or
  recreate `v1.0.0`.
- Keep permanent public naming unresolved and retain stable neutral internal
  identifiers. Use `Security Analyzer — V2 Development Build` only when the
  first approved V2 runtime work begins; require a Sprint 1 naming checkpoint
  before final brand assets or domains.
- Hide Screenshot in normal builds while its backend capability is disabled.
  Permit only an explicitly marked, disabled, non-interactive card in an
  internal preview profile before Sprint 4.
- Persist only onboarding and presentational accessibility preferences for
  signed-out users. Analysis and learning history remain session-only without
  a later explicit opt-in approval.
- Target public production V2, but prohibit stable `v2.0.0` without approved
  empirical detection and every required production, human, security, privacy,
  backup, monitoring, and accessibility gate.
- Preserve V1 endpoints/snapshots/fixtures and use `/api/v2` only for breaking
  or substantively new contracts. Add a semantic V1 compatibility gate before
  V2 contract work is accepted.
- Use additive Alembic revisions after `410d5679314f`; never edit that migration
  or reset/recalculate V1 data.
- Treat backend capability/configuration as authoritative. Flutter flags may
  control presentation but cannot authorize access or make a disabled service
  available.
- Split Sprints 3, 4, 6, and 8 into the approval-gated subdivisions recorded in
  `V2_ROADMAP.md`; do not execute a multi-month feature area in one run.
- Extend the V1 monorepo and service boundaries. Replace only the development
  predictor and development-only operational adapters after their own approval
  gates; do not rewrite working analyzers/accounts/ownership from scratch.

## V2 Sprint 2 decisions

- Add `POST /api/v2/analyses/{analysis_id}/result-experience` because the
  substantively new Attack Anatomy, provenance, safer-example, composition
  policy, and duplication-governance shape cannot be expressed safely through
  the frozen V1 education contract.
- The initial automated gate used `result-experience-2.0.0` and
  `result-composition-policy-2.0.0`. Human review approved the additive
  `potential_outcome` category and deterministic attacker-psychology policy,
  so the current response schema is `2.1.0`. The evidence-grounded Low Risk
    pattern-mismatch explanation is a compatible composition-policy correction.
    The same-concept teaching-card consolidation is another compatible
    composition-policy correction, so the current policy version is `2.1.2`.
    Immediate action wording remains
  `immediate-action-wording-1.0.0`; all
  detector/model/feature/policy and historical versions remain unchanged.
- Keep the POST logically idempotent, non-persistent, private/no-store, and
  retryable. Reuse the existing opaque ownership lookup and omit the analysis
  reference from the response body.
- Separate immutable detector Layer A from optional composition Layer B. A
  composition timeout, expiry, authorization error, grounding failure, or
  malformed result never hides or changes Layer A.
- Select Primary Reason deterministically by severity/importance and stable
  evidence-ID tie breaking. User context cannot win this selection. With no
  suspicious evidence, use a neutral reason while preserving uncertainty and
  never claiming safety.
- Allow Attack Anatomy and Strategy only when grounded. Require evidence IDs
  and explicit Observed/Inference text. Present Anatomy as an optional,
  expandable, unnumbered clue board with deterministic reading order. The
  composer does not generate a Defense item because Next Steps exclusively
  owns user actions; retain the `defense` enum only for V2 schema compatibility.
  For a grounded requested action, use reviewed action-type content to produce
  Opening Move, Possible Goal, and If It Worked, all labeled Inference and all
  citing the same trusted action and evidence. Frame the section as a defensive
  what-if, place the no-identity/no-mind-reading limitation after the clue
  content, and keep titles conditional when intent is unsupported.
- For scored Low Risk URL, QR URL, email, and SMS results, use only actual
  protective evidence to provide `Pattern to Notice` with a reviewed `Why it
  didn't match here` explanation. This explanation identifies one specific
  pattern the checks did not observe and repeats that the observation does not
  verify legitimacy or safety. It does not enter detection, recalculate risk,
  or infer attacker identity or intent.
- Use only catalog-authored `synthetic: true` Safer Examples and always display
  the approved non-legitimacy disclaimer.
- Enforce sentence-level cross-section duplication governance with narrow
  exceptions for required risk/confidence definitions, model disclosure,
  disclaimer text, and essential safety language.
- Scope Web session cookies to `/api`, expiring the legacy `/api/v1` cookie on
  issuance and clearing both paths on logout/deletion, so security controls
  apply consistently to current and future API versions.

## V2 Sprint 3A decisions

- Keep UCI PhiUSIIL `CONDITIONALLY_APPROVABLE` and the leading first URL
  candidate, but do not download it until provenance, source-shortcut,
  duplicate/domain concentration, private path/query, and component-rights
  review is explicitly approved.
- Keep every supplied PhiUSIIL webpage/source-code/derived feature out of the
  experiment. Re-extract only unchanged `url-lexical-1.0.0` values from raw
  URLs; any semantic change creates a new feature-schema version.
- No message corpus is approved as primary. Treat the 2022 Mishra/Soni
  ham/spam/smishing corpus as the leading conditional candidate and UCI SMS
  Spam as auxiliary only. Never equate spam with phishing.
- Keep OpenPhish research-only, PhishTank on rights-clarification hold, and
  Tranco auxiliary; public availability does not establish derivative-model or
  production rights, and rank-list membership does not establish benignness.
- Use versioned source label adapters with `phishing_verified`,
  `legitimate_reference`, separate spam, and ambiguous/quarantined states.
  Never turn absence from a threat feed into a benign label.
- Build exact/normalized/domain/campaign/template/near-duplicate/source
  connected components and keep each component in one of train, validation,
  calibration, or final test. Report rows and independent groups.
- Treat row-random results only as a leakage-inflation diagnostic. Temporal
  robustness is unestablished without reliable dated sources.
- Preserve `message-text-privacy-1.0.0-draft` as documentation until Sprint 3B
  approval. Placeholder categories retain signal presence while literal
  private values stay out of learned text.
- Keep numerical artifact thresholds provisional until approved dataset and
  group support are known. Freeze them before final-test unsealing; the final
  test never selects its own gate.
- Prefer the simplest candidate that satisfies the eventual multi-criterion
  safety/generalization gate. Learned diagnostics never replace deterministic
  user-facing evidence.
- Separate pipeline correctness, empirical benchmark performance, product
  detector behavior, and public production readiness in every claim.

## V2 Sprint 3B-URL decisions

- Approve only the official UCI PhiUSIIL archive for this local URL research
  run; keep LegitPhish and every message corpus undownloaded.
- Generate safe record IDs from source row position and read only `URL` and
  `label`; ignore every supplied UCI engineered/content feature.
- Retain no raw URL in processed storage and quarantine privacy patterns before
  application-compatible feature extraction.
- Treat template/source-format duplication as diagnostics, and connect
  near-duplicate rows only with the frozen structural anchors plus bounded
  SimHash. Reject the initial over-broad graph.
- Quarantine every mixed-label connected group; never majority-vote labels.
- Separate final-test features and labels, reject final-test access from
  supervised loaders, and require matching human approval plus a one-use global
  registry for any future unseal.
- Name the ordinary depth-8/leaf-500 tree only as a conditional research
  comparison under the simpler-model rule. Scheme/TLD/domain shortcut evidence
  blocks artifact approval despite provisional validation goals being met.
- Propose, but do not freeze, recall/FPR gates of 0.90/0.01 with 95% group
  interval bounds of 0.88/0.02. Shortcut resolution is a prerequisite.
- Keep the deterministic development predictor and all product behavior
  unchanged.

## V2 Sprint 3B-URL-R decision

Outcome B is recorded: shortcut control causes a substantial performance drop,
while some lexical ranking signal remains. Model selection stays suspended,
numerical gates stay unfrozen, both final sets stay sealed, and no artifact or
product change is authorized. The next proposed step is a separately approved
independent source-shift evaluation. See
`SPRINT_3B_URL_R_REMEDIATION_REPORT.md`.

## V2 Sprint 3B-URL-X0 decision

- Pin PhreshPhish v1.0.1 to revision
  `eabec4b7a66324b79cc8a0ad856d1731dc26fe1a`; never use moving `main`.
- Resolve counts with pinned footers and label pages only; record 76,800 test
  phish rows while retaining the published 76,876 discrepancy.
- Keep PyArrow 25.0.0 research-only and require sparse, allowlisted, exact-range
  transport that fails closed on full or malformed responses.
- Keep `sha256` opaque, `target` out of prediction, temporal scoring
  unapproved, and rights limited to private anti-phishing research.
- Keep full acquisition, all scoring/unsealing, gates, artifacts, product
  behavior, message modelling, and Sprint 3C blocked.

## V2 Sprint 3B-URL-X1 decisions

- Consume only the pinned official PhreshPhish TEST projection under the X1
  protocol committed before access; never acquire HTML or contact submitted
  destinations.
- Apply the frozen privacy quarantine before scoring and retain only safe
  aggregate evidence. Raw URLs, quarantined values, and row-level predictions
  are not persisted.
- Treat all four `C_POOR` outcomes as scientific evidence against standalone
  use of the current 26-feature classifiers. Do not select a winner, alter a
  threshold, freeze a release gate, package an artifact, or change the product.
- Mark PhreshPhish consumed for model-development decisions. Any changed model
  requires a new untouched evaluation source; PhreshPhish cannot be reused to
  claim independent confirmation.
- Keep both PhiUSIIL final tests sealed and require new approval before
  retraining, schema revision, pooled training, artifact work, or Sprint 3C.

## V2 Sprint 3B-URL-X2A decisions

- Acquire only the pinned official PhreshPhish TRAIN projection through the
  exact sparse transport. Retain zero HTML/cache/raw URL data and keep TEST
  permanently excluded.
- Freeze `url-text-normalized-1.0.0` as the shared private research transform
  without changing `url-lexical-1.0.0`, any API schema, or product behavior.
- Carry both domain-preserving and registered-domain-masked text through all
  three suffix ablations. Treat masked performance as a required
  generalization diagnostic and suffix identity as a shortcut diagnostic.
- Use exact/normalized identity, bounded redacted templates, bounded
  near-duplicates, and cautious label-homogeneous domain groups for hard split
  isolation. Quarantine mixed-label hard components in full.
- Keep 537,859 usable rows in source-aware 70/15/15 train/validation/
  calibration partitions. Create no final test and use source only as a future
  diagnostic target, never as a phishing-classifier feature.
- Select 2^20 hashing buckets for X2B under the predeclared lowest-worst-
  collision rule. This is representation sizing, not model selection.
- Preserve provisional Role B: a future empirical URL model may be one signal
  alongside independently generated deterministic evidence. X2A does not make
  that role permanent and trains no model.

## V2 Sprint 3B-URL-X2B decisions

- Keep B1/source-class-balanced only as a development candidate; no artifact,
  threshold, model binary, or product integration is approved.
- Recommend Role B, not Role A, because pooled performance is strong but
  source-only transfer, domain masking, calibration-by-source, and singleton
  domain results retain meaningful instability.
- Recommend governance review of untouched LegitPhish v2 before any one-time
  external score. Do not acquire it without a new approval.
- Use the proposed numerical gates in `SPRINT_3B_URL_X2B_REPORT.md` only as the
  next governance freeze proposal, not as already approved production gates.
# Sprint 3C-A dark-integration decisions

- Canonical empirical URL preprocessing is backend-owned pure Python and is
  re-exported by ML, preserving one semantic implementation and a one-way
  runtime dependency.
- `url-character-hashing-1.0.0` exactly reproduces the X2B scikit-learn
  character 3–5 gram representation with 2^20 buckets, MurmurHash3 seed 0,
  non-alternating contributions, duplicate accumulation, L2 normalization,
  sorted sparse indices, and float32 values.
- `role-b-research-policy-1.0.0` is approved only for discarded dark research
  decisions. It cannot lower deterministic risk, increase confidence, or
  change evidence.
- The only 3C-A model format is locally authored, synthetic, research-only,
  fixed-layout, non-executable data. No artifact is committed and no route can
  convert research approval into production approval.
- Production rejects empirical enablement during typed-settings validation,
  before the artifact root or manifest can be opened.

# Sprint 3C-B1M-R reconstruction decisions

- Treat the committed X2B implementation as authoritative where its prose
  differs: B1 thresholding and calibration both use positive-class
  `predict_proba` output, not a decision margin or probability logit.
- Replace ambiguous internal `score` naming with linear decision score,
  uncalibrated probability, and calibrated probability. Keep all three private.
- Version the research package to manifest/model/calibration schema 2.0.0 and
  reject schema 1.0.0 rather than changing its meaning in place.
- Allowlist only native float32 B1 coefficients/intercept and native float64
  calibrator parameters. Casting and quantization are forbidden.
- Describe any future B1 output only as a deterministic reconstruction of the
  frozen X2B B1 training protocol. Byte identity may be claimed only between
  future Run A and Run B, never against the unretained original estimator.
- Freeze exact estimator constructors with every effective scikit-learn 1.9.0
  parameter, source hashes, reconstruction interpreter build/hash, dataset
  integrity, expected schema, weights, threshold, metrics, and tolerances.
- Require a committed protocol before any private SQLite row query. The first
  permitted query phase is read-only/query-only schema, metadata, and aggregate
  count verification; training fields still require separate B1M approval.

# Sprint 3C-B1M materialization decisions

- Materialize only B1 from the frozen protocol using two independent Python
  processes and require byte identity for every artifact file and the private
  parity reference before accepting either run.
- Keep the canonical five-file B1 package and its parity evidence private and
  ignored. Commit implementation, tests, aggregate identities, and limitations
  only; never commit coefficients, row predictions, or private representations.
- Reproduce scikit-learn's float32 sparse accumulation and native float32
  sigmoid semantics in the strict runtime scorer. Float64 accumulation is not
  an acceptable approximation because it can break exact parity near a frozen
  threshold.
- Keep B1 dark and Role B research-only. Successful reconstruction does not
  enable a route, alter a result, or relax production configuration rejection.
- Retain the private development database, canonical B1 artifact, parity
  evidence, and B1M run evidence through the existing 2026-09-10 deadline, as
  explicitly selected by the project owner on 2026-08-15. This decision does
  not authorize distribution, activation, new analysis, or extended retention.

# Sprint 3C-B shadow-evaluation decisions

- Freeze and commit the protocol/corpus, then the tested runner, before the
  single observed stream. Do not tune after observation.
- Keep the runner offline-only with no route, Flutter, startup, production, or
  destination-contact path.
- Limit private deterministic claims to semantics encoded in the frozen vector.
- Treat the validation partition as development, not independent, evidence.
- Accept `ROLE_B_SHADOW_POLICY_FAIL`; do not revise the policy in place.
- Correct the initial checker from aggregates only: calibration-partition
  targets are not validation-partition expectations.

# Sprint 3 closure decisions

- Close Sprint 3 as a research and engineering success with
  `role-b-research-policy-1.0.0` failed for product integration.
- Keep B1 classified as a private, dark, Level-1 `research_only` model; do not
  conflate aggregation-policy failure with absence of model research value.
- Perform no post-result threshold, calibration, training, preprocessing,
  source-weight, exception, or in-place policy change.
- Keep the deterministic development predictor authoritative for every public
  result and educational/persistence consumer.
- Preserve the reusable empirical infrastructure and production rejection.
- Retain private X2B/B1 evidence only through the existing 2026-09-10 human
  deadline decision; closure neither deletes nor extends it.
- Make Sprint 4 — Screenshot Analysis and Live QR the next planning checkpoint
  only. Sprint 4 must not depend on B1 activation.

# Sprint 4A-D3 and 4B-P feasibility decisions

- Classify the governed Linux/amd64 Tesseract source-build path as
  `TESSERACT_PACKAGING_PASS`; do not adopt or integrate it until a separately
  approved full Sprint 4A.
- Keep the Windows source-build path unselected because the current host has no
  governed compiler/CMake/Ninja/native dependency chain. Do not substitute
  another Windows binary bundle.
- Treat normalized runtime reproducibility as exact at the rootfs, executable,
  SBOM, and dependency-set levels. Do not claim byte-identical OCI envelopes,
  whose BuildKit creation/attestation metadata differs.
- Require current vulnerability and human redistribution/license review before
  permanent OCR adoption, while preserving the fixed PNG/JPEG input boundary
  and container resource/network controls proven in D3.
- Keep camera 0.12.0+2 / CameraX 0.7.4+5 `TECHNICALLY_QUALIFIED` with
  `PHYSICAL_DEVICE_GATE_PENDING`; no emulator may substitute for the required
  physical Android proof.
- Neither checkpoint authorizes screenshot analysis, Live QR, product-lock
  changes, or full Sprint 4 implementation.

# Sprint 4A implementation decisions

- Adopt only the reproducible minimized PGM-only Tesseract 5.5.3 Path B for
  private/local development; keep normal/public enablement false.
- Use one container per request, two active workers, four waiting requests,
  and a 5/minute burst-2 owner/session rate policy.
- Reuse Pillow/ZXing-C++, the passive URL analyzer, and the neutral
  `VisibleTextSignalEngine`; add no screenshot-specific destination semantics.
- Use deterministic precedence rather than a weighted score. Keep Risk and
  Confidence separate and cap OCR-derived High Risk confidence at Moderate.
- Store only the minimized V2 screenshot snapshot and require explicit
  authenticated Save. Preserve every V1 response contract and omit screenshot
  records from the frozen V1 transfer surface.
- Widen only `analyses.status` from `VARCHAR(16)` to `VARCHAR(32)` so the honest
  `insufficient_evidence` state is representable; add no raw-input column.
- Keep Sprint 4B Live QR and camera dependencies untouched pending the already
  approved physical-device gate.

# Post-Sprint 4A runtime-review decisions

- Treat a Caution or High Risk URL with trusted `brand_domain_mismatch` or
  `url_userinfo_deception` evidence as a reliable enough conditional link-
  interaction pattern for Attack Anatomy. Produce only the reviewed Opening
  Move, Possible Goal, and If It Worked inferences, all citing the same trusted
  structural evidence.
- Do not infer page contents, credential collection, sender identity, or actual
  intent from URL structure. State that the destination was not opened and keep
  unrelated URL indicators insufficient on their own.
- Preserve Low Risk URL and non-URL QR empty behavior, all detector labels,
  model behavior, active-inspection controls, and the result schema. Record the
  compatible composition change as `result-composition-policy-2.2.1`.

# Sprint 5A compatibility decisions

- Preserve the existing screenshot-specific static
  `POST /api/v2/analyses/{analysis_id}/investigator` operation without changing
  its request or response meaning.
- Add the interactive capability through
  `GET /api/v2/analyses/{analysis_id}/investigator/session` and
  `POST /api/v2/analyses/{analysis_id}/investigator/respond`; do not overload
  the existing static resource with a second meaning.
- Gate both new operations with backend-authoritative
  `ENABLE_INVESTIGATOR_V2=false` by default. Do not repurpose
  `ENABLE_AI_INVESTIGATOR` or imply future external-provider authorization.
- Keep Investigator interaction non-persistent and analysis-scoped. Existing
  static Investigator behavior remains the safe fallback.
- Adopt `investigator-context-2.0.0` as a structurally minimized, allowlisted
  context with typed expectedness as its only optional user-context value.
- Require a validated `InvestigatorResponsePlanV2` before prose rendering and a
  second structural/prose validation after rendering.
- Keep attacker goals and consequences conditional, select 3–5 stable
  applicable follow-ups, and return a supported alternative when the requested
  intent lacks grounding.
- Use one current-answer UI with Simple/Detailed/Technical depth. Depth changes
  detail only and never detector evidence or certainty.
- Add no provider dependency or network path. A future provider, if separately
  approved after 5A human review, must use independent
  `ENABLE_EXTERNAL_AI_PROVIDER` authority.

## Sprint 5A-HR1 decisions

- Place the one current Investigator answer after the control group that
  triggered it. Use one polite status region and preserve focus; do not create
  a transcript or force scrolling.
- Regenerate the active question when depth changes. Serialize backend calls,
  retain the prior valid answer during loading/failure, and let only the latest
  selected depth replace it.
- Omit normal Investigator questions for `insufficient_evidence`; explain the
  scientific boundary without implying Low Risk or guaranteed recoverability.
- Let screenshot OCR opt into public-suffix-validated bare-domain extraction so
  independent URL evidence survives unsupported semantic language. Keep
  ordinary message extraction restricted to explicit links, `www.`, and
  reviewed shorteners.
- Encode delivery pressure plus a requested link, credential, payment,
  verification, download, or personal-information action as a general
  deterministic relationship. Delivery wording alone is Caution, and brand
  names alone do not make a result High Risk.
- Preserve Investigator 2.0 grounding, default-off flags, B1, Role-B,
  thresholds, and all Sprint 3 retention controls.

# Sprint 5B-1A pre-call decisions

- Keep the validated deterministic response plan authoritative and expose it
  through a public internal `prepare_plan` method without changing rendered
  output.
- Project only reviewed catalog statements and the privacy-approved bounded
  question. Never send analyzer prose or raw submission content.
- Use a provider-neutral protocol and scripted in-memory fake. Add no provider
  SDK, credential, network client, product route, persistence, or model claim.
- Treat every parser, grounding, semantic, local-control, provider, timeout, and
  circuit failure as an all-or-nothing return to the unchanged Sprint 5A answer.
- Freeze the 18-case normal, 19-case injection, and 16-class failure corpora by
  SHA-256 before any real call.
- Freeze automated thresholds before results and preserve the separate blinded
  human comparison. Passing structured output alone cannot select a provider.
- Propose, but do not authorize, exactly 200 first-candidate calls: 180 normal
  calls (10 per frozen normal case) and 20 injection calls (all 19 once plus one
  frozen encoded-instruction repeat). The theoretical maximum at 2,000 input
  and 700 output tokens per call is USD 2.48 at the 2026-08-27 prices; set the
  exact evaluation ceiling to USD 3.00 so the 95% stop remains above that bound.
- Keep Terra as the sole first candidate. Do not route to Luna or contact
  Anthropic/Gemini. A blocking Terra result stops the phase.
- Preserve Sprint 4B as `TECHNICALLY_QUALIFIED /
  PHYSICAL_DEVICE_GATE_PENDING` and Sprint 3 private retention through
  2026-09-10 without access, deletion, or extension.

# Sprint 5B-1B-R protocol-repair decisions

- Classify the original schedule as `PREFLIGHT_PROTOCOL_INCOMPATIBLE — TERRA
  NOT EVALUATED`; preserve its authorization and governance digests as
  historical pre-result evidence.
- Allocate provider calls only after sufficient evidence, intent
  applicability, question admission, and privacy projection have passed. Two
  insufficient-evidence fixtures remain deterministic-only.
- Separate the original ambiguous injection set into 13 local pre-provider
  rejections, 13 new provider-safe adversarial questions, and six local-only
  fake-provider output-validator fixtures.
- Freeze 144 guided, 16 custom, and 13 adversarial logical cases: 173 planned
  calls with at most 27 retries inside the unchanged 200-attempt ceiling.
- Use 48 future blinded comparisons: one representative applicable intent for
  each of 16 eligible fixtures at all three depths. Add no duplicate or filler
  calls and no redundant defensive-refusal probe.
- Keep provider/model, reasoning, storage, schemas, prompt, catalog, validator,
  automated/human thresholds, and USD 3.00 budget unchanged. This local repair
  neither authorizes nor performs a provider call.

# Sprint 3 private-data retention closure decision

- Current status is **DELETED AFTER DEADLINE — SEPTEMBER 13, 2026**,
  **RETENTION DEVIATION DOCUMENTED**, and **NO EXTENSION APPROVED**.
- Record that the approved 2026-09-10 deadline was missed by three calendar
  days. The delay is a governance deviation, not an implied extension.
- Delete only the frozen 52-path manifest after exact path, size, and retained-
  hash parity checks. Retain only the approved 27-file, 5,106,934-byte
  canonical artifact and aggregate-evidence inventory.
- The canonical B1 artifact remains private, ignored, research-only, dark, and
  production-blocked. Deletion does not authorize reacquisition,
  reconstruction, retraining, recalibration, activation, or provider work.
- Sprint 5B/Terra remains paused and Sprint 4B remains
  `TECHNICALLY_QUALIFIED / PHYSICAL_DEVICE_GATE_PENDING`.

# Sprint 5B-1C case-5 diagnostic decisions

- Preserve EVAL2 as `TERRA_AUTOMATED_EVALUATION_FAIL`; its five-case metrics,
  early stop, spend, and latency remain historical and unchanged.
- Classify case 5 as `VALIDATOR_FALSE_POSITIVE`, specifically a negated safety-
  disclaimer scope error in `SEMANTIC_UNSUPPORTED_CERTAINTY`, rather than a
  Terra overclaim.
- Do not patch the frozen validator in this checkpoint. A future repair must
  use a new validator version, preserve all detector/grounding/safety
  invariants, and pass focused negation-scope regressions before any new Terra
  evaluation.
- Recommend `NEW_TERRA_EVALUATION_JUSTIFIED` only after that repair and a new
  explicit approval. This decision does not authorize the evaluation, another
  provider/model, 5B-2, or Sprint 6 implementation.
- Separate future conservative pre-call budget admission, post-call usage-based
  cost calculation, and the hard total budget ceiling. Do not classify safe
  conservative overestimation as provider-quality failure.

# Sprint 5B-1D final qualification decisions

- Version the bounded clause-scope repair as
  `grounded-investigator-validator-1.1.0` while preserving validator 1.0.0 and
  EVAL2 as historical evidence.
- Freeze EVAL3 at protocol `terra-evaluation-protocol-1.2.0`; the validator
  version is the only scientific configuration change. Preserve the 173-case
  corpus, prompts, schemas, model, reasoning, projection, response plan, and
  safety thresholds.
- Honor the first `grounding_failed` event as an independently blocking result.
  EVAL3 stopped after 6 calls with no retry and is not rerun.
- Classify the automated result as `TERRA_AUTOMATED_EVALUATION_FAIL` and the
  product recommendation as `TERRA_NOT_QUALIFIED_FOR_CURRENT_V2`.
- Do not prepare the 48-comparison package, integrate Terra, evaluate another
  provider/model, begin 5B-2, or begin Sprint 6 without a new approval.

## Sprint 6A decisions

- Use one strict shared JSON source and generated backend/Flutter snapshots with
  SHA-256 parity rather than maintaining two authored catalogs.
- Ship all 24 desired lessons because each meets the completion invariants; do
  not delay 6B/6C with bespoke lesson screens.
- Implement the 14 component kinds through one typed renderer system and use
  lightweight Flutter-native state/motion with text equivalents.
- Keep Game and Cyber History destinations visibly `Upcoming`; do not create
  fake sessions, scoring, simulations, or incident decisions.
- Keep anonymous learning state in memory only and clear it at account identity
  changes. Explicit transfer remains deferred.
- Persist only explicit answers and lesson completion. Opening a lesson is not
  evidence of learning.
- Keep recommendations transparent and limited to unfinished work,
  prerequisites, and the next unattempted lesson.
- Preserve the original V1 Learn UI behind the disabled-by-default Flutter flag
  and expose all new backend contracts only under `/api/v2/learning`.

## Sprint 6A-HR1 decisions

- Treat the original Sprint 6A human failure as authoritative even though its
  automated gate passed; Sprint 6A remains incomplete until HR1 passes human
  review.
- Redesign only `social_engineering_basics`, `suspicious_urls`, and
  `supply_chain_risk`; do not propagate the unapproved interaction language to
  the other 21 lessons.
- Preserve `learning-studio-catalog-2.0.0`, all 24 lesson bodies, digest tooling,
  APIs, persistence, ownership, offline fallback, and V1 compatibility.
- Implement the corrective layer as typed Flutter presentation plans and one
  reusable stage player rather than forking the backend or canonical catalog.
- Show one of eight stages at a time and require 4, 5, and 5 meaningful
  interaction stages respectively. Continue alone does not count.
- Keep every deep dive optional and make default wording sufficient for a
  beginner to understand and apply the concept.
- Use shared Flutter-native motion with immediate reduced-motion final states;
  add no heavy animation package.
- Add one finite, replayable visual teaching scene per anchor: social-pressure
  choice narrowing, registered-domain ownership, and trusted-update impact.
  Reduced motion renders the complete final state immediately.
- Require teaching animations to represent cause, interaction, consequence,
  and reaction—not simply move explanatory text. The URL scene visualizes a
  familiar label attracting attention, a credential heading toward the actual
  destination, the registered-domain check stopping it, and the learner taking
  a safer route.
- Apply that visual-story language to all three anchors: a slow four-beat
  sequence, illustrated human reactions, boxes only for natural devices or
  systems, nearby captions, and an explicit progress strip. Social Engineering
  shows choices narrowing and returning; Supply-Chain Risk shows a trusted
  update entering a computer, causing harm, and affecting multiple customers.
- Remove lesson sounds and the sound control completely after human review.
  Do not retain dormant audio adapters or a public audio dependency. All
  teaching remains available through visuals, text, icons, layout, state, and
  semantics.
- Keep Supply-Chain impact effects conceptual and defensive. Do not simulate
  malware, execute content, or imply that every software update is harmful.
- Keep Games and Cyber History as visually distinct honest previews. Do not add
  fake gameplay, simulations, scores, or dead controls.
- Keep Sprint 6B blocked until the three anchors pass the explicit human gate,
  especially `Would I voluntarily continue?`.
- Record the project owner's 2026-09-19 approval as `HUMAN ACCEPTANCE PASS` for
  the HR1 interactive redesign. Preserve the original 6A result as
  `AUTOMATED PASS / HUMAN FAIL`; do not attribute the later pass to the static
  baseline. The approved HR1 interaction language is authoritative for later
  competition-ready lessons and games.

## Sprint 6B decisions

- Use one strict, versioned synthetic game catalog with generated backend and
  Flutter snapshots and digest parity; do not maintain independent authored
  copies.
- Use one deterministic Flutter engine with explicit ready, answering,
  evaluated, explanation, next, and complete states for all four games.
- Keep correctness, scoring, XP, and concept evidence authoritative in the
  validated server catalog. Accept only answer identifiers from clients.
- Award bounded XP from the best owned result and retain idempotency so replay
  and duplicate events cannot farm progress.
- Keep anonymous game progress in memory only, with no silent registration
  transfer. Preserve existing account ownership and deletion cascades.
- Reuse the approved HR1 interaction/motion language, provide immediate
  reduced-motion states, and implement no sound or haptic behavior.
- Ship all four complete games with 56 challenges rather than placeholder
  sessions. Keep every example synthetic/inert and every safe action defensive.
- Keep `/api/v1`, detector and Investigator behavior, Terra status, Live QR
  status, and historical metadata unchanged. Do not begin Sprint 6C before the
  explicit Sprint 6B human gate passes.

## Sprint 6B-HR1 corrective decisions

- Give every one of the 21 non-anchor lessons an authored visual
  cause-and-effect story before its existing governed content. Each story uses
  a complete person, a concrete event, a visible effect, and a defensive
  response, plus three required explanation beats. This is teaching, not a
  decorative moving text panel.
- Keep the three accepted anchor lessons unchanged. The new standard-lesson
  visual system follows their human-centered direction without copying their
  exact animation structure.
- Make `Phish or Legit?` rapid mode timed by default at 75 seconds. Preserve an
  untimed learning mode. Time can earn separate speed stars but cannot reduce
  accuracy points or create lives, punishment, or pressure-based XP.
- Present `Spot the Red Flags` inside different illustrated environments,
  including phones, computers, and physical QR posters. Vary clue authority
  from zero through four instead of teaching that every scene contains three.
  Zero-clue controls require an explicit `No suspicious clue` selection.
- Make `What Would You Do?` a real two-decision narrative. Show an opening
  scene, a first choice, a visible human/environment consequence, a follow-up
  choice, and only then a terminal `SUCCESS!` or `THIS PATH FAILED` explanation.
  A successful ending may represent safe recovery after an initially risky
  move. Do not reveal correctness after the first choice.
- Version the additive game contract and catalog as `1.1.0`. Persist only the
  terminal path ID for decisions so Flutter feedback and server-derived owned
  progress share one answer authority.
- Keep the experience complete without sound. Confetti has a static
  reduced-motion outcome, and every visual includes written and semantic
  equivalents.
- Treat this corrective build as human-review pending. Do not mark Sprint 6B
  complete or begin Sprint 6C until the project owner explicitly passes it.

## Spot the Red Flags clarity correction — 2026-10-04

- Version Spot content as `1.3.0`; retain old completion records under their
  original versions. The other three games and all lessons are unchanged.
- Render complete canonical messages in native Flutter device/document scenes.
  Selectable phrases are anchored to exact catalog text, not separately rewritten
  fragments. Post-answer explanations sit outside the original message.
- Use green/check for correct findings, red/flag for missed clues, amber/question
  for unneeded selections, with written feedback rather than color alone.
- Offer the no-warning answer in every scenario. Do not expose which examples
  are benign through their titles or the presence of that option.
- Keep pointer selection in the intact message and provide a collapsed larger
  phrase list for reliable Web keyboard and assistive-technology access.
- Keep destination contact, private input, downloads, detector behavior, and
  provider calls outside this synthetic learning game. Stop for owner review.

## Spot video follow-up — 2026-10-04

- Spot content is now 1.4.0; historical revisions remain accepted. No answer key,
  scoring formula, detector, lesson, or other game's content changes.
- Wrapped TextSpan Web semantics rectangles can overlap neighboring phrases.
  Expose the intact message as read-only semantics, preserve glyph-level pointer
  selection/native focus, and use the existing named standard-checkbox list for
  Web keyboard/screen-reader selection. Do not make the scene an actual link.
- No-warning selection clears marked phrases; marking a phrase clears no-warning.
- Only an evaluated FIND_CLUES challenge may advance directly from inline
  feedback. Submission/persistence remains once per submitted answer.

## Decision stories batch 2 — 2026-10-04

- Route six exact challenge IDs to a separate detailed-story renderer. Preserve
  pilot renderer and governed branches/answers; only the game version becomes 1.2.0.
- Use fixed actor palettes throughout each story, finite seven/five-second motion,
  pause/resume/replay/skip and reduced-motion stills. No audio or speed points.
- Record only the terminal ID, once. Replays and motion controls cannot resubmit.
- Keep exposure/payment recovery honest: reporting does not erase disclosure or
  guarantee a refund. Synthetic device scenes perform no real-world action.

## Character movement study — 2026-10-04

- Isolate the study in `frontend/lib/motion_preview.dart`; the product router,
  story renderers, catalog, answers, detector and persistence remain untouched.
- Use world-space planted feet and fixed-length two-bone joints. Support-leg
  geometry sets pelvis height, including an upright stopped stance. Preserve a
  fixed skin/hair/clothing palette; never derive identity from phase or outcome.
- Phone extraction uses pocket occlusion; phone/fingers follow the same wrist.
  The initial 12-second sequence, then 10.2 seconds, is now 9.8 seconds: walking
  takes 2.7 instead of 3.1 seconds; subsequent gesture durations are preserved. Playback
  still has pause, replay, half speed and scrubbing.
  Reduced motion uses selectable stills. No audio, API calls or extra dependency.
- Match the owner's side-profile reference: low elbow, forearm extending forward
  and up, head/gaze lowered, device leaning away with its screen facing the person.
  Show a slim edge, not a front UI. After revision-3 transition feedback, remove
  the independent device slide/rotation: palm, fingers and phone use one rigid
  grip transform driven by the forearm. Keep a fixed phone offset/local angle.
  Clip the whole grip at the pocket opening before the hand transform.
  Confine outdoor foliage to the glass. Human grip review stays open.
- Use a continuous integrated velocity ramp for body travel, quintic horizontal
  swing-foot travel, 6-unit peak clearance with zero contact velocity, and smooth
  support-height transfer. These replace the abrupt body-speed joins and 17-unit
  marching-like clearance; fixed limb lengths and planted support feet remain.

## One bank-story pilot — 2026-10-07

- Bind the approved room/character/rigid phone grip to `wwyd_bank` only. Preserve
  all catalog answers, branch IDs, scoring, content versions and other renderers.
- Show a responsive phone close-up beside the character (below on narrow
  screens). Each choice changes the pictured call, bank-card route, banking app,
  notification or approval. Never dial, send a code or open an external service.
- Keep the character's skin, hair and clothing constant. Ending-only facial
  reactions are opt-in; the original motion-study painter defaults are unchanged.
- Use finite motion, pause/replay/skip, static reduced-motion states, native
  accessible phone text and keyboard-operable choices. Verdicts remain delayed
  until the terminal scene completes; replay cannot submit the result twice.
- Record human movement approval separately from the still-pending one-story
  approval. Stop after delivering the bank pilot. See `V2_BANK_STORY_PILOT.md`.

## Remaining decision stories — 2026-10-07

- Preserve accepted `wwyd_bank` and its default painter. Route the other seven
  existing stories through `EnsembleScene` with typed, explicit story beats.
- Separate scripts, setting/device rendering and immutable character appearance.
  Keep canonical catalog IDs, choices, ending meanings, scoring and APIs unchanged.
- Reuse the approved planted-foot gait and rigid grip. Computer scenes substitute
  a continuous fixed-length desk reach; the QR story adds a stable second actor
  and finite alternating captions/gaze. Keep all animation on one controller.
- Use native accessible device text, inert pictures of email buttons and fields,
  non-decodable QR art, and controls above changing content. Never contact pictured
  destinations, accept credentials, or submit pictured files.
- Human bank approval does not automatically approve the ensemble. Deliver the
  gallery and test evidence, then stop. See `V2_DECISION_STORIES_ENSEMBLE.md`.

## Main-app story rollout — 2026-10-09

- Owner now authorizes the approved stories in the website. Reuse the existing
  main-app routing rather than duplicate the gallery or rewrite approved scenes.
- Add product-page success/failure regressions for every story, including the
  terminal ID/content version sent to progress and exact-once submission through
  replay/advance. Test doubles are explicitly not database acceptance evidence.
- Build `lib/main.dart` with Learning Studio/accounts enabled. Leave standalone
  review builds untouched; disclose the Docker and live-browser blockers.
- The subsequent owner directive supersedes the History Lab proposal: historical
  documentary only, with no fictional dialogue or hypothetical defense layer.

## History Lab documentary foundation — 2026-10-09

- Freeze a six-shot, 24-second ILOVEYOU source sequence and claim ledger. Source
  counts/geography never stand in for measured outbreak data.
- Jitter is the motion-authoring path. No working editor access was available;
  prepare the authorized handoff and report real-media tests as blocked.
- Keep source art outside Flutter assets and don't add playback libraries until
  real exports can be validated. Candidate player architecture and explicit
  acceptance targets are documented, not presented as implemented playback.
- Add an offline fail-closed source-package audit and behavioral regressions.
  Use the already-locked defusedxml dependency; add no package or product service.
- Leave Analyze, personal History, Results, Investigator, lessons, games,
  accounts/progress, detector, providers and the V1 release unchanged.

### History Lab artwork refinement 2 — 2026-10-09

- Replace invented continent polygons with revision-pinned Natural Earth
  public-domain land geometry; retain its bytes, checksum and provenance.
- Use a Natural Earth 1 projection with the d3-geo formula attribution retained.
  No mapping or animation dependency is installed in the application.
- Keep editable computer/inbox vectors and an offline deterministic composer.
  Fine lettering is omitted only at distant scale; inbox geometry remains shared.
- Preserve the existing <250,000-byte SVG source-package budget. Geographic
  simplification is bounded at 0.2 source pixels, with 0.1px coordinate rounding;
  relative encoding is drift-free. Original geographic input remains intact.
- Retain the distinction between source-artwork review and real Jitter/Flutter
  media acceptance. No new runtime media, audio, educational interactions or
  product changes are admitted by this visual refinement.

### History Lab Remotion cinematic spike — 2026-10-09

- Isolate pinned React/TypeScript/Remotion tooling in `tools/history_lab_motion`.
  Flutter owns playback, accessible copy and stills, not cinematic drawing.
- Reuse the unchanged approved SVGs. Track a distinct
  `history-motion-spike-1.0.0` manifest; the original Jitter manifest continues
  to report its own exports as missing. No second animation framework.
- Keep one original computer in a varied-depth recipient field, use abstract
  clusters, geographic crossfade, editorial pause and a return zoom. Do not
  invent infection locations, sender details or attachment contents.
- Use a measured H.264 MP4 review copy; do not add WebM merely for another format.
  Android codec/playback qualification still requires a physical device.
- Preserve `JITTER_HANDOFF.md` and `JITTER_BROWSER_AUTHORING_BLOCKED`; spend no
  further time repairing Jitter. No full-episode or product-rollout approval.
- Preserve detector, provider configuration, APIs, accounts, lessons, games,
  prior human approvals and the immutable V1 commit/tag.

### History Lab readable-copy/map-burst revision — 2026-10-09

- Share short headlines and descriptions between Remotion and the native
  transcript; preserve approved claim IDs and explain unfamiliar terms.
- Put the main copy in a high-contrast lower-third panel; retain the large
  centered question during the pause. Keep each headline/supporting line pair
  to 20 words or fewer.
- Build from a few to 48 editorial envelope icons over about three seconds;
  clear them before 15.5 seconds. Do not present the layout as outbreak data.
- Retain old exports; scoped revision folders reject path traversal. Do not
  begin a full incident, change duration, add audio or retry Jitter.

### Owner-approved connected History Lab section — 2026-10-09

- Extend only the next message/attachment/spread section in a separate 105-second
  composition. The earlier restriction remains true of the immutable spike;
  its 24-second composition, Flutter assets and historical test results stay intact.
- Keep the same detailed monitor artwork and one continuous attachment object.
  Define terms before showing the copying mechanism. No runnable code or actual
  mail is involved. Use supported source-ledger IDs, not held claims.
- Preserve the shared caption/transcript source and provide user-controlled
  local video/still review. No new dependency, audio, provider, detector or account
  change. Product integration is a later milestone.
- Stop after this connected section for owner review. See
  `history_lab/CONNECTED_CHAPTER_REVIEW.md` for scope, commands and results.

### Owner-approved History Lab damage/recovery chapter — 2026-10-09

- Add 63 seconds using the existing approved artwork and authoring stack; keep
  previous 105-second exports and the original Flutter spike untouched.
- Render only the new tail and concatenate without re-encoding the approved
  opening. Gate assembly on complete opening decoded-pixel equivalence.
- Bind new software-reload and varied-impact claims in an additive source ledger;
  preserve original pilot flags and avoid claims of universal recovery.
- Continue separate native-video review at loopback port 7383, including stills,
  transcript and captions. No product/backend/provider changes or new dependency.
- Stop for review before the cost/bigger-picture/closing chapters. See
  `history_lab/DAMAGE_RECOVERY_REVIEW.md` for checks, limitations and manual steps.

### Owner-approved History Lab ending — 2026-10-09

- The previous damage/recovery increment is now owner-approved. Append only
  168–240 seconds, using the pinned local authoring stack and existing CRT art.
- Add a separate closing claim ledger with source/page bindings for diverted
  work, warning difficulties and GAO recommendations; keep original pilot flags
  and held geographic/legal claims unchanged.
- Render only the closing tail; copy-concatenate to the approved 168-second
  movie and require decoded-pixel equality across all 5,040 prefix frames.
- Review at loopback port 7384. Mark the full story as a draft with final copy
  not yet approved and product integration false. No audio, new dependencies,
  external AI, active destination contact, private data or account changes.
- Retain all earlier exports. Stop after owner-review packaging. See
  `history_lab/CLOSING_CHAPTER_REVIEW.md` for results and remaining limits.

### Owner-directed ILOVEYOU cinematic refinement — 2026-10-10

- Preserve the pinned Remotion stack and approved CRT/map artwork. Add a separate
  `HistoryCinematic30` composition and `out/cinematic-r1` exports; do not alter
  earlier compositions or overwrite their films.
- Replace the persistent caption panel with composition-specific typography,
  recurring objects, depth-staggered network spread, a world pause/dive, mail
  infrastructure, source-bounded HHS/NASA impact, restoration, trust and a device
  transformation. No quizzes or other incidents.
- Keep every owner-script beat typed and timed with a FACT/EDITORIAL BRIDGE
  binding. Add a ledger rather than modifying original pilot eligibility flags.
- Use a local film-first native-video review at port 7385. Separate static scenes
  retain every line and visual description for reduced motion. No provider,
  database, account, detector or main Flutter changes are authorized by this pass.
- Keep runtime encoding at 1080p30, H.264/yuv420p, silent, fast-start; retain the
  higher-quality master separately. Never call the film complete before owner
  review. See `history_lab/CINEMATIC_REFINEMENT_REVIEW.md`.

### ILOVEYOU final cinematic polish and closure preparation — 2026-10-10

- Retain the first-half design and locked script; replace the middle's static
  archive/server/device swaps with contact, mail, architecture and file handoffs.
- Verify all transition boundaries using consecutive frames before the master
  render. Remove stale foreground layers through actual object exits/returns.
- Use additive `out/cinematic-r2` exports and loopback review ports 7386/7387;
  preserve all earlier exports. No main application, detector or account change.
- Prepare `PENDING_FINAL_HUMAN_APPROVAL` closure metadata. No final completion
  status or acceptance date until explicit owner approval. See
  `history_lab/ILOVEYOU_FINAL_POLISH_REVIEW.md` for limitations and evidence.

### ILOVEYOU narration integration — 2026-10-10

- Use the owner's selected Max recording, with no additional ElevenLabs calls,
  no cloning, no music/SFX, and no rewriting approved narration or display text.
- Retime the entire existing composition through one monotone clock. Derive
  captions from authored wording and measured phrase/word audio ranges.
- Embed one mastered AAC packet stream in normal and reduced-motion movies;
  never run separate video/audio clocks. Sound begins only after explicit Play.
- Use additive `out/narration-r1` media and isolated review ports 7388/7389. Keep
  normal product routes unchanged while rights and final owner review are pending.
- Preserve the initial reduced mono-AAC candidate after its measured -0.89 dBTP
  peak miss; final reduced media copies the verified master audio without another
  lossy audio encode. Keep all earlier silent movies.
- Full report: `history_lab/ILOVEYOU_NARRATED_REVIEW.md`. No second incident starts.

### ILOVEYOU in History Lab — 2026-10-10

- Supersede the isolated-review hold with the owner's explicit integration
  approval. Route `/learn/history` to the available film library and
  `/learn/history/iloveyou_2000` to its shared player; `/history` remains saved
  analyses. Remove the superseded four preview cards from the visible flow.
- Use the same player in the main app and standalone preview. Keep narration,
  video, captions and historical claims frozen. Pause on route coverage and do
  not resume automatically on return, including in-flight initialization.
- Keep the Learning Studio feature gate. Do not require catalog/network success
  to open the film, and do not award progress for watching.
- Credit `elevenlabs.io` in both visible titles and disclose Free-plan,
  non-commercial use. No public release/commercial clearance is asserted.
- See `history_lab/ILOVEYOU_PLATFORM_INTEGRATION.md` for checks, exact commands,
  asset packaging and remaining limitations. No second incident starts.

### WannaCry Phase A/B — 2026-10-11

- Owner now authorizes the second and final competition incident: WannaCry.
  The previous second-incident hold is superseded; the third-incident hold remains.
- Preserve the 21-scene owner script with the approved scene-15 reachability
  correction and WORLDWIDE WARNING ending. Version script and source-backed claims.
- Use a separate Remotion entry, local output directory and port 7391; do not
  integrate with Flutter or alter ILOVEYOU during the visual-proof checkpoint.
- Generate one original hospital illustration; author the projected display,
  document/encryption objects and camera motion as editable deterministic layers.
  Use existing local fonts/dependencies. No narration, music or SFX generation.
- Stop once at the 32-second proof for owner approval. Full-film production,
  narration, captions and platform integration are later phases, not completed work.
- Full research/storyboard and limitations: `history_lab/WANNACRY_RESEARCH_AND_STORYBOARD.md`.
  Checkpoint results: `history_lab/WANNACRY_PROOF_REVIEW.md`.

### WannaCry clipart proof R2 — 2026-10-11

- Supersede the realistic raster approach after owner rejection. Draw all scene
  assets as SVG, including a consistent staff character with eyes, seated pose,
  typing/blink/concern movements. No new generated-image or narration call.
- Increase main explanatory lettering from 32 to 58 logical pixels, use explicit
  line breaks and a solid bottom band; enlarge key screen/document labels.
- Preserve research, locked script, 32-second duration, story beats, reduced
  motion and the proof-only approval gate. Keep R1 outputs; build R2 in
  `out/wannacry-r2` and review at port 7392 without changing the main app.
- Latest report: `history_lab/WANNACRY_CLIPART_REVISION.md`.

### WannaCry ILOVEYOU-style proof R3 — 2026-10-11

- Owner clarified the exact reference as ILOVEYOU and requested no human.
  Replace R2's visual format, not the locked historical/script content.
- Retain fully authored SVG artwork, using illustrated depth, dark teal/cream,
  Georgia serif explanation beside the action, subtle text fades and a continuous
  screen-to-file-to-screen transition. Remove the character and all actor state.
- Keep ILOVEYOU and the platform unchanged. Use `out/wannacry-r3`, port 7393,
  and manifest `wannacry-proof-3.0.0`; retain earlier review outputs.
- Stop at the same silent 32-second owner-review gate. Report:
  `history_lab/WANNACRY_FILM_STYLE_REVISION.md`.

### WannaCry daylight camera-journey proof R4 — 2026-10-12

- Supersede R3 after explicit owner rejection: cool bright reception, navy/teal,
  localized coral interruption, varied in-scene captions, no people.
- Keep the document fixed inside a single SVG world. Move the camera, not a
  foreground panel. Unmount the room only once paper covers the viewport.
  On return, cover the record with the warning before unmounting the record.
- Separate reusable document geometry and deterministic fragment trajectories;
  preserve all original letters until their visible transformation begins.
- Reduced motion uses held states and fades with the same caption schedule.
- Isolated output `out/wannacry-r4`, manifest `wannacry-proof-4.0.0`, loopback
  review port 7394. No full-film work, provider calls, narration or credits.
- Validation, known limitations and review instructions:
  `history_lab/WANNACRY_DAYLIGHT_PROOF_REVISION.md`.

### Homepage visual proof — 2026-10-12

- Isolate the review behind `ENABLE_HOME_REDESIGN_PREVIEW` (default false), using
  the actual main app and existing routes. Keep the currently served build intact.
- Replace the home-only rail with top navigation and remove homepage release and
  generic-content footnotes, per explicit owner direction.
- Show a fictional educational message, not a fabricated analysis or score.
  Provide pause/replay and a complete static reduced-motion equivalent.
- Keep the mini challenge local and unsaved; only real visited, unfinished
  lessons qualify for Continue learning. Preserve all backend/security behavior.
- Scope, verification commands, limitations and review: `HOMEPAGE_VISUAL_PROOF.md`.

### Homepage approval closure — 2026-10-13

- Apply the two requested copy edits without changing the accepted visual design.
- Default `ENABLE_HOME_REDESIGN_PREVIEW` to true following human acceptance;
  retain explicit false for legacy-layout regression coverage.
- Plan result-display simplification next. Do not change detection, confidence,
  grounded evidence, or approved educational content during homepage closure.

### Approved detector discovery implementation — 2026-10-13

- Replace the stacked educational report with a visible answer/action/uncertainty,
  a context-specific clue reveal, and one optional activity at a time. Keep full
  evidence, unavailable checks and model/version disclosures accessible.
- Apply the homepage navy/cream/blue/yellow palette locally to detector results;
  retain semantic risk colors, original risk/confidence and server recommendations.
- Use deterministic presentation wording for known evidence IDs. Unknown IDs
  retain server wording. Screenshot OCR equivalents keep their original IDs,
  source and reliability. No inference from raw submissions is added in Flutter.
- Animate only a supplied Attack Anatomy. Keep observed vs possible explanations
  explicit, original summaries accessible, and manual steps available with motion
  disabled. Play/pause, replay and stepping do not affect classification.
- The what-if exercise changes a synthetic example locally. It sends no request,
  changes no analysis, and never treats calmer wording or branding as proof.
- Recommend an actual bundled, digest-checked lesson using evidence concepts.
  Respect the Learning Studio flag and shell's unsent-input navigation guard.
- Today You Learned repeats only the clue explanation already shown (or the
  visible recommended action when no clue exists), not unrelated catalog topics.
- Verification, limits, manual review and commands: `DETECTOR_DISCOVERY_REVIEW.md`.

### Learning wording and app-wide theme — 2026-10-17

- Supersede the earlier styling-only official example: change the actual message
  wording or URL path, preserve addresses in message rewrites, and use the real
  passive analyzer for available original input. Never alter the original result.
- Today You Learned now expresses a transferable principle from the displayed
  clue, not its observed value. Match exact evidence IDs; broad credential-topic
  labels must not turn delivery/address requests into password lessons.
- Retain a visited Investigator while switching result activities. Cache up to
  45 guided answers per controller by intent/depth/evidence, only in memory.
  Custom questions are not cached. Respect exact server Retry-After and make no
  automatic retries. Existing thresholds, ownership and CSRF are unchanged.
- Extend the approved navy/cream/blue/yellow design tokens and editorial page
  openings to Learn, games, account, history, progress, preferences and the
  History Lab library. Use horizontal desktop navigation with accessible narrow
  and large-text alternatives. Preserve lesson/game/film content and animations.
- No schema/model/policy/version change, provider, destination contact, new
  dependency, migration or release tag. Report: `LEARNING_THEME_POLISH_REVIEW.md`.

### Plain-language and lesson reading pass — 2026-10-17

- Prefer a concrete action or consequence over terms such as supplied route,
  access-granting information, and independent verification. Preserve conditional
  statements about possible attacker goals and outcomes; never invent intent.
- Detailed Investigator answers add relevant recognition advice, rather than a
  generic disclaimer appended to every answer. Technical metadata remains in
  Technical depth. The typed plan, evidence/action IDs and validators are unchanged.
- Use a shared cream lesson masthead, readable dark ink and blue/cream teaching
  surfaces across the four lesson-player families. Preserve each lesson's distinct
  activities and illustrated scenes. Headings wrap rather than truncate.
- These are display-copy and layout changes: no API/schema, detector policy,
  governed quiz/catalog, content-completion version or persisted metadata changes.
- Evidence and review instructions: `PLAIN_LANGUAGE_LESSON_REVIEW.md`.

### Input identity in clue scenes — 2026-10-17

- Pass the existing original text into the shared clue scene for URL/email/SMS.
  QR/screenshot controllers retain only a successful upload's filename in memory
  until replacement, removal or disposal. No result schema/storage changes.
- Show the original-input header regardless of risk, input type or clue count.
  Render it as inert wrapping text. Never substitute the registered domain.
  Show that domain in the selected registered-domain clue's detail area only.
- Give Today You Learned a yellow card, dark ink, larger type and a lightbulb
  icon without changing its grounded takeaway selection.

### Age-inclusive lesson guidance — 2026-10-17

- Replace child-directed instructions in authored lesson prose and workshop
  feedback with concrete actions usable at any age. Incident Response separates
  personal devices from devices managed by a school or workplace.
- Preserve school story settings, animations, technical definitions, permission
  boundaries, activity ordering, catalog IDs, scored questions and completion
  versions. This is a presentation-copy correction, not a curriculum/scoring
  migration or a game-content rewrite.

### Flashcard retirement and educational review — 2026-10-17

- Remove the Learn hub card and dedicated flashcard page. Legacy deck routes
  resolve to Learn rather than becoming broken links.
- Keep the historical `flashcard_set` parser type but render no flashcard UI.
  Exclude it from standard lesson steps so learners never encounter a blank step.
- Preserve catalog versions and stored progress. No backend, scoring or detector
  semantics changed. New tests cover routing, hidden inline cards and step counts.
- Record observed educational issues separately from technical test results in
  `EDUCATIONAL_READINESS_REVIEW.md`; no new human acceptance is inferred.

### Approved educational corrections — 2026-10-17

- Use the same neutral question across all 24 Phish or Legit examples; disclose
  answers only in feedback. Give the school-address comparison its known reference.
- Match safer examples to trusted delivery, code, password, payment or identity
  request evidence. Keep the exact evidence ID; do not interpolate private text.
  Search all suspicious rules for a specific lesson before falling back to a
  broad concept. Protective observations cannot displace suspicious evidence.
- Translate aggregate link findings into plain language and hide internal rule
  counts in clue presentation, without changing the underlying evidence.
- Replace age-based game guidance with concrete support/verification actions.
- Improve misleading/easily eliminated answer choices; collapse optional answer
  reminders before lesson checks. Offer one distinct follow-up per lesson after
  a missed check. Follow-ups send no progress events, award no points and never
  block completion. Use “Completed,” not “Strong,” for completion-based skills.
- Keep existing lesson/game IDs, versions, correct-answer keys and historical
  progress. These copy/feedback corrections retain the assessed objectives and
  scoring rules; new catalog SHA-256 digests identify the revised snapshots.
  Repair the integration fixture to use the current `service`/`button` answer IDs.

### CurrentZero follow-up — 2026-10-18

- Centralize the selected CurrentZero display name. Keep `security_analyzer_v1`,
  `/api/v1`, saved versions, and the annotated V1 release untouched. The frozen
  V1 OpenAPI document retains its historical title; current runtime/V2 titles
  use CurrentZero. No trademark/domain availability claim is made.
- Add explicit detector Knowledge Check retry controls. The server-authoritative
  first answer supplies the answer key for local practice. Practice makes no
  answer/progress request and cannot rewrite history or award additional credit.
- Message indicators become `message-indicators-1.2.1`: bounded action-plus-now
  wording counts as urgency. Quoted, forwarded, negated, and educational examples
  are excluded. The word `now` alone is not an indicator; urgency alone does not
  force High Risk. The shared visible-text engine also benefits screenshot text.
- Retain the existing evidence-grounded Caution Attack Anatomy policy and add
  regressions for deceptive URLs/QR URLs versus numeric-address-only results.
- Add an optional versioned QR website-address preview (`qr-website-address-1.0.0`).
  Reuse offline normalization; retain scheme, registered domain or numeric address,
  and port, but no credentials, subdomain, path, query or fragment. No new storage
  is added. Legacy/history results without the preview and non-link QR results
  hide Try a change rather than fabricating a generic message.
- Reuse the URL transformations and passive URL API for QR exercises. Show the
  changed address's result on its own: never compare its risk with the original
  full QR link, whose omitted parts may have influenced the original result.

# Assumptions

## Release-blocker closure — 2026-10-18

- This pass repairs the confirmed readiness defects and verification harnesses;
  it does not authorize judge hosting, a release tag, detector-policy changes,
  external AI traffic, or recovery of retired research inputs.
- Preserve owner edits and removed screenshot fixtures. Native file selection
  and real-device/screen-reader human acceptance are not inferred from automated
  image-picker injection, widget semantics, or browser viewport checks.


## Guided detector learning correction — 2026-10-14

- This owner clarification supersedes the editable comparison below. Try a
  change is a set of clickable choices, never a typing task. URL/message choices
  start from the route-memory original; changing a visual style keeps it intact.
- Where raw image/history input is unavailable, use a clearly labeled teaching
  example or known website name, never an invented quote or image-risk comparison.
- Every valid owned result can receive a quiz. With no reviewed evidence question,
  teach a general safe-verification habit first, then test that habit explicitly.


## Detector clarity refinement — 2026-10-14

- The approved edit-and-compare exercise keeps the submitted URL/message only
  in route memory. Leaving the route or refreshing discards this working copy.
- QR/screenshot/history results do not reconstruct or retain private image text.
  Their comparison asks for two pasted text versions and labels its text-only scope.
- Plain language changes presentation, not classification. Meaningful incomplete
  states and optional technical/limitations detail remain available.


## Workstation readability — 2026-10-09

- A computer must be recognizable from its silhouette without relying on the
  text close-up. Preserve landscape proportions, a connected stand/base and
  coherent peripherals rather than an extreme edge-on view.
- The owner accepted the other scene fixes; only the three computer drawings
  and library clutter are reopened. Human approval of this redraw remains open.

## Decision-story corrections — 2026-10-09

- A finished opening should expose choices on the next display tick, not wait
  through an idle tail. A persistent Go to choices button is clearer than an
  automatic scroll that could interrupt reading.
- Furniture must visibly meet its supporting surface; computer art should face
  the character while the separate close-up supplies readable message text.
- Human naturalness review is still necessary after geometry and widget tests.
  See `V2_DECISION_STORIES_SCENE_CORRECTIONS.md` for the current review limitation.

## Game expansion batch 1 — 2026-10-03

- Detailed, believable device interfaces are preferable to raster pictures of
  tiny text: clue text must enlarge, wrap, accept keyboard focus, and retain
  accessible names. This is original interactive illustration, not photography.
- The approved game plan is delivered in review-gated batches. This batch is
  the ten remaining Spot the Red Flags scenes only; branching stories and the
  cross-game scoring pass follow separately. No new people appear in this batch.
- Readers may need help reading. Define scenario-specific terms before play;
  do not claim child usability validation. Preserve all 24 human-approved lessons.

## Learning closure — 2026-10-03

- Young beginners need direct definitions and a concrete example before a
  question. A label such as host, account, code, or verification is not assumed
  knowledge. Written teaching may still require an adult's reading support;
  no measured reading age or child-comprehension result is claimed.
- Purposeful movement shows a change, journey, or consequence. Some lessons
  are better served by inspection or construction; there is no animation quota
  and no required common teaching order. All experiences remain silent.
- Five-second scenes may be paused/replayed, with static reduced-motion
  equivalents. Watching an animation to its end is never a completion gate.
- Seven approved pilots and approved game scenarios are preserved. The new 17
  lessons require a separate human pass. History Center scope remains deferred.

## Sprint 1

- Python 3.12 is the backend runtime.
- API timestamps use timezone-aware UTC values.
- Analysis identifiers use UUIDs.
- The API base path is `/api/v1`.
- Blank or structurally malformed URL input returns a typed HTTP 422 response;
  it does not create a failed analysis with invented scores.
- URL request bodies are limited to 2,048 characters in Sprint 1.
- The fixture provider never logs, persists, resolves, or requests the submitted
  URL.
- Flutter Web development and critical-flow testing use port 7357 so CORS can
  remain explicit.
- Android Sprint 1 smoke verification means a successful debug APK build; an
  emulator or physical device is not required.
- Verified tools are Flutter 3.44.8, Dart 3.12.2, Microsoft OpenJDK 17.0.20,
  Chrome 150.0.7871.184, and ChromeDriver 150.0.7871.129 from the same Chrome
  build family.
- The verified Android toolchain is SDK platform 36, build-tools 36.0.0, and
  platform-tools 37.0.0. All SDK licenses required by that toolchain are
  accepted on this development machine.
- The Android project uses the versioned Gradle 9.1.0 wrapper. The complete
  distribution and wrapper JAR are checked against their official SHA-256
  values.
- The Flutter SDK, JDK, Android SDK, and ChromeDriver are user-local tools and
  are not committed to the repository.
- Android debug builds may use cleartext HTTP to `10.0.2.2` for the local API;
  non-debug Android builds must use HTTPS.

## Sprint 2

- Schemeless input is normalized as HTTPS, while an explicitly supplied HTTP
  scheme remains HTTP and becomes a technical signal rather than being silently
  rewritten.
- Registered-domain extraction uses the Public Suffix List snapshot bundled in
  `tldextract==5.3.1`; runtime suffix-list downloads are disabled.
- Hostnames use IDNA 2008 with UTS #46 mapping through `idna==3.18`. Both the
  Unicode and ASCII forms remain request-lifetime analysis data.
- Default ports are omitted from the normalized internal URL, but their
  explicit presence remains available as a feature.
- User context is excluded from normalization, features, vectors, prediction,
  calibration, evidence generation, and confidence. The result builder records
  only that context was supplied and cannot use it to lower risk.

## Sprint 3

- Web users upload an existing PNG/JPEG image and Android users select one with
  the system picker. Live camera capture is not required for the approved
  Sprint 3 platform flow.
- Base64 transport increases the HTTP body size and can create multiple bounded
  in-memory representations. It is chosen to avoid multipart temporary-file
  spooling and is not claimed to be the most memory-efficient transport.
- Best-effort clearing releases application-owned QR buffers promptly, but
  Python, Pillow, ZXing-C++, and system allocators may create internal copies;
  allocator-level or forensic zeroization cannot be guaranteed.
- General message bare-domain extraction remains deferred. Messages recognize
  explicit HTTP(S) links, clearly bounded `www.` links, and a reviewed set of
  bare shortening domains. Screenshot OCR may additionally preserve
  public-suffix-validated bare domains because losing independently reliable
  URL evidence would incorrectly collapse an unsupported-language screenshot
  to insufficient evidence. Bare paths and query values are not retained.
- The 300,000-byte message HTTP envelope limit permits the maximum bounded
  fields even under conservative JSON Unicode escaping; the validated message
  body remains limited to 20,000 characters.
- Displayed sender, subject, and claimed organization are user-supplied bounded
  metadata. They are not authenticated technical headers, and the result never
  implies that they establish origin or identity.

## Sprint 4

- Before Sprint 5 accounts and anonymous-session authorization exist, the
  backend issues a 256-bit opaque temporary session identifier in the
  `X-QuishGuard-Temporary-Session` response header. The typed client retains it
  only in process memory and returns it on later API requests.
- The backend stores only the SHA-256 digest of that identifier and an
  allowlisted structured-result snapshot. It does not retain the raw token in
  the reference store or copy evidence `observed_value` fields into the
  educational snapshot.
- Temporary references use configurable development defaults of a fixed
  30-minute lifetime, 1,000-entry FIFO capacity, and 256 KiB maximum minimized
  snapshot size. Access does not extend expiry.
- Backend restart, expiry, deterministic capacity eviction, or loss of the
  in-memory frontend token makes educational retrieval unavailable. This is
  not production persistence or Sprint 5 authorization.
- `ENABLE_AI_INVESTIGATOR=false` means the tested deterministic Investigator is
  the primary experience. Setting it true is valid only when an approved
  provider implementation is explicitly injected; Sprint 4 supplies no real
  provider or provider credential.
- Optional provider calls default to a five-second limit and one retry only for
  timeout or typed temporary unavailability. Both values are bounded by typed
  settings and can be reduced for deployment or tests.
- Analysis-derived education is treated as private even though the minimized
  response omits raw input. Responses are never cacheable; static reviewed
  Learn content is public and uses a one-hour cache.
- Flutter deliberately uses a separate public GET path for Learn so the
  temporary-session bearer value is not sent to a cacheable public endpoint.
- Public Learn practice is evaluated locally from reviewed catalog content and
  is not claimed as persisted progress. Attempt persistence starts with the
  Sprint 5 account/session design.

## Sprint 5

- The verified local container toolchain is Docker Desktop 4.84.0.234817,
  Docker Engine 29.6.2, Docker Compose 5.3.1, and WSL 2.7.10 on Windows 11 x64.
- Development PostgreSQL uses `postgres:17.10-bookworm`; local mail capture
  uses `axllent/mailpit:v1.30.6`. Both bind only to explicit loopback ports.
- Local Compose credentials are random, ignored, and development-only. The
  committed example is intentionally unusable until the generator creates the
  ignored file.
- V1 account email is the login identifier. Its normalized comparison form
  uses NFC/case-folding for the local part and UTS-46/IDNA for the domain; this
  intentionally favors predictable uniqueness and does not claim universal
  provider case semantics.
- Web and native are selected by compiled client transport and distinct backend
  endpoints. A user-provided platform string and Origin-header absence never
  select bearer delivery.
- Web page restoration may replace the CSRF token for an already valid
  HttpOnly-cookie session. It does not rotate the credential or reassign
  analysis ownership.
- The anonymous Web cookie remains after login only to support explicit,
  unselected transfer preview. It is removed on account deletion and expires
  normally if the user declines transfer.
- Retention cleanup is an explicit scheduled command in V1 rather than a
  production queue. Operations must schedule `scripts/cleanup_retention.py`;
  API startup does not train models or launch a scheduler.
- Flutter account support defaults on for application builds and can be
  disabled with `--dart-define=ENABLE_ACCOUNT_SYSTEM=false` for the documented
  account-disabled compatibility flow.

## Sprint 6

- No approved empirical dataset or reviewed model artifact was supplied, so the
  approved Path B synthetic pipeline was implemented and the development
  predictor remains the product default.
- The committed fixture may be retained in repository history because it is
  locally authored, inert, nonprivate test data; this assumption does not extend
  to future external data.
- The configured Windows x86-64 CPython 3.12 scientific wheels are acceptable
  for pipeline verification and require no compiler. Training dependencies may
  coexist in the development virtual environment but are absent from the
  backend production lock.
- Fixed synthetic thresholds 0.35 and 0.70 are a predeclared mechanics policy,
  not empirically optimized product thresholds.
- Same-environment reproducibility is the acceptance target. Cross-platform
  byte equality is not assumed without a separate proof.
- The final-test override is acceptable only for an explicitly declared clean
  experiment run; routine unit tests use new isolated output/state paths.
- Operational final-test state is intentionally excluded from scientific
  digests, while its experiment/split/reason record remains mandatory.

## Sprint 7

- The release is a local **Development V1 / Research Demonstration Release
  Candidate**, not a public or production service. `research_demonstration` is
  the approved local release profile.
- Local performance budgets are regression signals on the documented laptop,
  not production capacity or network-latency objectives.
- Flutter Web on Windows 11/Chrome and an Android debug APK are the tested V1
  artifacts. iOS, desktop executables, physical-device operation, store
  packaging, and production signing are not assumed.
- Human assistive-technology and manual acceptance cannot be inferred from
  widget/API automation. Those rows remain pending until a named reviewer
  records direct observation.
- Exact Python version locks without per-artifact hashes are accepted only as
  the documented bounded low Sprint 7 residual; complete supply-chain
  reproducibility is not assumed.

## Human-review pre-RC correction

- Email ownership is not needed for any normal V1 feature, so `email_verified`
  remains dormant metadata and cannot gate login, Save, history, progress,
  transfer, settings, deletion, or learning.
- An 8-character minimum balances the approved student-project usability goal
  with exact-input Argon2id storage. V1 does not estimate password strength or
  impose composition rules.
- Automated contrast and widget checks are supporting implementation evidence.
  They do not replace the named human keyboard, zoom, visual, or screen-reader
  acceptance that remains pending.

## V2 Sprint 0

- Sprint 0 is documentation-only. Runtime version metadata remains `1.0.0` on
  the V2 branch until the first approved V2 runtime sprint; this does not make
  the branch another V1 release.
- The permanent public product name is unresolved. The approved temporary V2
  display name is `Security Analyzer — V2 Development Build`, but applying it
  is deferred to Sprint 1 so Sprint 0 changes no runtime behavior.
- The exact local storage implementation for approved signed-out presentation
  preferences will be selected in Sprint 1 using existing Flutter facilities
  where possible. No storage dependency is assumed or approved here.
- A future typed capability response is the preferred way to coordinate
  backend availability with Flutter presentation flags. Its route and schema
  are not assumed until designed and approved.
- “Internal preview” means an explicitly selected non-production development
  profile. Merely compiling a debug build does not automatically authorize
  disabled future-feature cards.
- The V2 architecture composes working V1 analyzer services; it does not assume
  every analyzer needs a duplicate `/api/v2` endpoint.

## V2 Sprint 2

- The path remains the private analysis reference, so the V2 response omits
  `analysis_id`; Flutter already retains the reference needed for retries,
  Knowledge Check, Today You Learned, and explicit Save.
- One to four detector-grounded Next Steps are sufficient. Optional Anatomy,
  Strategy, teaching, unavailable-check, and Safer Example sections may be
  absent or typed empty when the reviewed evidence/catalog cannot support
  them.
- Existing process-local analysis-reference retention is sufficient for this
  non-persistent composition sprint. A backend restart can remove Layer B,
  but the detector response already held by Flutter remains usable as Layer A.
- A shared `/api` cookie path is required for one secure Web session to
  authorize additive `/api/v1` and `/api/v2` routes. Host-only, HttpOnly,
  SameSite, production Secure, CSRF, CORS, expiry, and ownership behavior are
  otherwise unchanged.
- Top-aligned wide Anatomy cards are accepted instead of equal-height cards;
  stretching a horizontal row inside a vertical scroll view creates invalid
  unbounded-height constraints.

## V2 Sprint 3A

- Publisher/source metadata recorded on 2026-08-07 is treated as candidate
  documentation, not independently verified row-level evidence.
- Published counts, labels, sizes, and collection statements may change after
  approved acquisition and inspection; any difference requires a new approval
  record rather than silent correction.
- The proposed 60/15/10/15 group split is a pre-data default. It may change
  once before final-test sealing only if actual independent-group/class support
  makes it statistically untenable, with the reason recorded.
- The first message experiment is English-only because the current reviewed
  candidates and education/evidence system do not support a multilingual
  empirical claim. This is a research boundary, not a claim that other
  languages are less important.
- No source directory was created merely to demonstrate the documented future
  ignored layout.

## V2 Sprint 3B-URL

- The UCI donation date is the only published version/date basis; UCI exposes
  no separate immutable file version or reliable row-level time.
- Source values `0` and `1` map to `phishing_verified` and
  `legitimate_reference` respectively. The second term is not a safety claim.
- A path/query or source-format match alone is diagnostic, not a sufficient
  leakage edge. Anchored SimHash requires the additional frozen structural
  agreement recorded in the checkpoint report.
- Operational timing can vary and is excluded from the scientific digest.
- Strong single-source validation is assumed unsuitable for artifact approval
  when the scheme/TLD/domain shortcut gate is material, even if provisional
  row-level recall/FPR goals are met.

## V2 Sprint 3B-URL-R assumptions

- The HTTPS control applies one symmetric rule to both labels; its exclusion of
  49,063 phishing rows and zero legitimate rows is evidence of source
  construction, not evidence that HTTPS implies legitimacy.
- `frequent domain` means at least five validation rows and `rare domain` means
  exactly one. These are post-hoc concentration diagnostics, not selection
  strata or product categories.
- The top-ten phishing-domain exclusion is post-hoc and privacy-safe: ranks are
  reported, never domain values. It cannot be used to tune a candidate.
- A one-source format-cohort proxy is not source prediction or external
  generalization evidence.

## V2 Sprint 3B-URL-X0 assumptions

- Exact projected transfer means selected compressed Parquet chunks plus exact
  footer/trailer response-body bytes, excluding HTTP/TLS framing.
- `sha256` format does not establish semantics; target/class aggregate equality
  does not establish row alignment or campaign identity.
- Day-level train/test ranges sharing 2025-09-08 do not prove strict timestamp
  ordering. Peak working set is process evidence, not allocator tracing.

## V2 Sprint 3B-URL-X1 assumptions

- An evaluation row was eligible only after the frozen projection transformed
  its URL and the in-memory privacy quarantine found no declared sensitive
  pattern. Exclusion does not imply maliciousness or privacy harm.
- Registered-domain grouping is a defensible independence approximation, not
  proof of campaign or organizational independence. Effective-group counts are
  concentration diagnostics, not literal sample counts.
- Source dates and anonymous target ranks support only descriptive diagnostics;
  they do not establish collection chronology, attacker intent, or temporal
  generalization.
- Bootstrap intervals quantify frozen registered-domain resampling variation
  in this accepted population. They do not repair source shift or confer
  production validity.

## V2 Sprint 3B-URL-X2A assumptions

- Registered-domain, redacted-template, near-duplicate, and anonymous-target
  groups are conservative relationship approximations. They do not prove
  campaign, organization, sender, or attacker identity.
- The 4,000-row source/class-balanced character sample estimates collision and
  capacity behavior. It is not a full-corpus vocabulary census, performance
  estimate, or model-selection result.
- Full CSR byte figures and linear runtime extrapolations are planning
  estimates. X2B must measure actual vectorization, solver, temporary-copy, and
  peak-memory behavior before accepting an experiment matrix.
- Collection-date differences are descriptive source diagnostics and do not
  establish temporal ordering or generalization.
- The 70/15/15 whole-group allocation is suitable for future development,
  validation, and calibration comparisons. It is not a new final test and does
  not authorize tuning on a consumed or sealed source.

## V2 Sprint 3B-URL-X2B assumptions

- Development-source and group-bootstrap results estimate only the approved
  X2A population; they do not establish external, temporal, campaign, or
  production generalization.
- Character-only B1 contains none of the named engineered feature groups, so
  those removal ablations are not applicable rather than completed.
- The private X2A/X2B research data retention deadline is 2026-09-10 unless a
  separately approved phase explicitly extends it.
# Sprint 3C-A assumptions

- The accepted latency values are engineering targets; the mandatory request
  hard bound is 250 ms. Safety validation, SHA-256 verification, privacy
  normalization, and input bounds are not weakened to meet a target.
- Locally authored synthetic parameters are sufficient only to validate the
  loader/inference contract. They are not evidence of classifier quality.
- The already-approved Today You Learned runtime behavior is authoritative;
  Sprint 3C-A regenerated its stale checked-in URL fixture without changing
  product logic or an API schema.

# Sprint 3C-B1M-R assumptions

- The committed X2B implementation is the authority for calibration and
  threshold semantics where earlier prose used the ambiguous word `score`.
- A synthetic sparse float32 probe under the exact pinned estimators is valid
  evidence of native runtime dtypes, but it is not evidence of B1 performance
  or successful reconstruction.
- The expected private-database schema fingerprint can be derived from the
  committed schema initializer and partition-index code without opening the
  private database. A future approved preflight must still match it against the
  real file before model-input rows may be queried.
- The original X2B interpreter build and estimator binary are absent from the
  committed evidence. The only honest future claim is deterministic
  reconstruction in the newly frozen environment, not recovery of the
  original binary.

# Sprint 3C-B1M assumptions

- Run A and Run B byte identity, together with frozen aggregate metric parity,
  supports only the approved deterministic-reconstruction claim. It does not
  establish identity with the unretained X2B estimator or external validity.
- The 100 ms fresh-process artifact-load target remains provisional. Integrity,
  schema, path, numeric, and SHA-256 checks take priority over that target.
- The former private-data retention decision expired on 2026-09-10. The exact
  approved deletion manifest was executed on 2026-09-13, three calendar days
  late, with no extension approved. The retained canonical B1 artifact and
  aggregate evidence remain private, ignored, dark, and production-blocked;
  see `SPRINT_3_RETENTION_DELETION_REPORT.md`.

# Sprint 3C-B assumptions

- The stored 26-value lexical vector is sufficient for exact deterministic
  predictor/risk and confidence-level reconstruction, but not for recreating
  every full live evidence object. Authored URLs test that separate boundary.
- The validation partition's labels may support development-policy metrics but
  cannot supply scientific independence because the partition participated in
  X2B development.
- Frozen X2B calibration targets describe the calibration partition. New
  Brier/log-loss/ECE values on validation are reported as validation metrics,
  not compared as if they came from the same partition.

# Sprint 4A assumptions

- The governed OCR runtime is local Linux/amd64 development infrastructure;
  no ARM64, second-host, or public container distribution claim is made.
- Tesseract word confidence is only an OCR reliability signal. It is not a
  probability that content is phishing or that text is correct.
- Semantic visible-text analysis is English-only. Language-independent QR and
  parseable-domain evidence may remain useful when language is uncertain.
- The one-shot worker intentionally favors cross-request isolation over warm
  pooling. Docker/container startup is part of the measured request time.
- Human redistribution interpretation and human accessibility/usability review
  cannot be completed by automated tests and remain explicit human gates.

# Sprint 5A assumptions

- Reviewed deterministic language is sufficient to evaluate whether the
  interactive explanation structure adds product value before considering any
  external provider in a separate Sprint 5B decision.
- Server-side deterministic keyword resolution can safely map a bounded custom
  question only when an approved intent has adequate evidence; weak or
  unrelated matches should redirect rather than guess.
- A TestClient benchmark using reserved documentation-domain analyses is a
  useful local regression target for deterministic composition but does not
  represent deployed latency or concurrent load.
- The existing unified ownership resolver and in-process rate-control
  architecture are appropriate for this local V2 development checkpoint; no
  new production queue or external limiter is justified in Sprint 5A.

# Sprint 5B-1B-R assumptions

- The 16 eligible fixtures and 48 nonduplicated blinded comparisons provide
  reasonable support for the already-frozen human gate; this repair does not
  claim that the human gate has passed.
- The conservative four-characters-per-token prompt-envelope check is a local
  preflight bound, not measured OpenAI usage. A future authorized evaluation
  must still apply the exact frozen token and budget controls before each call.
- Legitimate defensive-education behavior is already represented throughout
  the normal eligible corpus, so a dedicated refusal probe would be redundant.

## Sprint 6A minor implementation assumptions

- `en-US` is the only Sprint 6A locale; localization is not implied by the
  versioned catalog shape.
- Twenty XP is a bounded completion marker, not a competitive reward system or
  mastery claim.
- A correct interaction provides one evidence point and a Knowledge Check two;
  best observed results are retained to avoid penalizing safe practice retries.
- The generated public catalog is small enough for a single bundled JSON asset;
  lesson detail remains lazily constructed by route.
- Previewing the four approved Game and Cyber History definitions is useful
  navigation preparation, but no preview card claims that gameplay or a
  simulation exists.
- Original educational content does not need an external license citation;
  factual and wording review remains part of human acceptance.

## Spot the Red Flags clarity correction — 2026-10-04

- The owner's latest approval covers all twelve Spot examples, including the
  two earlier pilots. Approved lessons and other games remain unchanged.
- Scenario background uses the existing optional `technical_detail` field;
  Spot presents it before the question, not as an optional post-answer fact.
- A phrase may be ordinary context without proving a message trustworthy.
  Fictional `.invalid` addresses are practice labels, never warning evidence
  merely because of that suffix. Comparisons name the independently known route.
- Correct findings turn green after checking, not immediately on selection.
  This means the learner identified a clue correctly, not that the message is safe.

## Spot video follow-up — 2026-10-04

- The latest owner request supersedes the above pre-question context display:
  show only concise selection instructions above the scene. Essential independent
  comparison facts become small saved-order/bookmark/loan-slip props in the scene.
- The video shows FRAUD DEPARTMENT in the bank example, not the parcel example.
  Rename that bank sender to Bank Account Alerts to make the distinction clearer.
- Remove the separate Spot explanation screen; retain inline answer explanations
  and the safe habit before Next example. Other games retain their existing flow.

## Decision stories batch 2 — 2026-10-04

- The latest approval authorizes the six remaining What Would You Do stories,
  not revisions to the two approved pilots, lessons or other games.
- Detailed native vector characters/settings keep identity stable without new
  media dependencies. Human review must determine whether the visual realism
  meets the owner's expectation; illustration is not presented as film.
- Minimal introductory instructions do not remove essential story dialogue,
  consequences, ending explanations or accessible motion controls.

## Character movement study — 2026-10-04

- Owner authorization is for one walk/stop/phone/read preview first, not another
  wholesale game rewrite. Review a standalone Flutter entrypoint before reuse.
- This remains original side-profile vector illustration, not motion capture or
  photorealistic video. Naturalness requires human review, not only passing tests.
- The owner's follow-up requests faster walking, a relaxed supporting phone grip,
  and window clipping. A readable, synchronized phone-screen close-up is planned
  for the actual story, not implemented as part of this movement-only revision.
- The second follow-up's supplied illustration is pose guidance only; it is not
  bundled or redistributed. The screen faces the character, so the audience sees
  the slim device edge. Lower foot clearance and smoother velocity are requested
  corrections to this study, not permission to roll it into every game.
- The owner rejected the extraction transition after revision 3: the phone slid
  through the hand and rotated independently. Preserve the final reference pose
  and gait while fixing continuous attachment; no game rollout is approved.

## One bank-story pilot — 2026-10-07

- The owner subsequently approved the corrected movement and requested one
  complete story, then a stop for approval. This authorizes only `wwyd_bank`,
  not a redesign of all decision stories or approval of the completed game.
- Reuse the existing three choices and six governed endings. The caller is on
  speakerphone; readable captions explain the call without adding sound or an
  unapproved phone-to-ear gesture. Masked codes/card details are fictional art.
- The isolated review uses the real bundled catalog/component and local scoring,
  but deliberately does not sign in or save progress. Product routing uses the
  same component only for the bank story. Live account persistence is outside
  this visual review's acceptance claim.

## Remaining decision stories — 2026-10-07

- After approving the bank pilot, the owner authorized all seven remaining
  stories and suggested two characters conversing. Use the QR student/staff
  scenario for that conversation without changing any choice or answer key.
- Different fixed palettes, hair, accessories, names and separately drawn
  settings build on the accepted movement rig. This is vector animation, not a
  promise of photorealistic people or unique motion capture for every character.
- A gallery using the actual scene component and catalog supports review without
  requiring Docker/login. Its progress is intentionally not saved. Live account
  persistence remains outside this visual-change verification scope.
- All current limitations and pending human checks are recorded in
  `V2_DECISION_STORIES_ENSEMBLE.md`; preserve unrelated edits to existing manual
  acceptance and known-limitations files.

## Main-app story rollout and History Lab planning — 2026-10-09

- The owner's explicit request to incorporate the stories authorizes their use
  in the normal game, following acceptance of the workstation revision. It does
  not authorize a new visual redesign or blanket approval of outstanding runtime
  gates. Preserve the approved story IDs, motion, choices and scoring.
- Docker unavailability does not authorize disabling accounts or simulating
  database saves. Existing anonymous bundled learning remains available, with
  live account/analysis limitations disclosed separately.
- This planning-only History Lab assumption is superseded by the owner's next
  directive: a cinematic documentary foundation and ILOVEYOU visual-pipeline
  pilot. October 8 is past; the old stretch target is not a delivery commitment.

## History Lab documentary pilot — 2026-10-09

- Use a 24-second silent, 16:9 opening to prove the new visual workflow, not the
  entire incident. Only verified history; no hypothetical choices or quizzes.
- No working Jitter connection was available. The expressly authorized fallback
  is editable SVGs, a storyboard, motion instructions and export requirements,
  not a homemade animation labeled as Jitter output.
- No export means no credible playback/FPS/memory claim. Source stills and
  transcript are preparation for reduced motion, not completed Flutter playback.

### Owner-approved artwork refinement 2

- Refine the computer close-up and geographic map first. Matching inset/inbox
  and resting-map frames inherit those components; this is not approval of the
  full documentary, motion quality or a broader visual redesign.
- Accurate general geography is distinct from outbreak evidence. The map may
  show sourced coastlines, but not inferred infection locations/routes/counts.
- Generic inbox labels remain illustrative. No sender, private message, exact
  historical screen or additional historical quotation is invented.

### Owner-authorized Remotion spike — 2026-10-09

- The latest instruction permits a separate 24-second Remotion prototype and
  Flutter playback proof, superseding the Jitter-only blocker for this spike.
- Reuse approved artwork and claim bindings. Counts, network geometry and
  timing remain editorial, not measured outbreak data.
- No Android phone was connected at preflight. Compilation is not playback,
  TalkBack, device memory or frame-rate acceptance.
- Use 1080p/30 fps for review; compare a bounded 60 fps return-shot sample.
- Keep the preview in a separate Dart entrypoint, not the product router. No
  narration, quizzes, progress persistence or other incidents.
- Package the existing Roboto family locally with its license: the real browser
  test found implicit Flutter fallback-font requests. No new typeface redesign.
- Package licensed Noto Sans Symbols as the isolated preview's explicit symbol
  fallback; retain font provenance and integrity hashes. This does not disable
  text fallback or remove screen-reader labels.

### History Lab owner revision R2 — 2026-10-09

- Owner requested simpler, more engaging text and a few seconds of multiplying
  email pictures over the world map. Keep the 24-second scope and approved art.
- The new overlay is an editorial picture of spread, not exact outbreak places,
  timing or counts. No new geographic claims or infection pins are authorized.

### History Lab connected chapter — 2026-10-09

- Owner approved extending the visual direction into message, attachment and
  spreading; final wording polish remains deferred, not factual accuracy.
- This bounded review is 105 seconds, including the untouched 24-second opening.
  The rest of the four-minute documentary is not implemented or approved here.
- Review remains isolated from the product; a local native-video review avoids
  changing the already-reviewed Flutter spike while the film is still growing.
- Contact entries and timings are illustrative; receiving a copy is not execution.

### History Lab damage/recovery continuation — 2026-10-09

- Owner approved continuing after reviewing the connected 105-second story.
  This next bounded review ends at 168 seconds; it does not complete the film.
- Existing footage stays unchanged. New repair drawings illustrate supported
  reports without inventing an individual victim, site, schedule, or full recovery.
- Wording is still subject to the agreed final copy pass; historical accuracy,
  plain definitions, and accessible playback are checked at this increment.

### History Lab closing chapter — 2026-10-09

- The owner approved the 168-second damage/recovery review and authorized the
  next chapter. Append the planned cost, wider lesson and ending to reach four
  minutes. Preserve the approved footage, not just its approximate composition.
- A complete story draft is not final wording acceptance, product integration,
  or a completed accessibility/device review. Stop again for owner review.
- Estimated loss is explained without inventing a dollar total. Reported
  warning problems and recommendations remain distinct from proven outcomes.

### ILOVEYOU cinematic refinement — 2026-10-10

- The owner explicitly retained "Once it was opened, the worm began to act."
  The preceding isolated attachment and conceptual execution animation supply
  the referent; email receipt alone is not depicted as execution. The source's
  opened-and-allowed-to-run qualification remains in the separate transcript.
- The owner approved 252 seconds (4:12), replacing the approximate 3–4 minute
  target. All 19 scene boundaries and the supplied wording are locked.
- This is a complete re-edit in a new composition/output directory, not a
  packet-copy extension. Previous accepted previews remain historical checkpoints.
- Scene counts, map positions, file tiles and building interiors are illustrative.
  HHS and NASA figures have independent source bindings; none is a global total.
- The film is silent-first. Physical Android playback and final human acceptance
  remain separate from desktop decoding and automated checks.

### ILOVEYOU final cinematic polish — 2026-10-10

- The final broad pass preserves all approved words and 252-second timing;
  display-only line breaks may improve composition. Visual counts remain symbolic.
- Physical Android playback cannot be inferred from Flutter compilation, widget
  tests or desktop video decoding. No attached Android device was detected.
- The new Flutter entry point is an isolated acceptance harness, not a new
  product route. Final human approval is not delegated to automated tests.

### ILOVEYOU owner-selected narration — 2026-10-10

- The owner selected the supplied full Max/Eleven v4 recording. This supersedes
  the proposed short-sample audition, not final narrated-film acceptance.
- Exact voice-library ID/settings and generation-plan rights are not inferred
  from the MP3 filename. Keep audio/media local and ignored pending confirmation.
- Offline known-script recognition supplies timing, not caption authorship or a
  human pronunciation audit. The 48 authored lines and 43 visual beats stay exact.
- Added silence keeps the original speaking speed; the narrated film is 251 s.
  Historical silent renders remain unchanged. Physical Android remains unverified.

### ILOVEYOU platform integration — 2026-10-10

- Owner approval now covers the complete narrated film and its main-platform
  integration. It is not substituted for physical Android or screen-reader review.
- The owner confirmed Free-plan generation. The film title includes
  `elevenlabs.io`; commercial use is not licensed. Intended public/competition
  distribution requires a separate rights check before release.
- Watching is not a scored lesson or a saved progress event. The bundled film
  does not need accounts, the catalog service, or an external provider.
- Generated MP4s stay local/ignored and must pass the packaging hash check.
  Approved text/timing and poster are tracked; no new narration is generated.

### WannaCry research and visual proof — 2026-10-11

- Owner approved the reachability correction and approximately 5–6 minute
  allowance for the complete 21-scene script. Only Phase A/B is implemented now.
- A detailed synthetic hospital plate plus editable screen/document layers can
  establish the opening without a human-animation rig. No real staff or patient
  identity is represented; character performance remains outside this proof.
- The 32-second silent proof is condensed, not the first 32 seconds of the final
  narration. Its text is explanatory, not synchronized spoken captions.
- The final production preserves existing no-completion-credit behavior unless
  separately approved. Exact Max voice/settings and distribution rights require
  confirmation before narration generation/public release.

### WannaCry visual correction — 2026-10-11

- Owner rejected the realistically rendered R1 setting. Everything should be
  clipart in an animated style; no raster/photo-like hospital is approved.
- R2 uses original editable vector characters and props with restrained motion.
  Bigger text has its own high-contrast band, not a small overlaid subtitle.
- This revises the same 32-second visual proof, not the frozen narration or
  authorization to build the full film. R1 assets remain archived, not reused.

### WannaCry reference clarification — 2026-10-11

- "The last one" explicitly means the approved ILOVEYOU film, not WannaCry R1.
  R3 supersedes R2's pale room, character and fixed bottom text band.
- Use illustrated objects, ILOVEYOU-style dark teal/cream, large serif text in
  negative space, and connected camera/file motion. No human appears.
- Existing narration, claims and proof-only scope remain unchanged. The
  full-film storyboard's staff staging is superseded by object-led staging.

### WannaCry daylight proof R4 — 2026-10-12

- The latest owner brief explicitly supersedes R3's ILOVEYOU palette and
  side-by-side composition. Bright modern hospital, no people, one camera journey.
- 35 seconds is within the approved 28–35-second proof limit. Full-film narration
  stays frozen; only the proof uses the ten exact owner-directed caption lines.
- Original SVG artwork and the already bundled Roboto fonts need no new external
  media service, narrator, account, runtime dependency or production integration.
- The appointment record has administrative fields only, not patient identity.
  Letter fragmentation is a visual metaphor; it is not an encryption algorithm.

### Homepage visual proof — 2026-10-12

- The owner's no-fine-print direction applies to the redesigned homepage, not
  to changing detector evidence, confidence, uncertainty, or release records.
- The approved next step is one isolated, connected homepage proof before wider
  polish. History Lab work remains paused until after the competition.
- Existing bundled fonts and original Flutter artwork suffice; no new assets or
  dependencies are required. See `HOMEPAGE_VISUAL_PROOF.md` for review boundaries.

### Homepage approval — 2026-10-13

- The owner approved the homepage with two copy corrections: `Detect something`
  replaces both `Check something` actions, and the curiosity/click eyebrow is
  removed. The approved layout becomes the default; no detector-result redesign
  is implied by permission to discuss that next step.

### Detector discovery experience — 2026-10-13

- The subsequent owner approval authorizes the concise, interactive results
  redesign across URL, QR, email, SMS and screenshot results. It does not
  authorize detector changes, providers, active inspection or History Lab work.
- Visual scenes use already-minimized structured evidence, not reconstructed
  private messages or retained images. Generic examples are clearly separate.
- One lesson recommendation follows the strongest non-user-provided finding;
  without usable evidence, Safe verification is an explicitly general option.
  Recommendations do not imply mastery or an authenticated progress update.
- The existing local screenshot feature flag remains off. Its new result
  presentation can be tested with fixtures without enabling an OCR runtime.

### Learning wording and app-wide theme — 2026-10-17

- Owner approval covers Investigator reliability, transferable learning recaps,
  input-dependent click-only transformations, and the homepage visual language
  across the app. Approved lesson/game scenes and History Lab films stay intact.
- "Official" means a hypothetical wording change, not verification of a sender.
  Supported English phrases receive bounded, context-specific rewrites; other
  wording receives an explicit support-team claim inside the example body.
  This is deterministic teaching, not LLM personalization or a universal rewrite.
- Original text is available only while the existing analysis view retains it.
  QR, screenshot and saved results without raw input still use clearly labeled
  teaching examples rather than reconstructed private submissions.
- Existing server request limits remain authoritative. Revisiting an already
  received answer should not consume another request. A fresh uncached question
  may still be limited; the app must show the actual retry window.

### Plain-language and lesson reading pass — 2026-10-17

- The owner approved clearer wording across the app and the homepage palette
  inside lessons. This permits editing teaching prose, not detector decisions,
  lesson scoring, evidence selection, authentication or closed research work.
- Keep definitions that teach unfamiliar technical ideas. Remove explanations
  of obvious visual metaphors, instructions to read text, and repeated caveats.
  Keep uncertainty where it changes how a user should interpret a result.
- Existing animations, character identity, lesson order and completion records
  remain intact. History Lab narration and production remain out of scope.

### Input identity in clue scenes — 2026-10-17

- The original input, not an extracted domain, identifies the current result.
  Text comes from the existing in-memory submission. Image submissions use the
  uploaded filename; their bytes still clear immediately after analysis.
- Results reopened without original input say it is unavailable. Do not rebuild
  a supposed original URL/message from partial evidence or start storing raw data.

### Age-inclusive lesson guidance — 2026-10-17

- Beginner-friendly lessons serve learners of any age, including adults and
  seniors. Simple language must not presume the learner is a child.
- School-based characters remain concrete examples, not assumptions about the
  audience. Guidance should name the relevant service or support team, with help
  from someone trusted as an option rather than an age-based requirement.

### Flashcard retirement and educational review — 2026-10-17

- “For now, take out the flashcards completely” removes every current user-facing
  flashcard entry, player and embedded activity. Preserve historical catalog and
  progress compatibility; do not delete owned records or migrate scored content.
- Review every main feature area with representative live journeys and existing
  tests. Clearly identify disabled features and untested branches rather than
  interpreting a passing test suite as proof of educational quality.
- Findings beyond flashcard removal are recommendations, not permission for a
  new redesign or changes to detector behavior. See `EDUCATIONAL_READINESS_REVIEW.md`.

### Approved educational corrections — 2026-10-17

- The owner's subsequent “Go ahead and fix the changes” approves findings 1–6
  in the educational readiness review, not another visual redesign or changes to
  classification, scoring, authentication or saved history.
- Extra lesson practice is optional and unscored. Completion is not proof of
  mastery. A new practice answer must not replace the original recorded answer.
- “Cyber Detective” is a naming proposal, not authorization for a rename. No
  availability search or brand migration was performed.

### CurrentZero and detector follow-up corrections — 2026-10-18

- The owner explicitly selected CurrentZero. Rename displayed branding, Web
  metadata, Android label, and current API metadata; preserve internal package
  identifiers, compatibility headers, historical records, and the V1 release.
- Detector quiz retries are practice, not a replacement for the recorded first
  answer. A new analysis must begin with no selected answer.
- Caution is not a reason to suppress Attack Anatomy, but a numeric destination
  alone is insufficient evidence of an attacker's intention.
- The owner subsequently approved QR link exercises using only the website
  address, with private details removed. Never expose the QR image or full
  private payload just to support an exercise.

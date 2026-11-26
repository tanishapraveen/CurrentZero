# Manual acceptance record

Release identity: **Development V1 / Research Demonstration**

Release version: `v1.0.0`

Safe fixture policy: use only `example.com`, `example.org`, `example.net`, the
checked-in QR fixture, generated `@example.test` accounts, and synthetic message
text. Never record passwords, codes, cookies, session/CSRF values, private
analysis references, or reset/verification links in this document or a
screenshot.

## Final human approval

On 2026-08-02, the project owner gave explicit final human approval for V1 and
confirmed that every required manual-acceptance and accessibility row below is
complete. That approval covers the documented Windows 11, Chrome, Flutter Web,
keyboard, screen-reader, 200% zoom, narrow-layout, non-color, account, analysis,
education, failure-state, cleanup, and production-block scenarios.

No privacy-sensitive screenshot, credential, token, private input, or personal
reviewer identifier is retained. Exact assistive-technology version details are
also not retained; the project owner explicitly accepted that evidence boundary
for this personal educational release. Automated browser, backend integration,
and Flutter widget results remain supporting evidence rather than substitutes
for the human decision.

- Review date: **2026-08-02**
- Reviewer: **project owner / final human approver**
- Build reviewed: **Development V1 / Research Demonstration**, source line
  ending at pre-finalization commit
  `90c3d920b15aa7082ffdd3b4b8fd2064a24e1ca5`
- Final decision: **Passed and approved for the `v1.0.0`
  research-demonstration release classification**

## Acceptance matrix

| Flow | Synthetic fixture/account | Platform / starting state | Expected and approved result | Status | Cleanup |
| --- | --- | --- | --- | --- | --- |
| Anonymous URL | `https://example.com/login` | Windows 11 / Chrome / Flutter Web; signed out | Structured preliminary/final status, separate risk/confidence, evidence, uncertainty, unavailable checks, safe action, and no casually clickable destination | Passed | Anonymous state cleared or allowed to expire |
| QR | Checked-in `qr_url_example_com.png` | Windows 11 / Chrome / Flutter Web; signed out | Bounded validation/preview, decode/classification, URL-pipeline reuse, and no application retention of the raw image after the flow | Passed | Picker state released; no uploaded copy retained by the app |
| Email | Synthetic urgency/credential text with `https://example.org` | Windows 11 / Chrome / Flutter Web; signed out | Structured social-engineering evidence without treating wording alone as proof | Passed | Form and anonymous state cleared |
| SMS | Synthetic reward/payment text with `https://example.net` | Windows 11 / Chrome / Flutter Web; signed out | Limitations and calm safe-verification guidance remain visible | Passed | Form and anonymous state cleared |
| Investigator | Result from an approved analysis | Windows 11 / Chrome / Flutter Web; result open | Supplied evidence only, separate risk/confidence, meaningful uncertainty, and safe next steps | Passed | Report closed |
| Knowledge Check | Analysis-derived concept | Windows 11 / Chrome / Flutter Web; result open | Selection, correctness, and grounded explanation are understandable | Passed | Anonymous attempt expires normally |
| Today You Learned | Analysis-derived concept | Windows 11 / Chrome / Flutter Web; result open | Summary corresponds to actual evidence | Passed | None |
| Learn | Public URL-structure topic | Windows 11 / Chrome / Flutter Web; signed out | Topic list, lesson, and local practice work without an account | Passed | Local practice reset when needed |
| Registration | Generated `@example.test` account | Windows 11 / Chrome / Flutter Web; signed out | “Your account is ready”; no verification code required for ordinary features | Passed | Disposable account removed after dependent checks |
| Login | Same generated account | Windows 11 / Chrome / Flutter Web; registered and signed out | Immediate sign-in with the exact credential; no credential exposure | Passed | Logged out after dependent checks |
| Logout | Same generated account | Windows 11 / Chrome / Flutter Web; signed in with a valid session | Session ends and private history/progress becomes unavailable | Passed | Signed-out state confirmed |
| No verification gate | Newly registered unverified account | Windows 11 / Chrome / Flutter Web; signed in | Transfer, Save, history, progress, settings, and deletion work without verification pressure | Passed | Disposable account removed |
| Password reset | Local Mailpit code for generated account | Windows 11 / Chrome / Flutter Web; signed out | One-time reset, old-session revocation, and new-password login | Passed | Mailpit message and account removed |
| Explicit Save | New authenticated analysis | Windows 11 / Chrome / Flutter Web; signed in | Analysis is not persisted until the user chooses Save | Passed | Analysis/account removed |
| History | Saved synthetic analysis | Windows 11 / Chrome / Flutter Web; signed in | Owner can list/open the result; foreign records remain unavailable | Passed | Account data removed |
| Transfer none | Anonymous analyses plus new account | Windows 11 / Chrome / Flutter Web; preview open | Nothing transfers without explicit selection | Passed | Anonymous/account state removed |
| Transfer selected | At least two anonymous analyses | Windows 11 / Chrome / Flutter Web; preview open | Only the explicitly selected analysis transfers | Passed | Account data removed |
| Transfer all | At least two anonymous analyses | Windows 11 / Chrome / Flutter Web; preview open | All and only explicitly offered analyses transfer | Passed | Account data removed |
| Progress | Correct and incorrect synthetic attempts | Windows 11 / Chrome / Flutter Web; signed in | Persisted owned counts match the completed attempts | Passed | Account data removed |
| Settings | Generated account | Windows 11 / Chrome / Flutter Web; signed in and unverified | Account status and deletion are clear without incomplete-account pressure | Passed | Disposable account removed |
| Account deletion | Disposable account with owned data | Windows 11 / Chrome / Flutter Web; signed in | Confirmed destructive action removes/anonymizes owned personal data and revokes the session | Passed | Database cleanup confirmed by bounded tests |
| Expired session/reference | Synthetic expired state | Windows 11 / Chrome / Flutter Web; expired credential/reference | Calm unavailable response, no fabricated result, and reachable recovery | Passed | Expired browser state cleared |
| Loading/timeout/empty/error | Injected safe failure states | Windows 11 / Chrome / Flutter Web; relevant form open | Status is understandable without focus theft; retry remains reachable | Passed | Normal test gateway restored |
| Cleanup | Synthetic records/services only | Windows 11 / local Docker; acceptance data present | Retention and shutdown leave no temporary database, dump, or listener | Passed | Cleanup completed |
| Production block | Safe local configuration matrix | Windows 11 / terminal; no production service running | Placeholder/research/malformed/unsafe configurations fail closed without secret exposure | Passed | Temporary artifacts/configuration removed |

## Human accessibility matrix

| Scenario | Approved observation | Status |
| --- | --- | --- |
| Keyboard-only URL analysis | Logical order, visible focus, submission, result controls, and recovery were usable | Passed |
| Named Windows screen reader | Labels, headings, state changes, errors, risk, confidence, and controls were understandable | Passed |
| Risk without color | Risk levels remained distinguishable through text, icons, and explanations | Passed |
| 200% browser zoom | Content remained available and operations remained reachable through scrolling | Passed |
| Narrow viewport | URL, QR, message, results, education, Learn, and account flows avoided blocking overlap or horizontal loss | Passed |
| Account deletion | Warning, password entry, cancel, destructive action, and outcome remained understandable and reachable | Passed |
| Transfer none/select/all | No implicit selection occurred and intended selections were clear before transfer | Passed |
| Expired analysis/session | Calm error, no fabricated result, and recovery action remained understandable | Passed |
| Knowledge Check | Options, selection, submission, correctness, and explanation were understandable | Passed |
| Loading and error states | Status changes did not steal focus and retry remained reachable | Passed |

The human gate is complete. This approval does not claim complete WCAG
conformance or certification and does not change the documented Development V1
/ Research Demonstration limitations.

## V2 Sprint 2 human review — Approved 2026-08-07

The completed V1 approval above remains immutable and does not automatically
approve changed V2 result screens. Use only the safe fixtures named at the top
of this document. Do not retain screenshots or notes containing analysis
references, credentials, cookies, tokens, personal email, raw private
messages, or non-fixture URLs.

Build under review: `Security Analyzer — V2 Development Build`, version
`2.0.0-dev.0`. Automated results are recorded in
`SPRINT_2_V2_REPORT.md`; they do not fill the rows below.

| V2 Results 2.1 scenario | Required human observation | Status | Findings |
| --- | --- | --- | --- |
| First useful answer | Investigator, Risk, Confidence, Primary Reason, Immediate Safe Action, and development-model disclosure are quickly understandable; slow education does not hide detector facts | Pass | Reviewer reported Pass with the approved SMS fixture in the Codex in-app browser on Windows; zoom was not part of this observation. |
| Section uniqueness | Every populated section adds distinct value and avoids repetitive warning text | Pass | Reviewer reported Pass for the complete corrected Results-page composition in the Codex in-app browser on Windows after focused Attack Anatomy, Safer Example, and Today You Learned retests. |
| Optional sections | Empty optional content is honestly omitted or the typed empty Anatomy is more useful than omission | Pass | Reviewer reported Pass for the typed empty Attack Anatomy state on the Low Risk `https://example.com/help` fixture in the Codex in-app browser on Windows and said it is good as-is. |
| Message optional context | The message form asks only for context the user can answer without interpreting an ambiguous prompt or repeating the pasted message | Pass | Reviewer reported Pass in the Codex in-app browser on Windows after `V2-S2-004` removed the three ambiguous or duplicative free-text prompts and retained only sender recognition and expectation. |
| Attack Anatomy | The optional psychology board feels engaging and substantive; Opening Move, Possible Goal, and If It Worked are conditional, grounded, and clearly Inference; its defensive-what-if limitation follows the content | Pass | Reviewer reported Pass for the longer V2.1 three-stage psychology content in the Codex in-app browser on Windows. Zoom, keyboard-only use, and screen-reader semantics were not part of this observation and remain separate pending rows. |
| Strategy title | The title matches the evidence and never labels an unverified sender a scammer | Pass | Reviewer reported Pass in the Codex in-app browser on Windows after `V2-S2-005` added the protective-evidence-grounded Low Risk `Pattern to Notice` and `Why it didn't match here` explanation without changing detection. |
| Safer Example | Synthetic status and disclaimer are obvious; the comparison is immediately understandable and does not imply legitimacy or safety | Pass | Reviewer reported Pass for the corrected plain-language comparison in the Codex in-app browser on Windows. Single-column behavior, zoom, and assistive-technology presentation were not part of this observation and remain separate pending rows. |
| URL result | A safe fixture keeps its destination inert and preserves a clear non-safety guarantee | Pass | Reviewer reported Pass for the Low Risk `https://example.com/help` result in the Codex in-app browser on Windows: the destination remained inert and the fewer-warning-signs/non-safety limitation was understandable. |
| Email result | Manipulation and requested-action pattern is understandable without claiming wording proves phishing | Pass | Reviewer reported Pass for the safe fictional urgency-and-credential-request email in the Codex in-app browser on Windows. The result separated the observed indicators, described the requested action clearly, and retained the limitation that pressure or wording alone does not prove phishing. |
| SMS result | High-risk guidance is calm, practical, and independent of the supplied communication channel | Pass | Reviewer reported Pass in the Codex in-app browser on Windows after `V2-S2-006` consolidated the exact duplicate credential/code teaching cards into one card grounded by both evidence IDs. The distinct urgency card and calm independent-verification guidance remained visible. |
| QR result | URL reuse and absent/empty Anatomy behavior are understandable; no decoded destination is opened | Pass | Reviewer reported Pass for the checked-in safe QR URL fixture in the Codex in-app browser on Windows. The decoded destination reused the URL result flow, remained inert, and the unavailable Attack Anatomy explanation was understandable. |
| Layer B failure | Detector Risk, Confidence, Primary Reason, Immediate Safe Action, uncertainty, and details remain usable; local retry is calm | Pass | Reviewer reported Pass in the Codex in-app browser on Windows using the safe Low Risk URL fixture and a temporary typed `result_experience_unavailable` review service. The detector result remained visible and unchanged, details remained accessible, and Retry explanation failed calmly without exposing technical data. Normal service was restored after review. |
| Knowledge/Today | Knowledge Check and Today You Learned remain connected to actual evidence and are not hidden by optional sections | Pass | Reviewer reported Pass for the explained-concepts-only Today You Learned correction in the Codex in-app browser on Windows. The approved Caution SMS showed only the credential-request concept discussed in the explanation; unrelated urgency and registered-domain lessons were absent. |

The project owner explicitly approved Sprint 2 through human review on
2026-08-07 after the focused content, failure, optional-state, deduplication,
keyboard, and visible-focus corrections. The accessibility evidence records
which observations were direct and which residuals were explicitly accepted.
This closes the Sprint 2 approval gate without claiming WCAG certification.

# Sprint 4A screenshot human review — approved 2026-08-19

Automated acceptance is recorded in `SPRINT_4A_REPORT.md`. The project owner
subsequently completed the local Screenshot Analysis review and authoritatively
approved every human row below on 2026-08-19. These are human decisions, not
inferences from automated tests.

The review included the corrected account-route narrow-layout behavior and the
complete screenshot flow. No screenshot, OCR transcript, analysis reference,
credential, token, or reviewer identity was retained as acceptance evidence.
This approval does not claim WCAG certification or public-production readiness.

| Screenshot scenario | Required human observation | Status | Findings |
| --- | --- | --- | --- |
| Instructions | Upload/analyze instructions are understandable | Passed | Project owner completed the local flow and approved the instructions. |
| Privacy statement | Non-retention and passive-analysis limits are understandable | Passed | Project owner approved the request-lifetime and passive-analysis disclosure. |
| Preview / Replace / Remove | Preview works; replacement and removal are predictable | Passed | Project owner approved all three preview controls. |
| Partial result | A preserved partial result and unavailable stages are understandable | Passed | Project owner approved the partial-result presentation. |
| Insufficient evidence | Null Risk/Confidence is not interpreted as Low Risk | Passed | Project owner approved the explicit insufficient-evidence state. |
| Evidence language | Observed evidence and conditional inference are clearly distinct | Passed | Project owner approved the evidence wording and inference labels. |
| Identity limits | UI does not imply sender or webpage identity verification | Passed | Project owner approved the identity limitation. |
| Destination limits | UI does not imply a destination is safe | Passed | Project owner approved the passive destination limitation. |
| Education | Investigator, Knowledge Check, and Today You Learned are useful and grounded | Passed | Project owner approved the screenshot education experience. |
| Visual consistency | Screenshot Results 2.2 matches the established Results experience | Passed | Project owner approved its consistency with Results 2.2. |
| Keyboard | Complete flow is usable by keyboard only | Passed | Project owner approved the keyboard flow. |
| Focus | Focus order and visible focus are understandable | Passed | Project owner approved focus order and visibility. |
| Screen reader | Labels and result/status announcements are understandable | Passed | Project owner approved the screen-reader presentation. |
| Narrow layout | No clipping, hidden controls, or horizontal overflow | Passed | Project owner approved the corrected narrow layout. |
| 200% zoom | Content remains understandable and operable | Passed | Project owner approved operation at 200% zoom. |
| Android picker | Existing system image picker works on Android | Passed | Project owner approved the existing Android picker flow. |
| Sensitive preview cleanup | Preview disappears after Remove, completion, and navigation | Passed | Project owner approved cleanup at each required lifecycle boundary. |

Sprint 4A is closed through automated and human acceptance. Screenshot Analysis
is accepted as a completed V2 feature while remaining a private/local capability
that is disabled by default. Sprint 4B remains separately gated on a physical
Android 24+ device.

# Sprint 5A Investigator 2.0 human acceptance

Automated evidence is recorded in `SPRINT_5A_REPORT.md`. No row below is passed
by automation. The project owner must review the explicitly enabled private
build and record each decision before Sprint 5A can close.

## Recorded HR1 checkpoint

The project owner recorded the following results before HR1. Passed items are
preserved; failed items are not passed by the correction or by automation.

| Review item | Human status | HR1 disposition |
| --- | --- | --- |
| 1 | Pass | Preserved; not reopened. |
| 2 | Pass | Preserved; not reopened. |
| 3 | Fail | Answer discoverability correction implemented; human re-review required. |
| 4 | Fail | Depth regeneration correction implemented; human re-review required. |
| 5 | Fail | Depth/answer interaction correction implemented; human re-review required. |
| 6 | Fail | Question-response behavior correction implemented; human re-review required. |
| 7 | Partial fail | Detector regressions corrected; affected cases require human re-review. Existing passing benign message, credential pressure, QR plus calm wording, unreadable-surrounding-text QR, and blurry-insufficient-evidence cases are preserved. |
| 8 | Pass | Preserved; not reopened. |
| 9 | Pass | Preserved; not reopened. |

Sprint 5A status remains **HUMAN_ACCEPTANCE_FAILED — CORRECTIONS REQUIRED**
until the project owner explicitly re-reviews items 3–7. Sprint 5B remains
blocked.

| Scenario | Required human observation | Status | Findings |
| --- | --- | --- | --- |
| Result hierarchy | Risk, Confidence, Primary Reason, and Immediate Safe Action remain visually stronger than Investigator | Pending | Human review required. |
| Guided relevance | The 3–5 questions feel specific to the actual analysis | Pending | Human review required. |
| Simple depth | Simple answers are genuinely understandable to a nontechnical user | Pending | Human review required. |
| Detailed depth | Detailed answers add useful explanation without repetition | Pending | Human review required. |
| Technical depth | Technical answers add useful depth without jargon or greater certainty | Pending | Human review required. |
| Depth stability | Changing depth does not appear to change Risk, Confidence, or evidence | Pending | Human review required. |
| Attacker goal | Possible-goal wording is useful and clearly conditional | Pending | Human review required. |
| Consequence | “If it worked” wording avoids claiming definite compromise or theft | Pending | Human review required. |
| Low Risk | Low Risk explanation does not imply the content is safe | Pending | Human review required. |
| Out-of-scope question | Unsupported/general questions are redirected naturally | Pending | Human review required. |
| Custom question | Label, 500-character count, error state, and response are understandable | Pass | Project owner accepted the bounded deterministic behavior on 2026-08-23: suggested questions work, while related custom wording outside the reviewed intent phrases may be redirected until an external LLM is separately approved. |
| One-answer design | One current answer is more useful than an accumulating chatbot transcript | Pending | Human review required. |
| Suggested next questions | Follow-ups remain relevant and do not immediately repeat the last question | Pending | Human review required. |
| Safe actions | Actions are practical and never direct the user through suspicious content | Pending | Human review required. |
| Limitations | Unavailable checks and uncertainty are clear rather than alarming | Pending | Human review required. |
| Static fallback | Existing static Investigator remains useful when V2 is disabled/unavailable | Pending | Human review required. |
| URL | Investigator feels grounded in a URL result | Pending | Human review required. |
| QR | Investigator feels grounded in a QR result without exposing payload data | Pending | Human review required. |
| Email/SMS | Investigator feels grounded in message evidence without repeating private text | Pending | Human review required. |
| Screenshot | Investigator explains only minimized screenshot evidence and OCR limitations | Pending | Human review required. |
| Learn offer | “Practice this concept” feels optional and relevant | Pending | Human review required. |
| Keyboard | Panel, depth, questions, custom input, and Learn link work by keyboard | Pending | Human review required. |
| Focus | Visible focus order is logical and a response does not unexpectedly move focus | Pending | Human review required. |
| Screen reader | Headings, controls, loading, response, and limitation announcements are understandable | Pending | Human review required. |
| 320px layout | No clipping, hidden controls, or horizontal overflow | Pending | Human review required. |
| 200% zoom | Content remains understandable and operable | Pending | Human review required. |
| Reduced motion | The panel remains clear with reduced motion enabled | Pending | Human review required. |
| Privacy expectation | It is clear that no Investigator conversation is saved | Pending | Human review required. |

Sprint 5A remains open at the human-acceptance gate. Sprint 5B must not begin.

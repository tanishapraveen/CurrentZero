# Accessibility evidence

QuishGuard V1 targets and tests applicable WCAG 2.2 Level AA behavior. This is
not a claim of complete WCAG conformance or certification. The evidence below
separates repeatable automated checks from final human review.

## Automated evidence

The Flutter widget suite uses deterministic local fakes and no destination
requests. It verifies:

- keyboard focus moves from the account email field to the password field;
- anonymous transfer starts with no selected analyses and supports explicit
  individual selection, including selection of every offered item;
- deletion presents a labeled confirmation, accepts a password only in the
  confirmation dialog, and returns calm completion text;
- the account page remains scrollable at a 320-by-640 logical viewport with a
  200% text scale and no layout exception;
- loading, failure, and completion notices expose live-region semantics;
- risk and confidence remain separate text labels, with icons and explanatory
  copy so meaning does not depend on color;
- the Low Risk presentation explicitly says it is not a safety guarantee;
- reduced-motion loading, narrow education layouts, Knowledge Check selection
  and feedback, expired-reference recovery, and retryable errors are covered;
- semantic yellow selections remain labeled in text and selection semantics;
  computed contrast tests enforce at least 4.5:1 for the approved yellow/dark
  and primary-text/caution-surface combinations; and
- yellow focus borders use a centralized semantic token while primary actions
  remain blue; Caution remains a text label with direct action copy.

The accessibility changes also removed a lifecycle defect: controllers owned by
account dialogs could be disposed while the closing animation still referenced
them. Deletion and password-reset dialogs now capture bounded field values
without prematurely disposed controllers. Email verification is not in the V1
UI.

On 2026-08-01, Flutter static analysis completed with no issues and the complete
gate passed 68 tests. The focused regressions cover real form-field errors,
account-ready onboarding, password clearing, immediate progress refresh, the
first-viewport decision summary, narrow teaching layout, 200% text scaling,
live regions, and non-color Risk/Confidence labels. Computed ratios were
14.41:1 for near-white text on the caution surface, 14.67:1 for semantic yellow
on the black canvas, and 10.01:1 for yellow on the selection surface. All exceed
the documented 4.5:1 normal-text target. A rebuilt release Web flow logged no
browser warnings or errors.

## Final human review

On 2026-08-02, the project owner explicitly completed and approved the required
human accessibility matrix for the Development V1 / Research Demonstration
release. The review covered the documented Windows 11 and Chrome release flow,
keyboard-only operation, a named Windows screen reader, visible focus, 200%
browser zoom, narrow layout, non-color status meaning, account deletion,
transfer choices, expired states, Knowledge Checks, and loading/error states.

| Scenario | Expected | Human result | Status |
| --- | --- | --- | --- |
| Keyboard-only URL analysis | Logical focus order, visible focus, submit and result controls usable | Matched expected behavior | Passed |
| Screen reader | Labels, headings, status changes, field errors, risk, confidence, and buttons announced meaningfully | Matched expected behavior | Passed |
| Risk without color | Low Risk, Caution, and High Risk distinguishable through words, icons, and explanation | Matched expected behavior | Passed |
| 200% browser zoom | No lost content or blocked operation; scrolling remains available | Matched expected behavior | Passed |
| Narrow viewport | URL, QR, message, result, education, Learn, and account flows avoid blocking overlap or horizontal loss | Matched expected behavior | Passed |
| Account deletion | Warning, password field, cancel, destructive action, and outcome understandable and reachable | Matched expected behavior | Passed |
| Transfer none / select / all offered | Nothing selected implicitly and every chosen item clear before transfer | Matched expected behavior | Passed |
| Expired analysis/session | Calm error, no fabricated result, and understandable recovery | Matched expected behavior | Passed |
| Knowledge Check | Options, selected state, submit state, correctness, and explanation understandable | Matched expected behavior | Passed |
| Loading and error states | Status changes understandable without focus theft; retry reachable | Matched expected behavior | Passed |

No screenshot, credential, private input, personal reviewer identifier, or exact
assistive-technology version is retained. The project owner explicitly accepted
that evidence-minimization boundary. Finding `S7-A11Y-004` is closed by completed
human review and explicit approval, while the no-certification limitation
remains.

## V2 Sprint 2 accessibility evidence

Automated checks passed for one shared URL/QR/email/SMS result implementation,
including semantic headings, textual Risk/Confidence explanations, grouped
ordered Anatomy, explicit Observed/Inference labels, decorative arrows,
expanded/collapsed state announcements, no forced focus on async composition,
keyboard expansion, static reduced-motion loading, 320-pixel width with 200%
text scaling, and the corrected 1,200-pixel wide Anatomy layout. The real Web
E2E completed every analyzer and account-owned Save/history flow without a
Flutter exception after the wide-layout fix.

These automated results support the changed V2 human gate. The project owner
explicitly approved Sprint 2 on 2026-08-07 after direct keyboard and visible-
focus retesting. Rows not individually observed were accepted as bounded
development evidence gaps, not represented as completed direct observations.

| V2 scenario | Required direct observation | Human result | Status |
| --- | --- | --- | --- |
| Keyboard-only shared result | Logical stable order; all optional/expandable controls and retry reachable; no focus theft when Layer B arrives | Reviewer reported Pass in the Codex in-app browser on Windows 11 at default zoom using Tab, Shift+Tab, Enter, Space, and Escape on the approved safe Caution SMS flow. Controls were reachable in logical order, result arrival did not steal focus, and menu dismissal returned focus. No screen reader was used for this observation. | Pass |
| Visible focus | Focus indicator remains visually clear, never disappears during keyboard navigation, and follows the visual/reading order | Reviewer reported Pass in the Codex in-app browser on Windows after the focused correction. The observed sequence was Back, one Profile stop, Email, SMS, and the message field, with a continuously visible indicator and no duplicate Profile stop. | Pass |
| Named screen reader | Investigator, Risk, Confidence, Primary Reason, action, model disclosure, Anatomy order/basis, section state, Knowledge Check, and error/retry are announced meaningfully | Not individually observed; the project owner explicitly accepted this evidence gap for the V2 development sprint. Automated semantics remain supporting evidence only. | Accepted limitation |
| Risk/confidence without color | Meaning and difference remain clear through words, icons, and explanations | Not individually observed; the project owner explicitly accepted the automated non-color evidence for this development sprint. | Accepted limitation |
| 200% browser zoom | First useful answer and every section/control remain reachable without horizontal loss | Not individually observed; the project owner explicitly accepted the automated 200% layout evidence for this development sprint. | Accepted limitation |
| Narrow viewport | URL, QR, email, and SMS results avoid overlap, clipped action, or inaccessible navigation | Not individually observed; the project owner explicitly accepted the automated narrow-layout evidence for this development sprint. | Accepted limitation |
| Reduced motion | Loading and result arrival remain understandable with no required motion or disruptive jump | Not individually observed; the project owner explicitly accepted the automated reduced-motion evidence for this development sprint. | Accepted limitation |
| Anatomy semantics | The collapsed/expanded state is announced; psychology tiles read logically; all hypothetical stages announce Inference; the closing defensive-what-if limitation is understandable | Direct content comprehension passed; a named-screen-reader pass was not individually observed and was explicitly accepted as a development evidence gap. | Accepted limitation |
| Layer B failure/retry | Layer A remains readable; failure is calm; retry is reachable and does not move focus unexpectedly | Direct failure/retry comprehension passed; assistive-technology behavior was not individually observed and was explicitly accepted as a development evidence gap. | Accepted limitation |
| Safer Example | Comparison does not depend on left/right position, color, or visual grouping alone | Direct comprehension passed; 200%/named-screen-reader behavior was not individually observed and was explicitly accepted as a development evidence gap. | Accepted limitation |

No complete WCAG conformance or certification is claimed. V1 human approval
remains closed and unchanged; V2 Sprint 2 human review is approved with the
explicitly recorded development evidence limitations above.

## Sprint 5A-HR1 automated evidence

Focused widget tests verify that a returned Investigator answer follows the
triggering controls in logical order, does not receive focus automatically,
has one polite loading/completion state, remains keyboard-focusable, and
replaces rather than accumulates. The returned-answer layout is exercised at
320 pixels with 200% text. Insufficient-evidence results omit misleading normal
question controls and retain the detector result.

These checks do not pass the human gate. Human checklist items 1, 2, 8, and 9
remain passed; items 3–6 remain failed and item 7 remains partial-fail until the
project owner performs the focused HR1 re-review. No named-screen-reader or
complete WCAG conformance claim is made.

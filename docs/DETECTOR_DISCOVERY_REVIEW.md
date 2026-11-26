# Detector discovery experience — October 13, 2026

Historical implementation report. The October 14 owner-requested clarity
revision supersedes the generic exercise and visible wording described below;
see `DETECTOR_CLARITY_REVIEW.md` for current behavior and verification.


Status: implementation and final Web build complete; browser verification partial.
Human visual acceptance pending. Updated October 14, 2026.

## Approved scope

One shared presentation for URL, QR, email, SMS and screenshot analysis:

1. Risk and confidence stay separate; the main finding, authoritative action and
   uncertainty remain visible before optional education.
2. Navy, warm cream, pale blue and yellow follow the approved homepage.
3. Context-specific evidence scenes reveal the top three actual clues, with
   all remaining clues available. No private submission is reconstructed.
4. How it works offers a controlled visual Attack Anatomy, when the supplied
   evidence supports one, plus the existing Pattern to Notice explanation.
5. Try a change uses a clearly made-up message to show that a different appearance
   does not prove trust. It never recalculates or alters the real result.
6. Compare an example, Ask a question and Quick check are optional panels.
   Knowledge Check scoring and progress use the existing service unchanged.
7. Today You Learned references a concept actually explained on this screen.
8. One relevant lesson opens in the existing Learn section using guarded navigation.
9. Full evidence/teaching detail, unavailable checks and technical/model metadata
   remain accessible without dominating the main result.

## Boundaries and limitations

- No backend, detector, classification, confidence, ownership, CSRF, cookie, CORS,
  API schema, result version, policy, model, lesson or game content changes.
- No provider calls, active destination contact, new raw-data storage, external
  artwork, tracking, new dependencies or new research artifacts.
- The scene shows evidence summaries, not the complete original message/image.
  URLs and observed values are inert text, never clickable destinations.
- Known evidence IDs have concise reviewed presentation wording. Less common
  findings retain their exact existing server explanation; some remain longer.
- Anatomy animation is an educational illustration of the supplied possible
  sequence, not a claim that a destination was opened or an account compromised.
- What-if activities are general synthetic teaching examples selected by concept,
  not personalized rewrites or new detector evaluations.
- Recommendation is a deterministic topic match, not an adaptive curriculum.
  It does not use personal history or require an account. The bundled catalog
  supplies the real title/duration; missing/disabled catalog hides the link.
- Screenshot results are implemented and fixture-tested, but screenshot analysis
  remains disabled in the preserved live runtime profile.
- History Labs remain paused. V1 release tag and commit remain immutable.
- Pre-existing dirty documentation, moved/deleted screenshot fixtures and unrelated
  project folders are preserved and excluded from this checkpoint's commit.

## Human review

Use the real app at `http://127.0.0.1:7357/`.

1. Analyze `https://example.com/help`. Check the Low Risk explanation, separate
   confidence, actual observations, uncertainty and relevant lesson.
2. Analyze `https://paypal.example.com.security-check.invalid/login` as inert text
   only. Check its website clues and conditional Anatomy without opening the URL.
3. SMS: `TEST EXAMPLE: Urgent! Reply with the code to verify your account.`
   Select each clue, open How it works, play/pause/step; try a change and confirm
   risk/confidence stay unchanged.
4. Email: `TEST EXAMPLE: Official notice. Enter your password immediately to verify
   your account.` Confirm email-specific framing and a credential-related lesson.
5. Upload the repository's safe QR fixture; confirm it reuses the same result flow.
6. Use Compare an example, Ask a question, and Quick check. Submit an answer and
   check that feedback appears without an extra screen.
7. Open the suggested lesson, then return. Check unsent-edit confirmation if the
   analysis input was edited after submission.
8. Review at phone width, 200% text, keyboard only and reduced motion. The primary
   answer must not require animation, a quiz or opening optional panels.

Human review is not inferred from automated or agent-browser checks.

## Commands

From `frontend` (installed toolchain `C:/Users/Rinay/Tools/flutter/bin`):

```powershell
dart format lib/features/results_experience lib/core/navigation/app_shell.dart test/result_discovery_test.dart test/result_experience_view_test.dart test/analyzer_results_v2_integration_test.dart
flutter analyze --no-pub
flutter test --no-pub --reporter expanded
flutter build web --release --no-pub --no-web-resources-cdn --no-wasm-dry-run --output build/web-home-review --dart-define=API_BASE_URL=http://127.0.0.1:8000 --dart-define=ENABLE_ACCOUNT_SYSTEM=true --dart-define=ENABLE_V2_LEARNING_STUDIO=true --dart-define=ENABLE_INVESTIGATOR_V2=true
```

From repository root:

```powershell
.\.venv\Scripts\python.exe -m pytest backend/tests/test_result_experience_service.py backend/tests/test_result_experience_schemas.py backend/tests/test_result_experience_api.py backend/tests/test_investigator_v2_contracts.py -q --no-cov
```

## Verification evidence

### Automated checks

- Final focused Flutter suite: **42 passed** (including the contrast regression).
- Relevant backend suite: **68 passed**, two pre-existing environment/deprecation
  warnings. No detector/backend source was changed.
- Full Flutter analysis passed; final focused analysis also passed. Formatting and
  `git diff --check` passed.
- Last full Flutter run: **506 passed, 1 failed**. The existing result-composition
  timing test measured 134.215 ms against its unchanged 100 ms threshold. Its
  isolated rerun passed at 66.951 ms. This is **not** a clean full-suite pass.
- Final Web release build **passed** (exit 0). Flutter's own `fetch --tags`
  first failed to resolve github.com, but the build subsequently completed.
  The existing Cupertino icon-font warning remains; MaterialIcons were emitted.
- Logs are in ignored `output/result-discovery-*.log`; no secrets were requested,
  printed, or added to source or documentation.

### Actual browser checks

- Chrome: real passive URL analysis for `https://example.com/help` returned Low
  Risk / Low confidence. The inert brand-mismatch URL returned High Risk /
  Moderate confidence. Destination links were not opened.
- Chrome: synthetic password-request SMS and email returned High Risk / Moderate
  confidence with the corresponding message/email clue framing.
- Chrome: clue switching, synthetic appearance changes without risk/confidence
  mutation, Anatomy play/pause/next, inline correct Knowledge Check feedback,
  and navigation to the real Credential requests lesson were verified.
- Browser visual inspection caught low-contrast exercise choices. Explicit
  per-state label colors were corrected and regression-tested. **Final visual
  verification of that last correction is still pending.**
- Embedded-browser attempts intermittently failed to fetch explanations, summary,
  and a bundled lesson asset. Retrying explanations/summary succeeded. Direct
  local API health and catalog-file checks both returned HTTP 200; Chrome's SMS
  flow loaded all those sections. The embedded-browser failure cause was not
  established; it is not represented as fixed.
- The browser connection and local commands also stalled/disconnected during
  review. QR upload verification remains incomplete. Screenshot presentation is
  fixture-tested only; screenshot analysis stays disabled in this live profile.
- Human keyboard, motion, small-screen and 200% text review remains pending;
  relevant automated widget checks passed. No human acceptance row was marked.

### Handoff

No additional feature work is needed for this checkpoint. Remaining work is
visual confirmation of the final contrast correction and QR browser upload
verification. Do not describe browser acceptance as fully finalized.
The existing local API, preview, PostgreSQL and Mailpit services were preserved;
test commands and the final task-owned build completed. The build had already
exited before the attempted stop check, so no process was killed. Unrelated
dirty files and the immutable V1 release were not changed.

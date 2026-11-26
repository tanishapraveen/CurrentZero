# Homepage visual proof — October 12–13, 2026

## Scope and owner direction

History Lab development is paused until after the competition. This checkpoint
implements one homepage proof, inspired by Stripe's hierarchy, generous spacing,
clear actions and product-led visuals, not a copy of its branding or assets.

The owner explicitly requested no homepage fine print, V2 labels, research labels,
or generic-content/personal-recommendation disclaimers. None appear in this proof.
The detector's risk, confidence, limitations, evidence, and release governance
remain unchanged. Approved lessons and games are unchanged.

## Implementation

- `ENABLE_HOME_REDESIGN_PREVIEW=true` selects the new home only. It now defaults
  to true following owner approval on October 13. Explicit false retains the
  previous layout for regression checks; the historical flag name is unchanged.
- The preview application title is simply `Security Analyzer`.
- Top navigation replaces the sidebar on this homepage only.
- A navy/blue/yellow hero introduces checking content and learning through play.
- An original Flutter phone illustration highlights a password request and
  reveals a plain-language explanation. It does not call or imitate a detector.
- Animation plays once for nine seconds, offers pause/resume/replay, and reveals
  the complete static scene when operating-system or app reduced motion is on.
- The local quick challenge explains time pressure. Choosing the password clue
  acknowledges that it is also concerning rather than calling it harmless.
- Analyzer, lesson, game, account, and settings buttons use existing app routes.
  Feature-disabled screenshot/account/game entry points are not advertised.
- Continue learning appears only for a catalog-backed lesson actually visited
  and not completed in the current app controller. No fabricated progress,
  scores, popularity, endorsements, success rates, or account activity.
- The quick challenge is memory-only. It sends no answer, message or new event
  to the API and makes no claim that progress is saved.
- No dependencies, remote images, fonts, provider requests or active inspection.

## Review and runtime

The proof builds to `frontend/build/web-home-review` and uses the real existing
backend at `http://127.0.0.1:8000`. Preview origin is `http://127.0.0.1:7357`,
already permitted by the restored local backend. This preserves hostname/cookie
consistency and avoids restarting the backend or replacing session secrets.
The existing site on port 7390 is left unchanged.

From `frontend`:

```powershell
& 'C:/Users/Rinay/Tools/flutter/bin/flutter.bat' build web --release --no-pub --no-web-resources-cdn --no-wasm-dry-run --output build/web-home-review --dart-define=API_BASE_URL=http://127.0.0.1:8000 --dart-define=ENABLE_HOME_REDESIGN_PREVIEW=true --dart-define=ENABLE_ACCOUNT_SYSTEM=true --dart-define=ENABLE_V2_LEARNING_STUDIO=true --dart-define=ENABLE_INVESTIGATOR_V2=true
```

From the repository root:

```powershell
& 'C:/Program Files/node-js/node.exe' tools/history_lab_motion/scripts/serve-preview.mjs --home
```

The shared preview server's new `--home` selector serves only the isolated build
on loopback. Existing film modes are unchanged; no film work was resumed. Do not
start a second listener on port 7357. Ctrl+C stops a foreground preview cleanly.

## Automated checks

Commands run from `frontend`:

```powershell
& 'C:/Users/Rinay/Tools/flutter/bin/dart.bat' format lib/features/home/presentation/home_preview_page.dart lib/features/home/presentation/home_preview_scene.dart lib/app.dart lib/core/navigation/app_shell.dart test/home_preview_test.dart test/app_navigation_test.dart
& 'C:/Users/Rinay/Tools/flutter/bin/flutter.bat' analyze --no-pub
& 'C:/Users/Rinay/Tools/flutter/bin/flutter.bat' test --no-pub test/home_preview_test.dart test/home_page_test.dart test/app_navigation_test.dart
& 'C:/Users/Rinay/Tools/flutter/bin/flutter.bat' test --no-pub --reporter compact
```

Focused suite: 40 passed after correcting a 320px phone-status-row overflow and
making the navigation test scroll its target into view. An additional keyboard
test caught an invisible SelectionArea focus stop; removing that optional wrapper
fixed it. All 41 home/navigation checks are included in the final full-suite pass.
Coverage includes
320/390/768/1440px layouts, 200% text, navigation callbacks, route isolation,
challenge feedback/retry/green success state, motion controls, reduced motion,
feature gates, and conditional account/continuation labels.

Final results (October 13):

- Full Flutter suite: **482 passed**, zero failures, 1 minute 43 seconds.
- Full initial Flutter analysis and final changed-file analysis: no issues.
- Dart formatting: six changed Dart files, zero changes needed on final check.
- Web release build: successful (final build 72.9 seconds).
- Shared server: Node syntax and Prettier checks pass; root HTTP 200,
  `no-cache`/`nosniff` headers, byte range HTTP 206 with exactly 16 requested bytes,
  and unsupported POST HTTP 405.
- `git diff --check`: passed (Git's existing LF/CRLF advisories only).

The Web compiler reported its existing Cupertino icon-font-family warning. This
checkpoint introduces no Cupertino icons or dependency. Material icons and all
homepage controls were visibly present in the browser; the warning is not hidden
or treated as a new feature being verified.

## Browser verification

- Final built page renders the new homepage without V2/research/disclaimer text.
- Desktop and 390px responsive view inspected; temporary viewport reset afterward.
- Mini challenge accepts another plausible clue, explains the distinction, then
  accepts the deadline choice with green feedback. Enter activates the answer.
- Homepage → Link → `https://example.com/help` → real API result: Complete,
  Low Risk, Low confidence. Analysis, result experience, Knowledge Check,
  Today You Learned and Investigator session requests all HTTP 200 in the safe
  backend request log. No detector or authentication source was modified.
- Featured social-engineering lesson opens its approved interactive content.
  Returning Home then shows Continue learning for that actual session visit.
- Choose a game opens the approved four-game collection.
- Browser error/warning log: empty at the checked handoff flow; preview stderr empty.
- Screenshot: `output/home-preview-desktop.png` (local evidence, not committed).

One earlier browser attempt during preview iteration reported the generic local
analyzer-unavailable message, with no completed analysis request in the backend
log. Health and explicit-origin CSRF CORS preflight were both HTTP 200. A fresh
page load of the final build then succeeded end-to-end, without restarting or
changing the backend. The exact cause of that isolated earlier failure was not
established; it is not claimed to have been a detector or CORS code defect.

## Runtime and repository handoff

- Homepage preview remains running on loopback port 7357 for owner review
  (Node PID 27112). The previous site on 7390 and restored backend on 8000 were
  left running, with PostgreSQL/Mailpit unchanged. No authentication secrets
  were printed, replaced or committed.
- Formatting, test, analyzer and build commands completed; no test runner is
  intentionally left running. The preview can be stopped independently without
  stopping the main site or backend.
- Only this checkpoint's named source, tests, server selector and documentation
  belong in the focused commit. Unrelated dirty docs, fixture deletions and
  untracked project folders remain outside it. V1 tag/release remain untouched.

## Human review steps

1. Open the preview. Check the headline, phone animation, spacing and contrast.
2. Pause and replay the example. Try reduced motion under Display & motion settings.
3. Resize to a phone-sized window and enlarge text. All content should remain readable.
4. Try each answer in the quick challenge; the deadline answer turns green.
5. Use Link to analyze `https://example.com/help`, then return Home.
6. Open each featured lesson and the game entry point; the approved content is unchanged.
7. Check keyboard navigation and visible focus, including the game panel.

## Limitations and acceptance boundary

- Homepage human review is approved on October 13, with the requested final copy
  edits: both primary actions say `Detect something`; the hero eyebrow
  `A little curiosity. A smarter click.` is removed together with its spacing.
- No new onboarding, persistent challenge progress, account flow, model, backend,
  lesson, game scenario, or History Lab has been implemented in this checkpoint.
- An authenticated cross-device resume recommendation is not implemented here.
  Existing Progress remains available for saved progress; Continue learning uses
  actual current-session visits only.
- Screenshot analysis remains disabled in this particular runtime, as before.
- All pre-existing unrelated working-tree modifications and deleted fixtures are
  preserved and excluded from this checkpoint's commit.

## Approval closure — October 13, 2026

The owner approved the remainder of the homepage and requested discussion of
detector-result improvements next. The new home is now the application default.
Only the two requested copy edits and default-selection promotion were made;
detector results, analysis logic, lessons, games and backend remain untouched.
Result-experience changes require a separate agreed plan. History Labs stay paused.

Closure validation: **52 focused tests passed** (42 homepage/navigation plus
10 URL-page tests), changed-file Flutter analysis passed, formatting unchanged,
and a release Web build completed in 82.2 seconds without a homepage flag override.
This proves the approved layout is the default. The prior 482-test full-suite
result remains historical; the entire suite was not repeated for these copy edits.
The previously disclosed icon-font warning remains. The running browser shows
both `Detect something` actions and no removed eyebrow. Screenshot evidence:
`output/home-approved-20261013.png`. Preview port 7357 remains available; no backend
restart, secret replacement, detector change or History Lab work was needed.

Additional closure commands (from `frontend`):

```powershell
& 'C:/Users/Rinay/Tools/flutter/bin/flutter.bat' analyze --no-pub lib/app.dart lib/features/home/presentation/home_preview_page.dart test/home_preview_test.dart test/app_navigation_test.dart
& 'C:/Users/Rinay/Tools/flutter/bin/flutter.bat' test --no-pub test/url_analysis_page_test.dart
```

The build command above was repeated without
`--dart-define=ENABLE_HOME_REDESIGN_PREVIEW=true`; all other defines were preserved.

# Development V1 / Research Demonstration

Release: `v1.0.0`

## Intended use

This release is intended for controlled demonstration, education, local
testing, and continued research. Real passive application functionality is
implemented across URL, QR, email/SMS, explanation, practice, and account
flows. It is not a production-ready phishing detector.

The current predictor is a clearly disclosed deterministic development
placeholder. The offline ML pipeline is research-only, no approved empirical
model exists, and production classification startup intentionally fails closed.
The LLM boundary cannot create or alter classification; no external provider is
enabled in this release.

## Release contents

- Flutter Web and mobile-friendly UI with typed API access and explicit
  development/research disclosure.
- FastAPI passive analyzers with versioned Pydantic contracts, structured
  evidence, separate risk/confidence, uncertainty, unavailable checks, and safe
  actions.
- QR image validation/decoding and message social-engineering indicators that
  reuse URL analysis and avoid retaining raw submissions by default.
- Evidence-ID-grounded Investigator, deterministic fallback, Knowledge Checks,
  Today You Learned, and focused Learn content.
- PostgreSQL sessions, account lifecycle, ownership-protected history and
  progress, explicit anonymous transfer, deletion, and bounded retention.
- Research-only scientific pipeline and strict non-executable artifact loader.
- Release hardening, synthetic backup/restore, bounded performance baselines,
  dependency review, and deterministic verification scripts.

## Human-review corrections

- Registration now creates an account without sending the user into an email-
  verification flow. The generic response remains enumeration-resistant, the
  user signs in explicitly, and an unverified account can use Save, history,
  progress, transfer, settings, and deletion normally.
- The password minimum is 8 characters. The 256-character and 1,024-byte limits,
  exact-input preservation, paste/password-manager support, Argon2id, and lack
  of composition rules remain unchanged.
- Investigator, results, learning, empty, loading, and error text now uses
  shorter sentences, concrete safe actions, and less repeated or internal
  terminology. Education catalog `1.2.0` and deterministic Investigator `1.2.0`
  identify that content change.
- Central semantic yellow tokens now cover Caution, focus/selection, important
  takeaways, “Remember,” Knowledge Check selection, learning highlights, and
  uncertainty. Blue, green, pink, and coral retain their approved roles.

The email-verification backend remains dormant for a later feature that needs
proof of email ownership. Password reset remains a separate one-time recovery
flow. Final human accessibility and manual acceptance were approved on
2026-08-02.

## Verification status

The final 2026-08-02 gate passed 472 backend tests plus one expected optional
skip at 95.28% branch-aware coverage, the explicit Mailpit test, 66 ML tests at
95.78%, 68 Flutter tests, Python/Dart formatting and analysis, strict type
checks, Bandit, dependency/vulnerability audits, migrations and schema drift,
OpenAPI/fixture regeneration, the real ChromeDriver flow, Web release build,
Android debug APK build, v2 signature verification, repository/privacy/secret/
artifact scans, and release-version alignment.

An equivalent isolated source copy used fresh Python dependencies, credentials,
PostgreSQL/Mailpit volumes, migrations, tests, E2E, Web/APK builds, signature
verification, and a 301-file filtered-content comparison. It passed and was
fully removed. The isolated APK embedded `versionName=1.0.0`, `versionCode=1`,
and verified with one RSA-2048 Android Debug signer.

The required human accessibility and full manual acceptance records are
complete. Automated tests remain supporting evidence rather than substitutes
for that review. QuishGuard is described as targeted and tested against
applicable WCAG 2.2 AA criteria only within the documented V1 platforms and
scope; complete conformance or certification is not claimed.

An additional optional backup/restore-helper rerun stopped safely because that
legacy helper still expects registration to send the superseded automatic
verification message. It cleaned its temporary database and is disclosed as a
local research-tool limitation; it is not part of the enumerated final gate or
a production recovery claim.

## Safe demonstration boundary

Use only reserved documentation domains and synthetic accounts/messages. Do
not paste real private communications or treat Low Risk as a safety guarantee.
Do not expose the local services publicly. Active destination fetching,
screenshots, executable artifacts, unrestricted browsing, and production
deployment are outside this release.

## Upgrade and rollback

This is the first V1 release, so there is no supported in-place upgrade
from an earlier production release. Preserve configuration structure separately
from secrets, recreate secrets securely, migrate an empty/local database with
Alembic, and use only reviewed logical backups. Source rollback means checking
out a reviewed commit/tag and restoring a schema-compatible synthetic/local
backup; never downgrade a live schema without a specific reviewed migration
plan. See `BACKUP_RESTORE.md`.

## Final classification and accepted limitations

The approved tag is `v1.0.0`, classified strictly as **Development V1 /
Research Demonstration**. The current classifier is a deterministic development
predictor; no approved empirical model exists. The ML pipeline and its artifacts
are research-only, and production classification startup remains blocked.
Active destination inspection, screenshot analysis, and external AI remain
disabled. Mailpit is development-only. The Android APK is debug-signed. Public
production deployment is not part of V1.

This stable semantic version identifies the approved educational V1 codebase;
it does not upgrade the detector, model evidence, operational posture, or
deployment classification.

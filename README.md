# Development V1 / Research Demonstration

CurrentZero is an explainable phishing-detection and cybersecurity education
application for suspicious URLs, QR codes, email, and SMS text. It implements
real passive analysis, structured evidence, grounded explanations, focused
practice, and optional account-backed history and progress.

This repository is a controlled development and research demonstration. The
current URL and message predictors are disclosed deterministic development
placeholders, not trained or empirically validated phishing models. The ML
pipeline and every artifact it produces are research-only. Production
classification startup intentionally remains blocked because no approved
empirical model exists.

The application never labels a destination simply "Safe." Risk and confidence
are separate, unavailable checks and uncertainty are visible, and suspicious
destinations are not casually clickable. Active destination inspection,
external LLM use, and screenshot analysis are disabled.

The approved V1 release is `v1.0.0`. Human accessibility and manual acceptance
are complete for the documented local scope, without claiming complete WCAG
conformance or production readiness. See
[the release checklist](docs/RELEASE_CHECKLIST.md) and
[known limitations](docs/KNOWN_LIMITATIONS.md).

Start with [local setup](docs/SETUP.md), [V1 scope](docs/V1_SCOPE.md),
[architecture](docs/ARCHITECTURE.md), and the
[release notes](docs/RELEASE_NOTES.md).

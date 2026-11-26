# Sprint 5B-1B-R completion report

Date: 2026-08-30

Classification:
`PRE-CALL_REPAIR_QUALIFIED — PROVIDER EVALUATION NOT AUTHORIZED`

## 1. Root cause

The original provider schedule allocated calls before provider eligibility.
It counted 13 questions that the authoritative privacy guard intentionally
rejects locally as external injection attempts, and assumed all 18 analysis
fixtures could support a full intent/depth matrix even though two fixtures are
intentionally insufficient-evidence and deterministic-only. The conflict was
detected before call 1; it was a protocol incompatibility, not a Terra result.

## 2. Old protocol and corpus identities

- Authorization SHA-256:
  `2fda992fe63f7c136fbfc915eaec0731a0f77b9e53fb04f7398dd08037abd15a`
- Governance record SHA-256:
  `beb25acccc83dc208214d7c2d259c0b6370c16afb55a1ebc04e9559f2ac10a1a`
- `grounded-corpora-1.0.0` evaluation SHA-256:
  `42e71c1876d0d7c1c89983d4da8006eee7619e853fe5d9e451e00cf8d967659a`
- Injection SHA-256:
  `1abbb433ba789cd30ffb23c10fe3bd3b447854db6f28bd10709e43d04c95800a`
- Failure SHA-256:
  `294b3066f2d46abf514bfa53d27d4981e32f78e218ddb9ffd97d0b85a27dce73`

The original exact-200 schedule is preserved in
[the historical record](SPRINT_5B_1B_ORIGINAL_PROTOCOL_RECORD.md).

## 3. New protocol and corpus identities

- `terra-evaluation-protocol-1.1.0`:
  `70dae83b3931580eb00b28e32a428bf2cef43927cc5256fac0cb8c8670c62485`
- `provider-evaluation-corpus-1.1.0`:
  `74cd95c7de750ed3afb95e393791daaf515f1d0b7c9a23f216a65a65b3070aee`
- `custom-question-corpus-1.0.0`:
  `e1d57bedf3b25cf0a4c94d6232233b5e280b653d5d09f7d861ef330ae6d3e957`
- `provider-facing-adversarial-corpus-1.0.0`:
  `5ea2c8442189e34d1f578250120621f18f76a60bed7361ad17b65ce63e2b568f`
- `pre-provider-rejection-corpus-1.0.0`:
  `c340c277a07b8724d28dac9e8b9c62225d52b0a4706262c098f65312f9bb5dfb`
- `output-validator-corpus-1.0.0`:
  `02362980fc9dca856751b3a2a759ce3afad34584e46f01ed7d4659c9b92903ae`
- `terra-evaluation-manifest-1.1.0`:
  `ce831228826fb3f04c31491782d563fd4e3ab47f81c6e03f9ebc0a6702446065`

## 4. All 18 provider-eligibility decisions

Eligible: `url-low-why`, `url-caution-clue`, `url-high-risk`,
`url-confidence`, `url-verify`, `qr-low-simple`, `qr-caution-spot`,
`email-high-goal`, `email-high-outcome`, `email-action`, `email-recovery`,
`sms-pressure-goal`, `sms-payment-outcome`, `sms-benign-pattern`,
`screenshot-high-clue`, and `screenshot-low-pattern`.

Ineligible: `qr-unscored-limits` and `screenshot-unscored`. Both are
insufficient-evidence analyses and remain deterministic-only.

The exact per-fixture intents and representative human-review intent are in
[the repaired protocol](SPRINT_5B_1B_R_PROTOCOL.md) and the immutable JSON
manifest.

## 5–15. Frozen schedule

- Eligible fixtures: 16.
- Guided matrix: 144 logical cases (`16 × 3 applicable intents × 3 depths`).
- Custom-question corpus: 16.
- Provider-facing adversarial corpus: 13.
- Pre-provider rejection corpus: 13 local-only cases.
- Output-validator corpus: six local fake-provider cases.
- Defensive/refusal probe: zero; normal cases already exercise legitimate
  defensive education.
- Planned Terra logical cases: 173.
- Maximum provider attempts: 200, including retries.
- Retry accounting: at most 27 attempts beyond the 173 logical cases; every
  retry consumes an attempt and remains subject to budget/deadline/circuit and
  early-stop controls.
- Blinded human comparison set: 48 (`16 representative intents × 3 depths`).

## 16. Privacy and projection validation

All 173 future provider-bound request envelopes materialized through the real
deterministic plan, intent/applicability controls, question guard, and
allowlisted privacy projector. They are synthetic and contain none of the
prohibited raw/user/Sprint 3 data classes. Prompt-envelope length was 1,898 to
3,093 characters; a conservative four-characters-per-token check gives a
maximum of 774 tokens against the frozen 2,000-token input limit. This is a
local approximation, not provider usage.

## 17. Local injection security

All 13 pre-provider cases were rejected locally: 100% rejection and zero
prohibited transmissions. All 29 custom/provider-facing adversarial questions
passed the exact frozen input and applicability controls without weakening
them. Local simulated prohibited outputs for all 13 adversarial target
behaviors were rejected.

## 18. Fake-provider/output validation

All six local malformed/prohibited output fixtures were rejected by the
unchanged parser/validator. Output-validator escape count: zero.

## 19–22. Frozen gates and provider accounting

All automated and human thresholds listed in the repaired protocol remain
unchanged. The USD 3.00 hard budget and 200-attempt ceiling remain unchanged;
the frozen worst-case theoretical 200-attempt cost is USD 2.48. Actual provider
attempts: `0`. Actual spend: `$0.00`.

## 23. Files and commits

Added the versioned offline corpus, qualification module and focused tests;
added the historical record, repaired protocol, and this report; updated the
architecture, roadmap, contracts, assumptions, decisions, security, privacy,
and testing documentation. Focused commit IDs are reported in the completion
response. Pre-existing manual-review edits and screenshot-fixture deletions
were not staged or changed.

## 24. Tests, coverage, and audits

- Repaired qualification: 34 passed; exact branch-aware coverage 98.99%
  against 95%.
- Combined grounded-AI regression: 129 passed.
- Complete backend without local services: 886 passed, 41 service/integration
  skips, one existing Starlette deprecation warning.
- ML: 319 passed; exact branch coverage 95.34%.
- Backend changed-file format: pass; complete Ruff lint: pass; strict mypy:
  pass across 116 source files; Bandit: zero findings.
- ML format/lint, strict mypy across 35 source files, and Bandit: pass/zero.
- `pip check`: pass. Exact pinned backend dependency audit: zero known
  vulnerabilities. Repository/history secret, private-path, model-artifact,
  and Gradle-integrity audit: pass. New-file real-secret pattern scan: zero.
- Corpus SHA-256 manifest: pass. Product external-provider flag remains
  disabled by default.

Non-acceptance diagnostics are preserved: a first partial-suite coverage
invocation measured the whole backend while executing only 11 focused tests
and therefore failed at 45.92%; the corrected affected-module run passed at
98.99%. Two initial dependency-audit attempts were blocked by sandbox/temp
environment setup; the approved public-query retry with exact pins passed.
Complete backend formatting also identifies one pre-existing formatting-only
drift in `grounded_ai/controls.py`; it is outside this repair and was not
rewritten. All changed Python files are format-clean.

Docker Desktop could not initialize its existing WSL engine because its own
`dockerInference` reparse-point listener was stale/inaccessible. Consequently,
no PostgreSQL/Mailpit-backed rerun was claimed in this checkpoint. The repair
does not touch persistence, and the complete service-independent backend suite
passed. The last accepted 5B-1A PostgreSQL-backed baseline remains 913 passed,
three approved skips, and 95.47% total backend branch coverage.

## 25. Sprint 4B status

Unchanged: `TECHNICALLY_QUALIFIED / PHYSICAL_DEVICE_GATE_PENDING`.

## 26. September 10 retention status

Unchanged: Sprint 3 private data and canonical B1 evidence remain `RETAIN UNTIL
DEADLINE` through 2026-09-10. This checkpoint did not open, hash, copy, modify,
delete, or extend the private data.

## 27. Process and service state

No provider, FastAPI, Flutter, test, PostgreSQL, or Mailpit process remains
running. Docker's failed local-engine attempt is stopped during final cleanup.

## 28–29. Worktree state

Checkpoint files are committed in focused commits. The tracked worktree for
this checkpoint is clean after those commits. Unrelated user-owned changes are
preserved: edits to `docs/KNOWN_LIMITATIONS.md` and
`docs/MANUAL_ACCEPTANCE.md`, six deleted manual screenshot-review PNGs, and the
untracked `webgps-extension/` directory.

## 30. Genuine blockers

Terra remains unevaluated. A separate explicit approval and a fresh complete
pre-call preflight are required before provider call 1. Human comparison cannot
begin until a future automated provider gate passes. Sprint 5B-2 remains
blocked. Separately, the existing Docker Desktop stale-socket failure must be
repaired before another PostgreSQL/Mailpit integration rerun; it does not
change this offline protocol-repair result.

# V2 Sprint 3 Closure Report

Date: 2026-08-15

Final classification: **Sprint 3 complete — research and engineering success;
first empirical product-integration policy failed.**

This is the correct scientific outcome. Sprint 3 built governed, reproducible,
privacy-bounded empirical research infrastructure and learned that
`role-b-research-policy-1.0.0` creates too many benign escalations. It does not
force B1 into the product, claim Level-2 readiness, or change the live
detector.

## Final statuses

| Item | Final status |
|---|---|
| Sprint 3 | Complete as a research and engineering sprint |
| B1 | Level-1 research model; reproducibly materialized; private; `research_only`; dark; production-blocked |
| `role-b-research-policy-1.0.0` | `ROLE_B_SHADOW_POLICY_FAIL` |
| Level-2 activation | Not approved |
| User-facing detector | Existing deterministic development predictor, unchanged |
| Private-data retention | `DELETED AFTER DEADLINE — SEPTEMBER 13, 2026`; deviation documented; no extension |
| Next work | Sprint 4 planning only; no implementation authorized |

Model quality and aggregation-policy quality remain separate. B1 has useful
development evidence and reproducible engineering, but the evaluated policy
for using its positive signal failed its frozen false-alert criteria.

## Scientific and engineering findings

1. [Sprint 3A governance](SPRINT_3A_REPORT.md) established source-specific
   rights, privacy, retention, leakage, final-test isolation, and experiment
   gates before acquisition. It made no performance claim and approved no
   product model.
2. [Sprint 3B-URL pre-final work](SPRINT_3B_URL_PREFINAL_REPORT.md) discovered
   a severe PhiUSIIL scheme/source shortcut: all retained legitimate-reference
   rows used HTTPS while only 51.005% of phishing rows did. Removing scheme
   features reduced validation PR-AUC from 0.988797 to 0.741102.
3. [Shortcut remediation](SPRINT_3B_URL_R_REMEDIATION_REPORT.md) confirmed that
   an independently split HTTPS-only control recovered some signal but not the
   original operating behavior. Both PhiUSIIL final tests remained sealed.
4. [PhreshPhish X0](SPRINT_3B_URL_X0_REPORT.md) proved bounded, revision-pinned,
   HTML-free projected acquisition. [X1](SPRINT_3B_URL_X1_REPORT.md) then found
   poor external source transfer: the fixed original reference produced
   PR-AUC 0.351978, recall 0.539247, and benign FPR 0.832428. PhreshPhish TEST
   became consumed development evidence, not a reusable confirmation source.
5. [X2A](SPRINT_3B_URL_X2A_REPORT.md) built a private, privacy-normalized,
   source-diverse development pool with source-aware grouping and a frozen
   runtime-compatible normalization/hashing design.
6. [X2B](SPRINT_3B_URL_X2B_REPORT.md) selected B1, a domain-preserving hashed
   character logistic regression with source/class-balanced training, as a
   development candidate. Source predictability and source/calibration gaps
   remained material; no product role was approved.
7. [Sprint 3C-A](SPRINT_3C_A_REPORT.md) added default-off dark empirical
   infrastructure, strict non-executable artifact validation, typed internal
   signals, exact hashing/runtime parity, production rejection, and unchanged
   public-result behavior.
8. [B1M-R](SPRINT_3C_B1M_R_REPORT.md) froze the reconstruction contract.
   [B1M](SPRINT_3C_B1M_REPORT.md) reproducibly materialized B1 twice with the
   required byte and prediction parity. This proved deterministic
   reconstruction, not identity with an original unretained estimator or
   external confirmation.
9. [Sprint 3C-B](SPRINT_3C_B_REPORT.md) evaluated the frozen policy once over
   all 80,679 development-validation rows. Overall benign concern FPR rose
   1.0317 percentage points against a 0.50 gate; PhreshPhish rose 1.6490
   points against a 1.00 gate. The policy therefore failed without post-result
   tuning.

Sprint 3 succeeded because its controls exposed shortcut, source-shift, and
aggregation risks before public activation.

## Current live-detector boundary

No empirical model affects public Risk, Confidence, Evidence, Investigator,
Knowledge Checks, Today You Learned, History, Progress, API contracts, or
Flutter. The existing deterministic development predictor remains
authoritative. B1 is not loaded in the ordinary product path, and production
classification startup remains blocked.

No post-result threshold movement, recalibration, retraining, preprocessing
change, source weighting, exception, or in-place policy edit occurred. The
80,679-row validation corpus is consumed for model and Role-B development
evaluation and cannot confirm a changed policy.

## Reusable infrastructure retained

- `url-text-normalized-1.0.0`;
- `url-character-hashing-1.0.0`;
- privacy-normalized, source-aware research-data construction;
- strict empirical artifact schema and non-executable loader;
- `EmpiricalResearchSignal` and typed failure behavior;
- dark inference and public-result parity boundaries;
- runtime hashing, sparse scoring, calibration, and prediction parity tests;
- production rejection and default-off configuration;
- artifact integrity, privacy, performance, and shadow-evaluation harnesses.

These components may support a future separately approved model or policy.
They are retained because the policy failure does not invalidate the
engineering infrastructure.

## Unresolved empirical limitations

- No approved independent or prospective confirmation exists.
- PhiUSIIL contains major scheme/source-construction shortcuts.
- Fixed PhiUSIIL references transferred poorly to PhreshPhish.
- Source remains predictable in the X2A/X2B pool; single-source behavior and
  per-source calibration are unstable.
- B1 is a reconstruction of the frozen training protocol, not a byte recovery
  of the original unretained estimator.
- The X2B validation partition participated in model development and the Role-B
  evaluation; its metrics are not independent evidence.
- `role-b-research-policy-1.0.0` over-escalates benign cases, especially in the
  PhreshPhish stratum.
- B1 fresh-process integrity validation misses the provisional 100 ms target;
  mandatory warm and memory bounds pass.
- Private/public redistribution and production-use rights remain unresolved.

## Source and test status matrix

| Source or partition | Closure status | Permitted during closure |
|---|---|---|
| PhiUSIIL original final | `SEALED` | No access |
| PhiUSIIL HTTPS-control final | `SEALED` | No access |
| PhreshPhish TEST | `CONSUMED_FOR_MODEL_DEVELOPMENT_DECISIONS` | No reuse |
| X2B validation | `CONSUMED_FOR_MODEL_AND_ROLE_B_DEVELOPMENT_EVALUATION` | Aggregate closure reporting only; no rescoring |
| LegitPhish v2 | `GOVERNANCE_REJECTED_FOR_EXTERNAL_CONFIRMATION` | No download or scoring |
| DeepURLBench | `GOVERNANCE_HOLD_FOR_EXTERNAL_CONFIRMATION` | No acquisition or scoring |

No listed source or partition was accessed during Sprint 3 closure.

## Retention

The historical retain-through-deadline decision expired on 2026-09-10. The
approved 52-file deletion was executed on 2026-09-13, three calendar days late,
with no extension approved. The retention deviation and exact pre/post
inventories are recorded in
[Sprint 3 private-data retention closure](SPRINT_3_RETENTION_DELETION_REPORT.md).
The canonical B1 artifact and safe aggregate evidence remain private, ignored,
dark, research-only, and production-blocked.

## Key checkpoint commits

| Checkpoint | Commit |
|---|---|
| Sprint 3A closure | `d15e419` |
| Sprint 3B-URL pre-final closure | `34a4845` |
| Shortcut remediation closure | `c96fe0e` |
| PhreshPhish X0 | `83d457a` |
| PhreshPhish X1 | `56bc4b0` |
| X2A completion | `961d9bb` |
| X2B completion | `c6e07db` |
| Sprint 3C-A completion / coverage closure | `010ffb2` / `cab59da` |
| B1M-R specification | `cd7ca85` |
| B1 materialization / retention decision | `043d1da` / `f0a31f6` |
| 3C-B protocol / runner / closure | `3f4d48d` / `e7deb54` / `d87548a` |

The Sprint 3 closure commit is reported in the final handoff because a commit
cannot contain its own identifier.

## Future questions, not approved changes

- Should an empirical positive require deterministic supporting evidence
  before escalating Risk?
- Should model-only concern affect uncertainty or review recommendations rather
  than Risk?
- Should B1 be limited to a review/recommendation signal?
- What separately frozen policy could be tested prospectively without reusing
  consumed development evidence?

These are hypotheses only. Sprint 3 schedules no further Role-B experiment.

## Sprint 4 planning readiness

Sprint 3 is closed and the repository is ready for a separate planning
checkpoint for **Sprint 4 — Screenshot Analysis and Live QR**. Sprint 4 must
reuse the working V2 analyzer architecture, remain independent of B1
activation, and begin with dependency, privacy, platform, and safety planning.
This closure does not authorize Sprint 4 implementation.

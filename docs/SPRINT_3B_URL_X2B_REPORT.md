# Sprint 3B-URL-X2B checkpoint

Date: 2026-08-10 (America/Chicago)

Classification: private research/development evidence only. Stop before any
external final evaluation, artifact approval, product change, or Sprint 3C.

## 1–2. Source diagnostic and gate

The frozen protocol digest is
`a54bbbb348f86c945571e0daa6b37908b4ac9aea659c1e062ef3993d14413069`.
The source gate returned `PASS_CONTINUE_X2B`: not all six representations were
near-perfect source predictors, and the relevant controls did not all reduce
both source metrics by less than 0.02.

| Representation | Source ROC-AUC | Source PR-AUC | Accuracy |
|---|---:|---:|---:|
| A engineered | 0.884811 | 0.920897 | 0.844693 |
| B domain-preserving characters | 0.954066 | 0.974351 | 0.902118 |
| C domain-masked characters | 0.931274 | 0.959830 | 0.879857 |
| D domain-masked + suffix removed | 0.931948 | 0.960787 | 0.886364 |
| E engineered + domain-preserving | 0.901170 | 0.914412 | 0.893219 |
| F engineered + domain-masked | 0.898764 | 0.914537 | 0.867871 |

Source remains readily predictable. This is a material shortcut warning, not
a quality result.

## 3–6. Candidate matrix and held-source behavior

Stage 1 evaluated all 11 frozen families on natural pooled and both single-
source training directions. B1, B2, B3, and B4 met the computational floors;
the frozen nondominance/ranking rule advanced B4, B2, and B1. All engineered
and combined families failed at least one held-source floor.

Stage 2 evaluated the three survivors under every approved policy:

| Candidate | Policy | PR-AUC | ROC-AUC | Recall | FPR |
|---|---|---:|---:|---:|---:|
| B1 | group-capped source-balanced | .993498 | .994209 | .900254 | .009562 |
| B1 | natural pooled | .993816 | .994386 | .900092 | .008670 |
| B1 | PhiUSIIL only | .909916 | .941927 | .871605 | .114057 |
| B1 | PhreshPhish only | .990794 | .991403 | .880127 | .011049 |
| B1 | source-balanced | .993510 | .994232 | .900038 | .009608 |
| B1 | source/class-balanced | .993360 | .994119 | .903257 | .010340 |
| B2 | group-capped source-balanced | .974265 | .978079 | .935829 | .058332 |
| B2 | natural pooled | .974903 | .978202 | .900065 | .049502 |
| B2 | PhiUSIIL only | .861810 | .905225 | .913240 | .188013 |
| B2 | PhreshPhish only | .965437 | .965557 | .934206 | .068420 |
| B2 | source-balanced | .974247 | .978112 | .900200 | .049594 |
| B2 | source/class-balanced | .974230 | .978400 | .900065 | .048496 |
| B4 | group-capped source-balanced | .976307 | .979698 | .900498 | .044859 |
| B4 | natural pooled | .975385 | .977486 | .900498 | .044767 |
| B4 | PhiUSIIL only | .864916 | .903419 | .928769 | .189477 |
| B4 | PhreshPhish only | .967737 | .968251 | .929039 | .062175 |
| B4 | source-balanced | .976513 | .979893 | .900038 | .043692 |
| B4 | source/class-balanced | .976578 | .980170 | .900092 | .042503 |

For selected B1/source-class-balanced, validation was PhiUSIIL recall .923615,
FPR .000359, and PhreshPhish recall .895542, FPR .016527. Single-source fits
were less stable: PhiUSIIL-only to PhreshPhish had recall .919972/FPR .184762;
PhreshPhish-only to PhiUSIIL had recall .827148/FPR .010760. Pooled success
therefore does not establish source-independent generalization.

## 7. Hash diagnostic

The deterministic whole-group sample contained 80,000 training and 20,000
validation rows, balanced by source and approximately by class, without
resampling after results.

| Buckets | Collision fraction | Phishing PR-AUC | Source ROC-AUC | Peak RSS |
|---:|---:|---:|---:|---:|
| 2^18 | .177514 | .978532 | .888185 | 299,724,800 B |
| 2^19 | .094178 | .978789 | .886888 | 308,068,352 B |
| 2^20 | .048844 | .978714 | .888336 | 320,331,776 B |

The frozen 2^20 primary size remains justified by collision capacity, not a
claim of meaningful performance improvement.

## 8. Ablations

- Domain-preserving B1 natural pooled: PR-AUC .993816, recall .900092, FPR
  .008670. Paired domain-masked/suffix-removed B2: .974903, .900065, .049502.
- B1 source balancing off/on changed PR-AUC .993816 to .993510 and FPR .008670
  to .009608; source/class balancing was selected for policy consistency and
  slightly higher recall, not aggregate PR-AUC.
- Stage-1 family comparison: strongest engineered-only A3 pooled PR-AUC was
  .9290; character-only B1 was .9938; strongest combined C3 was .9836, but A
  and C families failed held-source advancement floors.
- Scheme, path/query engineered fields, brand mapping, suspicious-token
  engineered fields, and component-length engineered fields are structurally
  absent from selected character-only B1. Post-result retraining to remove
  nonexistent B1 feature groups would be meaningless; retraining a new
  combined family would violate the frozen protocol. These ablations are
  explicitly not applicable, not silently reported as completed.
- No coefficients, n-grams, or feature weights become user-facing evidence.

## 9–10. Domain and target subgroups

Selected B1 singleton/unseen-domain support was 71,803 rows/55,057 independent
groups: PR-AUC .989833, recall .878663, FPR .010396. Highest-concentration
groups had recall .991611/FPR .003413 but only 4,585 independent groups and
very high phishing prevalence. Rare/common buckets have only 18/50 rows and
cannot support broad claims.

Anonymous target rank-1 recall was .889605; ranks 2–10 .910439; rank 11+
.875920; target-null .923615. Target-labelled strata are overwhelmingly or
entirely phishing, so within-stratum ROC/FPR can be undefined and do not prove
target generalization.

## 11–12. Selection

B1 domain-preserving character logistic regression with source/class-balanced
training is the scientifically justified *development candidate*. Its pooled
threshold is .624513; confusion matrix is TN 43,263, FP 452, FN 3,576, TP
33,388. The hard-component 95% bootstrap interval is recall [.881905, .920362]
and FPR [.008700, .011958]. No artifact or product role is approved by the
experiment output.

## 13–14. Calibration

One global Platt/sigmoid calibrator used calibration only. Overall Brier was
.029816, log loss .117843, and ECE .014790. PhiUSIIL was .006468/.039548/
.029145; PhreshPhish was .041487/.156980/.015635. Class-conditional ECE was
.054197 benign and .064205 phishing. No source-specific calibrator was fit.
The source gap remains a limitation despite good aggregate calibration.

## 15–16. Operating curves and proposed future gates

The report preserves 25 validation operating points. Illustrative points are:
recall .891516/FPR .009516 at threshold .651522; recall .937344/FPR .016264 at
.521838; recall .958257/FPR .025277 at .391591; recall .980900/FPR .054215 at
.165490. X2B does not freeze a production threshold.

Before one untouched external score, propose freezing these research approval
gates for governance review: ROC-AUC >= .90; PR-AUC >= max(.80, prevalence +
.20); recall >= .90; FPR <= .05; 95% group-bootstrap lower recall >= .85 and
upper FPR <= .075; Brier <= .10; ECE <= .05; domain-masking PR-AUC loss <= .03
and FPR increase <= .03. The present development candidate fails the proposed
domain-masking FPR-delta gate, so these are intentionally not artifact-
approval claims.

## 17–18. Future source and product role

Recommend governance review of **LegitPhish v2** (DOI
`10.17632/hx4m73v2sf.2`) as the next untouched research evaluation candidate.
It remains `CONDITIONALLY_APPROVABLE`; do not download or score it until its
rights, provenance, privacy, leakage, transport, and one-time protocol pass a
new approval gate.

Recommend **ROLE B**: the empirical model may eventually be one backend signal
beside independently generated deterministic evidence. Do not use it as Role
A/primary predictor. It remains research-only until external confirmation and
separate artifact/product approval.

## 19. Runtime, memory, and size

Source gate took 2,386 s; Stage 1 reported 38,721 s wall time (including a
workstation suspension; measured compute was about 163 minutes); hash
diagnostic took 2,162 s; Stage 2 took 10,427 s. Stage 2 started with
4,991,438,848 B available, observed a 3,260,465,152 B minimum, peaked at
572,559,360 B RSS, and retained at least 237,023,141,888 B free disk. B1 size
estimate is 12,582,956 B and the calibrator estimate 36 B. No binary exists.

## 20–23. Privacy, reproducibility, tests, and retention

All reports assert zero raw URL, row prediction, raw n-gram/vocabulary,
coefficient, model binary, final-test, PhreshPhish TEST, or new-external-data
retention/access. Repository audit found zero executable model artifacts,
secrets, or unignored private/generated paths.

Result bindings: source gate `b0adaee7581ca3d86f382a6f814f56b24f1000b3b0a1fee3c970d758241f3e76`;
Stage 1 `8337c6c63346dac4739c055e6beeb2d48dfe40b42f54a3d7cfccc5ce61d271d2`;
hash `92ee7bf09cb6c1eb9431b1556d2f4d193473702d81cab6f1ae4052a2ff64bd34`;
Stage 2 `b5f0fca90b0e7305e204fabd5f55daa295297bcd8f29fef3de75ba4371265cb5`.

Full ML gate: 190 passed, 95.03% statement/branch coverage. Ruff formatting,
Ruff lint, mypy, Bandit, `pip check`, and repository audit pass. Fixture tests
prove deterministic replay and protocol/report binding; the multi-hour private
matrix was not rerun solely to manufacture a second identical result.

The X2B aggregate reports are 363,448 B. All ignored processed research data
currently total 2,147,481,633 B. Retain the X2A database and four X2B aggregate
reports only through 2026-09-10 unless a separately approved next phase extends
the private research window; then delete them. Candidate matrices and binaries
were not retained and can require no cleanup.

## 24–27. Files, commits, shutdown, and status

Implementation commits are `cc094bb`, `01a4895`, `75a1805`, `2fdc86f`, and
`9245b98`. Completion adds this report, governing-document updates, and focused
coverage regressions; its commit ID is reported at handoff because a commit
cannot contain its own ID.

No product, API, Flutter, predictor, Confidence, or production configuration
changed. Final process/service and clean-tree checks are reported at handoff.
Stop here: no external scoring, artifact packaging, product integration,
Sprint 3C, or final-test access is authorized.

Sprint-wide outcome and related checkpoint links: [V2 Sprint 3 closure](SPRINT_3_CLOSURE.md).

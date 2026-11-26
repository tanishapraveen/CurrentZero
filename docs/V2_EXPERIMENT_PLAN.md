# V2 Empirical Experiment Plan

## Status and boundaries

This is the approved Sprint 3A pre-data design. No external dataset has been
downloaded and no empirical model, metric, artifact, or product behavior
exists. Sprint 3B must implement and verify the mechanics described here before
any approved source is processed.

Four claims remain separate:

1. **Pipeline correctness:** deterministic tests show the research machinery
   behaves as specified.
2. **Empirical benchmark performance:** a frozen candidate's results on an
   approved, leakage-controlled benchmark.
3. **Product detector behavior:** the versioned classifier and aggregation
   actually used by the app.
4. **Public production readiness:** integration, privacy, runtime, security,
   operations, human review, and deployment have all passed.

Success in an earlier category does not establish a later one. The current
product continues to use the labelled deterministic development predictors.
Active destination inspection and user context are excluded.

## Research questions and hypotheses

### URL

- Can the existing 26 passive `url-lexical-1.0.0` features improve on the
  deterministic development predictor under domain/campaign-aware evaluation?
- Which transparent candidate best satisfies the approved tradeoff among
  phishing recall, false negatives, benign false positives, PR-AUC,
  calibration, stability, latency, size, explainability, and reproducibility?
- How much conventional row-random performance is attributable to duplicate,
  registered-domain, source, formatting, or template leakage?
- Does performance generalize to a held source or later period when approved
  data actually supports that question?

The working hypothesis is that a regularized logistic model can improve
ranking and calibration while preserving bounded, transparent inference. A
more complex candidate is justified only by a meaningful safety/generalization
advantage.

### Message

- Can bounded privacy-transformed text separate phishing/social engineering
  from affirmatively benign communication more reliably than the current
  decision table?
- Can it avoid mapping ordinary unsolicited spam or suspicious vocabulary
  directly to phishing?
- Do character features improve robustness to obfuscation and informal SMS
  text?
- Does combining text with separately derived passive URL evidence outperform
  text-only and URL-only candidates without replacing deterministic evidence?

No message hypothesis may be tested as the primary empirical question until a
phishing-specific, privacy-reviewed source is approved.

## Feature contracts

The first URL experiment retains the exact, ordered 26-feature
`url-lexical-1.0.0` contract and its existing numeric encoding. It adds no DNS,
certificate, redirect, reputation, webpage, JavaScript, screenshot, rendering,
or destination-fetch feature. Supplied dataset features are ignored.

Explicit URL shortcut ablations cover:

- `used_assumed_scheme`;
- `mismatched_brand_count`;
- `is_known_shortener`;
- `suspicious_token_count`;
- path/query-derived length, segment, parameter, encoded-character, and
  suspicious-character values.

Changing a feature's name, order, encoding, missing-value behavior, or meaning
requires a new schema version; `url-lexical-1.0.0` cannot be silently edited.

The message experiment uses the proposed
`message-text-privacy-1.0.0-draft` contract in
`V2_MESSAGE_PREPROCESSING.md`. The preprocessing contract must be implemented,
renamed without `-draft`, and approved before training. Learned text features
never receive user context or literal sensitive tokens.

## Leakage components

Each source is adapted separately and then checked globally. Records are joined
into connected components; every member of one component is assigned to one
split.

URL edges include:

- exact raw digest and application-normalized URL digest;
- registered domain and mixed-label domain identity;
- approved campaign/target/source IDs;
- path/query templates after volatile values are replaced;
- character/token near-duplicate signatures;
- known mutation or generated-example family.

Message edges include:

- exact raw/local digest and privacy-transformed text digest;
- source ancestry, message/thread/campaign/template/sender-group IDs where
  approved;
- quoted/replied-chain identity;
- character n-gram or MinHash near-duplicate signatures;
- synthetic model/prompt/generator family;
- repeated URL/domain/template relationships.

Mixed-label components are quarantined. Grouping thresholds and algorithms are
frozen before split creation and tested on inert fixtures. Reports give both
row count and independent leakage-group count for every split and subgroup.
Group-respecting bootstrap intervals are preferred over row bootstrap.

## Four-way split and temporal policy

The provisional allocation is 60% train, 15% validation, 10% calibration, and
15% final test by independent leakage component. The actual ratios may be
adjusted once, before final-test sealing, only when approved group/class/source
support makes the provisional allocation statistically untenable. The reason,
new ratios, and untouched labels must be recorded.

- **Train:** fit preprocessing statistics and candidate parameters.
- **Validation:** choose model family/hyperparameters and, after calibration is
  frozen, select operating thresholds.
- **Calibration:** fit only the selected probability calibrator.
- **Final test:** evaluate exactly the frozen model, preprocessing, calibrator,
  thresholds, subgroup plan, and acceptance policy.

Where reliable event dates exist, newest independent groups become final test,
the immediately preceding window calibration, earlier data validation, and the
oldest data training. Components spanning windows remain together or are
quarantined. Submission, verification, and observation time remain distinct.

PhiUSIIL does not presently expose reliable row dates, so it cannot alone
support temporal robustness. File order, rank, domain age, or source order may
not be used as a timestamp. If no approved dated source is obtained, every
report must state: **Temporal generalization was not empirically established.**

## Mechanical final-test isolation

Sprint 3B must strengthen the existing per-run synthetic guard:

1. Freeze source manifests, label maps, leakage components, and split digest.
2. Materialize final-test features and labels in a separate ignored,
   access-controlled package whose digest is recorded but whose labels are not
   loadable by training, selection, or calibration APIs.
3. Freeze the selected model, preprocessing, calibrator, operating thresholds,
   subgroup/robustness plan, numerical acceptance gate, and artifact digest.
4. Require a separately created human approval record containing those digests
   before the evaluator can load final-test labels.
5. Store consumption in one experiment-level registry outside disposable run
   output, so starting a new output directory cannot reset the one-use guard.
6. Reject digest mismatch, prior consumption, changed config, missing approval,
   or any attempt to pass test records to earlier-stage typed APIs.
7. Emit one immutable aggregate evaluation plus bounded local error-review IDs.

The test may reveal that the artifact failed the predeclared gate; it may not
change the gate. A new experiment requires a new ID, new sealed test source or
documented statistical correction, and new approval—not repeated attempts on
the same hidden labels.

## Class balance

Validation, calibration, final test, and primary reports preserve the approved
source prevalence. Training compares the original distribution, class weights,
and bounded train-only under/oversampling. No record may be copied across a
leakage component, and SMOTE is not a default for sparse text.

Balanced or synthetic diagnostics are labelled secondary. Every report lists
rows and independent groups before/after filtering, quarantine, label mapping,
and sampling.

## URL experiment matrix

| Candidate | Preprocessing | Role |
| --- | --- | --- |
| Existing deterministic URL policy | Existing identity vector | Non-trained baseline; not probabilistic or calibrated |
| Regularized logistic regression | Train-only standardization | Preferred transparent learned baseline |
| Constrained decision tree | Identity or declared train-only transform | Bounded nonlinear comparison |
| Bounded random forest | Declared train-only transform; fixed tree/depth/leaf limits | More-complex comparison requiring meaningful advantage |

All candidates use identical approved rows, groups, splits, and the 26-feature
contract. Compare unweighted and train-only class-weighted configurations.
Where support permits, add held-source-out and temporal evaluations. No
candidate contacts a destination.

## Message experiment matrix

| Candidate | Features | Role |
| --- | --- | --- |
| Existing deterministic message decision table | Existing structured evidence | Non-trained baseline and continuing explanation authority |
| Logistic regression | Bounded word TF-IDF | Simple text baseline |
| Logistic regression | Bounded character n-gram TF-IDF | Obfuscation/informal-text comparison |
| Logistic regression | Combined word and character TF-IDF | Lightweight combined text candidate |
| Linear SVM plus held calibration | Same bounded TF-IDF alternatives | Margin-based comparison |
| URL-evidence-only comparator | Safe aggregate passive URL values | Measures contribution of links without text |
| Text plus URL evidence | Approved text and passive URL aggregates | Tests additive value without LLM classification |

Email and SMS results are reported separately. A combined model is acceptable
only if each type has adequate independent support and no material hidden
failure. Multiclass spam/phishing/benign or concept prediction requires source
labels that actually support it.

## Model selection priority

No single aggregate score selects a model. The predeclared decision considers:

1. phishing recall and false-negative rate;
2. benign false-positive rate;
3. PR-AUC;
4. calibration;
5. subgroup, source, and temporal stability where supported;
6. latency and peak memory;
7. artifact size;
8. explainability and deterministic-evidence compatibility;
9. reproducibility and operational simplicity.

A candidate violating a frozen safety constraint is ineligible regardless of
its average metric. Among eligible candidates, prefer the simpler model unless
the more complex candidate has a meaningful, uncertainty-aware advantage. If
logistic regression satisfies the eventual gate, a marginal aggregate gain
does not justify random forest.

## Source-shortcut detection

The experiment explicitly tests whether labels are predicted through dataset
identity rather than phishing behavior:

- fit a research-only source-prediction diagnostic on the proposed features;
- hold out entire sources when class support permits;
- compare source-wise performance and label prevalence;
- ablate scheme assumptions, domains, paths/queries, brand mapping,
  shorteners, suspicious tokens, headers, punctuation, placeholders, casing,
  line endings, and OCR/transcription artifacts;
- inspect whether formatting, missing values, row order, or supplied dataset
  fields leak a label;
- compare source-combined training with each-source-removed variants.

A collapse under held-source-out evaluation is reported as dataset shortcut
learning. It is not hidden by reporting only the combined score.

## Calibration and thresholds

Calibrated model probability is separate from application confidence, which
continues to describe evidence coverage and limitations.

The provisional calibrator is Platt/sigmoid fitted only on calibration data.
Isotonic may be used only under a predeclared support rule, provisionally at
least 1,000 independent calibration examples per class, and without consulting
final-test labels. The rule and calibrator family are frozen before test
unsealing.

After the calibrator is fitted, calibrated validation predictions choose risk
operating thresholds under the frozen safety tradeoff. Calibration data does
not choose thresholds; final-test data chooses neither calibration nor
thresholds.

Report Brier score, log loss, expected calibration error, reliability bins and
diagrams, and class-conditional calibration. Unsupported calibration causes an
honest uncalibrated/no-artifact result.

## Provisional operating goals and frozen gate

The earlier numerical values—recall at least 0.90, FPR at most 0.05, proposed
confidence bounds, and subgroup-FNR limits—are **provisional safety goals**.
They are not frozen artifact acceptance criteria.

The numerical gate is frozen only after approved data have been processed and
the project knows train/validation/calibration row counts, independent-group
counts, prevalence, subgroup support, and statistical uncertainty. The order
is mandatory:

1. retain provisional goals;
2. approve data and labels;
3. create leakage-safe splits;
4. use train and validation to determine defensible constraints;
5. fit calibration only on calibration data;
6. freeze numerical acceptance criteria and confidence-interval method;
7. seal model-selection/configuration policy and all artifact digests;
8. separately authorize final-test unsealing.

The final test never determines its own pass criteria. Any eventual change
after unsealing creates a new experiment and cannot reuse the result as an
unbiased test.

## Metrics and uncertainty

Required overall and adequately supported subgroup outputs are:

- confusion matrix, precision, recall, F1, specificity, FPR, and FNR;
- PR-AUC as the primary imbalanced ranking measure and ROC-AUC where meaningful;
- per-class and macro results plus threshold curves;
- Brier score, log loss, expected calibration error, reliability bins, and
  class-conditional calibration;
- row count, independent-group count, prevalence, exclusions, and quarantines;
- group-respecting bootstrap confidence intervals where practical;
- inference latency, peak memory, artifact size, and reproducibility digests;
- bounded false-negative and false-positive review by nonprivate record ID.

No metric or confidence interval is emitted for a single-class or inadequately
supported subgroup. Missing support is a limitation, not a zero or hidden row.

## Robustness, subgroups, and ablations

URL subgroups include source/period, registered-domain frequency, TLD, URL
length, subdomain count, IDN/punycode, IP host, shortener, user-info, brand
mismatch, and query presence. Inert mutation tests use only reserved
documentation domains and never contact them.

Message subgroups include source/period, email/SMS, length, URL presence,
requested action, urgency, impersonation, credential/code/payment request,
synthetic status, and any supported language. Safe project-authored robustness
fixtures cover paraphrase, spelling/spacing, formatting, negation, quoted
warnings, security-awareness examples, and benign urgent messages.

Required ablations compare:

- row-random against leakage-aware split;
- each named URL shortcut feature group;
- URL host-only against full lexical features;
- message word, character, combined, URL-only, text-only, and text-plus-URL;
- combined message models with and without deterministic concept indicators;
- each approved source included versus removed;
- calibrated versus uncalibrated output.

The row-random result is labelled exactly:

> LEAKAGE-INFLATION DIAGNOSTIC — NOT VALID MODEL PERFORMANCE

It cannot support an artifact, abstract, product statement, or final
performance claim.

## Bounded large-data design requirement

The existing 5 MiB/100,000-row loader cannot accept PhiUSIIL and must not be
made unbounded. Before acquisition, Sprint 3B must approve streaming ingestion,
deterministic sharding/bounded chunks, or a justified deterministic sample.

The design must have bounded memory, deterministic order, reproducible
filtering and digests, no network contact from records, and group-preserving
sampling. A sample report must define the represented population and exclusions.

## Artifact and explanation gate

An empirically successful package remains `research_only` until a separate
human decision approves its licence/provenance, privacy, evaluation,
calibration, subgroup stability, source/temporal limitations, integrity,
runtime, size, reproducibility, error review, and exact version metadata.

The model card must identify model, feature, preprocessing, calibration,
training-data, split, evaluation, policy, and artifact-integrity versions.
Executable serialization remains prohibited. Production startup remains
blocked until the later integration and production gates.

The learned message model does not replace structured deterministic evidence.
TF-IDF terms, coefficients, and tree/importances remain internal diagnostics,
not causal or user-facing explanations.

## Failure and stop criteria

The experiment stops without an artifact when rights/provenance/privacy fail,
independent groups are inadequate, leakage cannot be controlled, labels are
not scientifically aligned, calibration is unsupported, source shortcuts
dominate, results violate the frozen gate, reproducibility fails, or a critical
security/privacy issue remains.

Sprint 3A ends with this design. It does not authorize ingestion, dependency
changes, training, artifact creation, detector integration, API changes, or
Sprint 3B.

## Sprint 3B-URL pre-final implementation outcome

The owner later authorized the URL-only pre-final portion. The implemented
pipeline follows this plan with streaming privacy-first ingestion, exact
application feature reuse, anchored relationship grouping, group-isolated
60/15/10/15 partitions, separate final feature/label vaults, bounded declared
candidates and weights, validation-only comparison, calibration-only Platt fit,
group bootstrap, source diagnostics, ablations, and the labelled row-random
diagnostic.

The conditional tree comparison cannot advance because scheme-format ablation
revealed a material source shortcut. Numerical gates remain proposed and the
final test remains sealed. Full evidence is in
`SPRINT_3B_URL_PREFINAL_REPORT.md`; message modeling, integration, and Sprint 3C
remain unauthorized.

## Sprint 3B-URL-R outcome and next gate

The remediation checkpoint records Outcome B. The fixed reference falls to
PR-AUC .741102 in the scheme-free original view and reaches .929682 in the
independent HTTPS control, but the control FPR is .052181 and concentration
risk remains material. Therefore:

1. do not select a candidate;
2. do not freeze numerical gates;
3. do not unseal either final set;
4. do not package or integrate an artifact;
5. seek separate approval for an independent source-shift evaluation.

LegitPhish v2 is a proposal only and must pass the dataset-governance review
before any download.

## Sprint 3B-URL-X1 outcome

The approved independent source-shift evaluation is complete. The frozen
development, original PhiUSIIL, HTTPS-control, and scheme-feature candidates
all classified `C_POOR`; the centered original candidate achieved recall
0.53925 with FPR 0.83243, while the other empirical candidates also had
unacceptable transfer behavior. No candidate was selected and no numerical
gate, artifact, schema, or product behavior changed. Scientifically, the
result justifies proposing more source-diverse training and possibly a revised
feature schema, but neither is authorized. Both final tests remain sealed, and
a future changed model requires a new untouched evaluation source.

## Sprint 3B-URL-X2B outcome

The frozen source-diverse development matrix is complete. B1/source-class-
balanced is retained only as a development candidate and Role B is recommended.
Source-only transfer, domain masking, singleton domains, and calibration-by-
source still show material instability, so no artifact, threshold, or product
change is approved. Proposed numerical gates and LegitPhish v2 remain subject
to a new governance freeze before any untouched external score.

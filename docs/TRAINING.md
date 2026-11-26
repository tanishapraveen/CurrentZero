# Research Training Pipeline

## Scope and command

Sprint 6 Path B provides a configuration-driven, offline, research-only
pipeline under the neutral `security_analyzer_v1_ml` namespace. Install the
isolated training lock and editable packages, then run from the repository root:

```powershell
.\.venv\Scripts\python.exe -m security_analyzer_v1_ml.pipeline `
  --repository-root . `
  --config ml/configs/synthetic_pipeline.toml `
  --output ml/runs/manual-verification `
  --allow-final-test
```

The output directory must be new and inside the repository. It is ignored by
Git. `--allow-final-test` is deliberately explicit and consumes the declared
final test once within that run's operational state. There is no production
approval switch and no flag that rewrites `research_only`.

## Lifecycle isolation

1. Strict ingestion verifies the dataset manifest and safe record schema, then
   invokes the backend URL normalizer, feature extractor, and vector builder.
2. The relationship-aware splitter freezes train, validation, calibration, and
   final-test assignments plus their digest.
3. Standard scaling and candidate estimators fit only training records.
4. Candidate comparison uses only validation records and the predeclared F1/tie
   rule.
5. Candidate kind, features, preprocessing, hyperparameters, and selection rule
   are frozen.
6. The sigmoid fits only the calibration split.
7. Fixed 0.35/0.70 risk-band thresholds and evaluation configuration are
   frozen without inspecting final-test labels.
8. The final-test evaluator requires the explicit switch, writes an operational
   consumption record, and rejects repeat use of that run state.
9. Canonical JSON reports and a `research_only` artifact are packaged.

The training function's API accepts training and validation records only; it
cannot receive calibration or test records. Calibration accepts the selected
candidate and calibration records only. Evaluation accepts the final-test
records only after every earlier component is frozen.

## Candidates and fair comparison

All comparisons use the same split manifest, 26-feature schema, binary metric
implementation, and validation scope.

- Deterministic development policy: existing rule policy, identity numeric
  preprocessing, not trained, not probabilistic, and not calibrated.
- Transparent logistic: standard scaler fit on train only; L2 logistic,
  `liblinear`, `C=1.0`, 500 maximum iterations, seed `20260729`.
- Constrained tree: identity numeric preprocessing; Gini, maximum depth 3,
  minimum 2 records per leaf, seed `20260729`. It is retained only as a bounded
  comparison and is not supported by the initial JSON runtime format.

All three produced F1 1.0 on the eight deliberately separable validation
records. The exact tie selected transparent logistic by configured priority.
This proves code-path mechanics only and is not a claim that logistic is the
scientifically superior model.

> Synthetic pipeline verification metrics; not empirical product performance;
> not suitable for model selection claims; not suitable for production
> approval.

## Dependencies

Training dependencies are exact-pinned in `ml/requirements.lock` and remain
absent from `backend/requirements.lock`. The approximate official-wheel sizes
recorded at the installation checkpoint are decimal download/unpacked sizes.

| Package | Version | Declared license | Download | Unpacked |
| --- | --- | --- | ---: | ---: |
| scikit-learn | 1.9.0 | BSD-3-Clause | 8.2 MB | 27.3 MB |
| NumPy | 2.5.1 | BSD-3-Clause plus bundled notices | 12.4 MB | 41.6 MB |
| SciPy | 1.18.0 | BSD-3-Clause plus bundled notices | 36.6 MB | 107.8 MB |
| joblib | 1.5.3 | BSD-3-Clause | 0.31 MB | 0.93 MB |
| threadpoolctl | 3.6.0 | BSD-3-Clause | 0.019 MB | 0.067 MB |
| narwhals | 2.24.0 | MIT | 0.46 MB | 1.98 MB |

Total: approximately 58.0 MB downloaded (55.3 MiB) and 179.7 MB unpacked
(171.3 MiB). Official CPython 3.12 Windows x86-64 wheels were available; no
local compilation occurred. The Linux target also has official manylinux
x86-64 wheels. The completion audit found no known vulnerabilities in either
the backend or ML exact-pinned lock.

## Reproducibility controls

The config fixes Python, NumPy, scikit-learn, and split seeds to `20260729`,
thread count to 1, solver choices, all candidate/calibrator parameters, and the
experiment timestamp `2026-07-29T00:00:00Z`. The pipeline records dependency
versions and sets `PYTHONHASHSEED`, BLAS/OpenMP thread controls, and
`SOURCE_DATE_EPOCH=1785283200`. Canonical JSON uses sorted keys, fixed
separators, ASCII encoding, and a trailing newline.

`PYTHONHASHSEED` affects interpreter startup and therefore should also be set by
the invoking shell, as shown in `REPRODUCIBILITY.md`. Strict cross-platform byte
identity is not promised; semantic predictions, metrics, fields, and digests
must still be compared when the OS, CPU libraries, or dependency builds differ.

## V2 Sprint 3A pre-training design

No command in this document is authorized for external data. The existing
loader's 5 MiB/100,000-row bounds must not simply be increased for PhiUSIIL.
Sprint 3B must first approve bounded streaming, deterministic shards/chunks, or
a group-preserving deterministic sample with stable order and digests.

The future empirical lifecycle and typed isolation are specified in
`V2_EXPERIMENT_PLAN.md`. It adds source approval, versioned label adapters,
cross-source near-duplicate components, four independent data roles,
experiment-level one-use final-test state, source-shortcut diagnostics, and a
separately frozen artifact gate. These are designs, not implemented behavior.

Message data must pass `V2_MESSAGE_PREPROCESSING.md` before learned features
exist. User context remains excluded. No empirical dependency, ingestion
adapter, text vectorizer, forest runtime, final-test registry, or dataset file
was added in Sprint 3A.

## V2 Sprint 3B-URL implemented pre-final pipeline

`empirical_ingestion.py` streams the approved CSV into a local ignored SQLite
store in 1,000-row commits. It runs privacy quarantine before feature
extraction, retains no raw URL, and calls the same application normalizer,
extractor, and vector builder for `url-lexical-1.0.0`.

`empirical_splits.py` builds bounded exact, normalized, domain, template,
format, and anchored-SimHash diagnostics before a deterministic four-way group
split. Mixed-label groups are quarantined. Supervised training storage excludes
final test; final features and labels are separate, and unsealing requires a
matching approval record plus one experiment-global registry.

`empirical_training.py` materializes only train/validation/calibration arrays as
bounded memory maps, compares the four approved candidate families/options,
selects on validation, fits Platt calibration only on calibration, runs
group-bootstrap uncertainty, shortcut/ablation diagnostics, and the expressly
invalid row-random diagnostic. It cannot materialize `final_test` through its
supervised loader. The source-shortcut blocker prevents approval despite strong
within-source validation figures.

## V2 Sprint 3B-URL-R training boundary

`empirical_remediation.py` creates the rawless HTTPS control and
`empirical_remediation_training.py` evaluates the same twenty candidates on
both the scheme-free original view and independent HTTPS view. The prior tree
is a fixed comparison reference only. Calibration uses only each experiment's
calibration partition. Selection, gates, final access, artifact packaging, and
product integration are disabled.

## V2 Sprint 3B-URL-X2A no-training boundary

X2A prepares 537,859 leakage-isolated development rows and six
`url-text-normalized-1.0.0` character representations. It selects 2^20 hashing
buckets under a frozen collision-capacity rule, not a predictive metric. No
full sparse matrix, source classifier, phishing classifier, calibration,
threshold, candidate comparison, or artifact was trained or created.

X2B requires separate approval before comparing Phi-only, Phresh-only, natural
pooled, source-balanced, source/class-balanced, group-capped, held-source-out,
domain-preserving, domain-masked, suffix-ablation, lexical, or combined views.
Training must remain private research and cannot use PhreshPhish TEST or either
sealed PhiUSIIL final test.

## V2 Sprint 3B-URL-X2B training outcome

The frozen private matrix completed. B1/source-class-balanced is retained only
as a reproducible development selection. No model binary was persisted or
packaged, no startup loader was added, and normal API startup still trains and
loads no X2B model. External evaluation and artifact work require new approval.
# Sprint 3C-A boundary

Sprint 3C-A performs no training, resampling, recalibration, candidate
selection, or sealed-test access. It does not materialize B1, B2, their
coefficients, or actual calibration parameters. The synthetic artifact exists
only during tests/benchmarks and cannot support an empirical claim. B1
materialization remains blocked pending explicit `SPRINT 3C-B1M` approval.

## Sprint 3C-B1M reconstruction outcome

The separately approved B1M phase reconstructed only frozen candidate B1. Each
of two new Python processes ran three ascending-record epochs of 2,048-row
`partial_fit` batches with frozen source/class weights, seed, feature mapping,
and optimizer state. Calibration used the frozen calibration partition and the
uncalibrated positive-class probability as its one float64 input.

Run A and Run B produced byte-identical packages and private parity references,
and the frozen X2B validation/calibration aggregates reproduced within the
predeclared tolerances. This is a deterministic reconstruction, not a new
selection, retune, external evaluation, original-binary recovery, product
activation, or production approval.

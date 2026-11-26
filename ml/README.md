# Research-Only Machine-Learning Boundary

Sprint 6 Path B provides an offline, mechanically validated pipeline under the
neutral `security_analyzer_v1_ml` namespace. It reuses the backend's
authoritative passive URL feature contract, creates deterministic
relationship-aware splits, compares transparent candidates on validation data,
fits held-out sigmoid calibration, evaluates a declared synthetic final test
once, and packages canonical JSON.

Every generated artifact is hardcoded `research_only`. The committed fixture is
locally authored and inert. Its metrics cannot support claims about real-world
accuracy, robustness, error rates, calibration, model superiority, or
production readiness. No generated dataset, run, or artifact belongs in Git.

See:

- `docs/DATASET_CARD.md`
- `docs/MODEL_CARD.md`
- `docs/TRAINING.md`
- `docs/EVALUATION.md`
- `docs/REPRODUCIBILITY.md`
- `docs/SECURITY.md`

The backend runtime lock intentionally excludes the training stack. It can load
transparent JSON with strict schemas and standard-library math, but Sprint 6
production startup remains blocked because no approved dataset, empirical
evaluation, or verified human approval record exists.

## V2 Sprint 3A planning boundary

Sprint 3A adds documentation and governance only. It does not alter this
package, acquire data, train a candidate, or create an artifact. The approved
pre-data records are:

- `docs/V2_DATASET_GOVERNANCE.md`
- `docs/V2_EXPERIMENT_PLAN.md`
- `docs/V2_MESSAGE_PREPROCESSING.md`

UCI PhiUSIIL is only conditionally approvable and no message corpus is approved
for the primary empirical experiment. The current synthetic command and every
artifact it creates remain mechanical research fixtures, not empirical or
production evidence.

## V2 Sprint 3B-URL pre-final research path

The approved empirical path is implemented in `empirical_config.py`,
`empirical_ingestion.py`, `empirical_splits.py`, `empirical_training.py`, and
`network_guard.py`, using `configs/empirical_phiusiil.toml`. It streams the
official local PhiUSIIL CSV, performs privacy quarantine, reuses the exact
application URL feature contract, creates group-isolated sealed partitions,
and compares/calibrates only before final test.

Generated data, arrays, reports, and candidates remain ignored. The current
conditional tree comparison is blocked by a material source-format shortcut;
it is not a product artifact. Do not create `final_test_approval.json` or run an
unseal without the separately approved frozen gate described in
`docs/SPRINT_3B_URL_PREFINAL_REPORT.md`.

## V2 Sprint 3B-URL-R remediation path

`configs/empirical_phiusiil_https_control.toml` defines the separately seeded
HTTPS-only control. `empirical_remediation.py` derives it from minimized
features using a symmetric label-independent rule, and
`empirical_remediation_training.py` runs the same candidates, scheme-free view,
calibration, cohort proxy, concentration analysis, and controlled ablations
under the network guard. The output is diagnostic only: both final sets stay
sealed and selection, gates, artifact packaging, and product changes remain
disabled. See `docs/SPRINT_3B_URL_R_REMEDIATION_REPORT.md`.

## V2 Sprint 3B-URL-X0 acquisition proof

`scripts/phreshphish_x0.py` enumerates only the immutable PhreshPhish revision
and uses fail-closed sparse Parquet ranges for approved official-source
metadata. It never contacts dataset destinations. Committed manifest/evidence
contain no row URL or HTML. PyArrow 25.0.0 is ML-research-only; full acquisition
and every model score remain blocked. See `docs/SPRINT_3B_URL_X0_REPORT.md`.

## V2 Sprint 3B-URL-X1 independent evaluation

`scripts/phreshphish_x1.py` implements the precommitted, fail-closed TEST-only
projection and aggregate scorer. The protocol was committed before test access;
the official TEST projection was scored once, and all four fixed candidates
classified `C_POOR`. Raw URLs, HTML, row-level predictions, and derived row
datasets were not retained. `ml/configs/phreshphish_x1_results.json` is the
canonical safe aggregate record. PhreshPhish is now consumed for
model-development decisions: do not rerun it to claim independent evidence for
a changed model. No model, feature schema, threshold, artifact, or product
behavior was changed. See `docs/SPRINT_3B_URL_X1_REPORT.md`.

## V2 Sprint 3B-URL-X2A private development preparation

`scripts/phreshphish_x2a.py` governs the official TRAIN-only projection,
shared privacy-normalized transformation, PhiUSIIL NON-FINAL reprocessing,
cross-source leakage graph, source-aware development partitions, and aggregate
hash-capacity analysis. Generated rows and reports remain ignored/private.

The completed pool has 537,859 usable train/validation/calibration rows after
mixed-label quarantine. The frozen collision rule selected 2^20 buckets for a
future X2B experiment. No model, matrix, calibration, threshold, artifact,
product behavior, final test, or Sprint 3C work was created. See
`docs/SPRINT_3B_URL_X2A_REPORT.md`.

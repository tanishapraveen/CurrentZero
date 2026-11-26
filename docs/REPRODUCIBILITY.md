# Reproducibility

## Controlled run

Use Python 3.12 and the exact backend plus ML locks. Start each clean process
with the same controls:

```powershell
$env:PYTHONHASHSEED='20260729'
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
$env:NUMEXPR_NUM_THREADS='1'
.\.venv\Scripts\python.exe -m security_analyzer_v1_ml.pipeline `
  --repository-root . `
  --config ml/configs/synthetic_pipeline.toml `
  --output ml/runs/repro-a `
  --allow-final-test
```

Run again in a new `repro-b` directory. Never reuse a prior run directory.
Generated runs and artifacts are ignored and should be removed after review.

## Reproducible and operational outputs

The following nine files are expected to be byte-identical for clean runs in
the same controlled environment:

- `artifact/{manifest,model,calibration,evaluation}.json`
- `scientific/{environment,split-manifest,selection,evaluation-report,reproducibility-manifest}.json`

`operational/final-test-state.json` records run use and is deliberately excluded
from the scientific reproducibility manifest. No uncontrolled wall-clock value
appears in digest-bearing content; the configured experiment timestamp supplies
the manifest timestamp and `SOURCE_DATE_EPOCH`.

## Sprint 6 proof

Two separate clean processes on Windows 11, Python 3.12.13, one thread, fixed
seeds, and the locked scientific dependencies produced zero mismatches across
all nine files. Recorded SHA-256 values:

| File | SHA-256 |
| --- | --- |
| artifact/manifest.json | `6fa407a1d2f7ffa0e14ac34543e7d0e8216a575e60a40db20185c03e2d0520b5` |
| artifact/model.json | `73bba4126a2cbf3df6de62d8ca546adcc95e16e8002f5f018d0ba6687a27afd1` |
| artifact/calibration.json | `54a30d8ab80fdefe6a2fcdaa8fe6c462c87d7104d1dcb4a419bd1f529da1b613` |
| artifact/evaluation.json | `8ffe62163f146d17224f9e125c6eb20c2cb64058419224b2d44cdd67e90012ae` |
| scientific/environment.json | `446522ed19c7105db69906e57f9bfb3d1a55b66f28771a1b92185a5a6aca3d15` |
| scientific/split-manifest.json | `df7fd01fdca4de9027d61342b3f2fec88a84e48b47840b35d33bf1a1e2681091` |
| scientific/selection.json | `42e89cea0ed2a7181888bb5f616f0b8bda5ea7def58503f005a0ab8331a18d38` |
| scientific/evaluation-report.json | `604f06c4c55447695c5d36cae13d1e066118fa3028c00ef17d0ab514eb3a4afa` |
| scientific/reproducibility-manifest.json | `ba00fd2daa9e520c423078dbd2f4c52d0fe10296380a8b4ce56143217c8bcf45` |

The acceptance directories were removed and no generated output was committed.

## Platform limitation

Byte equality is demonstrated only in the recorded environment. Floating-point
libraries, CPU behavior, OS details, solver builds, or future dependency
versions may alter bytes. Across a different environment, compare feature
vectors, predictions, metrics, manifest fields, and declared digests
semantically, and do not assume equivalence without evidence.

## V2 Sprint 3A empirical reproducibility design

Future empirical configs must freeze exact source/version/checksums, rights
snapshot, adapter and label-map versions, privacy preprocessing, feature
contract, grouping algorithm, split digest, seeds, candidates, calibrator,
threshold policy, metrics, subgroup/robustness plan, environment, and artifact
digests.

Final-test consumption must be experiment-global rather than disposable-run
local. A separate approval record must match every frozen digest before the
test loader can operate. New runs cannot reset consumption. Cross-platform
byte identity remains a measured property, not an assumption.

This design was documented before data inspection. No empirical run or
reproducibility claim was produced in Sprint 3A.

## V2 Sprint 3B-URL empirical proof

The empirical config freezes source paths/digests, privacy policy, feature
contract, group/split algorithms, seeds, bounded candidates, selection rule,
calibrator, and sealing policy. Raw/processed data and run output remain
ignored.

Two complete train/validation/calibration runs produced identical
timing-independent scientific report SHA-256
`71825641fcf1ce87d04de923c85881b35cf096b43a21a573ca8bb274c1651251`
and research-candidate SHA-256
`0599e2ee5e9d8da088588217ff3f09a4992d45d10825b5919da78bde8a1c9507`.
Training time and latency estimates are operational fields and are explicitly
excluded from the scientific digest. Final-test state remained null in both
runs.

## V2 Sprint 3B-URL-R reproduction

Two complete remediation runs, including independent HTTPS derivation,
grouping, candidate fitting, calibration, and diagnostics, produced identical
scientific digest
`fa954c4284c108b3e23ed468e9a7b46ba4b9463221a206a3213907fcc36c317c`.
Their operational runtimes (365.8398 and 277.4344 seconds) are excluded from the
digest. Control seed `2026080701`, configuration digest
`29855fcfb07f5f4a9653aee3669d94d597f407a0a35bf96c021ae29cc918dcce`,
and minimized-record digest
`abfb07cfcdd2a3bd74e640f85e735c83101cba76454f34191717fa4d780c26f5`
are recorded for review.

## V2 Sprint 3B-URL-X0 pinned evidence

Source revision is
`eabec4b7a66324b79cc8a0ad856d1731dc26fe1a`; payload manifest digest is
`b228b90ddb5eecae2b985e9ed5c9d0de4d24332b1465e39d71ceb9fcdab03dca`
and 77-shard aggregate digest is
`7cceecf30cb3728c6c8715d889f0525fabcd1c766e711cbe85c4ca48d4ff92f0`.
Moving revisions are forbidden. Retrieval time, elapsed time, and peak memory
are operational evidence, not deterministic manifest content.

## V2 Sprint 3B-URL-X1 frozen record

The pre-access protocol is `ml/configs/phreshphish_x1_protocol.json` with
SHA-256
`bef50e2e71391ceca5be115bc1cd2c9bf10f64da65a89a6836e0e7ce81c912fd`.
The one-time aggregate result is `ml/configs/phreshphish_x1_results.json` with
SHA-256
`6a502369f5119d639a58d02442537a0fac5131b628c7ffdf54c672178fd373de`.
The accepted-record digest is
`8ac640ea5a81a55ab79efd7bc6469c6ddf002c7251d11d24290b588fe87e4c68`.
The source aggregate digest is
`c1880505a1d0d0ed556d10feca03109db670d56f1ce0e4e91b94da4e60d7ba3c`.
The evaluation command is recorded for provenance but must not be rerun for
model-development decisions: PhreshPhish is consumed. Reproducing transport
mechanics or checking canonical files is distinct from claiming a new
independent evaluation.

## V2 Sprint 3B-URL-X2A reproducibility

The X2A protocol pins PhreshPhish revision
`eabec4b7a66324b79cc8a0ad856d1731dc26fe1a`, 56 TRAIN shard paths, the five
projected columns, exact per-shard ranges, Arrow 25.0.0 types, privacy and
normalization versions, graph bounds, partition ratios, hash settings, and
dimension-selection rule. Protocol digest:
`0a0dfdeeb9f5c145d1e95a858b396e03aeea1b79bd9be1ecaf2ca9834f11af86`.

Safe generated evidence SHA-256 values from the completed local run are:

- PhiUSIIL processing JSON:
  `25fd37f7e5117dee4daf563b63b22949b8634f146cf77293e7a187a9002712e9`;
- PhreshPhish acquisition JSON:
  `b8893e8614b858eee05a0242f7b3352bc4ca95f70fbd6670ffb725d91f79637c`;
- leakage/partition JSON:
  `a9905e0eb5ea9de9b3ed10696b7f333e39a05d66643147cc4e350079c24d8b9f`;
- aggregate analysis JSON:
  `7aa438e9014b08cf4be05f6d891e4c9c81f2d69453a9e765395026b4887b4d07`.

Accepted safe-record digests are
`f5b86d16882ef4297833268459e3ba6fbc0e97be8c8c1c32fd9124163df1d9f4`
for PhiUSIIL and
`c05982052456c233f2fa9ca06300f42ac3c0eafd985b2c86de0ac8a61e21b168`
for PhreshPhish. Partition report digest is
`b42758206823ad6889fbc5789b232cca505d1528dff5fe7900aead4a63fe053b`.

Generated rows/reports remain ignored and private. Reproduction requires the
same approved source rights and network authorization; it must not access
PhreshPhish TEST or either sealed PhiUSIIL final test. Reproducibility does not
turn the source or a future artifact into a public/production-approved asset.
# Sprint 3C-A reproducibility

The runtime representation is frozen at `url-text-normalized-1.0.0` and
`url-character-hashing-1.0.0`. ML parity tests compare canonical normalized
text, lexical-vector order/values, and the actual sparse index/float32-value
representation against the approved scikit-learn reference on inert URL
families. No unexplained mismatch remains.

Synthetic packages are rebuilt only in temporary ignored directories with
canonical JSON and an exact 4,194,304-byte coefficient payload. The loader
verifies every file digest and byte count. No synthetic or empirical model
artifact is tracked. OpenAPI and contract fixtures regenerate deterministically
after aligning the previously stale Today You Learned sample with already-
approved runtime behavior.

# Sprint 3C-B1M-R reconstruction reproducibility

The reconstruction authority is
`ml/configs/x2b_b1_reconstruction_protocol.json`, SHA-256
`47ca56aaa5bdb35edb929d60a2eea67c6723a49356a249cb26e10de39d045d5c`.
It freezes the X2B commit/protocol/report bindings, all effective estimator and
calibrator parameters, row/batch/epoch order, weights, feature representation,
native dtypes, input file identity, expected SQLite schema, threshold,
aggregate targets, numerical tolerances, and stop conditions.

The original X2B binary was not retained. The valid future reproducibility
claim is Run A/Run B byte identity with each other plus reproduction of the
committed aggregate evidence within predeclared tolerances. It is not byte
identity with the original model.

Original X2B evidence does not preserve a full interpreter build. The future
reconstruction environment is instead frozen to CPython
`3.12.13 (main, Aug 7 2026, 02:26:41) [MSC v.1944 64 bit (AMD64)]` with base
executable SHA-256
`d8e3f0adf246db00358c0c4ed349cf714898178f9558fb0e944f79f5c07f8eaa`.
Tests also bind the two relevant scikit-learn 1.9.0 source-file digests.

No B1M-R test reads the private database. The canonical expected schema digest
is reproduced from an in-memory database initialized by committed X2A code and
the committed partition-index step. A metadata-only post-commit preflight must
match that digest before actual reconstruction may be proposed.

# Sprint 3C-B1M reconstruction result

Independent Run A and Run B reproduced all five artifact files byte for byte.
The coefficient payload SHA-256 is
`2986671a6ecd3b858bce30315f0f93d3ff383f1540163d5455cbe443c13822d1`,
the manifest SHA-256 is
`180c73b2f88e52bf8944ab2ee285efa2b21003c4b969d2980cc83a3fc00125d6`, and
the private parity-reference SHA-256 is
`6bd1f695d2b4d9dbb2c86f9d41e78187a62f9eff8ddcc3ce0391ef8c52343cc1`.
Intercept, calibrator parameters, threshold, metadata, canonical JSON, file
digests, and byte counts were identical.

The strict artifact scorer now preserves the frozen float32 CSR accumulation
order and native float32 exponential behavior. Reconstructed estimator,
packaged scorer, and 3C-A runtime agree on normalized input, sparse vector,
uncalibrated and calibrated probabilities, and every threshold Boolean in the
private parity reference.

# Sprint 3C-B reproducibility

Commit `3f4d48d` freezes protocol and authored corpus; commit `e7deb54` freezes
the tested runner before observation. The private stream ran once over exactly
80,679 ordered validation rows. B1 validation threshold/confusion/ranking
metrics reproduced X2B exactly, and database SHA-256/size/schema/counts matched
before and after.

The initial calibration-reference scope error was corrected only from the
persisted aggregate report. The database was not reopened and the validation
stream was not rerun. The rawless report and exact benchmark remain under the
ignored `ml/runs/private/3c-b/` evidence directory.

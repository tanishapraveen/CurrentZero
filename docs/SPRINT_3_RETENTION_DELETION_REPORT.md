# Sprint 3 private-data retention closure

Status: **DELETED AFTER DEADLINE — SEPTEMBER 13, 2026**

Governance: **RETENTION DEVIATION DOCUMENTED**

Extension: **NO EXTENSION APPROVED**

## Outcome

The approved retention deadline was September 10, 2026. The deletion was
completed on September 13, 2026 at 15:57:38 Central Daylight Time
(`2026-09-13T20:57:38.454Z`), three calendar days late. This is a documented
governance deviation; it is not an extension or a new retention authorization.

The pre-deletion inventory matched the frozen manifest exactly:

| Classification | Files | Bytes |
| --- | ---: | ---: |
| Delete | 52 | 2,230,565,533 |
| Retain | 27 | 5,106,934 |
| Total | 79 | 2,235,672,467 |

No missing path, extra path, or size drift was observed. All 27 retained files
passed their frozen SHA-256 checks before deletion. The deletion then removed
only the 52 literal files below. No directory, wildcard, recursive deletion, or
unapproved path was used. Neither sealed final-test file was opened or hashed.

Post-deletion verification found all 52 deletion targets absent and all 27
retention targets present. The retained inventory is exactly 5,106,934 bytes,
and every retained SHA-256 remains unchanged.

## Deleted literal paths

1. `ml/data/external/phiusiil/phiusiil+phishing+url+dataset.zip`
2. `ml/data/processed/phiusiil-https-control-lexical-1.0.0/ingestion.sqlite3`
3. `ml/data/processed/phiusiil-https-control-lexical-1.0.0/remediation-arrays/calibration-labels.npy`
4. `ml/data/processed/phiusiil-https-control-lexical-1.0.0/remediation-arrays/calibration-values.npy`
5. `ml/data/processed/phiusiil-https-control-lexical-1.0.0/remediation-arrays/train-labels.npy`
6. `ml/data/processed/phiusiil-https-control-lexical-1.0.0/remediation-arrays/train-values.npy`
7. `ml/data/processed/phiusiil-https-control-lexical-1.0.0/remediation-arrays/validation-labels.npy`
8. `ml/data/processed/phiusiil-https-control-lexical-1.0.0/remediation-arrays/validation-values.npy`
9. `ml/data/processed/phiusiil-https-control-lexical-1.0.0/sealed-final-test-features.sqlite3`
10. `ml/data/processed/phiusiil-https-control-lexical-1.0.0/sealed-final-test-labels.sqlite3`
11. `ml/data/processed/phiusiil-https-control-lexical-1.0.0/supervised-partitions.sqlite3`
12. `ml/data/processed/phiusiil-lexical-1.0.0/arrays/calibration-labels.npy`
13. `ml/data/processed/phiusiil-lexical-1.0.0/arrays/calibration-values.npy`
14. `ml/data/processed/phiusiil-lexical-1.0.0/arrays/train-labels.npy`
15. `ml/data/processed/phiusiil-lexical-1.0.0/arrays/train-values.npy`
16. `ml/data/processed/phiusiil-lexical-1.0.0/arrays/validation-labels.npy`
17. `ml/data/processed/phiusiil-lexical-1.0.0/arrays/validation-values.npy`
18. `ml/data/processed/phiusiil-lexical-1.0.0/ingestion.sqlite3`
19. `ml/data/processed/phiusiil-lexical-1.0.0/remediation-arrays/calibration-labels.npy`
20. `ml/data/processed/phiusiil-lexical-1.0.0/remediation-arrays/calibration-values.npy`
21. `ml/data/processed/phiusiil-lexical-1.0.0/remediation-arrays/train-labels.npy`
22. `ml/data/processed/phiusiil-lexical-1.0.0/remediation-arrays/train-values.npy`
23. `ml/data/processed/phiusiil-lexical-1.0.0/remediation-arrays/validation-labels.npy`
24. `ml/data/processed/phiusiil-lexical-1.0.0/remediation-arrays/validation-values.npy`
25. `ml/data/processed/phiusiil-lexical-1.0.0/sealed-final-test-features.sqlite3`
26. `ml/data/processed/phiusiil-lexical-1.0.0/sealed-final-test-labels.sqlite3`
27. `ml/data/processed/phiusiil-lexical-1.0.0/supervised-partitions.sqlite3`
28. `ml/data/processed/x2a-url-development-1.0.0/development.sqlite3`
29. `ml/data/processed/x2a-url-development-1.0.0/development.sqlite3-shm`
30. `ml/data/processed/x2a-url-development-1.0.0/development.sqlite3-wal`
31. `ml/data/raw/phiusiil/PhiUSIIL_Phishing_URL_Dataset.csv`
32. `ml/runs/private/3c-b/backend-final-coverage.json`
33. `ml/runs/private/3c-b/ml-final-coverage.json`
34. `ml/runs/private/3c-b/preprivate-coverage.json`
35. `ml/runs/private/3c-b/shadow-report-initial-scope-error.json`
36. `ml/runs/private/b1m/b1-runtime-benchmark.json`
37. `ml/runs/private/b1m/backend-coverage.json`
38. `ml/runs/private/b1m/ml-coverage.json`
39. `ml/runs/private/b1m/run-a/artifact/calibration.json`
40. `ml/runs/private/b1m/run-a/artifact/coefficients-0000.f32le`
41. `ml/runs/private/b1m/run-a/artifact/evaluation.json`
42. `ml/runs/private/b1m/run-a/artifact/manifest.json`
43. `ml/runs/private/b1m/run-a/artifact/model.json`
44. `ml/runs/private/b1m/run-a/private-parity-reference.json`
45. `ml/runs/private/b1m/run-a/run-result.json`
46. `ml/runs/private/b1m/run-b/artifact/calibration.json`
47. `ml/runs/private/b1m/run-b/artifact/coefficients-0000.f32le`
48. `ml/runs/private/b1m/run-b/artifact/evaluation.json`
49. `ml/runs/private/b1m/run-b/artifact/manifest.json`
50. `ml/runs/private/b1m/run-b/artifact/model.json`
51. `ml/runs/private/b1m/run-b/private-parity-reference.json`
52. `ml/runs/private/b1m/run-b/run-result.json`

## Retained artifact and evidence

The canonical research-only B1 package remains private, ignored, dark, and
production-blocked:

| File | SHA-256 |
| --- | --- |
| `manifest.json` | `180c73b2f88e52bf8944ab2ee285efa2b21003c4b969d2980cc83a3fc00125d6` |
| `calibration.json` | `1ebc5cd13bb4254687538dd76a56dab775b937c0b03517dc111a7b2c7404c681` |
| `coefficients-0000.f32le` | `2986671a6ecd3b858bce30315f0f93d3ff383f1540163d5455cbe443c13822d1` |
| `evaluation.json` | `69ad20e811583929c35775b5b8b5988a24993512b4fe6396372af0648e382896` |
| `model.json` | `452a102d2508754d3516ad9b8744789a22a6edc35d6f287a47e0fa0c7442379f` |

The two canonical parity/reproducibility reports, two shadow reports, four X2B
aggregate reports, four X2A aggregate/governance reports, four PhiUSIIL
ingestion/split summaries, the PhreshPhish consumption registry, and five
pre-final/remediation aggregate reports were also retained. Their 22 frozen
hashes were reverified before and after deletion.

| Retained evidence | SHA-256 |
| --- | --- |
| `ml/data/processed/phiusiil-https-control-lexical-1.0.0/ingestion-summary.json` | `3f959f4835c5ffcf221e02f29320bf28932a415578efa42d7b2f1f01ad966bef` |
| `ml/data/processed/phiusiil-https-control-lexical-1.0.0/split-summary.json` | `f106d916ed408591405b2b2e49f2fdd32ec595a9efd2d7d9ca0dc7b69b3cda03` |
| `ml/data/processed/phiusiil-lexical-1.0.0/ingestion-summary.json` | `56abbc7c8562d1929f9af36c86e05f1fd251e5f7a23c91ecb3549d3f815a7d32` |
| `ml/data/processed/phiusiil-lexical-1.0.0/split-summary.json` | `45e04b9d1d1da726c0707b24b47ebde1146605e0837e9d90d903f1f5a01030f3` |
| `ml/data/processed/phreshphish-x1-consumption-registry.json` | `dad1f45ede76b5ecda9c940b39aae292908803615be9a9713707965e06fd1485` |
| `ml/data/processed/x2a-url-development-1.0.0/aggregate-analysis.json` | `7aa438e9014b08cf4be05f6d891e4c9c81f2d69453a9e765395026b4887b4d07` |
| `ml/data/processed/x2a-url-development-1.0.0/leakage-partitions.json` | `a9905e0eb5ea9de9b3ed10696b7f333e39a05d66643147cc4e350079c24d8b9f` |
| `ml/data/processed/x2a-url-development-1.0.0/phiusiil-non-final-processing.json` | `25fd37f7e5117dee4daf563b63b22949b8634f146cf77293e7a187a9002712e9` |
| `ml/data/processed/x2a-url-development-1.0.0/phreshphish-train-acquisition.json` | `b8893e8614b858eee05a0242f7b3352bc4ca95f70fbd6670ffb725d91f79637c` |
| `ml/data/processed/x2b-url-source-diverse-1/hash-diagnostic.json` | `92ee7bf09cb6c1eb9431b1556d2f4d193473702d81cab6f1ae4052a2ff64bd34` |
| `ml/data/processed/x2b-url-source-diverse-1/source-identity-gate.json` | `b0adaee7581ca3d86f382a6f814f56b24f1000b3b0a1fee3c970d758241f3e76` |
| `ml/data/processed/x2b-url-source-diverse-1/stage-1.json` | `8337c6c63346dac4739c055e6beeb2d48dfe40b42f54a3d7cfccc5ce61d271d2` |
| `ml/data/processed/x2b-url-source-diverse-1/stage-2.json` | `b5f0fca90b0e7305e204fabd5f55daa295297bcd8f29fef3de75ba4371265cb5` |
| `ml/runs/private/3c-b/shadow-benchmark.json` | `27519a99746a0b1e5f3ab63bae89e42bd954e2a33bf2a57008c2bd93cff60693` |
| `ml/runs/private/3c-b/shadow-report.json` | `96c9ca58fa1855a7caf7f4c02e3715642ce90fd0fc8bee151918280b9bccf229` |
| `ml/runs/private/b1m/canonical-parity-reference.json` | `6bd1f695d2b4d9dbb2c86f9d41e78187a62f9eff8ddcc3ce0391ef8c52343cc1` |
| `ml/runs/private/b1m/reproducibility.json` | `b65f82c7efc249bf2a8f8363b2fb4523ef13322f4c430470e327082c49d3966a` |
| `ml/runs/v2-sprint-3b-url-phiusiil-1/pre-final-report.json` | `12ddda0f2292e27ffb611c93b3cd50e782a0f5d1d777e52d6288ae85a43ebf46` |
| `ml/runs/v2-sprint-3b-url-phiusiil-1/recommended-research-candidate.json` | `0599e2ee5e9d8da088588217ff3f09a4992d45d10825b5919da78bde8a1c9507` |
| `ml/runs/v2-sprint-3b-url-phiusiil-1/reproducibility-digests.json` | `543ff3b8241a7ef745752fb7f9c80b2a479ed639478c4f39fde3ea89dc61a448` |
| `ml/runs/v2-sprint-3b-url-r-phiusiil-https-1/remediation-report.json` | `ebfef4cc72fd28a22eff45fc9c15164deb491dfd6bfd5ac21932a6e8b04b3073` |
| `ml/runs/v2-sprint-3b-url-r-phiusiil-https-1/remediation-reproducibility.json` | `1f3c35623d467b8bd96c4452cd74d7dad82a1218c51e2ad392c091eb2b24df82` |

## Runtime and integrity verification

- Artifact-only child load passed with `load_ms=2249.649600002158` using the
  frozen manifest digest and no deleted database.
- `backend/tests/test_b1_private_runtime.py --no-cov`: **2 passed**, one
  pre-existing Starlette/httpx deprecation warning, 0.18 seconds.
- An initial focused invocation without `--no-cov` also executed both tests
  successfully, but exited on the repository-wide coverage threshold because
  a two-test selection covered only 47.87% of the full backend. This was a
  command-scope coverage result, not a B1 test failure; no threshold or
  exclusion was changed.
- No runtime or product behavior was changed by this closure.

## Reconstruction consequence

Deletion of the raw archive/CSV, processed development databases, feature
arrays, and duplicate B1M runs means B1 can no longer be reconstructed,
retrained, recalibrated, or reselected from those local frozen rows. The
retained canonical artifact can still be integrity-checked and loaded for the
already-approved private research-only inference/parity purpose. The retained
aggregate reports preserve provenance and scientific findings without the
deleted row-level material. Reacquiring or rebuilding the deleted material
would require a new explicit governance, rights, privacy, retention, and
research authorization; this closure grants none.

Sprint 4B remains `TECHNICALLY_QUALIFIED / PHYSICAL_DEVICE_GATE_PENDING`.
Sprint 5B/Terra remains paused. This retention closure does not authorize a new
provider call, corpus evaluation, model/provider change, or Sprint 5B-2.

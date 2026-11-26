# Sprint 3C-A Completion Report — Dark Empirical URL Integration

Status: complete on 2026-08-11. Stop before Sprint 3C-B1M.

## Scope and implementation

Sprint 3C-A adds a backend-only, default-off observation path for a future
empirical URL signal. Canonical preprocessing, exact dependency-light hashing,
a privacy-minimized signal, `role-b-research-policy-1.0.0`, a strict synthetic
artifact registry, sparse inference/calibration, typed fallbacks, a dark
wrapper, and an aggregate-only benchmark were added. The existing
deterministic `AnalysisResult` remains authoritative and is returned as the
same object.

The internal `EmpiricalResearchSignal` contains availability; trusted artifact,
preprocessing, representation, and calibration versions; finite score and
calibrated probability; an explicitly scaled threshold and consistent trigger;
typed inference status/duration; bounded limitation IDs; and verified research
provenance. Unavailable signals retain none of the model identities or numeric
outputs. The type contains no URL, normalized URL, query, evidence ID,
coefficient, path, or user identity.

## Artifact and parity results

The loader accepts exactly five non-executable files. It requires the
coefficient payload to contain exactly 2^20 little-endian float32 values and
verifies strict canonical metadata, dimensions, semantics, provenance, exact
sizes, SHA-256, finite bounds, and cross-file identity. All malicious or
malformed fixture cases fail closed. Test artifacts are temporary and ignored;
none is committed.

`url-character-hashing-1.0.0` matches the frozen scikit-learn reference for
character boundaries, 3–5 gram generation, MurmurHash3 indexing, unsigned
accumulation, L2 normalization, sorted sparse indices, float32 values,
zero-vectors, and input bounds. Canonical normalization and lexical-vector
parity also pass.

## Dark, production, privacy, and persistence results

Flag-off, valid positive, valid negative, unavailable-artifact, preprocessing,
inference, and diagnostic failures all return an externally identical result.
No empirical field appears in V1/V2 OpenAPI, API responses, temporary
snapshots, Investigator input/output, Knowledge Checks, or PostgreSQL history.
The sink excludes scores/probabilities/thresholds and is a no-op by default.

Production enablement fails during settings validation before any artifact
path can open. Research artifacts cannot enter the production loader, and no
approval token, conversion, CLI bypass, external contact, or active inspection
was added.

## Performance and memory

The synthetic aggregate benchmark ran 20 loads, 300 sequential requests, and
200 requests across eight-thread batches. All request-path and memory targets
passed. The provisional artifact-load target missed on the final host run; the
full-vector SHA-256, schema, and numeric-safety checks were preserved as
required. Artifact loading occurs at provider construction, not per request.

| Measure | Result |
| --- | ---: |
| Artifact load p95 (target 100 ms) | 112.639 ms (target missed) |
| Normalization p95 | 0.849 ms |
| Hash/score/calibration p95 | 2.737 ms |
| Single URL p95 / p99 / max | 9.215 / 44.351 / 147.483 ms |
| 8-request local concurrency p95 / max | 13.779 / 18.384 ms |
| Steady / peak incremental memory | 4.267 / 8.275 MiB |

The load miss is classified **LOW / NON-BLOCKING ENGINEERING PERFORMANCE TARGET
MISS** and retained as an explicit limitation rather than weakening integrity
validation to make the number pass. The accepted result may be reassessed with
the real B1 artifact only during a separately approved 3C-B1M phase.

## Full verification

- Backend/PostgreSQL: 618 passed, one optional Mailpit skip, 95.67% branch
  coverage; explicit Mailpit 1 passed.
- ML: 198 passed with exact branch-enabled aggregate coverage
  95.15411241140596%; the configured >=95.00% gate passed without changing its
  threshold, rounding, source scope, or exclusions.
- Flutter: 125 passed; format and analysis clean.
- Real browser: all URL/QR/message/education/account/ownership flows passed.
- Web release and Android debug APK passed; v2 signature true; APK SHA-256
  `7AAA198DBEEA41A0834B0272DA5C73C09038AFFFA061717602D3D0E3C7A58092`.
- Ruff, mypy, Bandit, `pip check`, Alembic head/drift, release versions,
  repository audit, Python advisory audits, and Dart OSV audit passed.

The initial focused coverage invocations and the first full database run
correctly failed the global 95% gate until negative-path tests were added. The
first `pip-audit` attempt was sandbox/network blocked and then passed with
approved advisory access. The first APK verification lacked command-local
`JAVA_HOME` and then passed. These corrected attempts are not reported as
successful gates.

## Focused commits

- `421fe1a` freezes the Sprint 3C-A protocol.
- `503b646` adds canonical empirical URL hashing and preprocessing.
- `d9b1eb8` adds the internal signal and research Role-B policy.
- `4315ebf` adds the strict synthetic artifact loader and inference boundary.
- `a3c9401` adds observation-only dark-mode integration.
- `35a92a1` adds the empirical runtime acceptance and regression suite.
- `8e20b35` closes static typing, numeric validation, and benchmark gate
  behavior.

The final documentation/fixture reproducibility commit is reported in the
Sprint handoff after it is created.

## Boundaries, retention, and next decision

B1/B2, real coefficients/calibration, sealed PhiUSIIL final tests,
PhreshPhish TEST, LegitPhish, and DeepURLBench were not accessed or created.
No external dataset or destination was contacted. The private X2B database was
not read, copied, changed, or deleted.

There are 30 calendar days from 2026-08-11 until the 2026-09-10
materialize-or-delete deadline. B1M is technically ready to be proposed within
that window, but may proceed only after separate explicit approval. This report
does not authorize it.

Sprint-wide outcome and related checkpoint links: [V2 Sprint 3 closure](SPRINT_3_CLOSURE.md).

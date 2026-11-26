# Sprint 7 performance evidence

These numbers are local regression targets for the research demonstration
release. They are not capacity, production-sizing, or internet
latency claims. No security, privacy, correctness, or scientific control was
reduced to obtain them.

## Host and configuration

- Date: 2026-07-29
- Host: HP Pavilion x360 Convertible 14-dy2xxx
- Operating system: Windows 11 build 26200
- Processor: 12th Gen Intel Core i5-1235U, 10 physical cores, 12 logical
  processors
- Installed memory: 16,858,472,448 bytes (15.70 GiB)
- Free space on C: before documentation: 263,153,291,264 bytes (245.08 GiB)
- PostgreSQL: the pinned local `postgres:17.10-bookworm` container over a
  loopback-only port and a uniquely named disposable migrated database
- Inputs: only `example.com`, `example.org`, `example.net`, the committed safe
  QR fixture, synthetic accounts, and generated secrets
- Predictor: clearly labeled deterministic development predictor

Argon2id remained at its library defaults used by the application:

- time cost: 3
- memory cost: 65,536 KiB
- parallelism: 4
- hash length: 32 bytes
- salt length: 16 bytes

Session entropy, CSRF, rate limiting, ownership checks, database constraints,
QR limits, message bounds, artifact integrity checks, privacy redaction,
cleanup correctness, and startup gates were unchanged.

## Results

For repeated operations, p95 uses the nearest-rank value after the stated
warmups. The 100-analysis transfer and 1,000-row cleanup are intentionally
single bounded operations, so their single duration is shown rather than
presented as a statistically meaningful percentile.

| Operation | Warmup / measured | Budget | Observed | Result |
| --- | ---: | ---: | ---: | --- |
| Passive URL API | 3 / 20 | p95 <= 250 ms | p95 6.057 ms | Pass |
| Message API with three URLs | 2 / 12 | p95 <= 500 ms | p95 8.020 ms | Pass |
| QR decode and analysis API | 1 / 8 | p95 <= 2,000 ms | p95 9.209 ms | Pass |
| Deterministic Investigator API | 3 / 20 | p95 <= 250 ms | p95 5.829 ms | Pass |
| Native login with Argon2id | 1 / 6 | p95 <= 1,500 ms | p95 264.274 ms | Pass |
| Saved-history list | 3 / 20 | p95 <= 300 ms | p95 26.213 ms | Pass |
| Saved-history detail | 3 / 20 | p95 <= 300 ms | p95 22.138 ms | Pass |
| Transfer 100 analyses | 0 / 1 | <= 1,500 ms | 103.804 ms | Pass |
| Cleanup 1,000 expired rows | 0 / 1 | <= 5,000 ms | 37.319 ms | Pass |
| Research artifact validation/load | 3 / 20 | p95 <= 100 ms | p95 5.962 ms | Pass |
| Synthetic research pipeline | 0 / 1 | <= 30,000 ms | 19,211.916 ms | Pass |
| Flutter local validation feedback | 2 / 20 | p95 <= 100 ms | p95 49.277 ms | Pass |
| Flutter Web cold first-frame proxy | 1 / 5 | p95 <= 3,000 ms | p95 1,801.565 ms | Pass |
| QR process peak working-set increase | one bounded run | <= 192 MiB | 1.289 MiB | Pass |

The Web proxy creates a fresh incognito headless Chrome session, navigates to
the loopback-only release build, then waits for the Flutter glass pane and a
non-empty screenshot. It measures first rendered application content, not
network API completion. ChromeDriver and the static server are stopped in a
`finally` path.

## Safety and cleanup evidence

`scripts/benchmark_release.py` creates a database named only under the
`quishguard_benchmark_` prefix, migrates it, and drops it in `finally` cleanup.
The post-run database count was zero. The research pipeline wrote only to the
validated repository `tmp` directory; its complete output was removed after
artifact measurement. The Web benchmark left no listener on ports 7358 or
4444. PostgreSQL and Mailpit were stopped after the run.

The benchmark prints aggregates and safe fixture identifiers only. It does not
print database credentials, generated account secrets, message bodies, or raw
private URLs. It is separate from normal API startup and is never invoked
automatically in production.

## Interpretation limits

- Results describe one local laptop with idle, single-process test clients;
  they do not represent concurrency, production load, or remote networks.
- TestClient includes application serialization and database work but not a
  real network stack. The separate Chrome result covers local Web rendering.
- The QR memory value is the increase in the Windows process peak working-set
  high-water mark across the bounded QR sequence. It is not allocator-level or
  native-library tracing and may understate allocations that remain below an
  earlier process high-water mark.
- The synthetic research pipeline result verifies mechanics only and says
  nothing about detector quality or production readiness.
- The documented upstream TestClient deprecation warning remains unchanged.

## Sprint 4A screenshot measurements

`scripts/benchmark_screenshot_runtime.py` uses only the authored safe OCR
fixtures, two warmups, and ten measured one-shot requests per class. Nearest-
rank p95 includes decode, QR, one-shot container startup/OCR, text/URL evidence,
aggregation, and response construction.

| Class | Preprocess p95 | QR p95 | worker + OCR p95 | residual p95 | full p95 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Normal | 33.576 ms | 12.369 ms | 1,392.708 ms | 2.712 ms | 1,437.719 ms |
| Bounded large | 255.222 ms | 55.767 ms | 1,671.696 ms | 7.633 ms | 1,974.259 ms |

The fixed worker exposes combined container-start/model-load/OCR timing rather
than separate internal startup and OCR clocks. Both full-request budgets pass,
every measured request stayed under eight seconds, and no container remained.
The adopted OCR gate measured peak worker RSS at 42,216 KiB and forced cleanup
at 0.520 seconds, inside the 384 MiB and ten-second mandatory bounds.

## Sprint 5A deterministic Investigator measurement

`scripts/benchmark_investigator_v2.py` uses three warmups and twenty measured
responses. Each response belongs to a fresh reserved `example.com` passive
analysis so the benchmark respects production rate controls. It uses the local
FastAPI TestClient and makes no external request.

| Measure | Result |
| --- | ---: |
| Minimum | 4.611 ms |
| Median | 5.581 ms |
| p95 (nearest rank) | 6.489 ms |
| Maximum | 6.572 ms |
| Engineering target | <=250 ms |

The target passes without weakening ownership, plan validation, grounding,
response-size checks, or rate controls. This is a local deterministic API
regression measurement, not a production load or end-user latency claim.

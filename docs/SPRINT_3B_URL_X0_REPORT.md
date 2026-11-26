# Sprint 3B-URL-X0 Completion Report

Date: 2026-08-07 (America/Chicago)  
Starting commit: `c96fe0e8d26c1e79bfffce672f932c1fc2d63e7d`  
Classification: **Private anti-phishing research / source-shift evaluation**

X0 passed its bounded acquisition-proof gate. Full acquisition, all model and
temporal scoring, both PhiUSIIL final tests, gates, artifacts, product changes,
message modelling, and Sprint 3C remain blocked.

## 1. Complete pinned manifest

- Dataset: `phreshphish/phreshphish`, release v1.0.1 (2026-02-07).
- Revision: `eabec4b7a66324b79cc8a0ad856d1731dc26fe1a`.
- Retrieval: `2026-08-08T04:47:42.407820Z`.
- Licence declaration: CC BY 4.0; card also says anti-phishing research only.
- Paper: arXiv `2507.10854v2` (2026-02-11); reviewed PDF SHA-256
  `815aadcf076c43e27947f14bdca52b7dc9262a9efa9ecfc7770347859d568490`.
- Files: 56 train shards, 21 test shards, 975 benchmark shards, one benchmark
  support file, three repository metadata files; 1,056 files total.
- Safe payload-file digest:
  `b228b90ddb5eecae2b985e9ed5c9d0de4d24332b1465e39d71ceb9fcdab03dca`.

`ml/configs/phreshphish_manifest_v1_0_1.json` records every payload path,
split/index, object ID, byte size, storage backend, LFS SHA-256, and Xet hash
where exposed. All 77 data shards are Xet-backed.

## 2. Observed aggregate rows

Pinned Parquet footers supplied rows; label pages supplied class aggregates.
No test URL, HTML, prediction, or metric was inspected.

| Split | Rows | Benign | Phish |
| --- | ---: | ---: | ---: |
| Train | 498,255 | 276,729 | 221,526 |
| Test | 168,060 | 91,260 | 76,800 |
| Total | 666,315 | 367,989 | 298,326 |

The inventory used 157,935 footer/trailer bytes and 93,671 label bytes. Its
safe digest is
`7cceecf30cb3728c6c8715d889f0525fabcd1c766e711cbe85c4ca48d4ff92f0`.

## 3. Count discrepancy

Published and observed train counts, test total, and total rows agree. The card
publishes 76,876 test phish rows, making its test classes sum to 168,136. The
pinned shards contain 76,800, exactly 76 fewer; their classes sum to the stated
168,060. Future planning must use the observed pinned aggregate. This changes
no protocol because no test score or threshold was calculated.

## 4. Full repository bytes

The exact all-file repository size is **36,590,689,756 bytes**, including 4,413
bytes for `.gitattributes`, `.gitignore`, and `README.md`.

## 5. Split and benchmark bytes

| Category | Bytes |
| --- | ---: |
| Train | 27,400,613,420 |
| Test | 9,175,760,158 |
| Benchmark | 14,311,765 |
| Dataset payload | 36,590,685,343 |
| Entire repository | 36,590,689,756 |

The benchmark total includes 975 generated files and the 5,867,550-byte
`benchmark/benign.txt` construction support file.

## 6. PyArrow verification

Only the ML research environment gained `pyarrow==25.0.0`. The reviewed
CPython 3.12 Windows AMD64 wheel is 27,945,954 bytes with PyPI SHA-256
`3f356afe61186395c861d5cd63dc21ff7d5fa335012a4668d979257df7fea0f5`.
Apache Arrow 25.0.0 was officially released 2026-07-10 under Apache-2.0.
The wheel declares no Python dependencies, was installed with
`--no-index --no-deps`, `pip check` passed, and `pip-audit` found no known
vulnerabilities. Backend/Flutter/production inference dependencies are
unchanged.

## 7. One-train-shard probe

The smallest train shard, `data/train-055.parquet`, has 361 rows and
20,213,199 bytes. The probe first requested `sha256,label`, then
`sha256,url,label,date,target`. It excluded `html,lang,lang_score`.

Nine exact HTTP 206 responses transferred 40,578 bytes (about 0.20075% of the
shard) in 3.7075 seconds. The safe source-ID digest is
`6d82cc634eae0f8751c79d9d5bf218122e4a15e39c856444591137efbcc9583c`.
Raw URL values were not printed, converted, hashed, logged, fixtured, or
persisted and the transient Arrow table was released.

## 8. HTML non-transfer proof

The footer places HTML at bytes `27,896-20,211,532`. Remote ranges were
`20,213,191-20,213,198`, `20,211,533-20,213,198`, and selected data ranges
between `4-25,930`; none intersects HTML. HTML bytes transferred: **0**.

PyArrow's logical 65,536-byte metadata read extended into HTML. The sparse
transport fetched only the exact footer/trailer and zero-filled the unrequested
prefix. Projection-stage client reads overlapping HTML: **0**. This records the
enforcement honestly rather than claiming unguarded PyArrow avoids HTML.

## 9. Probe bytes versus shard

40,578 of 20,213,199 bytes were transferred; 20,172,621 bytes were avoided,
including all 20,183,637 HTML-column bytes. A full/unexpected response fails
before body consumption.

## 10. Cache and temp audit

Isolated `TEMP`/`TMP` and Hugging Face cache snapshots remained at zero files
and zero bytes before/after the probe. No transport cache/temp file was
created. The reviewed wheel, paper, pytest, audit, and runtime temporary files
were deleted after review. Committed evidence contains no HTML or raw URL.

## 11. Peak memory

Probe peak working set rose from 46,518,272 to 55,693,312 bytes, a 9,175,040-
byte high-water increase. This includes native allocations but is not
allocator-level tracing.

## 12. Date semantics

The v2 paper calls `date` the date of collection. Footer metadata has no nulls
and day granularity: train `2024-07-02` through `2025-09-08`; test
`2025-09-08` through `2025-12-16`. The shared boundary day does not prove
strict timestamp ordering. Phish came primarily from feeds and rapid scraping;
benign came from telemetry/search, with documented periods of no benign
collection. Common high-level meaning does not prove identical class
collection mechanisms. Temporal scoring/generalization remains unapproved.

## 13. `sha256` semantics

The pinned card and paper do not define what it hashes, and no immutable source
code revision was authoritatively mapped to this dataset pin. Hex format and
zero nulls do not establish meaning. It remains an opaque source identifier,
not an asserted HTML, raw/normalized URL, or row digest.

## 14. `target` semantics

The paper uses target for an impersonated organization/brand and top phishing
targets, but does not document row assignment. Test target nulls (91,260) equal
test benign count; train target nulls (276,644) are 85 fewer than train benign
rows. Aggregates cannot prove row alignment. `target` may later support
approved concentration diagnostics, but is not campaign identity and is
excluded from prediction.

## 15. Rights boundary

CC BY 4.0 plus the card's anti-phishing-research-only wording does not approve
public model redistribution, production/commercial use, or public derived data.
Only private anti-phishing/source-shift research is approved. Public/production
use needs explicit rights review or maintainer clarification.

## 16. Proposed full URL-only transfer

Exact compressed selected-column bytes are 34,037,387 train plus 11,478,108
test = **45,515,495 bytes**. Adding exact 157,935 footer/trailer body bytes
gives a proposed **45,673,430 response-body bytes**. HTTP/TLS framing is not
file body. This is calculated metadata, not acquisition authorization.

## 17. Proposed next source-shift protocol

After separate approval: acquire only the five columns; privacy-screen train
URLs; generate minimized lexical/group data; delete raw/cache copies; use
PhreshPhish train only for source characterization; freeze source digests,
adapter/privacy/grouping contracts, fixed PhiUSIIL reference, threshold,
metrics, uncertainty, and one-use test registry before requesting test access.
If later approved, score official test once at the frozen threshold as source-
shift evidence, not product validation. Keep temporal scoring and test-derived
benchmarks out initially; keep both PhiUSIIL final tests sealed.

## 18. Files changed

Created the X0 script, tests, safe manifest/evidence, and this report. Updated
the ML research lock/config and relevant assumptions, decisions, limitations,
privacy, security, reproducibility, testing, governance, README, and changelog.
No backend, API, Flutter, database, predictor, feature schema, risk,
confidence, production configuration, artifact, or detector behavior changed.

## 19. Tests and audits

- Focused X0 tests: 6 passed.
- Full ML suite: 110 passed; 96.92% branch coverage against 95% required.
- Ruff format/check: passed for 37 ML/X0 files.
- Strict mypy: passed for 18 ML modules and the standalone X0 script.
- `pip check`: passed; ML `pip-audit`: no known vulnerabilities.
- Repository audit: all checks passed, including zero secret-history matches,
  sensitive tracked env files, or executable model artifacts/loaders.
- Evidence invariants, Git whitespace, raw/processed/artifact tracking, and
  HTML/raw-URL-marker scans passed.
- Bandit passed after documenting the exact pinned-HTTPS allowlist at the one
  standard-library URL-open site.

An initial full-suite harness placed pytest's base temp inside the repository,
causing the existing outside-repository boundary test to fail as designed (109
passed, one harness failure). The correctly isolated rerun passed all 110; no
source behavior was changed for that harness error. No test model-scored
PhreshPhish.

## 20. Shutdown

No PostgreSQL, Mailpit, FastAPI, Flutter, ChromeDriver, model-training, or
scoring service was started. Final process/port checks and temporary-process
shutdown are reported at handoff.

## 21. Working tree and stop

Safe evidence is committed only after the final gate and cleanup. The final
handoff reports commit/status. Stop after X0; do not begin full acquisition,
test/temporal scoring, unsealing, gate/artifact/product work, message modelling,
or Sprint 3C without new explicit approval.

Authoritative sources: pinned [dataset card](https://huggingface.co/datasets/phreshphish/phreshphish/blob/eabec4b7a66324b79cc8a0ad856d1731dc26fe1a/README.md),
[paper v2](https://arxiv.org/abs/2507.10854v2),
[Arrow 25.0.0](https://arrow.apache.org/blog/2026/07/10/25.0.0-release/),
[PyArrow 25.0.0](https://pypi.org/project/pyarrow/25.0.0/), and
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Sprint-wide outcome and related checkpoint links: [V2 Sprint 3 closure](SPRINT_3_CLOSURE.md).

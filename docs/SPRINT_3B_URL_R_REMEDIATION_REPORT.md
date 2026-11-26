# Sprint 3B-URL-R Shortcut-Remediation Checkpoint

Date: 2026-08-07

Branch: `codex/v2-development`

Starting commit: `34a4845b3eda5504e190b91b7ce20d6698750522`

Classification: **Research-only diagnostic evidence; not product validation**

## 1. Decision and scope

The pre-final shortcut-remediation work produced **Outcome B**: performance
falls materially after controlling the HTTPS/source-format shortcut, but some
lexical signal remains. That result does not justify model selection, frozen
numerical gates, final-test access, an artifact, or any product detector change.

The original and independently split HTTPS-control final sets remain sealed.
No final-test metrics exist. The candidate set was held constant at the twenty
approved configurations. The product feature schema, result schemas, policy
versions, predictor, and API behavior did not change.

## 2. HTTPS-only control corpus

The same exact rule was applied to both labels: retain a record only when the
already extracted feature `scheme_is_https == 1`; `used_assumed_scheme` must be
zero. No destination was contacted and no raw URL was reconstructed or stored.

| Measure | Count |
| --- | ---: |
| Privacy-screened source rows | 227,312 |
| Retained HTTPS rows | 178,249 |
| Retained legitimate | 134,844 |
| Retained phishing | 43,405 |
| Excluded non-HTTPS | 49,063 |
| Excluded legitimate / phishing | 0 / 49,063 |
| Excluded assumed-scheme rows | 0 |
| Existing privacy quarantine | 8,472 |
| Transformation failures | 11 |

The all-phishing exclusion is itself important evidence that scheme/source
format is heavily class-linked in PhiUSIIL. It is not treated as a cleaning
success or generalization evidence.

The minimized control record digest is
`abfb07cfcdd2a3bd74e640f85e735c83101cba76454f34191717fa4d780c26f5`.
The control configuration digest is
`29855fcfb07f5f4a9653aee3669d94d597f407a0a35bf96c021ae29cc918dcce`.

## 3. Independent control split and leakage checks

The control used seed `2026080701`, its own grouped 60/15/10/15 split, its own
sealed final files, and separate approval/registry paths. It did not reuse the
original split assignments.

| Partition | Rows | Legitimate | Phishing | Independent groups | Registered domains |
| --- | ---: | ---: | ---: | ---: | ---: |
| Train | 106,646 | 80,874 | 25,772 | 80,382 | 80,447 |
| Validation | 26,661 | 20,218 | 6,443 | 22,443 | 22,488 |
| Calibration | 17,774 | 13,479 | 4,295 | 15,699 | 15,735 |
| Sealed final | 26,661 | 20,218 | 6,443 | 22,443 | 22,453 |

There were 140,967 independent groups before splitting. Mixed-label components
quarantined 507 rows across 46 conflicts. The near-duplicate diagnostic found
692 pairs. Both control approval and final-test registry files are absent.

## 4. Fixed-reference comparison

The previously reported ordinary decision tree (`max_depth=8`,
`min_samples_leaf=500`) was reused only as a fixed diagnostic reference. It was
not reselected.

| View | PR-AUC | ROC-AUC | Recall | FPR |
| --- | ---: | ---: | ---: | ---: |
| Original full feature view | 0.988797 | 0.988950 | 0.920219 | 0.001188 |
| Original, scheme fields removed | 0.741102 | not used for decision | 0.538467 | 0.067224 |
| Independent HTTPS-only control | 0.929682 | 0.959733 | 0.880956 | 0.052181 |

The control recovers part of the lost ranking signal but not the original
operating behavior. The original result is therefore substantially inflated by
source-format/scheme information.

## 5. All twenty approved candidates

Values are `PR-AUC / recall / FPR` on validation. `Original` is the full
PhiUSIIL view, `scheme-free` removes `scheme_is_https` and
`used_assumed_scheme`, and `HTTPS` is the independently split control.

| Candidate | Original | Scheme-free | HTTPS control |
| --- | --- | --- | --- |
| RF balanced d12 leaf200 | .990842 / .903869 / .001436 | .792412 / .718540 / .236127 | .943913 / .908583 / .038134 |
| RF balanced d12 leaf50 | .991587 / .904380 / .001188 | .805853 / .796861 / .228306 | .949076 / .900978 / .027302 |
| RF balanced d8 leaf200 | .990921 / .900073 / .001485 | .786974 / .629416 / .171675 | .943740 / .906410 / .038085 |
| RF balanced d8 leaf50 | .991538 / .901460 / .000990 | .786549 / .741095 / .228306 | .947252 / .902685 / .031358 |
| RF ordinary d12 leaf200 | .990798 / .928978 / .001881 | .784037 / .713066 / .228207 | .948352 / .900357 / .030765 |
| RF ordinary d12 leaf50 | .991864 / .907737 / .000792 | .793815 / .589051 / .111579 | .952068 / .900047 / .024483 |
| RF ordinary d8 leaf200 | .990525 / .908905 / .001733 | .769197 / .587956 / .122321 | .946993 / .900202 / .031556 |
| RF ordinary d8 leaf50 | .991569 / .908978 / .000644 | .764196 / .530438 / .066729 | .950539 / .900047 / .025423 |
| Tree balanced d4 leaf100 | .980017 / .906277 / .002970 | .694865 / .488905 / .039206 | .895882 / .849759 / .055792 |
| Tree balanced d4 leaf500 | .980017 / .906277 / .002970 | .694665 / .488905 / .039206 | .896209 / .849759 / .055792 |
| Tree balanced d8 leaf100 | .990466 / .907737 / .000050 | .746011 / .530219 / .053265 | .940289 / .901288 / .050648 |
| Tree balanced d8 leaf500 | .988807 / .908321 / .000842 | .745111 / .578248 / .113658 | .923365 / .881732 / .059848 |
| Tree ordinary d4 leaf100 | .979725 / .911679 / .002871 | .694224 / .523212 / .084600 | .902112 / .901133 / .089326 |
| Tree ordinary d4 leaf500 | .979725 / .911679 / .002871 | .694037 / .523212 / .084600 | .901127 / .901133 / .089326 |
| Tree ordinary d8 leaf100 | .990360 / .903650 / 0 | .745927 / .539416 / .058066 | .938004 / .898184 / .050203 |
| Tree ordinary d8 leaf500 | .988797 / .920219 / .001188 | .741102 / .538467 / .067224 | .929682 / .880956 / .052181 |
| Logistic balanced C=.1 | .980853 / .900219 / .000990 | .863168 / .833285 / .191426 | .908144 / .873351 / .089475 |
| Logistic balanced C=1 | .980994 / .901022 / .000099 | .960429 / .900730 / .023712 | .908731 / .873351 / .089425 |
| Logistic ordinary C=.1 | .980177 / .900146 / .000545 | .851604 / .832482 / .225682 | .903325 / .824461 / .050401 |
| Logistic ordinary C=1 | .980243 / .900511 / .000099 | .962128 / .900219 / .022276 | .903811 / .823685 / .050450 |

This table is diagnostic comparison only. No row is selected.

The deterministic development policy was also compared using the unchanged
full product feature contract. On the original validation partition it had
recall .049635 and FPR .0002475; on the HTTPS-control validation partition it
had recall .020798 and FPR .0002968. It remains the product predictor because
this research phase is not authorized to replace it, not because these values
constitute empirical approval.

## 6. Source-format diagnostic

There is only one declared dataset source, so genuine source prediction and
leave-one-source-out generalization are impossible. The implemented substitute
is explicitly labelled:

> WITHIN-SOURCE FORMAT-COHORT PROXY — NOT SOURCE GENERALIZATION

The proxy distinguishes HTTPS cohort membership after removing the two direct
scheme fields. Its results show that other lexical fields still reveal source
format:

| Proxy | Accuracy | Balanced accuracy | PR-AUC | ROC-AUC |
| --- | ---: | ---: | ---: | ---: |
| Logistic C=1 | .997050 | .995544 | .997528 | .998730 |
| Tree | .800060 | .687490 | .863395 | .793930 |
| Forest | .702550 | .512980 | .832228 | .728990 |

TLD total-variation distance is .316387. The strongest normalized proxy
signals include URL length (.3820), subdomain count (.3202), path length
(.2816), hostname length (.2557), hostname-label structure (.1617), query
features (.1242), and digit features (.1038). This is evidence of a broader
source-format shortcut, not a reason to remove one more field ad hoc.

## 7. Domain and class concentration

The inverse-Simpson effective registered-domain counts are 71,849.33 for
legitimate rows and only 17.567 for phishing rows; effective independent-group
counts are 71,849.33 and 17.565 respectively. The top ten privacy-safe phishing
domain ranks account for 44.1254% of validation phishing rows and 44.7146% of
true positives.

| Stratum | Rows / class support | PR-AUC | ROC-AUC | Recall | FPR |
| --- | --- | ---: | ---: | ---: | ---: |
| All HTTPS validation | 26,661 | .929682 | .959733 | .880956 | .052181 |
| Excluding top 10 phishing domains | remaining validation | .905828 | .959045 | .871667 | .052181 |
| Frequent domains (at least 5 rows) | 3,787 phishing only | not meaningful | not meaningful | .903090 | not meaningful |
| Rare domains (exactly 1 row) | 20,218 legitimate / 1,831 phishing | .852173 | .951075 | .850901 | .052181 |

The frequent-domain stratum contains only phishing examples and cannot support
two-class PR-AUC, ROC-AUC, or FPR. Results are materially concentrated even
after grouped splitting.

## 8. Controlled ablations

These ablations use the scheme-free original fixed-reference view.

| Additional group removed | PR-AUC | Change | Recall | FPR |
| --- | ---: | ---: | ---: | ---: |
| None | .741102 | — | .538467 | .067224 |
| Length | .733889 | -.007214 | .581240 | .099550 |
| Hostname structure | .829531 | +.088429 | .620657 | .037374 |
| Path/query | .741102 | 0 | .538467 | .067224 |
| Encoded/Unicode | .741102 | 0 | .538467 | .067224 |
| Shortener | .741102 | 0 | .538467 | .067224 |
| Suspicious token | .741102 | 0 | .538467 | .067224 |
| Brand | .741102 | 0 | .538467 | .067224 |

Removing hostname structure improves the fixed tree, suggesting additional
shortcut/noise interaction. This post-hoc diagnostic cannot be used to select
a new model.

## 9. Recall, FPR, and calibration interpretation

The scheme-free reference recall of .538467 is not adequate evidence of useful
detector behavior. The HTTPS reference retains .880956 recall, but its .052181
FPR is far above the previously proposed .01 goal. Even the strongest HTTPS
candidate FPRs remain materially above the original result. Because the source
construction and domain concentration remain confounded, no product-acceptable
recall or FPR is declared and the provisional gates remain unfrozen.

Both fixed-reference diagnostics use Platt calibration fitted only on their
calibration partitions; isotonic calibration was not used.

| View | Brier | Log loss | ECE | Legitimate Brier | Phishing Brier |
| --- | ---: | ---: | ---: | ---: | ---: |
| Scheme-free original | .1671493 | .4996231 | .0447978 | .1160355 | .2425178 |
| HTTPS control | .0476289 | .1749218 | .0117063 | .0174589 | .1423019 |

These are validation diagnostics, not evidence that calibration transfers to
another source or real use.

## 10. Required next action

Do not freeze gates or unseal either final set. The next scientific step is an
independent source-shift evaluation whose source families and collection
formats do not trivially encode the label. Dataset acquisition still requires
separate approval.

## 11. Independent-source proposal — not approved for download

**Proposed source:** LegitPhish Dataset version 2, Mendeley Data record
`hx4m73v2sf/2`, DOI `10.17632/hx4m73v2sf.2`, published 2025-05-22, licensed
CC BY 4.0. The record identifies contributors Rachana Potpelwar, Uday Kulkarni,
and Jaishri Waghmare and supplies `url_features_extracted1.csv` (8.55 MB).

Canonical records:

- https://data.mendeley.com/datasets/hx4m73v2sf/2
- https://data.mendeley.com/datasets/compare/hx4m73v2sf
- https://pmc.ncbi.nlm.nih.gov/articles/PMC12538017/
- https://www.sciencedirect.com/science/article/pii/S2352340925006961

The publisher states 101,219 rows, while its displayed class counts sum to
101,218 (63,678 phishing and 37,540 legitimate). It also inconsistently
describes the number of engineered fields. Both discrepancies must be resolved
by an approved schema-only inspection before use.

The proposed role is **independent source-shift/generalization evaluation
only**, not pooled training. The reported phishing sources include URLHaus,
PhishTank, and other verified repositories; legitimate examples come from
Google Search API, Wikipedia, Stack Overflow, and reputable sites. Those
different source families are likely class-linked, and an HTTPS feature is
provided, so source-format shortcut risk remains high. Exact upstream
proportions, collection dates, rights inheritance, duplicate structure, and
independent-domain support remain unresolved.

If separately approved, acquisition must use only the canonical HTTPS publisher
record; capture version, licence, retrieval time, byte size, and locally
computed SHA-256; store the raw file only under ignored localhost research
storage; quarantine raw URL values before feature work; prevent destination
contact; and delete source/derived private copies at the approved retention
deadline. No file or metadata was downloaded during this checkpoint.

## 12. Privacy, security, and reproducibility evidence

- The complete remediation run is wrapped in the destination-network guard.
- No active DNS, HTTP, browser, certificate, redirect, screenshot, or external
  AI operation exists in the path.
- Byte scans found no `http://` or `https://` marker in either minimized
  ingestion database or the remediation report.
- Raw, processed, split, run, approval, registry, and generated-artifact roots
  remain ignored; `git ls-files ml/data ml/runs` is empty.
- The repository audit passed all checks: no tracked sensitive environment
  file, no history secret match, no executable model artifact, and no backend
  executable model loader.
- Approval and registry files are absent. `final_test_metrics_present` is
  false; `product_predictor_changed` is false.

Two complete real runs produced the same scientific digest:
`fa954c4284c108b3e23ed468e9a7b46ba4b9463221a206a3213907fcc36c317c`.
Operational runtimes were 365.8398 and 277.4344 seconds and are intentionally
excluded from that digest.

## 13. Verification results

| Gate | Result |
| --- | --- |
| ML test suite | 104 passed; 95.27% branch coverage |
| ML format/lint/type/security | 36 files formatted; Ruff pass; mypy pass; Bandit pass |
| Backend suite with PostgreSQL | 535 passed, 1 expected Mailpit skip; 95.15% branch coverage |
| Explicit Mailpit integration | 1 passed |
| Alembic | `410d5679314f (head)`; no schema drift |
| Backend format/lint/type/security | 117 formatted; Ruff, mypy, Bandit pass |
| Dependency integrity | `pip check` pass |
| Backend dependency audit | no known vulnerabilities |
| ML dependency audit | no known vulnerabilities |
| Repository audit | all checks passed |
| Root scripts | format, mypy, Bandit pass; three pre-existing Ruff I001 findings remain |

The three unchanged root-script import-order findings are in
`benchmark_release.py`, `verify_backup_restore.py`, and
`verify_release_versions.py`. They predate this remediation and are outside its
approved change scope.

## 14. Commands executed

Representative acceptance commands (from the repository root unless noted):

```powershell
..\.venv\Scripts\python.exe -m pytest                  # from ml/
..\.venv\Scripts\ruff.exe format --check .            # from ml/
..\.venv\Scripts\ruff.exe check .                     # from ml/
..\.venv\Scripts\mypy.exe                             # from ml/
..\.venv\Scripts\bandit.exe -q -r src                 # from ml/
.\.venv\Scripts\python.exe scripts\run_postgres_tests.py tests
$env:RUN_LOCAL_SERVICE_TESTS='1'; ..\.venv\Scripts\python.exe -m pytest tests\integration\test_local_services.py
..\.venv\Scripts\alembic.exe upgrade head
..\.venv\Scripts\alembic.exe current
..\.venv\Scripts\alembic.exe check
.\.venv\Scripts\python.exe scripts\audit_repository.py
powershell -ExecutionPolicy Bypass -File scripts\local_services.ps1 status
powershell -ExecutionPolicy Bypass -File scripts\local_services.ps1 stop
```

Dependency audits used the locked backend and ML environments. Privacy scans
used binary-safe literal searches against the minimized databases and report;
no raw values are reproduced here.

## 15. Commits and files

Focused implementation commits:

- `1f3cedc` — HTTPS-only remediation corpus
- `95f7f80` — shortcut-controlled diagnostics
- `fe474b1` — offline-remediation enforcement
- `e4046c7` — remediation failure boundaries
- `93acf4d` — formatting and static-analysis closure

Created modules/configuration:

- `ml/configs/empirical_phiusiil_https_control.toml`
- `ml/src/security_analyzer_v1_ml/empirical_remediation.py`
- `ml/src/security_analyzer_v1_ml/empirical_remediation_training.py`
- `ml/tests/test_empirical_remediation.py`
- `ml/tests/test_empirical_remediation_training.py`

Generated data and reports remain ignored and uncommitted.

## 16. Placeholders, limitations, and unfinished items

- There is still no approved empirical production model or artifact.
- PhiUSIIL is one source whose label is entangled with source format and domain
  concentration; the control cannot establish cross-source generalization.
- Source prediction is impossible with one declared source; the cohort proxy is
  explicitly not a substitute for source-generalization evidence.
- The final sets remain sealed, gates remain unfrozen, and model selection is
  suspended.
- LegitPhish is a proposal only. Its row/schema discrepancies, provenance,
  rights inheritance, and shortcut risks require review before download.
- Active inspection and external AI remain disabled; this work does not alter
  the deterministic development predictor.
- The three pre-existing root Ruff import-order findings remain accepted for
  this checkpoint only.

## 17. Service shutdown and handoff gate

PostgreSQL and Mailpit were healthy during their explicit tests and were then
stopped cleanly. No listener remained on ports 45432, 41025, 48025, 8000, 7357,
or 9515; no Python, Flutter, or ChromeDriver process remained from the gate.

The handoff is complete only with the documentation commit present and a clean
working tree; the final status check is reported with the commit identifiers.

**Stop condition:** wait for separate approval before downloading any
independent source, freezing gates, selecting a model, accessing final-test
metrics, packaging an artifact, or changing the product predictor.

Sprint-wide outcome and related checkpoint links: [V2 Sprint 3 closure](SPRINT_3_CLOSURE.md).

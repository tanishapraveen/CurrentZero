# V2 Sprint 3A Completion Report

Date: 2026-08-07  
Branch: `codex/v2-development`  
Starting HEAD: `2f3c067436f78e93b4a37ac1c2ddcba5606d37e7`  
Scope: dataset governance, source approval, privacy preprocessing, and
experiment design only

## Outcome

Sprint 3A documentation and governance are complete. No external dataset was
downloaded, no source directory was populated, no empirical model was trained,
no artifact or dependency was created, and no backend, Flutter, API, database,
feature-schema, or detector behavior changed.

The current deterministic development predictors and production rejection of
placeholder/research classification remain unchanged. Sprint 3B is not
authorized.

Sprint-wide outcome and later checkpoint links: [V2 Sprint 3 closure](SPRINT_3_CLOSURE.md).

## 1. Finalized candidate-source matrix

The complete source-level matrix, metadata, rights, risks, retention, integrity,
and approval states are in `V2_DATASET_GOVERNANCE.md`.

| Family | Leading candidate | State | Permitted now |
| --- | --- | --- | --- |
| URL | UCI PhiUSIIL | `CONDITIONALLY_APPROVABLE` | Metadata/provenance review only; no download |
| URL secondary | LegitPhish v2 | Secondary `CONDITIONALLY_APPROVABLE` | Metadata review only |
| URL dated positive | PhishTank | `RIGHTS_CLARIFICATION_HOLD` | Terms clarification only |
| URL dated positive | OpenPhish | `RESEARCH_ONLY_HOLD` | Terms/program review only |
| URL popularity | Tranco | `AUXILIARY_ONLY` | Metadata review only; never a benign label |
| Message | Mishra/Soni SMS Phishing Dataset | Leading `CONDITIONALLY_APPROVABLE` | Provenance/privacy/component review only; no download |
| Message spam | UCI SMS Spam Collection | `AUXILIARY_ONLY` | Metadata review only |
| Message synthetic | Mendeley balanced LLM corpus | `AUXILIARY_ONLY` | Metadata review only; never empirical proof |

Other reviewed message sources remain held or rejected as recorded in the
governance matrix.

## 2. Exact recommended URL sources

The first recommended source is UCI PhiUSIIL, conditional on final provenance,
source-shortcut, duplicate/domain, component-rights, and private path/query
review. Its declared 235,795 rows—134,850 `legitimate` and 100,945 phishing—
are publisher metadata, not independently verified findings.

If approved, only the raw URL and source label are read. Every supplied
webpage/source-code/derived feature is ignored, and QuishGuard re-extracts the
unchanged 26 values in `url-lexical-1.0.0` without destination contact.

LegitPhish v2 is recommended only as a secondary conditional source-shift
candidate after its underlying sources/rights and grouping are approved.

## 3. Exact recommended message sources

No message source is approved as the primary empirical corpus.

The leading candidate for a later source-specific approval is the 2022
Mishra/Soni **SMS PHISHING DATASET FOR MACHINE LEARNING AND PATTERN
RECOGNITION**: 5,971 declared raw messages separated into 4,844 ham, 489 spam,
and 638 smishing under CC BY 4.0. Its Internet-image transcription, inherited
sources, labelling by source, dates, privacy, duplicates, and independent
campaign/template support remain unresolved.

UCI SMS Spam is recommended only for auxiliary benign/spam separation,
false-positive behavior, and mechanics. Spam is not mapped to phishing.

## 4. Sources rejected or held

- OpenPhish: research-only/noncommercial/no-sharing/derivative restrictions;
  public/distributable artifact use requires written permission.
- PhishTank: current/archived terms do not clearly establish all required
  derivative-model and public distribution rights.
- Tranco: auxiliary concentration/popularity analysis only; membership does not
  prove benignness and underlying terms are mixed.
- UCI Phishing Websites: feature-only historical representation is incompatible
  with the approved raw-URL re-extraction experiment.
- Suspicious Phishing URL Detection: raw URL field, component sources, labels,
  and groups need more review.
- Zenodo 624-message corpus: file licence, collection/annotation, class support,
  message type, dates, and grouping are unresolved.
- Mendeley balanced LLM message corpus: synthetic, suitable only for separated
  robustness/mechanics diagnostics.
- Figshare seven-email aggregation: component rights, PII, threads, duplicates,
  and spam/phishing harmonization are unresolved.
- Mendeley Spam E-mail and Phishing Detection: record lacks usable file, count,
  provenance, label, date, and privacy metadata.
- CMU Enron: not phishing-specific, no clear reusable-data licence identified,
  and too much personal/thread/identity risk.
- BangalaBarta: noncommercial licence and Bangla language are outside the first
  English experiment.

## 5. Licensing summary

CC BY 4.0 publisher declarations exist for PhiUSIIL, LegitPhish, the
Mishra/Soni SMS corpus, UCI SMS Spam, the LLM-generated SMS corpus, the Figshare
aggregation, and the sparse Mendeley email record. Attribution permission does
not resolve upstream component provenance, privacy, label validity, or group
leakage.

OpenPhish stays noncommercial/research-only without written permission.
PhishTank stays on rights clarification. Tranco source terms are not treated as
uniform. Every source still requires an exact-version approval before
acquisition and separate approval for any public artifact or production use.

## 6. Privacy and governance plan

Future approved data remain in ignored, locally access-controlled `ml/data`
areas, excluded from ordinary backups, logs, and source control. URL records
are inert and cannot initiate DNS, HTTP, browser, redirect, certificate, or
other destination contact.

Source manifests record exact identity, version, licence/rights snapshot,
publisher/checksum, local SHA-256, expected size, adapter, labels, privacy,
retention/deletion, and allowed questions. Digest or policy mismatch fails
closed. Raw data and temporary extraction/caches are deleted at the end of the
approved research/rights window. Only aggregate non-identifying evidence may be
committed.

## 7. Label policy

URLs use `phishing_verified`, `legitimate_reference`, and
`ambiguous_or_unverified`. `legitimate_reference` is not a safety claim, and
absence from a threat feed cannot create it.

Messages use separate `phishing_or_social_engineering`, `benign_message`,
`unsolicited_spam`, and `ambiguous` states. Malware is positive only when the
message itself is an approved social-engineering delivery example. Secondary
concepts require approved annotation rather than retrospective detector labels.

## 8. Inclusion and exclusion policy

Only exact approved source versions with valid rights/provenance, label maps,
privacy transforms, bounds, digests, and grouping are eligible. Credentials,
tokens, literal codes, private/stolen messages, malware binaries, phishing
kits, unclear-rights records, source-negative “benign” guesses, unsupported
languages, and conflicting components are excluded or quarantined.

Synthetic records and ordinary spam cannot establish primary phishing
performance. Conflicting components are quarantined rather than majority-voted.

## 9. Leakage and grouping plan

URL connected components cover raw/normalized duplicates, registered domain,
campaign/target/source IDs, path/query templates, character/token similarity,
and mutation family. Message components cover raw/privacy-normalized hashes,
thread/campaign/template/source ancestry, near-duplicate similarity, quoted
chains, repeated URL/domain relationships, and synthetic generator family.

One component stays in one split. Cross-source checks occur after source-level
adaptation. Reports show rows and independent groups for every split/subgroup;
group-respecting uncertainty is preferred.

The provisional split is 60/15/10/15 train/validation/calibration/final test.
It may be adjusted once before sealing only if independent support requires it.
Final-test labels require matching frozen digests, separate human approval,
and one experiment-global consumption record.

## 10. Temporal-evaluation limitations

PhiUSIIL alone cannot support temporal robustness because reliable row dates
are not currently available. File order, rank, source order, or domain age will
not be treated as time. When trustworthy times exist, later independent groups
are held downstream. Otherwise reports must say:

> Temporal generalization was not empirically established.

## 11. Provisional versus frozen artifact targets

The previously discussed recall 0.90, FPR 0.05, confidence-bound, and subgroup-
FNR values are provisional safety goals only. No numerical artifact gate is
frozen.

After approved data/group support and distributions are known, train and
validation determine defensible constraints, calibration fits only the
calibration set, the numerical gate/config/digests are frozen, and only then
may a separate approval unseal the final test. The final test cannot choose its
own acceptance criteria.

## 12. Experiment matrices

URL comparisons are the deterministic baseline, regularized logistic
regression, constrained decision tree, and bounded random forest, all using the
same 26-feature contract/splits. Message comparisons are deterministic rules,
word/character/combined TF-IDF logistic models, calibrated TF-IDF linear SVM,
and URL-only/text-only/combined ablations.

Selection considers recall/FNR, benign FPR, PR-AUC, calibration, subgroup and
source/temporal stability where supported, latency, size, explainability, and
reproducibility. Simpler eligible models win unless complexity has a meaningful
advantage.

## 13. Source-shortcut plan

Held-source-out evaluation, source-prediction diagnostics, source-wise results,
each-source-removed comparisons, and formatting/feature ablations test scheme,
domain, path/query, brand, shortener, token, header, punctuation, placeholder,
case, line-ending, and transcription shortcuts.

Performance collapse is reported as shortcut learning. Row-random results are
labelled **LEAKAGE-INFLATION DIAGNOSTIC — NOT VALID MODEL PERFORMANCE** and may
not support an artifact or product claim.

## 14. Message preprocessing plan

`message-text-privacy-1.0.0-draft` proposes deterministic bounded transformation
before learned features. It replaces private values with `<URL>`, `<EMAIL>`,
`<PHONE>`, `<CODE>`, `<ACCOUNT_ID>`, and `<REFERENCE_ID>` while retaining safe
presence/count categories. It preserves scientifically meaningful wording,
punctuation, negation, and quoted-warning context.

Raw text remains local/request-bounded, absent from logs/reports/artifacts, and
is not user context. The contract is not implemented and cannot lose `-draft`
until Sprint 3B approval and privacy/leakage tests pass. Learned diagnostics do
not replace deterministic user-facing evidence.

## 15. Files changed

Created:

- `docs/V2_DATASET_GOVERNANCE.md`
- `docs/V2_EXPERIMENT_PLAN.md`
- `docs/V2_MESSAGE_PREPROCESSING.md`
- `docs/SPRINT_3A_REPORT.md`

Updated:

- `CHANGELOG.md`
- `ml/README.md`
- `docs/ACCESSIBILITY_EVIDENCE.md`
- `docs/ASSUMPTIONS.md`
- `docs/DATASET_CARD.md`
- `docs/DECISIONS.md`
- `docs/EVALUATION.md`
- `docs/KNOWN_LIMITATIONS.md`
- `docs/MANUAL_ACCEPTANCE.md`
- `docs/MODEL_CARD.md`
- `docs/PRIVACY.md`
- `docs/REPRODUCIBILITY.md`
- `docs/SECURITY.md`
- `docs/SPRINT_2_V2_REPORT.md`
- `docs/TESTING.md`
- `docs/TRAINING.md`
- `docs/V2_ARCHITECTURE.md`
- `docs/V2_ENGINEERING_GATES.md`
- `docs/V2_PRIVACY_SECURITY.md`
- `docs/V2_ROADMAP.md`

No runtime, dependency, migration, API, feature-schema, fixture, model, or data
file changed.

## 16. Commits

- `45db301` — `docs(ml): govern V2 empirical data sources`
- `2aee877` — `docs(ml): freeze V2 empirical experiment design`
- `cb5cb58` — `docs(v2): align research governance records`

The final focused documentation/evidence commit contains this report and the
acceptance-result updates; its full ID is reported in the handoff because a
commit cannot contain its own ID.

## 17. Remaining dataset approvals

Before any download:

1. PhiUSIIL provenance, upstream rights, private URL, class-format, duplicate,
   domain concentration, and campaign/group review.
2. A decision whether LegitPhish may be reviewed as a secondary URL source.
3. Mishra/Soni component provenance/rights, label method, privacy, date,
   duplicate, campaign/template, and independent-group review.
4. A decision whether UCI SMS Spam auxiliary acquisition is scientifically
   useful after a primary message source is identified.
5. Written rights clarification before PhishTank/OpenPhish use.
6. Source-specific storage size, retention date, checksum, and retrieval
   approval for each selected exact version.
7. Sprint 3B bounded streaming/sharding/sampling, preprocessing implementation,
   near-duplicate grouping, metrics, and final-test isolation approval.

## Acceptance results

| Gate | Result |
| --- | --- |
| ML tests and branch coverage | 67 passed; 97.15% coverage (minimum 95%) |
| Focused backend URL/config/artifact regressions | 95 passed; one documented upstream Starlette deprecation warning |
| ML formatting and Ruff | 22 files formatted; clean |
| ML strict mypy | 11 source files; clean |
| ML Bandit | 0 findings |
| Installed dependency consistency | `pip check` clean |
| Backend and ML vulnerability audit | No known vulnerabilities; existing no-hash warnings retained |
| Repository audit | Passed all checks; 349 tracked files after the report commit; zero secret-history matches, sensitive env files, executable model artifacts/loaders, or missing ignore probes |
| Governance document assertions | 16/16 present |
| Runtime/dependency diff from starting HEAD | 0 files |
| Tracked/physical external research data | 0 / 0 files |
| Ignore probes | All six external/raw/processed/run/generated/private locations ignored |
| Git whitespace/status before report | Clean |
| Service shutdown | FastAPI, Flutter, PostgreSQL, Mailpit, ChromeDriver/test ports stopped; six checked local ports had zero listeners |

The repository-wide Ruff run formatted-check 151 files but reported three
pre-existing import-order findings in `scripts/benchmark_release.py`,
`scripts/verify_backup_restore.py`, and `scripts/verify_release_versions.py`.
Sprint 3A changed none of those files; the scoped ML formatting/lint gate is
clean. The findings are disclosed and not modified in this documentation-only
sprint.

## Commands executed

```text
git rev-parse HEAD
git status --short
git branch --show-current
rg --files docs ml
git log --oneline -15

python -m pytest -c ml/pyproject.toml ml/tests
python -m pytest backend/tests/test_url_features.py backend/tests/test_url_prediction.py backend/tests/test_model_inference.py backend/tests/test_model_factory.py backend/tests/test_modeling_json.py backend/tests/test_config.py backend/tests/test_artifact_registry.py --no-cov
python -m ruff format --check backend/src backend/tests ml/src ml/tests scripts
python -m ruff check backend/src backend/tests ml/src ml/tests scripts
python -m ruff format --check ml/src ml/tests
python -m ruff check ml/src ml/tests
python -m mypy --config-file ml/pyproject.toml
python -m bandit -c backend/pyproject.toml -r ml/src
python -m pip check
python -m pip_audit -r backend/requirements.lock --no-deps --disable-pip
python -m pip_audit -r ml/requirements.lock --no-deps --disable-pip
python scripts/audit_repository.py

git diff --check
git diff --name-only 2f3c067436f78e93b4a37ac1c2ddcba5606d37e7..HEAD
git ls-files -- ml/data/raw ml/data/external ml/data/processed ml/runs ml/artifacts/generated ml/artifacts/private
git check-ignore -v <six safe probe paths>
powershell -ExecutionPolicy Bypass -File scripts/local_services.ps1 status
powershell -ExecutionPolicy Bypass -File scripts/local_services.ps1 stop
```

The initial vulnerability-audit attempt was blocked by sandbox network/cache
permissions. It made no project change. The approved rerun used a repository-
temporary cache, completed successfully, and the cache was removed.

## Placeholders, unfinished work, and manual verification

- `message-text-privacy-1.0.0-draft` is a design, not implemented code.
- All source statuses are pre-download governance states; publisher records
  have not been independently verified at row level.
- No empirical label adapter, streaming loader, near-duplicate clusterer,
  message vectorizer, random-forest runtime, temporal split, or global final-
  test registry exists.
- No numerical artifact gate or empirical artifact exists.
- Deterministic development predictors remain placeholders for empirical
  classification; production remains blocked.

Manual verification is documentation-only:

1. Open `V2_DATASET_GOVERNANCE.md` and verify every intended source has an
   explicit state and pre-download questions.
2. Verify PhiUSIIL is conditional, OpenPhish/PhishTank are held, Tranco/UCI SMS
   are auxiliary, and no message corpus is primary-approved.
3. Open `V2_EXPERIMENT_PLAN.md` and verify the four splits, final-test approval,
   source shortcuts, provisional targets, and four claim categories.
4. Open `V2_MESSAGE_PREPROCESSING.md` and verify literal private values become
   category placeholders without removing meaningful presence.
5. Confirm no files exist under ignored external research locations and no
   analyzer result changes in the application.

## Stop condition

All project services and review/test processes are stopped. Work stops after
the final documentation commit. No dataset download or Sprint 3B activity is
authorized.

# V2 Dataset Governance and Source Approval

## Status and authority

This document froze the Sprint 3A governance design as of 2026-08-07. The
project owner subsequently approved UCI PhiUSIIL for local, URL-only Sprint
3B research with the controls in this document and
`ml/configs/phiusiil_source_metadata.json`. That approval does not extend to
LegitPhish, message corpora, final-test unsealing, a production artifact, or
product integration.

The source states used here are:

- `CONDITIONALLY_APPROVABLE`: the source is a leading candidate, but every
  named condition must be resolved in a source-specific approval before
  download;
- `AUXILIARY_ONLY`: the source may answer a bounded secondary question but
  cannot establish primary phishing performance;
- `RESEARCH_ONLY_HOLD`: terms or intended use prohibit a distributable or
  production artifact without additional written permission;
- `RIGHTS_CLARIFICATION_HOLD`: public access is documented, but derivative
  model or redistribution rights are not sufficiently clear;
- `METADATA_OR_PRIVACY_HOLD`: public files exist, but provenance, labels,
  component rights, dates, or personal-data handling are incomplete;
- `REJECTED_FOR_V2_PRIMARY`: the source is not suitable for the primary V2
  experiment under the current scope.

Publicly downloadable and legally/ethically approved for this project are
different facts. No table entry below is legal advice, and no conditional or
held entry authorizes a download.

## Exact recommendations

### URL

The exact leading source is **UCI PhiUSIIL**, status
`APPROVED_SPRINT_3B_URL_LOCAL_RESEARCH_ONLY` as of 2026-08-07. The experiment
reads only its raw URL, source label, and safe source-record identifier, then
re-extracts the unchanged `url-lexical-1.0.0` vector. Supplied webpage,
source-code, similarity, probability, or derived feature columns are excluded.

**LegitPhish** is a secondary conditional candidate for source-shift analysis,
not a substitute approval. Its clearer published collection narrative is
useful, but its source-derived labels and underlying feed rights still require
review.

### Messages

No message source is approved as the primary empirical corpus. The exact
leading conditional candidate is **SMS PHISHING DATASET FOR MACHINE LEARNING
AND PATTERN RECOGNITION** (Mishra and Soni, 2022), because it exposes raw text
and separate ham, spam, and smishing labels under CC BY 4.0. Its provenance,
Internet-image collection, inherited component rights, label method, privacy,
duplicates, and campaign support prevent download approval today.

The UCI SMS Spam Collection remains `AUXILIARY_ONLY`. It may test benign versus
ordinary unsolicited-language separation, false positives, and pipeline
mechanics. Its spam rows must never be mapped wholesale to phishing.

## URL source matrix

| Source | Publisher / record | Declared content | Rights evidence | Collection/temporal evidence | Decision |
| --- | --- | --- | --- | --- | --- |
| [PhiUSIIL](https://archive.ics.uci.edu/dataset/967/phiusil-phishing-url-dataset) | UCI Machine Learning Repository, donated 2024-03-03; Prasad and Chandra | 235,795 rows: 134,850 `legitimate_reference` and 100,945 `phishing_verified`; 14.7 MB download / 54.2 MB CSV as displayed by UCI | UCI declares CC BY 4.0; attribution frozen in the source metadata record | UCI says most analysed URLs were recent but publishes no reliable row dates or campaign IDs | `APPROVED_SPRINT_3B_URL_LOCAL_RESEARCH_ONLY` |
| [LegitPhish v2](https://data.mendeley.com/datasets/hx4m73v2sf/2) | Mendeley Data DOI `10.17632/hx4m73v2sf.2`; associated 2025 Data in Brief article | 101,219 rows: 63,678 phishing and 37,540 labelled legitimate; raw URL plus 16 engineered fields and label; 8.55 MB CSV | Dataset and article declare CC BY 4.0 | Article describes feed-based phishing and Wikipedia/Stack Overflow legitimate collection; no row-level dates confirmed | Secondary `CONDITIONALLY_APPROVABLE` candidate |
| [PhishTank](https://phishtank.org/developer_info.php) | Cisco Talos-operated API/feed | Positive-only submitted, community-verified phishing URLs with IDs and submission/verification metadata | Current page redirects to Cisco terms; archived terms say API “Data” is free for commercial use but do not clearly settle public derivative-model distribution | Feed is current and may support a later temporal positive evaluation | `RIGHTS_CLARIFICATION_HOLD` |
| [OpenPhish](https://www.openphish.com/academic_use.html) | OpenPhish academic-use program | Real-time positive phishing feed plus 30-day archive; 60-day academic access | Academic terms require accredited affiliation, noncommercial use, attribution, and no sharing; general terms prohibit derivative works/distribution without written permission | Dated feed/archive is available only after program approval | `RESEARCH_ONLY_HOLD` |
| [Tranco](https://tranco-list.eu/) | Tranco research ranking | Daily/historical ranked domains, not full labelled URLs | Underlying providers use differing terms; no uniform primary-model right is established here | Dated list identifiers support reproducibility | `AUXILIARY_ONLY` for concentration/popularity/held-domain analysis |
| [UCI Phishing Websites](https://archive.ics.uci.edu/dataset/327/phishing) | UCI, donated 2015; Mohammad et al. | 11,055 rows with 30 precomputed integer features | UCI declares CC BY 4.0 | Historical source descriptions; no raw URL compatible with the current feature contract | `REJECTED_FOR_V2_PRIMARY` |
| [Suspicious Phishing URL Detection](https://data.mendeley.com/datasets/6tm2d6sz7p/1) | Mendeley DOI `10.17632/6tm2d6sz7p.1`; associated Frontiers data article | 247,950 rows and 41 supplied features plus label; raw URL availability is not yet confirmed from the repository record | Mendeley declares CC BY 4.0 | Article reports collection from 2022-03-01 through 2023-05-31, but component-source and grouping details need review | `METADATA_OR_PRIVACY_HOLD` |

### PhiUSIIL pre-download questions

A source-specific approval request must answer all of the following from the
paper, supporting material, authors, or publisher metadata:

1. How were the `legitimate` records located, sampled, and labelled?
2. How were the phishing records located, verified, and labelled?
3. Which upstream sources contributed to each class, and do their rights cover
   this use?
4. Can source membership, formatting, scheme presence, row order, filename,
   or supplied derived values reveal the label?
5. What are the exact and normalized duplicate counts, registered-domain
   concentration, mixed-label domain count, and template/campaign structure?
6. Do raw paths, queries, fragments, embedded credentials, email addresses,
   phone numbers, tokens, or tracking identifiers create personal-data risk?
7. Does the paper provide collection windows or grouping metadata that is not
   exposed by UCI?

Until those questions are answered, the published counts and labels are
publisher declarations, not independently verified project findings.
`legitimate_reference` is the only permitted negative-class term. It does not
mean `verified_safe`, universally safe, currently safe, or owner-approved.

### Sprint 3B-URL inspected outcome

The owner approved bounded local acquisition for this URL-only experiment.
Archive/CSV digests, privacy counts, duplicate/domain/template findings, class
support, and split evidence are recorded in `SPRINT_3B_URL_PREFINAL_REPORT.md`.
Inspection confirmed a material collection shortcut: HTTPS formatting is
universal in retained `legitimate_reference` rows but not phishing-labelled
rows, with additional TLD/domain shifts. That finding blocks artifact approval
and leaves upstream label provenance and cross-source generalization as
limitations; local download approval did not resolve them into performance
claims.

## Message source matrix

| Source | Declared content | Rights evidence | Main scientific/privacy concern | Decision |
| --- | --- | --- | --- | --- |
| [Mishra/Soni SMS Phishing Dataset](https://data.mendeley.com/datasets/f45bkkt8pr/1), DOI `10.17632/f45bkkt8pr.1` | 5,971 raw SMS: 4,844 ham, 489 spam, 638 smishing; published 2022 | Mendeley declares CC BY 4.0 | Text was transcribed from Internet images and incorporates/thanks earlier sources; source-based labelling, component rights, dates, PII, duplicates, and campaigns need resolution | Leading `CONDITIONALLY_APPROVABLE` candidate; no download yet |
| [UCI SMS Spam Collection](https://archive.ics.uci.edu/dataset/228/sms%2Bspam%2Bcollection), DOI `10.24432/C5CC84` | 5,574 raw SMS, donated 2012; ham/spam only; messages are not chronologically sorted | UCI declares CC BY 4.0 | Spam is not phishing; old mixed-source corpus includes volunteer/public-forum text and personal-looking values | `AUXILIARY_ONLY` |
| [Zenodo Multiclass NLP Dataset](https://zenodo.org/records/15235123), DOI `10.5281/zenodo.15235123` | 624 English email/SMS-like messages; Phishing, Malware, Scareware, Baiting, Pretexting, NOT-Malicious; published 2025; publisher says anonymized | File-level licence is not exposed in the reviewed record response | Collection/annotation method, class counts, dates, group structure, exact email/SMS type, and file licence are unresolved | `METADATA_OR_PRIVACY_HOLD` |
| [Mendeley balanced LLM spam/smishing corpus](https://data.mendeley.com/datasets/vmg875v4xs/1), DOI `10.17632/vmg875v4xs.1` | 10,191 SMS: exactly 3,397 each ham/spam/smishing; generated using an LLM trained on the Mishra/Soni corpus; published 2025 | Mendeley declares CC BY 4.0 | Synthetic and source-conditioned; cannot establish empirical real-world performance | `AUXILIARY_ONLY` for robustness/mechanics, source-separated |
| [Figshare Curated Dataset – Phishing Email](https://figshare.com/articles/dataset/Curated_Dataset_-_Phishing_Email/24899952), DOI `10.6084/m9.figshare.24899952` | 691.13 MB aggregation of seven historic repositories with subject/body and sometimes sender/receiver/date/URL | Aggregation page declares CC BY 4.0 | Component rights differ; spam and phishing may be conflated; raw historic correspondence, headers, PII, thread and duplicate leakage | `METADATA_OR_PRIVACY_HOLD`; component approval required |
| [Mendeley Spam E-mail and Phishing Detection](https://data.mendeley.com/datasets/shj94nrczy/1), DOI `10.17632/shj94nrczy.1` | Repository description states only “spam e-mail and phishing”; published 2025 | Mendeley declares CC BY 4.0 | File inventory, size, counts, label definitions, provenance, dates, and privacy information are absent from the reviewed record | `METADATA_OR_PRIVACY_HOLD` |
| [CMU Enron Email Dataset](https://www.cs.cmu.edu/~enron/) | About 0.5 million messages from about 150 users; public FERC-derived corpus | No reusable dataset licence identified on the official page | Not phishing-specific; substantial privacy, thread, identity, and memorization risks despite redactions | `REJECTED_FOR_V2_PRIMARY` |
| [BangalaBarta](https://data.mendeley.com/datasets/jfkfbw3gzh/3) | 2,772 Bangla SMS labelled smishing, promotional, or normal | CC BY-NC-SA 4.0 | Noncommercial restriction and Bangla language are incompatible with the first English V2 experiment | `RESEARCH_ONLY_HOLD`; out of current language scope |

## Label policy

### URL labels

- `phishing_verified`: the approved source affirmatively verified the URL as
  phishing under a documented process.
- `legitimate_reference`: the approved source affirmatively collected the URL
  as legitimate under a documented process. This is not a destination-safety
  claim.
- `ambiguous_or_unverified`: label provenance is incomplete, contradictory, or
  merely based on absence from a blocklist. Exclude from primary supervision.

Source values map through a versioned, source-specific label adapter. No
adapter may infer `legitimate_reference` from “not found,” current liveness,
HTTP behavior, rank-list membership, or file position.

### Message labels

- `phishing_or_social_engineering`: an explicit attempt to manipulate the
  recipient into disclosing information, transferring value, granting access,
  installing something, or taking another harmful action.
- `benign_message`: affirmatively non-phishing communication under a documented
  collection and consent/provenance process.
- `unsolicited_spam`: unwanted marketing or junk whose phishing status was not
  independently established. It is a separate label, not a positive synonym.
- `ambiguous`: conflicting, unclear, or unsupported label; excluded from the
  primary supervised task.

`Malware` maps to a positive label only when the message itself is a documented
social-engineering delivery attempt. Secondary concepts such as urgency,
impersonation, credential requests, payment requests, or rewards are ground
truth only when supplied by an approved annotation protocol. The current
deterministic analyzer may be evaluated against such annotations but cannot
create them retrospectively.

## Inclusion, exclusion, and quarantine

A record is eligible only when its source, exact version, rights, provenance,
intended use, digest, label adapter, privacy transformation, and grouping plan
are approved. It must parse within declared bounds and contain no prohibited
secret or private material.

Exclude or quarantine:

- credentials, session/access tokens, verification codes as literal values,
  private or stolen correspondence, malware binaries, phishing kits, or live
  page content;
- records with unclear rights, unsupported provenance, conflicting labels,
  malformed bounds, or missing identity/group fields;
- URLs labelled benign only because they were absent from a threat feed;
- synthetic records from the primary empirical final test;
- ordinary spam from the primary phishing-positive class unless independently
  adjudicated;
- unsupported languages from the first English message experiment;
- security-awareness or quoted-phishing examples from primary benign
  evaluation unless explicitly tagged as a robustness subgroup.

Mixed-label duplicate/domain/template components are quarantined. They are not
resolved by majority vote.

## Approval checkpoint

Every source requires a separate written approval after a source review records:

1. canonical publisher, record URL/DOI, version, authors, and retrieval plan;
2. exact licence text, attribution, redistribution, derivative-model,
   commercial/production, and expiry obligations;
3. collection dates, methods, upstream sources, labels, annotation/verification,
   row and independent-group counts;
4. expected compressed/uncompressed size, format, fields, and active-content
   risks;
5. personal/sensitive data assessment and exact transformation plan;
6. duplicate, domain, campaign, template, source, and temporal leakage risks;
7. localhost-only storage, access, retention, deletion, and incident handling;
8. official transport source, publisher checksum if offered, locally computed
   SHA-256, immutable raw copy, and manifest-signing/review procedure;
9. the experiment questions the source may and may not answer.

Approval must name the exact record version. Approval for metadata review does
not approve its files. Approval for local research does not approve a public
artifact or production use.

## Storage, retention, deletion, and integrity

The future layout, if a source is approved, is already protected by Git ignore
rules:

- `ml/data/external/<source>/<version>/`: immutable downloaded bytes;
- `ml/data/raw/<source>/<version>/`: source-adapter output that still contains
  private raw fields;
- `ml/data/processed/<experiment>/`: minimized vectors, placeholders, labels,
  groups, and split assignments;
- `ml/runs/<experiment>/`: ignored reports and operational state;
- `ml/artifacts/generated/` and `ml/artifacts/private/`: research outputs only.

Directories must not be created or populated before approval. External and raw
data are locally access-controlled, never synced through Git, excluded from
ordinary backups, and removed when the approved experiment/review window ends
or rights expire. Processed data are retained only while needed for an approved
reproducibility review. Deletion includes temporary extraction, caches, and
derived raw-text copies; only aggregate non-identifying documentation and
approved digests remain.

Each approved download will have a canonical source manifest, expected byte
size, publisher checksum when available, locally computed SHA-256, retrieval
date, licence snapshot reference, adapter version, records digest, and reviewer
decision. A mismatch fails closed. Dataset files never become application
startup inputs.

## Claim boundary

Dataset approval establishes only permission to conduct the declared local
research. It does not establish label correctness, model quality, product
detector behavior, public artifact rights, or production readiness. Those are
separate gates in `V2_EXPERIMENT_PLAN.md`.

## Sprint 3B-URL-R independent-source proposal

LegitPhish version 2 (Mendeley Data DOI `10.17632/hx4m73v2sf.2`) is proposed
only for independent source-shift evaluation. It is not approved for download,
pooled training, public redistribution, or artifact approval. Its publisher
record reports 101,219 rows, while displayed class counts sum to 101,218, and
the field-count descriptions are inconsistent. Those discrepancies, upstream
source proportions/dates, rights inheritance, and the class-linked construction
must be resolved before approval. The HTTPS field and distinct phishing versus
legitimate source families create explicit shortcut risk.

No source file or metadata was downloaded. The canonical record, proposed
storage/retention controls, intended role, and unresolved questions are
recorded in `SPRINT_3B_URL_R_REMEDIATION_REPORT.md`.

## Sprint 3B-URL-X0 PhreshPhish state

PhreshPhish v1.0.1 revision
`eabec4b7a66324b79cc8a0ad856d1731dc26fe1a` is approved only for the
completed manifest/aggregate/one-train-shard HTML-free proof. Observed rows are
498,255 train and 168,060 test; pinned labels resolve the card's inconsistent
test phish count to 76,800. `sha256` stays opaque, `target` stays out of
prediction, and temporal analysis stays unapproved. Rights remain private anti-
phishing research only. Full acquisition is not approved; see
`SPRINT_3B_URL_X0_REPORT.md`.

## PhreshPhish X1 consumption status

The project owner explicitly approved one-time access to the pinned official
TEST projection. X1 observed 168,060 rows, accepted 152,019 after the frozen
privacy/transform exclusions, scored four precommitted candidates once, and
retained only safe aggregates. The source is now
`CONSUMED_FOR_MODEL_DEVELOPMENT_DECISIONS`. It must not be reused as untouched
confirmation for a changed model, feature schema, threshold, calibration,
training population, or selection rule. Rights remain limited to private
anti-phishing research. Raw URL retention, HTML acquisition, destination
contact, public redistribution, and production use remain unapproved.

## X2A private cross-source development pool

The approved PhreshPhish TRAIN projection observed 498,255 rows and accepted
492,445 after 5,541 privacy quarantines and 269 transformation exclusions. The
mechanically selected PhiUSIIL NON-FINAL input accepted 191,818 rows. Raw URLs
were processed only in bounded lifetimes and are absent from the ignored
derived store, reports, logs, caches, fixtures, and Git.

Exact/normalized identity, bounded redacted templates, bounded near duplicates,
and cautious label-homogeneous domain groups form the hard split boundary.
Mixed-label hard components are quarantined rather than relabeled. The final
537,859 usable rows occupy source-aware 70/15/15 training, validation, and
calibration partitions with both sources/classes in each and zero prohibited
crossings. No final test was created.

The private derived store is approved only for the X2B research window and is
not publicly redistributable. Public/production rights remain unresolved.
Source identity and anonymous targets are diagnostics only, not phishing-
classifier features or evidence of campaign/attacker identity.

## Sprint 3 closure source and test states

These closure states are authoritative and do not authorize new access:

| Source or partition | State |
|---|---|
| PhiUSIIL original final | `SEALED` |
| PhiUSIIL HTTPS-control final | `SEALED` |
| PhreshPhish TEST | `CONSUMED_FOR_MODEL_DEVELOPMENT_DECISIONS` |
| X2B validation | `CONSUMED_FOR_MODEL_AND_ROLE_B_DEVELOPMENT_EVALUATION` |
| LegitPhish v2 | `GOVERNANCE_REJECTED_FOR_EXTERNAL_CONFIRMATION` |
| DeepURLBench | `GOVERNANCE_HOLD_FOR_EXTERNAL_CONFIRMATION` |

The consumed partitions cannot independently confirm a changed model, policy,
threshold, calibration, preprocessing design, or training population. Neither
held/rejected source may be downloaded or scored without a new governance
decision. See [Sprint 3 closure](SPRINT_3_CLOSURE.md).

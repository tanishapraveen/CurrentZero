# Synthetic Dataset Card

## Identity and governance

- Dataset version: `local-synthetic-pipeline-fixture-1.0.0`
- Manifest schema: `dataset-manifest-1.0.0`
- Records digest: `2ef33bfbe0f328132b41bdff923b9c669a9b24db7ab77ffaeb5fb41d499bf99b`
- Records: 40 locally authored URLs
- Downloaded data: 0 bytes

The individual project author owns and publishes this test fixture. It contains
no third-party dataset content. Its permitted uses are pipeline correctness,
synthetic metric calculation verification, artifact testing, and production
gate testing. It is not approved training data for a product model.

> Synthetic pipeline verification metrics; not empirical product performance;
> not suitable for model selection claims; not suitable for production
> approval.

## Construction and labels

Twenty examples are constructed neutral patterns and twenty are constructed
phishing-like lexical patterns. Neutral means only that an example was authored
without the selected suspicious fixture patterns; it is not a destination
safety claim. Phishing-like means selected lexical indicators were deliberately
included; it is not an observed attack or verified phishing label.

Every destination uses a reserved `.test` name, an approved documentation name,
or a documentation-only IP address range. No network request is made during
ingestion or any later pipeline phase. The fixture contains no private message,
QR image, credential, verification code, person, tracking identifier, or active
destination.

## Record identity and leakage controls

Each JSON Lines record has a nonprivate record ID plus explicit related-group,
mutation-family, duplicate, and registered-domain identities. Normalized URL
digests are recomputed during ingestion. The splitter constructs connected
relationship components, then assigns each whole component to exactly one of
train, validation, calibration, or test.

The loader rejects duplicate record IDs, exact duplicates, normalized
duplicates, digest mismatch, unsupported schema/label values, unknown fields,
unsafe destinations, manifest count mismatch, and manifest digest mismatch.
The split validator rejects any group, mutation sibling, duplicate identity, or
repeated registered domain crossing a split boundary. Tests cover altered
formatting, accidental overlap, conflicting labels, and tampered manifests.

## Deterministic split

Split version `group-stratified-split-1.0.0` uses seed `20260729` with ratios
0.40/0.20/0.20/0.20. For this fixture the result is:

| Split | Constructed neutral | Constructed phishing-like | Total | Permitted purpose |
| --- | ---: | ---: | ---: | --- |
| Train | 8 | 8 | 16 | Fit candidates and preprocessing |
| Validation | 4 | 4 | 8 | Compare frozen candidates only |
| Calibration | 4 | 4 | 8 | Fit the selected sigmoid only |
| Final test | 4 | 4 | 8 | One declared calculation-verification run |

The canonical split digest is
`4772d249fbad774b2fa61dd85b57e7e6d616823631011109f26588496bfba3b7`.
Final-test labels are not available to training, feature selection,
hyperparameter selection, calibrator selection, threshold selection, retries,
or acceptance decisions.

## Privacy, retention, and bias

The small inert fixture is committed because it is authored test material with
no personal data. Raw, external, processed, run, and generated-artifact
directories are ignored. Any future external dataset requires separate source,
license, consent/privacy, retention, deletion, access-control, and redistribution
approval before use.

The fixture intentionally exaggerates a narrow subset of lexical features. It
does not represent real domains, users, campaigns, prevalence, language,
geography, accessibility needs, or label noise. Its separability makes its
metrics unsuitable for empirical inference or model-family selection.

## V2 Sprint 3A empirical-card boundary

No empirical dataset card exists yet because no external source is approved or
downloaded. `V2_DATASET_GOVERNANCE.md` is the pre-download candidate matrix and
approval protocol. It does not convert publisher metadata into verified
project findings.

The leading URL candidate is UCI PhiUSIIL with status
`CONDITIONALLY_APPROVABLE`; the leading message candidate is the 2022
Mishra/Soni SMS corpus with the same conditional status. Neither may be
acquired before its provenance, component rights, privacy, label, duplicate,
domain/campaign/template, retention, and integrity questions receive a
source-specific approval.

After an approved source is actually inspected, it receives a separate
versioned empirical dataset card with rows and independent-group counts,
digests, source adapters, exclusions/quarantines, label mapping, leakage audit,
split support, and permitted claims. This synthetic card remains unchanged and
cannot be reused as that empirical card.

## V2 Sprint 3B-URL empirical addendum

UCI PhiUSIIL was approved and acquired from the authoritative UCI endpoint for
local URL-only research. The archive is 15,376,007 bytes with SHA-256
`0a639fd03aea6308c5b1c10c92aa23c2ce1505447a9137271865cd0badc9a59a`;
the 56,854,345-byte CSV SHA-256 is
`a236549cd369cd80bd478ff8e1779cbf44c58d5c3f79f7a51a1adbed7d06d1c6`.

Of 235,795 observed rows, 227,312 passed privacy and transformation gates,
8,472 were privacy-quarantined, and 11 failed transformation. Leakage grouping
quarantined another 1,302 rows in 111 mixed-label components. The remaining
226,010 rows form 173,499 independent groups across train, validation,
calibration, and a sealed final test. Exact counts, label mapping, split support,
duplicate findings, retention, and limitations are in
`SPRINT_3B_URL_PREFINAL_REPORT.md`.

The card remains research-only. Severe scheme/TLD/domain source shortcuts and
the absence of cross-source or temporal evaluation block an empirical artifact
claim. `legitimate_reference` never makes a destination-safety claim.

## V2 Sprint 3B-URL-R control addendum

The rawless HTTPS control retained 178,249 of 227,312 privacy-screened rows:
134,844 legitimate and 43,405 phishing. Its independent grouped split contains
140,967 groups. All 49,063 non-HTTPS exclusions were phishing, demonstrating a
label/source-format association. The 507 mixed-label conflict rows remain
quarantined. No URL value, independent-source file, or final metric entered
Git.

## V2 Sprint 3B-URL-X2A cross-source development addendum

The private X2A pool combines 191,818 accepted PhiUSIIL NON-FINAL rows with
492,445 accepted official PhreshPhish TRAIN rows. Conservative mixed-label
component quarantine removes 146,404 rows, leaving 537,859 rows in 342,052
source-aware partition units. Training/validation/calibration counts are
376,501 / 80,679 / 80,679; both sources/classes occur in each.

The store contains privacy-normalized text, unchanged engineered vectors,
one-way grouping digests, safe label/date/TLD metadata, and partition fields;
it has no raw URL, HTML, query value, fragment content, userinfo value, or
persisted vocabulary. PhreshPhish rights remain private-research-only pending
resolution, and publisher `benign` labels are not current safety claims.

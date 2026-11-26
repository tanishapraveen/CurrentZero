# Sprint 3B-URL-X2A Frozen Pre-access Protocol

Status: completed without changing the frozen scientific scope; see
`SPRINT_3B_URL_X2A_REPORT.md`
Classification: private anti-phishing research and model development only
Model training: forbidden during X2A

## Source boundary

X2A may acquire only the official PhreshPhish TRAIN split at revision
`eabec4b7a66324b79cc8a0ad856d1731dc26fe1a`. The committed manifest and X0
inventory fix 56 TRAIN shards, 498,255 rows, 276,729 benign labels, and 221,526
phish labels. The projection is exactly `sha256`, `url`, `label`, `date`, and
`target`. HTML, language columns, benchmarks, and every TEST row are excluded.

PhreshPhish TEST is already `CONSUMED_FOR_MODEL_DEVELOPMENT_DECISIONS` and is
not eligible for fitting, calibration, thresholds, feature selection, candidate
selection, or another untouched evaluation. Both PhiUSIIL final tests remain
sealed. The PhiUSIIL contribution to X2A is mechanically selected from the
existing database containing exactly 192,109 NON-FINAL development rows; no
sealed vault is opened.

## Exact adaptive range schedule

Parquet page offsets are encoded in each shard footer, so literal page offsets
cannot be known without reading that footer. The exact schedule is nevertheless
frozen and deterministic:

1. Process committed TRAIN shard paths in ascending order.
2. Request exactly the final eight bytes of the committed shard size.
3. Validate `PAR1`, decode the bounded little-endian footer length, and request
   exactly `size - footer_length - 8` through `size - 1`.
4. Derive compressed page intervals from that footer for only the five approved
   columns.
5. Permit only the merged approved intervals. Require HTTP 206, exact
   `Content-Range`, exact byte count, and an approved X0 transport host.
6. Compare every per-column interval length to the committed X0 shard evidence
   and compare the ordered schedule to projection digest
   `5d01a5f3d61dfec63f2c71aed6b0fe2937feaa1047110534e61f310ed575a1b7`.
7. Fail on any HTML overlap, schema drift, revision drift, cache growth, row or
   label mismatch, or byte-budget mismatch.

The aggregate frozen transfer is 34,037,387 projected bytes plus 112,549 footer
and trailer bytes, for exactly 34,149,936 response-body bytes. A single client
read is capped at 16 MiB and rows are transformed in batches of at most 1,024.

## Privacy-normalized text contract

`url-text-normalized-1.0.0` is a private research preprocessing contract. It is
not `url-lexical-2.0.0`, an API schema, or a product feature schema. The product
parser and `url-lexical-1.0.0` extractor remain unchanged and are invoked by the
shared transformation used for both sources.

The input limit matches the application contract at 2,048 characters, with an
8,192-byte UTF-8 ceiling. User information, IP hosts, emails, phones, UUIDs,
codes, numeric identifiers, tokens, other private identifiers, query values,
embedded URLs, and fragment contents are replaced before character hashing.
Arbitrary query keys are reduced to reviewed authentication, payment, redirect,
tracking, neutral, or unknown categories.

The private ignored derived database may retain privacy-normalized research
representations, engineered vectors, and one-way grouping digests. It has no raw
URL field. It is not approved for public redistribution. Raw URLs exist only in
the bounded row-processing lifetime and are not written to reports, logs,
fixtures, screenshots, caches, or model matrices.

## Representations and hashing

Two domain representations are frozen:

- domain-text-preserving retains privacy-safe hostname text for a maximum
  lexical-signal diagnostic;
- registered-domain-masked removes registered-domain and subdomain lexical
  identity while retaining label-length buckets, label structure, suffix mode,
  IDN state through the unchanged engineered vector, separators, and other
  approved shape.

Each has suffix-text-retained, suffix-category/shape-only, and
suffix-identity-removed ablations. Character hashing uses 3–5 character n-grams,
scikit-learn's stateless `HashingVectorizer`, MurmurHash3 seed 0, unsigned
values, `alternate_sign=false`, float32 sparse output, and L2 normalization. No
vocabulary is fitted or persisted. X2A compares 2^18, 2^19, and 2^20 buckets and
selects the dimension with the lowest worst collision fraction across all six
representations, with the smaller dimension breaking an exact tie. Hashing is
not encryption; privacy comes from the preceding redaction.

## Leakage hierarchy and partitions

Exact and application-normalized identities are always hard-isolated. A
privacy-redacted template is hard-isolated when its group has at most 512 rows.
Near duplicates are hard-isolated at SimHash Hamming distance at most 8 inside
16-bit candidate buckets capped at 128 rows. Mixed-label hard components are
quarantined in full and are never majority-voted.

Registered domain is hard-isolated only when a domain group is label-homogeneous
and contains at most 2,500 usable rows. Mixed-label and oversized domain groups
remain diagnostic so a shared hosting domain does not collapse the corpus into
an unusable component. Target is retained only as a private grouping digest for
subgroup/source-transfer diagnostics. Hard components support split isolation
and bootstrap uncertainty; domain and target groups support concentration and
source-transfer analysis.

The development ratios are 70% training, 15% validation, and 15% calibration,
balanced over source and class as group constraints permit. All three must
contain both sources. No final test is created. Source identity is a future X2B
diagnostic target only and is never a phishing-classifier feature.

## Rights and unchanged product boundary

The source and derived rows are approved only for private anti-phishing research
and model development. The conflict between the dataset's CC BY declaration and
dataset-card research wording remains unresolved. This work does not approve
public source or derived-row redistribution, a publicly distributed production
model, commercial use, or production deployment.

X2A changes no Flutter code, API contract, risk behavior, product predictor,
confidence behavior, saved history, or production configuration. Active URL
inspection remains disabled. Sprint 3C remains blocked.

## Completion outcome

The exact 34,149,936-byte TRAIN projection produced 492,445 accepted
PhreshPhish rows. Combined with 191,818 accepted PhiUSIIL NON-FINAL rows, the
hierarchical graph conservatively quarantined 146,404 mixed-label rows and
created 537,859 usable rows across 70% training, 15% validation, and 15%
calibration partitions. Both sources and classes occur in every partition and
no prohibited hard relationship crosses a split.

The component-aware final privacy audit found zero residual query, fragment,
or userinfo values and no raw-data column or vocabulary artifact. The
predeclared collision rule selected 2^20 buckets for future X2B research. No
model matrix was materialized and no model was trained. The rights, sealed-
test, consumed-test, product, and Sprint 3C boundaries above remain in force.

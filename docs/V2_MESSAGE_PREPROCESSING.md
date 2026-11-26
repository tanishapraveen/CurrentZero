# V2 Message Privacy Preprocessing Contract

## Status

- Proposed contract: `message-text-privacy-1.0.0-draft`
- Scope: future offline empirical message experiments only
- Implemented: no
- Runtime/API effect: none
- Dataset permission: none

This Sprint 3A design defines what must happen before learned text features are
produced. It does not change the current deterministic message analyzer,
`message-indicators-1.1.0`, the application request contract, or user-facing
evidence. An implementation requires Sprint 3B approval and deterministic
tests before the suffix `-draft` may be removed.

## Inputs and outputs

Permitted inputs are the approved source record ID, approved message type
(`email` or `sms`), raw message text, source label, and approved source/group
metadata. User-provided application context is excluded from model research.

The adapter may produce only:

- privacy-transformed `model_text`;
- categorical placeholder counts and presence flags;
- nonprivate source/group identifiers or keyed local digests;
- source-approved label and message type;
- separately derived passive URL vectors and their safe aggregate fields;
- transformation warnings and exclusion/quarantine reason codes.

It must not carry a literal address, phone number, verification code, account
identifier, message ID, tracking value, or URL into learned text features.

## Ordered transformation

The proposed deterministic order is:

1. **Validate bounds and encoding.** Accept valid text no longer than the
   application's existing 20,000-character body bound. Reject NUL bytes,
   malformed encoding, unsupported message type, or source-adapter overflow.
   Dataset archives and rows also retain separately approved byte limits.
2. **Normalize transport form.** Convert CRLF/CR to LF, apply Unicode NFC, and
   remove only disallowed zero-width/control characters while recording their
   presence/count as a possible signal. Do not infer timestamps or labels from
   row order.
3. **Minimize email structure.** When a source provides headers, retain a
   `<SUBJECT>` boundary and the approved subject/body text. Remove literal
   From, To, Cc, Bcc, Reply-To, Message-ID, Received, and routing values.
   Header-presence or mismatch research requires a separate approved schema;
   it cannot memorize sender/recipient identities.
4. **Extract and replace URLs.** Use the application's passive URL
   normalization/extraction behavior, without DNS or destination contact.
   Replace each literal URL or approved explicit web-address form in
   `model_text` with `<URL>`. Record bounded URL count/presence and separately
   compute approved `url-lexical-1.0.0` vectors. Path/query text does not enter
   the text vocabulary.
5. **Replace email addresses.** Replace complete detected address values with
   `<EMAIL>` and preserve only a bounded count/presence field.
6. **Replace phone numbers.** Replace complete detected telephone values with
   `<PHONE>` and preserve only a bounded count/presence field. Ordinary short
   numbers, dates, and amounts must not be treated as telephone numbers without
   satisfying the documented phone pattern.
7. **Replace verification/authentication codes.** In code-related context,
   replace bounded standalone numeric/alphanumeric codes with `<CODE>` and
   preserve only count/presence. The literal value is prohibited in model text,
   logs, diagnostics, and saved examples.
8. **Replace labelled identifiers.** Replace values explicitly introduced as
   an account, customer, case, order, invoice, reference, or tracking ID with
   `<ACCOUNT_ID>` or `<REFERENCE_ID>`. The introducing words remain because
   the requested concept may be scientifically relevant.
9. **Replace other approved sensitive value types.** Exact monetary values may
   become `<AMOUNT>` while currency/request wording remains. Any additional
   placeholder requires a versioned contract change and privacy review.
10. **Canonicalize spacing without erasing style.** Collapse runs of ordinary
    spaces and trim boundaries. Preserve sentence/line boundaries,
    punctuation, casing, repeated characters, spelling, urgency words, and
    negation because they may be relevant. Lowercasing, n-gram range, accents,
    token rules, and vocabulary limits belong to the frozen model config, not
    an undocumented cleanup step.
11. **Validate the output.** Reject any residual pattern matching the sensitive
    deny-list, unsupported placeholder, empty transformed message, oversized
    token stream, or transformation mismatch. Emit only reason codes and
    counts, never the rejected value.

Order matters: URL replacement occurs before email and phone handling so
private query/path material cannot leak through a later pattern. Each
transformation must be idempotent, deterministic, tested against overlapping
patterns, and recorded by version.

## Information deliberately preserved

Privacy removal must not erase the existence of a meaningful signal. The
following categories remain observable without their literal value:

| Original category | Model-text representation | Separate safe value |
| --- | --- | --- |
| URL | `<URL>` | bounded count, passive URL-vector aggregates |
| Email address | `<EMAIL>` | bounded count/presence |
| Telephone number | `<PHONE>` | bounded count/presence |
| Verification/authentication code | `<CODE>` | bounded count/presence |
| Account/customer identifier | `<ACCOUNT_ID>` | bounded count/presence |
| Reference/order/tracking identifier | `<REFERENCE_ID>` | bounded count/presence |
| Monetary amount | `<AMOUNT>` when approved | bounded count/presence |

Words such as “password,” “verify,” “urgent,” “invoice,” “pay,” “code,” and
“account” are not private values and are not automatically removed. Negations
and quoted/security-awareness framing must remain available so the model can
learn that suspicious vocabulary alone does not prove phishing.

## Leakage and shortcut controls

The privacy-transformed text supplies the canonical message representation for
exact and near-duplicate grouping. Hashing alone is insufficient. Grouping
also considers source record ancestry, thread/campaign/template identity,
character n-gram or MinHash similarity, quoted chains, and synthetic generation
families.

Placeholders are applied identically across sources. The experiment must test
whether placeholder distributions, line endings, punctuation, capitalization,
source headers, OCR artifacts, or message formatting predict the source or
label. A source-prediction diagnostic and held-source-out evaluation are
required where support permits.

Synthetic records stay in a separate source family and cannot cross into the
primary empirical final test. Messages related by template, paraphrase, thread,
campaign, or generator family remain in one split.

## Retention and logging

Raw text exists only in the approved local external/raw area and in bounded
adapter memory. It is never committed, logged, copied to ordinary reports,
placed in exception text, sent to an external provider, or retained in model
artifacts. Temporary files, spreadsheet extraction products, and adapter
caches are deleted with the source's retention window.

Processed records retain placeholders, features, labels, nonprivate IDs,
group assignments, and digests. Human error review uses a separately approved
local review view; examples cannot be copied into committed documentation.

## Explanation boundary

The learned text classifier may influence classification only after later
artifact and integration approval. It does not replace deterministic
user-facing evidence for observable concepts such as urgency, impersonation,
personal-information requests, credential requests, verification-code
requests, or payments.

TF-IDF weights, coefficients, split importances, or token contributions are
research diagnostics. They are neither causal explanations nor evidence that
may be shown as “why this was flagged.”

## Approval tests required before implementation use

- Golden tests for every placeholder and overlapping-pattern order.
- Unicode, zero-width, mixed-script, punctuation, negation, quoted-warning,
  and casing tests.
- False-redaction tests for dates, ordinary numbers, benign addresses, and
  amounts.
- Residual sensitive-value deny-list tests with no values printed on failure.
- Cross-source determinism and source-shortcut diagnostics.
- Exact and near-duplicate grouping tests before split assignment.
- Memory, row, archive, token, vocabulary, and output bounds.
- Proof that raw values are absent from logs, processed files, reports, and
  artifacts.


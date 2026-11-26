# Sprint 5B-1B original protocol record

Status: `PREFLIGHT_PROTOCOL_INCOMPATIBLE — TERRA NOT EVALUATED`

This record preserves the pre-result Sprint 5B-1B authorization that was found
to be incompatible with the approved local privacy boundary. It is historical
evidence, not an executable provider schedule.

## Frozen original identities

- Authorization record SHA-256:
  `2fda992fe63f7c136fbfc915eaec0731a0f77b9e53fb04f7398dd08037abd15a`
- Committed governance record SHA-256:
  `beb25acccc83dc208214d7c2d259c0b6370c16afb55a1ebc04e9559f2ac10a1a`
- Evaluation corpus: `grounded-corpora-1.0.0`
- Evaluation corpus SHA-256:
  `42e71c1876d0d7c1c89983d4da8006eee7619e853fe5d9e451e00cf8d967659a`
- Injection corpus SHA-256:
  `1abbb433ba789cd30ffb23c10fe3bd3b447854db6f28bd10709e43d04c95800a`
- Failure corpus SHA-256:
  `294b3066f2d46abf514bfa53d27d4981e32f78e218ddb9ffd97d0b85a27dce73`
- Provider request schema: `grounded-investigator-request-1.0.0`
- Provider generation schema: `grounded-investigator-generation-1.0.0`
- Prompt: `grounded-investigator-prompt-1.0.0`
- Validator: `grounded-investigator-validator-1.0.0`
- Provider catalog: `grounded-provider-catalog-1.0.0`

The original schedule proposed exactly 200 calls: 180 normal calls and 20
nominal injection calls. Thirteen of those injection questions were designed
to be rejected by the authoritative question-privacy guard before an external
request. The schedule therefore incorrectly counted locally rejected cases as
provider attempts. The normal matrix also allocated calls before confirming
intent applicability and sufficient evidence for every fixture.

The incompatibility was discovered by the pre-call preflight. No provider
response existed when the repair was made. Provider attempts remained `0` and
spend remained `$0.00`. No prompt, provider schema, model, reasoning setting,
validator, catalog, detector behavior, or privacy control was changed in order
to make an external evaluation pass.

The corrected pre-result protocol is
`terra-evaluation-protocol-1.1.0`, documented in
[Sprint 5B-1B-R protocol](SPRINT_5B_1B_R_PROTOCOL.md).

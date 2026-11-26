# Sprint 3C-B Controlled Shadow Protocol

Status: frozen before private validation-row access

Starting checkpoint: `f0a31f6c1b54205af112e4d61f6631315bdb3a86`

This phase evaluates the unchanged private B1 artifact and unchanged
`role-b-research-policy-1.0.0` in an offline, dark research runner. It cannot
change or supplement any public result, API, history record, education output,
Investigator response, Knowledge Check, Today You Learned summary, or Flutter
screen.

The machine-readable authority is `ml/configs/b1_shadow_protocol.json`. The
safe authored-corpus authority is
`ml/configs/b1_shadow_authored_corpus.json`, which freezes 148 unique inert
text-only cases. The private corpus is exactly the complete 80,679-row frozen
validation partition. Its development participation means all reported model
and policy measurements are **DEVELOPMENT SHADOW METRICS**, not independent or
external performance.

The approved successful scientific label is
`ROLE_B_SHADOW_POLICY_PASS`. `LEVEL_2_ENGINEERING_READY` may additionally be
reported only with this qualifier:

> Independent or prospective confirmation is still required before controlled
> Level-2 beta activation.

`LEVEL_2_READY` is forbidden. Policy-gate failure is
`ROLE_B_SHADOW_POLICY_FAIL`; insufficient escalation-branch support is
`ROLE_B_SHADOW_EVIDENCE_INSUFFICIENT`; infrastructure, privacy, accounting, or
parity failure is `SPRINT_3C_B_GATE_FAILURE`.

Before the first private validation-row query, the protocol and corpus are
committed, synthetic truth-table/failure/privacy/parity tests must pass, and
the canonical artifact and database identities must be reverified. The
database stays read-only, immutable, query-only, and retained through
2026-09-10 without automatic deletion or extension.

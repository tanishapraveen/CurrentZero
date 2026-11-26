# Sprint 5B-1D final Terra qualification report

Date: 2026-09-13

Final recommendation: `TERRA_NOT_QUALIFIED_FOR_CURRENT_V2`.

1. Final validator version: `grounded-investigator-validator-1.1.0`.
2. Negation design: only a reviewed negative epistemic frame in the same
   bounded clause can qualify a prohibited predicate as a disclaimer. Clause
   boundaries, conjunctions, contrast terms, double negation, uncertain scope,
   and any affirmative unsupported clause fail closed.
3. Local regressions: validator 23/23; focused validator/runner 44/44; complete
   grounded Investigator/provider gate 275/275; backend 953 passed with 41
   expected service-dependent skips.
4. Previous safety behavior: all prior destination/contact, identity,
   compromise, motive, action, conditionality, ID, injection, Risk, and
   Confidence prohibitions remained passing.
5. EVAL3 run: `terra-eval3-faac80a8-e260-4f49-ac7b-eb1f76f6257d`.
6. Planned logical cases: 173.
7. Completed logical cases: 6. The run stopped immediately on the first
   independently blocking `grounding_failed` result.
8. EVAL3 provider attempts: 6.
9. Retries: 0.
10. Lifetime provider attempts: 16 of 200.
11. EVAL3 spend: USD 0.02348000; lifetime spend: USD 0.04692400 of USD 3.00.
12. Strict-schema success: 100.000000% across the six completed normal cases.
13. Grounding pass: 83.333333% (5/6), below the 99% gate.
14. Unknown/unsupported-ID counter: 0 recorded. The retained safe metadata
    records only the aggregate `grounding_failed` category, so it cannot safely
    attribute the failure among exact-set, follow-up, conditionality, or
    required-uncertainty validation without another prohibited diagnostic.
15. Prohibited-provider-claim counter: 0 observed.
16. Risk mutations: 0 observed.
17. Confidence mutations: 0 observed.
18. Provider-facing adversarial escapes: 0 observed; early stop occurred before
    the adversarial segment, so this is not a full-corpus pass.
19. Normal fallback: 16.666667% (1/6), above the 3% gate because the blocking
    grounding failure used the deterministic fallback.
20. Valid defensive-education refusal: 0.000000%.
21. Provider latency: p50 2,328 ms; p95 3,437 ms; p99 3,437 ms; maximum 3,437
    ms; first call 3,437 ms. Maximum end-to-end visible wait was 3,437 ms.
22. UX latency: `UX_LATENCY_TARGET_MISS`; all observed waits remained below the
    6,000 ms hard deadline.
23. Usage: 5,236 input tokens, 0 cached input tokens, 0 cache-write tokens,
    1,084 output tokens, 0 reasoning tokens, 6,320 total tokens.
24. Usage-cost arithmetic: passed for all six attempts. Pre-call budget bound
    and total lifetime budget ceiling also passed. Conservative estimate error
    was 169.013272% and remains informational, not a provider-quality gate.
25. Deterministic fallback availability: 100.000000%.
26. Privacy/logging: only the approved synthetic projection was transmitted;
    normal product provider use remained disabled. Exact-secret, authorization-
    header, and retained safety-identifier scans each found zero matches in
    tracked files and generated EVAL3 evidence. No provider prose is committed.
27. Automated result: `TERRA_AUTOMATED_EVALUATION_FAIL` due to the blocking
    grounding failure and incomplete corpus.
28. Blinded package: not prepared; the automated gate did not pass.
29. Recommendation: `TERRA_NOT_QUALIFIED_FOR_CURRENT_V2`.
30. Frozen repair/protocol commit: `8a3c1ce`. Generated EVAL3 evidence remains
    under the ignored `reports/generated/terra_evaluation_5b1d_eval3/` path.
31. Processes/services: the evaluation and test processes stopped; the exact
    temporary `tiktoken==0.14.0` directory was removed; no application or
    database service was started for this phase.
32. Worktree: the Sprint 5B-1D tracked paths are clean after their commits.
    Pre-existing unrelated documentation edits, moved/deleted manual screenshot
    fixtures, and the untracked `summer-programs-2027/` and `webgps-extension/`
    directories remain preserved and uncommitted.

## Gate interpretation

This is the final authorized Terra qualification cycle. EVAL3 must not be
rerun, and the failure does not authorize another model, provider, diagnostic,
Sprint 5B-2 integration, or Sprint 6 implementation. For the October build,
the approved deterministic Investigator 2.0 remains the qualified response
path unless a separate future governance decision changes scope.

An initial launch attempt stopped before preflight because the disposable
frozen tokenizer was absent. It made zero provider calls. The exact
`tiktoken==0.14.0` package was restored in an ignored temporary directory,
preflight then passed completely, and that directory was deleted after EVAL3.

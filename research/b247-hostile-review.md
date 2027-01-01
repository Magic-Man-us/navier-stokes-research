# B247 hostile review

## Initial verdict

Both independent first reviews returned `NO-GO` while accepting the core
normal-energy identity and finite variational lower bound.

The mathematical review found two written-proof defects:

1. the displayed full Feshbach operator omitted B233's skew low--low term
   `-P A_q P`; and
2. the targeted-gain proof wrote the dimensionally invalid product `c* g c`
   where `g` is a row.

It also required the hard-coded sampled ladder to carry an explicit provenance
boundary because the 56 GB trial basis was not persisted.

The implementation review independently found the same gain defect and
unsealed-scout issue. It also found one generic-versus-user CPU label, an
omitted system CPU value, a missing formatter gate, malformed formatting, an
unused `_unvalidated_payload()` construction bypass, and stale focused-test
counts after the gain test was added.

## Repairs

The stable proof restores

```text
F = beta D_P - P A_q P + f* (beta I-T)^-1 f
```

and explicitly uses skew-adjointness of `P A_q P` before taking the Hermitian
part. The rank-one derivation now reads

```text
g c = p_perp* f c = p_perp* r = ||r||^2,
c* (g* s^-1 g) c = |g c|^2/s = ||r||^4/s.
```

An exact Fraction-based test reconstructs the entire block-Schur gain. The
sampled result is consistently labeled unsealed, nondirected local
reconnaissance with `numerical_replay_artifact_sealed=false` and
`candidate_used_as_proof=false`. User and system CPU times are separate. The
construction bypass was removed, formatting was applied and checked, the run
README includes the formatter command, and the focused count is eleven.

Every proof edit was followed by a complete proof/source/payload/report hash
cascade and byte-identical report replay.

## Final verdict

Both independent final rereviews returned `GO` with no actionable issue. They
verified:

- the exact normal operator, inverse identity, residual sign, and domains;
- the restored B233 low--low block and invertibility implication;
- Loewner monotonicity only after joint eight-column reoptimization;
- the exact residual gap and rank-one block-Schur gain;
- the rational ordinary-Galerkin false-positive sentinel;
- strict schemas, dependency locks, payload identity, and cotamper rejection;
- the unsealed/nonproof sampled boundary and all negative Clay-level claims;
- current hashes and byte-identical report replay;
- 11 focused tests, Ruff lint/formatting, and strict mypy.

The final stable B233--B247 suite passes 138 tests in 219.17 seconds with
19,545,404 KiB peak RSS and zero process swap. The deterministic scanners have
zero B247 findings and zero parse errors.

Final proof/source/payload/report identities are
`323cf888eff7a0b09fcaf1b72c32077dad6eb58ea0c606844beeb5b3e4155bf5`,
`4221cb0cd4f93159cdc49682e481e92fe75d7721a0a2d12b4e58acdbb679fe17`,
`b922033253fe2fdd4ce62dc3582b40f2e9d465d19633430452ce9ac293e05f61`,
and `94ae2c9b22ec3597607424199e059af99c829faef20479915ded5700807bf529`.

The `GO` applies to the exact B247 theorem artifact and its stated scope. It is
not approval of the unsealed sampled value as a directed analytic certificate.

# B247 Python findings

## Implementation boundary

The production artifact is
`src/ns_persistence/certification/b247_normal_energy_variational.py`. It uses
strict frozen Pydantic v2 models with forbidden extras, validated defaults, and
instance revalidation. Its exact rational sentinel reconstructs every matrix,
resolvent, response, residual, Schur complement, gain, and false-positive sign
with `fractions.Fraction`.

The artifact seals the B233 source, B246 source/report/payload/commit, and B247
proof bytes. The payload and report have independent fixed digests. Runtime
validation rereads every dependency and parses the complete B246 report.

The binary64 157-column observation is deliberately not a numerical
certificate. The schema states that the producer/basis is unsealed, the
analytic exterior reentry is not enclosed, the matrices are not directed, and
the observation is unused as proof.

## Executable sentinels

The exact two-dimensional sentinel uses

```text
beta=1,
T=[[0,-2],[2,0]],
f=[1,1].
```

It reconstructs `H=5I`; naive nested corrections `1,2/5`; variational nested
corrections `1/5,2/5`; correct residual `[0,1]`; wrong-sign residual
`[8/5,1]`; exact residual and block-Schur gain `1/5`; false naive lower value
`+1/2`; and exact lower value `-1/10`.

Hostile tests cover report replay, dependency identities, the restored
low--low skew block, residual orthogonality, block-Schur enrichment, the false
Galerkin sign, sampled truth boundaries, counterexample-plus-digest
cotampering, coherent scout cotampering, dependency/theorem drift, missing
fields, and forbidden extra claims.

## Final verification

- 11 focused tests pass in 0.18 seconds.
- The stable B233--B247 transitive suite passes 138 tests in 219.17 seconds
  (`3:39.49` wall time), with 19,545,404 KiB maximum RSS and zero process swap.
- Repository Ruff passes.
- Focused Ruff formatting passes.
- Strict mypy passes over 357 source and test files.
- The deterministic Python scanner parses 399 files and 9,608 functions with
  zero parse errors, 844 historical findings, and zero B247 finding.
- The Pydantic scanner parses 399 files, 2,041 models, 17,367 fields, and 2,758
  boundary calls with zero parse errors, 206 historical review findings, and
  zero B247 finding.
- A fresh report rebuild is byte-identical to the persisted report.
- `git diff --check` passes.
- Two independent final hostile rereviews return `GO` with no actionable issue.

## Artifact identities

```text
proof SHA-256
323cf888eff7a0b09fcaf1b72c32077dad6eb58ea0c606844beeb5b3e4155bf5

source SHA-256
4221cb0cd4f93159cdc49682e481e92fe75d7721a0a2d12b4e58acdbb679fe17

test SHA-256
d00c836102bc7f27c050354d48e8be9729ee98264f1fa4b4b1cc2dceb6c33b78

payload SHA-256
b922033253fe2fdd4ce62dc3582b40f2e9d465d19633430452ce9ac293e05f61

report SHA-256
94ae2c9b22ec3597607424199e059af99c829faef20479915ded5700807bf529
```

## Scope

B247 proves an abstract exact variational theorem and exact rational no-go for
ordinary projected-resolvent monotonicity. It records an unsealed local
sampled-model observation. It does not prove exact current-profile positivity,
decide an adjoint kernel, construct a nonlinear solution, control a trajectory,
prove Navier--Stokes regularity, or solve the Clay problem.

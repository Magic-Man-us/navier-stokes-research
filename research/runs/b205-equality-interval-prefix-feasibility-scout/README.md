# B205 prefix-feasibility evidence

## Result

The exact contract retains every full-PDE coefficient equation with exponential rate
`sigma<=Sigma`. Higher Fourier modes cannot enter those convolution or shell terms; the only
unresolved tail datum is the positive total-mass slack in `A0`.

The frozen bounded search did not find a feasible candidate at either cutoff:

| `Sigma` | variables | rate groups | best RMS | maximum coefficient residual | gate |
|---:|---:|---:|---:|---:|---|
| 5 | 65 | 180 | `4.1924544334709106e-7` | `6.321805248867444e-6` | fail |
| 6 | 113 | 267 | `5.121699805848787e-6` | `8.984777141628047e-5` | fail |

Both direct recomputations agreed exactly with the grouped residuals. Both optimizers reached the
declared lower viscosity boundary. This is a bounded numerical failure, not an infeasibility proof.

## Reproduce

From the package root:

```sh
.venv/bin/python -B -m \
  ns_persistence.experiments.equality_interval_prefix_feasibility_scout \
  build /tmp/b205-pilot.json
cmp /tmp/b205-pilot.json \
  research/runs/b205-equality-interval-prefix-feasibility-scout/b205-pilot.json
.venv/bin/pytest -q tests/test_b205_equality_interval_prefix_feasibility_scout.py
```

The default build took approximately 264 seconds and 77 MB maximum resident memory in the audit
environment. Scheduling is deterministic: results are collected in cutoff/restart order even when
the thread pool completes work out of order.

The validator reconstructs every stored candidate and enforces the exact restart-index schedule,
iteration accounting, and coefficient/tail/viscosity/helicity parameter boxes. The CLI hashes the
ten-file eager local-package import closure and the three sealed B204 evidence files before build
or verification. The pilot additionally stores the SHA-256 of the target generator source, derived
at build time rather than embedded in that source; verification compares the stored digest with the
executing module. Focused tests repeat verification in a fresh copied root and require closure-file
mutation, target-source mutation, and deletion to fail.

## Evidence boundary

- Exact: rate-grouped prefix closure, Parseval-factor cancellation, all present/zero-right-side
  output equations, Hermitian/divergence-free parameterization, shellwise helicity equations, and
  the low-output symmetrized-pair identity.
- Numerical: finite-dimensional least-squares outcomes for the declared cutoffs, gauge, mass
  targets, coefficient box, tail/viscosity box, seed, restarts, and iteration budget.
- Not established: a realizable infinite tail, prefix infeasibility, an equality interval, an NSE
  trajectory, continuation, global regularity, blowup, the Clay problem, or literature novelty.

The source is pinned to sealed B204 commit
`83c4e7a0b423ab445891d883aa1838922ff71e64` and validates the B204 source, proof, and certificate
digests stored in every B205 pilot.

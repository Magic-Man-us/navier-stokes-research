# B244 Python findings

## Canonical identities

~~~text
B244 source
ffb11bbd8d5abed655be7d3323e8238252c57b08e6f82ee120e192933392cc07

B244 payload
2e5de1341b3b3ad55eb1cb43c958f470bed92de91ef54e936aaefc18df5663dd

B244 report
95f179e2e5cdd48e852c1d67dd38dc2504c283df12615dbed67c7e89d2f0f4e1
~~~

## Sealed-support evidence

| quantity | primal | dual |
|---|---:|---:|
| interior Frobenius residual | 1.4834097984e-15 | 1.4853944250e-15 |
| sampled residual operator norm | 5.3674667550e-3 | 5.3911419343e-3 |
| exterior operator norm | 5.3674667550e-3 | 5.3911419343e-3 |
| horizontal exterior norm | 2.6958579735e-3 | 2.6985503233e-3 |
| vertical exterior norm | 4.8483099624e-3 | 4.8396695087e-3 |
| weighted horizontal norm | 8.4034810892e-5 | 8.3883900502e-5 |
| weighted vertical norm | 2.0206904460e-5 | 2.0196300480e-5 |
| weighted sampled residual norm | 8.6152828166e-5 | 8.6041772635e-5 |

The finite-to-primal-dual correction has operator norm only
`7.1137899785e-17`; the corrected smallest singular value is
`1.890250530004722e-8`. The sampled-model global product proxy is
`1929.1183402357296`, a ratio of `1.0205622533172418e11`. Diffusion weighting
lowers the sampled proxy to `0.7412742052956819`, still a ratio of
`39,215,659.169466294`.

These products are not bounds in either direction for the analytic theorem
remainder or residual products. The profile, action, SVDs, and finite margin
are binary64 and nondirected. They only show that this sampled model remains
many orders from its own finite margin.

The transport skew-adjoint relative defect is `4.9928415908e-16`. Numerical
sign drift is not the cause of the failed gate.

## Directional development scout

During development, an ephemeral parameterization at `(Ny,Nz)=(21,224)` gave
a weighted proxy near `0.40548` and a margin near `2.7451e-8`. One hostile
reviewer independently reproduced those values, but the parameterized runner
and artifact are not retained. This is an unsealed development note, not
canonical evidence or a convergence claim. B245 must make any horizontal
continuation reproducible before using it as evidence.

## Development findings

The product-residual theorem is valid only with a genuine `B^*` dual solve,
the conjugate-linear-first inner product order, and full infinite residuals.
A square-only prototype appears spectacularly accurate because the retained
linear systems solve to roundoff; it omits precisely the exterior terms that
control the theorem.

The first proposed global product estimate remained extremely crude. The
diffusion-weighted energy identity removes the fixed `3/2` gap in favor of
each residual frequency's actual `n^2+m^2-5/2` denominator. This is an exact
theorem and improves the current proxy by about 2,602, but does not change the
verdict.

## Verification so far

- Stable-v3 canonical builder: 54.61 seconds wall, 19,407,024 KiB peak RSS.
- Eight focused B244 tests: 35.49 seconds, 19,422,232 KiB peak RSS.
- The full B233--B244 chain passes 106 tests in 265.15 seconds with
  19,543,744 KiB peak RSS and no swap.
- Repository Ruff lint, focused formatting, and strict mypy over 351 files
  pass.
- The Python scanner parses 393 files and 9,499 functions. Its 844 historical
  findings contain zero B244 locations and it has no parse errors.
- The Pydantic scanner parses 393 files, 2,012 models, 17,062 fields, and
  2,698 boundary calls. Its 198 historical findings contain zero B244
  locations and it has no parse errors.
- `git diff --check` passes on tracked changes.
- The first two hostile reviews found and forced repairs to the primal sign
  contract, sampled-norm labels, and source-compatibility truth boundary.
- A later mathematical rereview removed the last invalid analytic lower-proxy
  bridge. The implementation rereview then removed the final sufficient-gate
  wording collisions. Both independent stable-v3 exact-byte reviews return
  final `GO` with no actionable defect.

## Scope

B244 proves a method and falsifies its current finite preflight. It does not
direct analytic residuals, certify a singular margin, decide the adjoint
kernel or external source compatibility, construct a stationary root, control
a trajectory, prove regularity, or solve the Clay problem.

# B257 minimal poloidal flux-factorization run

## Result

B257 constructs an exact real, mean-zero, divergence-free field with the
minimum finite Fourier support needed to produce both vertical source
frequencies from B255. At fixed `lambda=5/2`, set

```text
beta = 10^-8
A    = 3*sqrt(3)/40000

psi = A*(2*cos(x) -(1/3)*cos(x+z) + sin(x+z)
         +(2/9)*sin(x+2z))
w   = (partial_z psi, 0, -partial_x psi).
```

The three positive representatives are `(1,0,m)`, `m=0,1,2`, with
conjugates at their negatives. Thus `w` has six signed modes, `Pi_x w=0`, and
is divergence-free mode by mode.

Its exact horizontal Reynolds flux is

```text
Pi_(x,y)(w1*w3)
  = -49*beta/48 -(3*beta/2)*sin(z) -(3*beta/4)*sin(2z),

-partial_z Pi_(x,y)(w1*w3)
  = (3*beta/2)*(cos(z)+cos(2z))
  = beta*D_0*f.
```

The constant flux disappears after differentiation. The four zero-horizontal
projected nonlinear coefficients are exactly `3*beta/4 e1`, so the field
supplies the B255 source at fixed `lambda=5/2` without a planar mean force.
For state-dependent `lambda(v)`, B256's additional spectral correction is
still unresolved.

## Complete self-interaction

Exact rational convolution and Leray projection leave ten modes:

```text
(0,0,+-1), (0,0,+-2),
(2,0,1), (2,0,2), (2,0,3),
(-2,0,-1), (-2,0,-2), (-2,0,-3).
```

The first four are the desired source. The remaining six are collateral.
There is no `(0,0,0)`, `(2,0,0)`, or `(2,0,4)` output. The proof and report
freeze every raw and projected coefficient, not only the support.

Six signed input modes are globally minimal among finite real Fourier fields
with `Pi_x w=0`: choose the unique `xi>0` representative of each reality pair.
With at most two such representatives, the within-horizontal-group difference
sets contain at most one positive frequency magnitude, while the target needs
both one and two. The candidate uses three positive representatives and their
three conjugates.

## Exact bare-candidate no-go

The source match is not a stationary solution. For the translated base
`f=-cos(z)+cos(2z)`, the unique contribution at `(1,0,4)` gives

```text
DN(f*e1)w_hat(1,0,4)
  = i*A*(-4,0,1)/306
  = i*sqrt(3)*(-4,0,1)/4080000 != 0.
```

Neither `N(w)` nor `beta*(L-lambda)*(f*e1+w)` reaches that mode. Hence the
bare field `f*e1+w` is not stationary for any scalar `lambda`. Additional
fields could cancel it; B257 does not exclude them.

## Replay

From the repository root:

```bash
uv run python -m ns_persistence.certification.b257_minimal_poloidal_flux_factorization
uv run pytest -q tests/test_b257_minimal_poloidal_flux_factorization.py
uv run ruff check src/ns_persistence/certification/b257_minimal_poloidal_flux_factorization.py tests/test_b257_minimal_poloidal_flux_factorization.py
uv run mypy --strict src/ns_persistence/certification/b257_minimal_poloidal_flux_factorization.py tests/test_b257_minimal_poloidal_flux_factorization.py
/usr/bin/time -v uv run pytest -q tests/test_b254_frozen_streamwise_h2_inverse.py tests/test_b255_centered_source_residual_audit.py tests/test_b256_horizontal_mean_source_provenance.py tests/test_b257_minimal_poloidal_flux_factorization.py
```

The focused suite passes 8 tests in 0.18 seconds. The final adjacent
B254--B257 chain passes 38 tests in 34.78 seconds (`35.25` seconds wall under
`/usr/bin/time`), with 251,232 KiB peak RSS and zero swaps. Ruff and strict
mypy pass on the B257 source and test.

## Frozen identities

```text
plan     05cc9af8c042c61f44b36eef51e7d5b449d32f0af43010e3e607ad4392412bb6
proof    5ee5a91f04b3d06fba0ae7dd63698ca2cdd10d90a66b6b934eb5faca2be9e0fa
source   c28217ab4737810e7d4c7c6126e2a68def1e7d735ede942073462c23be0121d7
test     11931925834809dfd81ca008503f490f3b7e8cb0b13a79f33681816a7ff53d27
payload  9351d3aa74e3b7b3bb2d8cbaf8f85da73da2646b0fda0b694718a963207bd00e
report   91ffe2c819e1e541d7b53f81fd9eb85f267dd6904bc79c689d0cbf915762d8d4
```

One hostile review caught that the first draft omitted the fixed-`lambda=5/2`
qualifier. The other required a canonical `xi>0` choice in the global
minimality proof. Both corrections were propagated through the proof, plan,
schema, truth boundary, verdict, and report. Both reviewers returned GO on the
final hashes.

## Scope and next gate

B257 is an exact fixed-spectral-value source construction, a finite-support
minimum theorem, and a bare-candidate no-go. It does not close the collateral
modes, construct the state-dependent spectral correction, solve the planar or
stationary equations, construct a root, control a trajectory, prove
Navier--Stokes regularity, solve the Clay problem, or claim literature
novelty.

B258 should start with the exact `xi=+-1` linearized ledger. The fixed
low-frequency factorizer has an `O(sqrt(beta))` Euler residual while its useful
quadratic source is `O(beta)`. Any proposed compensator must cancel that
leading residual and enumerate every new cross-interaction before an inverse
or Newton calculation.

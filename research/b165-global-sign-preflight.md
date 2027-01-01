# B165 global-sign numerical preflight

## Decision

The first global-sign discriminator is negative but not decisive. At the
periodic cap near `d=1.3945860458743784`, the optimized floating candidate is

```text
Phi_cap = 6.664949155769452e-9.
```

The largest retained large-box Euclidean candidate is

```text
Phi_R3,candidate = 3.608556564884896e-9.
```

The cap candidate is `1.846984808448485` times the Euclidean candidate. This
does **not** establish

```text
Phi_T(d) > C_R3/8.
```

The Euclidean computation supplies candidates from below only. The unknown
sharp value `C_R3/8` may be larger than the finite-cap candidate. Conversely,
the failed search for a larger Euclidean candidate does not prove strict
excess. The promoted outcome is therefore **no global-sign conclusion** and
no proof claim.

## Why this comparison matters

The repository proves the exact asymptotic identity

```text
lim_(d -> infinity) Phi_T(d) = C_R3/8.
```

It also proves that a finite global maximum of the periodic cap quotient
produces a global maximizer of the unrestricted shape quotient. A single
verified finite field with quotient strictly above an upper bound for
`C_R3/8` would therefore close the missing global-attainment sign. B165 asks
for the cheaper numerical discriminator before attempting that proof.

A Euclidean candidate larger than the branch value would be adverse evidence,
because every verified Euclidean field lies below `C_R3/8`. The observed
candidate stayed at only `54.1422969710%` of the cap candidate. This leaves the
strict-excess route numerically plausible, but entirely open.

## Normalization and objective

For a divergence-free velocity, the driver recomputes

```text
e = enstrophy quadratic,
D = dissipation quadratic,
S = cubic vortex stretching,
Phi = S^4/(8 e^3 D^3).
```

Both searches normalize `e=1/2`. The cap search additionally fixes
`D/(2e)=d`, so `D=d` at the normalized point. The Euclidean quotient uses the
same normalization as `C_R3/8`.

The driver imports `SpectralOperators` and `_ray_invariants` from the
repository. It applies the strict componentwise mask
`abs(k_i)<N/3`, projects to divergence-free Hermitian fields, and recomputes
`e,D,S,Phi` directly after every accepted step. This is a static variational
search; there is no trajectory, time step, or ETDRK discretization in B165.

## Deterministic method

Every promoted run uses seed `165` and one-thread BLAS. The periodic cap path
starts from the frozen B3 vector, follows the analytic stretching gradient
tangent to the `e,D` constraints, and retracts by spectral heat flow plus
enstrophy normalization.

The Euclidean path embeds that B3 carrier into side-`8pi` or side-`10pi`
boxes at the same physical wave numbers. It multiplies the carrier vector
potential by `exp(-(r/6)^8)`, applies a smooth cutoff between fractions
`0.25` and `0.42` of the side, and follows the analytic full quotient gradient
with an H3 preconditioner. The velocity remains the curl of the truncated
potential representation.

This construction is only a spectrally truncated compact-potential ansatz.
No interval quadrature, Fourier-tail enclosure, continuum compact-support
proof, or optimizer-completeness argument is present.

## Periodic finite-cap result

The fixed-cap rows are

| grid | `S` | `D` | `Phi` | stop |
|---:|---:|---:|---:|---|
| 20 | `0.011595332233331744` | `1.394586045874396` | `6.664949155643681e-9` | line-search failure at iteration 16 |
| 26 | `0.011595332233386645` | `1.3945860458744281` | `6.664949155769452e-9` | line-search failure at iteration 21 |

The absolute `Phi` drift is `1.2577115777746275e-19`, or
`1.8870535219100674e-11` relative. The frozen B3 branch value was
`6.664363796528048e-9`; local cap ascent improves it by
`8.783422683340185e-5` relative.

The agreement is evidence for this local candidate, not a proof that either
finite-dimensional search found the cap maximum. The N20 and N26 searches
also have different ambient spectral dimensions.

## Euclidean lower-candidate sequence

The side-`8pi` staged sequence is

| grid | retained signed modes | real transverse DOF | `D/(2e)` | candidate `C_R3/8` quotient | wall seconds |
|---:|---:|---:|---:|---:|---:|
| 48 | 29,790 | 59,580 | `3.0703249772343075` | `2.910655779814292e-9` | `110.3947` |
| 64 | 79,506 | 159,012 | `4.747584072956981` | `3.352413378275269e-9` | `129.5043` |
| 80 | 148,876 | 297,752 | `6.0476439434492235` | `3.520409783947117e-9` | `145.5467` |
| 96 | 250,046 | 500,092 | `6.697432898112434` | `3.608556564884896e-9` | `269.7210` |

The quotient rises monotonically while successive gains shrink. However,
`D/(2e)` also rises materially, so the optimizer is moving toward finer
scales as resolution is added. This is not a converged continuum sequence.

At matched spacing `pi/8`, changing from side `8pi`, N64 to side `10pi`, N80
changes the candidate from `3.352413378275269e-9` to
`3.4292002515585925e-9`. The relative box/cutoff drift is
`0.022904953721079695`. That residual dependence is another reason not to
extrapolate a sharp Euclidean constant.

Total sequential wall time stored in the seven promoted result files is
`837.2959166234359` seconds. The largest row has `500,092` real transverse
degrees of freedom. Parallel random-start screening was not promoted into the
frozen decision because it neither improved the best candidate nor changes
the one-sided truth boundary.

## Honest discriminator

Using the best promoted rows,

```text
cap candidate                         6.664949155769452e-9
Euclidean lower candidate             3.608556564884896e-9
candidate gap                         3.0563925908845565e-9
cap / Euclidean candidate             1.846984808448485
Euclidean candidate / cap             0.5414229697103063
```

These are two floating lower candidates for two different suprema. Comparing
them does not order those suprema. In particular:

- the periodic row does not prove the cap maximum;
- the Euclidean row does not upper-bound `C_R3/8`;
- monotone grid values do not prove convergence;
- the box check still drifts by about `2.29%`;
- no strict excess or non-excess theorem follows.

## Falsifiable next computation

The smallest defensible next gate is not a larger unconstrained grid sweep.
It is a candidate-and-enclosure pipeline:

1. export the optimized vector potential in an explicit compact basis;
2. optimize its physical scale jointly, so normalized dissipation does not
   drift silently with the grid;
3. repeat at matched physical spacing, cutoff radii, and larger boxes;
4. enclose `e,D,S` with interval quadrature plus spectral/truncation errors,
   obtaining a genuine Euclidean lower bound;
5. independently derive a rigorous upper certificate for `C_R3/8`.

Only step 5 combined with a verified periodic field above that upper bound
can prove strict excess. A rigorous Euclidean lower field above the verified
branch value would instead exclude strict excess for that branch value, not
for every finite cap.

## Reproducibility and theorem boundary

The exact driver, B3 input, raw JSON, commands, hashes, and strict Pydantic
regression are frozen in the [evidence directory](runs/b165-global-sign/README.md).
The regression checks file bytes, cap drift, the monotone staged Euclidean
sequence, matched-spacing box drift, and explicit false truth flags for an
upper bound and strict excess.

B165 proves no value or upper bound for `C_R3/8`, no cap maximum, no strict
excess or exclusion, no stationary shape, no variational convergence, no
trajectory statement, and no Navier--Stokes continuation, regularity, blowup,
novelty, or Clay-problem result.

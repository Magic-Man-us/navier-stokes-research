# B210 research record: fixed finite-mode isolation

## Question

B209 excludes a nonzero-`beta` real-analytic solution branch through
`v0=(cos z+cos 2z)e1`, but it does not by itself exclude isolated roots or a
sequence of roots with changing supports. B210 asks what follows when each
candidate is restricted to one fixed finite Hermitian Fourier set.

## New step

For a fixed support envelope `K`, the full equation is finite-dimensional
and algebraic after clearing the Rayleigh quotient. The correct output set is
`J=K union (K+K)`. Equations at modes in `(K+K) without K` must be retained;
otherwise the system is merely Galerkin projected. The zero output is
automatic because the spatial mean of `(v dot grad)v` is zero.

In Hermitian real coordinates, the divergence constraints have degree one,
the moments and convolution have degree two, and the cleared equations have
degree at most four. A hypothetical accumulating sequence of nonzero-`beta`
roots therefore lies in a real algebraic variety. After choosing one beta
sign, the open conditions are exactly `H>0` and `sign*beta>0`.

Milnor's Section 3, Lemma 3.1 curve-selection theorem then supplies a
one-sided real-analytic curve. Its coordinate power series and the analytic
identity theorem extend the polynomial equations to a two-sided curve. A
fixed Fourier set makes coordinate analyticity equivalent to Banach-norm
analyticity, so sealed B209 forces beta to vanish identically. This proves a
local nonzero-`beta` exclusion whose radius is allowed to depend on `K`.

The useful corollary is qualitative: any finite-support nonzero-`beta` root
sequence converging to the B209 base must activate frequencies with
`max |k|^2 -> infinity`. If not, a subsequence fits in one finite lattice
ball and violates the fixed-support exclusion.

## Why this matters

This removes the possibility that the smooth-flat loophole is realized by a
convergent sequence inside a fixed finite-dimensional Fourier model. Any
finite-support escape must continuously move its support ceiling outward.
The result does not say the high-frequency coefficient has appreciable
mass, so it does not close the infinite-support problem.

## Evidence and dependency

- B209 is pinned at commit `0df178a` and tag
  `breakthrough-209-analytic-shear-branch-rigidity`.
- The B210 builder verifies all seven sealed B209 artifact hashes and runs
  the B209 canonical summary verifier.
- The exact `K0`, `J0`, absent-output, zero-pair, coordinate, and equation
  counts are reconstructed in source and independently in tests.
- Certificate and summary bytes are deterministic, source-bound at runtime,
  and exercised in an isolated copied root.
- The curve-selection source is John Milnor, *Singular Points of Complex
  Hypersurfaces*, Section 3, Lemma 3.1,
  [DOI 10.1515/9781400881819-004](https://doi.org/10.1515/9781400881819-004).

## Strict stop line

B210 proves fixed-`K` isolation and qualitative active-frequency escape. It
proves no `K`-uniform radius, no escaping-mass lower bound, no
infinite-support or smooth-flat branch exclusion, no trajectory or history
result, no continuation theorem, no global regularity result, no Clay
result, and no literature-novelty claim.

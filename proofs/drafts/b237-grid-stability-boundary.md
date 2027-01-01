# B237 draft: finite grid stability is not an infinite-tail bound

## Exact census statement

For an even FFT grid `G`, NumPy's signed Fourier census is

```text
{0,...,G/2-1} union {-G/2,...,-1}.
```

Therefore the exact frequencies present at `G=8192` and absent at `G=4096`
are

```text
{-4096,...,-2049} union {2048,...,4095},
```

a set of 4,096 signed modes. Notice that `-2048` belongs to both grids while
`+2048` belongs only to the larger grid; a symmetric absolute-value annulus is
not exact.

## What B237 evaluates

For each finite B236 graph candidate, B237 reapplies the signed adjoint on the
8192 grid and sums the squared residual coefficients on precisely that set.
The resulting normalized band residuals are between `1.36e-16` and
`1.76e-16`, no more than `7.60e-25` of total residual energy. Aggregate totals
change by at most `3.67e-13` relatively, and low/high candidate directions
remain phase-invariantly identical to roundoff.

Thus the 4096 and 8192 finite sampling operators agree on these three
candidates to the recorded binary64 scale.

## Logical boundary

Let `S_8192` be the finite signed census above. The computed identity is only

```text
sum_(k in S_8192) |(L u_N)_k|^2.
```

It supplies no outward upper bound for

```text
sum_(k not in S_8192) |(L u_N)_k|^2.
```

Small mass on the newly added finite band does not by itself control the
infinite complement. Such control must use the explicit Gaussian coefficient
formula or a rigorous analytic majorant with directed arithmetic.

Even after that finite-candidate tail is enclosed, an adjoint-kernel proof
would still require a normalized infinite cutoff sequence whose complete
residual tends to zero. B237 has only three rows at fixed `Nz=64`; their
vertical collar is nonzero and does not decrease.

B237 therefore removes one numerical confounder. It proves no adjoint kernel,
source incompatibility, stationary root, trajectory control, Navier--Stokes
regularity, or Clay solution.

# B236 draft: what a coherent finite residual sequence would have to prove

## Exact criterion

Let `L_beta` be the B233 periodic adjoint on mean-zero `L2(T^2)`. Its compact
resolvent makes zero either a resolvent point or an eigenvalue. Consequently,
if a sequence in its domain satisfies

```text
||u_j||2=1,
||L_beta u_j||2 -> 0,
```

then `ker(L_beta)` is nonzero. Indeed, if the kernel were zero, Fredholm index
zero would make `L_beta` bijective and its closed inverse would give
`1<=||L_beta^(-1)|| ||L_beta u_j||2`, a contradiction.

For B235's finite graph vector

```text
u_N=x_N-(R_N L_beta R_N)^(-1) R_N L_beta P x_N,
```

the full residual splits orthogonally into the low Feshbach residual, the
finite high-solve defect, and every equation outside `R_N`. Therefore an
actual kernel proof needs a normalized infinite sequence together with an
outward bound on all three pieces tending to zero.

## What B236 supplies

B236 computes three binary64 graph vectors at `(Ny,Nz)=(9,64),(11,64),(13,64)`.
On the declared 4096-point FFT grid their normalized total residuals decrease

```text
2.1291133888e-4,
1.7962486693e-4,
1.5591218773e-4.
```

The absolute overlaps of consecutive eight-dimensional low vectors are
`0.9999195860` and `0.9999973532`. These observations reject neither
coherence nor decay over the tested range.

## Why the criterion is not closed

1. Three finite points do not construct an infinite sequence or prove a limit.
2. The residual is evaluated on a 4096-point vertical Fourier grid without an
   outward enclosure of modes beyond that grid.
3. `Nz=64` is fixed. The vertical-collar residual is already about
   `4.3e-5` to `4.7e-5` and does not decrease along the B236 rows.
4. The reported values are binary64, not intervals.
5. Even a proved adjoint kernel would leave the external-source pairing and
   every nonlinear stationary-root and trajectory gate open.

Thus B236 passes a numerical falsification gate for a grid-8192 replay. It
does not prove an adjoint kernel, a source obstruction, a stationary solution,
trajectory control, Navier--Stokes regularity, or the Clay problem.

# B172 exact rho12 fixed-slice low-block coercivity

Status: **the fixed-coordinate rho12 low block is certified; every larger conclusion remains
open**.

This packet proves one finite statement at the exact B170 rho12 center.  Let `X` be the homogeneous
`H2` Fourier coordinate space used by `velocity_from_parameters`, let `L` be the coordinate slice
obtained by fixing coordinates `0, 90, 1745, 1744`, and let `A=-D2 log Theta` for

```text
log Theta = 4 log S - 3 log E - 3 log D.
```

Then

```text
<h,A h>_X >= (19/125) ||h||_X^2 > (3/20) ||h||_X^2,   h in L.
```

It does not prove that the center is stationary, bound the low/collar cross operator, certify the
infinite tail, establish local or global maximality, prove Navier--Stokes regularity, or solve a
Clay problem.

## Exact center and coordinates

The source is the canonical B166 rho16 binary64 JSON.  The Python preprocessor parses every JSON
number as its exact binary64 dyadic, restricts to the strict radial support `|k|<12`, and
renormalizes the resulting 14,244 parameter coordinates.  The physical representative-mode
coefficient is

```text
a_k = (q_(4j)+i q_(4j+1)) b1(k)/sqrt(V)
    + (q_(4j+2)+i q_(4j+3)) b2(k)/sqrt(V),
V=(2*pi)^3,
```

with `a_-k=conj(a_k)`.  The algebraic transverse basis is exactly the one used by
`velocity_from_parameters`:

```text
b1 = cross(e_r,k)/sqrt(|k|^2-k_r^2),
b2 = (e_r |k|^2-k k_r)/sqrt(|k|^2(|k|^2-k_r^2)),
```

where `r` is the least-absolute-coordinate axis.  A unit `X` coordinate has coefficient

```text
e_(k,c) = phase(c) b_(floor(c/2)+1)/(sqrt(2) |k|^2 sqrt(V)).
```

Thus the generated direction table agrees in basis sign, phase, Hermitian multiplicity, volume,
and `sqrt(2)|k|^2` weight with the production convention.  Rational bisection encloses every
square root and the Machin interval encloses pi.  Center and direction intervals are rounded
outward at scale `2^52`; all fixed endpoints therefore convert exactly to the verifier's
64-mantissa-bit `long double`.

The 3,561 representative modes give 14,244 real coordinates.  Deleting the four B170 Ward
coordinates leaves the claimed 14,240-dimensional fixed slice.  The head `|k|<6` contains 447
representatives.  The earlier engineering number 277 was not a support census; the verifier
rejects any header other than 447.

## Exact head matrix

Only the cubic second derivative is split.  Write `v=v_head+v_tail`, with `v_head` supported on
`|k|<6`.  The verifier assembles the following 14,240 by 14,240 interval matrix directly:

```text
A_head = -4 D2S(v_head)/S
         +4 DS(v) DS(v)^T/S^2
         -3 DE(v) DE(v)^T/E^2
         -3 DD(v) DD(v)^T/D^2
         +diag(6/D + 3/(E |k|^2)).
```

In particular, every low-rank term uses the full exact rho12 center.  Dropping the positive `DS`
term is not a valid lower bound and is not done here.

For `N(a)=P(a cross curl a)`, the direct second derivative is evaluated as

```text
D2S(v_head)[h,g]
 = <h,N'(v_head)g>_E
 + <g,N'(v_head)h>_E
 + <v_head,N'(h)g>_E.
```

The full first derivative is independently assembled from the exact adjoint identity

```text
g_S = N(v) + Lambda^-1 [curl(v) cross Lambda v
                        + curl(Lambda v cross v)],
DS(v)[h] = <g_S,h>_E.
```

All convolutions visit signed Hermitian modes once.  There is no extra factor two.  The Leray
projector may be omitted inside these enstrophy pairings because `curl(P_k z)=curl(z)` for every
nonzero mode; this is an exact identity, not a numerical shortcut.  The code contains no FFT,
BLAS, finite difference, sampled eigenvalue, or unstated floating input matrix.

Each elementary `long double` interval operation is enlarged with `nextafterl`.  In particular,
the non-dyadic diagonal factor is formed by the directed division
`divide(scale(inverse_e,3),point(|k|^2))`, never as a rounded point.  If `A_0` is the binary64
midpoint matrix and `A_head` is the exact matrix, the stored row radii give

```text
||A_head-A_0||_2 <= ||A_head-A_0||_infinity
                  <= 88982658863630/2^60
                  = 7.718015364278734e-5.
```

Symmetry is imposed only after the same symmetric algebraic entry has been enclosed; it is not
used to hide an asymmetric derivative.

## Source-owned shifted Cholesky

The verifier first checks entry by entry that binary64 subtraction of the dyadic quarter is exact,
then applies its tracked unblocked binary64 Cholesky implementation to

```text
B_0 = A_0 - (1/4) I.
```

All 14,240 exact-shift assertions and all 14,240 pivots pass.  The implementation uses sequential dot products for each row,
disables contraction, and parallelizes only independent rows.  The standard Cholesky backward
error theorem gives a matrix `Delta` with

```text
B_0 + Delta = L L^T,
|Delta| <= gamma_(n+1) |L| |L|^T,
gamma_m = m u/(1-m u),  u=2^-53.
```

The source computes the infinity norm of the right side using upward `long double` sums.  The
result is

```text
||Delta||_2 <= ||Delta||_infinity
             <= 83527125/2^60
             = 7.244823230917463e-11.
```

Consequently

```text
delta = (88982658863630+83527125)/2^60
      = 88982742390755/2^60
      = 7.718022609101965e-5
      < 1/20,

A_head >= (1/4-delta) I > (1/5) I.
```

This argument needs neither a floating inverse nor a lower estimate from Lanczos.

## Exact head-to-tail transfer

For a Hermitian divergence-free field `w`, define

```text
A1(w)=sum_k |k| |w_hat(k)|.
```

The physical form `S(u)=integral curl(u) dot (curl(u) dot grad)u` has three first-derivative
factors.  Its second derivative contains six polarized trilinear terms.  Hölder, the Fourier
`L-infinity` derivative majorant, and `H1<=H2` give, for unit `X` directions,

```text
|D2S(w)[h,g]| <= 6 A1(w) ||h||_X ||g||_X.
```

The exact outward coefficient sum for `v_tail` is

```text
A1(v_tail) <= 7.629405509656701e-5
            < S_lower/500.
```

Therefore

```text
||(4/S) D2S(v_tail)|| <= 24 A1(v_tail)/S < 24/500 = 6/125.
```

Since the full low-rank terms were retained in `A_head`, the exact full low block is
`A=A_head-(4/S)D2S(v_tail)`.  Hence

```text
A >= (1/5-6/125) I = (19/125) I > (3/20) I.
```

## Reproducibility and boundary

The repaired release verifier completed in 165.12 seconds with 2,389,784 KiB maximum RSS on the
recorded 32-thread host.  The undefined-behavior-sanitized build completed in 317.90 seconds under
shared load with no diagnostic and 2,390,516 KiB maximum RSS; it produced byte-identical
mathematical JSON.  Runtime and memory are observations, not premises.  The commands, environment,
source hashes, generated table hashes, frozen JSON, sanitizer replay, and focused tests are in
`research/runs/b172-exact-low-block/`.

The conclusion is exactly `EXACT_RHO12_FIXED_SLICE_LOW_BLOCK_ONLY`.  B171's exact restricted
residual, a directed low/collar cross bound, the far-tail Schur step, and every nonlinear
stationary/root/radii argument remain separate proof obligations.

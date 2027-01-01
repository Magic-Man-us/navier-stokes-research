# B173 exact v12 low/collar cross bound

Status: **the fixed-coordinate v12 low/collar Hessian block has norm strictly below
`3/20`; every larger conclusion remains open**.

This packet proves one cross-block statement at the exact B170 rho12 center.  Let `X` be the
homogeneous `H2` Fourier coordinate space used by `velocity_from_parameters`, let `L` be the
`|k|<12` coordinate slice with the four semantic B170 Ward coordinates fixed, and let `T` be the
`|k|>=12` coordinate subspace.  For

```text
log Theta = 4 log S - 3 log E - 3 log D,
A = -D2 log Theta,
```

the packet proves

```text
||A_LT||_(X->X) < 29/200 + 1/250 + 1/1000 = 3/20.
```

It does not prove that the center is stationary, certify the restricted residual, combine the
three Hessian blocks into a positive full Hessian, eliminate the Ward multipliers, establish
local or global maximality, prove Navier--Stokes regularity, or solve a Clay problem.

## Exact support, slice, and orthogonality

The frozen B172 tables represent the exact rho12 center on 3,561 Hermitian representative modes,
or 14,244 real `X`-orthonormal coordinates.  The slice deletes coordinates by semantics, not by an
unexplained integer convention:

```text
mode (0,0,1), component 0 -> rho12 coordinate 0
mode (0,1,0), component 2 -> rho12 coordinate 90
mode (1,0,0), component 1 -> rho12 coordinate 1745
mode (1,0,0), component 0 -> rho12 coordinate 1744
```

Thus `dim L=14,240`.  The exact collar direction table contains all 25,312 Hermitian
representatives with `12<=|k|<24`, or 101,248 real coordinates.  Every direction uses the same
algebraic transverse basis, phase convention, Hermitian multiplicity, volume normalization, and
`sqrt(2)|k|^2` `X` weight as B172.

The rho12 center has no coefficient on `T`.  Since `E` and `D` are diagonal quadratic forms in
Fourier support, their second-derivative low/collar blocks vanish.  Their first derivatives at the
center also vanish on every `T` direction, so the `DE_L tensor DE_T` and `DD_L tensor DD_T` terms
vanish.  The only nonzero cross terms are therefore

```text
A_LT = -4 D2S(v)_LT/S + 4 DS(v)_L tensor DS(v)_T/S^2.
```

The last rank-one term is retained and bounded directly; it is not discarded by sign.

## Split of the cubic term

Write the exact center as

```text
v = v_head + w,
supp(v_head) = {|k|<6},
supp(w)      = {6<=|k|<12}.
```

The verifier constructs the head cross matrix

```text
C = -4 D2S(v_head)_LT/S
```

directly.  For `N(a)=P(a cross curl a)`, each entry uses the six-term polarization encoded by

```text
D2S(v_head)[h,g]
 = <h,N'(v_head)g>_E
 + <g,N'(v_head)h>_E
 + <v_head,N'(h)g>_E.
```

The pairings visit signed Hermitian modes once.  There is no extra reality factor.  Omitting the
Leray projector in an enstrophy pairing is exact because `curl(P_k z)=curl(z)` at every nonzero
mode.  Every elementary `long double` interval operation is rounded outward.

The frozen scalar table encloses `S` by a strictly positive interval.  The verifier forms `1/S`
by directed interval division and only then multiplies by `-4`; it does not substitute a decimal
endpoint or reverse the sign ledger.  There is no `E` or `D` endpoint choice in this cross block,
because their low/collar second derivatives and tail first derivatives vanish by support.

For `|r|<6` and `|p|<12`, a nonzero trilinear low/collar entry requires a signed triad relation and
hence `q=r-p` after sign choices.  In particular `|q|<18`.  The verifier enumerates both signs of
every low representative against all 894 signed head modes, canonicalizes the resulting nonzero
collar mode, and evaluates all 16 real component pairs.  The generated `12<=|q|<24` table therefore
contains every possible head cross entry, while every `|q|>=24` entry is exactly zero.  The final
census is 885,033 representative adjacencies and 14,160,528 nonzero interval entries.

## Directed augmented-block certificate for the head

Let `C0` be the binary64 midpoint sparse matrix and `R=C-C0`.  Directed row and column radius sums
give

```text
||R||_2 <= sqrt(||R||_infinity ||R||_1)
          <= 259002418499/2^60
          = 2.2464878785249248e-7
          < 11/250.
```

A preliminary floating absolute hierarchical block-envelope estimate was `1.6631833784`, which is
larger than `29/200`.  It was used only to reject that architecture, is not a rigorous lower
obstruction, and is not promoted as evidence.  The promoted route considers the augmented matrix

```text
H0 = [[(1/10) I, C0],
      [C0^T,      (1/10) I]].
```

Exact positivity of this matrix would be equivalent, by its positive lower diagonal block, to
positivity of the 14,240-dimensional Schur complement

```text
K0 = (1/10) I - 10 C0 C0^T.
```

That stronger exact positivity statement is neither certified nor used.  The verifier instead
forms a rounded Schur witness `Khat`.  Positive Cholesky pivots certify positivity of this computed
rounded witness only.  The assembly and Cholesky error bounds below transfer that computation to
the weaker exact conclusion `K0 >= -delta I`, which is sufficient for the operator-norm gate.

The verifier forms `C0 C0^T` from the sparse columns in eight deterministic shards.  A term has
one product and one accumulation rounding; the fixed reduction tree adds at most six further
roundings.  With `u=2^-53`, the source proves and applies

```text
|fl(C0 C0^T)-C0 C0^T|
 <= gamma_(2*101248+6) |C0| |C0|^T,
gamma_m = m u/(1-m u).
```

It then applies a source-owned unblocked binary64 Cholesky factorization to the computed rounded
Schur witness.  All 14,240 computed pivots are positive.  The standard backward-error theorem gives

```text
|Delta| <= gamma_(14240+1) |L| |L|^T.
```

Upward infinity-norm sums bound the sparse Gram assembly error by `4742320/2^60` and the Cholesky
backward error by `296637/2^60`.  Hence the exact Schur matrix obeys

```text
K0 >= -delta I,
delta <= 5038957/2^60
      = 4.370598501168832e-12
      < 201/100000.
```

Consequently

```text
10 C0 C0^T <= (1/10 + delta) I,
||C0||_2^2 < 1/100 + 201/1000000 = 10201/1000000,
||C0||_2 < 101/1000.
```

This implication does not prove exact positivity of `K0` or `H0`.

Combining the exact midpoint and interval bounds gives the requested head gate:

```text
||C||_2 <= ||C0||_2 + ||R||_2
        < 101/1000 + 11/250
        = 29/200.
```

No sampled singular value, floating inverse, BLAS call, or floating-to-exact promotion appears in
this implication.

## Omitted-center-tail cross

For a Hermitian divergence-free field `w`, define

```text
A1(w)=sum_k |k| |w_hat(k)|.
```

The six polarized cubic terms, the Fourier `L-infinity` derivative majorant, and `H1<=H2` give

```text
|D2S(w)[l,t]| <= 6 A1(w) ||l||_X ||t||_E.
```

Every collar mode has `|k|>=12`, so its homogeneous Sobolev weights satisfy

```text
||t||_E <= ||t||_X/12.
```

The B172 frozen exact coefficient sum proves `A1(w)<S/500`.  Therefore

```text
||-4 D2S(w)_LT/S||
 <= (24 A1(w)/S)(1/12)
 = 2 A1(w)/S
 < 1/250.
```

This is the only use of the omitted `6<=|k|<12` part of the center.  The factor `1/12` is a collar
weight, not an assumed operator norm.

## Retained stretching-gradient rank term

The derivative `DS(v)` is quadratic in the center.  Since `v` is supported in `|k|<12`, its
Fourier gradient has support in `|k|<24`; the generated collar table therefore contains its entire
tail component.  The verifier independently evaluates all low and collar components from the
exact adjoint identity

```text
g_S = N(v) + Lambda^-1[curl(v) cross Lambda v
                       + curl(Lambda v cross v)].
```

After deleting the four semantic low coordinates, outward Euclidean sums give

```text
4 ||DS(v)_L||_2 ||DS(v)_T||_2/S^2
 <= 5682476202/2^60
 = 4.9287624346444625e-9
 < 1/1000.
```

Thus the indefinite cross block has been bounded in full:

```text
||A_LT|| < 29/200 + 1/250 + 1/1000 = 3/20.
```

## Frozen dependencies, replay, and boundary

The Python certificate reconstructs the SHA-256 closure of B168, B170, B172, and B174 before it
accepts the result.  In particular, it imports the exact B172 `A1(w)<S/500` witness and records the
separate B172 low-block and B174 pure-tail conclusions; it does not infer either conclusion from
this cross packet.  The source, generated collar directions, exact input, verifier output,
environment, resource observations, proof, and certificate are hash-locked by the summary.

Against the sealed B172 dependency, the release replay completed in 165.68 seconds with 6,707,200
KiB maximum RSS.  The undefined-behavior-sanitized replay completed in 180.27 seconds with
6,706,828 KiB maximum RSS, emitted no diagnostic, and reproduced the release JSON byte for byte.
Runtime and memory are provenance observations, not premises of the inequality.

The conclusion is exactly `EXACT_V12_LOW_COLLAR_CROSS_ONLY`.  A full block coercivity argument,
the restricted residual, a stationary root, nonlinear local or global maximality, Ward multiplier
elimination, and every Navier--Stokes regularity claim remain open proof obligations.

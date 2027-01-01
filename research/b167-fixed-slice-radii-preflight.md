# B167 fixed-slice coercivity and radii preflight

## Decision

**GO numerically for the rho12 fixed-slice architecture; HARD STOP for a proof.**

The canonical rho16 center has final complete `X*` residual
`8.708719587109944e-13`. This, rather than the pre-Newton residual, is the
defect used below. A floating dense rho12 calculation, an analytic floating
tail estimate, and a deliberately loose hypothetical beta premise leave
large numerical margin. None of the low entries, Cholesky calculation, beta
upper bound, tail estimate, center transfer, residual, or Ward gate is
interval-directed. Consequently this packet certifies no stationary point,
no local maximum, no global maximizer, no sharp constant, and no trajectory or
regularity theorem.

## Fixed affine slice

Let

```text
f(v) = log Theta(v) = 4 log S(v) - 3 log e(v) - 3 log D(v).
```

Fix the four rho12 gauge rows in an operator `B` and set `K = ker B`. The
unknown is a correction `h in K` to the canonical rho16 center `v0`, and the
restricted equation is

```text
F(h) = Df(v0+h)|K = 0.
```

If `-D2f(v0)` is `c`-coercive on `K`, Lax-Milgram gives the exact restricted
inverse bound

```text
||DF(0)^(-1)|| <= 1/c.
```

Using that exact inverse makes `Z0=0`; there is no need to bound a full saddle
inverse. For a directed residual `delta` and a directed Hessian-Lipschitz
bound `K3(r)`, one may take

```text
Y <= delta/c,
Z2(r) <= K3(r)/c.
```

The corrected factor `1/2` in the radii polynomial is essential:

```text
p(r) = Y + (1/2) Z2(r) r^2 - r,
2 Y Z2 < 1,
r_minus = 2Y / (1 + sqrt(1-2 Y Z2)).
```

The companion contraction condition is `Z2(r) r < 1`. All of these inputs
must be directed on the selected ball before this becomes a theorem.

## Rho12 low block

The radial cutoff `|k|<12` has `3561` representatives, `14244` real
coordinates, four fixed gauges, and a `14240`-dimensional slice. The dense
Hessian was evaluated on grid `40` with `32` workers. Its maximum floating
symmetry defect was `8.881784197001252e-16`; the complete build and Cholesky
took `372.6363453846425` seconds. Floating Cholesky of the driver's matrix

```text
-P H P - 0.5 I + 1.5 G G^T
  = -P H P - 0.5 P + G G^T
```

passed, with minimum diagonal `0.8587127027560035`.

At target `0.1`, a separate floating audit gave an `LL^T` residual near
`3.1904e-15`. Replays under different BLAS thread orders ranged from
`2.7635209488397992e-15` to `3.4248812208714222e-15`, which is expected for
this non-directed calculation. The standard dot-product roundoff majorant was
`8.446073406176714e-11`, and the conservative floating margin before any
input-Hessian error was about `0.03060859527`.

This is not an interval Cholesky certificate. A proof must assemble every
input entry outward and then certify the factorization or positive definiteness
with total operator error below the available margin.

## Direct entry assembly

The Hessian formula used by both the FFT HVP and the independent selected-entry
assembly is

```text
D2f = 4 D2S/S - 4 DS tensor DS/S^2
      - 3 D2e/e + 3 De tensor De/e^2
      - 3 D2D/D + 3 DD tensor DD/D^2.
```

For Fourier coordinate modes `p,q`, `D2S(v12)[e_p,e_q]` is nonzero only when
a sign choice of `p+q` or `p-q` lies in the finite rho12 center support. Thus
each entry needs only finitely many direct triad lookups. The quadratic
`e,D` pieces are diagonal plus rank-one terms, and the `DS` term is rank one.
Twenty selected direct entries agreed with the frozen FFT matrix to maximum
absolute error `4.440892098500626e-15`. This comparison detects formula and
indexing errors; it is not an enclosure of the other entries.

## Low-collar cross and analytic tail

The rho24 container has `28873` representatives and `115492` real
coordinates. Its exact split is

```text
rho12 low:              14244 coordinates
rho12-to-rho24 collar: 101248 coordinates
```

The tracked replay took `63.53349733678624` seconds. Forty power steps gave
`0.05273416337017357`. This is a lower estimate, not an upper bound. The
60-step collar/tail Ritz range `[-1.920947327155442,
-1.7553301893129052]` is sampled, not a spectral enclosure.

The cross is finite: for a rho12 center the `D2S` coupling between a rho12 low
mode and a mode at or above rho24 vanishes by support. The disjoint-support
`De` and `DD` terms vanish as well. The `+4 DS tensor DS/S^2` form in `-D2f`
is globally positive, but its isolated low-tail cross is not separately
favorable. The frozen low coercivity and cross pilot both use the full
Hessian, so a directed finite cross must keep `DS_L tensor DS_T`. It could be
dropped only as part of removing the entire positive rank-one form and then
recertifying the low block for that rank-one-removed operator. This finite
support is why the next directed task can certify a `14244 x 101248`
low-collar operator and treat the pure tail analytically.

For a pure tail direction at cutoff `K=12`, `De=DD=0`. With

```text
q12 = 4 D M / (3 S K^2) = 0.4180209709725818,
```

the floating tail coercivity is

```text
cT = 6/D - (8M/S - 3/e)/K^2
   = 6/D - 6 q12/D + 3/(e K^2)
   = 1.0651251324742954.
```

The `q12` value and this tail row are not interval-directed.

## Canonical center transfer

For the repaired canonical rho16 vector, the independently summed values are

```text
||v16-v12||X^2 = 3.628397654995411e-18,
||v16-v12||X   = 1.904835335401832e-9,
rho14 outside X^2 = 8.994547971585504e-22.
```

The rho12 distance includes both the discarded outer modes and the tiny
change in the retained modes when the truncated vector is renormalized. It is
not merely twice the outer rho12 mass.

The rho12 invariants used for the transfer calculation are

```text
e12 = 1.1947897158271594,
S12 = 0.042836126623195483,
D12 = 3.332932259456328.
```

The safe rational Sobolev choice is `Ccub = 143/500`. Put

```text
x0 = sqrt(D12),       e0 = sqrt(2 e12),
x+ = x0+r,            e+ = e0+r,
e- = (1/2)(e0-r)^2,   D- = (x0-r)^2,
S- = S12 - Ccub ((x0+r)^3-x0^3),
s1 = 3 Ccub x+^2,     s2 = 6 Ccub x+,     s3 = 6 Ccub.
```

The coarse global formula is

```text
K3(r) = 4(s3/S- + 3 s2 s1/S-^2 + 2 s1^3/S-^3)
      + 3(3 e+/e-^2 + 2 e+^3/e-^3)
      + 3(12 x+/D-^2 + 16 x+^3/D-^3).
```

At `r=0` this gives `K3=2438914.5941475607`; the floating rho12-to-rho16
Hessian transfer is `0.004645730698959492`. The denominator radius floor is
`0.014858214860421604`, far beyond the radii scale below. A directed proof
must evaluate `K3(r)` and the transfer outward, not reuse these floats.

The rho10 audit lesson is important. The raw coefficient square outside rho10
is about `8.638494373410507e-19`, but the relevant value is
`||v16-v10||X^2=1.8580666546338423e-14`, hence
`||v16-v10||X=1.3631091866148662e-7` and transfer about
`0.3324506888651608`. Confusing the raw coefficient norm with the `X` norm
created the obsolete cheap rho10 bridge. Rho12 avoids that mistake.

## Hypothetical directed margin

Assume, only for sizing the next certificate, directed values

```text
cL = 0.1,
beta <= 0.2,
cT = 1.0651251324742954,
tau = 0.004645730698959492.
```

For `h=l+t`, the block estimate is

```text
-D2f[h,h] >= cL ||l||^2 - 2 beta ||l|| ||t|| + cT ||t||^2.
```

Its smallest two-by-two eigenvalue is

```text
mu = (cL+cT-sqrt((cL-cT)^2+4 beta^2))/2
   = 0.060196190660214643.
```

After center transfer, `c=mu-tau=0.055550459961255155`, so the hypothetical
restricted inverse bound is `18.001651123995575`. The low Schur margins before
and after transfer are `0.062445727003850114` and
`0.057635479164205715`. The latter uses the transferred blocks,
`(cL-tau)-beta^2/(cT-tau)`.

The exact acceptance inequalities are

```text
cL > tau,
cT > tau,
beta_ub^2 < (cL-tau)(cT-tau),
c = (cL+cT-sqrt((cL-cT)^2+4 beta_ub^2))/2 - tau > 0.
```

For these `cL,cT,tau`, the required beta ceiling is
`0.31799565793433676`. The hypothetical `0.2` has ample room, but no beta upper
bound has yet been proved.

With canonical `delta=8.708719587109944e-13`, the floating radii row is

```text
Y       = 1.5677133174386000e-11,
Z2      = 43904489.64506565,
1-2YZ2  = 0.9986234069377617,
r_minus = 1.5682532149312510e-11,
1/Z2    = 2.2776713909767272e-8.
```

This row says the architecture has numerical room. Its `cL` and `beta` are
hypothetical directed premises, so it is not a radii certificate.

## Ward multiplier gate

After a constrained root, `Df(v)` lies in `ran B*`, say `Df(v)=B*lambda`.
The constrained equation initially gives only `v in H2`. Translation
tangents then need not be admissible `H2` directions. Before differentiating
the translation orbit, a proof must establish the forced bootstrap

```text
v in H2 and Df(v)=B*lambda  ==>  v in H3.
```

Only after that regularity gate do scaling and translation Ward identities
give

```text
0 = <Df(v), Gamma_j(v)> = (B Gamma(v))^T lambda.
```

Thus an interval lower bound proving `B Gamma(v)` invertible forces
`lambda=0`. For the rho12 gauge rows extended to rho16, the floating smallest
singular value is `1.4324149602530158`. A Frobenius Lipschitz estimate gives
normalized safe radius `0.3775959138401776`, enormously above the radii
candidate. This is still not a Ward proof because the forced bootstrap is
absent and neither the center matrix nor its variation is interval-directed.

## Gauge-safe Lanczos audit lesson

The projected Hessian has four exact zero directions. This gauge leakage
failure mode matters: reorthogonalizing a
Lanczos residual against prior Krylov vectors does not preserve the gauge
kernel in floating arithmetic. An earlier long run leaked a gauge component
of `0.80978052` and reported a false near-zero Ritz value after the physical
negative spectrum had converged.

The frozen corrected driver reprojects after all Krylov reorthogonalization
and reprojects the assembled Ritz vector. At 80 steps it gives maximum Ritz
`-0.5932553536961792`, residual `5.926387557231346e-15`, and maximum gauge
component `4.321549834300812e-18`. These are floating diagnostics, not
spectral bounds.

## Directed implementation plan

1. Treat the canonical rho16 coefficients as exact dyadics or intervals and
   direct the rho12 and rho16 invariants, `X`-distance, residual, and Ward
   matrix.
2. Assemble the `14244 x 14244` rho12 low Hessian by direct triad formulas
   with outward rounding. Certify the input error and a `cL=0.1` Cholesky or
   positive-definiteness margin.
3. Assemble and certify the finite `14244 x 101248` low-collar operator norm.
   Keep the full `DS_L tensor DS_T` cross so it matches the frozen full-Hessian
   low certificate. Alternatively, remove the entire globally positive
   `DS tensor DS` form and recertify the low block before omitting its cross.
   The acceptance target is `beta_ub < 0.31799565793433676`; `0.2` is a useful
   engineering target, not evidence.
4. Direct `q12`, the analytic pure-tail coercivity, and the finite-support
   claim that no low coupling survives beyond rho24.
5. Direct the center transfer and `K3(r)` on the whole candidate ball, then
   apply the fixed-slice Lax-Milgram inverse and the corrected radii polynomial.
6. Prove the forced `H2`-to-`H3` bootstrap for the finite-mode covector
   `B*lambda` without presuming a Ward identity.
7. Direct `B Gamma(v)` on that ball and use the Ward identities to eliminate
   the multiplier.

Until every item is directed, the conclusion remains **HARD STOP**.

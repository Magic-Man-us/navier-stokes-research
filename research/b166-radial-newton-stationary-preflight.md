# B166 radial-Newton stationary-shape preflight

## Decision

**Stop increasing the radial cutoff. Begin a directed bordered-inverse and
radii-polynomial calculation.**

The rho16 Newton correction reduced the complete floating `X*` residual from
`1.3670368088427847e-5` to `8.708719587109944e-13`, a factor of
`15,697,334`. Embedding the result into rho32 required no Newton step and gave
`8.71435486671344e-13`. Its rho32-outer contribution was only
`1.872077442240985e-15`; the complete value changed by `0.0647%`. Further
nesting is therefore measuring the floating evaluation floor rather than a
new correction.

This is strong floating evidence for a full `H2` stationary shape of the
static functional `Theta`. It is not an interval enclosure. No stationary
point, local maximum, sharp constant, trajectory theorem, regularity theorem,
or Clay-problem result is certified.

## Space, functional, and coordinate conventions

Work on the side-`2pi` torus with real, mean-zero, divergence-free velocity
fields. Set

```text
(f,g)_E = <curl f,curl g>_L2,
||h||_X^2 = (h,Lambda h)_E,
Lambda = -Delta,
e(v) = (1/2)||v||_E^2,
S(v) = (v,N(v))_E,
D(v) = ||v||_X^2,
N(v) = P(v cross curl v).
```

The scale-invariant objective is

```text
f(v) = log Theta(v)
     = 4 log S(v) - 3 log e(v) - 3 log D(v) + constant.
```

Each representative Fourier mode has four real transverse coordinates
`p_(k,j)`. On the `L=2pi` cube,

```text
||h||_X^2 = sum_(k,j) |sqrt(2)|k|^2 p_(k,j)|^2.
```

Thus `x_(k,j)=sqrt(2)|k|^2 p_(k,j)` is an `X`-orthonormal coordinate. If `g`
is the `E`-gradient, so `Df(v)[h]=(g,h)_E`, its `X*` coordinates are
`sqrt(2) p_g`. Every residual called `X*` below uses this convention. It is
not the enstrophy-dual `E*` norm.

The floating searches normalize the parameter vector and remove the amplitude
direction and three translation tangents orthogonally in `X`. A theorem must
instead use fixed affine borders; a moving projector has additional
derivatives and must not be silently substituted into a Newton proof.

## Direct `E`-gradient and Hessian action

Let

```text
omega = curl v,
z = Lambda v,
eta = curl h.
```

The first variation of stretching is

```text
DS(v)[h]
  = (h,N(v))_E + (v,N'_v[h])_E,
N'_v[h] = P(h cross omega + v cross eta).
```

Using periodic curl self-adjointness and the scalar triple-product identity,
the `E`-gradient of `S` is

```text
g_S(v) = N(v) + Lambda^(-1) P[
    omega cross z + curl(z cross v)
].
```

Therefore the promoted analytic gradient is

```text
g(v) = grad_E log Theta(v)
     = 4 g_S/S - 3 v/e - 6 z/D.                         (1)
```

For a variation `h`, define

```text
J_h = P(h cross omega + v cross eta),

A_h = P[
    eta cross z + omega cross Lambda h
  + curl(Lambda h cross v + z cross h)
],

Dg_S(v)[h] = J_h + Lambda^(-1) A_h.
```

With

```text
De[h]=(v,h)_E,
DS[h]=(g_S,h)_E,
DD[h]=2(h,z)_E,
```

the exact Hessian action implemented by the frozen drivers is

```text
Dg(v)[h]
  = 4[Dg_S[h]/S - g_S DS[h]/S^2]
    - 3[h/e - v De[h]/e^2]
    - 6[Lambda h/D - z DD[h]/D^2].                      (2)
```

Equations (1)--(2) are algebraic identities. Their promoted numerical
validation remains floating: centered HVP errors at steps `2e-4`, `1e-4`, and
`5e-5` were respectively

```text
2.1591790039730092e-8,
5.397947904922117e-9,
1.34998305150841e-9.
```

The ratios are approximately four, as expected for a centered second-order
difference. A second-direction bilinear symmetry check had absolute defect
`1.5612511283791264e-17` and relative defect
`3.052073278370806e-15`. Under the raw amplitude change `v -> 1.25 v`, the
relative covariance defects were `1.64e-11` for the gradient and `1.56e-15`
for the HVP; the `e`, `S`, and `D` homogeneity identities were below
`5e-15`. These rows validate the promoted formulas but are not interval
derivative enclosures. A fresh source-closed replay is gated by robust
second-order, symmetry, and covariance thresholds rather than last-bit JSON
identity.

## Nested radial results

The radius-`rho` support contains one Hermitian representative from every
nonzero integer mode satisfying `|k|^2<rho^2`.

| Radius | Representatives | Real / quotient coordinates | Low grid | Complete grid |
|---:|---:|---:|---:|---:|
| 8 | `1,051` | `4,204 / 4,200` | `32` | `44` |
| 16 | `8,535` | `34,140 / 34,136` | `52` | `100` |
| 32 | `68,529` | `274,116 / 274,112` | `100` | `196` |

The complete `X*` split is

| Radius | Complete | Native low | Outer pair support |
|---:|---:|---:|---:|
| 8 | `1.3670368088427847e-5` | `2.5686301284652053e-15` | `1.3670368088427847e-5` |
| 16 | `8.708719587109944e-13` | `4.788172797355345e-13` | `7.274283339929693e-13` |
| 32 | `8.71435486671344e-13` | `8.714334758064854e-13` | `1.872077442240985e-15` |

At rho16, one full Newton step had `X`-correction norm
`7.61418668385553e-6`; CG terminated in `16` iterations with true relative
residual `6.394610558070584e-11`. At rho32, the embedded rho16 center was
already below the `1e-12` low-residual stopping threshold, so no Newton step
was taken.

For three deterministic 45-step Lanczos starts, rho16 returned sampled
quotient Ritz extrema near

```text
[-8.4757739577, -0.59325547],
```

and rho32 near

```text
[-8.4757739563, -0.59325675].
```

The recurrence symmetry defects were at most `1.16e-14`. These samples do not
enclose the spectrum. In particular, `14.2869` is the sampled ratio
`8.4758/0.59325`, not an inverse norm. Only if the sampled closest-to-zero
value were certified would it suggest an inverse norm near
`1/0.59325 = 1.6856`.

The parameter norms and gauge audit agree with the intended quotient:

```text
rho16 parameter norm                  1.0
rho32 parameter norm                  1.0
gauge rank                            4
maximum gauge Gram defect             8.881784197001252e-16
maximum projected gauge component     1.5146129380243427e-28
```

Again, these are floating orthogonality checks, not a bordered inverse.

## Multiplier and coarse tail observations

The multiplier check samples the physical field on N256 and adds explicit
interpolation, FFT-roundoff, and input allowances. The Frobenius route gives

| Tail start | `M` upper used | `q_F` | Operator `q_op` |
|---:|---:|---:|---:|
| 8 | `0.5802363134013603` | `0.9405458271328493` | `0.8870314674816133` |
| 16 | `0.5802371508860430` | `0.23513679617207744` | `0.22175819951210200` |
| 32 | `0.5802371508860430` | `0.058784199043019486` | `0.05543954987802561` |

The approximate factor-of-four decrease is the expected `rho^-2` scaling.
The frozen code labels these as a floating grid plus engineering allowance,
not an interval theorem. They cannot be inserted into a proof as rigorous
tail constants.

## Fixed-border Newton formulation

Let `B:X->R^4` be fixed affine amplitude/phase covectors at the finite center.
For `z=(v,lambda)`, define

```text
G(v,lambda) = (
    Df(v) + B* lambda,
    B(v-v_bar)
).
```

Then

```text
DG(v,lambda) = [[D^2f(v), B*], [B, 0]],
D^2G[(h,mu),(k,nu)] = (D^3f(v)[h,k,.], 0).
```

Affine borders therefore add no nonlinear `Z2` term. To recover an unbordered
stationary point, let

```text
Gamma(v) = (v, partial_1 v, partial_2 v, partial_3 v),
M(v) = B Gamma(v).
```

Choose `B` dual to the center gauges, so `M(v_bar)=I`. A directed bound
`sigma_min M(v)>=1-C_M r>0`, together with the amplitude and translation Ward
identities, forces `lambda=0`. Until this border-matrix gate is enclosed, a
bordered root is not yet an Euler stationary point.

## Explicit Hessian-Lipschitz bound

Let `S(v)=mathcal S(v,v,v)` be the symmetric polarization of stretching. On
the `L=2pi` torus, Hausdorff--Young and weighted Cauchy--Schwarz give

```text
|mathcal S(a,b,c)| <= C_cub ||a||_X ||b||_X ||c||_X,

C_cub = (2pi)^(-3/2)
        [sum_(k in Z^3 minus {0}) |k|^(-4)]^(1/2)
      approximately 0.2581648111.                         (3)
```

The approximation in (3) is not yet a directed lattice-sum enclosure.

At a finite center `v_bar`, define

```text
e0=e(v_bar), S0=S(v_bar), D0=D(v_bar), R0=sqrt(D0),
d1=||DS(v_bar)||_(X*), d2=||D^2S(v_bar)||_(X->X*),
ce=||De(v_bar)||_(X*), aE=1/kappa0.
```

For `||h||_X<=r`, use

```text
S_minus = S0 - d1 r - (d2/2) r^2 - C_cub r^3,
s1 = d1 + d2 r + 3 C_cub r^2,
s2 = d2 + 6 C_cub r,

e_minus = max(
    e0-ce r,
    (1/2)(sqrt(2e0)-aE r)_+^2
),
e1 = ce + aE^2 r,

D_minus = (R0-r)^2,
D1 = 2(R0+r).
```

For

```text
Phi(q_minus,q1,q2,q3)
  = q3/q_minus + 3 q2 q1/q_minus^2 + 2 q1^3/q_minus^3,
```

an explicit ball bound is

```text
L3(r)
  = 4 Phi(S_minus,s1,s2,6 C_cub)
    + 3 Phi(e_minus,e1,aE^2,0)
    + 3 Phi(D_minus,D1,2,0),                         (4)

||D^3 log Theta(v)|| <= L3(r).
```

The center-specific floating values `d1=0.0718488699104` and sampled radial
`d2=0.0800017330` give `L3(0) approximately 252.6553`. The second value is not
a full directed operator bound. Replacing them by the general inequalities

```text
d1 <= 3 C_cub D0,
d2 <= 6 C_cub sqrt(D0)
```

gives the much coarser `L3 approximately 1.798547e6`. This global value is
now still numerically feasible because the post-rho16 defect is eight orders
of magnitude smaller than the rho16 input defect.

## Radii polynomial and corrected feasibility scale

Let `A` approximate the inverse of the full bordered derivative, let `iota`
inject the Euler-residual component, and define

```text
Y = ||A G(z_bar)||,
Z0 = ||I-A DG(z_bar)||,
aF = ||A iota||,
Z2(r) = aF L3(r).                                         (5)
```

Using `aF` rather than the full norm of `A` is the smallest simple bound
because the borders are affine and only the Euler component is nonlinear.
The self-map and contraction gates are

```text
Y + Z0 r + (1/2) Z2(r) r^2 < r,
Z0 + Z2(r) r < 1.                                         (6)
```

For the planning rows below, `Z0=0` and `Y<=aF*defect` are floating
substitutions, not enclosures. The small root is evaluated stably as

```text
r_minus = 2Y/[1+sqrt(1-2 Z2 Y)].                           (7)
```

| Center and bound | `aF` | Discriminant | Small root | Contraction ceiling |
|---|---:|---:|---:|---:|
| rho16 input, center `L3` | `1.6856` | `0.980373` | `2.31571e-5` | `2.34809e-3` |
| rho16 input, center `L3` | `14` | `-0.353925` | none | `2.82712e-4` |
| rho16 input, global `L3` | `1.6856` | `-138.716` | none | `3.29853e-7` |
| rho16 final, global `L3` | `1.6856` | `0.999991099` | `1.46795e-12` | `3.29853e-7` |
| rho16 final, global `L3` | `14` | `0.999386009` | `1.21941e-11` | `3.97146e-8` |
| rho32 final, global `L3` | `1.6856` | `0.999991094` | `1.46890e-12` | `3.29853e-7` |
| rho32 final, global `L3` | `14` | `0.999385611` | `1.22020e-11` | `3.97146e-8` |

The route change is real: before the rho16 Newton step, the global bound had
no floating window; after it, even the global bound with the deliberately
coarse `aF=14` has a positive floating discriminant. None of the inputs to
these rows is directed yet, so the table is a feasibility calculation, not a
radii certificate.

## Canonical replay closure

Both canonical reports embed the promoted nested-driver digest
`a0b5548482c00d2f2c57242a03f7008c24160dc3de2454a32eb42a31a49583db`.
The rho16 report locks source vector `46fc4fb4...` and output vector
`0ed4e1f2...`; rho32 locks that `0ed4e1f2...` vector as its source and emits
`78e8f1ff...`. This closes the earlier rho16 executed-driver mismatch.

The replay packet also freezes all 41 `src/ns_persistence/**/*.py` files under
`source-snapshot/ns_persistence` with no caches. `environment.json` records
their exact path/digest set, CPython `3.14.3`, NumPy `2.4.3`, Pydantic
`2.12.5`, pydantic-core `2.41.5`, the OpenBLAS build, platform, and the five
one-thread/no-bytecode environment settings. Replay puts this snapshot before
any live source tree.

The reports retain wall-clock and RSS fields, and floating reductions can
change last bits across otherwise equivalent runs. Canonical artifact bytes
are locked, but fresh result JSON byte identity is not claimed. The maintained
fast derivative replay instead checks driver/source digests and robust
second-order, symmetry, and covariance thresholds.

## Smallest sufficient directed program

No larger radial solve is warranted. The next work should be:

1. Treat every frozen coefficient as an exact dyadic interval and recompute
   `e0,S0,D0`, the complete residual, and the Ward defects with directed
   rounding or higher-precision ball arithmetic.
2. Fix four affine amplitude/phase borders, enclose their center Gram inverse,
   and prove `1-C_M r>0` on the candidate ball.
3. Enclose the universal lattice constant in (3) and evaluate the coarse
   global formula (4). The post-Newton defect means a center-specific `d2`
   enclosure is an optimization, not the first blocker.
4. Build a rigorous bordered inverse or approximate inverse for `DG`. Enclose
   `Z0`, `aF=||A iota||`, and the actual preconditioned residual `Y=||AG||`.
   The sampled Lanczos ratio is not a substitute.
5. Use the finite-support Hessian's diagonal `-6/D` principal part and a
   directed low/collar/tail Schur or Neumann calculation. Replace the N256
   engineering tail allowances by interval FFT or analytic Fourier bounds.
6. Evaluate (6) with outward rounding and then prove the border matrix forces
   `lambda=0`.

Only those steps could certify a stationary point. A separate, stronger
quotient-Hessian and nonlinear comparison would still be required for a local
maximum, and neither result alone supplies a Navier--Stokes trajectory or
regularity theorem.

## Evidence

The frozen bytes, complete source snapshot, environment manifest, replay
commands, SHA-256 inventory, strict Pydantic test, and fresh derivative replay
gate are in
[research/runs/b166-radial-newton](runs/b166-radial-newton/README.md).

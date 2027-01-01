# B168 directed fixed-slice certificate plan

## Decision

**GO for implementation; HARD STOP for every theorem claim until the directed
gates below pass.**

B166 supplies a source-closed floating stationary-shape candidate. B167 shows
that a fixed-slice coercivity/radii calculation is numerically plausible. This
plan removes the last architectural ambiguities before directed arithmetic:

1. the Newton affine space is centered at the canonical rho32 candidate;
2. the normalized rho12 truncation is only a Hessian surrogate;
3. four fixed coordinate evaluations define the slice;
4. the finite low--collar cross retains the `DS tensor DS` contribution;
5. the center transfer is subtracted once from the assembled Schur gap; and
6. Ward elimination follows a forced regularity bootstrap, not the
   full-stationarity bootstrap used as a premise.

Every number in this note is a floating planning value. No stationary point,
local maximum, sharp constant, Navier--Stokes trajectory theorem, regularity
theorem, or Clay-problem solution is proved here.

## Fixed coordinates and affine slice

Use the `X=dot H2` orthonormal coordinates

```text
x_(k,j) = sqrt(2) |k|^2 p_(k,j).
```

Define the slice semantically by the four mode/component evaluations

```text
((0,0,1), component 0),
((0,1,0), component 2),
((1,0,0), component 1),
((1,0,0), component 0).
```

Their array indices depend on the radial container:

```text
semantic row                 rho12   rho16   rho32
((0,0,1), component 0)           0       0       0
((0,1,0), component 2)          90     122     250
((1,0,0), component 1)        1745    3169   12817
((1,0,0), component 0)        1744    3168   12816
```

Deleting rho12 integers directly from a rho32 vector deletes the wrong rows
and is forbidden. After configuring any support, resolve these semantic rows
in that support's ordering.

Let `B` be those four coordinate evaluations and `K=ker B`. The Newton
problem is posed on the fixed affine space

```text
A = v32 + K,
F(h) = D log Theta(v32+h)|K = 0.
```

The rho12 truncation `v12` is not substituted for `v32` in the affine
constraint. It is used only to assemble finite-support Hessian blocks, which
are transferred to `v32` by a directed Hessian-Lipschitz estimate.

A greedy rank-revealing scout gives singular values

```text
B Gamma_orth(v12): 0.56146101, 0.51734285, 0.48782790, 0.35112316,
B Gamma_raw(v12):  0.91868891, 0.74104964, 0.69934014, 0.56071184.
```

The Ward calculation must use the raw physical generators
`Gamma_raw(w)=(w,partial_1 w,partial_2 w,partial_3 w)`, or one fixed center
column transform of them. It must not Gram--Schmidt the generators at the
unknown root.

## Low Hessian formula and target

For an `X`-orthonormal real Hermitian basis `psi_alpha`, define

```text
e_alpha = (v,psi_alpha)_E,
s_alpha = DS(v)[psi_alpha],
d_alpha = 2(v,psi_alpha)_X,
S_alpha_beta = D2S(v)[psi_alpha,psi_beta].
```

Then

```text
H_alpha_beta =
    4(S_alpha_beta/S - s_alpha s_beta/S^2)
  - 3(delta_alpha_beta/(e |k_alpha|^2) - e_alpha e_beta/e^2)
  - 3(2 delta_alpha_beta/D - d_alpha d_beta/D^2).
```

The strict rho12 census is

```text
3561 representatives,
14244 real coordinates,
14240 free fixed-slice coordinates.
```

Deleting the four fixed rows and columns from the `X`-normalized matrix gives
the actual restriction to `K` without a moving projector. A 120-step floating
scout of this principal `-H` matrix gives

```text
minimum Ritz value   0.3343177996180045,
Ritz residual        5.860289192176398e-15.
```

This is not a spectral enclosure. The directed target is deliberately lower:

```text
cL(v12) >= 0.15.
```

The verifier will independently assemble interval entries, form
`P_L=-H_K-0.15 I`, and validate a dyadic preconditioner `W_L` through

```text
||I-W_L^T P_L W_L||2
  <= sqrt(||.||1 ||.||infinity) < 1.
```

The floating Cholesky factor is only a candidate witness. Neither the frozen
FFT Hessian nor its eigenvalues are proof inputs.

## Finite low--collar cross

At the finite rho12 surrogate, triad support gives

```text
low:    |k|<12,
collar: 12<=|k|<24,
beyond: |k|>=24 has zero low coupling.
```

The rho24 container has `115492` real coordinates, split into `14244` low and
`101248` collar coordinates. The exact cross block of `A=-H` is

```text
A_LT = -4(D2S_LT/S - DS_L tensor DS_T/S^2).
```

The `e` and `D` cross terms vanish by support. The `DS` rank-one contribution
must remain. It could be discarded only by removing the entire positive
rank-one quadratic form and recertifying the altered low block.

The fixed-coordinate 40-step power scout gives the lower estimate

```text
0.05274460177541757.
```

It is not an upper bound. The directed target is

```text
beta(v12) = ||A_LT|| <= 0.15.
```

Construct the collar in blocks and certify

```text
0.15^2 I - A_LT A_LT^T > 0
```

on the `14240` free low coordinates with the same independently checked
preconditioned-residual test. A dense cross matrix would require about
`10.74 GiB`; the `14240`-square Gram matrix requires about `1.51 GiB`.

## Directed analytic tail

For `t` supported on `|k|>=12`, `De[t]=DD[t]=0` and

```text
-H[t,t] >= cT ||t||X^2,
cT = 6/D + 3/(e 12^2) - 8 M_v/(S 12^2),
M_v = ||grad v||_(L-infinity,op) + 2||curl v||_infinity.
```

The floating rho12 value is `cT=1.0651251324742954`; dropping the favorable
energy term gives `1.0476883123733538`. The B168 implementation will not reuse
the B166 engineering FFT allowance.

A direct fixed-point `24^3` trigonometric scan is sufficient and avoids an
FFT implementation theorem. The floating Frobenius reconnaissance gives

```text
sampled ||grad v||F          about 0.15481,
sampled ||curl v||2          about 0.18768,
sampled M_F                  0.5301632459,
nearest-grid allowance       0.5183266024,
sample plus allowance        1.0484898483.
```

The promoted rational gates are

```text
max_grid ||grad v||F <= 39/250,
max_grid ||curl v||2 <= 189/1000,
a2 <= 191/250.
```

Together with `sqrt(3)<1733/1000` and `pi<355/113`, they imply

```text
M_F <= 47638013/45200000 = 1.0539383407079645,
```

leaving exact margin about `0.02212` below `1.07606`. The scan will parse the
JSON floats as exact dyadics, enclose the algebraic transverse bases and
inverse square-root volume, round physical coefficients to checked fixed-point
integers, and evaluate phases by `dot(k,j) mod 24`. The 24th roots come from
exact enclosures of `(sqrt(6)+sqrt(2))/4` and
`(sqrt(6)-sqrt(2))/4`. Exact integer accumulation and final squared rational
comparisons replace butterfly roundoff entirely. An N32 scan is an independent
refinement, not a premise of the N24 certificate.

After directed enclosures of `D,S,e`, the deliberately coarse proof target is

```text
cT >= 0.44.
```

The current floats with the exact rational multiplier upper give
`cT about 0.4507667662`; the strict `0.44` target reserves the remaining
invariant-arithmetic margin.

## Center transfer and Schur margin

The B167 NumPy-operational distance is `1.904835335401832e-9`. A theorem
cannot silently identify that rounded normalization with the exact field
defined by the frozen binary64 dyadics. Normalize both the rho32 center and
the rho12 truncation algebraically. Preliminary exact reconstruction gives
`1.9048353354017896e-9`. A stable exact squared-distance formula supports the
conservative target

```text
epsilon = ||v32-v12||X < 381/200000000000 = 1.905e-9.
```

The coarse rational cubic constant is `Ccub=143/500`. Direct interval
subtraction of nearby cubes loses the usable margin. Evaluate the stretching
loss with the stable identity

```text
3 D r + 3 sqrt(D) r^2 + r^3.
```

Under the conservative invariant gates

```text
1.194789 <= e <= 1.194791,
3.332931 <= D <= 3.332934,
0.042836 <= S <= 0.042837,
```

the promoted directed targets are

```text
K3(epsilon) < 2439000,
eta < 93/20000 = 0.00465.
```

With the directed targets

```text
cL = 0.15,
beta = 0.15,
cT = 0.44,
```

the rho12 block comparison has

```text
cL cT-beta^2 = 0.0435,
mu12 = 0.0863735395497493.
```

Subtract the full-operator transfer exactly once:

```text
c0 = mu12-eta > 0.0817.
```

Subtracting `eta` from every block and then again from `mu12` would double
count the same perturbation.

## Restricted radii calculation

Coercivity on the fixed Hilbert slice gives the exact Lax--Milgram inverse
bound `aF<=1/c0`. Because the affine center is rho32, the relevant B166
floating residual is

```text
delta32 = 8.71435486671344e-13.
```

The directed proof must recompute the restricted residual at the exactly
algebraically normalized rho32 field. B166's floating FFT report is not an
outward enclosure and cannot be imported as proof input. The floating number
is only for sizing.

the planning values are

```text
aF                  < 12.24,
Y                   1.0662708326e-11,
Z2                  2.9842077067e7,
1-2YZ2              0.99936360527,
r_minus             1.0664405289e-11.
```

The radii polynomial retains the factor `1/2`:

```text
p(r)=Y+(1/2)Z2(r)r^2-r,
r_minus=2Y/(1+sqrt(1-2YZ2)).
```

Every input, including the full restricted dual residual, must be enclosed
outward. The small floating radius does not substitute for that enclosure.

## Forced bootstrap and Ward recovery

Restricted stationarity for a real, mean-zero, divergence-free root
`w in H2` yields

```text
D log Theta(w) = B' lambda  in X*,
```

where `B'` is the Banach-space dual map, not an unidentified `X`-Riesz vector.
This is not full stationarity. Require `e(w),D(w)>0` and `S(w)!=0` on the
certified ball. Before differentiating the translation orbit, prove the
following forced version of the existing regularity lemma.

```text
w in H2, D log Theta(w)=ell in X*, and ell in E*  ==>  w in H3,

||Lambda w||E <= (D/6) [
    4 C_S(w)/|S| + 3 sqrt(2e)/e + ||ell||E*
],

C_S(w)=2||curl w||L4 ||grad w||L4 + ||curl w||L4^2.
```

The forcing consists of four unit-mode coordinate covectors. Each has `X*`
norm one and `E*` norm one, so

```text
||B' lambda||E* = |lambda|2.
```

The bootstrap does not presume a Ward estimate: the restricted equation also
gives the purely `H2` bound

```text
|lambda|2 <= ||D log Theta(w)||X*
  <= 4 C_S(w)/|S| + 3 sqrt(2e)/e + 6/sqrt(D).
```

Only after the bootstrap is the translation orbit `C1` into `H2`, making the
amplitude and translation Ward identities legitimate. They give

```text
(B Gamma_raw(w))^T lambda = 0.
```

For the selected unit modes,

```text
||B(Gamma_raw(w)-Gamma_raw(v12))||2
  <= sqrt(2)||w-v12||X
  <= sqrt(2)(epsilon+r_cert).
```

The floating center singular value `0.5607118424` exceeds the planning loss by
many orders of magnitude. The directed Ward acceptance condition is

```text
sigma_min_lower(B Gamma_raw(v12)) > sqrt(2)(epsilon+r_cert).
```

Here `r_cert`, not the floating small root, is the certified root-correction
radius. A directed `4x4` determinant or singular-value bound will then force
`lambda=0`. Using the full-stationarity bootstrap before eliminating `lambda`
would be circular and is forbidden.

## Promotion checklist

Promotion requires all of the following:

1. exact support ordering, four coordinate borders, canonical center bytes,
   and source/environment digests;
2. independently assembled directed low entries and `cL>=0.15`;
3. directed finite collar Gram certificate proving `beta<=0.15`, including
   the `DS` rank-one cross;
4. source-closed fixed-point N24 multiplier and strict directed `cT>=0.44`;
5. exact algebraic normalization of both centers, directed `v32-v12`
   distance, and nonzero-radius `K3` transfer;
6. directed complete residual and corrected radii polynomial;
7. the forced `H2`-to-`H3` lemma with an `E*` forcing bound;
8. directed raw Ward matrix, `sqrt(2)(epsilon+r_cert)` perturbation, and
   multiplier elimination; and
9. independent hostile replay with false-proof mutation tests.

Passing these gates would prove existence of one full stationary shape near
the candidate and coercivity on one fixed local slice. Local maximality on the
true symmetry quotient needs a further comparison, global maximality needs a
separate variational theorem, and neither conclusion by itself controls all
Navier--Stokes trajectories or resolves the Clay problem.

# The Euclidean threshold by a translated seam

## Scope and result

This note closes the upper-threshold question left conditional in
[euclidean-profile-threshold-reduction.md](euclidean-profile-threshold-reduction.md). The proof
does not require a profile decomposition. It removes the low frequencies, cuts the remaining
field across a slowly varying translated seam, applies the sharp Euclidean inequality to the
resulting compact solenoidal field, and averages the seam position.

Let

```text
A = C_R3^(1/4),       a = (C_R3/8)^(1/4)=A 2^(-3/4),         (1)
```

where `C_R3` is the finite positive Euclidean constant defined in the preceding note.

### Theorem 1: normalized expanding-torus bound

Let `ell_n->infinity`. On `T_(ell_n)^3`, let `V_n` be real, mean-zero, divergence-free `H2`
fields satisfying

```text
e(V_n)=(1/2)||curl V_n||_2^2 <= 1/2,
D(V_n)=||grad curl V_n||_2^2 <= 1.                            (2)
```

Then

```text
limsup_(n->infinity) |S(V_n)| <= A 2^(-3/4).                 (3)
```

More quantitatively, for all sufficiently large `ell`, every field satisfying (2) obeys

```text
|S(V)| <= A 2^(-3/4)+C ell^(-1/4),                           (4)
```

where `C` is independent of `ell` and of `V`.

### Corollary 2: the exact periodic ultraviolet threshold

For the periodic cap envelope in the preceding note,

```text
lim_(d->infinity) Phi_T(d)=C_R3/8,                            (5)
```

and, for all sufficiently large `d`,

```text
M_T(d) <= a d^(3/4)+C_L d^(5/8).                             (6)
```

The remainder in (6) is subleading but grows. In particular, this theorem does not give an
`O(1)` defect and does not prove the exact lower-order inequality considered in Proposition 3 of
the preceding note.

## Torus and Fourier conventions

Write

```text
Q_ell=(-ell/2,ell/2)^3,       T_ell^3=R3/(ell Z3),
xi_m=(2pi/ell)m,               m in Z3.                       (7)
```

The zero Fourier coefficient of every velocity below is zero. The Fourier multiplier of
`-Delta` is `|xi_m|^2`. If `Omega=curl V`, divergence freedom gives, at every nonzero mode,

```text
Omega_hat=i xi cross V_hat,
V_hat=i xi cross Omega_hat/|xi|^2.                            (8)
```

Indeed, `i xi cross (i xi cross V)=-xi cross (xi cross V)=|xi|^2V` when `xi dot V=0`.
Thus every first derivative of `V` is a zero-order Riesz transform of `Omega`.

The estimates used below have constants uniformly in the sidelength `ell`.

1. For a mean-zero periodic scalar or vector field,

   ```text
   ||f||_6 <= C||grad f||_2.                                  (9)
   ```

   Under `x=ell y`, both sides of (9) acquire the same factor `ell^(1/2)`; the unit-torus
   mean-zero Sobolev inequality therefore gives one constant for every `ell`.
2. Periodic Riesz transforms are bounded on `L^p`, `1<p<infinity`, with constants independent of
   `ell`. After the same rescaling, their nonzero Fourier symbols are the usual homogeneous
   symbols evaluated at integer modes.
3. Smooth multiplier families satisfying uniform Mikhlin derivative bounds have uniform periodic
   `L^p` bounds. This follows by the periodic Mikhlin theorem, or equivalently by transference
   after scaling to the unit torus. It applies to every smooth multiplier introduced below.

These facts will be called the uniform Sobolev/Mikhlin/Calderon--Zygmund estimates.

## The smooth low-frequency split

Choose a real even function

```text
rho in C_c^infinity(R3),       0<=rho<=1,
rho(xi)=1 for |xi|<=1,         rho(xi)=0 for |xi|>=2.         (10)
```

For `0<eta<=1`, define the periodic multiplier

```text
(P_lo f)_hat(xi)=rho(xi/eta) f_hat(xi),
L=P_lo V,       H=(I-P_lo)V,
Omega_lo=P_lo Omega,       Omega_h=(I-P_lo)Omega.             (11)
```

The cutoff in (10) is smooth: a sharp radial Fourier cutoff is not used. Such a sharp ball
multiplier does not have the uniform `L^3` multiplier bound needed in the proof.

Parseval and the support in (10) give

```text
||Omega_lo||_2 <= 1,       ||grad Omega_lo||_2 <= 2eta.       (12)
```

Interpolation between `L2` and (9) yields

```text
||Omega_lo||_3
 <= ||Omega_lo||_2^(1/2)||Omega_lo||_6^(1/2)
 <= C eta^(1/2).                                             (13)
```

Equation (8) and the uniform Riesz bound then give

```text
||grad L||_3 <= C||Omega_lo||_3 <= C eta^(1/2).               (14)
```

The same estimates without the low-frequency gain show

```text
||Omega||_3+||Omega_h||_3+||grad V||_3+||grad H||_3 <= C.     (15)
```

For vector fields `X,Y,Z`, abbreviate

```text
T(X,Y,Z)=integral X_i Y_j partial_j Z_i dx.                   (16)
```

Holder gives `|T(X,Y,Z)|<=||X||_3||Y||_3||grad Z||_3`. Since

```text
S(V)-S(H)
 = T(Omega_lo,Omega,V)
   +T(Omega_h,Omega_lo,V)
   +T(Omega_h,Omega_h,L),                                    (17)
```

equations (13)--(15) prove the uniform low-frequency estimate

```text
|S(V)-S(H)| <= C eta^(1/2).                                  (18)
```

## The high-frequency vector potential

Set the zero Fourier coefficient to zero and define

```text
B_h=(-Delta)^(-1)Omega_h.                                    (19)
```

The multipliers commute with curl. Because `Omega_h=curl H` and `div H=0`,

```text
curl B_h
 = (-Delta)^(-1)curl curl H
 = (-Delta)^(-1)(-Delta H)
 = H.                                                        (20)
```

Thus the vector-potential identity has the sign

```text
curl B_h=H.                                                   (21)
```

The high multiplier vanishes for `|xi|<=eta`. Parseval gives the `L2` bounds

```text
||B_h||_2 <= C eta^(-2),
||grad B_h||_2 <= C eta^(-1),
||grad^2 B_h||_2 <= C,
||grad^3 B_h||_2 <= C.                                       (22)
```

The last line uses `||grad Omega_h||_2<=||grad Omega||_2<=1`. Uniform smooth
Mikhlin estimates and (15) also give precisely the `L3` bounds needed later:

```text
||B_h||_3 <= C eta^(-2),
||grad B_h||_3+||H||_3 <= C eta^(-1),
||grad^2 B_h||_3+||grad H||_3 <= C.                          (23)
```

All constants in (22)--(23) are independent of `ell`, the field, and the translation used below.

## An almost-full-cell cutoff

Fix `1<R<ell/4`. There is a scalar `chi=chi_(ell,R) in C_c^infinity(Q_ell)` such that

```text
0<=chi<=1,
chi=1 when dist(y,partial Q_ell)>=R,
||grad^j chi||_infinity <= C_j R^(-j),       j=1,2,3.        (24)
```

For example, take the product of one-dimensional smooth cutoffs at the six faces. The cutoff must
occupy almost the entire cell. A bump whose diameter is only `R` would have averaged cubic mass
of order `(R/ell)^3`; dividing by that mass would destroy the estimate.

For `z in T_ell^3`, lift the translated periodic fields to `Q_ell` by

```text
H_z(y)=H(y+z),       B_z(y)=B_h(y+z),       Omega_(h,z)(y)=Omega_h(y+z),
```

and set, after extending by zero outside `Q_ell`,

```text
W_z=curl(chi B_z).                                           (25)
```

Because `chi` is compactly supported strictly inside the cell, (25) is an `H2(R3)` field with
compact support. It is real and divergence-free. No boundary trace or periodic gluing term is
created by the zero extension.

## Every localization error

Write `Xi_z=curl W_z`. From (21) and the product rule,

```text
W_z = chi H_z + grad chi cross B_z,                           (26)

Xi_z-chi Omega_(h,z)
 = grad chi cross H_z + curl(grad chi cross B_z),             (27)

grad W_z-chi grad H_z
 = (grad chi) tensor H_z + grad(grad chi cross B_z).          (28)
```

Equations (22)--(24) show, uniformly in `z`,

```text
||Xi_z-chi Omega_(h,z)||_2 <= C delta_e,
delta_e = (R eta)^(-1)+(R eta)^(-2).                          (29)
```

Differentiating (27) once produces only the following three orders: one cutoff derivative times
`Omega_h` or `grad^2 B_h`, two cutoff derivatives times `H` or `grad B_h`, and three cutoff
derivatives times `B_h`. Hence

```text
||grad Xi_z-chi grad Omega_(h,z)||_2 <= C delta_D,
delta_D = R^(-1)+R^(-2)eta^(-1)+R^(-3)eta^(-2).              (30)
```

The `L3` versions of (27)--(28), using (23), are

```text
||Xi_z-chi Omega_(h,z)||_3
 +||grad W_z-chi grad H_z||_3 <= C delta_S,
delta_S = (R eta)^(-1)+(R eta)^(-2).                          (31)
```

These are all the cutoff errors used in the proof. In particular, (29)--(30) and (2) imply

```text
[2e_R(W_z)]^(1/2) <= 1+C delta_e,
[D_R(W_z)]^(1/2) <= 1+C delta_D.                             (32)
```

Let

```text
s_h(y)=Omega_(h,i)(y) Omega_(h,j)(y) partial_j H_i(y).        (33)
```

Insert (27)--(28) into the three factors defining `S_R(W_z)`. The leading term is
`chi^3 s_h(y+z)`. Every other term contains at least one of the two errors in (31), while all
leading factors are uniformly bounded in `L3` by (15). For `R eta>=2`, Holder therefore gives

```text
|S_R(W_z)-integral_(Q_ell) chi(y)^3 s_h(y+z)dy|
 <= C delta_S.                                               (34)
```

This also accounts for terms containing two or three localization errors: when `delta_S<=C`,
their quadratic and cubic powers are bounded by a constant times `delta_S`.

## Why the Euclidean sharp inequality applies

The definition of `C_R3` initially uses compactly supported smooth solenoidal fields. The field
in (25) is only `H2`, so the extension requires justification.

Put `A_z=chi B_z`. Then `A_z in H3(R3)` has compact support and `W_z=curl A_z`. Let `A_(z,m)` be
standard compactly supported smooth mollifications converging to `A_z` in `H3`, and put

```text
W_(z,m)=curl A_(z,m).                                        (35)
```

Every `W_(z,m)` is compactly supported, smooth, and divergence-free, and it converges to `W_z`
strongly in `H2`. Consequently `e_R` and `D_R` converge. Strong `H2` convergence makes first
derivatives converge in `L3` by interpolation between `L2` and `L6`, so the cubic `S_R` also
converges. Passing the Euclidean inequality to the limit gives

```text
|S_R(W_z)| <= A e_R(W_z)^(3/4)D_R(W_z)^(3/4).                (36)
```

Combining (32) and (36), uniformly in `z`, yields

```text
|S_R(W_z)|
 <= A 2^(-3/4)(1+C delta_e)^(3/2)(1+C delta_D)^(3/2).        (37)
```

## Translation averaging

Use normalized Haar measure `ell^(-3)dz` on `T_ell^3`, and define

```text
m_3 = ell^(-3) integral_(Q_ell) chi^3 dy.                    (38)
```

The region where `chi=1` contains a cube of side `ell-2R`, while `0<=chi<=1`. Therefore

```text
(1-2R/ell)^3 <= m_3 <= 1.                                   (39)
```

Fubini and periodic translation invariance give the exact identity

```text
average_z integral_(Q_ell) chi(y)^3 s_h(y+z)dy
 = m_3 S(H).                                                 (40)
```

Average (34), use (37), and take the absolute value only after averaging. This gives

```text
m_3 |S(H)|
 <= A 2^(-3/4)(1+C delta_e)^(3/2)(1+C delta_D)^(3/2)
    +C delta_S.                                              (41)
```

The direction in (39) is essential: `m_3` tends upward to one when `R/ell->0`. For sufficiently
small `R/ell`, divide (41) by `m_3`, use (18), and absorb products of small errors. The result is

```text
|S(V)|
 <= A 2^(-3/4)
    +C[eta^(1/2)+R/ell
       +(R eta)^(-1)+(R eta)^(-2)
       +R^(-1)+R^(-2)eta^(-1)+R^(-3)eta^(-2)].               (42)
```

No selection of a favorable translation is required; averaging the signed leading term and
bounding the average absolute Euclidean stretching is sufficient.

## Optimizing the parameters

Choose

```text
eta=ell^(-1/2),       R=ell^(3/4).                            (43)
```

Then `eta->0`, `R->infinity`, `R/ell->0`, and `R eta->infinity`. In the order displayed in (42),
the seven error terms have powers

```text
ell^(-1/4), ell^(-1/4), ell^(-1/4), ell^(-1/2),
ell^(-3/4), ell^(-1), ell^(-5/4).                            (44)
```

Thus (42) becomes

```text
|S(V)| <= A 2^(-3/4)+C ell^(-1/4),                           (45)
```

which proves Theorem 1.

## Returning to the fixed torus envelope

Let `v_d` be a cap maximizer on `T_L^3` for a sufficiently large `d`. The preceding envelope
theorem gives

```text
e_T(v_d)=1/2,       D_T(v_d)=d,       S_T(v_d)=M_T(d).        (46)
```

Put `lambda=sqrt(d)`, `ell=lambda L`, and on `T_ell^3` set

```text
V_d(y)=lambda^(-1/2)v_d(y/lambda).                            (47)
```

The exact scaling identities are

```text
e(V_d)=1/2,
D(V_d)=1,
S(V_d)=d^(-3/4)M_T(d).                                       (48)
```

Apply (45), multiply by `d^(3/4)`, and use
`ell^(-1/4)=L^(-1/4)d^(-1/8)`. After absorbing `L^(-1/4)` into `C_L`,

```text
M_T(d) <= a d^(3/4)+C_L d^(5/8),                             (49)
```

which is (6). Dividing by `d^(3/4)` and raising to the fourth power gives

```text
limsup_(d->infinity) Phi_T(d) <= a^4=C_R3/8.                 (50)
```

Proposition 2 of the preceding note already proves the matching concentrating-bubble bound

```text
liminf_(d->infinity) Phi_T(d) >= C_R3/8.                     (51)
```

Equations (50)--(51) prove the exact limit (5).

## Boundaries

The translated-seam argument proves a sharp ultraviolet limit and an `O(d^(5/8))` upper defect.
It does not prove an `O(1)` bounded defect, attainment of the envelope at a finite cap, or any
Euler--Lagrange conclusion. In particular, it does not prove full stationarity, does not control
Navier--Stokes dynamics, does not prove global regularity, and does not solve the Clay Millennium
problem.

# A fixed three-dimensional center and its finite-center H2 commutator

## Exact result and boundary

Retain the physical B46 datum with `lambda=20`, `rho=61`, `L=2197`, and `q=4L`. Add the Hermitian
shear with fixed amplitude `A=1` at the modes `+-(0,0,1)` and polarization `(1,0,0)`. This
amplitude is an ordinary rational number independent of the symbolic B53 stability radius.

The resulting datum has 22 occupied modes. Exact weighted support enumeration in the physical norm

```text
R_L(f)=||(I-Delta/L^2)f||_2
```

proves

```text
dist_RL(u_*, union_P X_P)^2/R_L(u_*)^2 >10^(-14).          (1)
```

Here `X_P` ranges over every rotated planar Fourier-support subspace. The relative distance greater than `10^-7` is exact. Direct complete convolution gives 40 mixed modes between the
full planar B46 datum and the shear. The center is genuinely three-dimensional in both support and
dynamics.

For completeness, an energy-maximizing support plane may be taken through two noncollinear
occupied modes. A plane containing only one occupied mode line can be rotated through a second
occupied line and thereby capture strictly more positive weighted energy. Enumerating the normals
of occupied-mode pairs therefore covers every maximizer used in (1).

At launch the four diagnostic numerators obey

```text
T(0)=F_q(0)=G(0)=H_gamma(0)=0.                             (2)
```

The fixed shear destroys the double launch zero of the planar B46 orbit. Exact differentiation in
scaled time gives

```text
T_s(0)>0,       (F_q)_s(0)>0,       G_s(0)>0,
(H_gamma)_s(0)>0.                                          (3)
```

The executable certificate reconstructs these values from the literal Fourier fields and locks
their exact rational strings by SHA-256. In particular, (3) gives a punctured short positive phase
for the unique local strong solution. It does not give a prescribed residence length.

The second result is a cutoff-uniform finite-center `H^2` mixing lemma. It removes the artificial
square of the large center coefficient that blocked the first generic estimate. The lemma applies
to any finite real divergence-free center, not only to `u_*`.

## The curl-polarized shortcut is false

Scale the velocity by `v=u/L`, set

```text
H=-Delta/L^2,            B=I+H,
Q(a,b)=-(1/L) P(a dot grad b).                              (4)
```

For a single field, the repository identity

```text
(1/L) P(v cross curl v)=Q(v,v)                             (5)
```

holds because the omitted term is a gradient. The complete linearization may therefore be written
in the advective polarization `Q(p,e)+Q(e,p)`.

It is false to declare an individual curl-polarized term `P(p cross curl e)` skew. The executable
counterexample takes `L=2`, a center mode `(1,0,0)`, and error modes `(0,1,0)` and `(1,1,0)` with
the recorded transverse phases. Exact Fourier reconstruction gives

```text
<B P(p cross curl e),B e>=9/2,
<  P(p cross curl e),  e>=2.                               (6)
```

The valid cancellation occurs only after using the advective polarization in (4).

## Transport commutator and the noncancelling stretching term

Let `p` be finite, real, and divergence-free. For its mode `m` define

```text
h_m=|m|_2^2/L^2,       rho_m=|m|_1/L,       b_m=1+h_m,
|p_m|_box=sum_j(|Re p_(m,j)|+|Im p_(m,j)|).                (7)
```

The exact rational center moment is

```text
C_mix[p]=sum_m |p_m|_box
          *(h_m/2+2rho_m+2rho_m b_m).                      (8)
```

For every real divergence-free Galerkin error `e`,

```text
|Re <B e,B{Q(p,e)+Q(e,p)}>|
 <=C_mix[p] ||B e||_2^2.                                   (9)
```

To prove (9), commute `B` through the first transport term:

```text
<B e,BQ(p,e)>
=<B e,Q(p,B e)>+<B e,[B,Q(p,.)]e>.                         (10)
```

The first term on the right vanishes by `div p=0`. At output mode `k=m+n`, the remaining symbol
obeys

```text
(|n|_2/L)*|b_(m+n)-b_n|/b_n
 <=h_m/2+2rho_m.                                           (11)
```

Indeed, `b_(m+n)-b_n=h_m+2m dot n/L^2`, while
`r/(1+r^2)<=1/2` and `r^2/(1+r^2)<=1`. Shift Cauchy--Schwarz in `n` then gives the first two terms
of (8).

The transport commutator is essential, and the stretching term does not cancel. For `Q(e,p)`, the derivative lands on the known center mode,
and

```text
b_(m+n)/b_n<=2b_m.                                         (12)
```

This gives the final `2rho_m b_m` term in (8). Leray projection has norm one. Equations
(10)--(12) prove (9) with the center coefficient entering linearly and with no dissipation loss.

For a finite Taylor center `p_6(s)=sum_(j=0)^6 p_j s^j`, replace `|p_m|_box` in (8) by

```text
pi_bar_m(S)=sum_(j=0)^6 |(p_j)_m|_box S^j.                 (13)
```

This is an exact rational oracle for `sup_[0,S] C_mix[p_6(s)]`.

## Small-error bootstrap and the remaining computation

Put `e=v-p_6`,

```text
Y=||B e||_2,                Z=||H^(1/2)B e||_2,
r_6=p_(6,s)+Hp_6-Q(p_6,p_6),       D=||B r_6||_2.          (14)
```

The generic B53 product estimate is now used only for the quadratic error:

```text
|<B e,BQ(e,e)>|<=C_N Y^2 sqrt(Y^2+Z^2),
C_N=5*582583/2.                                               (15)
```

Under `Y<=1/(4C_N)`, the right side of (15) is at most `Y^2/4+Z^2/8`. Combining (9), (14), and
(15) gives

```text
(1/2)(Y^2)'+(7/8)Z^2
 <=(C_mix[p_6]+1/4)Y^2+D Y.                                (16)
```

The exact bootstrap threshold is

```text
1/(4C_N)=1/5825830.                                         (17)
```

If `C_*` bounds (13), `a=C_*+1/4`, `aS<1`, and `D(s)<=K_R s^6`, the rational sufficient condition

```text
[Y(0)+K_R S^7/7]/(1-aS) <1/5825830                         (18)
```

closes (16). The estimate is uniform in the Galerkin cutoff; compactness, lower semicontinuity,
local `H^2` uniqueness, and the continuation alternative then produce the strong solution through
`S`. Division at `Y(0)=0` is justified first for `Y_epsilon=sqrt(Y^2+epsilon^2)` and then by
letting `epsilon` decrease to zero. For every cutoff containing the support of `p_6`, the Galerkin
error sees the projected residual `-P_N r_6`; the projection can only decrease `D`, and it drops
from the divergence-free energy pairing. The uniform `L^infinity_s H^2` and `L^2_s H^3` bounds
then give the stated compactness passage.

The sixth-order residual inequality remains open: the exact `p_6`, `C_*`, `K_R`, and full
three-dimensional diagnostic transfer have not yet been certified against (18). A cubic exact
scout at `A=1` has the desired separated signs, but it is not promoted because its remainder is
too large for the diagnostic margin. This is not a `Gamma=1` theorem, not a persistence or
arbitrary-data continuation theorem, and not a singularity or blowup theorem. It proves no global
regularity result and does not solve the Clay problem.

In particular, it proves no global regularity and is not a `Gamma=1` theorem.

The executable evidence is
[test_b46_fixed_center_h2_commutator.py](../tests/test_b46_fixed_center_h2_commutator.py).

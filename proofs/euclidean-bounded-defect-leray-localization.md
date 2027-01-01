# The sharp periodic lower-order inequality by averaged Leray localization

## Scope and result

This note strengthens the exact ultraviolet limit proved in
[euclidean-threshold-translated-cutoff.md](euclidean-threshold-translated-cutoff.md). The earlier
translated-seam proof gives the correct leading constant but an unbounded `O(d^(5/8))` cap
defect. Here the velocity is not cut through a vector potential. Instead, the vorticity is cut in
one Euclidean chart and then projected by the Euclidean Leray projector. Translation averaging
preserves the exact critical cutoff mass, and the first-order Fourier commutator vanishes. The
remaining error has precisely the scale of the lower-order term.

Use the Euclidean constant and its periodic normalization

```text
A = C_R3^(1/4),       a = (C_R3/8)^(1/4)=A 2^(-3/4).         (1)
```

### Theorem 1: sharp periodic lower-order inequality

There is a dimensionless constant `B_*<infinity` such that, for every `ell>0` and every real
mean-zero divergence-free `V in H2(T_ell^3)`, one has

```text
|S_T(V)|
 <= A e_T(V)^(3/4)D_T(V)^(3/4)
    +B_* ell^(-3/2)e_T(V)^(3/2).                            (2)
```

Consequently, on the fixed torus `T_L^3`, the cap envelope from
[euclidean-profile-threshold-reduction.md](euclidean-profile-threshold-reduction.md) satisfies

```text
M_T(d) <= a d^(3/4)+2^(-3/2)B_* L^(-3/2),                  (3)

sup_(d>=kappa_0^2) [M_T(d)-a d^(3/4)] < infinity.           (4)
```

Thus the bounded-defect alternative and, equivalently, the exact periodic inequality with an
`e_T^(3/2)` lower-order term are true. The proof does not assert that the bound is attained, does
not classify Euclidean extremizers, and makes no stationary or dynamical conclusion.

For completeness, the exact equivalence and its constants are as follows. On `T_L^3`, suppose

```text
|S_T(V)|
 <= A e_T(V)^(3/4)D_T(V)^(3/4)+B_L e_T(V)^(3/2).           (4a)
```

Applying this to a cap maximizer with `e_T=1/2` gives

```text
sup_d [M_T(d)-a d^(3/4)] <= 2^(-3/2)B_L.                   (4b)
```

Conversely, let

```text
K_L=max(0,sup_d [M_T(d)-a d^(3/4)]).
```

For nonzero `V`, put `U=V/sqrt(2e_T(V))`. Then `e_T(U)=1/2`,
`d=D_T(V)/[2e_T(V)]`, and both `U` and `-U` are feasible at cap `d`. Hence

```text
|S_T(U)|<=M_T(d)<=a d^(3/4)+K_L.
```

Multiplication by `[2e_T(V)]^(3/2)` recovers (4a) with the exact converse coefficient

```text
B_L=2^(3/2)K_L.                                             (4c)
```

The zero-enstrophy field is zero by mean zero and Poincare. Thus (4a) and finite bounded defect
are equivalent, not merely asymptotically related. The theorem below supplies the explicit choice
`B_L=B_*L^(-3/2)`.

## Why the preceding three-error method cannot prove this rate

The three dominant positive errors in the translated-seam proof are

```text
x=eta^(1/2),       y=R/ell,       z=(R eta)^(-1).            (5)
```

They obey `x^2 y z=ell^(-1)`. Therefore

```text
x+y+z
 >= x+2(yz)^(1/2)
 = x+2ell^(-1/2)x^(-1)
 >= 2sqrt(2) ell^(-1/4).                                   (6)
```

The last minimum occurs at

```text
x=sqrt(2)ell^(-1/4),       y=z=2^(-1/2)ell^(-1/4).          (7)
```

Only the exponent matters here: no choice of the two old parameters can improve their combined
upper bound beyond `ell^(-1/4)`. After `ell=L sqrt(d)`, bounded cap defect instead requires the
normalized error `O(ell^(-3/2))`. The proof below replaces all three terms rather than
reoptimizing them.

## Conventions and the Euclidean inequality on `H2`

Write

```text
Q_ell=(-ell/2,ell/2)^3,       T_ell^3=R3/(ell Z3),
q_k=(2pi/ell)k,               k in Z3.                       (8)
```

For `Omega=curl V`, use

```text
e_T(V)=(1/2)||Omega||_2^2,
D_T(V)=||grad Omega||_2^2,
S_T(V)=integral_(T_ell^3) Omega_i Omega_j partial_j V_i.    (9)
```

The mean of `Omega` is zero because it is a periodic curl. The Fourier coefficients and Euclidean
transform are

```text
Omega_k=ell^(-3) integral_(Q_ell) exp(-i q_k dot x)Omega(x)dx,

f_hat(xi)=integral_R3 exp(-i x dot xi)f(x)dx,
f(x)=(2pi)^(-3)integral_R3 exp(i x dot xi)f_hat(xi)dx.       (10)
```

Thus

```text
||Omega||_2^2=ell^3 sum_k |Omega_k|^2,
||f||_2^2=(2pi)^(-3)integral_R3 |f_hat(xi)|^2 dxi.          (11)
```

For `xi!=0`, let

```text
P_ab(xi)=delta_ab-xi_a xi_b/|xi|^2                          (12)
```

be the Euclidean Leray symbol, and set `P(0)=0`. If `Xi` is divergence-free, its Biot--Savart
velocity `W=curl(-Delta)^(-1)Xi` has

```text
W_hat_i(xi)=i epsilon_(iab) xi_a Xi_hat_b(xi)/|xi|^2,

(partial_j W_i)_hat=G_(ijb)(xi)Xi_hat_b,
G_(ijb)(xi)=-xi_j epsilon_(iab)xi_a/|xi|^2.                 (13)
```

Set `G(0)=0`. Both `P` and `G` are bounded, degree-zero, and smooth away from zero.

The definition of `C_R3` initially gives, for compactly supported smooth solenoidal `W`,

```text
|S_R(W)| <= A e_R(W)^(3/4)D_R(W)^(3/4).                    (14)
```

We will use (14) for a noncompact `H2` velocity. Here is the required extension, including the
density argument. If `W in H2(R3;R3)` is divergence-free, approximate `W_hat` in the weighted
`L2((1+|xi|^2)^2 dxi)` norm by smooth compactly supported vector functions whose supports avoid
zero. Symmetrize them under `g(-xi)=conjugate(g(xi))`, then apply the even real multiplier `P(xi)`.
This preserves convergence, reality, and makes the approximants transverse. Their inverse
transforms `W_n` are real Schwartz divergence-free fields. Define the Schwartz vector potentials

```text
(A_n)_hat(xi)=i xi cross (W_n)_hat(xi)/|xi|^2.              (15)
```

The frequency supports avoid zero, so `A_n` is Schwartz, belongs to `H3`, and
`curl A_n=W_n`. For a standard spatial cutoff `theta_R` tending to one, put

```text
W_(n,R)=curl(theta_R A_n).                                  (16)
```

Then `W_(n,R)` is compactly supported, smooth, and divergence-free. Schwartz decay and the product
rule give `theta_R A_n -> A_n` in `H3`, hence `W_(n,R)->W_n` in `H2`. A diagonal sequence proves

```text
C_(c,sigma)^infinity(R3) is dense in H_sigma^2(R3).         (17)
```

Strong `H2` convergence gives strong `H1` convergence of both `curl W` and `grad W`. Interpolation
between `L2` and `L6` gives strong `L3` convergence, so the cubic stretching integral is
continuous. Therefore (14) holds for every divergence-free `W in H2(R3)`.

## Projected vorticity packets

Fix once and for all a nonnegative, nonzero cutoff

```text
chi_0 in C_c^infinity((-1/2,1/2)^3),
chi_ell(y)=chi_0(y/ell),
m_3=integral_((-1/2,1/2)^3) chi_0^3 dx > 0.                (18)
```

For `z in T_ell^3`, lift the translated periodic vorticity into `Q_ell`, extend the product by
zero, and define

```text
f_z(y)=chi_ell(y)Omega(y+z),
Xi_z=P_R3 f_z,
W_z=curl(-Delta)^(-1)Xi_z.                                  (19)
```

The field `f_z` is compactly supported and belongs to `H1 intersect L1`. Hence `Xi_z in H1`. At
high continuous frequencies, (13) and Leray contraction give

```text
(1+|xi|^2)^2 |(W_z)_hat(xi)|^2
 <= C |xi|^2 |(Xi_z)_hat(xi)|^2,       |xi|>=1.             (20)
```

At low frequencies, `|(f_z)_hat|<=||f_z||_1`, `P` is bounded, and

```text
integral_(|xi|<1) |xi|^(-2)d xi < infinity                 (21)
```

in three dimensions. Equations (20)--(21) show `W_z in H2(R3)`. It is real and divergence-free,
and for almost every `xi!=0`,

```text
i xi cross [(i xi cross (Xi_z)_hat)/|xi|^2]=(Xi_z)_hat,     (22)
```

because `xi dot (Xi_z)_hat=0`. Thus `curl W_z=Xi_z`; the arbitrary values of the degree-zero
multipliers at the single point `xi=0` do not affect the field. The density argument above makes
`W_z` admissible in (14), despite its noncompact Leray tail.

## Exact quadratic localization and translation-space Young bounds

Define

```text
E_z=(1/2)integral_(Q_ell) chi_ell^2 |Omega(y+z)|^2 dy,
F_z=integral_(Q_ell) chi_ell^2 |grad Omega(y+z)|^2 dy.       (23)
```

Since Leray projection is an orthogonal contraction on `L2` and commutes with derivatives,

```text
e_R(W_z)=(1/2)||Xi_z||_2^2 <= E_z,
D_R(W_z)=||grad Xi_z||_2^2 <= ||grad(chi_ell Omega_z)||_2^2. (24)
```

Expanding the last square and integrating its cross term by parts gives an exact identity:

```text
||grad(chi_ell Omega_z)||_2^2
 = integral chi_ell^2 |grad Omega_z|^2
   +integral |grad chi_ell|^2 |Omega_z|^2
   +integral chi_ell grad chi_ell dot grad|Omega_z|^2

 = F_z-integral chi_ell Delta chi_ell |Omega_z|^2.          (25)
```

Indeed,

```text
integral chi grad chi dot grad|Omega|^2
 =-integral div(chi grad chi)|Omega|^2
 =-integral (|grad chi|^2+chi Delta chi)|Omega|^2,          (26)
```

which cancels the displayed `|grad chi|^2` term. Put

```text
Q_z=-integral chi_ell Delta chi_ell |Omega_z|^2.             (27)
```

Then `D_R(W_z)<=F_z+|Q_z|`.

We now derive every volume factor in the translation estimates. Let
`d mu_ell(z)=ell^(-3)dz` be normalized Haar measure. For

```text
C_(b,g)(z)=integral_(Q_ell) b(y)g(y+z)dy,                   (28)
```

Young's inequality on the compact group with normalized Haar measure gives

```text
||C_(b,g)||_(L^(3/2)(d mu_ell))
 <= ell^(-2)||b||_(L^(3/2)(dy))||g||_(L1(dy)).              (29)
```

To see the factor, normalized convolution is `ell^(-3)C_(b,g)`, while

```text
||b||_(L^(3/2)(d mu_ell))=ell^(-2)||b||_(L^(3/2)(dy)),
||g||_(L1(d mu_ell))=ell^(-3)||g||_(L1(dy)).                (30)
```

Multiplying the normalized-convolution estimate by `ell^3` proves (29).

For `b=chi_ell^2`, scaling and (18) give

```text
||chi_ell^2||_(L^(3/2)(dy))
 =(integral chi_ell^3)^(2/3)=ell^2 m_3^(2/3).               (31)
```

Apply (29) first to `g=(1/2)|Omega|^2` and then to `g=|grad Omega|^2`. Equations
(23) and (31) yield

```text
||E||_(L^(3/2)(d mu_ell)) <= m_3^(2/3)e_T(V),
||F||_(L^(3/2)(d mu_ell)) <= m_3^(2/3)D_T(V),               (32)

average_z E_z^(3/2) <= m_3 e_T(V)^(3/2),
average_z F_z^(3/2) <= m_3 D_T(V)^(3/2).                    (33)
```

For `b=-chi_ell Delta chi_ell`,

```text
b(y)=ell^(-2)[-chi_0 Delta chi_0](y/ell),
||b||_(L^(3/2)(dy))=||chi_0 Delta chi_0||_(L^(3/2)(dx)).    (34)
```

Thus (29), (27), and `||Omega||_2^2=2e_T(V)` give

```text
||Q||_(L^(3/2)(d mu_ell)) <= C_chi ell^(-2)e_T(V),
average_z |Q_z|^(3/2) <= C_chi ell^(-3)e_T(V)^(3/2).        (35)
```

Since `(r+s)^(3/4)<=r^(3/4)+s^(3/4)` for nonnegative `r,s`, two applications
of Cauchy--Schwarz in `z` now give

```text
average_z e_R(W_z)^(3/4)D_R(W_z)^(3/4)
 <= average_z E_z^(3/4)F_z^(3/4)
    +average_z E_z^(3/4)|Q_z|^(3/4)

 <= m_3 e_T(V)^(3/4)D_T(V)^(3/4)
    +C_chi ell^(-3/2)e_T(V)^(3/2).                          (36)
```

This is the exact critical mass cancellation. Unlike the almost-full-cell argument, it produces
no `R/ell` term and does not require `m_3->1`.

## The averaged cubic Fourier kernel

We first take `Omega` to be a trigonometric polynomial. For nonzero vectors `xi,eta,zeta`, define
the trilinear tensor

```text
M(xi,eta,zeta)[u,v,w]
 =[P(xi)u]_i [P(eta)v]_j G_(ijb)(zeta)[P(zeta)w]_b.         (37)
```

Set it to zero when any argument is zero. This choice on measure-zero sets is immaterial. From
(10), (18), and (19),

```text
(f_z)_hat(xi)
 =ell^3 sum_k exp(i q_k dot z)Omega_k
       chi_0_hat(ell xi-2pi k).                              (38)
```

For three Euclidean vorticities define

```text
T_R(X,Y,Z)=integral_R3 X_i Y_j
             partial_j[curl(-Delta)^(-1)Z]_i.
```

The transform convention (10) gives the exact cubic factor

```text
T_R(X,Y,Z)
 =(2pi)^(-6)integral_(R3 x R3)
   X_hat_i(xi)Y_hat_j(eta)
   G_(ijb)(-xi-eta)Z_hat_b(-xi-eta)d xi d eta.              (39)
```

Insert (38) into (39). Normalized translation averaging kills every Fourier triple except
`k+l+m=0`. In each surviving term use

```text
p=ell xi-2pi k,       q=ell eta-2pi l,
r=-p-q=ell(-xi-eta)-2pi m.                                  (40)
```

The three packet factors contribute `ell^9`, the two frequency measures contribute `ell^(-6)`,
and the degree-zero symbols remove the remaining `ell` from their arguments. Therefore

```text
average_z S_R(W_z)
 =ell^3 sum_(k+l+m=0) K_chi(k,l,m)[Omega_k,Omega_l,Omega_m], (41)
```

where

```text
K_chi(k,l,m)[u,v,w]
 =(2pi)^(-6)integral_(R3 x R3)
   chi_0_hat(p)chi_0_hat(q)chi_0_hat(-p-q)
   M(2pi k+p,2pi l+q,2pi m-p-q)[u,v,w]dpdq.                 (42)
```

On the torus, the same conventions give

```text
S_T(V)
 =ell^3 sum_(k+l+m=0)
   M(2pi k,2pi l,2pi m)[Omega_k,Omega_l,Omega_m],           (43)
```

because `P(2pi k)Omega_k=Omega_k` for every nonzero mode.

## Zeroth order, vanishing first moments, and the second-order remainder

Put

```text
h(p,q)=chi_0_hat(p)chi_0_hat(q)chi_0_hat(-p-q).              (44)
```

Fourier inversion and the transform convention (10) give

```text
(2pi)^(-6)integral h(p,q)dpdq=integral chi_0^3=m_3.         (45)
```

The first moments vanish separately. For each coordinate `a`,

```text
(2pi)^(-6)integral p_a h(p,q)dpdq
 =-i integral (partial_a chi_0)chi_0^2
 =-(i/3)integral partial_a(chi_0^3)=0,                      (46)
```

and the same calculation holds with `q_a`. The moment of `-p_a-q_a` also vanishes. Compact
support strictly inside the unit cell supplies the zero boundary term in (46).

We next prove the uniform coefficient estimate. Let

```text
tau=min(|k|,|l|,|m|),       k+l+m=0,       k,l,m!=0.         (47)
```

Then

```text
||K_chi(k,l,m)-m_3 M(2pi k,2pi l,2pi m)||_op
 <= C_chi tau^(-2).                                         (48)
```

Indeed, put `rho=2pi tau` and split the `(p,q)` integral into

```text
I_rho={|p|+|q|<=rho/4},       O_rho=R6\I_rho.               (49)
```

On `I_rho`, all three shifted multiplier arguments have length at least `3rho/4`. Since `P` and
`G` are smooth degree-zero symbols there, the first and second derivatives of the tensor in (37)
are bounded by `C rho^(-1)` and `C rho^(-2)`, respectively. Taylor's formula at `(p,q)=(0,0)`
therefore leaves

```text
|Taylor remainder| <= C rho^(-2)(|p|+|q|)^2.               (50)
```

The function `h` is Schwartz on `R6`: at least two of `p`, `q`, and `p+q` have size comparable to
`|p|+|q|`, and every factor `chi_0_hat` is Schwartz. Thus its second moment is integrable. The
integral of the linear Taylor polynomial over all of `R6` is zero by (46). Its integral over
`I_rho` is therefore
the negative of its integral over `O_rho`. On `O_rho`, boundedness of `P,G`, the
`C rho^(-1)` first-derivative bound at the central modes, and Schwartz decay give

```text
integral_(O_rho) |h(p,q)|[1+rho^(-1)(|p|+|q|)]dpdq
 <= C_(chi,N)rho^(-N)                                      (51)
```

for every `N`. Taking `N=2` and combining (50)--(51) proves (48). This outer-region estimate also
covers points where a shifted continuous frequency approaches zero: reaching zero requires an
offset of size at least `rho`, and no derivative of `P` or `G` is taken there.

## The derivative-free `ell2` trilinear estimate

Set

```text
alpha_k=ell^(3/2)Omega_k.                                   (52)
```

Parseval gives

```text
sum_k |alpha_k|^2=||Omega||_2^2.                            (53)
```

The zero mode vanishes. By (41)--(43) and (48), the absolute cubic error is bounded by

```text
C_chi ell^(-3/2)
 sum_(k+l+m=0) min(|k|,|l|,|m|)^(-2)
 |alpha_k||alpha_l||alpha_m|.                               (54)
```

Partition the triples according to which mode realizes the minimum, breaking ties arbitrarily.
On the part where `k` is least, discrete Cauchy--Schwarz gives

```text
sum_k |k|^(-2)|alpha_k| sum_l |alpha_l||alpha_(-k-l)|
 <= ||alpha||_(ell2)^2 sum_k |k|^(-2)|alpha_k|

 <= (sum_(k!=0)|k|^(-4))^(1/2)||alpha||_(ell2)^3.           (55)
```

The lattice sum is finite because `4>3`. The two other parts are identical. Hence

```text
|average_z S_R(W_z)-m_3 S_T(V)|
 <= C_chi ell^(-3/2)||Omega||_2^3
 <= C_chi ell^(-3/2)e_T(V)^(3/2).                           (56)
```

The calculation was made for trigonometric polynomials. Approximation in periodic `H1`, boundedness
of the error form in (55), and continuity of the cubic functional extend (56) to every vorticity
arising from `V in H2(T_ell^3)`.

## Proof of the theorem and the cap constant

Apply the extended Euclidean sharp inequality (14) to every `W_z`, average, and use (36):

```text
average_z |S_R(W_z)|
 <= A m_3 e_T(V)^(3/4)D_T(V)^(3/4)
    +C_(A,chi)ell^(-3/2)e_T(V)^(3/2).                       (57)
```

Equation (56) and the triangle inequality give

```text
m_3 |S_T(V)|
 <= |average_z S_R(W_z)|+C_chi ell^(-3/2)e_T(V)^(3/2)
 <= average_z |S_R(W_z)|+C_chi ell^(-3/2)e_T(V)^(3/2).      (58)
```

Divide by the fixed positive number `m_3` and absorb its reciprocal into `B_*`. This proves (2).

For a cap maximizer on `T_L^3`, use

```text
e_T=1/2,       D_T=d,       S_T=M_T(d).                     (59)
```

The leading term in (2) is

```text
A(1/2)^(3/4)d^(3/4)=a d^(3/4),                              (60)
```

and the lower-order term is exactly

```text
B_* L^(-3/2)(1/2)^(3/2)=2^(-3/2)B_* L^(-3/2).              (61)
```

This proves (3)--(4). Equivalently, on an expanding torus with `ell=L sqrt(d)`, the normalized
error `ell^(-3/2)` becomes `L^(-3/2)d^(-3/4)` and cancels the prefactor `d^(3/4)` exactly.

## Boundaries

The theorem proves the sharp periodic lower-order inequality and the `O(1)` cap defect. It does
not prove existence or uniqueness of a Euclidean extremizer, rigidity of near-extremizers,
attainment of the scalar envelope at a finite cap, or any Euler--Lagrange or full-stationarity
statement. It does not control Navier--Stokes trajectories or dynamics, does not prove global
regularity or blowup, and does not solve the Clay Millennium problem.

# B124: shear-coordinate geometry audit

Date: 2026-08-29

## Verdict

**NO-GO as an exact normal-form recentering and as a replacement for B122.**

The volume-preserving shear map does remove the enormous `S dot grad p` phase
term, and that gain is real: on the exact B56 launch it reduces the projected
coefficient-`L2` defect from about `8.856690265e9` to about
`1.636146083e3`.  But the correct divergence-preserving pushforward creates a
second copy of `p_3 S_z`.  The launch residual is exactly

```text
P_L R_geo(0)=P_L[2 p_3(0,x_h) S_0'(z) e_1] != 0.          (1)
```

It is first order in the shear/deformation amplitude, not quadratic.  No
choice of the scalar coordinate speed can cancel this term and the phase term
simultaneously for the frozen B56 datum.  Pressure cannot remove it because
its Leray projection has an explicit nonzero Fourier coefficient.

This is not merely a preference for the B122 center.  The exact launch Taylor
oracle gives a nonzero 80-mode coordinate defect and a 3,036-mode first time
derivative of norm about `1.301282818e15`.  The B122 source `Q(b,b)` is zero at
launch and its 360-mode first derivative has norm about `1.321982116e14`, a
factor `9.84` smaller.  The coordinate map also changes finite vertical grade
support into an infinite physical Fourier sideband expansion.  Those facts
remove the only structural advantages that could justify putting this route
ahead of B122.

There remains a useful negative result and a potentially useful heuristic:
the geometric shift is an excellent *phase preconditioner* relative to the
discarded heat/simple center, but it is not an exact Navier--Stokes
conjugacy.  It could be used inside a numerical representation of the B122
linear solves, not as their analytic replacement.

## Frozen inputs and permanent probe evidence

```text
6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097
  proofs/b56-attenuated-two-scale-launch.md
18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d
  tests/test_b56_attenuated_two_scale_launch.py
37e42f9c1adbcbec7b33811a4a7759f1dfcebece94e691ce9303550981195f82
  proofs/b122-2d3c-linearized-shear-recenter.md
b5620cef5ebd07807d488aea7865e20cd59cb59be7ffd6bd63c78032dd6b0e2d
  research/b122-2d3c-linearized-shear-recenter-route.md
86bc72a9a0e3258f8f897f3dee28faa1505a1e09990ec3418923a1c532366a1e
  research/b124-shear-geometry-probe.py.txt
```

The permanent probe uses exact Gaussian-rational Fourier arithmetic for every
support count, coefficient, inner product, and squared norm.  Decimal square
roots below are display only.  It imports the frozen reconstruction; it does
not modify the repository.

The repository Fourier convention stores

```text
S_hat(0,0,+-1)=(1,0,0),       S_hat(0,0,+-2)=(2/9,0,0).   (2)
```

Thus the literal real trigonometric field is twice the positive-mode cosine
notation.  If `S_0=(cos z+(2/9)cos 2z)e_1` is instead taken literally, all
linear launch residuals below are divided by two.  Nonvanishing, ratios among
the two cross terms, and the verdict do not change.

## 1. The displayed Piola/kappa vector transform family

Let `p=(p_1,p_2,p_3)(t,y_1,y_2)` be the global 2D3C solution and let

```text
Phi_t(y)=(y_1+a(t,y_3),y_2,y_3),
alpha=a_z,                 beta=a_t,
A=D Phi=I+alpha e_1 tensor e_3,
B=A^(-1)=I-alpha e_1 tensor e_3.                            (3)
```

The map is periodic, invertible, and volume preserving for every periodic
`a`, since `det A=1`.  With `y=Psi_t(x)=Phi_t^(-1)(x)`, the contravariant
(Piola) pushforward is

```text
q=Phi_*p=A p(t,y)
 =(p_1+alpha p_3,p_2,p_3)(t,x_1-a(t,z),x_2).               (4)
```

It obeys `div_x q=(div_y p) o Psi=0`.  The `alpha p_3 e_1`
term is not optional.  More generally,
`p o Psi+kappa alpha p_3 e_1` has divergence
`(kappa-1)alpha partial_1 p_3`; local divergence preservation forces
`kappa=1`.

Take the geometric center

```text
c_geo=q+beta(z,t)e_1.                                     (5)
```

The coordinate velocity of a particle moving with `c_geo` is exactly `p`:

```text
d y/dt = B(c_geo-Phi_t)=p.                                (6)
```

This is the favorable sign.  It is what cancels `beta partial_1 p`.

## 2. Exact inertial, pressure, and viscous terms

Let primes denote `z` derivatives and commas denote `y` derivatives.  Since
`alpha_t=beta'`, direct differentiation of (4)--(6) gives

```text
(partial_t+c_geo dot grad_x)q
 =A(partial_t p+p dot grad_y p)
  +(alpha_t+p_3 alpha')p_3 e_1,

(partial_t+c_geo dot grad_x)(beta e_1)
 =(beta_t+p_3 beta')e_1.                                  (7)
```

The two copies of `p_3 beta'` have distinct origins: one is the time
derivative of the mandatory divergence correction `alpha p_3 e_1`; the
other is vertical advection of the physical shear by `p_3`.

If `pi(t,y_h)` is the 2D3C pressure, then

```text
grad_x(pi o Psi)=B^T grad_y pi=(pi_1,pi_2,-alpha pi_1),
A grad_y pi=(pi_1,pi_2,0).                                (8)
```

The Laplacian is not conjugated by this non-isometric map.  Exactly,

```text
Delta_x q=A Delta_h p+C_alpha[p],                          (9)

C_1= alpha^2 p_(1,11)-alpha' p_(1,1)
     +alpha'' p_3-3 alpha alpha' p_(3,1)+alpha^3 p_(3,11),
C_2= alpha^2 p_(2,11)-alpha' p_(2,1),
C_3= alpha^2 p_(3,11)-alpha' p_(3,1).                     (10)
```

Using
`p_t+p dot grad p+grad pi=Delta_h p`, the conventional residual with
the pulled-back base pressure is therefore

```text
R_geo
 =[(beta_t-beta''+2p_3 beta'+p_3^2 alpha')e_1]
  -C_alpha[p]-alpha pi_1 e_3.                              (11)
```

One may add an arbitrary pressure correction `grad_x chi` to (11).  The
Navier--Stokes defect in the repository convention is `P_L R_geo`; only a
zero Leray projection would make (5) an exact center.

For the heat shear and its displacement,

```text
beta_t=beta'',                  a_t=beta,       a(0)=0,
beta_hat(+-1,t)=exp(-t),
beta_hat(+-2,t)=(2/9)exp(-4t),
a_hat(+-1,t)=1-exp(-t),
a_hat(+-2,t)=(1/18)(1-exp(-4t)).                           (12)
```

The scalar heat defect in (11) cancels, but all the displayed geometric
terms remain.  In particular, (11) contains terms linear in `beta'`,
`alpha`, `alpha'`, and `alpha''`; it is not a quadratic normal form in
`a_z`.

## 3. Exact launch obstruction for every scalar shear speed

The failure is not special to choosing `a_t=S`.  At a time with `a=0`, let
the physical shear be `s(z)e_1` and let the coordinate speed be an arbitrary
real periodic `gamma(z)=a_t(z)`.  If `s` follows its heat equation, exact
calculation before choosing pressure gives

```text
P_L R(0)
 =P_L[(s-gamma)partial_1 p
       +(s'+gamma')p_3 e_1].                               (13)
```

For each occupied shear grade `n=1,2`, the frozen B56 planar datum contains
horizontal velocity modes with `p_3=0`, `k_1!=0`, and horizontal
polarization perpendicular to `k_h`.  At output `(k_h,n)`, Leray leaves that
polarization unchanged.  Vanishing of (13) therefore forces
`gamma_hat(n)=s_hat(n)`.

The datum also contains disjoint passive-scalar modes
`p=(0,0,theta_hat(k_h))` with `theta_hat!=0`.  After the forced choice
`gamma_hat(n)=s_hat(n)`, their output is

```text
2 i n s_hat(n) theta_hat(k_h) P_(k_h,n)e_1,                (14)
```

which is nonzero because `(k_h,n)` is not parallel to `e_1`.  Hence no
Fourier coefficient of `gamma`, including a complex phase subject to reality,
can cancel both sectors.  Extra grades of `gamma` are likewise forced to
zero by the horizontal velocity modes.  This proves the scalar shear-map
no-go for the frozen datum.

The tempting alternatives expose the trade directly:

```text
gamma=s   cancels s partial_1 p, leaves 2p_3s'e_1;
gamma=-s  cancels p_3s'e_1, leaves 2s partial_1p.           (15)
```

## 4. Exact B56 launch census

For the B122 split `U_0=P_0+S_0`, the exact oracle obtains

```text
|supp P_0|=40,                         |supp S_0|=4,
|supp P_L[S partial_1P]|=160,
|supp P_L[P_3S'e_1]|=80.                                  (16)
```

In coefficient `L2`,

```text
||P_L[(S dot grad)P+(P dot grad)S]|| =8.856690265310022e9,
||P_L[P_3S'e_1]||                         =8.180730413471758e2,
||P_L R_geo(0)||                          =1.636146082694352e3.
                                                                    (17)
```

Thus the phase reduction factor is about `5.4131415e6`.  The last squared
norm is the exact rational

```text
496038999514995186210391634960000
---------------------------------
185298399905771708149391271.                               (18)
```

One explicit nonzero coefficient of `P_L R_geo(0)` is at
`k=(-35152,-4394,-2)`:

```text
i*(-27030136000,216241043200,98425600)/12706574733.        (19)
```

Equation (19) rules out removal by any pressure correction.

Allowing an independent real multiplier `gamma_n=lambda_n s_n` and minimizing
the complete exact coefficient norm by grade gives

```text
lambda_1=1-1.248877019e-13,
lambda_2=1-4.995508077e-13.                                (20)
```

The combined minimum is the same as (17) to the shown digits.  Therefore
`a_t=s` is already essentially the optimal scalar phase choice; changing its
speed cannot repair the obstruction.

The exact Taylor diagnostic oracle independently reconstructs the center from
its definition and verifies

```text
F_geo(0)=P_L R_geo(0),              |supp F_geo(0)|=80,
||F_geo'(0)||=1.301282817522613e15,  |supp F_geo'(0)|=3036. (21)
```

The SHA-256 of the exact rational `||F_geo'(0)||^2` is
`eb7ea4186d929a3adc841a1a50b8826200a379efd4cd8b6bdfefdfd271962935`.
For comparison, the B122 source obeys

```text
Q(b,b)(0)=0,
||d_t Q(b,b)(0)||=1.321982116444549e14,
|supp d_t Q(b,b)(0)|=360,                                  (22)
```

with exact squared-norm digest
`4bd6b5d9d8d326a7e3f7ec873b2aefdd6513cfda7f63603911b58105685be1c5`.

The Taylor derivatives are not finite-interval bounds.  They only provide a
fail-fast local comparison, and that comparison favors B122.

## 5. Covector, component, and vorticity formulations

### Component pullback plus Hodge projection

The componentwise field `p o Psi` has

```text
div_x(p o Psi)=-alpha partial_1p_3,                         (23)
```

so it is not a velocity.  Applying `P_L` makes an admissible but nonlocal
ansatz.  At launch with `a_t=s`, its residual is only
`P_L[p_3s'e_1]`, of norm `8.180730413e2`.  This factor-two improvement is
not a geometric conjugacy: the time-dependent Hodge projection and nonlinear
products reintroduce nonlocal commutators.  It is best interpreted as another
approximation to the B122 linear response.

### Covector transform

The natural covector pushforward is

```text
m=B^T p o Psi=(p_1,p_2,p_3-alpha p_1)o Psi,
div_x m=-alpha p_(3,1)-alpha'p_1+alpha^2p_(1,1).            (24)
```

It is not a divergence-free velocity.  After Hodge projection, its launch
residual for `a_t=s` is

```text
P_L[s'(p_3e_1-p_1e_3)],                                    (25)
```

whose exact-oracle norm is `4.249293438e5`.  The `p_1e_3` term makes it much
worse than the Piola vector pushforward for this datum.

### Vorticity pushforward

Let `omega=curl_y p`.  The Piola field `A omega o Psi` enjoys exact
conjugacy of the inviscid Lie bracket.  That does not solve the velocity
problem because curl is metric dependent.  Directly,

```text
curl_x(Ap o Psi)=A omega o Psi+M_alpha[p],
M_1= alpha p_(1,2),
M_2=-alpha p_(1,1)+alpha'p_3-alpha^2p_(3,1),
M_3=-alpha p_(3,2).                                       (26)
```

The actual center vorticity is
`A omega o Psi+(0,beta',0)+M_alpha[p]`, and the viscosity has the same
non-isometric commutator pattern as (9).  At launch the curl of (1) is

```text
curl[P_L R_geo(0)]
 =curl[2p_3s'e_1]
 =(0,2p_3s'',-2s'partial_2p_3),                            (27)
```

before harmless gradient removal, and it is nonzero.  Vorticity therefore
relocates rather than cancels the first-order defect.

## 6. Spectral cost and route disposition

In `y` coordinates, (11) contains only the vertical frequencies generated by
products through `alpha^3`, at most grade six for the two-mode shear.  In
physical coordinates, however, every horizontal Fourier factor becomes

```text
exp(i k_1[x_1-a(z,t)])=exp(i k_1x_1)exp(-i k_1a(z,t)),      (28)
```

and the last factor has infinitely many vertical sidebands for nonconstant
`a`.  Thus this route gives up B122's exact grade-four source support.  Small
phase (`|k_1a|` is only a few hundredths over the target interval under the
canonical normalization) may make the sideband tail numerically benign, but
it is an additional analytic tail that must be proved, not omitted.

No expensive trajectory preflight is recommended as a separate successor to
B122.  The smallest sound use is a cheap permanent launch/Taylor mutation
test reproducing (13)--(22), followed—only if useful for implementation—by
using `x_1-a(z,t)` as an internal phase-preconditioned representation of the
existing B122 `b_1,b_2` solves.  Such a numerical comparison should reuse the
same validated `p` checkpoints and report signed common-mode error; it must
not be called a new center certificate.

## Truth boundary

This audit proves an exact no-go only for recenterings made from a scalar
periodic shear coordinate `x_1 -> x_1+a(z,t)` acting locally on the fixed
B56 2D3C solution through the standard vector/covector geometric transforms.
It does not exclude a general volume-preserving diffeomorphism depending on
`x_h`, a nonlocal normal form, a Hodge-projected optimized ansatz, or use of
shear coordinates as numerical preconditioning.

The norm comparisons are exact launch and first-Taylor-coefficient facts, not
finite-time enclosures.  There is no validated trajectory, no source integral,
no signed propagator bound, no nonlinear graph radius, no B106 or B95 handoff,
no arbitrary-data regularity theorem, and no Clay Millennium problem
solution.

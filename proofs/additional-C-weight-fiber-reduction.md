# Adding `C` to a local weight forces the exact search onto the tangency fiber `C=0`

## Scope

Let

```text
e=||h_perp||_E^2,
J_Phi=Phi(S,D,C)e,
C=dH(Z),
H=log(S/D),
```

at the production threshold of the normalized Navier--Stokes system. This note determines exactly
what changes when a positive local `C^1` weight may depend on `(S,D,C)` rather than only `(S,D)`.
The additional jet does not leave a three-dimensional common-fiber search. A kinematic identity
makes every finite common fiber with `C!=0` feasible in both derivative orientations. A finite
Farkas obstruction can occur only at `C=0`, where the problem reduces to two effective jet
columns.

Two exact phase constructions make the boundary concrete. The first gives distinct dynamics at
one common nonzero `(S,D,C)` point. The second gives two distinct algebraic states at one common
`(S,D,0)` point, but both reduced rate vectors lie in the same open quadrant and cannot cancel.

Everything reconstructed below is finite Hermitian rational or quadratic-algebraic Fourier
arithmetic. The result is instantaneous and statewise. It provides no one-trajectory estimate,
cutoff-uniform or Sobolev coercivity, continuation criterion, blowup construction, or global
regularity theorem, and it does not solve the Clay Millennium problem.

## The full positive-weight law

Use coefficient-sum Parseval, `Lambda=-Delta`, and a unit-enstrophy shape with

```text
N=N(v),
S=(v,N)_E>0,
D=(v,Lambda v)_E>0,
Y=N/(2S)-v/2,
Z=N/S-Lambda v/D,
V_y=yY+3Z/2.
```

Assume the endpoint frame and translation orbit have locally constant rank, and let `e>0`. At a
threshold state define

```text
r_0=e_tau/e,
r_S=S_tau/S,
r_D=D_tau/D,
r_C=C_tau,

a=S partial_S log Phi,
b=D partial_D log Phi,
c=partial_C log Phi.
```

The ordinary chain and product rules give the exact law

```text
boxed:
(J_Phi)_tau/J_Phi=r_0+a r_S+b r_D+c r_C.                 (1)
```

The positive value of `Phi` does not change the sign. At several states with the same exact
`(S,D,C)`, the value and the three first derivatives of `Phi` are common. Conversely, every finite
jet `(a,b,c)` at a positive `(S,D)` point is realized by a positive smooth weight, for example by
an exponential affine function of `(log S,log D,C)`.

## Exact computation of `C_tau`

Put `L=Lambda v` and define

```text
q_4=(N,N)_E+(v,DN_v[N])_E,
q_3=-2(N,L)_E-(v,DN_v[L]+Lambda N)_E,
q_2=(L,L)_E+(v,Lambda^2 v)_E.                            (2)
```

The threshold scalar is

```text
C=q_4/S^2+q_3/(S D)+q_2/D^2.                             (3)
```

For differentiation in the `Z` direction, set

```text
N_Z=DN_v[Z],                 L_Z=Lambda Z,
S_Z=(Z,N)_E+(v,N_Z)_E,       D_Z=2(Z,L)_E,
M=DN_v[L]+Lambda N.
```

Since `N` is quadratic,

```text
(q_4)_Z
 =2(N,N_Z)_E+(Z,DN_v[N])_E
  +(v,D^2N_v[Z,N]+DN_v[N_Z])_E,

M_Z=D^2N_v[Z,L]+DN_v[L_Z]+Lambda N_Z,

(q_3)_Z
 =-2{(N_Z,L)_E+(N,L_Z)_E}-(Z,M)_E-(v,M_Z)_E,

(q_2)_Z
 =2(L_Z,L)_E+(Z,Lambda^2v)_E+(v,Lambda^2Z)_E.            (4)
```

Consequently

```text
Z(C)
 =(q_4)_Z/S^2-2q_4 S_Z/S^3
  +(q_3)_Z/(S D)-q_3(S_Z D+S D_Z)/(S^2 D^2)
  +(q_2)_Z/D^2-2q_2 D_Z/D^3.                             (5)
```

At `y=0`, the actual normalized target has `v_tau=3Z/2`, so

```text
J_C=DC[Z],
boxed: C_tau=(3/2)J_C.                                   (6)
```

The moving-gradient form of the same identity is

```text
C_tau
 =(3/2){(nabla_Z h,Z)_E+(h,nabla_Z Z)_E}.                (7)
```

Both terms in (7) are necessary: the first is the Hessian action and the second is the moving
frame connection. There is no `y_tau partial_y C` term because `C` depends only on the shape.
Amplitude acceleration instead enters the next derivative of `H`. Since

```text
H_tau=yB+3C/2,                 y_tau=9C/2 at y=0,
```

one obtains

```text
H_tautau=(9/2)CB+(3/2)C_tau.                             (8)
```

In particular, on the tangency fiber `C=0`,

```text
boxed: y_tautau=(9/2)C_tau.                              (9)
```

The executable reconstruction checks (5) and (7) independently on both Breakthrough-20 fields.
Their exact values are

```text
adverse:
C=1296936/361,
C_tau=-5069352886416/130321;

opposite:
C=1900295/1089,
C_tau=-3580165309775/395307.                             (10)
```

## Complete Fourier domain and critical dilation

Let `K=-K` be the occupied signed support. Then

```text
supp N subset 2K,
supp Z subset K union 2K,
supp N_Z subset 2K union 3K.
```

The moving-gradient and connection fields in (7) are supported through `3K`. The direct nested
formula (4) also forms

```text
D^2N[Z,N],       DN[N_Z],
```

whose complete intermediate support reaches through 4K. The distinction matters: the scalar can
be evaluated from `3K` Riesz fields, while a literal nested-convolution implementation of (4)
must not truncate before `4K`.

For the adverse/opposite B20 states, the exact signed support counts are

```text
                         adverse   opposite
K                              8          8
N                             24         24
Z                             26         26
N_Z                           76         80
D^2N[Z,N]                    112        122
DN[N_Z]                      168        178.             (11)
```

No last-row mode lies outside `4K`.

For the critical enstrophy isometry `U_n v=n^(-1)v(nx)`, exact covariance gives

```text
S,S_Z,q_4,(q_4)_Z             invariant,
D,D_Z,q_3,(q_3)_Z             multiplied by n^2,
q_2,(q_2)_Z                   multiplied by n^4.
```

Every quotient in (5) is therefore invariant:

```text
C(U_n v)=C(v),                 C_tau(U_n v)=C_tau(v).     (12)
```

The test replays (12) at `n=3` as exact fractions. This is a `tau`-time statement; physical-time
`C_t` acquires the `n^2` factor from `d tau/dt=2nuD/3`.

## Why every finite common nonzero-`C` fiber is two-sided feasible

At threshold,

```text
r_S=(3/2)S_Z/S,
r_D=(3/2)D_Z/D.
```

Equation (3) is equivalently `C=S_Z/S-D_Z/D`, hence

```text
boxed: r_S-r_D=(3/2)C.                                   (13)
```

Fix any finite set of states at one common point `(S_*,D_*,C_*)` with `C_*!=0`. Choose the common
weight jet

```text
(a,b,c)=(t,-t,0),             Phi_t=(S/D)^t.
```

Every bracket in (1) becomes

```text
r_(0,i)+(3/2)tC_*.                                      (14)
```

For sufficiently large `t` with one sign, every expression in (14) is positive; reversing `t`
makes every expression negative. The same conclusion holds on a regular common subfiber on which
`r_0` is uniformly bounded. No boundedness is asserted across a singular or noncompact full
fiber.

The corresponding finite Farkas obstruction is immediate. If nonnegative multipliers, not all
zero, cancelled both invariant-rate columns, then

```text
0=sum_i lambda_i(r_(S,i)-r_(D,i))
  =(3/2)C_* sum_i lambda_i,
```

which is impossible for `C_*!=0`. Thus adding `C` moves the only possible finite common-jet
certificate exactly onto `C=0`.

### An exact noncollapsed nonzero-`C` fiber

In the B22 phase field, multiply the coefficient at `(0,2,1)` by either

```text
zeta_1=1,
zeta_2=(1039264+88023i)/1042985.
```

Both phases have unit modulus. Exact convolution gives the common normalized point

```text
(S,D,C)
 =(39/54872,
   7075/1444,
   -424559300787305951/32661745813125).                  (15)
```

The states are not dynamically collapsed:

```text
Delta ||N||_E^2=84952992/7193,
Delta (N,Lambda N)_E=16910336064/208597,
Delta C_tau=-57253487987059810708/962988295601475.        (16)
```

This exact collision proves that common `(S,D,C)` does not determine the dynamics. Because its
common `C` is nonzero, (13)--(14) prove just as exactly that it cannot support the desired
arbitrary-weight obstruction.

## The exact two-column problem on `C=0`

On a common `(S,D,0)` fiber, (13) gives `r_S=r_D`. Put

```text
eta=a+b,                 gamma=c.
```

Then (1) reduces to

```text
boxed:
(J_Phi)_tau/J_Phi=r_0+eta r_S+gamma C_tau.               (17)
```

There are only two effective jet columns. For finitely many states at the same exact
`(S,D,0)`, the system in which every bracket in (17) is nonnegative is infeasible if and only if
there are multipliers `lambda_i>=0`, not all zero, such that

```text
sum_i lambda_i r_(S,i)=0,
sum_i lambda_i C_(tau,i)=0,
sum_i lambda_i r_(0,i)<0.                                (18)
```

This is the exact Farkas alternative. Reversing the last strict sign gives the certificate
excluding universal nonpositivity. Two states can work only if their vectors
`(r_S,C_tau)` are opposite rays, or one vector vanishes. Generically three states are necessary;
if any finite certificate exists, linear programming in the two columns reduces one sign
certificate to at most three active states.

## An exact algebraic `C=0` pair and why it still fails

Return to the B22 phase field, but give the twisted mode modulus `3/5`. Write its unit phase as
`x+iy`, where `x^2+y^2=1`. The raw invariants are phase independent:

```text
Q=4816,       S_raw=312,       D_raw=23500,
```

and hence

```text
S^2=1521/1745337664,       D=5875/1204.                  (19)
```

The phase dependence of `C` is exactly

```text
C(x,y)=c_0+A x+B y,

c_0=14311077818437253/7507251984375,
A=-155918/65,
B=-257054/2535.                                          (20)
```

The scalar is a trigonometric polynomial of degree at most four by its Fourier incidence. Exact
agreement at nine distinct rational points on the unit circle proves (20), rather than merely
fitting it numerically.

Put

```text
R^2=A^2+B^2,
Delta=R^2-c_0^2
 =120058243141602962786334104938991
  /56358832356902375244140625>0.
```

The two quadratic-algebraic phases

```text
x_+/-=-c_0 A/R^2 -/+ B sqrt(Delta)/R^2,
y_+/-=-c_0 B/R^2 +/- A sqrt(Delta)/R^2                  (21)
```

satisfy `x^2+y^2=1` and `C=0` exactly. The states remain dynamically distinct: the phase gradient
of `||N||_E^2` is `(-488736/5,399168/5)`, and its determinant with `(A,B)` is

```text
-170192874432/845!=0.                                    (22)
```

Thus (21) is a genuine noncollapsed common `(S,D,0)` fiber. Nevertheless, its reduced rates are

```text
r_(S,+)=r_(S,-)=-161405832/448703125<0,

C_(tau,+/-)=K_0 +/- K_1 sqrt(Delta),

K_0=-291410619778904302612552006054
     /789376531329238475390625,
K_1=64459818129571/525742663875.                          (23)
```

The complete Fourier-incidence ledger bounds `C_tau` by trigonometric degree at most eight in
this phase. The exact regression solves its 17 coefficients at 17 distinct rational points on the
unit circle. It obtains the degree-zero, degree-one, and degree-two terms in (23), proves that all
12 coefficients above degree two vanish, and checks the resulting polynomial at three additional
exact rational-circle points.

Both crossing rates are negative because

```text
K_0^2-K_1^2 Delta
 =598929459631442965623173686028066807626918134296257229
  /5744563294971240203870831892276763916015625>0.        (24)
```

Their two-vector determinant is nonzero,

```text
det[(r_(S,+),C_(tau,+));(r_(S,-),C_(tau,-))]
 =6936127050514727372048 sqrt(Delta)
  /78634125408845703125,
```

but both vectors lie in the negative quadrant. No positive combination cancels either column.
The pair is therefore an exact search advance and an exact obstruction to this particular
one-phase attempt, not the desired Farkas certificate.

## Narrowest next exact target

Use two independently twistable Fourier modes at fixed moduli, with incidence arranged so that
`Q`, `S`, and `D` are phase independent. The two-torus should leave a one-dimensional exact
`C=0` locus. The executable acceptance conditions are:

1. find three exact dynamically distinct states on that locus with the same `(S,D,0)`;
2. verify positive endpoint rank, translation rank, and normal residual at every state;
3. evaluate `C_tau`, `r_S`, and `r_0` on the complete `4K` domain;
4. find nonnegative exact multipliers cancelling `(r_S,C_tau)` with a negative `r_0` margin;
5. find a second certificate, possibly on another triple, with a positive margin.

The two-phase search is finite-dimensional and executable with rational or quadratic-algebraic
arithmetic. Even both signs would remain an instantaneous statewise obstruction to one class of
local weights. It would not provide a trajectory estimate, continuation inequality, blowup, or
regularity result and would not solve the Clay Millennium problem.

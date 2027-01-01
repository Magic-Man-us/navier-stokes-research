# Super-Osgood spikes and dissipation concentration at hypothetical blowup

## Scope and truth boundary

Let `u` be the maximal smooth solution of the unforced three-dimensional
Navier--Stokes equations on a periodic cube of side length `L`, with viscosity
`nu>0`. Write

```text
K(t) = (1/2)||u(t)||_L2^2,
E(t) = (1/2)||curl u(t)||_L2^2,
A(t) = L nu E'(t)/E(t)^2,
A_+(t) = max(A(t),0).
```

Except for the strict small-data corollary proved below, this note assumes only
to derive necessary consequences that the maximal time `T` is finite. It does
not prove that finite-time blowup occurs, makes no novelty claim, and does not
solve the Clay Millennium problem.

The argument uses the Osgood continuation theorem proved in
[critical-efficiency-osgood-criterion.md](critical-efficiency-osgood-criterion.md),
the endpoint identities in
[critical-efficiency-barrier.md](critical-efficiency-barrier.md), and the smooth
energy equality

```text
K'(t) = -2 nu E(t).                           (1)
```

The super-Osgood and concentration statements concern the hypothetical maximal
interval `0<=t<T`. The separately labeled small-data corollary rules out such a
finite `T` under a strict initial-data condition.

## Positivity of enstrophy on a finite maximal lifespan

A finite maximal time forces

```text
E(t)>0 for every 0<=t<T,       E(t)->infinity as t->T-.       (2)
```

Indeed, if `E(0)=0`, then `curl u_0=0`. A periodic field that is both curl free
and divergence free has only its spatially constant Fourier mode, so the
solution is constant and global. The same argument applies at any later smooth
time. If E ever vanished at `t_*<T`, the datum `u(t_*)` would generate the
global constant solution; forward uniqueness would continue the original
solution globally, contradicting finite maximality. Thus `A` and `A_+` are
defined throughout `[0,T)`.

If enstrophy failed to tend to infinity, there would be a sequence `t_n->T-`
on which the `H1` norm stayed bounded: (1) bounds the `L2` part and the assumed
enstrophy bound controls the homogeneous part. The uniform local existence time
on bounded periodic `H1` sets would then restart the solution beyond `T`.
This proves (2).

Since `K` is decreasing and nonnegative, the limit

```text
K_T = lim_(t->T-) K(t) >= 0
```

exists, and (1) gives the exact finite dissipation budget

```text
2 nu integral_0^T E(t) dt = K0-K_T <= K0,     K0=K(0).       (3)
```

## The universal super-Osgood spike condition

Call `g:(0,infinity)->(0,infinity)` an Osgood control if it is positive,
continuous, and nondecreasing and

```text
integral^infinity d xi/[xi g(xi)] = +infinity.               (4)
```

### Theorem 1

For every Osgood control `g`, a hypothetical finite maximal time would require

```text
limsup_(t -> T-) A_+(t)/g(E(t)) = +infinity.                 (5)
```

#### Proof

Suppose instead that the limsup in (5) were finite. There would be a time
`t_0<T` and a finite constant `C_tail` such that

```text
A_+(t) <= C_tail g(E(t)),       t_0<=t<T.                    (6)
```

The quotient `A_+/g(E)` is continuous on the compact interval `[0,t_0]`:
enstrophy is positive there by (2), the solution is smooth, and `g` is positive
and continuous. It therefore has a finite maximum `C_comp`. With

```text
M = max(1,C_tail,C_comp),       h(r) = M g(r),                (7)
```

the tail estimate has become a bound on the whole maximal lifespan,

```text
A_+(t) <= h(E(t)),              0<=t<T.                      (8)
```

The function `h` is again positive, continuous, and nondecreasing, and its
Osgood integral is exactly

```text
integral^R d xi/[xi h(xi)]
  = (1/M) integral^R d xi/[xi g(xi)] -> +infinity.           (9)
```

The reviewed Osgood theorem applied to (8) bounds enstrophy throughout the
maximal lifespan and continues the solution beyond `T`, a contradiction. This
also explains why a tail estimate is sufficient and why no hidden assumption
about earlier times is needed. The possible `E=0` case was excluded before the
quotient was introduced. `square`

The conclusion is a limsup statement, not eventual monotone growth. Equivalently,
for every `C>0` and every `t_0<T`, some `t` with `t_0<t<T` satisfies

```text
A_+(t) > C g(E(t)).                                             (10)
```

## An explicit finite iterated-log hierarchy

For `x>0`, define

```text
L_1(x) = 1+log_+(x),
L_(j+1)(x) = 1+log L_j(x),
g_m(x) = product_(j=1)^m L_j(x),       m=1,2,3,... .          (11)
```

Every `L_j` is at least one, positive, continuous, and nondecreasing. For
`0<x<=1`, all the factors equal one. For `x>1`, direct differentiation gives

```text
L_1'(x) = 1/x,
L_j'(x) = 1/[x product_(q=1)^(j-1) L_q(x)],       j>=2.       (12)
```

Consequently

```text
d[log L_m(x)]/dx = 1/[x g_m(x)],                              (13)
```

and, for every `R>=1`, the Osgood integral is exactly

```text
integral_1^R dx/[x g_m(x)] = log L_m(R).                      (14)
```

For each fixed finite `m`, repeated logarithms still tend to infinity, so
`L_m(R)->infinity` and the right side of (14) diverges. Thus every `g_m` is an
Osgood control.

For the enstrophy-scale control

```text
G_m(r) = g_m(r/E0),       E0=E(0),                            (15)
```

the change of variables `x=r/E0` gives the exact primitive

```text
integral_E0^R d r/[r G_m(r)] = log L_m(R/E0) -> +infinity.    (16)
```

Theorem 1 therefore gives, for every fixed positive integer `m`,

```text
limsup_(t -> T-) A_+(t)/g_m(E(t)/E0) = +infinity.             (17)
```

In quantifier-explicit form: for every finite `m`, every `C>0`, and every
`t_0<T`, there is a `t` with `t_0<t<T` such that

```text
A_+(t) > C g_m(E(t)/E0).                                     (18)
```

These are arbitrarily late super-iterated-log spikes. Equation (17) does not
say that the ratio converges to infinity, and it supplies no singular solution.

## Osgood barriers live at vanishing cubic saturation

On an interval where `E'>0`, define the normalized cubic saturation

```text
theta(t) = nu^3 E'(t)/[gamma E(t)^3].                        (18a)
```

The cubic estimate (19) says `0<theta<=1`. The definitions give the exact
scale-conversion identity

```text
theta(t) = [nu^2/(gamma L)] A(t)/E(t).                       (18b)
```

Let `g` be any positive sublinear Osgood control, meaning in addition to (4)
that

```text
g(r)/r -> 0       as r->infinity.                            (18c)
```

Along any sequence of first-contact states with a proposed barrier `A=Cg(E)`
and `E->infinity`, (18b) gives

```text
theta = [C nu^2/(gamma L)] g(E)/E -> 0.                      (18d)
```

Every finite iterated-log control in (11) is sublinear, so (18d) applies to
the entire explicit Osgood hierarchy. This exposes an exact scale separation:
first contact with a logarithmic or iterated-log regularity barrier occurs in
the vanishing-saturation regime, not near equality in the cubic estimate.

The same separation is visible on each positive-stretching amplitude ray. For
a shape `v` with ray optimum `c_theta=4nu D/(3S)`, put

```text
x = c/c_theta.
```

Positive production is equivalent to `x>3/4`, and direct division by the ray
maximum gives

```text
theta(c v)/Theta(v) = (4x-3)/x^4,

1-theta(c v)/Theta(v)
  = (x-1)^2(x^2+2x+3)/x^4.                                  (18e)
```

Thus near-ray saturation forces `x` near one, while a sequence with
`theta/Theta->0` and `Theta` bounded below must leave every compact
neighborhood of the ray optimum, tending toward the production threshold
`x=3/4` or toward `x=infinity` along subsequences. If instead `Theta->0`, the
shape's saturation value is separated from every positive extremal value.

Therefore classification or stability of near-extremizers of the sharp cubic
inequality cannot by itself prove an Osgood barrier. A successful proof must
also control vanishing-saturation states, or prove a new dynamical theorem that
forces first-contact states from (18d) into a quantitatively controlled regime.
This is a route obstruction, not evidence for blowup and not a regularity
theorem.

The sharp periodic lower-order inequality proved in
[euclidean-bounded-defect-leray-localization.md](euclidean-bounded-defect-leray-localization.md)
makes the corresponding scale escape quantitative. Normalize an instantaneous
field with positive production as

```text
u=c v,       c=sqrt(2E),       ||v||_E=1,
s=S(v),      d=D(v).
```

The exact production identity and the fixed-torus bounded defect are

```text
A c/(4Lnu) = s-nu d/c,
s <= M_T(d) <= a d^(3/4)+b,                                 (18f)

a=(C_R3/8)^(1/4),       b=2^(-3/2)B_*L^(-3/2).
```

Dropping the nonpositive dissipative term and inverting the remaining scalar
inequality show that, whenever `A c/(4Lnu)>b`,

```text
d >= [(A sqrt(2E)/(4Lnu)-b)/a]^(4/3).                       (18g)
```

Under the hypothetical finite-time assumption of Theorem 1, every positive
nondecreasing Osgood control has a fixed positive lower bound along the
trajectory. The super-Osgood sequence in (5) therefore has `A_+->infinity`;
(2) also gives `E->infinity`. Equation (18g) proves along that sequence that

```text
D(v(t)) -> infinity.                                        (18h)
```

Equation (18g) also applies to the first-contact sequence in (18d): positivity
and monotonicity give `g(E)>=g(E_*)>0` on its high-enstrophy tail, so
`A sqrt(E)=C g(E)sqrt(E)->infinity` and hence `D(v)->infinity` there as well.
Thus those first-contact states simultaneously have vanishing cubic saturation
and ultraviolet normalized scale.

The dangerous super-Osgood spikes necessarily leave every scale-tight
normalized `H2` class, although their saturation need not vanish. The
compactness theorem for shapes with `D(v)<=D_0` cannot receive either sequence
without a separate recentering and critical rescaling argument. Equations
(18d)--(18h) locate the unresolved barrier branch without conflating the two
time selections.

## Side-length normalization of the cubic estimate

The published coefficient is stated on the unit periodic cube. To transfer it
to the cube of side length `L`, let `u=u(x,t)` solve Navier--Stokes on that cube
and set

```text
x = L y,       t = L^2 s,
v(y,s) = L u(Ly,L^2 s),       q(y,s) = L^2 p(Ly,L^2 s).       (S1)
```

Every term in the equation acquires the same factor:

```text
partial_s v = L^3 partial_t u,
(v.grad_y)v = L^3 (u.grad_x)u,
Delta_y v = L^3 Delta_x u,
grad_y q = L^3 grad_x p.                                    (S2)
```

Thus `v` solves the unit-cube equation with exactly the same viscosity,

```text
nu_v = nu_u = nu.                                            (S3)
```

Since `dy=dx/L^3` and `curl_y v=L^2 curl_x u`, the kinetic energy and enstrophy
at corresponding times satisfy

```text
K_v(s) = K_u(t)/L,
E_v(s) = L E_u(t),
dE_v/ds = L^3 dE_u/dt.                                      (S4)
```

Apply the published unit-cube inequality to `v`:

```text
dE_v/ds <= gamma nu^-3 E_v^3.
```

Substitution of (S4) gives

```text
L^3 dE_u/dt <= gamma nu^-3 L^3 E_u^3,

dE_u/dt <= gamma nu^-3 E_u^3.                               (S5)
```

The factor `L^3` cancels exactly, so gamma is unchanged. Two other quantities
used below are likewise invariant:

```text
E_v(s) K_v(s) = E_u(t) K_u(t),

A_v(s) = nu [dE_v/ds]/E_v(s)^2
       = L nu [dE_u/dt]/E_u(t)^2
       = A_u(t).                                             (S6)
```

This scaling argument transfers the already published unit-cube estimate; it
does not independently prove that estimate, change its coefficient, broaden
the theorem beyond periodic cubes, or resolve the strict-threshold equality
case below.

## Finite ordinary-time mass and infinite dissipation-weighted mass

Assume the verified cubic enstrophy estimate

```text
E'(t) <= gamma nu^-3 E(t)^3,       gamma>0.                   (19)
```

If `E'(t)<=0`, then `A_+(t)=0`. If `E'(t)>0`, (19) gives

```text
A_+(t)
  = L nu E'(t)/E(t)^2
  <= gamma L E(t)/nu^2.                                     (20)
```

### Corollary 2: strict small-data global continuation

Let smooth periodic three-dimensional initial data be arbitrary. If `E0=0`,
the Fourier argument above makes the solution spatially constant and global.
Suppose `E0>0`. On every smooth interval where `E>0`, (19) also gives

```text
d[1/E(t)]/dt
  = -E'(t)/E(t)^2
  >= -(gamma/nu^3)E(t).                                     (SD1)
```

Integrating (SD1) and using the energy equality exactly yields

```text
1/E(t)
  >= 1/E0 - (gamma/nu^3) integral_0^t E(s) ds
  = 1/E0 - gamma [K0-K(t)]/(2 nu^4)
  >= 1/E0 - gamma K0/(2 nu^4).                              (SD2)
```

Therefore, if

```text
E0 K0 < 2 nu^4/gamma,                                       (SD3)
```

the right side of (SD2) is a fixed positive number and

```text
E(t) <= E0/[1-gamma E0 K0/(2 nu^4)].                        (SD4)
```

If enstrophy vanished instead, the solution would already be global. Thus in
all cases (SD4), together with the energy bound, prevents finite maximal time by
the standard periodic `H1` continuation criterion. Under the strict condition
in (SD3), finite maximal time is impossible and the arbitrary smooth periodic
3D solution is global.

For the published coefficient, the condition and bound are exactly

```text
E0 K0 < 16 pi^4 nu^4/27,

E(t) <= E0/[1-27 E0 K0/(16 pi^4 nu^4)].                     (SD5)
```

At the equality `E0 K0=2 nu^4/gamma`, (SD2) gives only a nonnegative lower
bound for `1/E`; it does not give the positive uniform bound needed for
continuation. This argument does not establish the equality case. Corollary 2
is a standard-type strict small-data consequence of the published cubic
estimate, not a novelty claim and not regularity for unrestricted data.

Combining (20) with the exact energy equality (1), then taking `t->T-`,
proves

```text
integral_0^T A_+(t) dt
  <= (gamma L/nu^2) integral_0^T E(t) dt
  = gamma L (K0-K_T)/(2 nu^3)
  <= gamma L K0/(2 nu^3) < infinity.                         (21)
```

For the published periodic-cube coefficient

```text
gamma = 27/(8 pi^4),
```

the final upper bound in (21) is exactly

```text
27 L K0/(16 pi^4 nu^3).                                     (22)
```

In the other direction, the exact logarithmic endpoint identity and (2) give

```text
integral_0^t A(s)E(s) ds = L nu log[E(t)/E0] -> +infinity.   (23)
```

Since `A_+ E >= A E`, monotone convergence yields

```text
integral_0^T A_+(t)E(t) dt = +infinity.                      (24)
```

Thus the positive efficiency has finite ordinary-time mass but infinite mass
when weighted by enstrophy.

The reciprocal endpoint identity also gives

```text
integral_0^T A(t) dt = L nu/E0.                              (25)
```

Together, (21) and (25) show that both `A_+` and
`A_-(t)=max(-A(t),0)` belong to ordinary `L1(0,T)`, with

```text
integral_0^T A_-(t) dt
  = integral_0^T A_+(t) dt - L nu/E0 < infinity.             (26)
```

They also give the necessary initial-data condition

```text
L nu/E0
  <= integral_0^T A_+(t) dt
  <= gamma L K0/(2 nu^3),

E0 K0 >= 2 nu^4/gamma.                                      (27)
```

For `gamma=27/(8 pi^4)`, the threshold in (27) is

```text
E0 K0 >= 16 pi^4 nu^4/27.                                   (28)
```

This is only a necessary condition for a hypothetical singularity; satisfying
it does not imply blowup.

## The dissipation measure and every finite `L^p` space

Define the finite positive dissipation measure on `[0,T)` by

```text
d mu(t) = 2 nu E(t) dt = -dK(t).                             (29)
```

Its total mass is

```text
mu([0,T)) = K0-K_T <= K0.                                   (30)
```

But (24) says exactly that

```text
integral_[0,T) A_+(t) d mu(t)
  = 2 nu integral_0^T A_+(t)E(t) dt
  = +infinity.                                               (31)
```

Hence `A_+ not in L^1(d mu)`. Since `mu` is finite, Holder's inequality would
embed `L^p(d mu)` into `L^1(d mu)` for every finite real `p>1`. Therefore

```text
A_+ not in L^p(d mu)       for every finite 1<=p<infinity.   (32)
```

This is a necessary concentration statement, not a pointwise lower bound.

For its exact tail form, set

```text
H_mu(lambda) = mu({t in [0,T): A_+(t)>lambda}).              (33)
```

The function `A_+` is finite at every smooth time and `mu` is finite, so
`H_mu(lambda)->0` as `lambda->infinity`. Nevertheless, Tonelli's theorem and
(32) give, for every finite `p>=1`,

```text
integral_[0,T) A_+(t)^p d mu(t)
  = p integral_0^infinity lambda^(p-1) H_mu(lambda) d lambda
  = +infinity.                                               (34)
```

The contribution below any finite `Lambda` is at most
`Lambda^p mu([0,T))`. Therefore the divergence is entirely in every high-level
tail:

```text
p integral_Lambda^infinity lambda^(p-1) H_mu(lambda) d lambda = +infinity
```

for every finite `Lambda>=0` and every finite `p>=1`.

For contrast, if

```text
H_dt(lambda) = measure({t in [0,T): A_+(t)>lambda}),
```

then ordinary-time layer cake and (21) give

```text
integral_0^infinity H_dt(lambda) d lambda
  = integral_0^T A_+(t) dt
  <= gamma L K0/(2 nu^3),                                   (35)

H_dt(lambda) <= gamma L K0/(2 nu^3 lambda),       lambda>0.  (36)
```

Equations (34)--(36) are the precise sense in which hypothetical blowup would
force efficiency into increasingly narrow ordinary-time spikes carrying
unbounded dissipation-weighted moments.

## What this does and does not establish

The super-Osgood and concentration conclusions are exact consequences of a
hypothetical finite maximal time, the smooth energy equality, the reviewed
Osgood continuation theorem, and, for the concentration bounds, the verified
cubic estimate. They strengthen the necessary diagnostic profile: any singular
trajectory would have to outrun every finite Osgood iterated-log control while
remaining integrable in ordinary time and failing every finite `L^p` test in
dissipation time. The separate strict small-data corollary gives global
continuation only under (SD3).

No estimate here rules out that profile. In particular, the argument does not
prove that finite-time blowup occurs, does not prove that all smooth data remain
regular, and does not solve the Clay Millennium problem.

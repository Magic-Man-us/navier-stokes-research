# Log-enstrophy history accounting and a residual-action limitation

## Scope

This note asks whether trajectory history repairs the state-only obstruction in
[dynamical-alignment-state-no-go.md](dynamical-alignment-state-no-go.md). It derives the exact
history identities in the natural clock `sigma=log E`, and then gives a scalar/Hilbert model
showing that those identities, the energy equality, and the cubic enstrophy estimate do not by
themselves bound the full residual action or force exit from a logarithmic efficiency barrier.

The model is not a Navier--Stokes solution. Its role is an information theorem: any successful
trajectory argument must use an additional PDE estimate that the listed identities do not contain.
The note identifies that missing estimate at the end. It proves neither regularity nor blowup and
does not solve the Clay Millennium problem.

## Exact log-enstrophy clock

Let `u` be a smooth periodic Navier--Stokes solution on an interval on which

```text
E(t)>0,       R(t)=E'(t)>0,
A(t)=L nu R(t)/E(t)^2.
```

Put

```text
sigma(t)=log(E(t)/E(t_0)).                                   (1)
```

The energy equality `K'=-2nu E` and the definition of `A` give

```text
d sigma/dt = R/E = A E/(L nu),
-dK/d sigma = 2nu E^2/R = 2L nu^2/A.                        (2)
```

Equivalently, for the dissipation measure `d mu=2nu E dt`,

```text
d mu/d sigma=2L nu^2/A.                                     (3)
```

Thus large efficiency makes an order-one interval of log-enstrophy time cheap in kinetic energy.
The finite energy budget controls `integral A^(-1)d sigma`; it does not control the length of the
`sigma` interval.

Normalize the state by

```text
c=sqrt(2E),       v=u/c,       ||v||_E=1.
```

On positive-production states, let `R_v=D log Theta(v)` be the full enstrophy-dual residual and
let `r(v)` be its dual norm. Smoothness makes this residual continuous. The ordinary chain rule,
with `v_sigma=(E/R)v_t`, is

```text
partial_sigma log Theta(v)=R_v[v_sigma].                    (4)
```

If `g_v` is the real enstrophy-space Riesz representative of `R_v` and `v_sigma!=0`, orthogonal
projection gives the exact identity

```text
r(v)^2
 = |partial_sigma log Theta(v)|^2/||v_sigma||_E^2
   +||g_v-[partial_sigma log Theta(v)/||v_sigma||_E^2]v_sigma||_E^2.  (5)
```

The second term is the history-dependent version of the unobserved orthogonal residual from the
state-only theorem. Integrating (4) yields only

```text
|log Theta(v(sigma_1))-log Theta(v(sigma_0))|
 <= integral_(sigma_0)^(sigma_1) r(v)||v_sigma||_E d sigma.  (6)
```

This is a lower bound on residual-speed action when the endpoint values differ, not an upper bound
on the residual.

For completeness, let

```text
theta=nu^3 R/(gamma E^3),
Q=E E''-2R^2,
phi(x)=(4x-3)/x^4,
theta=Theta(v)phi(x).
```

The exact logarithmic identities from the fixed-ray calculation become

```text
partial_sigma log theta = Q/R^2-1,                           (7)

R_v[v_sigma]+[phi'(x)/phi(x)]x_sigma=Q/R^2-1.               (8)
```

If `G` is a positive `C1` control, then

```text
partial_sigma log[A/G(E)]
 =Q/R^2-E G'(E)/G(E).                                       (9)
```

Equations (2)--(9) are identities along the actual solution. They observe one material direction
and its endpoint accumulation, but contain no estimate for the orthogonal term in (5), no upper
bound for the action in (6), and no sign for the right side of (9).

## An exact scalar history compatible with all scalar budgets

Fix

```text
1/2<alpha<1,       tau=T-t,
E(t)=M tau^(-alpha),
K(t)=K_T+[2nu M/(1-alpha)]tau^(1-alpha),                    (10)
```

where `M>0` and `K_T>=0`. Direct differentiation gives

```text
K'=-2nu E,
R=alpha M tau^(-alpha-1),
Q=alpha(1-alpha)M^2 tau^(-2alpha-2).                        (11)
```

Put

```text
p=(1-alpha)/alpha       in (0,1).                           (12)
```

Then

```text
Q/R^2=p,
A=(L nu alpha/M)tau^(alpha-1)=C_A E^p,
theta=(nu^3 alpha/(gamma M^2))tau^(2alpha-1)=C_theta E^(p-1). (13)
```

Choose `M` large enough that `theta<=1` on the whole interval. The model then satisfies the cubic
enstrophy estimate `R<=gamma nu^(-3)E^3`, the exact energy equality, positivity, finite kinetic
loss, and

```text
integral_0^T E dt < infinity,
integral_0^T A dt = L nu/E(0) < infinity,
integral_0^T A E dt = infinity.                             (14)
```

Indeed, `AE=L nu alpha/tau`. In the `sigma` clock,

```text
sigma=alpha log(tau_0/tau),
A=A_0 exp(p sigma),
-dK/d sigma=(2L nu^2/A_0)exp(-p sigma).                     (15)
```

Thus `sigma->infinity` while its entire kinetic-energy cost is finite.

The efficiency in (13) outruns every positive nondecreasing Osgood control along a subsequence.
If `A/G(E)` were bounded on a tail, then `G(r)>=c r^p` for every sufficiently large `r`, and

```text
integral^infinity dr/[r G(r)]
 <=C integral^infinity r^(-1-p)dr<infinity,
```

contradicting the Osgood condition. For the concrete Osgood control

```text
G_log(E)=1+log(E/E(0)),                                     (16)
```

the stronger limit `A/G_log(E)->infinity` holds, so the model eventually remains above the
logarithmic barrier and never exits. Meanwhile `theta->0`.

This model is the earlier scalar blowup profile rewritten in the history clock. The new point is
the exact accounting (15): neither finite ordinary-time mass nor finite kinetic loss supplies a
finite `sigma`-action budget.

## Why the material identity still cannot bound the full action

The missing orthogonal information is not recovered by integrating the known identities. To see
this without attributing an arbitrary path to Navier--Stokes, consider the following abstract
Hilbert realization of exactly the information carried by (4)--(8).

Let `H=R^3`, on its unit sphere put

```text
v(sigma)=(cos sigma,sin sigma,0),
log Theta_H(z)=log Theta_0+delta z_3,       delta>0.         (17)
```

Along the path,

```text
Theta_H(v(sigma))=Theta_0,
D log Theta_H(v)[v_sigma]=0,
r_H(v)=delta,
g_H=delta(0,0,1) perpendicular to v_sigma.                 (18)
```

Choose `0<Theta_0<exp(-delta)` and then take a sufficiently late tail of (10) on which
`Theta_0>sup theta`. Thus `Theta_H<1` on the unit sphere. The ray factor `phi` is strictly
decreasing from one to zero on `[1,infinity)`, so there is a unique smooth `x(sigma)>=1` satisfying

```text
phi(x(sigma))=theta(sigma)/Theta_0.                          (19)
```

Since `partial_sigma log theta=p-1`, equations (18)--(19) give

```text
D log Theta_H(v)[v_sigma]+[phi'(x)/phi(x)]x_sigma
 =p-1=Q/R^2-1.                                              (20)
```

Consequently the scalar energy/cubic history, ray factorization, material evaluation, and an
arbitrary positive orthogonal residual floor coexist algebraically. Its residual-speed action is

```text
integral_0^infinity r_H(v)||v_sigma||_H d sigma
 =delta integral_0^infinity d sigma=infinity,               (21)
```

while the kinetic-energy cost in (15) remains finite. This is not a construction of a PDE
trajectory. It proves narrowly that no contradiction, action upper bound, or exit theorem follows
from equations (2)--(9), the energy equality, and the cubic estimate alone.

## Euclidean extremizer compactness does not fill the gap

The smooth state family in
[dynamical-alignment-state-no-go.md](dynamical-alignment-state-no-go.md) also stays uniformly away
from the Euclidean maximizing value. If `W_1,W_2` are disjoint translates of `W_0` and
`W=W_1+2W_2`, then

```text
e(W)=5e_0,       D(W)=5D_0,       S(W)=9S_0.
```

For the positive sharp quotient, whose maximizing value is denoted by `J_*`,

```text
J(W)=S(W)/[e(W)^(3/4)D(W)^(3/4)],
```

one has exactly

```text
J(W)=[9/5^(3/2)]J(W_0)
    <=[9/5^(3/2)]J_*,       81<125.                         (22)
```

The relative factor is strictly below one. Amplitude and critical concentration leave `J`
unchanged, while the periodic concentrated states have super-Osgood efficiency and a fixed
positive full-residual lower bound. They are different initial data, not one history, but they
show that even quantitative compactness of Euclidean near-extremizers cannot receive arbitrary
dangerous states: a new trajectory theorem must first force near-maximization or control the
fixed-deficit branch directly.

## Exact missing lemma

A viable history theorem must add information not present above. At minimum it needs all of the
following on the expanding-domain, critically recentered profiles selected by high-enstrophy
episodes:

1. a spacetime modulation statement that is uniform in the concentration scale;
2. control of the orthogonal component in (5), or a finite upper budget for a coercive residual
   action such as `integral r(v)^2 d sigma`;
3. a quantitative exit estimate in `sigma` time with a uniform overshoot bound, so repeated
   re-entry cannot produce an unbounded ratio `A/G(E)`;
4. control of both vanishing-ray-factor branches, `x->3/4` and `x->infinity`, rather than only
   Euclidean near-extremizers.

The current Euclidean attainment theorem gives spatial compactness only for maximizing sequences.
It supplies none of these spacetime estimates. A residual floor without an action upper bound is
compatible with (15) and (21); a one-time exit without a uniform overshoot/re-entry estimate is
also insufficient for an Osgood envelope.

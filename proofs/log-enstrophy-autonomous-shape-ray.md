# The autonomous log-enstrophy shape--ray system

## Scope

This note rewrites the periodic Navier--Stokes equation exactly on every interval of strictly
positive enstrophy production. After normalizing enstrophy and using `sigma=log E` as time, the
dynamics close on a shape `v` and one amplitude-ray coordinate `x`. The shape velocity splits into
a normalized Euler field and an inviscid--viscous mismatch. Normalized kinetic energy then gives
an exact Lyapunov identity and a weighted budget for the threshold singularity.

The result is an identity along an actual smooth Navier--Stokes solution, not an abstract scalar
model. It gives necessary ultraviolet behavior and identifies the two ray-endpoint directions.
It does not bound the full sharp-quotient residual, prove a uniform exit or re-entry theorem,
continue arbitrary solutions, construct blowup, or solve the Clay Millennium problem.

## Normalization and the closed system

Let `u` be a `C-infinity` real mean-zero divergence-free solution on a periodic cube of side
length `L`, with viscosity `nu>0`. Every identity below is asserted on this smooth domain; no
claim that the displayed maps are vector fields on one fixed Sobolev completion is needed. Write

```text
Lambda=-Delta,       u_t=N(u)-nu Lambda u,
(a,b)_E=<curl a,curl b>_L2,
E(u)=(1/2)(u,u)_E.
```

On an interval where `R=E'>0`, put

```text
c=sqrt(2E),       v=u/c,       (v,v)_E=1,
S=(v,N(v))_E,     D=(v,Lambda v)_E,
sigma=log(E/E_0).                                            (1)
```

Quadratic homogeneity of `N` gives

```text
R=c^3 S-nu c^2 D,
sigma_t=R/E=2(cS-nu D).                                     (2)
```

In particular `S>0`. Use the ray coordinate from the fixed-ray saturation theorem,

```text
x=c/c_theta=3cS/(4nu D),       x>3/4.                       (3)
```

Differentiating `u=cv`, using `c_t/c=sigma_t/2`, and dividing by (2) yields

```text
v_sigma
 = [2x/(S(4x-3))]N(v)
   -[3/(2D(4x-3))]Lambda v
   -(1/2)v.                                                  (4)
```

The right side depends only on `(v,x)`: the viscosity and absolute enstrophy scale have
disappeared. Differentiating (3) in `sigma` closes the second coordinate,

```text
x_sigma/x
 =1/2+DS(v)[v_sigma]/S-DD(v)[v_sigma]/D.                    (5)
```

Equations (4)--(5) are the autonomous log-enstrophy shape--ray system on the positive-production
region. Both are ordinary identities along the PDE; no finite-dimensional truncation is used.

The critical efficiency also becomes a function of `(v,x)` alone. Direct substitution into
`A=Lnu R/E^2` gives

```text
A(v,x)=[3L S(v)^2/(4D(v))][(4x-3)/x^2].                    (6)
```

The already proved cubic-saturation factorization is

```text
theta(v,x)=Theta(v)(4x-3)/x^4.                              (7)
```

Thus the same augmented phase portrait carries both critical efficiency and cubic saturation,
but with different ray factors.

## Exact Euler--mismatch decomposition

Define two tangent directions on the smooth normalized enstrophy sphere,

```text
Y(v)=N(v)/(2S)-(1/2)v,
Z(v)=N(v)/S-Lambda v/D.                                    (8)
```

Indeed,

```text
(v,Y(v))_E=0,       (v,Z(v))_E=0.                           (9)
```

Algebra in (4) gives the exact decomposition

```text
v_sigma=Y(v)+[3/(2(4x-3))]Z(v).                            (10)
```

The first field is the enstrophy-normalized Euler shape flow. If viscosity is set to zero and the
Euler solution is parametrized by its log enstrophy, its normalized shape obeys `v_sigma=Y(v)`.
The second field measures failure of the nonlinear and viscous directions to be proportional.

For a fixed smooth shape, (10) makes the two ray endpoints explicit:

```text
x->infinity:       v_sigma->Y(v),

(4x-3)v_sigma
  ->(3/2)Z(v)      as x->3/4+.                              (11)
```

Along a varying sequence, the first limit additionally requires
`||Z(v)||_E/(4x-3)->0`; equation (10), rather than the fixed-shape shorthand, is the uniform
statement. Near the production threshold, use the fast time `d tau/d sigma=1/(4x-3)`. Then, at
each fixed smooth shape for which the displayed quantities are finite, the rescaled shape
direction has the pointwise algebraic boundary value `(3/2)Z(v)`. This is not a Sobolev-scale
mapping or uniform extension theorem.

The threshold field never vanishes at a positive-stretching shape. Kinetic-energy cancellation
and the normalization in (1) give

```text
<v,N(v)>_L2=0,       <v,Lambda v>_L2=1,
<v,Z(v)>_L2=-1/D.                                          (12)
```

Let `kappa_0=2pi/L` be the first nonzero wave number. Cauchy--Schwarz and Poincare imply

```text
||Z(v)||_E
 >=kappa_0/[D sqrt(2K(v))]
 >=kappa_0^2/D,       K(v)=(1/2)||v||_2^2.                 (13)
```

Consequently

```text
||v_sigma-Y(v)||_E
 >=3kappa_0^2/[2D(4x-3)].                                  (14)
```

This is not a uniform speed floor because dangerous sequences may have `D->infinity`. It states
exactly how ultraviolet escape can weaken the threshold mismatch.

## A strict kinetic Lyapunov identity

Pair (10) with `v` in kinetic `L2`. Equation (12) and
`<v,Y(v)>_L2=-K(v)` give

```text
K(v)_sigma
 =-K(v)-3/[2D(v)(4x-3)].                                   (15)
```

Thus normalized kinetic energy is strictly decreasing on every positive-production interval.
For `sigma_1>sigma_0`, the integrating-factor identity is

```text
e^(sigma_1-sigma_0)K(v(sigma_1))
 +(3/2) integral_(sigma_0)^(sigma_1)
      e^(s-sigma_0)/[D(v(s))(4x(s)-3)] ds
 =K(v(sigma_0)).                                            (16)
```

Both terms on the left are nonnegative. This is a PDE-specific weighted budget absent from the
abstract Hilbert countermodel in the preceding history note. It controls the inverse threshold
stiffness, not the sharp-quotient residual action.

The same identity follows directly from physical energy dissipation because

```text
K(u)=2E K(v),       K(u)_t=-2nu E,
```

but (15)--(16) locate that dissipation exactly in the autonomous shape--ray phase portrait.

## Desingularizing both ray endpoints

The threshold singularity in (10) comes from the log-enstrophy clock, not from physical time.
On the smooth positive-stretching domain define

```text
H(v)=log[S(v)/D(v)],       B(v)=DH(v)[Y(v)],
C(v)=DH(v)[Z(v)],          y=4x-3.                          (17)
```

Equations (5) and (10) become

```text
x_sigma/x=1/2+B(v)+3C(v)/(2y).                              (18)
```

Define the palinstrophy clock directly in physical time by

```text
d tau/dt=2nu D(v)/3.                                        (19)
```

On `y>0`, equations (2)--(3) then give `d tau/d sigma=1/y`. More importantly, (19) remains
nonsingular at `y=0`. The identities

```text
c_t/c=nu D y/3,       y+3=3cS/(nu D)
```

and the physical-time equation for `v=u/c` give directly, without division by `R`,

```text
v_tau=yY(v)+(3/2)Z(v),

y_tau=(y+3){y[1/2+B(v)]+(3/2)C(v)},

K(v)_tau=-yK(v)-3/[2D(v)].                                  (20)
```

Indeed, logarithmically differentiating `y+3=3cS/(nu D)` in `tau` gives

```text
y_tau/(y+3)=c_tau/c+DH(v)[v_tau]
               =y[1/2+B(v)]+(3/2)C(v).
```

Thus (20) is the actual smooth PDE system wherever `S>0`, including at `y=0`; no use of the
singular `sigma` clock is made at the boundary. There,

```text
v_tau=(3/2)Z(v),       y_tau=(9/2)C(v),
K(v)_tau=-3/[2D(v)].                                        (21)
```

The crossing scalar has a direct PDE meaning. Since

```text
y=3R/(nu c^2D),
```

differentiation at a time with `R=E'=0` and `S>0` gives

```text
E''=nu^2 c^2D^2 C(v).                                       (22)
```

Thus `C<0` means that the threshold point is a strict local enstrophy maximum, whereas `C>0`
means it is a strict local minimum. More quantitatively, suppose that while `0<y<=y_0`,

```text
C(v)<=-c_0<0,       |1/2+B(v)|<=M,
y_0 M<=3c_0/4.                                               (23)
```

Then (20) gives

```text
y_tau<=-9c_0/4.                                              (24)
```

Starting at `tau_0` with `0<y_i=y(tau_0)<=y_0`, either smooth existence or one of the hypotheses
in (23) fails first, or the trajectory reaches `y=0` by

```text
tau=tau_0+4y_i/(9c_0).                                      (25)
```

If smooth existence and (23) persist through that interval, threshold exit is therefore
unconditional on the interval. The realized smooth segment accumulates at most
`4y_i^2/(9c_0)` units of `sigma`, because `d sigma/d tau=y<=y_i` while (24) holds. This is a
conditional threshold-exit theorem: the missing global input is persistence of the sign and
scale-uniform size of `C`, not the clock singularity.

The other endpoint is compactified without changing the `sigma` clock. Put `r=1/x`. Then

```text
v_sigma=Y(v)+[3r/(2(4-3r))]Z(v),

r_sigma=-r{1/2+B(v)+[3r/(2(4-3r))]C(v)}.                    (26)
```

At each fixed smooth shape, (26) has a pointwise algebraic extension to `r=0`; the boundary is
invariant, its tangential dynamics are `v_sigma=Y(v)`, and its normal linear coefficient is
`-[1/2+B(v)]`. Uniform control along an ultraviolet sequence still requires bounds on `Z`, `B`,
and `C`. Equations (20) and (26) therefore replace the two formal ray limits by exact regular
endpoint systems without asserting the estimates needed to use them globally.

## Universal spectral escape

Fourier Cauchy--Schwarz on a normalized shape gives

```text
1=||v||_E^4 <=||v||_2^2 ||Lambda v||_2^2=2K(v)D(v).        (27)
```

Physical kinetic energy is nonincreasing. Therefore, for every later smooth time, whether or not
enstrophy is monotone there,

```text
K(v(t))=K(u(t))/[2E(t)] <=K(u(t_0))/[2E(t)],

D(v(t)) >=1/[2K(v(t))] >=E(t)/K(u(t_0)).                   (28)
```

If `u` is a maximal periodic strong solution with finite terminal time, the standard `H1`
continuation criterion forces `E(t)->infinity` as the terminal time is approached. The criterion
and this exact implication are recorded in
[critical-efficiency-barrier.md](critical-efficiency-barrier.md). Hence its enstrophy-normalized
shapes satisfy

```text
K(v(t))->0,       D(v(t))->infinity.                        (29)
```

This is a universal ultraviolet escape, independent of selecting super-Osgood spikes. The earlier
bounded-defect lower bound contains additional information about `A`; (28) instead uses only the
energy equality and spectral interpolation.

## What remains open

Equations (4)--(29) sharpen the missing dynamical lemma but do not supply it. In the threshold
branch, the weighted budget permits `D(4x-3)` to grow rapidly enough that the mismatch cost is
integrable, while the endpoint system supplies no sign for `C`. In the large-`x` branch,
convergence to normalized Euler dynamics is not uniform without control of `Z/[4x-3]`, and the
compactified normal exponent has no known sign or time average. Neither statement bounds the
component of `D log Theta(v)` orthogonal to the trajectory.

A successful continuation argument must now exploit additional structure of the autonomous
system: for example, a scale-uniform sign theorem for `C` near `y=0`, a normal-hyperbolicity
estimate for `1/2+B` near `r=0`, a scale-uniform observability estimate for `(Y,Z)`, or a coercive
functional whose derivative controls the full residual. No such estimate is proved here.

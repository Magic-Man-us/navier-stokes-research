# Fixed-ray saturation and the tangential obstruction

## Scope

This note isolates exact algebra on one positive amplitude ray and identifies the
first quantity on that ray that is not controlled by the radial coefficients. It
does not prove an unconditional continuation theorem, claim novelty, or construct
a singular solution. It does not solve the Clay Millennium problem.

Let the periodic cube have side length `L` and viscosity `nu>0`. Work on
mean-zero divergence-free fields, where the enstrophy form is an inner product;
equivalently, quotient arbitrary periodic fields by their constant modes. Write

```text
Lambda = -Delta,
F(u) = N(u) - nu Lambda u,
(a,b)_E = <curl a,curl b>_L2,
E(u) = (1/2)(u,u)_E,
R(u) = DE(u)[F(u)] = (u,F(u))_E.
```

Here `N` is the projected quadratic Navier--Stokes nonlinearity in the repository's
sign convention. For a nonconstant shape `v`, define

```text
e = E(v) > 0,
S = (v,N(v))_E,
D = (v,Lambda v)_E > 0.
```

Then, for positive amplitude `c`,

```text
E(c v) = e c^2,
R(c v) = S c^3 - nu D c^2.                                  (1)
```

The rigorous periodic-cube cubic estimate is

```text
R(u) <= gamma nu^-3 E(u)^3,
gamma = 27/(8 pi^4).                                        (2)
```

The normalization and side-length transfer of (2) are recorded in
[super-osgood-blowup-concentration.md](super-osgood-blowup-concentration.md).

## Exact saturation on a fixed ray

Normalize instantaneous production by the cubic upper bound:

```text
theta(u) = nu^3 R(u)/[gamma E(u)^3].                         (3)
```

On the ray (1),

```text
theta(c v)
  = [nu^3/(gamma e^3)] [S/c^3 - nu D/c^4].                  (4)
```

If `S<=0`, then `R(c v)<0` for every `c>0`, so the ray contains no positive
production. Suppose `S>0`. Positive production begins at `c=nu D/S`, while

```text
d theta(c v)/dc
  = [nu^3/(gamma e^3 c^5)] [4 nu D - 3 S c].                (5)
```

The unique positive maximum is therefore

```text
c_theta = 4 nu D/(3S),

theta_max(v) = 27 S^4/(256 gamma e^3 D^3).                  (6)
```

The maximizing amplitude is proportional to viscosity, but the maximum is
viscosity independent. At `c=c_theta`, put `R=R(c_theta v)`. The two terms in
(1) obey

```text
S c_theta^3 = 4R,
nu D c_theta^2 = 3R.                                        (7)
```

Consequently

```text
E_theta = 16 e nu^2 D^2/(9 S^2),
R_theta = 16 nu^3 D^3/(27 S^2),
A_theta = L nu R_theta/E_theta^2
        = 3 L S^2/(16 e^2 D).                               (8)
```

The cubic estimate holds at every amplitude on this ray exactly when
`theta_max<=1`, equivalently

```text
S^4 <= (256 gamma/27) e^3 D^3.                              (9)
```

For the published `gamma`, (9) becomes

```text
S^4 <= (32/pi^4) e^3 D^3.
```

If conventional palinstrophy is `P(v)=D/2`, its positive fourth root is

```text
S <= (4/pi) e^(3/4) P(v)^(3/4).                             (10)
```

Thus fixed-ray optimization recovers the same stretching--dissipation algebra
as the cubic estimate. It does not show that the published prefactor is attained
by a shape or sustained by Navier--Stokes evolution.

## The second-derivative ray coefficients

Let

```text
B = N'_v[N(v)],
C = N'_v[Lambda v] + Lambda N(v).
```

The complete-support second derivative has the exact form

```text
E''(c v) = q4 c^4 + nu q3 c^3 + nu^2 q2 c^2,                (11)

q4 = (N(v),N(v))_E + (v,B)_E,
q3 = -2(N(v),Lambda v)_E - (v,C)_E,
q2 = (Lambda v,Lambda v)_E + (v,Lambda^2 v)_E.              (12)
```

These are the coefficients implemented in
[diagnostics.py](../src/ns_persistence/diagnostics.py) and derived with every
generated mode retained in
[exact-rank-three-instantaneous.md](exact-rank-three-instantaneous.md). Define

```text
Q = E E'' - 2R^2.
```

Substitution of (1) and (11) gives

```text
Q(c v) = c^4 [alpha c^2 + nu beta c + nu^2 delta],          (13)

alpha = e q4 - 2S^2,
beta  = e q3 + 4SD,
delta = e q2 - 2D^2.                                        (14)
```

Equations (1) and (5)--(8), considered only as radial identities in the amplitude
`c`, contain none of `q4,q3,q2`. The radial identities alone therefore cannot
evaluate (13) or determine the sign of `Q`; those evaluations require additional
shape data. This is not an assertion that the coefficients are algebraically
independent under every Navier--Stokes constraint.

The normalized heterochiral shape in
[test_sparse_triad.py](../tests/test_sparse_triad.py) gives an exact example. Set

```text
s = [sqrt(17)-1]/8.
```

Its closed coefficients satisfy

```text
e = 2(1+s)/(2+s),
D = 4(1+2s)/(2+s),
q3 = -10S,
q2 = 8(1+4s)/(2+s),
q4/S^2 = 2(1+s)(2+s)/s.
```

Substitution at `c=c_theta` reduces entirely inside `Q(sqrt(17))`:

```text
Q_theta/R_theta^2
  = 16e q4/S^2 - 120e/D + 9e q2/D^2 - 2
  = 138 + 34 sqrt(17) > 278.                                (14a)
```

The final inequality is exact because `19652=34^2*17` is greater than
`19600=140^2`. This example shows that the tangential remainder below can be
strongly positive; it does not supply a bound for general shapes.

## Exact integer-dilation laws

For a positive integer `n`, set `v_n(x)=v(nx)` on the same periodic cube. Exact
periodic change of variables and derivative counting give

```text
e_n  = n^2 e,
S_n  = n^3 S,
D_n  = n^4 D,
q4_n = n^4 q4,
q3_n = n^5 q3,
q2_n = n^6 q2.                                               (15)
```

In particular,

```text
c_theta,n = n c_theta.                                      (16)
```

The undilated shape has the same kinetic energy after composition with `nx`,
while its palinstrophy gains `n^4`. Including the optimized amplitude gives

```text
K_theta,n = n^2 K_theta,
E_theta,n = n^4 E_theta,
R_theta,n = n^6 R_theta,
P_theta,n = n^6 P_theta,
Q_theta,n = n^12 Q_theta.                                   (17)
```

Therefore

```text
theta_max,n = n^-6 theta_max,
A_theta,n = n^-2 A_theta,
(Q/R^2)_theta,n = (Q/R^2)_theta,
A_dot_theta,n = A_dot_theta.                                (18)
```

The last identity follows from `A_dot=L nu Q/E^3`. Pure spatial dilation raises
palinstrophy but moves farther from cubic saturation and lowers critical
efficiency. This agrees with the independent spectral dilation checks in
[test_sparse_triad.py](../tests/test_sparse_triad.py).

## Tangential directional-derivative decomposition

Fix a smooth `u=c_theta v` with `R=R(u)>0`. Remove the component of the smooth
Navier--Stokes vector field normal to the enstrophy level:

```text
F_T = F - [R/(2E)]u.                                        (19)
```

Since `DE(u)[F]=R` and `DE(u)[u]=2E`, this is an admissible smooth tangent:

```text
DE(u)[F_T] = 0.                                             (20)
```

Write

```text
X = S c_theta^3 = 4R,
Y = nu D c_theta^2 = 3R.
```

Radial differentiation at the maximizing amplitude gives

```text
DR(u)[u] = 3X - 2Y = 6R.                                    (21)
```

Linearity of the directional derivative and `F=[R/(2E)]u+F_T` now give

```text
E'' = DR(u)[F],
E'' = 3R^2/E + DR(u)[F_T],

Q/R^2 = 1 + E DR(u)[F_T]/R^2.                               (22)
```

Equation (22) is the tangential obstruction. The fixed-ray optimum determines
the radial term exactly, but no radial identity fixes the sign or size of the
directional derivative `DR(u)[F_T]`.

Suppose `u=c_theta v` is also a constrained critical point in the explicit
directional sense

```text
DR(u)[h] = 0
```

for every admissible smooth tangent `h` satisfying `DE(u)[h] = 0`. Since `F_T`
is such a tangent, `DR(u)[F_T]=0`, and hence

```text
Q/R^2 = 1.                                                   (23)
```

The same conclusion holds when the ray is critical for the amplitude-reduced
functional `theta_max` under every tangential shape variation. The envelope
theorem combines that tangential stationarity with the radial stationarity in
(6), making `theta` stationary at `u`. For an admissible tangent `h`, the
fixed-enstrophy condition removes the derivative of the denominator in (3), so
`D theta(u)[h]=[nu^3/(gamma E^3)]DR(u)[h]`. Therefore the explicit constrained
condition above holds. A logarithmic slope equal to one is not an Osgood bound.

## Exact full-residual projection identity

The obstruction can be stated as an exact Hilbert-space projection. Normalize
the shape by

```text
s = ||u||_E,       v = u/s,       ||v||_E=1.
```

At the instant `u=c_theta v`, its normalized material velocity is

```text
v_dot = F_T/s.                                                (23a)
```

Indeed, `s_dot/s=R/(2E)`, so differentiating `v=u/s` gives (23a). The
amplitude derivative of `theta` vanishes at `c_theta`. The envelope theorem and
(22), applied to the remaining shape derivative, therefore give

```text
D log Theta(v)[v_dot]
  = (R/E)[Q/R^2-1].                                          (23b)
```

Suppose the full residual `D log Theta(v)` extends continuously to the real
enstrophy Hilbert space, and let `g_v` be its Riesz representative. Thus

```text
D log Theta(v)[h] = (g_v,h)_E,
r(v) = ||g_v||_E.
```

If `v_dot` is nonzero, orthogonal projection onto its span gives the exact
Pythagorean identity

```text
rho = (R/E)[Q/R^2-1],

r(v)^2
  = rho^2/||v_dot||_E^2
    + ||g_v-[rho/||v_dot||_E^2]v_dot||_E^2.                  (23c)
```

Consequently the trajectory scalar supplies only the lower bound

```text
r(v) >= |rho|/||v_dot||_E.                                  (23d)
```

Small `rho`, including `rho=0`, does not upper-bound the full residual: the
orthogonal term in (23c) is unobserved. A trajectory-to-stationarity argument
must therefore prove an additional alignment estimate controlling that term,
or test enough independent material directions to recover the full dual norm.
This is a logical limitation of the scalar observable, not a claim that an
arbitrary residual vector can occur at a Navier--Stokes state.

## Correct logarithmic identities and the general barrier

On a smooth interval where `R=E'>0`, both `E` and `A=L nu R/E^2` are positive.
Direct differentiation gives the two distinct identities

```text
Q/R^2 = d log A/d log E,

A Q/R^2 = d A/d log E.                                     (24)
```

Since `A=(gamma L/nu^2) theta E`, there is also

```text
d log theta/d log E = Q/R^2 - 1.                            (25)
```

Let `G:(0,infinity)->(0,infinity)` be positive, nondecreasing, and `C1`, and
assume it is an Osgood envelope:

```text
integral^infinity d xi/[xi G(xi)] = infinity.               (26)
```

In the dangerous region `A>=G(E)`, positivity of `G` implies `R>0`, and

```text
d[A-G(E)]/dt
  = (R/E) [A Q/R^2 - E G'(E)].                              (27)
```

Thus, if `A<=G(E)` initially and the additional estimate

```text
A Q/R^2 <= E G'(E)                                         (28)
```

holds whenever `A>=G(E)`, a first-crossing argument makes `A<=G(E)` forward
invariant. The reviewed Osgood theorem in
[critical-efficiency-osgood-criterion.md](critical-efficiency-osgood-criterion.md)
then bounds enstrophy and gives continuation. For the logarithmic barrier
`G(E)=C0[1+log(E/E0)]` in its dangerous region `E>=E0`, (28) reduces to

```text
A Q/R^2 <= C0.
```

Estimate (28) is not proved here. Formula (22) identifies the tangential PDE
directional derivative that any proof of it must control.

## Scalar limitation

The scalar model from
[critical-efficiency-osgood-criterion.md](critical-efficiency-osgood-criterion.md)
shows why positivity or qualitative decay is insufficient. Let

```text
E(t) = M (T-t)^(-alpha),       1/2 < alpha < 1,
p = (1-alpha)/alpha in (0,1).                                (29)
```

With a nonnegative kinetic energy chosen so that `K'=-2 nu E`, the total
enstrophy integral is finite. For sufficiently large `M`, the cubic estimate
also holds. Nevertheless exact differentiation gives

```text
Q/R^2 = p,
A proportional to E^p,
theta proportional to E^(p-1) -> 0,                          (30)
```

while `E->infinity` at `T`. Thus a positive subunit logarithmic slope, increasing
`A`, and saturation decreasing to zero remain compatible with scalar blowup and
finite energy loss. This model is not a Navier--Stokes solution.

## Falsifiable next target

Define the normalized shape functional

```text
Theta(v) = max_(c>0) theta(c v)
         = 27 S(v)^4/[256 gamma e(v)^3 D(v)^3].              (31)
```

At a stationary ray of `Theta` and `c=c_theta`, equations (23)--(25) force

```text
d log theta/dt = (R/E)[Q/R^2-1] = 0.                        (32)
```

The first material derivative therefore cannot distinguish immediate depletion
from continued saturation. The next explicit quantity is

```text
d^2 log theta/dt^2
  = d/dt {(R/E)[Q/R^2-1]}.                                  (33)
```

Writing `E'''=dE''/dt`, one has

```text
Q' = E E''' - 3R E'',

d[Q/R^2]/dt = Q'/R^2 - 2Q E''/R^3.                          (34)
```

At the stationary value `Q=R^2`, (33) reduces exactly to

```text
d^2 log theta/dt^2 = E'''/R - 5E''/E.                       (35)
```

This gives a falsifiable next experiment: compute stationary or certified
near-stationary `Theta` shapes at increasing fixed bandwidth, then independently
recompute complete-support `E,E',E'',E'''`, (22), and (35) under strict
dealiasing and resolution transfer. One stationary candidate with nonnegative
(35) falsifies uniform immediate depletion. Stable negative values would only
motivate a quantitative rapid-exit estimate; they would not themselves provide
the Osgood-scale decay required for continuation.

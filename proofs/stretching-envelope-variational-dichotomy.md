# The constrained stretching envelope and the stationary-shape dichotomy

## Scope

This note studies a different variational problem from direct maximization of
the fixed-ray functional `Theta`. On a fixed three-dimensional periodic cube,
maximize vortex stretching under normalized enstrophy and an upper bound on
the homogeneous `H2` norm. The direct problem is compact, its positive
maximizers use the entire `H2` budget, and they satisfy a full constrained
Euler--Lagrange equation.

The multiplier ratio in that constrained equation is not fixed at an arbitrary
cap. Full stationarity of `Theta` requires one additional scalar identity, but
every finite local maximum of the scalar envelope forces that identity even
when the envelope is not differentiable. Thus the result gives a sharp
finite-attainment-versus-ultraviolet-escape dichotomy, while deciding neither
which branch occurs nor the unconditional existence or nonexistence of positive
full stationary shapes. It also does not prove an `R3` rigidity theorem, does
not prove an Osgood estimate, and does not solve the Clay Millennium problem.

## Setting

Work over the real Hilbert spaces of mean-zero divergence-free fields on the
flat cube `T_L^3`. Set

```text
kappa_0 = 2pi/L,
(f,g)_E = <curl f,curl g>_L2,
e(v) = (1/2)||v||_E^2,
S(v) = integral omega_i omega_j partial_j v_i dx,
D(v) = (v,Lambda v)_E = ||v||_(dot H2)^2,
omega = curl v,       Lambda=-Delta.                           (1)
```

Parseval normalization is immaterial provided it is used consistently. Mean
zero gives

```text
D(v) >= kappa_0^2 ||v||_E^2.                                  (2)
```

For a cap `D_0>0`, define

```text
C(D_0) = {v in H2_(sigma,0) : e(v)=1/2, D(v)<=D_0},

M(D_0) = max {S(v) : v in C(D_0)}                              (3)
```

when the constraint set is nonempty. The use of `max` in (3) is justified
below.

## Attainment, positivity, and saturation

### Theorem 1

The stretching envelope has the following exact alternatives.

1. If `D_0 < kappa_0^2`, then `C(D_0)` is empty.
2. If `D_0 = kappa_0^2`, then `C(D_0)` is nonempty and
   `M(D_0)=0`.
3. If `D_0 > kappa_0^2`, then there is a real mean-zero divergence-free
   `v_* in H2` such that

   ```text
   ||v_*||_E=1,
   S(v_*) = M(D_0) > 0,
   D(v_*) = D_0.                                               (4)
   ```

In particular, the positive supremum is attained and every maximizer uses the
entire dissipation budget.

### Direct-method proof of attainment

The constraint (3) bounds the homogeneous `H2` norm. Mean zero converts this
to an inhomogeneous `H2` bound. Given a maximizing sequence, reflexivity and
Rellich compactness give, after taking a subsequence,

```text
v_j -> v weakly in H2,
v_j -> v strongly in H1.                                      (5)
```

The strong convergence passes `||v||_E=1`; weak lower
semicontinuity gives `D(v)<=D_0`. The real, mean-zero, and divergence-free
constraints are closed.

It remains to pass the cubic functional. The first derivatives of `v_j-v`
converge strongly in `L2` and remain bounded in `H1`, hence in `L6`.
Interpolation gives

```text
partial v_j -> partial v strongly in L3.                       (6)
```

Expanding the difference of the three derivative factors in `S` and applying
Holder with `(L3,L3,L3)` proves `S(v_j)->S(v)`. Thus `S` is sequentially
continuous for bounded weak-`H2` sequences, and the maximum in (3) is
attained. The same estimates bound `S` on `C(D_0)`.

### The threshold and strict positivity

Equation (2) proves emptiness below the Poincare floor. Equality in (2) forces
the Fourier support onto the first Laplacian eigenspace, so
`Lambda v=kappa_0^2v`. Every divergence-free Laplacian eigenfield has zero
stretching:

```text
S(v)
 = (v,N(v))_E
 = (Lambda v,N(v))_L2
 = kappa_0^2 (v,P(v cross omega))_L2
 = kappa_0^2 integral v dot (v cross omega) dx
 = 0.                                                         (7)
```

This proves the equality case.

For strict positivity above the floor, rescale the exact cyclic field from
[canonical-cubic-orbit.md](canonical-cubic-orbit.md) to side length `L`. With
positive amplitudes `a,b`, its invariants are

```text
e = kappa_0^2(3a^2+12b^2),
D = kappa_0^4(6a^2+48b^2),
S = 12 kappa_0^3 a^2 b/sqrt(L^3).                             (8)
```

Set

```text
a^2 = 1/(6kappa_0^2) - 4b^2.                                 (9)
```

For every sufficiently small `b>0`, equations (8)--(9) give

```text
e=1/2,
D=kappa_0^2+24kappa_0^4b^2,
S>0.                                                          (10)
```

Thus every `D_0>kappa_0^2` admits a feasible positive-stretching field, and
the attained maximum is positive.

## A compactly supported positive-stretching bubble

The saturation proof needs a localized profile with a verified sign. The
following construction makes that input explicit.

### Lemma 2

There is a real `W in C_c^infinity(R3;R3)` such that

```text
div W=0,       integral W dx=0,       ||W||_E=1,       S(W)>0. (11)
```

#### Proof

First define the Schwartz vector potential

```text
A(x,y,z)
 = -(0, x^3 z^2, x^3 y^3 z^2) exp[-(x^2+y^2+z^2)],

W_infinity = curl A.                                          (12)
```

Direct polynomial differentiation writes the stretching integrand as a
polynomial times `exp(-3|x|^2)`. Using

```text
integral_R x^(2m) exp(-3x^2) dx
 = (2m-1)!!/[2^m 3^m] sqrt(pi/3)                              (13)
```

and the vanishing of every odd moment gives the exact value

```text
S(W_infinity) = 185/7776 (pi/3)^(3/2) > 0.                    (14)
```

The companion exact-arithmetic test differentiates (12), forms both curls and
the complete cubic contraction, and independently obtains the rational
coefficient `185/7776` in (14).

Let `chi_R` be a smooth compactly supported cutoff equal to one on the ball of
radius `R`, with the usual rescaled derivative bounds, and put

```text
A_R=chi_R A,       W_R=curl A_R.                              (15)
```

Because `A` is Schwartz, `A_R->A` in `H3(R3)`, hence
`W_R->W_infinity` in `H2(R3)`. The cubic functional is continuous in `H2`, so
`S(W_R)>0` for all sufficiently large `R`. Each `W_R` is smooth, compactly
supported, and divergence-free. Moreover
`integral (W_R)_i=integral div(x_iW_R)=0`. Normalize one such `W_R` by its
positive enstrophy norm. Amplitude normalization preserves the sign and proves
(11).

## No interior local maximum

For a nonzero `v in H2_(sigma,0)`, introduce the amplitude-invariant
functional

```text
J(v) = S(v)/||v||_E^3.                                       (16)
```

### Lemma 3

The functional `J` has no `H2`-local maximum.

#### Proof

Suppose that a normalized `v` were an `H2`-local maximum. Since `J` is
continuously differentiable on the nonzero `H2` fields,

```text
DJ(v)[h] = DS(v)[h] - 3S(v)(v,h)_E = 0                       (17)
```

for every real smooth divergence-free `h`, and then by continuity for every
`h in H2_(sigma,0)`.

Choose a point `x_0` that is a common Lebesgue point of the finitely many
components of `grad v` and `omega`. Insert the compact profile of Lemma 2 into
a sufficiently small flat torus chart:

```text
W_lambda(x) = lambda^(1/2) W(lambda(x-x_0)).                  (18)
```

For all sufficiently large `lambda`, zero extension gives a smooth periodic
mean-zero divergence-free field. Exact change of variables gives

```text
||W_lambda||_E=1,
D(W_lambda)=lambda^2D(W),
S(W_lambda)=lambda^(3/2)S(W),
||W_lambda||_H2 <= C_W lambda.                                (19)
```

Let `eta_lambda=curl W_lambda`. Direct differentiation of the cubic gives

```text
D^2S(v)[W_lambda,W_lambda]
 = 2 integral [
     eta_lambda,i eta_lambda,j partial_j v_i
   + eta_lambda,i omega_j partial_j W_lambda,i
   + omega_i eta_lambda,j partial_j W_lambda,i] dx.           (20)
```

Each summand in (20) is a finite sum of terms

```text
integral F(x) lambda^3 K(lambda(x-x_0)) dx,                   (21)
```

where `F` is a component of `grad v` or `omega` and `K` is a bounded compactly
supported function determined by `W`. The Lebesgue-point property and the
change of variables in (21) show that every term converges to
`F(x_0) integral K`; in particular,

```text
|D^2S(v)[W_lambda,W_lambda]| <= C_v,W                         (22)
```

uniformly for large `lambda`.

Write

```text
q_lambda=(v,W_lambda)_E,       |q_lambda|<=1,
B_lambda=(1/2)D^2S(v)[W_lambda,W_lambda]=O(1).                 (23)
```

Since `S` is cubic, equations (17) and (19) give the exact numerator

```text
S(v+bW_lambda)
 = S(v) + 3bS(v)q_lambda + b^2B_lambda
   + b^3 lambda^(3/2)S(W).                                   (24)
```

Also

```text
||v+bW_lambda||_E^3
 = (1+2bq_lambda+b^2)^(3/2)
 = 1+3bq_lambda+O(b^2),                                      (25)
```

where the remainder is uniform for `|q_lambda|<=1` and small `b`. Subtracting
`J(v)` after placing (24)--(25) over the same positive denominator yields

```text
J(v+bW_lambda)-J(v)
 = [b^3lambda^(3/2)S(W)+O(b^2)]
   /(1+2bq_lambda+b^2)^(3/2).                                (26)
```

Choose

```text
b=lambda^(-p),       1 < p < 3/2.                            (27)
```

The perturbation tends to zero in `H2` because

```text
b||W_lambda||_H2=O(lambda^(1-p))->0.                          (28)
```

Meanwhile the positive term in (26) has order
`lambda^(3/2-3p)`, while the possibly adverse quadratic term has order
`lambda^(-2p)`. Their ratio is `lambda^(3/2-p)->infinity`.
Thus (26) is positive for all sufficiently large `lambda`, contradicting
local maximality.

### Completion of constraint saturation

Let `v_*` attain the positive maximum in Theorem 1 and suppose
`D(v_*)<D_0`. For every `u` in a sufficiently small `H2` neighborhood of
`v_*`, the normalized field

```text
u_hat=u/||u||_E                                                (29)
```

still satisfies `D(u_hat)<D_0`. Since `S(u_hat)=J(u)`, global maximality of
`v_*` on (3) would make `v_*` an `H2`-local maximum of `J`, contradicting
Lemma 3. Hence `D(v_*)=D_0`, completing Theorem 1.

## Full constrained Euler--Lagrange equation

### Theorem 4

Let `D_0>kappa_0^2`, and let `v_*` be any maximizer from Theorem 1. There are
real multipliers `alpha` and `mu` with `mu >= 0` such that, for every real
`h in H2_(sigma,0)`,

```text
DS(v_*)[h] = alpha De(v_*)[h] + mu DD(v_*)[h],                (30)

De(v_*)[h]=(v_*,h)_E,
DD(v_*)[h]=2(h,Lambda v_*)_E.                                (31)
```

The multipliers obey

```text
alpha = 3S - 2mu D_0,       S=S(v_*)>0.                       (32)
```

#### Constraint qualification and proof

The three functionals are continuously differentiable on `H2`. The equality
gradient `De(v_*)` is nonzero. If `DD(v_*)` were a scalar multiple of
`De(v_*)`, then the weak Fourier equation would give
`Lambda v_*=c v_*` for a positive scalar `c`. Equation (7), with `c` in place
of `kappa_0^2`, would then give `S(v_*)=0`, contradicting Theorem 1.

Thus `De(v_*)` and `DD(v_*)` are linearly independent. Equivalently, there is
an equality-tangent direction in which `D` decreases, so the active inequality
satisfies the Mangasarian--Fromovitz constraint qualification. The Banach-space
KKT theorem applied to maximization with `D-D_0<=0` gives (30) with
`mu>=0`. Testing (30) with the amplitude direction `h=v_*` uses

```text
DS(v_*)[v_*]=3S,
De(v_*)[v_*]=1,
DD(v_*)[v_*]=2D_0,                                           (33)
```

and proves (32).

This is a full variational identity, not an actual-absent-mode condition. The
actual-absent `DS=0` equations used in finite-support obstructions are only
some consequences of (30); by themselves they neither imply (30) nor
determine its two multipliers.

## The scalar envelope and `Theta`

For `d>kappa_0^2`, abbreviate `M(d)=M(D_0)` with `D_0=d` and set

```text
Phi(d) = M(d)^4/d^3.                                         (34)
```

### Proposition 5: continuity and strict increase

The function `M` is finite and continuous on `[kappa_0^2,infinity)`, positive
and strictly increasing on `(kappa_0^2,infinity)`.

For upper semicontinuity, take caps `d_j->d` and corresponding maximizers.
They are uniformly bounded in `H2`; the direct-method limit is feasible at
cap `d` and retains the limiting stretching, so
`limsup M(d_j)<=M(d)`.

The same argument at the right endpoint `d=kappa_0^2` puts every limit in the
first eigenspace, where (7) gives zero stretching. Since `M>=0`, this proves
`M(d)->0=M(kappa_0^2)` as `d` decreases to the Poincare floor.

For the reverse inequality when `d_j<d`, choose a maximizer `v` at `d`.
The real first eigenspace has dimension greater than one, so it contains a
normalized field `z` with `(v,z)_E=0`. Since `Lambda z=kappa_0^2z`, also
`(v,Lambda z)_E=0`. The curve

```text
v_t=sqrt(1-t^2)v+t z                                         (35)
```

has enstrophy norm one and

```text
D(v_t)=(1-t^2)d+t^2kappa_0^2.                                (36)
```

It reaches every cap just below `d` and converges to `v`, so continuity of
`S` gives the required lower semicontinuity. Caps above `d` contain the old
feasible set and need no construction.

If `d_2>d_1` and `M(d_2)=M(d_1)`, a maximizer at `d_1` would also maximize at
`d_2` while leaving slack in its `D` constraint. This contradicts Theorem 1,
so the increase is strict.

Set `Phi(kappa_0^2)=0`. Proposition 5 makes this extension continuous on
`[kappa_0^2,infinity)`.

### Exact scalar reduction

On `||v||_E=1`, one has `e=1/2`, and therefore

```text
Theta(v) = 27 S(v)^4/[32 gamma D(v)^3].                       (37)
```

For a field with `D(v)=d`, definition (3) gives `S(v)<=M(d)`. Conversely, a
maximizer at cap `d` has `D=d` by Theorem 1. Hence

```text
sup_(||v||_E=1,S(v)>0) Theta(v)
 = 27/(32gamma) sup_(d>kappa_0^2) Phi(d).                     (38)
```

This is an equality of suprema. It contains no assertion that either supremum
is attained.

### Supporting slopes and finite scalar maxima

Fix `d>kappa_0^2`, a constrained maximizer `v` at cap `d`, and one of its KKT
multipliers `mu`. Linear independence of `De(v)` and `DD(v)` makes the map
`u -> (e(u),D(u))` a submersion at `v`. The implicit-function theorem gives a
local `C1` curve `v_delta` with

```text
e(v_delta)=1/2,       D(v_delta)=d+delta,       v_0=v.         (39)
```

Differentiating and using (30) gives

```text
d/delta S(v_delta)|_(delta=0) = mu.                           (40)
```

Because `M(d+delta)>=S(v_delta)`, every such multiplier is a local supporting
slope from below:

```text
limsup_(delta up to 0) [M(d+delta)-M(d)]/delta
 <= mu
 <= liminf_(delta down to 0) [M(d+delta)-M(d)]/delta.         (41)
```

Equation (41), rather than an unqualified derivative formula, is the available
supporting-slope statement at an arbitrary nonsmooth cap.

### Proposition 6: finite scalar maxima are full stationary

Let `d>kappa_0^2` be a finite local maximum of `Phi`. Then every maximizer `v`
at cap `d` is an `H2`-local maximum of `Theta` on the positive-stretching cone
and is therefore a full stationary shape. This conclusion does not assume that
`M` or `Phi` is differentiable at `d`.

If `d` is a finite global maximum of `Phi`, then every maximizer at cap `d` is
a global maximizer of `Theta` on the positive-stretching cone. The same field
globally maximizes the algebraic `S^4` formula over all nonzero real fields,
including the negative-stretching cone.

#### Direct normalization proof

Let

```text
X_+ = {u in H2_(sigma,0) : u!=0 and S(u)>0}.
```

This is an open subset of the real `H2` space. The normalization map

```text
N(u)=u/||u||_E                                                (42)
```

is `H2`-continuous on the nonzero fields, as are `S(N(u))` and `D(N(u))`.
Theorem 1 gives

```text
||v||_E=1,       S(v)=M(d)>0,       D(v)=d.                  (43)
```

For `u in X_+` sufficiently close to `v`, put `w=N(u)` and
`delta=D(w)`. Then `delta>kappa_0^2`, `delta` is close to `d`, and amplitude
invariance, the definition of the cap envelope, and local maximality of `Phi`
give

```text
Theta(u)=Theta(w)
 <= 27 M(delta)^4/[32 gamma delta^3]
 = 27 Phi(delta)/(32 gamma)
 <= 27 Phi(d)/(32 gamma)
 = Theta(v).                                                  (44)
```

Thus `v` is an `H2`-local maximum. Because `X_+` is open and `Theta` is `C1`
there, its first variation vanishes against every real
`h in H2_(sigma,0)`. This is full stationarity, not stationarity only along the
constraint surface.

If `d` is a global maximum, (44) applies to every `u in X_+`, without a
neighborhood restriction. For an arbitrary normalized `w` with negative
stretching, oddness gives `S(-w)=-S(w)>0`, while `D(-w)=D(w)`. Hence

```text
|S(w)| <= M(D(w)),       S(w)^4=S(-w)^4,                     (45)
```

which proves the global assertion for the algebraically extended `S^4`
functional as well. This sign argument does not reinterpret a negative-
stretching ray as a positive-production Navier--Stokes ray.

#### Nonsmooth multiplier pinning

The direct proof has a matching KKT consequence. Local maximality of `Phi`
implies, for every sufficiently small signed `delta`,

```text
M(d+delta) <= M(d)(1+delta/d)^(3/4).
```

Dividing by `delta` on the two sides of zero and combining with (41) gives,
for every KKT multiplier `mu` belonging to every cap maximizer at `d`,

```text
3M(d)/(4d)
 <= limsup_(delta up to 0) [M(d+delta)-M(d)]/delta
 <= mu
 <= liminf_(delta down to 0) [M(d+delta)-M(d)]/delta
 <= 3M(d)/(4d).

mu = 3M(d)/(4d).                                             (46)
```

Thus a finite local maximum pins the multiplier even at a nonsmooth cap; it
does not merely bracket the required value.

### Differentiable caps as a corollary

If `M` is differentiable at `d`, (41) gives

```text
mu = M'(d).                                                   (47)
```

No differentiability is asserted at every cap.

Full stationarity of `Theta` at a normalized constrained maximizer requires

```text
4DS[h]/S - 6De[h] - 3DD[h]/D_0 = 0                           (48)
```

for every real admissible `h`. Comparing (30) with (48), and then using (32),
shows that it is equivalent to the exact multiplier ratios

```text
mu = 3S/(4D_0),       alpha=3S/2.                             (49)
```

At a differentiability point of `M`, equations (34), (47), and (49) give

```text
Phi'(d)=0
 iff 4M'(d)/M(d)-3/d=0
 iff mu=3S/(4d)
 iff the constrained maximizer is full stationary for Theta. (50)
```

Here differentiability is only a convenient scalar diagnostic. Proposition 6
already proves the stationary conclusion at every finite local maximum,
including nonsmooth ones.

At infinity, the localized critical scaling from Lemma 2 has

```text
D(W_lambda)=lambda^2D(W),
S(W_lambda)=lambda^(3/2)S(W),
S(W_lambda)^4/D(W_lambda)^3 = S(W)^4/D(W)^3.                  (51)
```

Thus `Phi` may approach its supremum along concentration rather than attain an
interior critical point. More concretely, choosing
`lambda=sqrt(d/D(W))` in (51) shows for every sufficiently large `d` that

```text
Phi(d) >= S(W)^4/D(W)^3 > 0.                                 (52)
```

Thus the proved estimates do not make `Phi` decay at infinity. Ruling out or
classifying escape through that end requires an `R3` profile/rigidity theorem
not proved here.

### Corollary 7: the sharp global dichotomy

Let

```text
P_* = sup_(d>kappa_0^2) Phi(d).
```

This number is finite and positive. Positivity follows from (52). The periodic
cubic inequality quoted in
[fixed-ray-tangential-obstruction.md](fixed-ray-tangential-obstruction.md),
applied with `e=1/2` to the cap maximizer, gives the uniform bound

```text
0 < P_* <= 32 gamma/27.                                      (53)
```

Exactly one of the following alternatives holds.

1. `Phi` attains `P_*` at a finite `d_*`. Every cap maximizer at `d_*` is then
   a positive global `Theta` maximizer and a full stationary shape by
   Proposition 6.
2. `Phi` does not attain `P_*` at any finite cap. Every maximizing sequence of
   caps `d_j`, meaning `Phi(d_j)->P_*`, then satisfies `d_j->infinity`.
   Corresponding cap maximizers obey `D(v_j)=d_j`, so their homogeneous `H2`
   norms are unbounded.

Indeed, a bounded subsequence of maximizing caps would have a further
subsequence converging to a finite point. Continuity of the extended `Phi`
would attain `P_*` there; the limit cannot be the Poincare floor because
`Phi(kappa_0^2)=0<P_*`.

The second alternative is the ultraviolet/concentration branch in the scalar
cap parameter. It proves loss of a uniform `H2` bound, not spatial
concentration, convergence after rescaling, existence of an `R3` profile, or
profile compactness.

## Consequence for the nonexistence strategy

At an arbitrary cap, the constrained problem produces a positive full
constrained stationary point whose multiplier `mu` is free apart from
nonnegativity and (32). Full `Theta` stationarity imposes the additional ratio
(49). Proposition 6 shows, however, that every finite local maximum of `Phi`
forces this ratio without any differentiability assumption.

Accordingly, nonexistence of positive full stationary shapes remains unproved
and logically compatible with this theorem only if `Phi` has no finite local
maximum; in particular, Corollary 7 then forces every global maximizing cap
sequence to escape to `d->infinity`. Conversely, any finite local maximum of
`Phi`, smooth or nonsmooth, produces a positive full stationary shape and
falsifies that nonexistence goal. Full stationary shapes that are not
constrained maximizers are outside the scalar envelope altogether.

None of these alternatives supplies a trajectory estimate for
`A(t)=L nu E'(t)/E(t)^2`, a low-mode Hessian gap, a dynamical exit theorem, or
global regularity.

## What the tests certify

The companion tests check the direct-method interpolation exponent, the empty
first-shell cubic support, strict positivity arbitrarily above the Poincare
floor, the exact Gaussian coefficient in (14), every exponent in the bubble
dominance argument, the `De`/`DD` multiplier convention, the exact envelope
comparison for both stretching signs, the nonsmooth multiplier pinning, and
the scope boundaries. They do not computationally test Rellich compactness,
the Lebesgue differentiation theorem, the implicit-function theorem, KKT, or
the topological local-maximum argument.

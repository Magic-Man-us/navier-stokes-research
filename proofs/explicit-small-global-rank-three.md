# An explicit small global rank-three datum

## Theorem and scope

On the periodic cube of side length `L=2pi`, with viscosity

```text
nu = 1/100,
```

the finite Fourier datum defined below generates a global smooth solution of the unforced
three-dimensional Navier--Stokes equations. Its Fourier support has integer lattice rank three,
has no nonzero common normal, and contains a nonzero mixed interaction between its two initial
triads.

This is one explicit member of a standard small-data class. The continuation argument is the
strict cubic-estimate corollary already proved in
[super-osgood-blowup-concentration.md](super-osgood-blowup-concentration.md). It is not a novelty
claim, does not establish the threshold equality case or regularity for unrestricted data, and
does not solve the Clay Millennium problem.

The datum deliberately does not have the positive critical-efficiency signs of the unscaled
witness: exactly `E'(0) < 0` and `Q(0) < 0`. Its purpose is to separate an unconditional explicit
global rank-three theorem from the positive/increasing-efficiency search.

## Exact datum

Let `V=(2pi)^3` and take the five representative modes

```text
a = ( 1, 0, 0),       b = ( 0, 1, 0),       m = (-1,-1, 0),
d = ( 0, 0, 1),       f = (-1, 0,-1).
```

The exact qualitative witness from
[exact-rank-three-instantaneous.md](exact-rank-three-instantaneous.md) has representative
coefficients

```text
v_hat(a) = (0,1,i)/sqrt(2),
v_hat(b) = (i,0,1)/sqrt(2),
v_hat(m) = (-i/2,i/2,1/sqrt(2)),
v_hat(d) = (1,-i,0)/sqrt(2),
v_hat(f) = (1/2,i/sqrt(2),-1/2).
```

Set `v_hat(-k)=conjugate(v_hat(k))`, set every other coefficient to zero, and define

```text
c = 1/2000,                 u_0 = c v.
```

The coefficients lie in `Q(sqrt(2),i)`. Hermitian symmetry makes the field real, every displayed
coefficient is perpendicular to its wavevector, and the absent zero mode gives zero mean. Its
finite support makes it smooth in every Sobolev space.

Scaling by the nonzero scalar `c` does not change the support. It is the same canonical ten-mode
support used by the exact rank-three certificate. In particular it contains the standard basis
`(1,0,0)`, `(0,1,0)`, `(0,0,1)`, whose determinant is one. The support therefore has integer
lattice rank three and no nonzero common normal. No rotation can turn the datum into a 2D3C field.

The two closed triads share `(1,0,0)`:

```text
(1,0,0)+(0,1,0)+(-1,-1,0)=0,
(1,0,0)+(0,0,1)+(-1,0,-1)=0.
```

The exact grouped interaction of the `b` and `d` modes before Leray projection is
`(-i,-1,-1)`. Projection perpendicular to `(0,1,1)` gives `(-i,0,0)`. Since the quadratic
nonlinearity scales by `c^2`,

```text
N_hat(u_0)(0,1,1) = (-i/4000000,0,0) != 0.                  (1)
```

Thus the rank-three support is dynamically coupled, although this fact is not needed by the
small-data continuation argument.

## Exact small-data inequality

The unit-scalar shape identities proved by exact convolution are

```text
K(v)/V = 5,             E(v)/V = 7,
S(v)/V = sqrt(2),       D(v)/V = 22.                         (2)
```

Consequently

```text
K(u_0) = pi^3/100000,
E(u_0) = 7 pi^3/500000.                                     (3)
```

For the published cubic coefficient `gamma=27/(8pi^4)`, the dimensionless initial smallness
ratio is exactly

```text
gamma E(u_0)K(u_0)/(2nu^4) = 189 pi^2/8000.                  (4)
```

The classical rational upper bound `pi<22/7` gives `pi^2<484/49<10`, and hence

```text
189 pi^2/8000 < 1890/8000 < 1.                               (5)
```

Equivalently, `E(u_0)K(u_0)<2nu^4/gamma` strictly. The small-data corollary therefore rules out a
finite maximal time for this smooth, otherwise arbitrary three-dimensional datum. The resulting
solution is global, and its enstrophy obeys, for every `t>=0`,

```text
E(t) <= [7 pi^3/500000]/[1-189 pi^2/8000]
     <  [7 pi^3/500000]/[1-1890/8000]
     =  7 pi^3/381875.                                      (6)
```

In particular, `E(t) < 7 pi^3/381875` is a completely explicit uniform bound.

This proof uses neither planar invariance nor a non-explicit near-2D radius.

## Exact initial signs

For an amplitude `c` on this shape, (2) gives

```text
E'(0)/V = c^2 [sqrt(2)c-22nu].                               (7)
```

Here `sqrt(2)<3/2`, so

```text
sqrt(2)c-22nu < 3/4000-11/50 = -877/4000 < 0.
```

Therefore `E'(0) < 0` exactly. Since `E(0)>0`, the critical efficiency
`A(0)=Lnu E'(0)/E(0)^2` is also negative.

For the same exact shape, write `x=c/nu`. The exact ray polynomial is

```text
Q/(nu^2 c^4 V^2)
  = [262+(196/5)sqrt(2)]x^2 + 18sqrt(2)x - 436.               (8)
```

At `x=1/20`, this becomes

```text
-87069/200 + (499/500)sqrt(2)
  < -87069/200 + 1497/1000
  = -54231/125 < 0.                                         (9)
```

Thus `Q(0) < 0` and `A_dot(0)=Lnu Q(0)/E(0)^3<0`. The global theorem cannot be conflated with an
example of initially positive and increasing critical efficiency.

## Necessary and sufficient overlap criterion on any amplitude ray

Let a fixed nonzero Fourier shape have

```text
K(cv)=k c^2,
E(cv)=e c^2,
E'(cv)=S c^3-nu D c^2,
E''(cv)=q4 c^4+nu q3 c^3+nu^2 q2 c^2,
```

where `k,e,D>0`, and put

```text
alpha = e q4-2S^2,       beta = e q3+4SD,       chi = e q2-2D^2,
p(x) = alpha x^2+beta x+chi,                    x=c/nu>0.     (10)
```

Direct substitution gives the exact individual amplitude conditions

```text
K E < 2nu^4/gamma   iff   0 < x < [2/(gamma k e)]^(1/4),
E' > 0              iff   S > 0 and x > D/S,
Q > 0               iff   p(x) > 0.                         (11)
```

The final set is obtained exactly from the ordinary strict quadratic sign intervals of `p`,
including the linear case `alpha=0`.

For a scale-free simultaneous criterion, assume `S>0` and define

```text
R = 2S^4/(gamma k e D^4),
H(t) = alpha(D/S)^2 t^2 + beta(D/S)t + chi.                  (12)
```

All three strict conditions hold at some amplitude if and only if

```text
R > 1
```

and there is a `t` such that

```text
1 < t < R^(1/4),              H(t) > 0,                      (13)
```

in which case `c=nu(D/S)t`. Since `H` is quadratic, existence in (13) is equivalent to its exact
maximum on the closed interval being positive: check both endpoints and, only when `alpha<0`, the
vertex if it lies inside the interval. This is necessary and sufficient, including every strict
endpoint. Under rescaling of the shape, `R` and the sign of `H` are unchanged.

For the present qualitative witness,

```text
R = 1/[221371920 pi^2] < 1.                                  (14)
```

Thus no amplitude on this particular ray can simultaneously satisfy the cubic small-data
condition and `E'>0`, independently of the additional `Q` requirement.

## Numerical reconnaissance context

A deterministic E1 scan of the existing minimal connected rank-three family checked all `8,960`
combinations of four new-mode helicity pairs, energy fractions
`(0.05,0.10,0.20,0.35,0.50,0.70,0.90)`, off-plane splits
`(0.20,0.35,0.50,0.65,0.80)`, and phases `2pi j/64`. Direct spectral diagnostics at `N=14` used
the strict cutoff `abs(k_i)<N/3`. None satisfied the three overlap conditions. The largest observed
value was

```text
R approximately 3.2948768258e-8,
```

at the already certified `0.05`, `0.80`, `pi/2`, `(-,+)` boundary shape and its symmetry partner;
the value replayed to floating noise at `N=26,38`.

This finite null search is E1 numerical context only. It is not a proof over all Fourier shapes,
is not used in the global theorem above, and supplies no claim of generic regularity.

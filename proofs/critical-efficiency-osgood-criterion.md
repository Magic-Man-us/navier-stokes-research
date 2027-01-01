# An Osgood criterion for critical efficiency

## Scope and notation

Let `u` be the maximal smooth solution of the unforced three-dimensional
Navier--Stokes equations on the periodic cube of side length `L`, with viscosity
`nu > 0`. Write

```text
K(t) = (1/2) ||u(t)||_L2^2,
E(t) = (1/2) ||curl u(t)||_L2^2.
```

The smooth energy equality and the critical-efficiency observable are

```text
K'(t) = -2 nu E(t),
A(t) = L nu E'(t)/E(t)^2,
A_+(t) = max(A(t),0).
```

Assume `E(0)=E0>0`. If enstrophy ever vanishes, the periodic velocity is spatially
constant and continues globally, so only intervals with `E>0` need consideration.
The endpoint identities and the standard bounded-`H1` continuation argument used
below are also recorded in
[critical-efficiency-barrier.md](critical-efficiency-barrier.md).

This note proves a conditional criterion. It does not claim novelty, and it does
not prove the Navier--Stokes regularity problem or solve the Clay problem.

## The Osgood functional

Let `g:(0,infinity)->(0,infinity)` be continuous and nondecreasing, and assume

```text
integral^infinity d xi/[xi g(xi)] = infinity.
```

Define the strictly increasing `C1` function

```text
F_g(r) = integral_E0^r d xi/[xi g(xi)],       r>0.
```

The divergence assumption says exactly that `F_g(r)->infinity` as
`r->infinity`.

### Theorem 1: kinetic-loss Osgood criterion

Suppose

```text
A_+(t) <= g(E(t))
```

throughout the maximal smooth lifespan. Then, for every `0<=s<=t`,

```text
F_g(E(t)) - F_g(E(s))
  <= [K(s)-K(t)]/(2 L nu^2).                 (1)
```

Consequently

```text
F_g(E(t)) <= [K(0)-K(t)]/(2 L nu^2)
           <= K(0)/(2 L nu^2).               (2)
```

There is a unique `B>=E0` such that

```text
F_g(B) = K(0)/(2 L nu^2),
```

and `E(t)<=B` throughout the maximal lifespan. The solution therefore continues
globally.

#### Proof

Since `F_g'(r)=1/[r g(r)]`, the chain rule gives

```text
d F_g(E(t))/dt = E'(t)/[E(t)g(E(t))].
```

If `E'(t)<=0`, the right side is nonpositive. If `E'(t)>0`, then `A=A_+`
and the assumed bound gives

```text
E'/[E g(E)]
  = A E/[L nu g(E)]
  <= E/(L nu).
```

Thus at every smooth time

```text
d F_g(E(t))/dt
  <= E(t)/(L nu)
  = -K'(t)/(2 L nu^2).
```

Integration proves (1), including the exact factor `2 L nu^2`. Taking `s=0`
and using `K(t)>=0` proves (2). Since `F_g` is strictly increasing and unbounded
above, (2) gives the asserted uniform bound.

If the maximal time were finite, the energy equality would bound the `L2` norm
and the uniform enstrophy estimate would bound the homogeneous `H1` norm.
Periodic strong-solution local well-posedness has a restart time bounded below on
bounded `H1` sets. Restarting near the maximal time would extend the solution,
a contradiction. This proves global continuation. `square`

## Logarithmic corollary

Let `C>0` and assume

```text
A_+(t) <= C [1+log_+(E(t)/E0)],
log_+(x) = max(log x,0).
```

For

```text
g(r) = C [1+log_+(r/E0)],
```

the Osgood condition holds. For `r>=E0`, direct integration gives

```text
F_g(r) = (1/C) log[1+log(r/E0)].
```

Applying (1) with `s=0` and exponentiating twice yields the exact bound

```text
E(t)
 <= E0 exp(exp(C [K(0)-K(t)]/(2 L nu^2))-1)
 <= E0 exp(exp(C K(0)/(2 L nu^2))-1).         (3)
```

If `E(t)<E0`, (3) is automatic because its right side is at least `E0`.
This is the promised double-exponential enstrophy bound.

## A conditional logarithmic barrier

Assume a verified cubic estimate

```text
E'(t) <= gamma nu^-3 E(t)^3,                 (4)
```

where `gamma>0`, and set

```text
C0 = gamma L E0/nu^2,
B(E) = C0 [1+log(E/E0)].
```

For the periodic cube normalization and the convention
`E=(1/2)||curl u||_L2^2` used in the cited estimate, the audited Lu--Doering
bound gives the exact choice

```text
gamma = 27 / (8 pi^4).
```

The normalization, instantaneous estimate, and its energy-loss integration are
stated in [Ayala and Protas, equations (10)--(15), source lines
456--499](https://arxiv.org/html/1605.05742v2#S2). That paper attributes the
instantaneous estimate to L. Lu and C. R. Doering, "Limits on enstrophy growth
for solutions of the three-dimensional Navier--Stokes equations," *Indiana
University Mathematics Journal* 57:6 (2008), 2693--2727. The barrier proof below
remains stated for a verified generic `gamma`, so no normalization change is
hidden in `C0`.

From (4),

```text
A(t) <= gamma L E(t)/nu^2,
A(0) <= C0 = B(E0).                          (5)
```

Define

```text
Q = E E'' - 2(E')^2,
A_dot = L nu Q/E^3.
```

Assume throughout the dangerous region

```text
E >= E0,
A >= C0 [1+log(E/E0)]
```

that

```text
A Q <= C0 (E')^2.                            (6)
```

The stronger hypothesis that (6) holds whenever
`A>=C0[1+log(E/E0)]` also suffices.

### Lemma 2: forward invariance of the barrier

Under (4) and (6), the logarithmic barrier is forward invariant on every
connected component of `{t:E(t)>=E0}`:

```text
A(t) <= B(E(t)).
```

Indeed, in the dangerous region `B(E)>=C0>0`, hence `A>0` and `E'>0`.
Dividing (6) by `A` and using the definition of `A` gives

```text
A_dot
  = L nu Q/E^3
  <= L nu C0 (E')^2/[A E^3]
  = C0 E'/E
  = d B(E(t))/dt.                             (7)
```

Therefore `D(t)=A(t)-B(E(t))` satisfies `D'<=0` wherever `D>=0` and
`E>=E0`. At `t=0`, (5) gives `D<=0`. Any later component of `{E>=E0}`
is entered through `E=E0`, where (5) again gives `A<=C0=B(E0)`.
If `D` became positive, it would have a first positive component starting at
`D=0`; integrating `D'<=0` on that component is a contradiction.

For `E<E0`, either `E'<=0` and `A_+=0`, or (4) gives

```text
A_+ <= C0 E/E0 < C0.
```

Combining the two regions gives the global pointwise estimate

```text
A_+(t) <= C0 [1+log_+(E(t)/E0)].
```

The logarithmic corollary, with `C=C0`, now bounds enstrophy and proves global
continuation.

### Published cubic specialization

For the published value `gamma=27/(8 pi^4)`, the barrier coefficient is exactly

```text
C0 = 27 L E0/(8 pi^4 nu^2).
```

Conditional on the same unproved estimate (6), substitution of this `C0` into
(3), with `K0=K(0)`, gives

```text
E(t)
 <= E0 exp(exp(27 E0 [K(0)-K(t)]/(16 pi^4 nu^4))-1)
 <= E0 exp(exp(27 E0 K(0)/(16 pi^4 nu^4))-1).             (8)
```

Thus the exact final inner exponent is
`27 E0 K(0)/(16 pi^4 nu^4)`. The side length cancels between `C0` and the
kinetic-loss denominator; estimate (8) remains conditional because the required
`A Q` inequality remains unproved.

> **UNPROVED HYPOTHESIS.** Inequality (6), `A Q <= C0 (E')^2`, is not proved
> here or elsewhere in this repository for arbitrary smooth 3D solutions. It is
> the additional Navier--Stokes estimate required by the barrier argument. The
> identities and cubic estimate alone do not supply it.

## Scalar countermodel to identities plus cubic growth

Fix

```text
1/2 < alpha < 1,
T>0, nu>0, L>0, gamma>0, K_*>=0,
```

and define, for `0<=t<T`,

```text
E(t) = M (T-t)^(-alpha),
K(t) = K_* + [2 nu M/(1-alpha)] (T-t)^(1-alpha).
```

Then `K(t)>=0` and

```text
K'(t) = -2 nu E(t),
integral_0^T E(t) dt = M T^(1-alpha)/(1-alpha) < infinity,
E(t) -> infinity as t -> T-.
```

The derivatives are

```text
E'  = alpha M (T-t)^(-alpha-1),
E'' = alpha(alpha+1) M (T-t)^(-alpha-2).
```

Moreover,

```text
E'/E^3 = [alpha/M^2] (T-t)^(2 alpha-1)
       <= [alpha/M^2] T^(2 alpha-1).
```

Thus the cubic estimate `E'<=gamma nu^-3 E^3` holds on `[0,T)` whenever

```text
M^2 >= alpha nu^3 T^(2 alpha-1)/gamma.
```

Nevertheless the exact critical-efficiency quantities are

```text
A
  = (L nu alpha/M) (T-t)^(alpha-1) > 0,

A_dot
  = [L nu alpha(1-alpha)/M] (T-t)^(alpha-2) > 0,

Q
  = E E'' - 2(E')^2
  = alpha(1-alpha) M^2 (T-t)^(-2 alpha-2) > 0.
```

All three are positive while enstrophy blows up, even though the scalar energy
equality has a nonnegative `K` and finite total enstrophy integral. This is a
scalar bookkeeping model, not a Navier--Stokes solution. It proves that the
exact identities, positivity of `A`, `A_dot`, and `Q`, and the cubic estimate do
not by themselves close a regularity argument.

## Repository references and truth boundary

- [critical-efficiency-barrier.md](critical-efficiency-barrier.md) proves the
  reciprocal and logarithmic endpoint identities and records the continuation
  argument used here.
- [diagnostics.py](../src/ns_persistence/diagnostics.py) implements the exact
  endpoint identities exercised by
  [test_efficiency_identities.py](../tests/test_efficiency_identities.py).
- [research/evidence-levels.md](../research/evidence-levels.md) defines the
  repository's evidence levels and non-implications. This note is an E0
  conditional argument, not a Clay-level result.

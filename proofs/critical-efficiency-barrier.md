# Critical-efficiency budget and necessary blowup behavior

## Scope

This note gives exact consequences of the critical-efficiency definition for a smooth periodic
three-dimensional Navier--Stokes solution. It identifies behavior required of any finite-time
singularity and a forced-exit property for global solutions. These are diagnostic theorems, not a
regularity proof: controlling the cumulative efficiency for every solution remains as difficult as
controlling enstrophy itself.

Let the periodic cube have side length `L`, viscosity `nu > 0`, kinetic energy

```text
K(t) = (1/2) ||u(t)||_L2^2,
```

and enstrophy

```text
E(t) = (1/2) ||omega(t)||_L2^2,    omega = curl u.
```

For a smooth divergence-free periodic field,
`||grad u||_L2 = ||omega||_L2`. On every interval where `E(t) > 0`, define

```text
A(t) = L nu E'(t) / E(t)^2.
```

## Proposition 1: exact endpoint identities

If `E` is positive and continuously differentiable on `[t0,t1]`, then

```text
integral_t0^t1 A(t) dt
  = L nu [1/E(t0) - 1/E(t1)],

integral_t0^t1 A(t) E(t) dt
  = L nu log[E(t1)/E(t0)].
```

Indeed,

```text
d(1/E)/dt = -E'/E^2 = -A/(L nu),
d(log E)/dt = E'/E = A E/(L nu).
```

No Navier--Stokes estimate is used in this proposition; it is an exact change of variables.

When `E > 0`, kinetic energy is strictly decreasing and may itself be used as a time coordinate.
Writing `t=t(mathcal K)` for its inverse, the energy equality below also gives

```text
log[E(t1)/E(t0)]
  = (1/(2 L nu^2)) integral_K(t1)^K(t0) A(t(mathcal K)) d mathcal K.
```

Thus logarithmic enstrophy growth is an enstrophy-time-weighted, equivalently
kinetic-energy-loss-weighted, accumulation of `A`; it is not governed by a short ordinary-time
average.

## Proposition 2: necessary behavior at finite-time breakdown

Let smooth divergence-free initial data generate the maximal strong periodic solution on
`[0,T)`, where `T < infinity`. Then

```text
E(t) -> infinity as t -> T-.
```

Indeed, periodic local well-posedness in H1 supplies a lifespan bounded below uniformly on bounded
H1 balls. The energy equality bounds the L2 part of the H1 norm. If a sequence `t_j -> T-` had
bounded enstrophy, restarting at `t_j` would extend the solution a uniform positive time past `T`,
contradicting maximality.

Then

```text
integral_0^T A(t) dt = L nu / E(0),
integral_0^T A(t) E(t) dt = +infinity,
limsup_(t -> T-) A(t) = +infinity.
```

The first two conclusions follow from Proposition 1 by taking `t1 -> T-`. For the last conclusion,
the energy equality gives

```text
K'(t) = -nu ||grad u(t)||_L2^2 = -2 nu E(t),
integral_0^T E(t) dt <= K(0)/(2 nu) < infinity.
```

Suppose instead that `A` were bounded above near `T`: `A(t) <= M` on `[t0,T)` for some finite
`M`. Since `E >= 0`,

```text
integral_t0^t A(s) E(s) ds <= M integral_t0^T E(s) ds < infinity.
```

This contradicts the divergence of the weighted integral. Thus `A` cannot be bounded above near a
finite-time singularity. The conclusion is only `limsup A = +infinity`, not convergence of `A` to
infinity; positive spikes may be separated by negative excursions while the unweighted improper
integral converges to its finite budget.

The Navier--Stokes energy equality is essential here. The scalar ODE `E'=cE^2` blows up with
constant `A=L nu c`, but its enstrophy is not time-integrable and therefore cannot obey the
unforced Navier--Stokes kinetic-energy budget.

This condition is substantially stronger than `A > 0` or `A_dot > 0` on a short interval, but it
is still only necessary. Unbounded `A` by itself does not prove singularity.

## Proposition 3: forced exit for a global solution

Let a smooth solution satisfy `E(0) > 0` and `A(0) > 0`, and set

```text
T_exit = L nu / [A(0) E(0)].
```

If `E` remains positive and `A` is continuously differentiable on `[0,T_exit]`, then there is a
time `t` in that interval with `A_dot(t) < 0`. If `E` reaches zero first, the solution has already
left the regime in which `A` is defined.

Otherwise, if `A_dot >= 0` throughout `[0,T_exit]`, then `A(t) >= A(0)` and Proposition 1 gives

```text
1/E(T_exit)
  = 1/E(0) - (1/(L nu)) integral_0^T_exit A(t) dt
  <= 1/E(0) - A(0) T_exit/(L nu)
  = 0.
```

This contradicts finite positive enstrophy. Therefore a global solution that starts in the
positive, increasing-efficiency regime must eventually leave the increasing part of that regime;
the observable cannot increase monotonically forever.

If additionally `A_dot(0) > 0` and

```text
tau = inf {t > 0 : A_dot(t) <= 0},
```

then `0 < tau < T_exit` and continuity gives `A_dot(tau)=0`. The theorem concerns `A_dot`; it does
not say that `A` itself becomes negative.

## Consequence for the certified datum

The datum in `certified-local-persistence.md` is a globally smooth 2D3C solution with exact
`E(0) > 0`, `A(0) > 0`, and locally positive `A_dot`. Its certificate gives rational lower bounds
for `A(0)` and `2E(0)=||u_0||_1^2` and a rational upper bound for `pi`. Direct substitution in
Proposition 3 proves

```text
T_exit < 40.
```

Therefore it must exit the positive increasing-efficiency regime strictly before time 40: either
enstrophy reaches zero and `A` ceases to be defined, or `A_dot` becomes negative. The exact Fraction
replay is exercised by `tests/test_efficiency_identities.py`; the approximate upper bound from the
same enclosure is `39.06021836099697` and is not used in the proof.

## What would advance regularity

The reciprocal identity isolates a possible universal target:

```text
integral_0^t A(s) ds < L nu/E(0)    for every finite t.
```

But this inequality is equivalent to retaining positive reciprocal enstrophy and therefore merely
rephrases regularity unless it is obtained from additional Navier--Stokes structure. A genuine
advance must exploit geometry, frequency transfer, alignment, or a scale-critical compactness
argument that controls the integral independently of the unknown enstrophy bound.

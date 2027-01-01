# B204 research record: equality-interval rigidity

## Question

B201 identifies equality in its exact centered-action toll as

```text
n=2nu*m.
```

B204 asks whether that equality can persist on a genuine Navier--Stokes time
interval. The answer is complete for finite Fourier support and remains open
for infinite support.

## Exact result

On a nonempty open equality interval, Euler energy orthogonality closes the
scalar part that B201 leaves implicit:

```text
alpha = 2nu(x-lambda),  lambda=E/H,
N = 2nu(L-lambda)u,
u_t = nu(L-2lambda)u.
```

This forces a fixed Fourier support and fixed directions. Relative mode
weights run under reverse heat, with the exact normalization

```text
u(t) = (A0/A(tau)) exp(nu L tau) u(t0).
```

Substitution back into the quadratic nonlinearity gives a rate-by-rate full
Fourier convolution identity. It includes actual absent outputs; it is not a
Galerkin identity.

For finite support, let `m` and `M` be the lowest and highest occupied Stokes
shells. At a lowest occupied output, the right side has a nonzero coefficient
at rate `m+2M`. The full quadratic convolution has no coefficient above rate
`2M`. Since mean zero gives `m>0`, these rates cannot agree when `m<M`.

Therefore a finite-support equality interval is single-shell. The equality
equation then forces `N=0` and ordinary heat decay. The result does not assert
that an arbitrary single-shell field has zero nonlinearity.

## Infinite-support information

The reverse-heat representation supplies positive exponential spectral
moments on smaller subintervals. Euler helicity orthogonality then makes the
ratio of the helicity exponential series to the energy exponential series
constant. Rate uniqueness yields

```text
h_r = c a_r
```

on every occupied shell. Zero total helicity therefore means zero signed
helicity shell by shell.

This does not finish the infinite-support problem. There is no maximal shell,
and high nearly opposite pairs can feed a fixed low output at every relevant
rate. Exponential-tail regularity alone does not rule out exact
high--high-to-low cancellations.

## Exact executable witnesses

The certificate reconstructs two rational checks:

- A shell `(1,4)` pointwise algebra witness checks every coefficient in the
  equality reduction and the derivative of the normalized reverse-heat
  representation.
- A shell `(1,4)` rate witness checks `2M=8<m+2M=9` and the nonzero right-side
  scalar `-6/5`.

Neither witness is represented as an NSE equality interval. Their role is to
make factor, sign, and strict-inequality mutations executable.

## Next falsifiable gate

For a fixed lowest occupied output, resolve the exponent-indexed system

```text
sum_{p+q=k0, mu_p+mu_q=m+2R} B_k0(v_p,v_q)
  = (2nu/A0)(m-R)a_R v_k0
```

together with all absent-output equations and the constraints `h_R=c a_R`.
Every fixed exponent involves finitely many lattice modes, so each level can
be audited without dropping the infinite tail. A useful next result would
either exclude the ladder at some finite level or construct compatible levels
whose tail admits a rigorous inverse bound.

## Boundary

B204 proves no uniform residual gap, no infinite-support equality rigidity,
no centered-action bound, no continuation theorem, no all-data global
regularity, no Clay result, and no literature-novelty claim.

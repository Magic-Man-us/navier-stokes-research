# Pressure--Riccati storage no-go below H5/2: Python design

## Owned boundary

The packet adds one certification module, one focused test module, a proof, a research record, and
three run artifacts. It also integrates the sealed result into the charter, theorem bridge, and
journal. It does not modify any pre-existing Python source.

## Models and invariants

All persisted records inherit a frozen strict Pydantic v2 base with forbidden extras and validated
defaults. Exact numbers cross the JSON boundary as reduced `{numerator, denominator}` records.
The mathematical payload has these sections:

1. authenticated localized-source and exact-Fourier-source provenance;
2. the independently reconstructed two-scale witness;
3. analytic compactification and uniform-local-interval statements;
4. exact joint amplitude/frequency covariance;
5. the local `H^s` storage class;
6. the quantified no-go theorem;
7. an explicit truth boundary.

The certificate digest covers exactly those sections. Literal fields make semantic drift fail even
if an attacker recomputes the digest. The evidence summary requires one canonical ordered artifact
list and hashes raw repository bytes. It does not hash itself.

## Exact parameter helper

`ScalingExponentParameters` accepts exact `Fraction` values for fixed finite `theta`, viscosity,
Sobolev order `s`, and exponent `alpha`, plus an integer base `m>1`. Its model validator enforces

```text
0<=s<5/2,
max(0,s-1/2)<alpha<2.
```

Let `q` be the least common multiple of the denominators of `s` and `alpha`. The helper uses

```text
n=m^q, eta=n^-alpha=m^(-q alpha), b=nu*eta*n.
```

Thus all sampled powers remain exact rationals. It returns

```text
Hs squared exponent = 2s-1-2alpha < 0,
integrated exponent = 2-alpha > 0,
Hs squared factor = n^(2s-1-2alpha),
integrated growth factor = n^(2-alpha),
margin = nu^2*eta*n^4*[G+eta*(H-theta*r^2)].
```

The helper records whether the finite sample already has positive source bracket; positivity is not
a parameter-validation precondition because the theorem is eventual for every fixed finite
`theta`.

## Analytic theorem

After freezing a compact divergence-free localization `W` of the periodic source, local quantities
preserve `r(W)>0` and `G(W)>0`. Uniform expanding-torus `H5` local theory for
`V_s=Delta V+eta_n N(V)` and `eta_n->0` gives a common rescaled interval with
`r>=rho`, `G>=g>0`, and bounded `H-theta r^2`. Under
`u_n(t,x)=nu*eta_n*n*V_n(nu*n^2*t,n(x-x0))`, the adverse integral grows like
`n^(2-alpha)`, while both endpoint `H^s` norms shrink like `n^(s-1/2-alpha)`.

Consequently every single n-independent endpoint functional uniformly bounded on one whole local
`H^s` ball fails in either endpoint orientation. The theorem does not reach `s=5/2`, functionals
unbounded on every local `H^s` ball in the covered range, n-dependent functionals, history terms,
a fixed physical horizon, continuation control, or a Tao discriminator.

## Verification contract

- Capture the requested pre-module collection `ImportError`.
- Independently replay all exact Fourier constants and structural properties.
- Test the clean sample `s=2`, `alpha=7/4`, `n=m^4`: the squared-norm factor is `m^-2` and the
  integrated growth factor is `m`.
- Reject bool/string coercions, extras, unreduced rationals, and every threshold equality.
- Test arbitrary finite nonzero `theta`, semantic mutation with a recomputed digest, artifact-order
  and hash mutation, byte-identical rebuilds, and clean-copy transitive replay.
- Run focused pytest, Ruff check and format check, strict mypy, and both Python scanners.

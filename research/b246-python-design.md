# B246 Python design

## Objective

Promote the operator-theoretic consequence exposed by B245 without treating a
finite vertical ladder as analytic evidence. The certificate must prove the
energy-normalized compact-Galerkin theorem, freeze the exact finite promotion
gate, and prove that ideal exact uniform nodal values cannot control the
analytic profile tail under B233's abstract smooth-profile hypotheses.

## Inputs

- B233 supplies the high/low decomposition, `D_Q>=3/2`, high-block
  accretivity, and exact Feshbach equivalence.
- B234 supplies the sampled profile interface whose vertical coefficients are
  obtained from values on an 8192-point grid.
- B244 supplies the exact primal-dual residual identity and weighted product
  bound.
- B245 supplies the sealed final sampled margin and horizontal/vertical
  diagnostic components. Those values remain nondirected observations.

All five sources and the B244/B245 report bytes are direct dependencies and
must be checked during strict report parsing.

## Exact theorem payload

On the B233 high space define

```text
T = D_Q^(-1/2) Q A_q Q D_Q^(-1/2).
```

The payload records:

1. `T` is bounded, compact, and skew-adjoint for a smooth real
   divergence-free profile;
2. `B=D_Q^(1/2)(beta I-T)D_Q^(1/2)` and the sign-reversed adjoint
   factorization;
3. the exact finite normalized primal and dual equations for a Fourier
   projection commuting with `D_Q`;
4. the two full residual identities;
5. the accretive response and residual bounds;
6. norm convergence for jointly exhausting Fourier rectangles by compactness;
7. the strict directed gate
   `delta_dual*delta_primal < beta*mu`;
8. the fact that fixed `Ny` vertical exhaustion is not joint exhaustion.

The executable certificate is a proof ledger, not a numerical approximation
to an infinite operator. Tests independently reconstruct the identities on an
exact rational two-dimensional model.

## Sample-alias no-go

For ideal exact nodes `z_j=2*pi*j/G`, grid size `G=8192`, `L=G`, and
amplitude one, take:

```text
delta_Q(y,z) = cos(y) sin(L z),
delta_V(y,z) = -L sin(y) cos(L z).
```

The proof derives divergence freedom, horizontal support `+/-1`, B233
reflection symmetry, and exact zero `Q` values at every ideal node. The schema
freezes those formulas. The validator independently reconstructs grid
divisibility, the selected input/shift/output mapping, the coefficient
magnitude `L/4=2048`, and the diffusion-weighted squared magnitude

```text
L^2 / (16 (L^2-5/2)) = L^2 / (8 (2L^2-5)) > 1/16.
```

Thus unchanged ideal exact nodal values and their exact DFT do not uniformly
bound the analytic tail over B233's abstract coefficient class. B234's actual
binary64 nodes do not make this witness bitwise invisible, and the certificate
freezes that fact as false. This does not say that the intended B234 analytic
profile has a large tail; it proves that its formula and tail must be certified
separately.

## B245 diagnostic boundary

The report reconstructs `beta*mu`, the balanced residual target
`sqrt(beta*mu)`, and the sampled horizontal-only product ratio from the sealed
B245 row. These are explicitly typed as binary64 sampled-model diagnostics,
not analytic lower or upper bounds.

## Integrity and tests

- strict frozen Pydantic models with forbidden extra fields and validated
  defaults;
- runtime dependency hashes and strict B245 report parsing;
- a frozen payload SHA-256, not only a self-consistent digest;
- exact alias arithmetic reconstructed from integer/rational fields;
- independent exact rational normalized-Galerkin identities;
- rejection of field omission, extra fields, alias cotampering, report-digest
  drift, and a frozen-payload identity mismatch independent of the report
  digest;
- Ruff, formatting, strict mypy, deterministic scanners, and diff checks.

## Scope

B246 can prove an abstract convergence theorem and a rigorous impossibility
result for ideal-exact-sample-only tail control. It does not prove byte
identity for the B234 binary64 sampler, direct the B234 tail or B245 margin,
close the sufficient gate, decide a kernel, construct a
stationary solution, control a trajectory, prove Navier--Stokes regularity, or
solve the Clay problem.

# B233 Python design: periodic adjoint Feshbach certificate

## Mathematical boundary

On the normalized periodic `(y,z)` torus, the forward streamwise operator is

```text
P_beta=A_q+beta D,
A_q=q dot grad,
D=-Delta-lambda.
```

For real divergence-free `q`, `A_q` is skew-adjoint, so the Fredholm adjoint is

```text
L_beta=-A_q+beta D.
```

B233 works on mean-zero `L2`, with operator domain `H2 intersect L2_0`, at
`lambda=5/2` and positive `beta`. Projection onto the eight signed Fourier
modes with `0<|k|^2<5/2` leaves a complement whose next Laplace eigenvalue is
four. The compressed high operator is therefore accretive with exact gap
`3 beta/2`.

Writing `K=Q A_q P` and

```text
B=Q L_beta Q=beta D_Q-Q A_q Q,
```

the exact finite Feshbach operator is

```text
F=beta D_P-P A_q P-P A_q Q B^(-1) Q A_q P.
```

The full adjoint is invertible exactly when `F` is invertible. For a finite
Galerkin response `Y_N`, let

```text
E_N=K-BY_N,
F_N=beta D_P-P A_q P-P A_q QY_N.
```

Then

```text
||F-F_N|| <= ||K|| ||E_N||/(beta gamma),
gamma=3/2.
```

Thus a directed lower bound for `sigma_min(F_N)` exceeding that defect proves
full infinite-dimensional invertibility. The code certifies this implication
and its exact constants, not the missing current-profile inputs.

## Runtime boundary map

| Boundary | Raw input | Validation owner | Output |
|---|---|---|---|
| canonical theorem build | no external input | exact builder plus strict models | in-memory certificate |
| persisted certificate replay | UTF-8 JSON bytes | `B233PeriodicAdjointFeshbachCertificate.model_validate_json` | validated certificate |
| scalar gate helper | exact `Fraction` arguments | function preconditions | strict positive lower bound or error |
| CLI output path | `Path` | `argparse` and filesystem | deterministic JSON and summary |

No NumPy array, binary floating-point singular value, unvalidated dictionary,
network input, or point-layer coefficient crosses the B233 boundary.

## Pydantic model roles

- `LowModeLedger` records one exact low Fourier mode and its Laplace
  eigenvalue.
- `CanonicalScalingLedger` reconstructs `B=delta^2`, `q_low=delta^3`, and
  `beta=delta^4`.
- `ProjectedCoercivityLedger` reconstructs the low census, next eigenvalue,
  gap, and high inverse bound.
- `FeshbachReductionLedger` freezes the block signs, exact equivalence, and
  Galerkin residual inequality.
- `FeshbachGateExample` exercises the strict inequality using exact rational
  placeholder bounds. It demonstrates the theorem arithmetic and is not a
  current-profile computation.
- `TruthBoundary` separates the proved operator theorem from every missing
  profile, source, stationary, trajectory, regularity, and Clay gate.
- `B233Mathematics` is the digest-bearing mathematical payload.
- `B233PeriodicAdjointFeshbachCertificate` validates the payload digest and
  schema version.

All models are strict, frozen, forbid extra fields, validate defaults, and
revalidate instances.

## Behavior matrix

| Case | Expected result |
|---|---|
| canonical build | exact low census, gap `3/2`, inverse factor `2/(3 beta)` |
| real symmetry census | cosine dimension five, sine dimension three |
| positive Galerkin margin | return the exact certified Feshbach lower bound |
| singular value equals defect | reject because the theorem requires strictness |
| nonpositive beta or gap | reject before division |
| tampered mathematical digest | strict validation failure |
| persisted certificate replay | byte-independent semantic equality with fresh build |
| truth-boundary audit | every unproved current-profile and Navier--Stokes gate remains false |

## Errors and observability

`FeshbachGateError` is raised only for invalid or non-strict theorem inputs.
Pydantic raises `ValidationError` for an inconsistent ledger or tampered
digest. The CLI logs the output paths and mathematical digest; it does not use
`print` and does not swallow exceptions.

## Verification strategy

1. Start with a focused red test that imports the prospective module inside a
   test body and requests the canonical build.
2. Implement the smallest exact builder and gate helpers that make the test
   green.
3. Add algebraic tests for the low census, block signs, strict inequality,
   tamper rejection, deterministic persistence, and false scope flags.
4. Run focused pytest, Ruff check/format, and strict mypy on the B233 files.
5. Replay the CLI twice and compare the certificate bytes.
6. Re-run the Python and Pydantic scanners and require zero new B233 findings.

## Explicit non-goals

B233 does not choose a smooth B218 bump or width, compute Fourier coefficient
tails, enclose a numerical Feshbach matrix, decide whether the current adjoint
has a kernel, test the external source against such a kernel, solve the planar
equations, construct a stationary shape, control a Navier--Stokes trajectory,
prove regularity, or solve the Clay problem.

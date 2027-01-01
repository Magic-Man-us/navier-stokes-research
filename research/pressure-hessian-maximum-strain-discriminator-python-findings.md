# Pressure-Hessian maximum-strain discriminator: Python findings

## Repository boundary

The checkout uses Python 3.12 or newer, Pydantic 2.12.5, strict mypy, Ruff, and pytest. The new
packet is repository-owned exact evidence. It has no network, database, concurrency, or secret
boundary. Persisted JSON and evidence summaries are untrusted file inputs and must be parsed by
strict Pydantic v2 models before comparison with reconstructed mathematics.

The exact Fourier engine in
`pressure_riccati_depletion_no_go.py` already supplies Gaussian-rational gradient, strain, curl,
Laplacian, projected Euler RHS, pressure source, full pressure Hessian, matrix products, and exact
zero-mode contractions. The independent deviatoric-Hessian route in
`quartic_strain_pressure_coercivity_no_go.py` supplies a second sign and trace reference. Both
canonical certificates and summaries must be authenticated transitively.

## Mathematical findings

With `A_ij=partial_j u_i`, `Q=-tr(A^2)/2`, and `R_A=-tr(A^3)/3`, the pressure source is
`Delta p=2Q`. The deviatoric pressure Hessian is symmetric, trace-free, and mean-zero, but it is
not row-curl-free. Its exact structured curl is

```text
partial_k Hdev_ij-partial_j Hdev_ik
  =(2/3)(delta_ik partial_j Q-delta_ij partial_k Q),
```

and `div Hdev=(4/3) grad Q`. Only `Hess p=Hdev+(2Q/3)I` is row-curl-free.

The restricted-Euler terms cancel in `V=4Q^3+27R_A^2`. This is a true pressure-anisotropy
prefilter, not a continuation estimate. The exact shear `u=(M sin y,0,0)` guards against a false
promotion: it has arbitrarily large strain while `Q=R_A=V=Hdev=0`.

The continuation-facing identity uses `X=|S|^2/2` and the complete Euler source
`B=-tr(S^3)-(1/4) omega^T S omega`. A conditional Dini-Osgood theorem can control
`L1_t Linfinity_x` strain only if its maximum-point hypothesis is independently proved. No
averaged/Tao operator is implemented in this repository, so machine evidence cannot pass that
oracle.

## Baseline evidence

The pre-implementation Python scanner parsed 463 files with no parse errors. The final scanner
parsed 465 files with no parse errors and reported ten `incomplete_annotations` review sites in
the new module. Each is a Pydantic or class method whose only unannotated parameter is `self` or
`cls`; every return and non-self parameter is annotated, and strict mypy passes. There is no new
broad-exception site. The final Pydantic scanner reported 465 files, 2,775 models, 23,047 fields,
374 repository review findings, no parse errors, and no finding in the new module or test. The
focused predecessor test group began with 27 passing tests before its clean-copy cases exceeded
the first 30-second polling window; no predecessor failure was observed.

## Red-green evidence

The initial focused test reached the new builder and failed at the scaffold's intentional
`NotImplementedError`: one failed in 0.11 seconds. After implementing the exact engine, the first
non-artifact green run passed 11 tests in 4.93 seconds. The reconstruction independently obtained
the following origin values:

```text
Q=-16, R_A=-24, Pi=-56/3, Xi=-256/3,
D_t^Euler Q=160/3, D_t^Euler R_A=256/3, D_t^Euler V=53248,
-tr(A Delta A)=44, -tr(A^2 Delta A)=96,
X=18, tr(S^3)=66, S:Omega^2=2, B=-68,
D_t^Euler X=-148/3, S:Delta S=-54.
```

Every coefficientwise closure and direct-material residual support was empty. Focused Ruff and
strict mypy checks over the new module and test both passed before canonical artifact generation.

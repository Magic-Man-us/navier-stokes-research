# Pressure--Riccati depletion no-go Python design

Status: frozen implementation design before owned source or test edits.

## Owned paths

- `src/ns_persistence/certification/pressure_riccati_depletion_no_go.py`
- `tests/test_pressure_riccati_depletion_no_go.py`
- `proofs/pressure-riccati-depletion-no-go.md`
- `research/pressure-riccati-depletion-no-go.md`
- `research/runs/pressure-riccati-depletion-no-go/README.md`
- canonical certificate and evidence-summary JSON in that evidence directory
- the charter, theorem bridge, and journal only for final status updates

The existing quartic certificate and its artifacts remain byte-unchanged.

## Boundary and models

The owner is one exact continuum certificate module. It accepts no untrusted
runtime input for mathematical construction. File paths enter only through the
CLI evidence-summary and verification commands. All serialized records inherit
a local `BaseModel` with `ConfigDict(extra="forbid", frozen=True, strict=True,
validate_default=True)`.

The module defines exact-rational, witness-invariant, Riccati-identity,
positive-ray, negative-ray, truth-boundary, mathematical-payload, certificate,
artifact, and evidence-summary models. Cross-field validators reconstruct all
fixed values and the mathematical digest without I/O. File hashing and stored
JSON validation occur only in the summary boundary functions.

## Exact reconstruction

Reuse only the already certified positive modes and coefficients. Implement a
separate Gaussian-rational sparse convolution for:

1. Hermitian field construction, structural validation, curl, strain, and
   Laplacian;
2. the Leray-projected Euler velocity derivative;
3. the pressure Poisson source and full pressure Hessian;
4. `E`, `P`, `R`, and `DR[h]`;
5. direct `Q_p`, its strain-square and pressure pieces, and direct `Q_nu`, its
   two viscous pieces;
6. amplitude homogeneity and the exact quotient formulas.

The packet must obtain both

```text
Qcal_nu(A v)/r(A v)^2 = 201 - 3 nu/A
Qcal_nu(-A v) = (268/27) A^2 + (4/27) nu A
```

for `A>0`. The negative ray proves failure of a literal all-state estimate for
every finite `theta` and `C0`; the positive ray proves failure on `r>=0` for
every `theta<201` and finite `C0`.

## Public functions

- `build_pressure_riccati_depletion_no_go()` returns the strict certificate.
- `exact_positive_ray_values(amplitude, viscosity)` returns the exact positive
  quotient data and rejects nonpositive arguments.
- `exact_negative_ray_values(amplitude, viscosity)` uses positive magnitude
  `amplitude` for `-amplitude*v` and rejects nonpositive arguments.
- `exact_positive_violating_amplitude(theta, c0, viscosity, lambda1)` returns
  an exact sufficient amplitude for `theta<201`, `c0>=0`, and positive
  viscosity/eigenvalue.
- `exact_negative_violating_amplitude(c0, viscosity, lambda1)` returns an exact
  sufficient magnitude for any finite rational `theta`, which drops out
  because `r_+^2=0`, with `c0>=0` and positive viscosity/eigenvalue.
- summary build/verify and CLI `build`, `summary`, and `verify` mirror the
  adjacent exact packet.

## Red-green acceptance tests

1. Import/build test initially fails because the module does not exist.
2. Structural and exact invariant tests require `18`, `60`, `4`, `536/3`, and
   `-16` from complete convolution.
3. Independent decompositions require `168`, `32/3`, `-16`, and `0`, and both
   routes must agree exactly.
4. Positive and negative amplitude formulas are checked at several exact
   rational amplitudes and viscosities.
5. Constructed amplitudes must strictly violate their corresponding
   inequalities for several `theta`, `C0`, viscosity, and `lambda1` values.
6. Invalid parameter domains, extra fields, scalar mutation, digest forgery,
   broader truth claims, artifact mutation, and wrong artifact order fail
   closed.
7. Canonical JSON rebuilds byte-for-byte; a clean copied-root packet reproduces
   and verifies both JSON artifacts.
8. Proof, research, evidence, bridge, charter, and journal retain the exact
   theorem boundary and distinguish the two quantifier cases.

## Verification

Run focused pytest, Ruff, formatting check, strict mypy, copied-root replay,
adjacent pressure tests, the complete suite, and both scanners. No public API
or dependency migration is intended; the new JSON schemas are additive and
versioned.

# Pressure--Riccati localized dangerous-storage no-go Python design

Status: frozen before owned source and test implementation.

## Owned paths

- `src/ns_persistence/certification/pressure_riccati_localized_dangerous_storage_no_go.py`
- `tests/test_pressure_riccati_localized_dangerous_storage_no_go.py`
- `proofs/pressure-riccati-localized-dangerous-storage-no-go.md`
- `research/pressure-riccati-localized-dangerous-storage-no-go.md`
- evidence README, certificate, and summary under the matching run directory
- charter, theorem bridge, and journal only after the proof survives review

## Certificate boundary

Strict immutable Pydantic v2 models will fail-close:

- transitive authentication of the sealed dangerous-subquadratic source;
- the periodic-to-compact Følner construction and the separate pressure lemma,
  explicitly labeled analytic-only rather than numerically certified;
- the fixed-compact-witness quantifier before the expanding-torus limit;
- expanding-torus pressure convergence and uniform local `H5` continuity;
- every Jacobian, amplitude, frequency, viscosity, and physical-time power;
- the shrinking kinetic radius squared, its comparison with `R_*^2`, and the
  locally bounded whole-ball storage class;
- explicit false fields for derivative-unbounded storage, histories, fixed
  physical horizons, continuation, and every Clay-level conclusion.

An exact helper will compute the localized covariance for rational `nu`,
`eta`, frequency, and abstract rational large-torus observables. It will use
one validated parameter model and reject non-strict or Boolean boundary input.
The helper is a scaling oracle, not a numerical construction of `W`.

## Red--green and verification

The first focused test must fail because the module does not exist. Green
tests cover source authentication, all localized powers, exact helper values,
the fixed-before-limit quantifier, pressure-mean cancellation, locally bounded
storage, mutation rejection, canonical build/verify, clean-copy replay, and
document scope. Focused and adjacent tests, Ruff, formatting, strict mypy,
both scanners, independent mathematical and implementation audits, and a
final hostile review are mandatory before commit.

Finite falsifiers are a pressure-Poisson source with nonzero mean, a boundary
layer not negligible relative to volume, an `L` that grows with `n`, a missing
`n^-3` Jacobian, nonuniform expanding-torus local constants, or any storage
claim stronger than uniform boundedness on a whole `L2` neighborhood of zero.

# Pressure--Riccati dangerous-region subquadratic storage no-go Python design

Status: implemented exactly as frozen; final audits found no actionable defect.

## Owned paths

- src/ns_persistence/certification/pressure_riccati_dangerous_subquadratic_storage_no_go.py
- tests/test_pressure_riccati_dangerous_subquadratic_storage_no_go.py
- proofs/pressure-riccati-dangerous-subquadratic-storage-no-go.md
- research/pressure-riccati-dangerous-subquadratic-storage-no-go.md
- evidence README, certificate, and summary under the matching run directory
- charter, theorem bridge, and journal only for final checkpoint status

## Certificate boundary

Strict immutable Pydantic v2 models will fail-close:

- authentication of the sealed kinetic-storage and instantaneous source
  digests;
- exact reconstruction of the positive witness values;
- every joint amplitude/frequency/viscosity exponent;
- the exact admissibility threshold and initial margin;
- the fixed-eta local continuity lemma;
- the global L2-ball envelope and its o(R^2) condition;
- explicit false fields for the quadratic boundary and every broader claim.

The public exact helper accepts rational theorem parameters and positive integer
frequency, computes the physical initial terms exactly, and rejects every
inadmissible or non-strict boundary.

## Red-green and verification

The first focused test must fail because the module does not exist. Green tests
cover source reconstruction, scaling powers, the sharp parameter threshold,
exact physical values, strict input rejection, re-signed mutation rejection,
canonical build/verify, clean copied-root replay, and document scope. Focused
and adjacent tests, Ruff, formatting, strict mypy, both scanners, two
independent mathematical audits, and a final hostile review are mandatory
before commit.

The finite falsifiers are a wrong source sign, scaling exponent, initial margin,
integer-cover identity, local continuity statement, or a storage envelope
whose asserted o(R^2) behavior is not uniform on the whole ball.

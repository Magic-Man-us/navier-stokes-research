# Pressure--Riccati kinetic-ball storage no-go Python design

Status: frozen before owned source and test implementation.

## Owned paths

- `src/ns_persistence/certification/pressure_riccati_kinetic_storage_no_go.py`
- `tests/test_pressure_riccati_kinetic_storage_no_go.py`
- `proofs/pressure-riccati-kinetic-storage-no-go.md`
- `research/pressure-riccati-kinetic-storage-no-go.md`
- `research/runs/pressure-riccati-kinetic-storage-no-go/README.md`
- canonical certificate and summary JSON in that evidence directory
- charter, theorem bridge, and journal only for final checkpoint status

## Certificate boundary

Strict immutable Pydantic v2 models will record and fail-close:

- the authenticated turnover-window source digest;
- exact amplitude, frequency, viscosity, and time powers;
- exact negative-witness values `r=-2/9`, `H=268/27`, `G=4/27`;
- the heat-perturbation local analytic lemma without a fabricated horizon;
- the fixed-kinetic-ball endpoint bound and theorem quantifiers;
- explicit false fields for every broader conclusion.

Public exact functions compute the heat-layer parameter and initial physical
terms at rational amplitude and viscosity and integer frequency. They reject
invalid domains. The finite certificate records the analytic lemma; the proof
establishes it.

## Red-green and verification

The first test must fail because the new module is absent. Green tests cover
source authentication, every scaling exponent, exact physical terms,
frequency divergence, strict parameter validation, mutation rejection,
canonical build/verify, copied-root replay, and documentation scope. Focused
and adjacent tests, Ruff, formatting, strict mypy, both scanners, and hostile
review are mandatory before commit.

The theorem's finite falsifiers are a wrong source sign, a wrong scaling
power, loss of integer same-torus periodicity, failure of the local heat-flow
limit, or an endpoint functional claimed to be kinetic-ball-bounded whose
bound actually depends on frequency.

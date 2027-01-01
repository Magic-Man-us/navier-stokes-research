# B204 evidence packet

This directory freezes the executable evidence for finite-support rigidity of
an open B201 equality interval.

## Artifacts

- `b204-certificate.json` contains the strict mathematical payload and its
  mathematical SHA-256 digest.
- `b204-summary.json` hashes the source, proof, research record, this README,
  certificate, and focused tests. The summary does not hash itself.

## Rebuild

From the repository root:

```bash
PYTHONPATH=src .venv/bin/python -m \
  ns_persistence.certification.finite_support_equality_interval_rigidity \
  build \
  research/runs/b204-finite-support-equality-interval-rigidity/b204-certificate.json

PYTHONPATH=src .venv/bin/python -m \
  ns_persistence.certification.finite_support_equality_interval_rigidity \
  summary . \
  research/runs/b204-finite-support-equality-interval-rigidity/b204-summary.json
```

## Verification

```bash
.venv/bin/pytest -q \
  tests/test_b204_finite_support_equality_interval_rigidity.py
.venv/bin/pytest -q \
  tests/test_b201_projective_square_identity.py \
  tests/test_b202_instantaneous_residual_gap_scout.py \
  tests/test_b203_euler_invariant_residual_gap.py \
  tests/test_b204_finite_support_equality_interval_rigidity.py
.venv/bin/ruff check \
  src/ns_persistence/certification/finite_support_equality_interval_rigidity.py \
  tests/test_b204_finite_support_equality_interval_rigidity.py
.venv/bin/ruff format --check \
  src/ns_persistence/certification/finite_support_equality_interval_rigidity.py \
  tests/test_b204_finite_support_equality_interval_rigidity.py
.venv/bin/mypy --strict \
  src/ns_persistence/certification/finite_support_equality_interval_rigidity.py \
  tests/test_b204_finite_support_equality_interval_rigidity.py
```

## Scope

The packet proves an exact equality reduction, reverse-heat representation,
full ordered convolution identity, finite-support rigidity, and a necessary
infinite-support shellwise helicity constraint. It proves no infinite-support
rigidity, uniform residual gap, continuation, global regularity, Clay result,
or literature novelty.

# B203 evidence packet

This directory freezes the executable evidence for the exact state-dependent
Euler-invariant residual gap.

## Artifacts

- `b203-certificate.json` contains the strict mathematical payload and its
  mathematical SHA-256 digest.
- `b203-summary.json` hashes the source, proof, research record, this README,
  certificate, and focused tests. The summary does not hash itself.

## Rebuild

From the repository root:

```bash
PYTHONPATH=src .venv/bin/python -m \
  ns_persistence.certification.euler_invariant_residual_gap \
  build \
  research/runs/b203-euler-invariant-residual-gap/b203-certificate.json

PYTHONPATH=src .venv/bin/python -m \
  ns_persistence.certification.euler_invariant_residual_gap \
  summary . \
  research/runs/b203-euler-invariant-residual-gap/b203-summary.json
```

## Verification

```bash
.venv/bin/pytest -q tests/test_b203_euler_invariant_residual_gap.py
.venv/bin/pytest -q \
  tests/test_b201_projective_square_identity.py \
  tests/test_b202_instantaneous_residual_gap_scout.py \
  tests/test_b203_euler_invariant_residual_gap.py
.venv/bin/ruff check \
  src/ns_persistence/certification/euler_invariant_residual_gap.py \
  tests/test_b203_euler_invariant_residual_gap.py
.venv/bin/ruff format --check \
  src/ns_persistence/certification/euler_invariant_residual_gap.py \
  tests/test_b203_euler_invariant_residual_gap.py
.venv/bin/mypy --strict \
  src/ns_persistence/certification/euler_invariant_residual_gap.py \
  tests/test_b203_euler_invariant_residual_gap.py
```

## Scope

The packet proves a state-dependent Gram/pseudoinverse bound and exact strict
gap conditions. It proves no uniform `rho` gap, centered-action upper budget,
trajectory-history bound, continuation, global regularity, Clay result, or
literature novelty.

# B207 evidence packet

This directory freezes the exact certificate for the first-order shear
eigenstate bifurcation obstruction, its quadratic tangency estimate, and its
explicit second-order forcing/non-tangent witness.

## Artifacts

- `b207-certificate.json` contains the strict mathematical payload and exact
  Fourier witness with a mathematical SHA-256 digest.
- `b207-summary.json` hashes the source, proof, research record, this README,
  certificate, and focused tests. It does not hash itself.
- Verification re-derives the canonical certificate and summary bytes from the
  frozen source before accepting their hashes, so a schema-valid stale payload
  is not sufficient.

## Rebuild

From the repository root:

```bash
PYTHONPATH=src .venv/bin/python -B -m \
  ns_persistence.certification.shear_eigenstate_bifurcation_obstruction \
  build research/runs/b207-shear-eigenstate-bifurcation-obstruction/b207-certificate.json

PYTHONPATH=src .venv/bin/python -B -m \
  ns_persistence.certification.shear_eigenstate_bifurcation_obstruction \
  summary . \
  research/runs/b207-shear-eigenstate-bifurcation-obstruction/b207-summary.json
```

## Verification

```bash
.venv/bin/pytest -q tests/test_b207_shear_eigenstate_bifurcation_obstruction.py
.venv/bin/pytest -q \
  tests/test_b204_finite_support_equality_interval_rigidity.py \
  tests/test_b206_equality_tail_depletion.py \
  tests/test_b207_shear_eigenstate_bifurcation_obstruction.py
.venv/bin/ruff check \
  src/ns_persistence/certification/shear_eigenstate_bifurcation_obstruction.py \
  tests/test_b207_shear_eigenstate_bifurcation_obstruction.py
.venv/bin/ruff format --check \
  src/ns_persistence/certification/shear_eigenstate_bifurcation_obstruction.py \
  tests/test_b207_shear_eigenstate_bifurcation_obstruction.py
.venv/bin/mypy --strict \
  src/ns_persistence/certification/shear_eigenstate_bifurcation_obstruction.py \
  tests/test_b207_shear_eigenstate_bifurcation_obstruction.py
```

## Scope

The certificate proves a full-PDE first-order obstruction and local quadratic
tangency bound. Its exact quadratic forcing witness is explicitly not a
linearized kernel tangent. It proves no nonzero branch or complete branch
exclusion, uniform gap, equality interval, continuation, global regularity,
Clay result, or literature novelty.

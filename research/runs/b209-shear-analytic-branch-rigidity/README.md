# B209 evidence packet

This directory freezes the exact certificate for the self-contained
streamwise-kernel theorem, the `x`-independent spectral-gap classification,
local Banach-analytic `beta=0` rigidity, and smooth beta-jet flatness.

## Artifacts

- `b209-certificate.json` contains the strict mathematical payload and exact
  rational witnesses with a mathematical SHA-256 digest. It also records the
  runtime-derived SHA-256 of the target generator source, without embedding a
  self-referential source hash in that generator.
- `b209-summary.json` hashes the source, proof, research record, this README,
  certificate, and focused tests. It does not hash itself.

Verification rebuilds canonical certificate bytes from the executing source.
Consequently, a stale certificate fails even if a coordinated summary update
re-hashes a changed source file.

## Rebuild

From the repository root:

```bash
PYTHONPATH=src .venv/bin/python -B -m \
  ns_persistence.certification.shear_analytic_branch_rigidity \
  build research/runs/b209-shear-analytic-branch-rigidity/b209-certificate.json

PYTHONPATH=src .venv/bin/python -B -m \
  ns_persistence.certification.shear_analytic_branch_rigidity \
  summary . \
  research/runs/b209-shear-analytic-branch-rigidity/b209-summary.json
```

## Verification

```bash
.venv/bin/pytest -q tests/test_b209_shear_analytic_branch_rigidity.py
.venv/bin/pytest -q \
  tests/test_b207_shear_eigenstate_bifurcation_obstruction.py \
  tests/test_b209_shear_analytic_branch_rigidity.py
.venv/bin/ruff check \
  src/ns_persistence/certification/shear_analytic_branch_rigidity.py \
  tests/test_b209_shear_analytic_branch_rigidity.py
.venv/bin/ruff format --check \
  src/ns_persistence/certification/shear_analytic_branch_rigidity.py \
  tests/test_b209_shear_analytic_branch_rigidity.py
.venv/bin/mypy --strict \
  src/ns_persistence/certification/shear_analytic_branch_rigidity.py \
  tests/test_b209_shear_analytic_branch_rigidity.py
```

## Scope

The certificate is local to the stated shear and Banach branch. Smooth
branches receive only jet-flatness conclusions. It proves no flat-branch
exclusion, uniqueness of `beta=0` deformations, nonlocal classification,
uniform gap, continuation, global regularity, Clay result, or literature
novelty.

# B180 exact state/reference contact obstruction evidence

This directory contains the fail-closed certificate for the B180 theorem. It reconstructs a
strict rational bound `0<Theta(w)<1/51200`, the exact ray optimum, the unique implicit positive
reference ratio, and the adverse contact signs

```text
F'(0)>0,       G(u_*)<0.
```

The theorem is deliberately state/reference only. Its constructed `E_ref` is smaller than the
actual initial enstrophy of the solution launched at `u_*`; it certifies no canonical realized
first contact, reachability theorem, blowup, global continuation, unrestricted regularity, or
Clay claim.

The certificate separately locks the exact fourteen-file package-initializer import closure
executed before B180 by the documented `python -m` command. The summary locks the B180 source
itself. A fresh isolated subprocess test observes `sys.modules`, hashes the loaded project files,
and requires that exact fifteen-file execution set.

## Rebuild

From the repository root:

```bash
PYTHONDONTWRITEBYTECODE=1 uv run python \
  -m ns_persistence.certification.stationary_shape_contact_obstruction \
  build . \
  research/runs/b180-state-reference-contact-obstruction/b180-state-reference-contact-obstruction.json

PYTHONDONTWRITEBYTECODE=1 uv run python \
  -m ns_persistence.certification.stationary_shape_contact_obstruction \
  summary . \
  proofs/b180-state-reference-contact-obstruction.md \
  research/runs/b180-state-reference-contact-obstruction/README.md \
  research/runs/b180-state-reference-contact-obstruction/b180-state-reference-contact-obstruction.json \
  research/runs/b180-state-reference-contact-obstruction/b180-summary.json
```

## Verification

```bash
PYTHONDONTWRITEBYTECODE=1 uv run pytest -p no:cacheprovider -q \
  tests/test_b180_state_reference_contact_obstruction.py

PYTHONDONTWRITEBYTECODE=1 uv run pytest -p no:cacheprovider -q \
  tests/test_b168_directed_tail_multiplier.py \
  tests/test_b170_canonical_center_bridge.py \
  tests/test_b175_exact_stationary_shape_root.py \
  tests/test_b179_initial_nse_curvature.py \
  tests/test_b180_state_reference_contact_obstruction.py

uv run ruff check \
  src/ns_persistence/certification/stationary_shape_contact_obstruction.py \
  tests/test_b180_state_reference_contact_obstruction.py

uv run ruff format --check \
  src/ns_persistence/certification/stationary_shape_contact_obstruction.py \
  tests/test_b180_state_reference_contact_obstruction.py

uv run mypy --strict \
  src/ns_persistence/certification/stationary_shape_contact_obstruction.py \
  tests/test_b180_state_reference_contact_obstruction.py
```

The certificate and summary are deterministic JSON. Rebuilding them must be byte-identical to the
checked artifacts.

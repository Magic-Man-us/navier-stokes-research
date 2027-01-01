# Exact quartic strain-pressure coercivity no-go

This evidence directory contains the canonical certificate for the connected
rank-three field in `proofs/quartic-strain-pressure-coercivity-no-go.md`.
The module evaluates full continuum convolution over every sparse Fourier pair;
it is not a grid quadrature or truncated pseudo-spectral measurement. Arithmetic
is exact `Fraction`-valued Gaussian rational arithmetic throughout.

Rebuild the certificate from the repository root:

```bash
.venv/bin/python -B -m \
  ns_persistence.certification.quartic_strain_pressure_coercivity_no_go \
  build \
  research/runs/quartic-strain-pressure-coercivity-no-go/quartic-strain-pressure-coercivity-no-go.json
.venv/bin/python -B -m \
  ns_persistence.certification.quartic_strain_pressure_coercivity_no_go \
  summary . \
  research/runs/quartic-strain-pressure-coercivity-no-go/quartic-strain-pressure-coercivity-no-go-summary.json
.venv/bin/python -B -m \
  ns_persistence.certification.quartic_strain_pressure_coercivity_no_go \
  verify . \
  research/runs/quartic-strain-pressure-coercivity-no-go/quartic-strain-pressure-coercivity-no-go-summary.json
```

Verify the packet:

```bash
.venv/bin/pytest -q tests/test_quartic_strain_pressure_coercivity_no_go.py
.venv/bin/ruff check \
  src/ns_persistence/certification/quartic_strain_pressure_coercivity_no_go.py \
  tests/test_quartic_strain_pressure_coercivity_no_go.py
.venv/bin/mypy \
  src/ns_persistence/certification/quartic_strain_pressure_coercivity_no_go.py \
  tests/test_quartic_strain_pressure_coercivity_no_go.py
```

The JSON certifies only the exact instantaneous coercivity no-go stated in the
proof. It does not certify global regularity or a general failure of
pressure-Hessian depletion. In particular, \(N_4\) is the total Euler strain
production, not the pressure contribution alone.

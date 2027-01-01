# Exact pressure--Riccati depletion no-go

This directory contains the canonical certificate for the instantaneous
pressure--Riccati no-go proved in
`proofs/pressure-riccati-depletion-no-go.md`. The module performs full
continuum convolution over every pair of sparse Fourier modes. It is not a
grid quadrature or a pseudo-spectral truncation. All arithmetic is exact
`Fraction`-valued Gaussian-rational arithmetic.

Rebuild the certificate and hash-bound summary from the repository root:

```bash
.venv/bin/python -B -m \
  ns_persistence.certification.pressure_riccati_depletion_no_go \
  build \
  research/runs/pressure-riccati-depletion-no-go/pressure-riccati-depletion-no-go.json
.venv/bin/python -B -m \
  ns_persistence.certification.pressure_riccati_depletion_no_go \
  summary . \
  research/runs/pressure-riccati-depletion-no-go/pressure-riccati-depletion-no-go-summary.json
.venv/bin/python -B -m \
  ns_persistence.certification.pressure_riccati_depletion_no_go \
  verify . \
  research/runs/pressure-riccati-depletion-no-go/pressure-riccati-depletion-no-go-summary.json
```

Verify the packet:

```bash
.venv/bin/pytest -q tests/test_pressure_riccati_depletion_no_go.py
.venv/bin/ruff check \
  src/ns_persistence/certification/pressure_riccati_depletion_no_go.py \
  tests/test_pressure_riccati_depletion_no_go.py
.venv/bin/mypy \
  src/ns_persistence/certification/pressure_riccati_depletion_no_go.py \
  tests/test_pressure_riccati_depletion_no_go.py
```

The JSON certifies two distinct statements: the literal all-state bound using
`r_+^2` fails for every finite coefficient, while its restriction to `r>=0`
fails below the exact positive-ray asymptotic coefficient `201`. It does not
certify failure of trajectory-dependent or time-integrated depletion, global
regularity, finite-time blowup, or any Clay conclusion.

# Exact pressure-Hessian maximum-strain discriminator

This directory contains a canonical exact certificate and hash-bound evidence
summary for the true-pressure maximum-strain machine prefilter. Sparse Fourier
convolutions use `Fraction`-valued Gaussian rationals; they are neither grid
quadrature nor floating-point sampling.

From the repository root, rebuild and verify the artifacts with:

```bash
.venv/bin/python -B -m \
  ns_persistence.certification.pressure_hessian_maximum_strain_discriminator \
  build \
  research/runs/pressure-hessian-maximum-strain-discriminator/pressure-hessian-maximum-strain-discriminator.json
.venv/bin/python -B -m \
  ns_persistence.certification.pressure_hessian_maximum_strain_discriminator \
  summary . \
  research/runs/pressure-hessian-maximum-strain-discriminator/pressure-hessian-maximum-strain-discriminator-summary.json
.venv/bin/python -B -m \
  ns_persistence.certification.pressure_hessian_maximum_strain_discriminator \
  verify . \
  research/runs/pressure-hessian-maximum-strain-discriminator/pressure-hessian-maximum-strain-discriminator-summary.json
```

Run focused verification with:

```bash
.venv/bin/pytest -q \
  tests/test_pressure_hessian_maximum_strain_discriminator.py
.venv/bin/ruff check \
  src/ns_persistence/certification/pressure_hessian_maximum_strain_discriminator.py \
  tests/test_pressure_hessian_maximum_strain_discriminator.py
.venv/bin/mypy --strict \
  src/ns_persistence/certification/pressure_hessian_maximum_strain_discriminator.py \
  tests/test_pressure_hessian_maximum_strain_discriminator.py
```

The machine evidence certifies exact pressure closure, structured Hdev curl and
divergence, full-Hessian compatibility, material `Q`, `R_A`, and `V`
identities, the complete maximum-strain identity, and a nilpotent-shear guard.
The maximum Dini lemma, Osgood comparison, and continuation criterion are
analytic-only. The packet does not prove their pressure hypothesis, define an
averaged/Tao operator, pass the Tao filter, control a continuation norm for all
data, or establish any Clay conclusion.

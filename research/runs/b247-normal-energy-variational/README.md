# B247 normal-energy variational artifact

`b247-report.json` is the canonical strict artifact for the exact B247 theorem
and its explicitly nondirected sampled candidate boundary.

Rebuild it from the repository root with

```bash
.venv/bin/python -m ns_persistence.certification.b247_normal_energy_variational \
  research/runs/b247-normal-energy-variational/b247-report.json
```

Validate it with

```bash
.venv/bin/pytest -q tests/test_b247_normal_energy_variational.py
.venv/bin/ruff check \
  src/ns_persistence/certification/b247_normal_energy_variational.py \
  tests/test_b247_normal_energy_variational.py
.venv/bin/ruff format --check \
  src/ns_persistence/certification/b247_normal_energy_variational.py \
  tests/test_b247_normal_energy_variational.py
.venv/bin/mypy --strict \
  src/ns_persistence/certification/b247_normal_energy_variational.py \
  tests/test_b247_normal_energy_variational.py
```

Canonical identities:

```text
proof SHA-256
323cf888eff7a0b09fcaf1b72c32077dad6eb58ea0c606844beeb5b3e4155bf5

source SHA-256
4221cb0cd4f93159cdc49682e481e92fe75d7721a0a2d12b4e58acdbb679fe17

payload SHA-256
b922033253fe2fdd4ce62dc3582b40f2e9d465d19633430452ce9ac293e05f61

report SHA-256
94ae2c9b22ec3597607424199e059af99c829faef20479915ded5700807bf529
```

The exact artifact proves the normal-energy identity, finite trial lower bound,
nested Loewner monotonicity, residual-gap formula, and a rational
false-Galerkin counterexample. It records a 157-column positive observation as
unsealed local reconnaissance, not independently replayable evidence. The
scout truncates between transport actions and does not enclose analytic tails.
It does not decide the current kernel, construct a nonlinear solution, prove
Navier--Stokes regularity, or solve the Clay problem.

Final verification: 11 focused tests and the 138-test B233--B247 transitive
suite pass; Ruff lint and formatting, strict mypy, both deterministic scanners,
byte-identical report replay, and diff checks pass. Both independent final
hostile rereviews return `GO`.

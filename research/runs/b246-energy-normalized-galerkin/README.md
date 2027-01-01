# B246 energy-normalized Galerkin artifact

`b246-report.json` is the canonical strict certificate for B246.

Rebuild it from the repository root with

```bash
.venv/bin/python -m ns_persistence.certification.b246_energy_normalized_galerkin \
  research/runs/b246-energy-normalized-galerkin/b246-report.json
```

Validate and test it with

```bash
.venv/bin/pytest -q tests/test_b246_energy_normalized_galerkin.py
.venv/bin/ruff check \
  src/ns_persistence/certification/b246_energy_normalized_galerkin.py \
  tests/test_b246_energy_normalized_galerkin.py
.venv/bin/mypy --strict \
  src/ns_persistence/certification/b246_energy_normalized_galerkin.py
```

Canonical identities:

```text
source SHA-256
09a8e0b645429018e74ea6297576eb8b65ee796bb9d6707965e8cf1e20d27131

payload SHA-256
a52da39c30defb6c8aa0aeb36a5f0a8b479ce10c1520510f7642b4da5908c4c5

report SHA-256
6592e3400138afead5c9f7d0058a3b69722a893b80e3210bfa50880fc8acece4
```

The report proves the exact energy-normalized compact-Galerkin theorem and an
exact no-go for controlling B233's abstract analytic profile class from ideal
exact values on one uniform grid. It explicitly does not claim that the alias
witness preserves B234's binary64 bytes. The sealed B245 values in the report
are nondirected diagnostic context only. The artifact does not direct the
intended B234 analytic tail or B245 margin, close the finite sufficient gate,
decide a kernel, construct a stationary root, control a trajectory, prove
Navier--Stokes regularity, or solve the Clay problem.

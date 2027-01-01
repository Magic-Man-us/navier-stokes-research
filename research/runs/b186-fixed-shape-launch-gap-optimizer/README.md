# B186 evidence packet

This directory stores the observational replay for the exact fixed-shape
launch-gap optimizer.

Files:

- `b186-pilot.json`: all 64 oriented B185 ray records, the exact B184 upper
  ratio, direct checks at two viscosities, summary, and truth boundary.

Build command:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m \
  ns_persistence.certification.fixed_shape_launch_gap_optimizer \
  --output \
  research/runs/b186-fixed-shape-launch-gap-optimizer/b186-pilot.json
```

Verification command:

```bash
.venv/bin/python -B -m pytest -q \
  tests/test_b186_fixed_shape_launch_gap_optimizer.py
.venv/bin/ruff check \
  src/ns_persistence/certification/fixed_shape_launch_gap_optimizer.py \
  tests/test_b186_fixed_shape_launch_gap_optimizer.py
.venv/bin/ruff format --check \
  src/ns_persistence/certification/fixed_shape_launch_gap_optimizer.py \
  tests/test_b186_fixed_shape_launch_gap_optimizer.py
.venv/bin/mypy --strict \
  src/ns_persistence/certification/fixed_shape_launch_gap_optimizer.py \
  tests/test_b186_fixed_shape_launch_gap_optimizer.py
```

The exact theorem concerns supplied exact ray coefficients. The 64-shape replay
is observational because its Fourier coefficients are binary64 values without
rigorous interval enclosures. It proves no dynamical, trajectory, first-contact,
continuation, regularity, or Clay statement.

Frozen SHA-256 values:

```text
source  11ffa0318de1f89cdc18c7fa4bdb9e1f8669e68325369da87d0ba86ada19c27e
test    c0e5b3f4d838b3c41c351fa5ac744b93f0f878a131df970ec493e32b401a370c
pilot   7d61dd24cdefdedb38b5249aaca63047e2fd379898c0301fbf81e4d7caebd664
```

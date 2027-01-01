# B206 evidence packet

This directory freezes the executable evidence for the exact low-output
recurrence and equality-tail depletion theorem.

## Artifacts

- `b206-certificate.json` contains the strict mathematical payload and its
  mathematical SHA-256 digest.
- `b206-summary.json` hashes the source, proof, research record, this README,
  certificate, and focused tests. The summary does not hash itself.

## Rebuild

From the repository root:

```bash
PYTHONPATH=src .venv/bin/python -m \
  ns_persistence.certification.equality_tail_depletion \
  build research/runs/b206-equality-tail-depletion/b206-certificate.json

PYTHONPATH=src .venv/bin/python -m \
  ns_persistence.certification.equality_tail_depletion \
  summary . research/runs/b206-equality-tail-depletion/b206-summary.json
```

## Verification

```bash
.venv/bin/pytest -q tests/test_b206_equality_tail_depletion.py
.venv/bin/pytest -q \
  tests/test_b204_finite_support_equality_interval_rigidity.py \
  tests/test_b206_equality_tail_depletion.py
.venv/bin/ruff check \
  src/ns_persistence/certification/equality_tail_depletion.py \
  tests/test_b206_equality_tail_depletion.py
.venv/bin/ruff format --check \
  src/ns_persistence/certification/equality_tail_depletion.py \
  tests/test_b206_equality_tail_depletion.py
.venv/bin/mypy --strict \
  src/ns_persistence/certification/equality_tail_depletion.py \
  tests/test_b206_equality_tail_depletion.py
```

## Scope

The packet proves a necessary selected-pair recurrence and arbitrary
inverse-power depletion of an already exponential equality tail. The scalar
example satisfies only the terminal decay and helicity conditions and violates
the recurrence. The packet proves no uniform constants, finite-support result
for the full recurrence, infinite-support rigidity, continuation, global
regularity, Clay result, or literature novelty.

# B179 initial NSE curvature evidence

This directory contains the strict B179 certificate and its independent
artifact summary. The packet locks the sealed B169, B175, B176, and B178
inputs, reconstructs their semantic gates, and records exact rational
arithmetic for the smooth bootstrap and initial local-NSE curvature theorem.

B169 predates the summary-JSON convention. Its complete available evidence
quartet is source, proof, certificate, and evidence README; all four bytes are
locked. B175, B176, and B178 each contribute source, proof, certificate, and
summary JSON.

Build from the repository root:

```bash
uv run python -m ns_persistence.certification.stationary_shape_nse_curvature \
  build . \
  research/runs/b179-initial-nse-curvature/b179-initial-nse-curvature.json

uv run python -m ns_persistence.certification.stationary_shape_nse_curvature \
  summary . \
  proofs/b179-initial-nse-curvature.md \
  research/runs/b179-initial-nse-curvature/README.md \
  research/runs/b179-initial-nse-curvature/b179-initial-nse-curvature.json \
  research/runs/b179-initial-nse-curvature/b179-summary.json
```

Verify:

```bash
uv run pytest -q tests/test_b179_initial_nse_curvature.py
uv run pytest -q \
  tests/test_b169_forced_stationary_regularity.py \
  tests/test_b175_exact_stationary_shape_root.py \
  tests/test_b176_quotient_local_maximum.py \
  tests/test_b178_instantaneous_nse_transversality.py \
  tests/test_b179_initial_nse_curvature.py
uv run ruff check \
  src/ns_persistence/certification/stationary_shape_nse_curvature.py \
  tests/test_b179_initial_nse_curvature.py
uv run mypy \
  src/ns_persistence/certification/stationary_shape_nse_curvature.py \
  tests/test_b179_initial_nse_curvature.py
git diff --check -- \
  src/ns_persistence/certification/stationary_shape_nse_curvature.py \
  proofs/b179-initial-nse-curvature.md \
  research/runs/b179-initial-nse-curvature \
  tests/test_b179_initial_nse_curvature.py
```

The certificate proves only spatial smoothness of the stationary shape, exact
strictly negative initial curvature, and a nonquantitative local drop along the
smooth local projected NSE solution. It does not prove analyticity, an explicit
time horizon, global continuation, blowup, general NSE regularity, or a Clay
result.

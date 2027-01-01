# B177 replay

From the project root, rebuild the exact certificate and summary with:

```bash
.venv/bin/python -m ns_persistence.certification.stationary_shape_nse_no_go \
  build /tmp/b177-fixed-shape-nse-no-go.json

cmp /tmp/b177-fixed-shape-nse-no-go.json \
  research/runs/b177-fixed-shape-nse-no-go/b177-fixed-shape-nse-no-go.json

.venv/bin/python -m ns_persistence.certification.stationary_shape_nse_no_go \
  summary . proofs/b177-fixed-shape-nse-no-go.md \
  research/runs/b177-fixed-shape-nse-no-go/README.md \
  research/runs/b177-fixed-shape-nse-no-go/b177-fixed-shape-nse-no-go.json \
  /tmp/b177-summary.json

cmp /tmp/b177-summary.json \
  research/runs/b177-fixed-shape-nse-no-go/b177-summary.json
```

The focused gate is:

```bash
.venv/bin/pytest -q tests/test_b177_fixed_shape_nse_no_go.py
.venv/bin/ruff check src/ns_persistence/certification/stationary_shape_nse_no_go.py \
  tests/test_b177_fixed_shape_nse_no_go.py
.venv/bin/ruff format --check src/ns_persistence/certification/stationary_shape_nse_no_go.py \
  tests/test_b177_fixed_shape_nse_no_go.py
.venv/bin/mypy src/ns_persistence/certification/stationary_shape_nse_no_go.py \
  tests/test_b177_fixed_shape_nse_no_go.py
```

The packet certifies only that the B175 root cannot generate an unforced viscous
amplitude-plus-translation fixed-shape periodic NSE trajectory.

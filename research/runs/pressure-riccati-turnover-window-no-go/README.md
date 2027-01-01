# Pressure--Riccati turnover-window no-go replay

This packet authenticates the sealed instantaneous source and certifies the
exact covariance and rational margins used in the turnover-window theorem.
The common local interval comes from the proof's standard Sobolev
well-posedness and inviscid-limit lemma; it is existential, not numerically
manufactured.

From the repository root, rebuild and verify the canonical artifacts:

~~~bash
.venv/bin/python -B -m \
  ns_persistence.certification.pressure_riccati_turnover_window_no_go \
  build \
  research/runs/pressure-riccati-turnover-window-no-go/pressure-riccati-turnover-window-no-go.json
.venv/bin/python -B -m \
  ns_persistence.certification.pressure_riccati_turnover_window_no_go \
  summary . \
  research/runs/pressure-riccati-turnover-window-no-go/pressure-riccati-turnover-window-no-go-summary.json
.venv/bin/python -B -m \
  ns_persistence.certification.pressure_riccati_turnover_window_no_go \
  verify . \
  research/runs/pressure-riccati-turnover-window-no-go/pressure-riccati-turnover-window-no-go-summary.json
~~~

Run the focused checks:

~~~bash
.venv/bin/pytest -q tests/test_pressure_riccati_turnover_window_no_go.py
.venv/bin/ruff check \
  src/ns_persistence/certification/pressure_riccati_turnover_window_no_go.py \
  tests/test_pressure_riccati_turnover_window_no_go.py
.venv/bin/mypy \
  src/ns_persistence/certification/pressure_riccati_turnover_window_no_go.py \
  tests/test_pressure_riccati_turnover_window_no_go.py
~~~

The JSON does not pretend to prove local PDE theory by serialization. It
records the analytic lemma and exactly verifies the algebra to which that
lemma is applied. The packet proves failure of one unweighted turnover-window
bound. It does not refute arbitrary memory or storage corrections and carries
no global or Clay conclusion.

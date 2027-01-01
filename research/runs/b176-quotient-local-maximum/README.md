# B176 quotient-local maximum replay

This packet promotes only the strict local maximum of the sealed B175 shape
modulo positive amplitude and `T3` translations. It does not claim a global
maximum, sharp constant, stationary Navier--Stokes solution, trajectory
theorem, NSE regularity theorem, or Clay result.

The analytic slice uses

```text
Psi(u,s,y)=B(exp(s) tau_y u)-B(w).
```

`Psi` is finite-mode analytic because `B` contains four fixed Fourier
coordinate evaluations. The packet explicitly does **not** assert that the
full translation action is `C1` on `H2`.

From the repository root:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python \
  -m ns_persistence.certification.stationary_quotient_local_maximum \
  build . /tmp/b176-quotient-local-maximum.json

cmp /tmp/b176-quotient-local-maximum.json \
  research/runs/b176-quotient-local-maximum/b176-quotient-local-maximum.json

PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python \
  -m ns_persistence.certification.stationary_quotient_local_maximum \
  summary . \
  research/runs/b176-quotient-local-maximum/b176-quotient-local-maximum.json \
  /tmp/b176-summary.json

cmp /tmp/b176-summary.json \
  research/runs/b176-quotient-local-maximum/b176-summary.json

PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider \
  tests/test_b176_quotient_local_maximum.py
```

The builder re-hashes the sealed B175 source, proof, certificate, and summary,
then strictly reparses the B175 certificate before accepting any conclusion.
It separately re-hashes the current `stationary_center_bridge.py` constants
and `stationary_tail_multiplier.py` interval implementation used by the
extended `R'=959/(5*10^11)` exact-`Fraction` `D3` calculation.

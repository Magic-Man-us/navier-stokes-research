# B240 fixed-Nz horizontal cutoff replay

B240 holds Nz=128 and uses Ny=(13,15,17) on the signed 8192 vertical FFT grid.
An initial pilot established the branch and resource scale. The stricter
decision thresholds below were then frozen before the canonical replay.

## Frozen B240 decision gate

The branch must retain its selected parity and satisfy the complete
pilot-informed B240 gate. Relative to the sealed (13,128) B238 baseline, the
three rows must satisfy:

~~~text
selected singular gap                > 5
low overlap defect                   < 1e-3
common-high overlap defect           < 1e-2
nested-full overlap defect           < 1e-3
retained candidate defect            < 0.05
admitted-shell energy                < 5e-4
candidate-norm relative change       < 5e-3
solve defect                         < 1e-10
finite-to-FFT action defect          < 1e-8
each horizontal and total step ratio < 0.95
horizontal final ratio               < 0.85
vertical final ratio                 < 2.00
total final ratio                    < 0.85
vertical/final-total ratio           < 0.25
Nyquist-edge exterior energy         < 1e-20
~~~

Both horizontal and total residuals must decrease by at least 5% on each
step. No monotonicity is required of the vertical collar or auxiliary
operator diagnostics. Failure of any gate remains a valid falsification of
this three-row extension.

## Canonical outcome

The canonical replay passed every frozen gate:

| Ny | horizontal | vertical | total |
|---:|---:|---:|---:|
| 13 | 1.55179108e-4 | 1.36373798e-5 | 1.55777192e-4 |
| 15 | 1.35790538e-4 | 1.73494181e-5 | 1.36894385e-4 |
| 17 | 1.20534010e-4 | 1.94932468e-5 | 1.22100100e-4 |

The final horizontal, vertical, and total ratios are 0.7767412211,
1.4293982526, and 0.7838124325. The vertical collar therefore rises while the
dominant horizontal collar falls enough to reduce the total. The persisted
payload digest is
`3f4f38231b5460d1dad7a587dd99f9c324ed5ee751e54412512e2f2aba74f0cf`;
the report SHA-256 is
`1a25e19c75eafa7ba5f066d5d6fad5a38837b5299a51c655a7fe3cdfcd114bbc`.

The run took 17.14 seconds wall time and 6,415,460 KiB peak RSS on the
current host. These resource observations are not mathematical premises.

## Reproduction

From the repository root:

~~~bash
.venv/bin/python -m ns_persistence.experiments.b240_horizontal_cutoff_replay /tmp/b240-report.json
.venv/bin/pytest -q tests/test_b239_analytic_vertical_tail.py tests/test_b240_horizontal_cutoff_replay.py
.venv/bin/ruff check src/ns_persistence/certification/b239_analytic_vertical_tail.py src/ns_persistence/experiments/b240_horizontal_cutoff_replay.py tests/test_b239_analytic_vertical_tail.py tests/test_b240_horizontal_cutoff_replay.py
.venv/bin/ruff format --check src/ns_persistence/certification/b239_analytic_vertical_tail.py src/ns_persistence/experiments/b240_horizontal_cutoff_replay.py tests/test_b239_analytic_vertical_tail.py tests/test_b240_horizontal_cutoff_replay.py
.venv/bin/mypy --strict src/ns_persistence/certification/b239_analytic_vertical_tail.py src/ns_persistence/experiments/b240_horizontal_cutoff_replay.py tests/test_b239_analytic_vertical_tail.py tests/test_b240_horizontal_cutoff_replay.py
~~~

The persisted report must exactly equal a fresh canonical replay. The B238
payload and its final row are sealed by their canonical digests. The B239
rational tail formula is recomputed at Ny=17 and must remain below 1e-152.

## Scope

This is finite binary64 reconnaissance plus an exact outside-grid analytic
tail bound. The retained-grid sampled-to-analytic operator difference remains
unenclosed. No cofinal sequence, adjoint kernel, source incompatibility,
stationary root, trajectory estimate, regularity theorem, or Clay solution is
claimed.

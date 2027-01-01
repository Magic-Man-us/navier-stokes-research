# B241 fixed-Ny vertical-extension falsifier

B241 holds Ny=17 and uses the equal-step vertical schedule
Nz=(128,160,192,224) on the signed 8192 FFT grid. Exploratory step-16 and
Nz=224 pilots exposed schedule-dependent rebounds. The strict gate below was
then frozen before the canonical replay. This is pilot-informed reproduction,
not an independent prediction.

## Frozen gate

Numerical reliability requires:

~~~text
selected parity                         odd_y
selected singular gap                   > 5
opposite-parity minimum ratio           > 5
low overlap defect                      < 1e-3
common-high overlap defect              < 1e-2
nested-full overlap defect              < 1e-3
retained candidate defect               < 0.05
admitted-shell energy                   < 5e-4
candidate-norm relative change          < 5e-3
solve defect                            < 1e-10
finite-to-FFT action defect             < 1e-8
Nyquist-edge exterior energy            < 1e-20
~~~

Only a reliable branch may test the finite extension hypothesis. That
hypothesis additionally requires:

~~~text
every consecutive total-residual ratio  < 1
final horizontal ratio                  < 1
final vertical ratio                    < 0.8
final total ratio                       < 0.98
~~~

The strict consecutive gate is not relaxed to accommodate a rebound.

## Canonical outcome

The reliability gate passes, but the vertical-extension hypothesis fails:

| Nz | horizontal | vertical | total | total step ratio |
|---:|---:|---:|---:|---:|
| 128 | 1.20534010e-4 | 1.94932468e-5 | 1.22100100e-4 | -- |
| 160 | 1.18951388e-4 | 2.09458447e-5 | 1.20781462e-4 | 0.98920035 |
| 192 | 1.18296860e-4 | 1.56102099e-5 | 1.19322362e-4 | 0.98791951 |
| 224 | 1.19440527e-4 | 1.48670705e-5 | 1.20362243e-4 | 1.00871488 |

The final horizontal, vertical, and total ratios are 0.9909280118,
0.7626780020, and 0.9857669449. Vertical leakage falls, but horizontal
leakage returns enough to raise the total after Nz=192 and miss the frozen
2% endpoint reduction.

The canonical payload digest is
`875b4ed815762562079e2f050386b550bf02e2abf68ee0c2df59f43a47b35eb3`.
The report SHA-256 is
`0dc22971a511a930bc458448619ba4742eef3e94319083cb13d1e6e9a621227f`.
The run took 49.40 seconds wall time and 19,383,488 KiB peak RSS on the
current host. Resource observations are not mathematical premises.

## Reproduction

From the repository root:

~~~bash
.venv/bin/python -m ns_persistence.experiments.b241_vertical_extension_falsifier /tmp/b241-report.json
.venv/bin/pytest -q tests/test_b239_analytic_vertical_tail.py tests/test_b241_vertical_extension_falsifier.py
.venv/bin/ruff check src/ns_persistence/certification/b239_analytic_vertical_tail.py src/ns_persistence/experiments/b241_vertical_extension_falsifier.py tests/test_b239_analytic_vertical_tail.py tests/test_b241_vertical_extension_falsifier.py
.venv/bin/ruff format --check src/ns_persistence/certification/b239_analytic_vertical_tail.py src/ns_persistence/experiments/b241_vertical_extension_falsifier.py tests/test_b239_analytic_vertical_tail.py tests/test_b241_vertical_extension_falsifier.py
.venv/bin/mypy --strict src/ns_persistence/certification/b239_analytic_vertical_tail.py src/ns_persistence/experiments/b241_vertical_extension_falsifier.py tests/test_b239_analytic_vertical_tail.py tests/test_b241_vertical_extension_falsifier.py
~~~

The fresh report must exactly equal the persisted artifact. The B240 commit,
report, payload, and final-row identities are sealed in the payload.

## Exact outside-grid tail

The support-aware B239 formula recomputes the first omitted shifts as 3872
and 3873 at Nz=224. The exact rational bound has digest
`1c22b9a8db612d28d0f8cc6ffffcecdc2a00aad1604afbb10c7612df3b678148`
and is below 1e-148.

## Scope

B241 falsifies only this finite monotone equal-step extension. It does not
prove nonconvergence of every anisotropic schedule. The exact tail covers the
infinite analytic action outside the grid, not the retained-grid
sampled-to-analytic operator mismatch. No full analytic residual, cofinal
sequence, kernel, source obstruction, stationary root, trajectory estimate,
regularity theorem, or Clay solution is claimed.

# B244 primal-dual Schur preflight

B244 proves exact primal-dual and diffusion-weighted Schur remainder bounds,
then runs a binary64 sampled-model preflight at B241's sealed `(17,224)`
support:

~~~text
corrected finite margin              1.890250530004722e-8
sampled-model global proxy           1929.1183402357296
sampled global proxy / margin        1.0205622533172418e11
sampled-model weighted proxy         0.7412742052956819
sampled weighted proxy / margin      39,215,659.169466294
verdict                              PRIMAL_DUAL_SCHUR_PREFLIGHT_FAILED
~~~

The exact weighted theorem is

~~~text
||F-F_pd||
<= beta^-1 ||D_Q^-1/2 R_dagger|| ||D_Q^-1/2 R||.
~~~

The products above use retained and padded sampled residual rows. The profile,
actions, SVDs, and finite margin are binary64 and nondirected, so the proxies
are not bounds in either direction for the analytic theorem quantities. They
only reject the current sampled model as far from its own finite margin.

## Artifact identities

~~~text
source SHA-256  ffb11bbd8d5abed655be7d3323e8238252c57b08e6f82ee120e192933392cc07
payload SHA-256 2e5de1341b3b3ad55eb1cb43c958f470bed92de91ef54e936aaefc18df5663dd
report SHA-256  95f179e2e5cdd48e852c1d67dd38dc2504c283df12615dbed67c7e89d2f0f4e1
~~~

The canonical run took 33.48 seconds wall time and 19,407,460 KiB peak RSS.
Resource measurements are not mathematical premises.

## Reproduction

From the repository root:

~~~bash
.venv/bin/python -m ns_persistence.experiments.b244_primal_dual_schur_preflight /tmp/b244-report.json
.venv/bin/pytest -q tests/test_b244_primal_dual_schur_preflight.py
.venv/bin/ruff check src/ns_persistence/experiments/b244_primal_dual_schur_preflight.py tests/test_b244_primal_dual_schur_preflight.py
.venv/bin/ruff format --check src/ns_persistence/experiments/b244_primal_dual_schur_preflight.py tests/test_b244_primal_dual_schur_preflight.py
.venv/bin/mypy --strict src/ns_persistence/experiments/b244_primal_dual_schur_preflight.py tests/test_b244_primal_dual_schur_preflight.py
sha256sum /tmp/b244-report.json
~~~

The fresh report must exactly equal `b244-report.json` and have SHA-256
`95f179e2e5cdd48e852c1d67dd38dc2504c283df12615dbed67c7e89d2f0f4e1`.

## Scope

The sampled-model proxy exceeds its sampled finite margin; no analytic
sufficient gate is decided. B244 supplies no directed analytic residual
columns, certified singular margin, stationary root, trajectory estimate,
regularity result, or Clay solution.

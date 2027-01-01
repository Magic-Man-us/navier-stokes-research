# B243 directed candidate residual

B243 certifies the full infinite-profile residual for the unique sealed B241
`Ny=17, Nz=224` exact dyadic candidate:

~~~text
cyclic directed lower <= R    1.20362242704953528549e-4
cyclic directed upper >= R    1.20362242704953530268e-4
B242 retained defect upper <  4.2975972335394922084e-12
B239 outside-grid cap         1e-148
full analytic lower <= R      1.2036223840735629500950779166e-4
full analytic upper >= R      1.20362247002550763808e-4
~~~

The positive lower bound proves that this exact candidate is not in the
adjoint kernel. It does not exclude a different kernel vector.

## Artifact identities

~~~text
action SHA-256  acc81eaa75b01208f3269059258d348bb346ea6a80a16f395bb0d2d76762fe47
payload SHA-256 c07c3e947d295ab58589bb9ae9b54409208cb455ca93274082cd154915caa3d8
report SHA-256  f38aa462c76c6c95a8f1f56489ec50665ada2235cfc08f69c1c1032742d6f4f9
~~~

The canonical run took 33.67 seconds wall time and 274,852 KiB peak RSS on
the current host. Resource measurements are not mathematical premises.

## Reproduction

From the repository root:

~~~bash
.venv/bin/python -m ns_persistence.certification.b243_directed_candidate_residual /tmp/b243-certificate.json
.venv/bin/pytest -q tests/test_b243_directed_candidate_residual.py
.venv/bin/ruff check src/ns_persistence/certification/b243_directed_candidate_residual.py tests/test_b243_directed_candidate_residual.py
.venv/bin/ruff format --check src/ns_persistence/certification/b243_directed_candidate_residual.py tests/test_b243_directed_candidate_residual.py
.venv/bin/mypy --strict src/ns_persistence/certification/b243_directed_candidate_residual.py tests/test_b243_directed_candidate_residual.py
sha256sum /tmp/b243-certificate.json
~~~

The fresh report must exactly equal `b243-certificate.json` and have report
SHA-256 `f38aa462c76c6c95a8f1f56489ec50665ada2235cfc08f69c1c1032742d6f4f9`.

## Scope

The certificate establishes only a nonzero residual for one exact finite
candidate. It proves no uniform lower bound, kernel absence, cofinal sequence,
PDE continuation, regularity theorem, or Clay solution.

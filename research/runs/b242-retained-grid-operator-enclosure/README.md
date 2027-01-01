# B242 retained-grid operator enclosure

B242 proves a uniform operator bound on inputs supported in
`|n|<=17, |m|<=224`:

~~~text
directed coefficient term       4.297597213539492e-12
heat-truncation outward bound   3e-41
wrapped-alias outward bound     3e-148
beta-rounding outward bound     2e-20
total outward bound             4.297597233539493e-12
headline cap                    1e-8
~~~

The comparison is between the infinite analytic B234 operator and an exact
algebraic cyclic operator formed from the sealed binary64 profile
coefficients interpreted as exact dyadics. It is uniform over the finite
support and does not use the B241 candidate.

## Directed arithmetic

Exact transcendental enclosures come from B227. All sample, root-recurrence,
and 13-stage normalized FFT endpoints are signed integers at scale `1e30`.
Every multiply, butterfly, and division rounds outward. Binary64 profile
coefficients are inputs, not trusted approximations.

The three directed interval-array digests are:

~~~text
p=1 736618423358cb1b00f6a97fdfb282313f24f2b8e64c21a5a03c2842e502c75f
p=2 91036fa6dfebc9c5f6baf9908f5bf397089329a15c701d18b4170deff2636810
p=3 fec2b8a46816a2f4c33fdde925674b384536b1b4e324fab9b86718980bed8327
~~~

The exact heat, alias, and diffusion fractions are recomputed on artifact
load. Because the first two have more than 4,300 decimal digits, the JSON
stores small rational outward bounds plus unambiguous binary fraction
digests. This keeps the report replayable under Pydantic's strict JSON parser.

## Artifact identities

~~~text
payload SHA-256 2543e9d5a24860e74d0992bd6bc14a836678c59f19fba98d9910cabdecf6bef5
report SHA-256  ea5558cb0ce9e56ae7fde6ebf0460b02fefbc2ad218d9bfd6c74392a3bb04ee7
~~~

The canonical run took 8.30 seconds wall time and 92,544 KiB peak RSS on the
current host. Resource measurements are not mathematical premises.

## Reproduction

From the repository root:

~~~bash
.venv/bin/python -m ns_persistence.certification.b242_retained_grid_operator_enclosure /tmp/b242-certificate.json
.venv/bin/pytest -q tests/test_b242_retained_grid_operator_enclosure.py
.venv/bin/ruff check src/ns_persistence/certification/b242_retained_grid_operator_enclosure.py tests/test_b242_retained_grid_operator_enclosure.py
.venv/bin/ruff format --check src/ns_persistence/certification/b242_retained_grid_operator_enclosure.py tests/test_b242_retained_grid_operator_enclosure.py
.venv/bin/mypy --strict src/ns_persistence/certification/b242_retained_grid_operator_enclosure.py tests/test_b242_retained_grid_operator_enclosure.py
~~~

The fresh report must exactly equal `b242-certificate.json`.

## Scope

B242 is not a directed replay of B241's candidate action. Transport
multiplier rounding, complex accumulation, candidate coefficients, and norm
rounding remain open. B239's outside-grid tail is separate. No full analytic
candidate residual, kernel, limiting sequence, PDE continuation, regularity
theorem, or Clay solution is claimed.

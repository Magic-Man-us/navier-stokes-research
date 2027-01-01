# B245 block-Schur continuation

B245 proves an exact centered block-tridiagonal and block-LDU theorem for the
B233 finite high compression, then replays B244 and extends the sampled model
through `Ny=129` at fixed `Nz=224`.

~~~text
Ny    high dimension    corrected margin       weighted proxy    proxy/margin
17          15,706      1.8902505300e-8       7.4127420530e-1    3.921565917e7
33          30,074      4.9759564650e-8       4.9690624389e-2    9.986145325e5
65          58,810      7.5241604129e-8       8.9657021769e-3    1.191588388e5
129        116,282      7.5656317760e-8       3.6410886531e-3    4.812669663e4
~~~

The finite margin rises and plateaus rather than approaching zero. Horizontal
boundary error falls sharply, but the final sampled-model weighted proxy is
still 48,126 times the margin. These four rows remain noncertifying; they do
not reject horizontal behavior beyond Ny=129 or decide an infinite-dimensional
kernel.

## Artifact identities

~~~text
source SHA-256    cf244c85f9b105012c836b3c292aa1f311aa80c67479f75919c4c8e3ab89ea85
numerical SHA-256 5cb464402f0cdaf6b3fa0445a64a42e162e01b46249b0c868eae4785a0eb1126
payload SHA-256   df3e702634313743d4fd7835a7228a35d9cec5286f9cdb856f42fcb4dc5e73af
report SHA-256    4a8c4670dd4dd985b06e244792e176bcfd96ee6d0f494627287b188feb98059a
~~~

The stable-v2 report build took 80.86 seconds wall time and 16,852,548 KiB
peak RSS with no swap. Nine stable-v2 focused tests pass in 76.51 seconds with
16,884,212 KiB peak RSS and no swap. The full B233--B245 chain passes 115
tests in 438.71 seconds with 19,552,384 KiB peak RSS and zero process swaps.
Resource measurements are not proof premises.

## Reproduction

From the repository root:

~~~bash
.venv/bin/python -m ns_persistence.experiments.b245_block_schur_continuation /tmp/b245-report.json
.venv/bin/pytest -q tests/test_b245_block_schur_continuation.py
.venv/bin/ruff check src/ns_persistence/experiments/b245_block_schur_continuation.py tests/test_b245_block_schur_continuation.py
.venv/bin/ruff format --check src/ns_persistence/experiments/b245_block_schur_continuation.py tests/test_b245_block_schur_continuation.py
.venv/bin/mypy --strict src/ns_persistence/experiments/b245_block_schur_continuation.py tests/test_b245_block_schur_continuation.py
sha256sum /tmp/b245-report.json
~~~

The fresh report must exactly equal `b245-report.json` and have SHA-256
`4a8c4670dd4dd985b06e244792e176bcfd96ee6d0f494627287b188feb98059a`.

## Scope

All profile values, residual norms, Schur entries, and singular values in the
report are nondirected binary64 reconnaissance. The sampled-model proxies are
not analytic bounds. B245 supplies no infinite-cutoff theorem, analytic
sufficient gate, adjoint kernel, source theorem, stationary solution,
trajectory estimate, regularity proof, or Clay solution.

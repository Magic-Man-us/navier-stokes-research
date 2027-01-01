# B173 exact low/collar evidence

This directory is the self-contained replay packet for the exact v12 fixed-slice low/collar
Hessian cross bound.  The promoted conclusion is only `EXACT_V12_LOW_COLLAR_CROSS_ONLY`.

A preliminary floating absolute hierarchical block-envelope estimate was `1.6631833784`, greater
than `29/200`.  It was only an architecture-selection pilot, not a promoted obstruction.  The
promoted verifier instead uses an exact interval sparse cross matrix and a source-owned shifted
Schur/Cholesky certificate on the 14,240-dimensional low block.

The positive pivots belong to the computed rounded Schur witness.  After the recorded assembly and
Cholesky errors, the exact conclusion is only `K0 >= -delta I` with
`delta <= 5038957/2^60`.  This proves `||C0||_2 < 101/1000`; it does not prove exact positivity of
`K0` or of the augmented matrix `H0`.

Run from the repository root.

## Regenerate exact inputs

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python \
  -m ns_persistence.certification.stationary_low_collar prepare \
  . /tmp/b173-input-replay

diff -u research/runs/b173-exact-low-collar/b173-exact-input.json \
  /tmp/b173-input-replay/b173-exact-input.json
diff -u research/runs/b173-exact-low-collar/b173-fixed-collar-directions.txt \
  /tmp/b173-input-replay/b173-fixed-collar-directions.txt
```

## Release directed replay

```bash
g++ -std=c++20 -O3 -DNDEBUG -fopenmp -fno-fast-math -ffp-contract=off \
  -Wall -Wextra -Wconversion -Werror \
  research/runs/b173-exact-low-collar/b173-direct-low-collar.cpp \
  -o /tmp/b173-direct-low-collar-release

env OMP_PROC_BIND=spread OMP_PLACES=cores \
  /tmp/b173-direct-low-collar-release \
  research/runs/b172-exact-low-block/b172-fixed-center.txt \
  research/runs/b172-exact-low-block/b172-fixed-directions.txt \
  research/runs/b173-exact-low-collar/b173-fixed-collar-directions.txt \
  research/runs/b172-exact-low-block/b172-fixed-scalars.txt 32 \
  > /tmp/b173-directed-low-collar-release.json

diff -u research/runs/b173-exact-low-collar/b173-directed-low-collar.json \
  /tmp/b173-directed-low-collar-release.json
```

## Undefined-behavior sanitizer replay

```bash
g++ -std=c++20 -O2 -g -fopenmp -fno-fast-math -ffp-contract=off \
  -fsanitize=undefined -fno-sanitize-recover=all \
  -Wall -Wextra -Wconversion -Werror \
  research/runs/b173-exact-low-collar/b173-direct-low-collar.cpp \
  -o /tmp/b173-direct-low-collar-ubsan

env OMP_PROC_BIND=spread OMP_PLACES=cores \
  /tmp/b173-direct-low-collar-ubsan \
  research/runs/b172-exact-low-block/b172-fixed-center.txt \
  research/runs/b172-exact-low-block/b172-fixed-directions.txt \
  research/runs/b173-exact-low-collar/b173-fixed-collar-directions.txt \
  research/runs/b172-exact-low-block/b172-fixed-scalars.txt 32 \
  > /tmp/b173-directed-low-collar-ubsan.json

diff -u research/runs/b173-exact-low-collar/b173-directed-low-collar.json \
  /tmp/b173-directed-low-collar-ubsan.json
```

## Rebuild and test the certificate

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python \
  -m ns_persistence.certification.stationary_low_collar build \
  . \
  research/runs/b173-exact-low-collar/b173-exact-input.json \
  research/runs/b173-exact-low-collar/b173-fixed-collar-directions.txt \
  research/runs/b173-exact-low-collar/b173-direct-low-collar.cpp \
  research/runs/b173-exact-low-collar/b173-directed-low-collar.json \
  /tmp/b173-exact-low-collar-cross.json

diff -u research/runs/b173-exact-low-collar/b173-exact-low-collar-cross.json \
  /tmp/b173-exact-low-collar-cross.json

PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider \
  tests/test_b173_exact_low_collar.py

B173_FULL_REPLAY=1 PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider \
  tests/test_b173_exact_low_collar.py::test_b173_release_verifier_replays_frozen_scan_when_explicitly_requested
```

No executable, dense matrix, or Cholesky factor is tracked.  The verifier deterministically
regenerates the sparse cross and 14,240-dimensional Schur matrix, then overwrites the latter with
its Cholesky factor.  Timing and memory measurements are provenance observations, not mathematical
premises.

# B172 exact low-block evidence

This directory is the self-contained replay packet for the exact rho12 fixed-slice low-block
coercivity certificate.  The promoted conclusion is only
`EXACT_RHO12_FIXED_SLICE_LOW_BLOCK_ONLY`.

The verifier constructs the non-dyadic diagonal factor by directed interval division and rejects
the run unless every binary64 subtraction in the quarter-shifted matrix is exact.

Run from the repository root.

## Regenerate exact inputs

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python \
  -m ns_persistence.certification.stationary_low_block prepare \
  research/runs/b166-radial-newton/b166_rho16_parameters.json \
  research/runs/b170-canonical-center/b170-canonical-center-bridge.json \
  /tmp/b172-input-replay

diff -u research/runs/b172-exact-low-block/b172-exact-input.json \
  /tmp/b172-input-replay/b172-exact-input.json
diff -u research/runs/b172-exact-low-block/b172-fixed-center.txt \
  /tmp/b172-input-replay/b172-fixed-center.txt
diff -u research/runs/b172-exact-low-block/b172-fixed-directions.txt \
  /tmp/b172-input-replay/b172-fixed-directions.txt
diff -u research/runs/b172-exact-low-block/b172-fixed-scalars.txt \
  /tmp/b172-input-replay/b172-fixed-scalars.txt
```

## Release directed replay

```bash
g++ -std=c++20 -O3 -DNDEBUG -fopenmp -fno-fast-math -ffp-contract=off \
  -Wall -Wextra -Wconversion -Werror \
  research/runs/b172-exact-low-block/b172-direct-low-block.cpp \
  -o /tmp/b172-direct-low-block-release

env OMP_PROC_BIND=spread OMP_PLACES=cores \
  /tmp/b172-direct-low-block-release \
  research/runs/b172-exact-low-block/b172-fixed-center.txt \
  research/runs/b172-exact-low-block/b172-fixed-directions.txt \
  research/runs/b172-exact-low-block/b172-fixed-scalars.txt 32 \
  > /tmp/b172-directed-cholesky-release.json

diff -u research/runs/b172-exact-low-block/b172-directed-cholesky.json \
  /tmp/b172-directed-cholesky-release.json
```

## Undefined-behavior sanitizer replay

```bash
g++ -std=c++20 -O2 -g -fopenmp -fno-fast-math -ffp-contract=off \
  -fsanitize=undefined -fno-sanitize-recover=all \
  -Wall -Wextra -Wconversion -Werror \
  research/runs/b172-exact-low-block/b172-direct-low-block.cpp \
  -o /tmp/b172-direct-low-block-ubsan

env OMP_PROC_BIND=spread OMP_PLACES=cores \
  /tmp/b172-direct-low-block-ubsan \
  research/runs/b172-exact-low-block/b172-fixed-center.txt \
  research/runs/b172-exact-low-block/b172-fixed-directions.txt \
  research/runs/b172-exact-low-block/b172-fixed-scalars.txt 32 \
  > /tmp/b172-directed-cholesky-ubsan.json

diff -u research/runs/b172-exact-low-block/b172-directed-cholesky.json \
  /tmp/b172-directed-cholesky-ubsan.json
```

## Rebuild and test the certificate

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python \
  -m ns_persistence.certification.stationary_low_block build \
  . \
  research/runs/b166-radial-newton/b166_rho16_parameters.json \
  src/ns_persistence/certification/stationary_tail_multiplier.py \
  research/runs/b170-canonical-center/b170-canonical-center-bridge.json \
  research/runs/b172-exact-low-block/b172-direct-low-block.cpp \
  research/runs/b172-exact-low-block/b172-exact-input.json \
  research/runs/b172-exact-low-block/b172-fixed-center.txt \
  research/runs/b172-exact-low-block/b172-fixed-directions.txt \
  research/runs/b172-exact-low-block/b172-fixed-scalars.txt \
  research/runs/b172-exact-low-block/b172-directed-cholesky.json \
  /tmp/b172-exact-low-block-coercivity.json

diff -u research/runs/b172-exact-low-block/b172-exact-low-block-coercivity.json \
  /tmp/b172-exact-low-block-coercivity.json

PYTHONDONTWRITEBYTECODE=1 uv run pytest -q -p no:cacheprovider \
  tests/test_b172_exact_low_block.py

B172_FULL_REPLAY=1 PYTHONDONTWRITEBYTECODE=1 uv run pytest -q -p no:cacheprovider \
  tests/test_b172_exact_low_block.py::test_b172_release_verifier_replays_frozen_scan_when_explicitly_requested
```

No executable or dense matrix is tracked.  The verifier regenerates the matrix and overwrites it
with its Cholesky factor.  The timing ledger is not a mathematical premise.

# B171 exact restricted-residual evidence

This directory freezes the three direct finite-convolution passes behind the
[B171 proof](../../../proofs/b171-exact-restricted-residual.md). The six large
text tables are gzip containers; the scan JSON binds the uncompressed table
bytes. Gzip wrapper hashes are separately locked by the test.

The proof input center remains the canonical tracked artifact
`research/runs/b166-radial-newton/b166_rho32_parameters.json`, SHA-256
`78e8f1ff43bddcf5b585cc9643ada35096c3152c031948b9c6a31f63fdaf9f56`.
No network or external data is needed.

## Replay

From the repository root, compile the self-contained direct driver:

```bash
g++ -std=gnu++20 -O3 -DNDEBUG -fopenmp \
  -Wall -Wextra -Wconversion -Werror \
  research/runs/b171-exact-restricted-residual/b171-direct-restricted-residual.cpp \
  -lquadmath -o /tmp/b171-direct
```

The frozen source module generates the interval tables from the exact
binary64 dyadics. A complete fresh P128 replay is:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python \
  -m ns_persistence.certification.stationary_restricted_residual prepare \
  research/runs/b166-radial-newton/b166_rho32_parameters.json \
  /tmp/b171-p128-input.txt --precision 128

/tmp/b171-direct \
  /tmp/b171-p128-input.txt \
  /tmp/b171-p128-derivatives.txt \
  > /tmp/b171-p128-raw.json

PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python \
  -m ns_persistence.certification.stationary_restricted_residual finalize-scan \
  /tmp/b171-p128-raw.json \
  /tmp/b171-p128-input.txt \
  /tmp/b171-p128-derivatives.txt \
  /tmp/b171-p128-scan.json
```

The regenerated input and derivative bytes must have the hashes recorded in
`b171-p128-scan.json`. Every scan field except `wall_seconds` must match;
wall time is excluded from the mathematical digest.

To rebuild the full certificate from frozen compressed evidence:

```bash
for p in 96 112 128; do
  gzip -dc \
    research/runs/b171-exact-restricted-residual/b171-p${p}-input.txt.gz \
    > /tmp/b171-p${p}-input.txt
  gzip -dc \
    research/runs/b171-exact-restricted-residual/b171-p${p}-derivatives.txt.gz \
    > /tmp/b171-p${p}-derivatives.txt
done

PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python \
  -m ns_persistence.certification.stationary_restricted_residual build \
  research/runs/b166-radial-newton/b166_rho32_parameters.json \
  /tmp/b171-certificate.json \
  --tables \
    /tmp/b171-p96-input.txt \
    /tmp/b171-p112-input.txt \
    /tmp/b171-p128-input.txt \
  --scans \
    research/runs/b171-exact-restricted-residual/b171-p96-scan.json \
    research/runs/b171-exact-restricted-residual/b171-p112-scan.json \
    research/runs/b171-exact-restricted-residual/b171-p128-scan.json \
  --derivatives \
    /tmp/b171-p96-derivatives.txt \
    /tmp/b171-p112-derivatives.txt \
    /tmp/b171-p128-derivatives.txt
```

The mathematical digest must match the frozen certificate. Resource
measurements are observations and can vary.

## Frozen environment

`b171-environment.json` records the exact Python, NumPy, Pydantic, compiler,
OpenMP, libquadmath, kernel, and processor observations used for the promoted
run. The Python source module and the C++ driver are independently SHA-locked
by the focused test. The direct driver has no source dependency beyond the C++
standard library, OpenMP, and libquadmath.

## Truth boundary

This directory certifies an exact finite fixed-slice residual enclosure. It
does not certify a stationary root, Hessian coercivity, local maximality, a
sharp constant, a Navier--Stokes trajectory, regularity, or the Clay problem.

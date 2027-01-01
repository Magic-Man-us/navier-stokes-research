# B167 fixed-slice evidence

This directory preserves the small rho12 fixed-slice drivers and concise
floating reports used by the
[B167 preflight](../../b167-fixed-slice-radii-preflight.md).

Status: **numerical architecture GO; HARD STOP for proof**. The cross-power
value is a lower estimate, not an upper bound. The packet proves no stationary
point, no local maximum, no global maximizer, no sharp constant, and no
trajectory or regularity theorem. In particular, the floating Ward matrix
cannot eliminate the constrained multiplier until a forced `H2`-to-`H3`
bootstrap makes the translation tangents admissible `H2` directions.

## Evidence boundary

The dense `/tmp/b167_rho12_hessian.npy` matrix is 1,623,132,416 bytes and is
intentionally excluded from git. `b167-resource-manifest.json` records its
byte count and SHA-256. It is reproducible scratch evidence, not self-contained bytes,
and the portable schema/hash test does not require it to remain in
`/tmp`.

The concise JSON files are strict-schema inputs to
`tests/test_b167_fixed_slice_radii_preflight.py`. The test rejects unknown
fields, false proof flags, and any mutation that turns the measured cross
power into a proved upper bound.

## Replay setup

Run from the repository root. Stage the B166 scratch-module names expected by
the preserved drivers:

```bash
cp research/runs/b166-radial-newton/b164_radial_newton_preflight.py.txt \
  /tmp/b164_radial_newton_preflight.py
cp research/runs/b166-radial-newton/b164_continuum_tail_rescue.py.txt \
  /tmp/b164_continuum_tail_rescue.py
cp research/runs/b166-radial-newton/b166_nested_radial_newton.py.txt \
  /tmp/b166_nested_radial_newton.py
cp research/runs/b166-radial-newton/b166_rho16_parameters.json \
  /tmp/b166_rho16_parameters.json
```

Build the 1.6 GB dense matrix. The frozen run used grid 40 and 32 workers and
took `372.6363453846425` seconds:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src \
.venv/bin/python \
  research/runs/b167-fixed-slice/b167-rho12-dense-hessian.py.txt
```

Replay the target-0.1 Cholesky residual audit, direct selected entries, and
gauge-safe Lanczos diagnostic:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src \
.venv/bin/python \
  research/runs/b167-fixed-slice/b167-rho12-cholesky-residual-audit.py.txt

OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src \
.venv/bin/python \
  research/runs/b167-fixed-slice/b167-rho12-direct-entries.py.txt

OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src \
.venv/bin/python \
  research/runs/b167-fixed-slice/b167-rho12-gauge-safe-lanczos.py.txt
```

Replay the exact rho12-to-rho24 collar census, cross power, and sampled tail
Ritz row. The preserved run took `63.53349733678624` seconds:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src \
.venv/bin/python \
  research/runs/b167-fixed-slice/b167-rho12-cross-pilot.py.txt
```

Replay the canonical radii arithmetic and Ward gate:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python \
  research/runs/b167-fixed-slice/b167-radii-analysis.py.txt

OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src \
.venv/bin/python research/runs/b167-fixed-slice/b167-ward-gate.py.txt
```

Run the portable frozen-evidence gate:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -p no:cacheprovider \
  tests/test_b167_fixed_slice_radii_preflight.py -q
```

The Cholesky residual is BLAS-order sensitive at the last few ulps. That is
one more reason it is recorded only as a floating audit, not an interval
certificate.

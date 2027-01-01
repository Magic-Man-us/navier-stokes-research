# B166 radial-Newton evidence

This directory preserves the rho8, rho16, and rho32 floating radial-Newton
reconnaissance and the direct gradient/HVP validation used by the
[B166 preflight](../../b166-radial-newton-stationary-preflight.md).

Status: **stop nesting and begin a directed bordered-inverse calculation**.
The packet contains strong floating evidence for a full `H2` stationary shape,
but it certifies no stationary point, local maximum, sharp constant,
trajectory theorem, regularity theorem, or Clay-problem result.

## Frozen files

```text
b164_radial_newton_preflight.py.txt
  bf30386080d1d51831d2752400292443007d2fa3878b7b69f7d5781dde7aa47d
b164_radial_newton_preflight.json
  c206934575b2b11620630f8de311bcbd8af72b3e60c9857df944de5262d4c3af
b164_radial_corrected_parameters.json
  46fc4fb472bde8392a31e064559120e96124990d2ca03182ba54441262ddca79
b164_corrected_tail_check.py.txt
  31e4fbf91ef1078de4e4dd37e070d9fc4e9f348d576f7d660bc29e69485eab12
b164_corrected_tail_check.json
  c78fa19684dfadda200be426dbd4878d5bacc6048f8157c1b66b459e941cbae9
b164_continuum_tail_rescue.py.txt
  2a3d471abab1bc4bd909ecde9cd4f5f92472ae977fffbf03a4c4fbaa633f1237
b166_nested_radial_newton.py.txt
  a0b5548482c00d2f2c57242a03f7008c24160dc3de2454a32eb42a31a49583db
b166_rho16_parameters.json
  0ed4e1f238e5964a2819127f50a154e89c9285d2b0a0331697714ef3f12c6554
b166_rho16_report.json
  de3b7e895e493c09c2d456df8cab3c7ec05e3a9c0f8b86144d6f9d7d99090450
b166_rho32_parameters.json
  78e8f1ff43bddcf5b585cc9643ada35096c3152c031948b9c6a31f63fdaf9f56
b166_rho32_report.json
  a09a307773fa6dfab53e95dfe3bc518fd4c943460786a5566d20bb50296612d2
b166_rho32_benchmark.py.txt
  d84211150a98aaf1373b6c860f12144faef647863213815fbd42f672609d5240
b166_gauge_audit.py.txt
  6d35f81360256885439aa032d2306dcf13a01308da82f0e15fa0c1a84d4c9376
b166_gauge_audit.jsonl
  80fe82cbb008e89047cba597effc777b3f378ef5ea51afa4aa3da76eaa006f61
b166_gradient_hvp_validation.py.txt
  d1758203a2ae5c5b8b010e480a55094f488bff59b9ca7866c3733a465f2a7fba
b166_gradient_hvp_validation.json
  ca04f3ce28500f1672c245fbc6c47117c517fa2956e3a716427b0430a86a87ac
environment.json
  8fcd4ad91c41832fb05bdd5f1e4d964f1300cb233fa46f195c03aea222c28b7c
```

`b166-summary.json` is the compact, strict-schema gate over these immutable
artifacts. It records the norm decompositions, radii-polynomial arithmetic,
gauge rows, canonical one-thread provenance, and proof boundary.

`source-snapshot/ns_persistence` contains all 41 Python source files from the
package used by the canonical runs. `environment.json` locks their exact name
set and per-file SHA-256 values together with Python, NumPy, Pydantic, BLAS,
platform, and thread settings. No cache files are included.

The test parses that compact summary with `extra="forbid"`. Its raw-result
models are deliberately partial `extra="ignore"` views of only the gate
fields; the SHA-256 locks cover every byte of those larger timer and iteration
records, including fields outside the partial views.

## Canonical provenance

Both canonical reports embed the promoted driver digest `a0b55484...`. The
rho16 source digest is the frozen rho8 vector `46fc4fb4...`; rho32 in turn
uses the canonical rho16 vector `0ed4e1f2...`. This closes the former rho16
driver-provenance gap.

The result JSON files include wall-clock and RSS fields, so a replay checks
the mathematical rows rather than reproducing result bytes. Floating
reductions can alter last bits even with one-thread settings. Result JSON byte
identity is therefore not a gate; the fresh derivative test checks digests,
censuses, second-order convergence, symmetry, and covariance against robust
thresholds.

## Replay setup

Run commands from the repository root. The preserved drivers use their
original scratch-module names, so first stage the exact promoted dependencies
and canonical parameters:

```bash
cp research/runs/b166-radial-newton/b164_radial_newton_preflight.py.txt \
  /tmp/b164_radial_newton_preflight.py
cp research/runs/b166-radial-newton/b164_continuum_tail_rescue.py.txt \
  /tmp/b164_continuum_tail_rescue.py
cp research/runs/b166-radial-newton/b164_corrected_tail_check.py.txt \
  /tmp/b164_corrected_tail_check.py
cp research/runs/b166-radial-newton/b166_nested_radial_newton.py.txt \
  /tmp/b166_nested_radial_newton.py
cp research/runs/b166-radial-newton/b166_gauge_audit.py.txt \
  /tmp/b166_gauge_audit.py
cp research/runs/b166-radial-newton/b164_radial_corrected_parameters.json \
  /tmp/b164_radial_corrected_parameters.json
cp research/runs/b166-radial-newton/b166_rho16_parameters.json \
  /tmp/b166_rho16_parameters.json
cp research/runs/b166-radial-newton/b166_rho32_parameters.json \
  /tmp/b166_rho32_parameters.json
```

Replay the rho8 tail row:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 \
PYTHONPATH=research/runs/b166-radial-newton/source-snapshot \
.venv/bin/python /tmp/b164_corrected_tail_check.py
```

Replay rho16 from the frozen rho8 center:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 \
PYTHONPATH=research/runs/b166-radial-newton/source-snapshot \
.venv/bin/python /tmp/b166_nested_radial_newton.py \
  --radius 16 --source-radius 8 \
  --source research/runs/b166-radial-newton/b164_radial_corrected_parameters.json \
  --low-grid 52 --complete-grid 100 --tail-grid 256
```

The frozen canonical rho16 run took `364.80` seconds and reached about
`2.82 GiB` RSS in the recorded environment.

Replay rho32 from the frozen rho16 center:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 \
PYTHONPATH=research/runs/b166-radial-newton/source-snapshot \
.venv/bin/python /tmp/b166_nested_radial_newton.py \
  --radius 32 --source-radius 16 \
  --source research/runs/b166-radial-newton/b166_rho16_parameters.json \
  --low-grid 100 --complete-grid 196 --tail-grid 256
```

The rho32 replay took `184.61` seconds and reached about `8.74 GiB` RSS in the
frozen environment.

## Independent derivative and gauge checks

The derivative-validation driver imports the promoted `.py.txt` bytes
directly and writes only its requested output:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 \
PYTHONPATH=research/runs/b166-radial-newton/source-snapshot \
.venv/bin/python \
  research/runs/b166-radial-newton/b166_gradient_hvp_validation.py.txt \
  --output /tmp/b166_gradient_hvp_validation_replay.json
```

After the scratch-module staging above, replay the gauge audit:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 \
PYTHONPATH=research/runs/b166-radial-newton/source-snapshot \
.venv/bin/python /tmp/b166_gauge_audit.py
```

Run the frozen evidence gate with:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -p no:cacheprovider \
  tests/test_b166_radial_newton_stationary_preflight.py -q
```

# B164 stationary-branch preflight evidence

Status: **STOP** for a B4 finite block followed immediately by a coarse B5
Neumann tail. This directory preserves floating numerical reconnaissance; it
does not contain a stationary-shape, inverse, tail, trajectory, regularity, or
Clay-problem certificate.

## Frozen files

```text
b163-b3-parameters.json
  a11059c74a5c8e9fd5bb2258dba6167a8462ecae35146c436d5a845af79dc796
b164-b4-parameters.json
  57e08396ed052402ad2fd2141e90dfe249217136eaa51bd74080ac533a0f0f7b
b164-b4-preflight.json
  080519ba449f5d357e02dceb11f5837692afdd98f6adc055223beb5188022f1c
b164-b8-dual-metrics.json
  a25fb03e56ad5489871dcc9ff57c4b8f494ebb966e4a2d533e98360ffa79f9b3
b164-hessian-pilot.json
  d08f01db303137fab009b885c162b226223be05b99ee02a19262993c9453f299
b164-summary.json
  f2285d7cf1a6c36d1905820a7b0580c19d1cd3443bb0208678ec3a9ca56ef443
```

The exact scratch drivers are retained because they import the repository's
analytic gradient and spectral operators directly:

```text
b164-b4-preflight.py.txt
  d60aa3c9a0631ad52e382ab15872e123fbe5d968e51add34861955500f7c4279
b164-b8-dual-metrics.py.txt
  c00436b3ae50c95e85495a352c37db627cc10ce7f93180ab82c72d0f26ee81fa
b164-hessian-pilot.py.txt
  288e8bbf5d30b2d2aba13cf7f19ab6e7bda64ce9e78e5c7ae828626a6bc21f87
```

The B4 optimizer's predecessor B3 vector is frozen here as well. It has `684`
real coordinates, squared Euclidean norm `1.0000000000000002`, and the digest
shown above. The B4 vector has `1,456` coordinates and squared norm `1.0`.

## Replay

From the repository root, replay the B3-to-B4 ascent and complete B8 check with
the frozen predecessor:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src \
.venv/bin/python \
  research/runs/b164-stationary-branch/b164-b4-preflight.py.txt \
  --b3-parameters \
  research/runs/b164-stationary-branch/b163-b3-parameters.json \
  --b4-parameters-output /tmp/b164_b4_parameters.json \
  --output /tmp/b164_b4_preflight.json --iterations 40
```

Wall-time fields vary across machines, so this command is a mathematical-row
replay rather than a byte-identical JSON replay. To replay only the decisive
dual and Hessian rows from the frozen B4 vector, first put it at the scratch
path used by the exact drivers:

```bash
cp research/runs/b164-stationary-branch/b164-b4-parameters.json \
  /tmp/b164_b4_parameters.json
```

Then run the B8 dual replay and H2 quotient-Hessian pilot:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src \
.venv/bin/python \
  research/runs/b164-stationary-branch/b164-b8-dual-metrics.py.txt

OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src \
.venv/bin/python \
  research/runs/b164-stationary-branch/b164-hessian-pilot.py.txt
```

The exact drivers write their regenerated JSON to `/tmp`. Their source
digests, input digests, grid sizes, metric conventions, and proof boundaries
are embedded in the frozen result JSON. The focused regression test parses
the gate-bearing fields with strict Pydantic v2 models and intentionally
ignores the additional timer and provenance fields. Full-file SHA-256 locks
prevent those ignored bytes from drifting. The test checks the declared
identities and STOP gate without rerunning the expensive gradients.

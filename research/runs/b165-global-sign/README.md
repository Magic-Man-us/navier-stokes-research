# B165 global-sign preflight evidence

Status: **one-sided numerical reconnaissance only**. The periodic finite-cap
candidate is larger than every retained Euclidean candidate, but the
Euclidean rows are lower-bound candidates, not an upper bound for
`C_R3/8`. Therefore this packet proves neither strict excess nor its
negation.

## Frozen files

```text
b165-global-sign-preflight.py.txt
  0f005e3a5ce17633bba39d3e30b2ecfe0e7a6432f260d94b809ade9baddec188
b163-b3-parameters.json
  a11059c74a5c8e9fd5bb2258dba6167a8462ecae35146c436d5a845af79dc796
b165-cap-n20.json
  9ea67e1eaf14c6aa76b06138d375b9b936fa680422b46144cda1d50e34ffeafd
b165-cap-n26.json
  0c53460687cb8716891e8263435ebe8fd1707dfe09379873de8fef061495a584
b165-euclid-8pi-n48.json
  31429faeeb3c9f43cf37ae61e71537a4e87a6e4c737401b49b2b275ceeb628f9
b165-euclid-8pi-n64.json
  b70c88e35aa7485e16067d2f58771437f2e56ef3c11631e435780a44b619eacb
b165-euclid-8pi-n80.json
  799f8e7204863fe287106fe8be85b448e66e5f059e5db384b1d2c75ce03dadfd
b165-euclid-8pi-n96.json
  0057ba20216a7a02b17c315d68d064ffd0665e00dd6cbd605fdd0b14e8922525
b165-euclid-10pi-n80.json
  be3fd058e4aa4128bec1255b92c744fcf95ac05ae63886fcc5f9628f557fea0b
b165-summary.json
  56fc37a44dd991f5662791e4c56a0dd4a79a99a99b70f3f4c8f1248cfd300fff
```

The result JSON includes wall-clock fields. Replays check the mathematical
rows and need not reproduce the frozen bytes. The focused regression parses
the gate-bearing fields with strict Pydantic v2 models and locks every frozen
file by SHA-256.

## Method boundary

The driver imports the repository spectral operators and analytic quotient
gradient. Every nonlinear operation uses the componentwise mask
`abs(k_i)<N/3`. The runs are static variational searches, so no time step or
ETDRK method applies. All promoted commands use deterministic seed `165` and
one-thread BLAS settings.

The `8pi` Euclidean rows use a vector-potential seed obtained by placing the
B3 carrier on the same physical wave numbers in a side-`8pi` box, multiplying
its potential by `exp(-(r/6)^8)`, and optimizing inside a smooth radial
potential cutoff. This is a floating spectral approximation to a compact
Euclidean field. It is not an interval-enclosed compact field or a rigorous
lower bound.

## Replay

Run these commands from the repository root. The cap commands use the same
target `d` and stop when the line search plateaus:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src \
.venv/bin/python \
  research/runs/b165-global-sign/b165-global-sign-preflight.py.txt \
  --grid 20 --side-multiple 1 --seed-radius 100 \
  --target-d 1.3945860458743784 --iterations 60 \
  --b3-parameters research/runs/b165-global-sign/b163-b3-parameters.json \
  --output /tmp/b165_cap_n20_replay.json

OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src \
.venv/bin/python \
  research/runs/b165-global-sign/b165-global-sign-preflight.py.txt \
  --grid 26 --side-multiple 1 --seed-radius 100 \
  --target-d 1.3945860458743784 --iterations 60 \
  --b3-parameters research/runs/b165-global-sign/b163-b3-parameters.json \
  --output /tmp/b165_cap_n26_replay.json
```

Replay the side-`8pi` sequence with the recorded iteration budgets:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src \
.venv/bin/python \
  research/runs/b165-global-sign/b165-global-sign-preflight.py.txt \
  --grid 48 --side-multiple 4 --seed-radius 6 --iterations 100 --compact \
  --cutoff-inner-fraction 0.25 --cutoff-outer-fraction 0.42 \
  --b3-parameters research/runs/b165-global-sign/b163-b3-parameters.json \
  --output /tmp/b165_euclid_8pi_n48_replay.json

OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src \
.venv/bin/python \
  research/runs/b165-global-sign/b165-global-sign-preflight.py.txt \
  --grid 64 --side-multiple 4 --seed-radius 6 --iterations 100 --compact \
  --cutoff-inner-fraction 0.25 --cutoff-outer-fraction 0.42 \
  --b3-parameters research/runs/b165-global-sign/b163-b3-parameters.json \
  --output /tmp/b165_euclid_8pi_n64_replay.json

OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src \
.venv/bin/python \
  research/runs/b165-global-sign/b165-global-sign-preflight.py.txt \
  --grid 80 --side-multiple 4 --seed-radius 6 --iterations 80 --compact \
  --cutoff-inner-fraction 0.25 --cutoff-outer-fraction 0.42 \
  --b3-parameters research/runs/b165-global-sign/b163-b3-parameters.json \
  --output /tmp/b165_euclid_8pi_n80_replay.json

OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src \
.venv/bin/python \
  research/runs/b165-global-sign/b165-global-sign-preflight.py.txt \
  --grid 96 --side-multiple 4 --seed-radius 6 --iterations 70 --compact \
  --cutoff-inner-fraction 0.25 --cutoff-outer-fraction 0.42 \
  --b3-parameters research/runs/b165-global-sign/b163-b3-parameters.json \
  --output /tmp/b165_euclid_8pi_n96_replay.json
```

The matched-spacing box check uses side `10pi`, `N=80`, so both it and the
side-`8pi`, `N=64` row have spacing `pi/8`:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src \
.venv/bin/python \
  research/runs/b165-global-sign/b165-global-sign-preflight.py.txt \
  --grid 80 --side-multiple 5 --seed-radius 6 --iterations 70 --compact \
  --cutoff-inner-fraction 0.25 --cutoff-outer-fraction 0.42 \
  --b3-parameters research/runs/b165-global-sign/b163-b3-parameters.json \
  --output /tmp/b165_euclid_10pi_n80_replay.json
```

The compact summary is machine-checkable with:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -p no:cacheprovider \
  tests/test_b165_global_sign_preflight.py -q
```

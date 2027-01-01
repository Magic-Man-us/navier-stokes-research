# B185 evidence packet

This directory stores numerical reconnaissance for the genuinely 3D B184
kinetic-fuel contact search.

Files:

- `b185-pilot.json`: all 64 candidate records, four spatial/timestep
  refinements, configuration, and strict truth boundary.

Run command:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m \
  ns_persistence.experiments.genuine_3d_accumulated_action_search \
  --candidates 64 \
  --grid-size 20 \
  --refinement-grid-size 26 \
  --steps 40 \
  --step-size 0.0005 \
  --workers 16 \
  --refinement-candidates 4 \
  --output \
  research/runs/b185-genuine-3d-kinetic-fuel-contact-search/b185-pilot.json
```

Frozen SHA-256 values:

```text
source  42679908ada3ad65870a6b3576e26d37d8eb4d4de189fef0c475c912ba108b66
test    4525ab52a91752a56dce58879479b46222b6bc68f0e487575c6692258aaa7b11
pilot   bcb700f39735a9f4a38cb34ab24c688b88f25c6c32519f47cfb50ee37226d155
```

A one-worker replay reproduced the candidate, refinement, ranking, and truth
payloads exactly; only the declared `workers` configuration field differed.
The focused and adjacent gate passed 44 tests, Ruff, and strict mypy.

The packet is observational only. Zero sampled global and
nonnegative-`sigma` contacts do not constitute a trajectory enclosure or a
proof that an earlier contact cannot exist between samples or outside this
finite family. The frozen horizon is only `tau=nu*T=2e-4`, and each random
shape is paired with only one reference-enstrophy ratio rather than an
independently optimized ratio.

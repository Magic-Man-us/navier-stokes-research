# B175 exact stationary-shape root replay

This directory freezes the B175 certificate for one full stationary root of
the shape functional and fixed-slice local coercivity.

From the repository root, replay the certificate with

```bash
PYTHONDONTWRITEBYTECODE=1 uv run python \
  -m ns_persistence.certification.stationary_shape_root build \
  . /tmp/b175-exact-stationary-shape-root.json
cmp /tmp/b175-exact-stationary-shape-root.json \
  research/runs/b175-exact-stationary-shape-root/b175-exact-stationary-shape-root.json

PYTHONDONTWRITEBYTECODE=1 uv run python \
  -m ns_persistence.certification.stationary_shape_root summary \
  . \
  proofs/b175-exact-stationary-shape-root.md \
  research/runs/b175-exact-stationary-shape-root/README.md \
  research/runs/b175-exact-stationary-shape-root/b175-exact-stationary-shape-root.json \
  /tmp/b175-summary.json
cmp /tmp/b175-summary.json \
  research/runs/b175-exact-stationary-shape-root/b175-summary.json

PYTHONDONTWRITEBYTECODE=1 uv run pytest -q -p no:cacheprovider \
  tests/test_b175_exact_stationary_shape_root.py
```

The builder validates every B168--B174 dependency from its frozen bytes. A
missing, changed, or unapproved B172/B173 artifact stops the replay.

The certificate proves no quotient or global maximality, sharp constant,
Navier--Stokes trajectory theorem, NSE regularity result, or Clay claim.

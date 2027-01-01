# B227 exact interval evidence

This directory freezes the rational-interval certificate for the two B226
point-layer resonance signs and records the profilewise finite-width theorem.

## Build

From the research repository root:

```bash
uv run python -m ns_persistence.certification.b227_point_layer_resonance \
  research/runs/b227-point-layer-resonance/b227-certificate.json
```

## Verify

```bash
uv run pytest -q tests/test_b227_point_layer_resonance.py
uv run ruff check \
  src/ns_persistence/certification/b227_point_layer_resonance.py \
  tests/test_b227_point_layer_resonance.py
uv run ruff format --check \
  src/ns_persistence/certification/b227_point_layer_resonance.py \
  tests/test_b227_point_layer_resonance.py
uv run mypy --strict \
  src/ns_persistence/certification/b227_point_layer_resonance.py \
  tests/test_b227_point_layer_resonance.py
```

## Scope

The certificate proves positive point-layer `r4` at both exact stress-zero
phases for `B=1`; positive `B^-6` scaling preserves the signs.  The accompanying
proof gives qualitative persistence for every fixed sufficiently narrow B218
layer.  It supplies no profile-uniform numerical width, lower-regularity
obstruction, simultaneous closure theorem, stationary root, continuation, or
global result.

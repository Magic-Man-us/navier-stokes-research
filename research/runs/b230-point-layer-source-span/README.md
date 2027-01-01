# B230 point-layer source-span run

Run from the research root on 2026-09-01:

```text
UV_CACHE_DIR=/tmp/b230-uv-cache uv run pytest -q \
  tests/test_b227_point_layer_resonance.py \
  tests/test_b228_multichannel_trace.py \
  tests/test_b230_point_layer_source_span.py
..............................                                           [100%]
30 passed in 0.24s

UV_CACHE_DIR=/tmp/b230-uv-cache uv run ruff check \
  src/ns_persistence/certification/b230_point_layer_source_span.py \
  tests/test_b230_point_layer_source_span.py
All checks passed!

UV_CACHE_DIR=/tmp/b230-uv-cache uv run ruff format --check \
  src/ns_persistence/certification/b230_point_layer_source_span.py \
  tests/test_b230_point_layer_source_span.py
2 files already formatted

UV_CACHE_DIR=/tmp/b230-uv-cache uv run mypy --strict \
  src/ns_persistence/certification/b230_point_layer_source_span.py \
  tests/test_b230_point_layer_source_span.py
Success: no issues found in 2 source files

UV_CACHE_DIR=/tmp/b230-uv-cache uv run python -m \
  ns_persistence.certification.b230_point_layer_source_span \
  /tmp/b230-replay.json

cmp -s /tmp/b230-replay.json \
  research/runs/b230-point-layer-source-span/b230-certificate.json
```

The certificate replays the B227 root and fourth-jet enclosures, verifies
`S^2-Q^2<0` over each whole root bracket, constructs the exact adjacent-flow
matrix and covariant source rows, and certifies both source-span determinants
away from zero.  All load-bearing endpoints are `fractions.Fraction`; binary
floating point is used only to render the decimal summaries in the proof.

The focused general scanner over `src/ns_persistence/certification` found no
B230 review site or parse error.  The focused Pydantic scanner found no B230
finding or parse error; its eight review sites are pre-existing required-
nullable fields in `fixed_shape_launch_gap_optimizer.py`.

Artifact hashes at the verified run:

```text
01764fb25a5a926fca77f42d79fcfc2717be30acce78f201e935b99b8b31dc35  proofs/drafts/b230-point-layer-source-span.md
b8e392ad680240dab51c43a6590420d04cf8f04f021c212535e1ba467189a536  research/b230-point-layer-source-span.md
0a465773be5946581fb5b524a897366e8c7d3637565853952bdf84923470ac09  research/b230-python-findings.md
6ec19d8433e343241d1daf2c3a11dd30a770f452764fc83714c16e965d87f065  research/b230-python-design.md
0e33d5335d9e2b9d1a2f25d9902cff5690997441f9a33ee0c00c854357f9e2a4  src/ns_persistence/certification/b230_point_layer_source_span.py
fa583ea291ad0e5b2086c8788247dee5477b3ee289c499321e35482f09161436  tests/test_b230_point_layer_source_span.py
51ab854d5e313bf103c7aac86e49063a2e6663e11270d738ed9b6bb6f114ea4e  research/runs/b230-point-layer-source-span/b230-certificate.json
```

The mathematical payload digest is
`08a9b184e61e9fba61b58413e3318010a1987a12772a864bfdc79a643d488158`.

# B228 beta-complete multichannel trace run

Run from the research root on 2026-09-01:

```text
UV_CACHE_DIR=/tmp/b228-uv-cache uv run pytest -q tests/test_b228_multichannel_trace.py
.................                                                        [100%]
17 passed in 0.12s

UV_CACHE_DIR=/tmp/b228-uv-cache uv run ruff check \
  src/ns_persistence/certification/b228_multichannel_trace.py \
  tests/test_b228_multichannel_trace.py
All checks passed!

UV_CACHE_DIR=/tmp/b228-uv-cache uv run ruff format --check \
  src/ns_persistence/certification/b228_multichannel_trace.py \
  tests/test_b228_multichannel_trace.py
2 files already formatted

UV_CACHE_DIR=/tmp/b228-uv-cache uv run mypy \
  src/ns_persistence/certification/b228_multichannel_trace.py \
  tests/test_b228_multichannel_trace.py
Success: no issues found in 2 source files
```

The tests recompute with exact rational arithmetic:

- the convolution weights in the `eta=3,5,6` subsystem;
- the `H4'`, `H5'`, and `H5''` simple-zero reductions;
- equality of the reduced affine trace and the direct `eta=5` trace;
- exact Fourier cancellation by the direct beta-elliptic `H5` coefficient;
- the positive fixed-profile Gram-ray lower bound;
- the normalized `y`-coordinate resonance sign and coefficient;
- the extra planar-amplitude factor from returning the cutoff defect to the
  original `eta=5` equation;
- the B218 normalized-log and cutoff ledger exponents.

Artifact hashes at the verified run:

```text
0e91ab12a7d1323d80a79fe14eca991b07ba4d08eeabf58b64d96b60e52ec235  proofs/drafts/b228-beta-complete-multichannel-trace.md
6ac0075ab5debb04dbb0347975dc4780fecc7e8add28aecb935b383bba05921c  research/b228-beta-complete-multichannel-trace.md
82ad4049dd7ae2579c7cee377fc1398721f6cc2bc14e26cef84940b94b06b197  src/ns_persistence/certification/b228_multichannel_trace.py
24af912afd143ff53aa782e9c30ba1c232e6ea5a3f9152bfb9216ffe0c678e8b  tests/test_b228_multichannel_trace.py
```

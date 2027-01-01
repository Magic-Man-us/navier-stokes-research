# B248 true-action Gram boundary artifact

`b248-report.json` is the canonical strict artifact for the exact B248
cyclic-to-`Z` Gram theorem and its explicitly nondirected finite-DFT
reconnaissance records.

Rebuild it from the repository root with

```bash
.venv/bin/python -m ns_persistence.certification.b248_true_action_gram_boundary \
  research/runs/b248-true-action-gram-boundary/b248-report.json
```

Validate it with

```bash
.venv/bin/pytest -q tests/test_b248_true_action_gram_boundary.py
.venv/bin/ruff check \
  src/ns_persistence/certification/b248_true_action_gram_boundary.py \
  tests/test_b248_true_action_gram_boundary.py
.venv/bin/ruff format --check \
  src/ns_persistence/certification/b248_true_action_gram_boundary.py \
  tests/test_b248_true_action_gram_boundary.py
.venv/bin/mypy --strict \
  src/ns_persistence/certification/b248_true_action_gram_boundary.py \
  tests/test_b248_true_action_gram_boundary.py
```

Canonical identities:

```text
proof SHA-256
017b0ff8e1acc619429b06a7fd5222dfe84321a62aff632a7c625bf80bd40c9d

source SHA-256
424740e9fc534a7ea133bccc45cd16f272829e017ccd268f9fe63bbbf3d7e083

payload SHA-256
3ae21a25e3c8701c4c990bed6ce1fc78a63c5afa9554504202018b6504a48ffa

report SHA-256
2ed9940cfaef5772d0d8f7142a1aa2896c10ee950ba3ef0d53aef010695ebb33
```

The exact artifact proves the cyclic-to-`Z` action decomposition, the
indefinite retained Gram correction, the positive-semidefinite exterior Gram,
and the `M_plus` direction for an expanded-window lower certificate. Its
rational convolution sentinel has correction matrix `[[0,-1],[-1,0]]`.

The headline numerical record is a rank-153 trial hard-truncated to
`|m|<=512`. Its finite-DFT `Z`-convolution sampled lower minimum is
`1.35639077534495768e-10`. The full-grid unaliasing comparison is retained as
a preceding diagnostic.

Both calculations are binary64, nondirected, unsealed reconnaissance. The
scratch basis and action are not persisted here. The stored finite DFT
coefficients are not the intended infinite analytic B234 profile. This
artifact does not prove a positive exact current-profile matrix, decide the
adjoint kernel, construct a nonlinear solution, prove Navier--Stokes
regularity, or solve the Clay problem.

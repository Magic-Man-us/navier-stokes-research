# B114 anisotropic vertical portal: repaired-byte hostile rereview

Date: 2026-08-29

## Verdict

**GO.** The only defect in the prior hostile review is repaired. The permanent
proof is now the first member of `SOURCE_LOCKS`, the strict certificate and
its constructed payload both require exactly 13 sources, and a focused
regression assertion pins the proof path and digest. The ordinary certificate
build hashes every locked file, so proof drift or deletion now fails closed.

No B114 packet byte was edited during this rereview. The reviewed hashes are:

```text
d8d4671d6bedb1412ee49966475373f7712feaa2f849c0d8d87ec249e23c76cf
proofs/b114-anisotropic-vertical-portal.md

2ec7b846f044156bd360847fbdabf97332e0fe6f994b8a2e42ba662a4ababfc6
tests/test_b114_anisotropic_vertical_portal.py
```

## Repair verification

The repaired executable has all four required pieces:

1. `SOURCE_LOCKS[0]` is
   `proofs/b114-anisotropic-vertical-portal.md` with the exact proof digest
   `d8d4671d...c76cf` (`tests/test_b114_anisotropic_vertical_portal.py:39-43`).
2. `AnisotropicPortalCertificate.source_lock_count` is `Literal[13]`
   (line 123).
3. The provisional certificate payload records `source_lock_count=13`
   (line 367).
4. `test_permanent_proof_is_source_locked` independently pins the first tuple
   (lines 449-453).

This is a material fail-closed repair rather than a decorative assertion:
`build_certificate()` calls `_verify_source_locks()`, which reads and hashes
all 13 paths, and the model validator reconstructs the source-lock digest.

Fresh reconstruction produced:

```text
source-lock count     13
source-lock digest    d2f5d19d938f4bed95a947ff0726dbdc1baa5dca129ae5bae6d82dc61aea8ea2
launch digest         090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4
rate-group digest     fac1916d497e2f06fff4f96e337eed13f7652cfb14f1a439551ff4bda184a0ed
cap digest            827133d76f1ee5d7fcc4b0142b9a755eb6b2824b3f4d2a76f0a2cb53465e7f11
mathematical digest   1fb6431a3fde38253c33423936940198e6b8f84180c805f76d15e7a8cf27cd0d
```

The source-lock and mathematical digests changed because the mathematical
ledger transitively owns the source-lock digest. The cap digest and every
numerical value remain unchanged, as required.

## Retained mathematical audit

The prior independent derivation remains valid on the repaired bytes:

- A grade-zero center row preserves vertical grade under convolution,
  differentiation, and the modewise Leray projection. It therefore cannot
  take an input in `P_M` across `Q_M`. The nonzero-grade center is supported
  only on grades `{-2,-1,1,2}`, so the exact boundary width is two.
- Reconstruction gives 44 launch rows, 630 active D1 rate groups, four
  nonzero-grade launch rows, and 160 nonzero-grade D1 rows/modes, partitioned
  as 40 rows at each of grades `-2,-1,1,2`.
- Discrete Young `l1*l2 -> l2` and the `L2` contraction of modewise Leray give
  the exact anisotropic coefficient
  `c_M=K_h A_h+M A_3+G_x` using only nonzero-grade center rows. Transport and
  stretching are both owned; no factor two is missing.
- Each D1 convolution factor obeys the outward whole-slab bound
  `Phi_(r,mu)(t)<=min(T,1/r,1/mu)`. Summation occurs before cancellation.
- B105's positive-strain cap converts to negative strain with factor two for
  a trace-free symmetric three-dimensional strain matrix:
  `-lambda_min<=2 lambda_max`.

The exact gate is unchanged:

```text
c_M                 approximately 70119347.3667643795314
delta_M             approximately 49103566590.9712575584
c_M/delta_M         approximately 0.00142798888624227396538
delta_M-700*c_M     approximately 20023434.2361918864604 > 0
```

Thus `700*c_M<delta_M`, equivalently the certified transfer coefficient is
strictly below `1/700`, by exact rational arithmetic rather than a floating
comparison.

## Verification

All bounded rereview commands exited zero on the hashes above:

```text
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q \
  tests/test_b114_anisotropic_vertical_portal.py
# 12 passed in 0.88s

.venv/bin/ruff check tests/test_b114_anisotropic_vertical_portal.py
# All checks passed

.venv/bin/ruff format --check tests/test_b114_anisotropic_vertical_portal.py
# 1 file already formatted

PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m py_compile \
  tests/test_b114_anisotropic_vertical_portal.py

PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m mypy --strict src tests
# Success: no issues found in 164 source files

git diff --check
```

Final `sha256sum` after all gates reproduced the two reviewed packet hashes.

## Truth boundary

B114 certifies only one linear low-horizontal vertical-boundary-shell
coefficient at `M=500000` on the declared slab. It supplies no shell-input
bound, shell iteration, high-horizontal portal, center defect, residual or
nonlinear forcing, trajectory, endpoint box, B95 entry, continuation,
blowup, global-regularity, or Clay statement.

# B92 final certificate review

## Verdict

**ACCEPT. No actionable findings.**

Reviewed bytes:

```text
910b8052c73128061fdba11d895b20b4ac672bfc4d5012a62db38c6d2bb7160e  proofs/b92-decreasing-radius-first-slab.md
47cfb2d152d07e232baaef34a72c3602e1f34de8818e18048ab9fa7678400195  tests/test_b92_decreasing_radius_first_slab.py
```

## Independent ledger comparison

A repository-only replay reconstructed all seven upstream source locks and the exact B56 datum.
It did not import the B92 executable. The reconstructed launch has 44 modes and digest

```text
090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4.
```

The upward weighted launch calculation reproduced

```text
A_upper = 4856219.261342566460371017... <5000000,
maximum exponential argument
 =8856390136505957/2560000000000000 <5,
A digest
 =0d3d84d679466e90c52da121210f18ceae60e1df4952fb2014a10ea7a27d528a.
```

The rational beta witnesses independently reduce to

```text
alpha^2 h                         =78125/8,
(8/3)alpha^2 h-2                 =78119/3>0,
3alpha^2 h/2                     =234375/16,
(8/3)^10-234375/16               =3340259809/944784>0,
beta                             <9/200000000.
```

The direct `78119/3` witness proves the kernel split lies strictly below the horizon. It is
reconstructed by the B92 validator and has a dedicated forgery rejection.

Exact rate grouping and the paired rotational/output-divergence identity reproduced

```text
nonzero rate groups               630
nonzero D1 modes                  622
center modes                      658
nonzero center modes              658
non-shear center modes            654
rate digest                       fac1916d497e2f06fff4f96e337eed13f7652cfb14f1a439551ff4bda184a0ed
paired identities checked         1936
zero outputs                      44
longitudinal mutation failures    1930
output-derivative failures        960
symmetric-factor failures         1280
```

The 654 count means nonzero horizontal wave number, not nonmean. All 658 center modes are nonzero;
the other four are `(0,0,±1)` and `(0,0,±2)`. The proof and executable use the corrected meaning.

The fixed-point arithmetic independently reproduced

```text
z=9/40, error radius=2000000, D1 cap=1125000, center cap=6125000,
defect ratio=7209/64000,
self-map=189/512 with margin 79/2560,
contraction=117/160 with margin 43/160.
```

The imported B80 endpoint comparison gives

```text
t_B80=990584566884681/1485172000000000000000000000,
h-t_B80=459778714365319/1485172000000000000000000000>0,
h/t_B80=1450363281250000/990584566884681>1.
```

This uses `b80.TARGET_HORIZON / 4394^2`; it does not concatenate B80's terminal ball.

## Verification

```bash
PYTHONDONTWRITEBYTECODE=1 /usr/bin/time -v \
  .venv/bin/python /tmp/b92_exact_ledger_independent_replay.py
# exit 0; wall 0.88s; peak RSS 91,904 KiB; swaps 0
# replay SHA-256 5a6c1a469cb9c2ff400b6cd2ec4f8f5fa0230e765fa88b1d155a3bc51430dd41

PYTHONDONTWRITEBYTECODE=1 /usr/bin/time -v \
  .venv/bin/python -m pytest -q tests/test_b92_decreasing_radius_first_slab.py
# 6 passed in 0.78s; exit 0; wall 0.97s; peak RSS 100,552 KiB; swaps 0

.venv/bin/ruff check tests/test_b92_decreasing_radius_first_slab.py
# All checks passed!

.venv/bin/ruff format --check tests/test_b92_decreasing_radius_first_slab.py
# 1 file already formatted
```

## Scope

The certificate proves one full infinite-dimensional mild-solution slab for the exact frozen B56
datum. It proves no second slab, no B87 basin entry, no global continuation for the datum, no
arbitrary-data regularity, and no Clay Millennium problem solution.

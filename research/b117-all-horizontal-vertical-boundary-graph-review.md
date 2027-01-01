# B117 permanent hostile review

Date: 2026-08-29

Verdict: **GO**. No proof-critical or executable-certificate defect was found
in the stable bytes reviewed below. The packet proves only the displayed
linear relative-form inequality for the B96 first-Picard center. It does not
prove a boundary-shell evolution, a nonlinear estimate, trajectory existence,
global regularity, or a Clay result.

## Frozen bytes reviewed

- `proofs/b117-all-horizontal-vertical-boundary-graph.md`
  `4637e33e3019e9a7b14f8d22ced3d83498b73d496c8414ed1b704066c963f1e0`
- `tests/test_b117_all_horizontal_vertical_boundary_graph.py`
  `ca81d8f0214dd2a963fd05737b04cd65adf635f81b9af88c8b4aa53d65fc5560`
- frozen mathematical digest
  `24ef64cb1f1dcd1f0680d6328c018f2bf157bdbbcde6a068d4d083ef1aa9fe84`

The proof hash is the first of nine source locks in the executable, and an
independent byte replay matched all nine. The certificate models are strict,
frozen, and extra-forbidding. The validator reconstructs the source ledger,
support ownership, caps, both diagonals, all three gate margins, the combined
bound, the mathematical digest, and the nonclaims. Twenty material field
mutations and a separately removed nonzero-grade rate row fail closed.

## Mathematical audit

### Projection, support, and skew identity

The projection is the sharp vertical projection onto `|k_3|>M` over all
horizontal modes. It commutes with the Fourier Leray projection. For real
periodic divergence-free fields, `Re <q,(a dot grad)q>=0`; horizontal mode
changes remain internal to this complete vertical tail and do not create a
horizontal portal. A grade-zero center row preserves vertical grade in both
transport and stretching, while Leray preserves the output Fourier mode.
Thus

```text
Q_M[(a_0 dot grad)P_M w+(P_M w dot grad)a_0]=0,
```

and only the grades `-2,-1,1,2` can cross. Bandwidth two restricts the input
to the two integer boundary grades encoded by `B_(M,2)`.

An independent reconstruction from B96's launch and rate groups, without
calling the B117 certificate builder, returned:

```text
center modes                                      658
grade-zero nonzero horizontal shifts              494
nonzero-grade nonzero horizontal shifts             40
nonzero-grade D1 rows                       40 per grade, 160 total
nonzero-grade heat-shear rows                1 per grade,   4 total
R_0^2                                      2431226564
R_x^2                                      1254970340
```

The independent Euclidean-cap digest was
`5c7970406ddef336d12dd277875d24cd0befa57f9ca77751f97ad285fea4430e`,
matching the proof and executable.

### Exact two-sided directed-portal no-go

For `s=(17576,2197,0)` and `a_s=(0,0,700)`, choose a horizontal polarization
orthogonal to `s_h` on input `(4s_h,N)`. It is divergence-free at input and
output `(5s_h,N)`. The stretching term is zero, the output Leray projection
fixes the polarization, and the transport multiplier has magnitude exactly
`700|N|`. Direct integer replay gave

```text
|4s_h|^2 = 5019881360 < K^2 = 6069968100 < 7843564625 = |5s_h|^2.
```

The Hermitian `-s` row gives the reverse crossing. Hence both separately
directed horizontal `L2 -> L2` norms are unbounded; this is not a finite-cutoff
numerical inference.

### Caps, diagonals, and relative-form normalization

The cap `K A_h+M A_3+G` has exactly one contribution for each part of the full
linearization: `A_h,A_3` bound transport and `G` bounds stretching. There is
no missing extra factor of two. If

```text
|<q,Lp>| <= c ||p|| ||q||,
D(p) >= d_p ||p||^2,
D(q) >= d_q ||q||^2,
```

then weighted `2xy<=x^2+y^2` gives

```text
2|Re<q,Lp>| <= [c/sqrt(d_p d_q)] [D(p)+D(q)].
```

This matches the factor normalization in the proof.

For integer boundary input grades, the smallest possible magnitude is `M-1`;
for the strict tail it is `M+1`. Therefore the two definitions

```text
d_p=(M-1)^2-S_bar,
d_q=(M+1)^2-S_bar
```

are the correct distinct lower diagonals. Independent exact-Fraction replay
gave outward decimal orientations

```text
d_p approximately 67387270.97125755
d_q approximately 69180438.97125755
```

and reproduced all rational gate signs:

```text
d_p d_q-c_box^2                         < 0  (crude box fails)
25 c_L^2                                < 16 d_p d_q
50^2 (A_h+C/K)^2                        < (K-R_x)^2+d_q.
```

The corresponding squared ratios were approximately `1.0539090006`,
`0.6307660596`, and `0.00025849281`; these decimals are diagnostic only and no
decimal entered a gate.

### Infinite ray and orthogonal combination

For `r>=K>R_x`, the high-sector numerator after division by the input weight
is `A_h+C/r`, which is nonincreasing, while
`sqrt((r-R_x)^2+d_q)` is increasing. Thus the endpoint `r=K` controls the
entire ray. The rational upper enclosure of `R_x` decreases the output floor,
so its direction is fail-safe.

The low/high split is Fourier-orthogonal and the diagonal form is additive.
Applying the two sector estimates separately duplicates only the `D(q)` term,
which is safely bounded with coefficient `beta_L+beta_H`. Exact arithmetic
gives

```text
4/5 + 1/50 = 41/50 < 1.
```

This proves the stated relative form but does not by itself provide the next
block-energy or variation-of-constants theorem.

## Executed verification

Stable-byte adjacent replay:

```text
PYTHONDONTWRITEBYTECODE=1 /usr/bin/time -v .venv/bin/python -m pytest -q \
  tests/test_b114_anisotropic_vertical_portal.py \
  tests/test_b115_homogeneous_even_cutoff_ladder.py \
  tests/test_b117_all_horizontal_vertical_boundary_graph.py
```

Result: `59 passed in 4.18s`; wall `4.42s`; maximum RSS `109040 KiB`; swap `0`.

Static and provenance gates:

```text
.venv/bin/ruff check tests/test_b117_all_horizontal_vertical_boundary_graph.py
.venv/bin/ruff format --check tests/test_b117_all_horizontal_vertical_boundary_graph.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m py_compile \
  tests/test_b117_all_horizontal_vertical_boundary_graph.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m mypy --strict src tests
git diff --check
sha256sum proofs/b117-all-horizontal-vertical-boundary-graph.md \
  tests/test_b117_all_horizontal_vertical_boundary_graph.py
```

Ruff and format passed; compilation passed; strict mypy passed for 167 source
files; diff check passed; final hashes matched the frozen bytes above.

## Final decision

**GO for sealing B117 at the two frozen file hashes above.** No repair is
required. The result must remain labeled as one linear relative-form interface
for the exact B96 center on the frozen slab, with all later energy, nonlinear,
trajectory, global, and Clay claims still open.

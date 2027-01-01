# Independent hostile review: permanent B120 low-grade source-entry ladder

Date: 2026-08-29

## Verdict

**GO**, for the narrow conditional signed-linear claim stated below. I found no
remaining proof-critical defect in the frozen bytes.

This verdict does **not** promote B120 to a nonlinear response, a bound on the
physical source norm, a Navier--Stokes trajectory theorem, a continuation
theorem, or a Clay-problem result.

## Frozen artifacts

| artifact | SHA-256 before | SHA-256 after |
| --- | --- | --- |
| `proofs/b120-low-grade-source-entry-ladder.md` | `46ba8bff1612f1b09a53bef73ee4375188509ba8388d4caf37bb8a15373a3bab` | `46ba8bff1612f1b09a53bef73ee4375188509ba8388d4caf37bb8a15373a3bab` |
| `tests/test_b120_low_grade_source_entry_ladder.py` | `06ea8da277ac7ff1e45ab95bdc9049e59cb4d597e7cc6506080df8d175611750` | `06ea8da277ac7ff1e45ab95bdc9049e59cb4d597e7cc6506080df8d175611750` |

The review made no change to either artifact. `git diff --no-index --check`
reported no whitespace error for either untracked file; its status 1 is the
expected `--no-index` content-difference status against `/dev/null`.

## Independent mathematical checks

### Source and self locks

The executable locks this proof plus the B114, B116, B117, B118, and B119
proof/test pairs: 11 paths in all. The source check rebuilt all of them from
disk before certificate construction. The B120 proof self-lock equals the
frozen proof hash above. The five predecessor mathematical digests rebuilt as

```text
1fb6431a3fde38253c33423936940198e6b8f84180c805f76d15e7a8cf27cd0d
56f314407f41326a7d79d53be8c8ee596d4af9479656723e70d8af1257b79594
24ef64cb1f1dcd1f0680d6328c018f2bf157bdbbcde6a068d4d083ef1aa9fe84
e68c1b6a6839e9742cf319f5d5ff704840d4cf25ca7d4049f4e9b64bb5a38bd2
c4a12c5340e7a0cf4167aee559671cebab8308f143d11cffacd906b7adf4abbf
```

The rebuilt B120 mathematical digest is
`5991e00dbe690c9d568b8202caf6eebee87306985348fe3e31d07f5c85560cb6`.

### Integrated signed strain and global entry

The exact rational decomposition rebuilt with approximate values used only
for this independent sanity display:

```text
I_0                 4855.970959288979...
I_ph               10938.621769921774...
I_sh               0.000001155555...
I_1                 1513.773283768812...
total               17308.36601413512... < 18000
```

Its exact ordered fraction digest is
`f0f63607328c2812c16630cd59a8f945fad62aa1aa705e88a80f230d038512b0`.
The factor 2 in `I_0=2 C_105 T` is justified by the trace-free three-dimensional
strain inequality `-lambda_min <= 2 lambda_max`; it is not an unexplained
energy normalization.

From

```text
(1/2) d||v||_2^2/dt + ||grad v||_2^2
 <= s(t)||v||_2^2 + G||v||_2
```

the upper-Dini argument for `e=||v||_2`, followed by Gronwall, gives
`sup e/G < 10^9000` for `G>0`. Integrating the same energy inequality gives
`int ||grad v||_2^2/G^2 < 10^18006`. The use of
`mathfrak D_S(Q_448292 v) <= ||grad v||_2^2` has the correct direction because
the signed diagonal weights on that tail are positive and no larger than the
full gradient weights. Hence `X_0^2<10^18006 G^2` and
`J_0=X_0<10^9003 G`.

### Directed factor, cutoff census, and product

B117 supplies the relative form inequality with coefficient `ell+hig` against
the sum of the two dissipations. Since the energy identity has one cross term
but its left side has the conventional one-half time derivative, B118's parent
squared-dissipation factor is exactly

```text
r(M) = (ell(M)+hig(M))/2.
```

There is no missing or duplicated factor 2. The lower rational square-root
brackets are inserted into denominators, so they give upper bounds on both
directed factors; both neighboring square inequalities are checked exactly.

The complete 25,854-cutoff replay over `M=448294,448296,...,500000` rebuilt:

| strict gate | count | first cutoff | predecessor check |
| --- | ---: | ---: | --- |
| `r<1/2` | 25,854 | 448294 | first factor about 0.3949759167 |
| `r<1/10` | 25,729 | 448544 | `r(448542)` about 0.1002958758 |
| `r<1/100` | 23,256 | 453490 | `r(453488)` about 0.01000065991 |

The complete census digest is
`7f6c854b3040f644d38e83fb22a7d5fd1a2496ace45fcf7b87c584407d18b221`.
The disjoint count partition is `125+2473+23256=25854`. Therefore the squared
product satisfies

```text
prod r_j < 2^-125 10^-2473 10^(-2*23256)
         = 2^-125 10^-48985
         < 10^-49022,
```

with the last strict comparison owned by the exact integer gate
`2^125>10^37`.

The shell decomposition `X_(j-1)^2=X_j^2+Y_j^2` is valid because the adjacent
shell and remaining tail are disjoint and `mathfrak D_S` is diagonal. B116's
`Q_M f=0` for every actual ladder cutoff, together with zero tail initial
data, makes each high-tail step homogeneous. There is no hidden additive
source term in the ladder itself.

The product is a **squared-dissipation** product. Combining it with the base
bound gives `X_N<10^-15508 G`. Retaining the endpoint term at the final step
gives `(1/2)||Q_500000 v(T)||_2^2<10^-31016 G^2`; the explicit factor 2 is then
bounded by `10^2`, yielding `||Q_500000 v(T)||_2<10^-15507 G`.

### Strictness, source scope, labels, and mutation gates

An earlier pre-freeze version incorrectly made universal state inequalities
strict, which would assert `0<0` for the zero solution. The frozen repair is
correct: equations (19), (21), and the universal bounds (28) are non-strict;
the strict final gain statements explicitly require `G>0`. The executable
owns this boundary with `universal_state_inequalities_non_strict`,
`universal_zero_g_bounds_non_strict`, and
`strict_gain_statements_require_positive_g`, plus mutations of all three.

B116 is used only for `g(0)=0`, `Q_4 g=0`, and `Q_448292 g=0`. The B120 source
scope model explicitly rejects mutations of its support, initial count, and
the two uncertified source properties. It does not infer a numerical physical
`L2` bound on `G`.

The theorem code fences contain unique consecutive equation labels 1 through
28, and the executable asserts that exact sequence. The frozen Pydantic-v2
models are strict and reject extra fields. Mutations cover source/self locks,
predecessor and internal digests, integrated-strain components and cap,
cutoff counts/brackets/thresholds/partition, exponents, endpoint factor,
strictness gates, source scope, proof phrases, and nonclaims.

## Verification replay

From `.`:

```text
UV_CACHE_DIR=/tmp/uv-cache uv run pytest -q \
  tests/test_b114_anisotropic_vertical_portal.py \
  tests/test_b116_first_picard_defect_support.py \
  tests/test_b117_all_horizontal_vertical_boundary_graph.py \
  tests/test_b118_all_horizontal_block_energy_ladder.py \
  tests/test_b119_nonlinear_projection_graph.py \
  tests/test_b120_low_grade_source_entry_ladder.py
173 passed in 96.01s

UV_CACHE_DIR=/tmp/uv-cache uv run ruff check \
  tests/test_b120_low_grade_source_entry_ladder.py
All checks passed!

UV_CACHE_DIR=/tmp/uv-cache uv run ruff format --check \
  tests/test_b120_low_grade_source_entry_ladder.py
1 file already formatted

UV_CACHE_DIR=/tmp/uv-cache uv run mypy --no-incremental \
  --cache-dir=/tmp/b120-hostile-mypy src tests
Success: no issues found in 171 source files
```

The final artifact hashes were recomputed after all gates and matched the
declared frozen hashes byte for byte.

## Narrow promotable claim

For a sufficiently regular zero-initial solution of the **signed linearized**
equation around the exact B96 first-Picard center on `T=1/2500000`, with an
additive source supported in `|k_3|<=4` and finite
`G=sup_t ||f(t)||_2`, B120 proves, for `G>0`,

```text
J_0 < 10^9003 G,
X_N < 10^-15508 G,
||Q_500000 v(T)||_2 < 10^-15507 G.
```

For `G=0` the corresponding universal inequalities are non-strict and the
solution is zero. The result remains conditional on the source norm `G` and
does not close the low-vertical response, nonlinear remainder, trajectory,
continuation, or global regularity.

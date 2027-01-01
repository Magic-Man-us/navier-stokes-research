# B125 permanent packet: independent hostile review

Date: 2026-08-29

Verdict: **GO**

No actionable mathematical, executable, or scope finding was found in the frozen B125
packet. The result is a fixed-vertical-band theorem for the output-projected equation, not
a theorem for the unprojected three-dimensional Navier--Stokes equation.

## Frozen scope and byte identity

The review request named `tests/test_b125_fixed-vertical-band-global-center.py`; that path
does not exist. The checkout has one unique B125 test at
`tests/test_b125_fixed_vertical_band_global_center.py`, which also has the supplied expected
SHA-256. I therefore treated the hyphenated path as a task-path typo, not a packet defect.

| artifact | required SHA-256 | pre-review observed SHA-256 | post-review observed SHA-256 |
| --- | --- | --- | --- |
| `proofs/b125-fixed-vertical-band-global-center.md` | `8c44c9a613dde98afa830843d35e554f5d4211e78ab8c65c01c3cabb11edafcd` | `8c44c9a613dde98afa830843d35e554f5d4211e78ab8c65c01c3cabb11edafcd` | `8c44c9a613dde98afa830843d35e554f5d4211e78ab8c65c01c3cabb11edafcd` |
| `tests/test_b125_fixed_vertical_band_global_center.py` | `b442b923490d86d28d77dde586dcb8cec252cfebff90fd29bf820f2fb48fb577` | `b442b923490d86d28d77dde586dcb8cec252cfebff90fd29bf820f2fb48fb577` | `b442b923490d86d28d77dde586dcb8cec252cfebff90fd29bf820f2fb48fb577` |

The packet was untracked at nested-repository `HEAD=69a5a02`; I reviewed these exact bytes,
not an inferred commit range. I made no repository edit.

## Independent mathematical derivation

### Projection, invariance, and energy

`E_K`, Leray projection, derivatives, and the Laplacian are commuting diagonal Fourier
multipliers. Since `E_K` is real orthogonal and the datum is in its range, applying
`I-E_K` to the projected equation leaves the homogeneous heat equation. Hence the band is
invariant. Testing against `c` removes `E_K` by self-adjointness and gives

```text
(1/2) d||c||_2^2/dt + ||grad c||_2^2 = 0.
```

The nonlinearity cancels either by transport skew-symmetry or pointwise through
`c dot (c cross curl c)=0`. The spatial mean is conserved. If `c=m+v`, then `v` satisfies
the same projected equation plus the skew constant drift `-m dot grad v`; the translation
`v(t,x+mt)` removes it, preserves the vertical band, and preserves all norms. Thus the
mean-zero reduction is valid even when `m_3` is nonzero. Poincare on the `2pi` torus then
gives `||c(t)||_2^2 <= exp(-2t)||c_0||_2^2` and
`integral ||grad c||_2^2 <= ||c_0||_2^2/2`.

### Normalized-measure fixed-band inequality

On normalized `T2`, the one-dimensional fundamental theorem gives

```text
integral_(x2) sup_(x1)|f|^2
 <= ||f||_2^2 + 4pi ||f||_2 ||partial_1 f||_2,
```

and symmetrically in the other coordinate. Factoring the integral of the two directional
suprema and using `(a+b)(a+d) <= 2a^2+b^2+d^2` yields

```text
||f||_4^4 <= 16pi^2 ||f||_2^2 (||f||_2^2+||grad_h f||_2^2).
```

Applying this to the Euclidean magnitude of a vector or finite tensor incurs no component
factor because `|partial_j |F|| <= |partial_j F|`. For
`F=sum_{|n|<=K} F_n exp(inz)`, coefficient Cauchy--Schwarz gives
`sup_z ||F(z)||_{L2_h}^2 <= N||F||_2^2`, `N=2K+1`. Slice integration therefore gives the
claimed inequality with any `C_*>16pi^2`, including `C_*=7744/49` from `pi<22/7`.

For the mean-zero solution, the two time integrals are independently

```text
integral ||c||_2^4 <= ||c_0||_2^4/4,
integral ||c||_2^2 ||grad_h c||_2^2 <= ||c_0||_2^4/2.
```

Their sum re-derives the exact factor `(3/4) C_* N` in the global `L4_tL4_x` estimate.

### H1 constant and Gronwall exponent

Let `X=||grad c||_2^2` and `Z=||Delta c||_2^2`. Testing against `-Delta c` gives

```text
(1/2)X' + Z <= ||c||_4 ||grad c||_4 Z^(1/2).
```

The fixed-band inequality applied to the gradient tensor, together with `X<=Z` and
`||grad_h grad c||_2^2<=Z`, gives

```text
||grad c||_4^2 <= (2 C_* N X Z)^(1/2).
```

Thus the right side has the form `a Z^(3/4)`, with
`a^4=2C_*N||c||_4^4X`. The exact Young inequality
`aZ^(3/4)<=Z/2+(27/32)a^4`, followed by multiplication by two, gives

```text
X'+Z <= (27/8) C_* N ||c||_4^4 X.
```

Multiplying `(27/8)` by the spacetime factor `(3/4)` re-derives
`(81/32)C_*^2N^2||c_0||_2^4` in the exponent. There is no hidden uniform-in-`K`
estimate.

### Noncircular existence, uniqueness, and smoothness

Adding the horizontal Fourier box makes the retained system finite dimensional; the proof
does not call the finite family of vertical grades itself finite dimensional. Orthogonality
of the horizontal projection preserves the energy and H1 estimates uniformly in the box.
They yield `Linf_tH1 intersect L2_tH2`. The fixed-band spacetime estimate yields
`c in L4_tL4`, hence `Q(c,c) in L2_tH-1` and `c_t in L2_tH-1`. Aubin--Lions can be applied
with `H2 compactly embedded in H1 embedded in H-1`, producing strong local `L2_tH1`
convergence, which is sufficient to pass the quadratic weak form.

For `d=c_1-c_2`, the advected-difference term is skew and the remaining term satisfies
`|<Q(c_1,c_1)-Q(c_2,c_2),d>| <= ||d||_4^2||grad c_1||_2`. The fixed-band inequality,
Poincare for the equal-mean difference, and Young give an energy coefficient bounded by
`C_K(||grad c_1||_2+||grad c_1||_2^2)`. It is locally integrable because the gradient is
in `L2_t`; Gronwall gives uniqueness.

Finally, the vertical expansion is a finite coupled family of semilinear parabolic PDEs on
`T2`, with the grade-wise Leray multipliers of order zero. The established global H1 and
local L2H2 control is the standard two-dimensional strong continuation class. Starting from
smooth data, differentiation/parabolic smoothing propagates each Sobolev order on every
finite interval. This closes smoothness without importing any unprojected 3D theorem.

### Defect, correction, support, and launch jets

Direct subtraction gives

```text
r_K = -(I-E_K)Q(c,c),
g_K = -r_K = (I-E_K)Q(c,c),
w_t = Delta w + DN(c)w + g_K + Q(w,w),  w(0)=0.
```

The plus sign on `g_K` is correct. Convolution of two fields supported in `|k_3|<=K`
lies in `|k_3|<=2K`, while Leray preserves grade, so the source enclosure is exactly
`K<|k_3|<=2K`; the proof does not assert that every enclosed grade is occupied.

The exact arithmetic replay reconstructs the 44-mode B56 datum, its norms and digest, the
622-mode launch nonlinearity with grade counts `40,40,462,40,40`, and therefore `g_K(0)=0`
for every `K>=2`. Because `Q(S_0,S_0)=0`, the B122 triangular center and the `K=2`
projected center have the same value and first derivative. Expanding
`(I-E_K)DN(U_0)c_K'(0)` shows that every term except `DN(S_0)b_t(0)` remains in the
retained grades. Exact replay gives the frozen source jets:

| K | exterior grades | modes | field digest | norm-squared digest |
| ---: | --- | ---: | --- | --- |
| 2 | `-4,-3,3,4` | 160 | `3d52f95a5b5655b79fc5a90306e0f1df66a4d8258659fd5f2cfac216d4992508` | `c10bfbf00149c3d00341d76fb77b81e9328e0cd2021b3aff46d0988f00361b38` |
| 3 | `-4,4` | 80 | `7bbc84e990456f82d69551025a471fac930133f675b4958e3baeb84619d7392a` | `491d90a4e1c5f9403cb4814f3b34ef1aeb8da67c0df4a5c146d5d48e10e66c64` |
| 4 | empty | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | `5feceb66ffc86f38d952786c6d696c79c2dbc239dd4e91b46729d73a27fb57e9` |

These are correctly labeled launch Taylor facts, not later-time bounds.

### Dirichlet obstruction and truth boundary

Exact pair counting gives `||D_K||_2^2=N` and
`||D_K||_4^4=(2N^3+N)/3`, hence vertical ratio `(2N+1/N)/3`. Multiplying by the fixed
divergence-free horizontal vector `(sin x_2,0,0)` changes only an absolute factor. The best
positive constant in an inequality of the displayed form must therefore grow at least
linearly in `N`. This blocks a uniform limit through this unsigned argument but does not
imply growth of the particular projected solutions.

The proof explicitly retains the infinite horizontal Fourier tail, does not identify the
projected center with a full solution, does not close the correction, and does not claim B56
or arbitrary-data global regularity. No finite-dimensional, uniform-band, or Clay-level
overclaim was found.

## Executable verification

All commands ran from
`.`.

1. `/usr/bin/time -v .venv/bin/python -m pytest tests/test_b125_fixed_vertical_band_global_center.py -q`
   - exit 0; `18 passed in 1.20s`
   - wall `1.40s`; maximum RSS `98504 KiB`; swaps `0`
   - includes the strict Pydantic certificate, proof/source locks, exact B56/B122 replay,
     all K=2/3/4 source jets, Dirichlet rows, and mutation rejection
2. `/usr/bin/time -v .venv/bin/python -m pytest tests/test_b56_attenuated_two_scale_launch.py tests/test_b122_2d3c_linearized_shear_recenter.py tests/test_finite_support_clean_edge_obstruction.py -q`
   - exit 0; `33 passed in 5.17s`
   - wall `5.32s`; maximum RSS `99200 KiB`; swaps `0`
3. `.venv/bin/python -m pytest tests/test_b125_fixed_vertical_band_global_center.py -q -k 'source_locks or mutations or source_oracles or exact_b56 or dirichlet'`
   - exit 0; `15 passed, 3 deselected in 1.19s`
4. `.venv/bin/ruff check tests/test_b125_fixed_vertical_band_global_center.py`
   - exit 0; all checks passed
5. `.venv/bin/ruff format --check tests/test_b125_fixed_vertical_band_global_center.py`
   - exit 0; one file already formatted
6. `.venv/bin/mypy --no-incremental --cache-dir=/tmp/b125-permanent-review-full-mypy src tests`
   - exit 0; no issues in 173 source files

A preliminary file-only mypy command omitted `src` from mypy's explicit inputs and followed an
import through the installed, non-`py.typed` package, reporting one environmental
`import-untyped` error. The repository-native `src tests` invocation above passed and is the
relevant gate.

The five upstream source-lock hashes were also recomputed directly and exactly matched the
values frozen in the certificate.

## Remaining gaps, correctly outside B125

- The argument is a conventional written Sobolev/Galerkin proof, not a proof-assistant
  formalization.
- No numerical projected trajectory or horizontal-tail enclosure was run by this packet.
- No later-time exterior-source bound and no correction-equation continuation bound is proved.
- There is no estimate uniform as `K` tends to infinity.

These gaps do not contradict the stated fixed-`K` output-projected theorem. They are the next
research boundary, so they do not change the verdict.

## Final verdict

**GO.** The frozen permanent packet is mathematically coherent, executable evidence matches the
written facts byte-for-byte, and the scope is correctly bounded. It is suitable for promotion as
the B125 fixed-vertical-band projected-center theorem, provided the promotion preserves these
exact two input bytes and retains the stated nonclaims.

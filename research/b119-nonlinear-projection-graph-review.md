# B119 permanent hostile review v2

Date: 2026-08-29

Verdict: **GO.** The two blockers in the first hostile review are repaired and
fail-closed in the proof, schema, source ledger, executable reconstruction,
and mutation suite. I found no new proof-critical or certificate regression.

## Stable bytes reviewed

- `proofs/b119-nonlinear-projection-graph.md`
  `5d29327264c6e93fded152616c3f8429992402234255e2764b56a87b2bc68f81`
- `tests/test_b119_nonlinear_projection_graph.py`
  `f12e20cc67e25e33f4741e7227930a4bcf4867b05c2d3c2715115862ce4fc8b4`
- directly imported exact helper
  `tests/test_finite_support_clean_edge_obstruction.py`
  `a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346`
- source-ledger digest
  `28cd17377bd3e632d652260bbf5cfb0a27727536a71b8394ef97698ae94615b4`
- mathematical digest
  `c4a12c5340e7a0cf4167aee559671cebab8308f143d11cffacd906b7adf4abbf`

The proof/test/helper hashes were identical before and after every replay.

## Original NO-GO findings and repairs

### Direct helper provenance: repaired

The first review found that the executable imported
`test_finite_support_clean_edge_obstruction.py` for Gaussian arithmetic,
Hermitian construction, convolution, inner products, and Leray projection
without hashing that direct dependency.

The repaired proof lists the helper in its frozen-input table. The executable
now makes it the fourth entry in a 13-entry `SOURCE_LOCKS` tuple, changes the
schema count to `Literal[13]`, incorporates the new source ledger into the
mathematical digest, hashes all 13 files before certificate construction, and
explicitly locates and rehashes the helper in the proof-lock test. Independent
replay returned exactly

```text
tests/test_finite_support_clean_edge_obstruction.py
a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346
```

The executable is now fail-closed on this direct repository-owned dependency.

### Common-tail cutoff quantifier: repaired

The first review showed that `|m|>M-2` implies `|m|>=M-1` only for integer
`M`; the former real-`M>=2` wording admitted `M=5/2`, grade `|m|=1`, and
invalidated the claimed minimum.

The repaired proof now states `integer cutoff M>=2` before deriving both
sector minima. The graph schema owns

```text
minimum_common_tail_cutoff = 2
common_tail_cutoff_domain = "integer M>=2"
```

and its validator reconstructs the exact domain string. Mutations to real
`M>=2` and to minimum cutoff one are rejected. For this repaired domain, the
low-horizontal minimum is `M+1`, the high-horizontal minimum is `M-1`, and

```text
1+|m|>=M,
Omega(k)>=M^s exp[sigma(M-1)]
```

are exact. The promoted factor
`32 M^(-s) exp[-sigma(M-1)]` is therefore correctly scoped.

### Hermitian physical-`L2` normalization: promoted and reconstructed

The first review independently observed that `|u_n|` is the normalized
single-positive-mode coefficient, while complete real Hermitian input fields
give the projected portal ratio `|u_n|/sqrt(2)`.

The repaired proof now distinguishes these two normalizations explicitly.
The executable constructs

```text
||x_real||_2^2 = 2|u_n|^2,
||y_real||_2^2 = 2|v_n|^2,
||output_(+/-k_n)||_2^2 = 2|u_n|^4|v_n|^2,
```

and hence reconstructs

```text
ratio^2=|u_n|^2/2.
```

At the frozen probe `n=17`, independent exact replay gave

```text
positive-mode coefficient squared = 3684369/1099
real Hermitian portal ratio squared = 3684369/2198.
```

The Pydantic record freezes both normalization labels, the `1/2` scale, and
both exact probe values; synchronized mutations fail. The projected ratio
still diverges, so the directed `L2` no-go remains exact.

## Full theorem audit

### Projection-complement energy identity

For a real physical-`L2` orthogonal Fourier projection `R` commuting with
Leray, `q=Rw` and `p=(I-R)w` are real and divergence free. Self-adjointness of
Leray and periodic integration by parts give

```text
Re<q,P[(w dot grad)q]>
 =(1/2) integral w dot grad |q|^2=0,
```

and therefore

```text
Re<q,P[(w dot grad)w]>
 =Re<q,P[(w dot grad)(I-R)w]>.
```

This is an energy-pairing identity, not a projected-source norm equality.
The proof keeps that distinction: the later norm estimate is explicitly for
the complement source only, and the unequal-weight commutator caveat remains.

The exact finite oracles reconstructed as

```text
Q_0: full=4, complement=4, internal=0, internal absolute sum=16
R_2: full=-4, complement=-4, internal=0.
```

Both external transfers are nonzero and the Hermitian-partner mutation still
detects non-reality.

### Directed lattice family

For the B95-lattice modes in the proof, direct arithmetic still gives

```text
|p_n|^2=2198n^2,
|r_n|^2=2198n^2+2197,
p_n dot r_n=-2196n^2,
|u_n|^2=(4394/1099)n^2+2197.
```

The divergence-free identities, zero reverse ordered term, fixed low output
horizontal square `2197`, Leray-fixed output polarization, Hermitian reality,
and corrected real-field ratio all reconstruct. Thus no finite directed
scalar high-horizontal-to-low-horizontal `L2` portal constant exists.

### Anisotropic algebra

The weight is submultiplicative for `s>=1`, `sigma>=0`. Max-norm shells have
`24n^2+2` points, so

```text
C_Gamma^2
 <=1+sum_(n>=1)(24n^2+2)/(1+n^2)^2
 <53,
```

hence `C_Gamma<8`. The two exact weight inequalities split the convolution
into two terms of size `2 C_Gamma`; therefore both the product and advective
estimates have prefactor `4 C_Gamma<32`. Euclidean vector contraction and
Leray introduce no coordinate-count factor.

On the repaired integer-cutoff domain, converting the complement-source `Y`
bound to physical `L2` gives exactly the displayed common-tail factor. It
does not identify the full projected nonlinear source with the complement
source.

### Endpoint ownership and B56 no-go

Cauchy--Schwarz with `a(k)^(-1)` controls the coefficient Wiener sum by
`C_Gamma||w||_X`; `|k_3|/Omega(k)<=1` for `s>=1` gives the same bound for the
vertical derivative. These imply the three B95 correction budgets only
conditional on a separately proved global graph radius, exactly as stated.

The B56 launch remains the 44-mode amplitude-`1/9` field with digest
`090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4`.
The exact `X_0` fraction and positive squared margin match the frozen values;
`8T||a(0)||_(X_0)` remains approximately `175174367.09`, strictly above
`170000000`. This rejects only the named crude unsigned Neumann route.

### Schema and truth boundary

All certificate models remain strict, frozen, and extra-forbidding. The
repaired suite adds four tests/mutations, moving the focused count from 29 to
33. Source provenance, cutoff domain, physical normalization, projection
pairings, lattice identities, graph constants, B56 fraction, mathematical
digest, and nonclaims are all reconstructed or literal-frozen.

The packet still does not claim B117, a global graph correction radius,
signed nonautonomous propagation, an inhomogeneous B115 ladder, B106/B95
entry, trajectory existence, continuation, global regularity, or a Clay
solution.

## Executed gates

Focused repaired replay:

```text
PYTHONDONTWRITEBYTECODE=1 /usr/bin/time -v .venv/bin/python -m pytest -q \
  tests/test_b119_nonlinear_projection_graph.py
```

Result: `33 passed in 4.81s`; wall `4.96s`; maximum RSS `99756 KiB`; swap `0`.

Adjacent locked replay:

```text
PYTHONDONTWRITEBYTECODE=1 /usr/bin/time -v .venv/bin/python -m pytest -q \
  tests/test_b56_attenuated_two_scale_launch.py \
  tests/test_b95_lattice_shear_wiener_basin.py \
  tests/test_b114_anisotropic_vertical_portal.py \
  tests/test_b115_homogeneous_even_cutoff_ladder.py \
  tests/test_b119_nonlinear_projection_graph.py
```

Result: `78 passed in 9.45s`; wall `9.68s`; maximum RSS `134164 KiB`; swap `0`.

Static and stable-byte gates:

```text
.venv/bin/ruff check tests/test_b119_nonlinear_projection_graph.py
.venv/bin/ruff format --check tests/test_b119_nonlinear_projection_graph.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m py_compile \
  tests/test_b119_nonlinear_projection_graph.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m mypy --strict src tests
git diff --check
sha256sum proofs/b119-nonlinear-projection-graph.md \
  tests/test_b119_nonlinear_projection_graph.py \
  tests/test_finite_support_clean_edge_obstruction.py
```

Result: Ruff and format passed; compilation passed; strict mypy passed for
169 source files; diff check passed; all final hashes matched the stable bytes
listed above.

## Final decision

**GO for sealing the repaired B119 packet at the proof/test hashes above.**
Both original NO-GO findings are closed with executable ownership, and no new
actionable finding remains.

# Final integrated independent review: permanent B118 packet

Date: 2026-08-29

## Verdict

**GO.  No actionable findings remain.**

Both defects caught by the independent hostile-review sequence are repaired
and owned by executable boundary tests:

1. universal state-product bounds are non-strict, while strict state bounds
   explicitly require `X_0>0`;
2. every displayed theorem equation inside a `text` code fence has one unique
   consecutive label from `(1)` through `(34)`.

The repaired labels and prose references introduce no change to the cutoff,
energy, product, source, or truth-boundary mathematics.

## Defect 1: universal strict products

### Original defect

The first frozen packet asserted

```text
X_N^2<10^-10008 X_0^2,
X_N<10^-5004 X_0
```

without excluding `X_0=0`.  The zero homogeneous solution made both claims
the false inequality `0<0`.

### Verified repair

The theorem now states the universal bounds

```text
X_N^2<=10^-10008 X_0^2,
X_N<=10^-5004 X_0.                                    (26)
```

The strict comparisons remain exactly where justified:

```text
(41/100)^25854<10^-10008,
(sqrt(41)/10)^25854<10^-5004.
```

Thus the contraction coefficients are strictly below their targets.  The
state inequalities are strict when `X_0>0`; when `X_0=0`, recurrence (23)
gives `X_N=0` and equality in (26).

The v2 executable freezes

```text
squared_product_bound                  <=10^-10008
norm_product_bound                     <=10^-5004
strict_products_require_positive_base  True
```

and `test_zero_solution_uses_universal_non_strict_product_bounds` exercises
`X_0=X_N=0`.  Mutating the squared product back to `<` or clearing the
positive-base condition is rejected; the norm Literal, mathematical digest,
and round trip independently freeze its non-strict form.

## Defect 2: duplicate displayed equation `(26)`

### Original label regression

The first strictness repair inserted universal product display `(26)` but
left the source dual norm labeled `(26)`, making the permanent reference
system ambiguous.

### Verified repair

The product display remains `(26)`.  The source sequence is now uniquely
renumbered:

```text
source dual norm                         (27)
dual pairing                             (28)
source quadratic                         (29)
sharp root                               (30)
additive recurrence                      (31)
disjoint source shells                   (32)
J definitions                            (33)
conditional J-entry formula              (34)
```

Every corresponding prose reference was updated:

- the initial-data term points to `(29)`;
- nested-source propagation points to `(30)--(31)`;
- source-shell ownership points to `(32)`;
- the final ownership statement points to `(34)`;
- the truth boundary points to `(29)--(31)` and `(34)`.

An independent code-fence scan returned

```text
[1,2,3,...,33,34]
unique=True,
consecutive=True.
```

The permanent test
`test_proof_code_fence_equation_labels_are_unique_and_consecutive` performs
the same complete scan and requires exactly `list(range(1,35))`.

## Mathematical regression audit

### Cutoff and monotonicity

The independent exact-Fraction checker scanned all `25,854` actual cutoffs

```text
448294,448296,...,500000
```

and reproduced the unchanged gate digest

```text
ce7cf52c78cce05fa560b198ed99cecad4af1fb345772b490f06d5f2fc5b3eb8.
```

Every low/high gate and both consecutive monotonic comparisons retain
strictly positive rational margins.  The analytic signs `H_L>0`, `B-A>0`,
`C<0`, and `H_H>0` are unchanged.

### Factor of two and disjoint energy

B117's leading `2` is used exactly once for the single cross pairing.  The
disjoint diagonal-form identity remains

```text
X_(j-1)^2=X_j^2+Y_j^2,
```

and reconstructs

```text
X_j^2<=(41/59)Y_j^2,
X_j^2<=(41/100)X_(j-1)^2.
```

No shell overlap or extra factor of two was introduced.

### Exact products

The integer block remains

```text
41^31
=99151561540870339022484588445237129558214701225241
<10^50,
25854=31*834,
12927=31*417.
```

Therefore the coefficient exponents `-10008` and `-5004` remain exact.

### Source and initial-data algebra

The source quadratic and its nonnegative root remain

```text
X_j^2-X_j Z_j<=(41/100)X_(j-1)^2,
X_j<=Z_j/2+sqrt[(41/100)X_(j-1)^2+Z_j^2/4].
```

The proof still records the additional
`(1/2)||Q_(M_j)w(0)||_2^2` term for nonzero tail initial data.

The source projections remain disjoint, and linear superposition gives the
correct exponent `N-ell+1` on `J_ell`, ranging from `N` to `1`.  `J_infinity`
correctly has no propagation factor.  The packet does not confuse this
conditional entry algebra with a certified J-entry gain, nonlinear fixed
point, inhomogeneous PDE theorem, trajectory, endpoint, or continuation
result.

## Frozen hashes and digests

Hashes were identical before and after every review command:

```text
388fe3da53e0e33bfef9a634f2fab951db1f750a1f99b549f2980d7d8ed73922  proofs/b118-all-horizontal-block-energy-ladder.md
bef4c38a5faf7765a42b322a12e266054c5ddd3d4dfc0c4c4ef02dc33a2c6503  tests/test_b118_all_horizontal_block_energy_ladder.py
```

Certificate digests:

```text
source-lock digest
c6ed21308905ef3be53af88ae2dfc32cabfa9e4a6b00ec78aa948c9953e89a75

gate-scan digest
ce7cf52c78cce05fa560b198ed99cecad4af1fb345772b490f06d5f2fc5b3eb8

mathematical digest
e68c1b6a6839e9742cf319f5d5ff704840d4cf25ca7d4049f4e9b64bb5a38bd2
```

All four upstream B117/B115 hashes match their frozen ledger.

## Verification

```text
independent theorem code-fence label scan
  PASS, unique consecutive labels 1..34

UV_CACHE_DIR=/tmp/b118-v3-uv-cache uv run python /tmp/b118_independent_check.py
  PASS, 25,854-cutoff scan and independent algebra

UV_CACHE_DIR=/tmp/b118-v3-uv-cache uv run ruff check tests/test_b118_all_horizontal_block_energy_ladder.py
  PASS

UV_CACHE_DIR=/tmp/b118-v3-uv-cache uv run ruff format --check tests/test_b118_all_horizontal_block_energy_ladder.py
  PASS, already formatted

UV_CACHE_DIR=/tmp/b118-v3-uv-cache MYPYPATH=src uv run mypy --strict tests/test_b118_all_horizontal_block_energy_ladder.py
  PASS, no issues

UV_CACHE_DIR=/tmp/b118-v3-uv-cache uv run pytest -q tests/test_b118_all_horizontal_block_energy_ladder.py
  PASS, 33 tests

UV_CACHE_DIR=/tmp/b118-v3-uv-cache uv run pytest -q \
  tests/test_b114_anisotropic_vertical_portal.py \
  tests/test_b115_homogeneous_even_cutoff_ladder.py \
  tests/test_b117_all_horizontal_vertical_boundary_graph.py \
  tests/test_b118_all_horizontal_block_energy_ladder.py
  PASS, 92 tests
```

No repository file was modified by this final rereview.

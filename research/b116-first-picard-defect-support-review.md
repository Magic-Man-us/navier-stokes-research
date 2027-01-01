# B116 permanent packet: independent hostile review

Date: 2026-08-29

## Verdict

**GO. No actionable or proof-critical defect found.**

The permanent proof and executable agree on the bilinear orientation, exact
time-symbolic representation, sharp vertical support threshold, initial-time
cancellation, strict horizontal partition, and truth boundary. The focused
certificate replay and all established static gates pass on stable bytes.

This review was read-only. Reviewed hashes before and after verification:

```text
eac96beaf6cb8adc5c1e5d337240041ba5c3d78ceef5bcfdd9423d9494dbd266
proofs/b116-first-picard-defect-support.md

983b1d4bb77d29c5493b0e69dd880f835385a98f1a0ca9f381a21a0da13e370d
tests/test_b116_first_picard_defect_support.py
```

The executable source-locks the B116 proof first and nine permanent
predecessor/review records. The ordinary certificate build reads and hashes
all ten files before reconstruction.

## Identity orientation

B96 defines the symmetric Navier--Stokes bilinear map

```text
Q(v,w)=[B(v,w)+B(w,v)]/2,
B(v,w)=P[v cross curl(w)].
```

For a repeated argument, `Q(a,a)=B(a,a)`. With `a=H+D1`, bilinearity gives

```text
B(a,a)-B(H,H)
 =B(H,D1)+B(D1,H)+B(D1,D1)
 =Q(H,D1)+Q(D1,H)+Q(D1,D1).
```

The executable's `_bilinear(left,right)` places the curl on `right` and
computes `left cross curl(right)`, matching this convention. It constructs
the displayed expansion and `B(a,a)-B(H,H)` independently and requires their
exact symbolic difference to be empty. This is also consistent with B96's
error equation: the conventional residual of `a` is `-g`, while the equation
for `w=u-a` has prescribed forcing `+g`.

No missing factor `1/2`, doubled `D1-D1` term, or residual-sign reversal was
found.

## Exact symbolic representation

Every row is represented by an exact key

```text
(mode, rate, polynomial_degree)
<-> t^degree exp(-rate*t) * Gaussian-rational vector.
```

The D1 nonresonant identity is expanded with exact factors
`1/(mu-lambda)` and `-1/(mu-lambda)`. All 160 resonant raw groups are retained
as degree-one rows. Products correctly add rates and polynomial degrees.
Rows with equal keys are aggregated in Gaussian rationals before exact-zero
deletion.

For distinct positive integer rates, the exponential-polynomial families
`t^d exp(-r t)` are linearly independent. Therefore a retained symbolic row
is a nonzero analytic coefficient function, while its value may still vanish
at isolated times. The proof states precisely this distinction and does not
promote symbolic support to pointwise nonvanishing.

## Sharp vertical support and independent strictness check

The reconstructed `H` and `D1` supports lie in grades `-2,...,2`.
Bilinear mode addition therefore places every defect row in `|k_3|<=4`,
independently of coefficient cancellation. Hence, for the strict projection
`Q_M={|k_3|>M}`,

```text
Q_4 g=0,
Q_448292 g=0.
```

To challenge the claimed sharpness without relying only on the top-level
certificate boolean, the review separately restricted the exact symbolic H
and D1 fields to grade `+2` and rebuilt only

```text
B(H_2,D1_2)+B(D1_2,H_2)+B(D1_2,D1_2),
```

then repeated at grade `-2`. The independent slices contain:

```text
grade +4: 770 symbolic rows, 728 spatial modes
support SHA 9df26a2c23cf4f0eba9bf0bc9f604c5c373cdf518530098fab259d761916bc8d
row SHA     e53a0d0cdb0ba1a2be22fe2906cdf4eff8fcb9ab107ebf159d2b2dd731afe43d

grade -4: 770 symbolic rows, 728 spatial modes
support SHA c5c62e1d2d5220b08eefb7c47c5e0ee6d48a15779f0445304191ba5ce2184dcb
row SHA     156af29571833ee09ef0a580c02f2d668a5b8d519fbf81ad3b84020874560f95
```

Every positive slice row has the exact conjugate row in the negative slice.
Thus `Q_3 g` has exactly `1456` spatial modes and is not symbolically zero,
while `M=4` is the smallest cutoff supported by this calculation. The proof's
strict `>` convention is correct.

## Counts, invariants, and initial time

The full replay independently regenerates the locked 44-mode launch and all
630 nonzero D1 rate groups before constructing the ledgers. It reproduces the
six main exact support records and both horizontal pieces, including:

```text
H                         44 rows,     44 modes
D1                     1,092 rows,    622 modes
a=H+D1                 1,128 rows,    658 modes
cross                  22,348 rows,  7,478 modes
B(D1,D1)              227,010 rows, 48,114 modes
g                     246,460 rows, 48,828 modes
```

The executable checks exact Hermitian symmetry at every symbolic key,
row-wise transversality, mean-zero defect support, grade/degree partitions,
rate intervals, support digests, and row digests.

At `t=0`, only degree-zero rows survive. Exact aggregation gives

```text
D1(0)=0,
g(0)=0,
a(0)=U0.
```

Therefore the claimed initial mismatch `w(0)=0` is exact. Degree-one and
degree-two rows are not accidentally evaluated as one at the initial time.

## Strict horizontal split

The center maximum is exactly

```text
max |k_h|^2=2431226564 < 77910^2=6069968100,
```

so all 658 center modes are strictly low-horizontal. The defect split uses
the complementary conditions

```text
low:  |k_h|^2 <  77910^2,
high: |k_h|^2 >= 77910^2.
```

Exact reconstruction gives 245,652 low rows plus 808 high rows, equal to all
246,460 rows, and 48,508 low modes plus 320 high modes, equal to all 48,828
modes. The high rows are all degree one and occur at grades `+-1,+-2`; the
proof correctly labels this an analytic source ledger rather than a
pointwise lower bound. It does not claim the high-horizontal portal is closed.

## Pydantic and mutation boundary

The packet uses strict, frozen Pydantic-v2 models with forbidden extra fields.
The validator reconstructs the source ledger, all eight exact support
ledgers, the two initial digests, nonclaims, and a mathematical digest that is
also compared with an immutable expected digest.

The focused suite exercises proof locking, JSON round-trip/schema strictness,
the resonant branch, a missing raw-rate-group forgery, 13 top-level material
mutations, and a row-digest mutation for every one of the eight ledgers. A
forger cannot merely recompute the dependent digest because the validator also
requires the frozen expected mathematical digest.

The nonclaims remain synchronized: no base-shell norm, high-horizontal
forward/return or B109 memory bound, state-dependent `Q(w,w)` bound, B106
endpoint box, B95 entry, continuation, trajectory, or Clay claim.

## Verification

All packet hashes remained stable. Commands and bounded results:

```text
PYTHONDONTWRITEBYTECODE=1 /usr/bin/time -v \
  .venv/bin/python -m pytest -q \
  tests/test_b116_first_picard_defect_support.py
# 25 passed in 84.34s
# elapsed 84.59s, maximum RSS 1,423,212 KiB, swaps 0

.venv/bin/ruff check tests/test_b116_first_picard_defect_support.py
# All checks passed

.venv/bin/ruff format --check tests/test_b116_first_picard_defect_support.py
# 1 file already formatted

PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m py_compile \
  tests/test_b116_first_picard_defect_support.py

PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m mypy --strict src tests
# Success: no issues found in 166 source files

git diff --check
```

A noncanonical targeted mypy invocation reported the repository's
package-discovery/stub complaint in an imported pre-existing test module. The
established whole-tree command above passes and is the authoritative typing
gate.

## Final scope

B116 proves the support and initial-mismatch facts for the prescribed exact
first-Picard defect only. It supplies no size estimate for that defect, no
state-dependent nonlinear support theorem, no tail input or trajectory, and
no continuation/global/Clay conclusion.

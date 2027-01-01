# B106 intermediate handoff frontier: final hostile review

Date: 2026-08-29

## Verdict

**ACCEPT. No actionable findings.**

The B106 finite-center caps, B95 reductions, rational witnesses, and theorem
boundaries reconstruct from the locked permanent B96 chain.  The directed
Decimal path never converts through binary floating point, the total-versus-
remainder `R` bookkeeping is correct, and the optimization over the B95
bootstrap parameter is used only to select fixed rational witnesses.  The
formal `c7` values remain explicitly non-trajectory diagnostics.

This verdict accepts B106's stated narrow result: two rigorous enclosures of
the **finite first-Picard center** and conditional implications from unproved
complete-remainder boxes.  It is not acceptance of a trajectory enclosure,
B95 entry, continuation of B56, arbitrary-data regularity, or a Clay claim.

Frozen pre-promotion reviewed bytes:

```text
/tmp/b106_intermediate_handoff_frontier.md
2a37206182b7f99a973c04ff81c5476a5b73d3c86aae8ef21fbdd0d150ef71de

/tmp/test_b106_intermediate_handoff_frontier.py
9422268b8081788a7013b8093e04b253cfc7a1a3ae624e92b03c8156a506f304
```

The promoted stable bytes are:

```text
proofs/b106-intermediate-handoff-frontier.md
22630efb5c5fc3ac0f34eb5bb189bbd70fa8b0205f4c099420f3a42cca7ad8ea

tests/test_b106_intermediate_handoff_frontier.py
994a882d079f81a5706fb2ee5ce4a4a1badcf116af1a5bfc1ac699eb77fbb5c6
```

The permanent test differs from the reviewed candidate only by the B106 proof
source lock and the corresponding source-test name.  The proof differs only
in permanent-path and provenance wording.  The mathematics and frozen
directed payloads are unchanged.

## Findings

No actionable findings.

## 1. Permanent provenance reconstruction

All eleven upstream source locks in the B106 test agree with the current
repository bytes.  The promoted executable additionally locks the B106 proof
at the digest above:

```text
proofs/b56-attenuated-two-scale-launch.md
  6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097
tests/test_b56_attenuated_two_scale_launch.py
  18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d
tests/test_finite_support_clean_edge_obstruction.py
  a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346
proofs/b92-decreasing-radius-first-slab.md
  910b8052c73128061fdba11d895b20b4ac672bfc4d5012a62db38c6d2bb7160e
tests/test_b92_decreasing_radius_first_slab.py
  47cfb2d152d07e232baaef34a72c3602e1f34de8818e18048ab9fa7678400195
proofs/b95-lattice-shear-wiener-basin.md
  29f3699eeb3b5ed89a5e3bdf3836c1b9e6fa7ef4c6f74356139728cbf270f66e
tests/test_b95_lattice_shear_wiener_basin.py
  7f62fca360d6db6dfe4e2f9431525723378584d72330afda350c0c8cfcdebb04
research/b95-final-certificate-review.md
  014a924745cd8a9cf0f71142769a7f582dec4aeeb0d1fe52cbcbb08e1036f6d8
proofs/b96-first-picard-entry-frontier.md
  c0a6c1efa181a70fa6c168599bdfb730e2a7cff418cb257a9a35339c9a4551d4
tests/test_b96_first_picard_entry_frontier.py
  08e9c633b140c68562ee92917704e7bd474fe273b36f8fd630bd8df2b0a8120b
research/b96-final-certificate-review.md
  d9904f795c83dffe73ce045ed6cb951c5289d0c407215cd456ce17a93994a62a
```

The imported B96 reconstruction again gives:

```text
launch support                 44
launch digest                  090b36e0739f...b729df7bcf7e4
nonzero rate groups            630
rate-group digest              fac1916d497e...ff4bda184a0ed
D1 horizontal-mean groups      0
```

The last row is decisive for the `A,D` assertions: `D1` has no shear output,
so `A(H+D1)=A(H)` and `D(H+D1)=D(H)` exactly.  No `D1` contribution has been
silently dropped from `R`; every nonzero rate group is included in the
directed triangle sum.

## 2. Directed Decimal arithmetic

The proof path is outward:

1. `T35=7/20000000` and `T4=1/2500000` have exact terminating Decimal
   representations.
2. Every coefficient norm is first replaced by B96's exact rational upward
   square-root ceiling with denominator `10^12`.
3. The exponential arguments are exact at these two times.  The largest
   integer-rate products need far fewer than the ambient 28 significant
   digits.
4. `Context.exp` is evaluated at 90 digits with nearest-even rounding and then
   widened by one adjacent representable Decimal on both sides.
5. Nonresonant factors use the slow upper exponential minus the fast lower
   exponential and upward division by a positive integer gap.  Resonant
   factors use an upward product.
6. Every magnitude product and nonnegative accumulation uses the explicit
   90-digit `ROUND_CEILING` context, including the final
   `R(H)^+ + R(D1)^+`.

`Fraction(Decimal)` is safe here: Python converts the finite Decimal exactly
to its integer-over-power-of-ten rational value.  The test never routes a
proof-critical Decimal through `float`.  Therefore the subsequent cap and
margin comparisons are exact rational comparisons of already-outward values.

As an independent diagnostic, I rebuilt the same rational coefficient
ceilings and evaluated all exponentials, Duhamel factors, products, and sums
in a separate 160-digit nearest-even context.  Every frozen 90-digit directed
value lay above that replay.  The directed-minus-160-digit differences were:

```text
T35 A(H)   8.735781174902415522416069802e-90
T35 D(H)   1.457383122585543725271145853e-89
T35 R(H)   3.224179590881064259590217087e-90
T35 R(D1)  1.630211041571676948462084993e-88
T35 R(c)   1.664452837480487591057987164e-88

T4  A(H)   2.167613164077328019476453459e-89
T4  D(H)   2.026636034503854024812068179e-89
T4  R(H)   3.127760904829101365461907544e-91
T4  R(D1)  1.416411740170823780745249939e-88
T4  R(c)   1.423139501075652882110711846e-88
```

That comparison is corroboration rather than the outward proof; the proof is
the correctly rounded-and-widened 90-digit construction itself.

The six strict finite-center comparisons and payload digests reconstruct:

```text
T35:
  A(c)<22/9
  D(c)<26/9
  R(c)<13/25
  13/25-R(c)^+
    =0.004700527906046783115234435284726146396288946289248211700885...
  digest 8c5e896b823f08512904328cd78d018421337205d5d56dedc305ca81c99db146

T4:
  A(c)<22/9
  D(c)<26/9
  R(c)<7/50
  7/50-R(c)^+
    =0.002226308022177262411493131242365684609301926440432948791071...
  digest 12fcb9f7b77b232fd2b00cc75db89f12596fae58f6f0374557298a64ad5fab10
```

The test also establishes that ambient 28-digit addition of the two `R`
terms differs from the frozen upward 90-digit center value.  Thus a shortened
default-context aggregation cannot accidentally satisfy the frozen ledger.

## 3. B95 formula and parameter witness

Expanding B95's exact gate gives

```text
G(c)=c+(A+R)/23+2D/2197+q R^2/c,

q=1/23^2+8/2197
 =1/529+8/2197
 =6429/1162213.                                           (1)
```

The independent Fraction replay reproduced (1).  For fixed nonnegative
`A,D,R` and positive `c`, the gate is increasing in every endpoint quantity.
For `R>0`, its variable part is strictly convex:

```text
d/dc [c+qR^2/c]  =1-qR^2/c^2,
d2/dc2            =2qR^2/c^3>0,
c_*=R sqrt(q).                                             (2)
```

The B106 rational choices `3/10`, `1/3`, and `29/100` are fixed admissible
witnesses near (2), not asserted exact minimizers.  Indeed `6429` and
`1162213` are not perfect squares, so the displayed real optimum is not being
silently identified with one of those rationals.  Each theorem row is proved
by direct exact substitution at its stated rational `c`; no optimization
result is needed after that substitution.

Independent exact margins for every distinct row are:

```text
original T35 large-AD       89145349/3486639000
original T35 small-AD      544831877/11622130000
original T4 large-AD        42695749/871659750
original T4 small-AD       283764173/11622130000
balanced large-AD               699973/34866390
balanced small-AD              1308789/58110650
aggressive large-AD        18798071/10111253100
aggressive small-AD                 15829/4648852
```

All are strictly positive.  The balanced rows repeat one total-state corner
at both times, so their duplicate margins are correctly identical.

## 4. Center versus remainder bookkeeping

Every table adds the **center `R` cap** to a separately stated **complete
remainder `R(w)` cap**.  The sums reconstruct exactly:

```text
original:
  13/25+13/4 =377/100       13/25+15/4 =427/100
   7/50+ 7/2 =91/25          7/50+17/4 =439/100

balanced:
  13/25+82/25 =19/5          7/50+183/50 =19/5
  13/25+97/25 =22/5          7/50+213/50 =22/5

aggressive remainder caps obtained from the total target:
  39/10-13/25 =169/50       39/10-7/50 =94/25
    9/2-13/25 =199/50         9/2-7/50 =109/25.
```

The balanced `R(w)` caps exceed their corresponding original caps by exactly
`3/100`, `13/100`, `4/25`, and `1/100`, as claimed.  No row treats a total
`R(u)` target as if it were an error-only target.

Because the center cap is strict and the error cap is non-strict,
subadditivity puts the total endpoint below the displayed rational corner.
The positive gate margin at that corner is therefore sufficient.  The
antecedent still requires `A(w),D(w),R(w)` for the complete infinite remainder;
the test and report never replace it by a retained-grid quantity.

## 5. Formal `c7` boundary

B106 reconstructs only the exact formal value

```text
F7(t)=2 C t^7
```

for the targeted Hermitian pair from B96.  The exact fraction digests at
`T35` and `T4` match:

```text
8967cb0b023cc72cacafc0d8888a16a9d0c293c7ad879bea1a5a0e5f9925d77f
1017e238c8ef0688c170307bd7fe573d11f76b86527f8a7c486fcb134594ff45
```

The report states in its verdict, diagnostic section, and final nonclaim list
that there is no Taylor convergence radius, Taylor remainder, actual
primitive-shell bound, or evidence for or against B95 entry.  The executable
also locks B96's literal `False` convergence/remainder field and its explicit
nonclaim.  The decimal displays `0.0633...` and `0.1612...` are therefore not
promoted beyond their exact formal meaning.

## 6. Hostile mutations

The independent probe rejected all six targeted mutations:

1. a forged permanent source digest;
2. conversion of the frozen center value through binary64 before rebuilding a
   Decimal;
3. downward rather than upward final `R` aggregation;
4. a total-state `R` corner inconsistent with center-plus-remainder;
5. changing `6429/1162213` by one numerator unit; and
6. removing B96's formal-Taylor nonclaim.

Probe artifact:

```text
/tmp/b106_hostile_probe.py
f21182082abf6a462e8fe6b4368a1897cf3e45752bcb7d544d3ad1ca08aaff32
```

Final probe: exit `0`; `6/6` mutations rejected; wall `0.75 s`; maximum RSS
`94,240 KiB`; zero swaps.  Focused Ruff and formatting checks passed.

## 7. Verification

Commands and outcomes:

```text
PYTHONDONTWRITEBYTECODE=1 /usr/bin/time -v .venv/bin/python -m pytest -q \
  tests/test_b106_intermediate_handoff_frontier.py

  16 passed in 0.57s
  exit 0; wall 1.03s; max RSS 102,920 KiB; swaps 0

.venv/bin/ruff check tests/test_b106_intermediate_handoff_frontier.py
  All checks passed!

.venv/bin/ruff format --check tests/test_b106_intermediate_handoff_frontier.py
  1 file already formatted

PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m py_compile \
  tests/test_b106_intermediate_handoff_frontier.py
  exit 0

PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q \
  tests/test_b92_decreasing_radius_first_slab.py \
  tests/test_b93_positive_terminal_radius_two_slab.py \
  tests/test_b95_lattice_shear_wiener_basin.py \
  tests/test_b96_first_picard_entry_frontier.py \
  tests/test_b106_intermediate_handoff_frontier.py
  41 passed in 8.19s

.venv/bin/mypy --no-incremental --cache-dir=/tmp/ns-mypy-b106 src tests
  Success: no issues found in 160 source files
```

The pre-promotion hostile verification was focused on the frozen B106
candidate and its transitive B96 reconstruction.  Promotion changed only the
path/provenance bytes described above.  Focused and locked-chain permanent
replays, Ruff check/format, and canonical mypy all passed.

## Final truth boundary

B106 proves directed upper enclosures for the finite 658-mode first-Picard
center at two declared times and proves that each listed complete-remainder
box would imply a strict B95 handoff.  It does not prove the antecedent of any
box, existence of the B56 solution through either time, an infinite-tail
trajectory enclosure, actual B95 entry, global continuation for the B56
datum, Taylor convergence, or any general/Clay result.

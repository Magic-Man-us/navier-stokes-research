# B105 validated strain-grid lemma: accepted hostile review and permanent replay

Date: 2026-08-29

## Verdict

**ACCEPT. No actionable findings.**

The accepted scratch source, report, and exact wrapper reconstruct the claimed
bounded lemma on the observed x86-64 GNU/Linux environment.  Independent rational
arithmetic reproduced the Machin enclosure, the complete root recurrence, the
fixed-point coefficient table and error radius, the signed-`__int128` bound,
the continuum interpolation, and the exact `K=77910` margin.  Independently
rebuilt release and generic UBSan binaries reproduce the frozen binary hashes
and both full `4096^2` scans pass with zero swap.

The `long double` proof is appropriately conditional on a tightly gated
runtime: radix two, 64 significand bits, IEC-559 behavior, round-to-nearest,
the frozen compiler operation sequence and the accepted scratch binaries.  A
deliberately rebuilt 53-bit `long double` binary is rejected before the scan.
The permanent replay strengthens provenance: it compiles both proof-bearing
binaries from the permanent source in a fresh pytest temporary directory and
does not load the scratch binaries.  The result
is not portable evidence for an unexamined compiler, floating format,
operation sequence, or runtime.

The accepted statement remains narrow: an exact grid cap, its continuum
interpolation, and one frozen high-horizontal-frequency coercive margin.  It
does not close the finite transition band, any Schur complement, a
time-dependent evolution, B95 entry, continuation, global regularity, or a
Clay claim.

## Accepted scratch bytes and permanent locks

```text
/tmp/b105_validated_strain_grid_lemma.md
e20fed900798ed11ec773d372830731b17ada06b17c9eb9f347bb1a283d6dfb2

/tmp/b105_validated_strain_grid.cpp
bf05e0ba15571b71771ca20fc273327a1f6ca56becb414853c371b9de70c7c62

/tmp/b105_validated_strain_grid_certificate.py
07ec9006e2f410c48f2d747e1b6fd67cb79169762910d7439997df793a431bfa
```

All three hashes matched before compilation and again before the independent
hostile reconstruction.

The accepted scratch review and hostile probe are frozen as historical
provenance:

```text
/tmp/b105_final_hostile_review.md
2c97a77aaf4c40439ca0cf9f2a7026572c3ab80057883bb6294c7e1880a70556

/tmp/b105_hostile_probe.py
5bda1452afd9035b92b31fefcfc98cf26ec131e4eec3ab3ea3cc7acc573b1ee8
```

The permanent theorem packet locks:

```text
proofs/b105-validated-strain-grid-lemma.md
1f3373bb46247d8fc0a4564eb9e4fd0fb1911a9fb6173eb8872bab6e8b49491e

research/b105-validated-strain-grid.cpp
bf05e0ba15571b71771ca20fc273327a1f6ca56becb414853c371b9de70c7c62

tests/test_b105_validated_strain_grid.py
94d2056a1b915094c56c0233ae0e4fc9bea731cb2d22e458304203da2171be3d
```

The permanent C++ source is byte-for-byte identical to the accepted scratch
source.  The proof differs from the accepted scratch report only by permanent
paths, explicit accepted-scratch provenance, and fresh-build replay semantics.

## Findings

No actionable findings.

## 1. Permanent-source and coefficient provenance

The wrapper's four permanent source locks match current repository bytes:

```text
proofs/b56-attenuated-two-scale-launch.md
6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097

tests/test_b56_attenuated_two_scale_launch.py
18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d

tests/test_finite_support_clean_edge_obstruction.py
a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346

tests/b46_fixed_center_p6_generator.py
e7259df9b8e9865194d57656690e785e8ae3453aa5c07c166eb4a53df3cffdd9
```

The independent reconstruction recovered:

```text
launch support              44
launch digest
090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4
planar support              40
Hermitian pairs             20
nonzero strain rows         50
exact row SHA-256
bdbe6477cfe8c4e5f0a4585f3ce9c4f9fdc6821dcd94b485efd56e4074978b00
fixed coefficient FNV-1a   9069298617245564568.
```

For one representative of each Hermitian pair, the exact Fourier strain
coefficient is

```text
S_p=(i/2)(p tensor u_p+u_p tensor p).
```

The planar coefficients make each stored component purely real or purely
imaginary.  Pairing `p` and `-p` therefore gives a single cosine multiplier
`2 Re(S_p)` or sine multiplier `-2 Im(S_p)`.  The wrapper reconstructs
those multipliers from the exact B56 field before checking the embedded C++
table.  No floating coefficient is accepted on trust.

## 2. Machin and primitive-root enclosures

Let

```text
alpha=4 atan(1/5)-atan(1/239).
```

Exact tangent addition gives `tan(alpha)=1`.  The alternating rational
arctangent bounds place `0<alpha<1`, selecting the principal branch and
hence `alpha=pi/4`.  Forty terms for `atan(1/5)` and fourteen for
`atan(1/239)`, followed by seven-term directed sine and cosine bounds at
`theta=pi/2048`, independently give

```text
2^62 cos(theta) in
[4611680592556051597,4611680592556051598]

2^62 sin(theta) in
[7074234977634093,7074234977634094].
```

Because `theta=2pi/4096`, this is the required primitive root.  Every
recurrence product is an exact signed-integer product followed by floor or
ceiling division by `2^62`.  The separate reconstruction reproduced

```text
maximum integer radius      564096
table FNV-1a                8765787518845433688
terminal cosine
[4611686018426823970,4611686018427952140]
terminal sine               [-564172,564019].
```

The terminal intervals contain `(2^62,0)`.  Interval induction therefore
encloses every exact root power used by the scan; the terminal check is
corroboration rather than a substitute for that induction.

## 3. Coefficient rounding and exact accumulator bound

Each exact pair multiplier is rounded to the nearest multiple of `2^-24`.
The exact reconstruction excludes every half-integer tie.  For component
`r`, the pointwise error is bounded by

```text
sum_p |m_p-round(m_p)| +
  2^-24 sum_p |round(m_p)| (564096/2^62).
```

Taking the maximum over the five stored entries gives exactly

```text
rho =
3004568575707574306755038260296801697
------------------------------------------------
3608073519418384579824932256189423550464
<1/1000.
```

The omitted sixth entry is exactly `S33=0` because every planar derivative
has `p3=0`.  A symmetric row has at most three error entries, so

```text
||S_exact-S_mid||op <= 3 rho <3/1000<1.
```

The factor three is necessary: the symmetric matrix with all entries equal to
`rho` has operator norm `3rho`.  The hostile probe rejects deleting this
row-sum factor.

The maximum sum of absolute rounded coefficients in one stored component is

```text
114201714865156354.
```

Multiplication by the conservative trigonometric magnitude
`2^62+564096` has bit length `119`, strictly below the signed
`__int128` magnitude limit.  The diagonal threshold shifted by `86` bits
and its subtraction from the strain remain below 128 bits as well.  Both
release and UBSan scans exercise every accumulator.

## 4. Long-double conversion and Sylvester envelopes

The exact midpoint matrix is tested through

```text
B=(5897600839 I-S_mid)/2^34.
```

Every exact numerator is split into high and low 64-bit limbs.  On the gated
64-significand-bit platform each limb and each power-of-two shift is exact;
only the limb addition rounds.  Since the normalized entries are bounded
well below one, its absolute error is at most

```text
u=2^-64.
```

The observed maximum converted entry is
`0.600793227996163541353`, leaving a large margin to the source's
`|h|<1` gate.

For the exact normalized entries `x` and converted values `h=x+e`:

1. `d1` changes by at most `u`, strictly inside `2u`.
2. Each of the two quadratic monomials changes by less than `3u` under
   input conversion.  Product and subtraction rounding add less than another
   `6u`, so the total is below `12u<64u`.
3. The five cubic monomials have total coefficient weight six.  Input
   conversion costs less than `42u`; the frozen multiplication
   parenthesization and four additions/subtractions keep the full bound below
   `128u<2048u`.

These bounds are absolute and remain valid under cancellation.  They do not
use an eigensolver or a heuristic relative residual.

The rebuilt scans reproduce:

```text
minimum d1       0.0857778716828222332385  >2u
minimum d2       1.6354456714251391935e-6 >64u
minimum d3       5.69181635247980721032e-11>2048u
maximum |h|      0.600793227996163541353   <1
minimum-d3 index (1124,537).
```

Therefore all exact leading principal minors of `B` are positive at every
grid point.  Sylvester's criterion gives
`5897600839 I-S_mid>0`.  The exact error bridge then gives

```text
5897600840 I-S_exact
 =(5897600839 I-S_mid)+(I-E)>0
```

because `||E||op<1).  Thus the requested grid inequality is strict.

## 5. Continuum interpolation and cutoff

For a planar divergence-free mode,

```text
||S_p||op=|p_h| |u_p|/2.
```

The exact transformed lattice coordinates `(a,b)` satisfy
`p_h=a(-46,9)+b(9,46)`.  Summing both members of every Hermitian pair and
using a rational upward square-root ceiling with denominator `10^12`
independently gives

```text
H2 =
1156707567074634822981511/2000000000.
```

At a maximizer, fix a unit top eigenvector and apply scalar Taylor expansion
to `v^T S(y)v`.  The nearest grid point is within `pi/4096` in each
transformed coordinate, and

```text
(a delta_1+b delta_2)^2
 <=(|a|+|b|)^2 (pi/4096)^2.
```

The factor `1/2` in Taylor's theorem and the exact elementary inequality
`pi^2<10` give the increment `5H2/4096^2`.  Hence

```text
sup_y lambda_max(S(y))
 <5897600840+5H2/4096^2
 =40734836836859210822981511/6710886400000000.
```

Exact subtraction reproduces

```text
77910^2+2-continuum_cap
 =29547286401977018489/6710886400000000
 >0,

77909^2+2-continuum_cap<0.
```

Thus `77910` is the smallest integer cutoff delivered by this particular
continuum cap.  This does not prove that a different argument cannot lower
the cutoff.

## 6. Builds, full replays, and hostile mutations

Compiler and runtime:

```text
g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
x86_64 GNU/Linux
glibc 2.39
```

The exact documented release build, including strong warnings,
`-fno-fast-math`, `-ffp-contract=off`, and `-frounding-math`, rebuilt
byte-for-byte:

```text
b5c0767c3e8a476e11ea3d09130187b41bbef91fa32fc27bfd10ffe3fad171b6.
```

Build resource record:

```text
exit 0; wall 0.73 s; maximum RSS 184,336 KiB; swaps 0.
```

The report says that the UBSan build uses the same warning and floating flags;
it does not claim `-march=native`.  Rebuilding generically with
`-O1 -g -fsanitize=undefined -fno-sanitize-recover=undefined` reproduces the
frozen UBSan binary exactly:

```text
fbf3a809f7a8633329a615698a831cc717060b42dbb0aaa83a085f568bdae6be.
```

Build resource record:

```text
exit 0; wall 0.73 s; maximum RSS 211,480 KiB; swaps 0.
```

Adding `-march=native` to the debug build changes its DWARF producer and
binary hash, as expected; it is not the frozen UBSan artifact.

Independent full scans:

```text
release: exit 0; wall 0.41 s; maximum RSS 4,412 KiB; swaps 0
UBSan:   exit 0; wall 0.60 s; maximum RSS 4,844 KiB; swaps 0.
```

UBSan emitted no diagnostic.  Both scans returned the same minima, digests,
mutation flags, and `terminal=GridPass`.

The full exact wrapper replay returned
`terminal=CertificatePass,status=accepted`:

```text
exit 0
wall 0.46 s
maximum RSS 64,744 KiB
swaps 0.
```

Ruff check, Ruff format-check, and Python compilation passed for the frozen
wrapper.

Independent hostile probe:

```text
/tmp/b105_hostile_probe.py
SHA-256
5bda1452afd9035b92b31fefcfc98cf26ec131e4eec3ab3ea3cc7acc573b1ee8
```

It rebuilt the complete rational chain in a separate process and rejected
seven mutations:

1. shortening the Machin series enough to alter the root enclosure;
2. changing one root-table midpoint;
3. changing one fixed coefficient;
4. reducing the frozen recurrence-radius ledger by one;
5. replacing the valid `pi^2<10` step by the false `pi^2<9`;
6. promoting the negative `K=77909` margin; and
7. dropping the factor three in the symmetric row-sum error bound.

Probe result:

```text
exit 0; wall 0.52 s; maximum RSS 64,196 KiB; swaps 0.
```

Ruff check and format-check passed for the final probe bytes.

The frozen C++ scan independently rejects its four built-in mutations:
lowered cap, changed coefficient, forced grid threshold crossing, and changed
root table.  Finally, a source-identical build with
`-mlong-double-64` exits `1` before scanning with

```text
terminal=Failure reason=the required binary64-mantissa extended format is absent
```

so the principal floating-format portability mutation is fail-closed.

All compilation and execution stayed far below the assigned 30-minute,
24-GiB, and zero-swap limits.

## 7. Portability and trust boundary

The proof-bearing rational construction is portable Python integer/fraction
arithmetic once its interpreter and locked sources are trusted.  The C++
Sylvester scan is intentionally narrower.

What the executable checks at runtime:

- binary radix two;
- exactly 64 `long double` significand bits;
- IEC-559 behavior;
- round-to-nearest in the standalone process;
- `|h|<1` at every grid point;
- every minor exceeds its explicit error envelope;
- 24-GiB address-space and 1,800-second wall caps; and
- zero process swap before and after the scan.

What the accepted hostile run froze externally:

- source, release-binary, and UBSan-binary hashes;
- GCC version and the exact compilation flags used for reproduction;
- coefficient and root-table digests; and
- the complete keyed scan output checked by the wrapper.

The executable is dynamically linked and necessarily trusts the observed
compiler, processor, standard library, glibc, and OpenMP runtime to implement
their specified arithmetic and threading semantics.  On this standalone
POSIX run, worker threads inherit the checked floating environment; scheduling
does not change any point's fixed parenthesization, and the final operation is
only a minimum/maximum selection.  A different runtime or architecture must
rebuild and rerun all gates.  The exact binary hash is not by itself a
universal environment certificate.

The B105 report's explicit nonportability statement is therefore accurate.
No result should be transferred to binary64 `long double`, a compiler using
different reassociation/contraction, or an altered operation sequence.

## Final truth boundary

B105 proves, on the observed gated environment and frozen sources:

1. the strict exact `4096^2` grid cap `5897600840`;
2. the exact continuum upper enclosure
   `40734836836859210822981511/6710886400000000`; and
3. the positive frozen-tail margin for `K=77910`.

It proves no B99 transition-band closure, Schur estimate, evolving planar
base, nonlinear remainder bound, B95 entry, continuation, arbitrary-data
regularity theorem, or Clay result.

## Permanent replay

The promoted pytest certificate independently reconstructs all exact launch,
root, recurrence, coefficient, radius, accumulator, interpolation, and cutoff
facts.  It compiles the permanent C++ source three times: the locked release
configuration, the generic UBSan configuration, and the
`-mlong-double-64` portability mutation.  Both full proof scans pass with
identical keyed mathematical output, all four built-in C++ mutations reject,
and the portability executable fails before scanning with the required
format-gate message.  Twenty-two synchronized Pydantic backend forgeries and
three source/build-ledger forgeries reject.

The focused permanent replay passed `31` tests in `2.60 s`, with `211036 KiB`
maximum process-tree RSS and zero swap under `/usr/bin/time -v`.  The compiled
executables are temporary test artifacts and are neither committed nor used as
portable proof objects.

The locked B92/B93/B95/B96/B106/B107/B105 chain passed `78` tests in
`101.83 s`.  Focused Ruff check/format, Python compilation, canonical mypy
across `162` source files, and `git diff --check` passed.

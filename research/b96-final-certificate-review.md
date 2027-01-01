# B96 final certificate review

Date: 2026-08-29

## Verdict

**ACCEPT. No actionable findings.**

The frozen B96 proof and executable certificate are internally consistent, reconstruct their
permanent upstream sources, and preserve the claimed truth boundary. The promoted result is a
finite first-Picard frontier: it proves directed center enclosures, conditional B95 endpoint
reductions, the lattice `H2` embedding, and the primitive-shell Taylor statements. It does not
prove a full remainder bound, B56 entry into B95, or continuation of the B56 trajectory.

The planar timestep-failure report is also accepted at its stated diagnostic scope. Its static
provenance was replayed, while its live-run chronology remains supplied evidence without an
immutable raw log. The report says exactly that and promotes no numerical trajectory theorem.

## Frozen review objects

The reviewed bytes are:

```text
proofs/b96-first-picard-entry-frontier.md
  c0a6c1efa181a70fa6c168599bdfb730e2a7cff418cb257a9a35339c9a4551d4

tests/test_b96_first_picard_entry_frontier.py
  08e9c633b140c68562ee92917704e7bd474fe273b36f8fd630bd8df2b0a8120b

research/b96-planar-candidate-timestep-failure.md
  7520b402b51527b4a3c5ecf85eb34ecdd19b67e656a2ccd10584d3d5e6c538b6
```

The repository `HEAD` is the proof's declared sealed B95 commit:

```text
4748f1bd8a40e99087531cd669a3f7d10abf2e45
```

## 1. Permanent source locks

Direct SHA-256 replay matched every permanent input frozen by B96:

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
```

The B96 constructor does more than compare these strings. It reconstructs the B56, B92, and B95
Pydantic certificates from the locked modules, reconstructs the 44-mode B56 field, and regenerates
all 630 nonzero rate groups. The regenerated counts are `630/622/658/654`, the field and rate-group
digests match, and no first-Duhamel rate group has a horizontal-mean output.

The `/tmp` scout hashes in the proof are correctly labeled historical provenance only. No promoted
theorem reads them.

## 2. Directed `T3` and `T6` center enclosures

The Decimal path was reviewed operation by operation.

1. Times are exact terminating rationals. The largest reconstructed output and input rates are
   `2431226564` and `1448042700`; multiplying either by `T3` or `T6` terminates exactly within the
   ambient 28-digit context before the 90-digit exponential call.
2. `Context.exp` is evaluated with precision 90 and round-to-nearest-even, then widened with both
   adjacent representable Decimal values.
3. For a nonresonant Duhamel factor, the code takes the upper slow exponential minus the lower fast
   exponential and divides upward by the positive exact rate gap. For each of the 160 resonant
   groups, it multiplies exact time by the exponential upper endpoint.
4. Each exact Gaussian-rational vector norm is bounded by a rational square-root ceiling with
   denominator `10^12`, then converted upward to Decimal. All subsequent products and sums are
   nonnegative and use `ROUND_CEILING`.
5. Exact forcing terms sharing one output mode and one input rate are aggregated before a norm is
   taken. `R(H+D1)` is then bounded by the explicit triangle sum `R(H)+R(D1)`; no cancellation
   between heat and Duhamel terms is assumed.

A separate 180-digit Decimal evaluation used exact rational vector squares and direct Decimal
square roots instead of the certificate's rational square-root ceilings. Every promoted upper
endpoint was above that independent evaluation. The smallest observed positive upper differences
were approximately `6.17e-23` at `T3` and `6.50e-33` at `T6`; the center-`R` differences were
approximately `3.07e-18` and `1.24e-27`, respectively. This crosscheck is diagnostic support; the
proof-bearing outwardness is the directed construction above.

The recomputed enclosures and canonical digests match:

```text
T3 center R upper
  2.33622558780251286136172379359379097401594608612198223021966290051938635094809546001504658
T3 digest
  e3b9357d257bd9b0927e6c4bbc3bb618bc8fd49aaff2fa061e7d96a61ff2a701

T6 center R upper
  8.75821331762165168777965527948005226987614946137422495508408602642098874164680394654229779e-8
T6 digest
  c7bf2a6e40d513bc24d940522969b9fc6972b4edf74eefd1dd82301082c9b9df
```

Thus the simple `T3` caps `5/2,3,12/5` and the `T6` center cap `R(c)<10^-6` are outward and strict.
They concern the 658-mode first-Picard center only.

## 3. B95 endpoint arithmetic

The general B95 gate was read from the locked B95 theorem and recomputed independently. At
`c_B95=1/2`, substituting

```text
A<=49/9,
D<=116/9,
R<=3000001/1000000
```

gives

```text
gate left
  1705756941518519287/1743319500000000000

strict margin
  37562558481480713/1743319500000000000 > 0.
```

No factor is missing: the two quadratic charges are `R^2/(23c)` in the `A` bracket and `4R^2/c`
in the `D` bracket, with outer factors `1/23` and `2/2197`.

The optional `E1<=8` reduction was also replayed using

```text
A(w)<=8,
D(w)<=8,
R(w)<=8/46,
```

and has the stated exact margin

```text
25900537104833297177/922216015500000000000 > 0.
```

At `T3`, the remainder box `1/2,1,8/5` combines with the strict center caps to give the simple
`A<3,D<4,R<4` B95 box. At `T6`, the larger `3,10,3` remainder box passes only through the exact
general gate above. Both conclusions remain expressly conditional on a complete lattice-supported
remainder enclosure.

## 4. `H2` lattice embedding

For `k=a b1+b b2+m b3`, the reviewed metric is

```text
|k|^2=2197(a^2+b^2)+m^2.
```

Cauchy--Schwarz on the complete non-horizontal lattice gives the stated constant. The one-dimensional
vertical sum obeys

```text
sum_m (C+m^2)^-2 <= C^-2 + pi/(2 C^(3/2)),
```

and the `8j` horizontal-shell count produces

```text
C_Gamma^2
 <=12/2197^2 + 176/(7*2197*46)
  =195268/777116249.
```

Independent exact arithmetic gives

```text
1/63^2 - 195268/777116249
  =299651/440624913183 > 0.
```

Therefore `R(f)<||f||_H2/63` is strict. The `504/5` and `189` thresholds land exactly at `8/5`
and `3` after division by 63, so the strict embedding supplies the required strict endpoint bounds.
For the optional simple `T6` box,

```text
4 - 251/63 - 1/1000000 = 999937/63000000 > 0,
```

which leaves room for the directed center. The proof consistently applies this embedding only to
the non-horizontal remainder and separately retains the shear `A,D` requirements.

## 5. Primitive words and the targeted `c7` recurrence

The inverse lattice transform and 40-atom table were reconstructed exactly. Meet-in-the-middle
enumeration returns no primitive target representation at lengths one through seven and returns
`(2,2,0,0)` at length eight in the target order `(0,1),(0,-1),(1,0),(-1,0)`. The raw length-four
pair counts are `(52,52,0,0)` before multiset deduplication. The atom and word-table digests match
the proof.

The recurrence was checked for its combinatorial factor. For a word of length `n`, it sums the
unsymmetrized rotational bilinear map over every proper multiset split and divides by `n-1`.
Complementary splits supply the two terms of the symmetric `Q`; when both halves are the same
multiset, the single unsymmetrized term is already `Q(v,v)`. Thus there is neither a missing factor
of two nor an extra one.

The executable supplies two independent internal checks:

- the entire degree-two targeted recurrence equals the direct exact planar nonlinearity; and
- every length-eight witness agrees with a labeled-leaf recurrence after division by repeated-leaf
  factorials.

The four length-eight witnesses were replayed individually. For each accessible sign, one witness
vanishes and the other is the recorded purely vertical real coefficient. Their sum gives the exact
Hermitian pair at `(9,46,0)` and `(-9,-46,0)`, with field digest

```text
92edd56dfd4265e1135873a141be0d2fae85caa3ce176240a4b6a0bc169f3be3.
```

The word obstruction is used only for horizontal support. Viscosity does not change a mode, and a
nonzero vertical index requires a shear leaf, leaving at most seven planar leaves at the first
eight-leaf contribution. This justifies absence of the entire primitive horizontal shell through
`c6` and isolates the targeted `c7` pair without claiming construction of the full `c5`, `c6`, or
`c7` fields.

Independent rational evaluation of `2 C t^7` gives

```text
T3: 0.02152864486201705470814003085221081515656835090028...
T6: 98.439162606387995921993739607731207848963652950542...
```

These match the displayed diagnostics. The proof labels them formal-coefficient evaluations only
and does not infer Taylor convergence, an actual endpoint bound, or the sign of the full trajectory.

## 6. Pydantic fail-closed and mutation gates

Every certificate model uses `extra="forbid"`, `frozen=True`, and `strict=True`. Nonliteral ledger
values are compared both with frozen constants and with fresh reconstruction. Boolean and verdict
claims are `Literal` fields, while the top-level validator locks cross-ledger time, lattice-gap,
center-cap, and truth-boundary relationships.

The focused test verifies JSON round-trip and frozen mutation rejection, then rejects forged source
digests, a missing rate group, a finite-center alteration, float-only acceptance, a changed B95 gap
or margin, primitive-delay alterations, and truth-boundary promotion. Inspection found no model
field that can be mutated into a stronger claim while bypassing either a literal constraint or a
reconstruction comparison.

## 7. Planar timestep-failure report

The report's current static provenance was replayed:

```text
/tmp/b96_planar_candidate.py
  0b8b213c578773e8cd37d72e000c1ce35c93e9418aa056d9f4ddd6c5541e5bda
  249 lines

locked B56 source
  18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d
```

The file compiles. Its grid, strict `|a|,|b|<1067` mask, six-stage schedule, two-evaluation ETD2
update, and diagnostic definitions agree with the report. The current `phi2` denominator converts
the Laplacian to `float64` before squaring. The reported retained-corner and stored-grid-corner
integer squares exceed `2^63-1`, so the pre-repair failure mechanism is arithmetically correct.

The report does not claim its supplied live telemetry is a reproducible certificate. It explicitly
records the absence of an immutable raw log or terminal JSON, identifies every finite `accepted`
step as merely performed rather than error-controlled, and states that no run reached `3e-7`.
Rejecting the fixed schedule after the observed growth is a conservative numerical decision, not a
claim that `h=2e-11` caused PDE instability. The required common-checkpoint step-doubling and spatial
refinement gates are specific and falsifiable.

No long numerical integration was launched during this review.

## 8. Verification record

The following bounded checks completed with exit code zero:

```text
sha256sum [B96 objects and all permanent upstream sources]
  all hashes matched

uv run pytest -q tests/test_b96_first_picard_entry_frontier.py
  5 passed in 7.55s

uv run pytest -q \
  tests/test_b56_attenuated_two_scale_launch.py \
  tests/test_b92_decreasing_radius_first_slab.py \
  tests/test_b95_lattice_shear_wiener_basin.py \
  tests/test_finite_support_clean_edge_obstruction.py
  25 passed in 5.74s

python -m py_compile /tmp/b96_planar_candidate.py
  passed
```

Additional read-only exact-arithmetic scouts replayed the two B95 margins, the lattice embedding
gap and endpoint thresholds, all four primitive witnesses, the two formal `t^7` values, the rate
extrema and resonant count, and the independent 180-digit center evaluations.

## Final truth boundary

This acceptance certifies that the frozen B96 artifacts accurately prove and encode their stated
frontier. It certifies no complete `w=u-(H+D1)` enclosure at `T3` or `T6`; no retained-mode sum as a
full Fourier tail; no Taylor radius or Taylor remainder; no B56 entry into B95; no unconditional B95
continuation for B56; no planar candidate convergence; and no arbitrary-data regularity,
singularity, blowup, maximality, or Clay Millennium problem result.

The next theorem-bearing step remains a complete lattice-supported remainder validator with
disjoint core/tail ownership and outward endpoint `A,D,R` traces.

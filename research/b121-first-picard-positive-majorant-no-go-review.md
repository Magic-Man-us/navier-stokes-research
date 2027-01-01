# Independent hostile review: B121 first-Picard positive-majorant no-go

Date: 2026-08-29

> **Superseded final-byte verdict (2026-08-30).** This file is retained as the
> historical review of the original B121 bytes. A later B145 signed-replay
> audit found that `abs(Decimal)` applied the ambient 28-digit context before
> B121's 90-digit directed squaring. The corrected authoritative proof and
> test have SHA-256 `0aa2860133723ea3407dbaf60058a54c6223ddb625f0a62821d8eb9889dd4867`
> and `7d3a4d44fdaefd64e4ff0f7c0bbe40ecc9067377d2e1cf31fa6ca37368cc0d6e`;
> their mathematical digest is
> `e8aeef5d025a9ab98b964f8e47fcfd0c0ea4a6e47e42b86de7e6de1805797a70`.
> The correction changes printed magnitude endpoints but not B121's no-go
> conclusion. The hashes and digest below document superseded bytes and must
> not be cited as the current seal.

## Verdict: GO

No actionable finding remains in the explicitly refrozen packet.  The first
review pass found a false strict boundary statement: from

```text
p(r)=Y+[L-1]r+C r^2,       Y>=0, C>=0,
```

`L>=1` does not imply `p(r)>0` in the degenerate case
`L=1,Y=C=0`.  The final proof now says exactly that `L>1` gives strict
positivity, while `L=1` gives only `p(r)>=0` and no strict negative
self-map/contraction margin.  The executable phrase-locks this distinction,
adds the literal `actual_linear_gain_strictly_above_one=True`, reconstructs
the strict squared gain, and rejects mutation of that literal.  Both actual
horizons have `L>85`, so the repaired boundary does not alter a numerical or
scientific conclusion.

Final reviewed bytes are

```text
proofs/b121-first-picard-positive-majorant-no-go.md
  3d240762d272b360eb4b774b5683a5ae11dceaaa850f6f76e470763cda7f1aa0
tests/test_b121_first_picard_positive_majorant_no_go.py
  3c1556dccb3e6ccf79504341dc64000e90deded204e0408efb0a3a0b910fd22c
mathematical digest
  2a335119e119123247e4f171ebfc6a95c6322717258fb760a62cfd0f962133ae
```

The same proof and test hashes were observed before and after every final
probe, pytest replay, and static gate.

## 1. Repository convention and residual sign

The locked exact implementation uses

```text
B(v,w)=P_L[v cross curl(w)],
Q(v,w)=[B(v,w)+B(w,v)]/2,
Q(v,v)=B(v,v).
```

If `H_t-Delta H=0` and `D1_t-Delta D1=B(H,H)`, then for `a=H+D1`

```text
a_t-Delta a-Q(a,a)
=-[B(H,D1)+B(D1,H)+B(D1,D1)]=-g.
```

Consequently the zero-initial correction equation has prescribed forcing
`+g`.  The proof's pure heat response
`y(T)=integral exp[(T-s)Delta]g(s)ds` therefore has the correct sign.  B116's
independent exact identity reconstruction of
`Q(a,a)-Q(H,H)=g` is source-locked and replayed.  No missing factor of two or
`B`/`Q` convention switch was found.

## 2. Kato/Wiener mapping and the `L<1` gate

For the ordered advective form
`C(v,w)=-P_L div(v tensor w)`, Leray contraction gives

```text
chi^-1(C(v,w))<=chi^0(v)chi^0(w).
```

For a zero-initial heat response, modewise integration gives both

```text
sup_t chi^-1(w(t))<=||f||_(L1_t chi^-1),
integral chi^1(w(t))dt<=||f||_(L1_t chi^-1).
```

Thus the heat map has norm one into the maximum defining `N`.  Fourier
Cauchy--Schwarz gives
`chi^0(w)^2<=chi^-1(w)chi^1(w)`.  Time Cauchy--Schwarz and the two ordered
linear terms therefore give exactly

```text
L(T)=2 sqrt(integral_0^T chi^0(a(t))^2 dt),
||linear response||_N<=L(T)||w||_N.
```

A strict nonnegative scalar radii-polynomial/self-map argument needs a
negative margin and hence `L<1`.  The final proof now handles the `L=1`
zero-boundary without asserting `0>0`; the certified horizons instead satisfy
the strict `L>1` branch by a large exact margin.

## 3. Exact heat-only witness and weight scope

The exact launch has the mode

```text
k*=(6591,2197,0),       |k*|^2=48268090,
```

and the complete 630-group replay finds zero `D1` rate groups at that mode.
Hence `a_k*(t)=exp(-48268090t)H_k*` with no assumed cancellation.  Applying
`1-exp(-x)>=x/(1+x)` to its exact rational squared coefficient gives

```text
L(T)^2
>=4 |H_k*|^2 T/(1+2|k*|^2T).
```

Independent fraction cross multiplication reproduced both fractions printed
in equation (15) and proved them strictly above `(85018/1000)^2` and
`(85171/1000)^2`, respectively.

The weight observation has the necessary narrow quantifier.  For a positive,
normalized, symmetric, submultiplicative Fourier-algebra weight,
`omega(0)=1<=omega(k)omega(-k)=omega(k)^2`, so this one-mode contribution
cannot be reduced below its unweighted value.  The proof expressly does not
extend that obstruction to non-diagonal signed metrics.

## 4. Directed Duhamel enclosure

Every B116 row has the exact form `gamma t^d exp(-rt)`, `d=0,1,2`.  With
`delta=mu-r`, direct integration gives the three formulas in equation (16).
For `delta=0`, the exact limit is

```text
exp(-mu T) T^(d+1)/(d+1).
```

The executable handles this branch directly.  For nonzero `delta`, it uses a
90-digit floor context for lower endpoints, B96's ceiling context for upper
endpoints, all four endpoint products for signed interval multiplication,
and sign-aware `d=0` subtraction before positive division.  The `d=1,2`
formulas retain signed interval division, including negative `delta^3`.
B96's exponential is correctly rounded at 90 digits and widened by one
adjacent Decimal on each side.  The horizon products entering the exponential
are exact terminating Decimals at both horizons.

The independent probe evaluated all three zero-gap branches and both signs of
`delta` from the integral's power series rather than equation (16); every
value lay in the target interval.  The permanent replay also required every
kernel lower endpoint to be nonnegative and every upper endpoint positive.

Contributions are accumulated as six directed real-component intervals per
spatial mode before Euclidean magnitudes are taken.  This preserves symbolic
component cancellation, including the exact B116 `g(0)=0` identity; it does
not replace the response by a rowwise absolute sum.

## 5. Endpoint `R` bounds and B106 comparisons

The implementation uses B95's exact partition: `(k_1,k_2)=(0,0)` contributes
to `A,D`, and every other mode contributes to `R`.  Directed lower magnitude
bounds are summed with the floor context.  The replay reconstructed

```text
R(y(T35)) > 15048.2231172958... > 97/25,
R(y(T4))  > 12317.8763110399... > 213/50.
```

The largest directed-lower response mode is the nonhorizontal mode
`(-338,1690,0)` at both horizons, with lower magnitude respectively
`1694.3612...` and `1460.5142...`; each also exceeds the corresponding widest
balanced B106 cap.  These are comparisons for the isolated heat response
only.  Neither the proof nor schema promotes them to a lower bound on the
actual signed nonlinear remainder.

## 6. Uniform source cap, Parseval, and conditional B120 exponent

For `0<=t<=T4`, every row obeys

```text
|gamma t^d exp(-rt)|<=|gamma|_up T4^d.
```

The exact rational `10^-12` square-root ceilings and complete 246,460-row
sum reconstruct

```text
G_coefficient
<=2652101937744834338.32436404864395811354624704
<10^19,
```

with frozen fraction digest
`dcf72e1b5fc24bc8b4813a10635ae23fd287f8899d8d8d3141475661e77f1822`.
This is a full rowwise upper bound, so coefficient `ell2<=ell1` is legitimate.

For the Fourier-series convention on `[0,2pi]^3`, Parseval multiplies the
coefficient `L2` norm by `sqrt((2pi)^3)`.  From `pi<22/7`, exact rational
comparison gives `8(22/7)^3<16^2`; hence the factor is strictly below 16.
The replay verifies `16 G_coefficient<10^20` exactly.

B120 proves, conditionally on its other signed linear hypotheses,
`||Q_500000 v(T4)||_2<10^-15507 G_physical`.  Substitution of the strict
physical cap gives exactly exponent `-15507+20=-15487`.  B121 explicitly
leaves the B120 hypotheses unreconstructed and does not apply this linear
statement to the nonlinear correction.

## 7. Locks, schema, mutations, and truth boundary

All nine declared permanent source locks matched their current bytes.  The
proof self-lock is current.  The two accepted `/tmp` reconnaissance hashes
also match:

```text
/tmp/b120_heat_smoothed_wiener.md
  3aaaa4bdcd4ce3efe1130050daed1711ba20230d5eedd00796bb07845d492d73
/tmp/b120_heat_smoothed_wiener_checker.py
  bc2b707047ed2462a51906c080862004bb1d57b8ca4019fa359ab4cd5f6949d1
```

The strict frozen Pydantic-v2 models reject unknown fields and reconstruct the
launch/rate-group/defect counts and digests, both horizon orders, exact
witnesses, response intervals/digests, uniform cap, conditional exponents,
mathematical digest, and nonclaim tuple.  Mutation tests cover the repaired
strict-gain flag, witness, directed response, conditional exponent,
conditionality, source-lock digest, and every truth-boundary promotion.
Equation labels are uniquely and consecutively `1,...,21`.

The theorem remains a no-go for one scalar positive-majorant architecture and
an exact statement about an isolated heat response.  It does not lower-bound
the actual signed nonlinear remainder, exclude signed cancellation or other
metrics/centers, prove a B106 box or B95 entry, identify a trajectory, prove
continuation or arbitrary-data regularity, or make a Clay claim.

## Verification

```text
.venv/bin/python /tmp/b121_hostile_probe.py
  PASS: exact witness fractions, independent kernel-series branches,
        B106 caps, Parseval/exponents, repaired L=1 boundary

.venv/bin/pytest -q tests/test_b121_first_picard_positive_majorant_no_go.py
  21 passed in 101.39s

.venv/bin/pytest -q \
  tests/test_b96_first_picard_entry_frontier.py \
  tests/test_b106_intermediate_handoff_frontier.py \
  tests/test_b116_first_picard_defect_support.py \
  tests/test_b120_low_grade_source_entry_ladder.py \
  tests/test_b121_first_picard_positive_majorant_no_go.py
  111 passed in 198.10s

.venv/bin/ruff check .
  All checks passed

.venv/bin/ruff format --check tests/test_b121_first_picard_positive_majorant_no_go.py
  1 file already formatted

PYTHONPYCACHEPREFIX=/tmp/b121-hostile-pycache \
  .venv/bin/python -m py_compile tests/test_b121_first_picard_positive_majorant_no_go.py
  PASS

.venv/bin/mypy --no-incremental --cache-dir=/tmp/ns-mypy-b121-hostile src tests
  Success: no issues found in 172 source files
```

Independent probe:

```text
/tmp/b121_hostile_probe.py
  7a56fb31ec02eb9e81427826dbd411fe996118c2c4589220bbe943c490806a26
```

No repository file was edited by this review.

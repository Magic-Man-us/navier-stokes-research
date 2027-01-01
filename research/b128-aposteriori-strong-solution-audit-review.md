# Independent exact-byte rereview: repaired B128 a posteriori audit

Date: 2026-08-29

## Verdict: GO

The repaired B128 note closes every hard issue in the first hostile review. It
now makes the correct three-way claim: the published a posteriori route is
analytically valid, no executable outward validator exists in B127-v2 or B128,
and whether a future validator passes either endpoint is undecidable. The
Dashti--Robinson and Morosi--Pizzocchero statements, normalized-torus constants,
residual hypotheses, error denominators, homogeneous endpoint conversions, and
source scopes remain correct.

The new reconstruction packet is a design specification, not an implementation
claim. It freezes the missing mathematical authorities and requires a new
byte-locked B127-v3/B128 schema and capacity preflight before any run. The
endpoint-center mismatch is repaired by a direct total-corner B95 test, with a
separately bounded center difference required for the alternative literal B106
route.

This GO establishes only that B128 is an accurate route audit and validator
design. It does not show that DR1, DR2, MP3, or B95 passes. No B56 trajectory,
continuation result, arbitrary-data theorem, blowup result, global-regularity
theorem, or Clay conclusion follows.

## Frozen inputs

The supplied bytes were recomputed before review:

```text
caec9ac18a4a2a6fc19f28f223248091e5258b1c01cae62e2923f0408597676a
  /tmp/b128_aposteriori_strong_solution_audit.md

367ac07e2a3c8706ae98313b84d9c1f3c1265ff37ec64ff1963e813b5f54b475
  /tmp/b128_aposteriori_strong_solution_audit_review.md

5e8da4fafcf71c5ed9802bc07ecc029be719719416df9173e684dd0b4becb652
  /tmp/b128_aposteriori_strong_solution_audit_repair_ledger.md
```

The four retained primary-source PDFs also match their declared hashes:

```text
e26208c756d7cfa1021b9cff8dd9cb698f98609c20d1ee01aa4d8dbb17750264
  /tmp/dashti-robinson-0701341.pdf
8dc5ab466febfce92d18005843a9cbdfdb68dd3d7ef6cdea101c8190e200abc3
  /tmp/morosi-pizzocchero-1405.3421.pdf
38c142b1f13f6c858a711b791b27354413092071ae4e3e086aab6187caaeab78
  /tmp/morosi-kato-1009.2051.pdf
92e36367f7512ed5e1c4f70137208ff88a67dbca14c593e0530802ac11107ffd
  /tmp/morosi-basic-1007.4412.pdf
```

No original or repository file was edited.

## 1. Status and executable-scope repair

The opening verdict and final truth boundary now agree:

```text
GO for the analytic route and outward-validator design;
NOT EXECUTABLE from B127-v2 or the B128 scratch;
UNDECIDABLE whether a future validator passes T35 or T4.
```

Every subsequent use of “executable” refers either to an absent future
validator or to the fact that B125/B126 alone cannot populate a quantitative
gate. The note does not call floating quadrature, sampled extrema, or a generic
interval library a proof authority. No stale claim says that a current gate or
endpoint passes.

This closes repair-ledger items 1, 2, and 8.

## 2. Norm convention and volume conversion

Both theorem families use the mean-zero homogeneous norm

```text
||f||_m^2=sum_(k!=0)|k|^(2m)|f_k|^2,
```

not an inhomogeneous `(1+|k|^2)^m` norm. For the same physical field, the
ordinary-measure source norm is `sqrt(V)` times the normalized-Haar norm, with
`V=(2pi)^3`. A bilinear constant therefore converts as

```text
C_N=sqrt(V) C_source.
```

Independent numerical evaluation gives

```text
sqrt(V)                =15.7496099457224197...
k_N                    =1907.10583848032147...
G3_N                   =6.89832915622641985...
K3_N                   =5.08712401246834158...
27 k_N^4/4             =8.9290027289429648e13...
```

The source PDFs confirm `k_source=72*2^(3/4)`, `G3^+=0.438`, and
`K3^+=0.323`. The last two are safe published upper approximants. B128 correctly
requires directed rational/interval versions for any future strict gate.

## 3. DR1 theorem, residual hypotheses, and error denominator

Dashti--Robinson Theorem 6.1 requires

```text
v in Linf V intersect L2 V2,
r_v in L1 V intersect L2 H,
r_v=v_t-Delta v-Q(v,v)
```

at viscosity one and zero forcing. With exact initial equality, its gate is

```text
E1 < k_N^(-1)(27T)^(-1/4)exp(-beta1),
beta1=(k_N^2/2)[(27k_N^2/2)I4+I12].
```

Theorem 4.1 transforms the H1 error to a power-five scalar inequality with
`alpha=(27k_N^4/4)exp(4beta1)`. Lemma 2.1 then gives exactly

```text
den1=1-27k_N^4 T exp(4beta1)E1^4,
||u(T)-v(T)||_H1
 <=exp(beta1)E1/den1^(1/4).
```

Thus no factor of two, viscosity, volume, or exponent is missing. Strict DR1
implies `den1>0`. A finite spatial Fourier field that is genuinely C1 in time
has continuous finite-dimensional residual and hence the required `L2_tH`
membership; recording an outward `J0` remains a legitimate fail-closed ledger
check, not an extra scalar in the published gate.

The note correctly observes that the comparison field need not first equal the
infinite-horizontal B125 center. Its full residual may charge projection,
truncation, reconstruction, and arithmetic errors together.

## 4. DR2 and MP3 remain source-faithful

For exact initial equality, Dashti--Robinson Theorem 6.2 gives

```text
E2 < c_N^(-1)sqrt(2/T)exp(-beta2),
beta2=integral (c_N+c'_N)||v||_H3,
```

and the power-three comparison yields

```text
den2=1-(c_N^2T/2)exp(2beta2)E2^2,
||u(T)-v(T)||_H2<=exp(beta2)E2/sqrt(den2).
```

The source does not publish numerical `c,c'`; B128 still classifies DR2 as
structurally applicable but numerically unclosed.

Morosi--Pizzocchero Proposition 4.4 permits `n>5/2`. At the simplest integer
order with the audited published constants, `n=3`, its equality control problem
is exactly

```text
R3'=-R3+(G3_N D3+K3_N D4)R3+G3_N R3^2+eps3,
R3(0)=0.
```

The viscosity sign, both linear-growth coefficients, nonlinear coefficient,
and source sign are correct. The repair correctly states the derivative cost
relative to DR1: two additional spatial derivatives on the total residual and
two on both center growth norms. It also requires a separately proved interval
comparison, rather than treating an ordinary interval ODE call as authority.

This closes repair-ledger item 5.

## 5. Homogeneous B56-lattice conversion is repaired exactly

For non-horizontal lattice modes,

```text
|k_h|^2=2197(a^2+b^2).
```

Applying the monotone one-dimensional sum bound and grouping horizontal pairs
by `j=max(|a|,|b|)` independently reproduces

```text
C_Gamma^2
 <=12/2197^2+176/(7*2197*46)
  =195268/777116249
  <1/63^2,

1/63^2-195268/777116249
 =299651/440624913183>0.
```

The shear-line sums likewise give

```text
A(e)<=(pi^2/sqrt(45))||e||_dotH2,
D(e)<=(pi/sqrt(3))||e||_dotH2.
```

The displayed thresholds evaluate to `2.03904948766506...` and
`0.339841581277510...`. The repaired note no longer borrows B96's
inhomogeneous norm and therefore uses the same homogeneous H2 norm as DR2 and
MP3.

This closes repair-ledger item 4.

## 6. Endpoint-center mismatch is closed

The preferred endpoint route now computes rigorous terminal values for
`v_B127` and forms total corners

```text
A_total<=A_v+(pi^2/sqrt(45))W2,
D_total<=D_v+(pi/sqrt(3))W2,
R_total< R_v+W2/63.
```

It inserts directed upper bounds for these totals into

```text
G_B95(c0;A,D,R)
 =c0+(A+R)/23+2D/2197+(6429/1162213)R^2/c0
```

and requires a strictly positive outward lower bound for `1-G_B95`. The
coefficient and collected formula agree with the permanent B95/B106 result.

The alternative route now explicitly requires

```text
C2>=||v_B127(T)-(H+D1)(T)||_dotH2
```

and uses `W2+C2`, or direct componentwise A/D/R enclosures, for the B106
remainder. No sentence treats `R3(T)` alone as a B106 box.

This closes repair-ledger item 6.

## 7. Reconstruction design is noncircular and sufficiently explicit

The new Section 9 names every authority missing from B127-v2:

- exact dyadic endpoint states and derivatives with rational ticks;
- unique cellwise cubic Hermite polynomials and byte-identical C1 joins;
- Hermitian, mean-zero, Leray, lattice, and initial-data mutation gates;
- complete physical-coordinate convolution on the doubled Minkowski support;
- exact rational Sobolev-square polynomials and reviewed outward range bounds;
- validated integration with a remainder theorem or an exact cell-range charge;
- directed interval pi, square root, logarithm, and exponential evaluation;
- a separately proved MP3 Riccati comparison;
- source, environment, history, digest, Merkle, and payload locks; and
- explicit RAM, disk, wall-time, subdivision, and payload maxima.

These clauses make future behavior determinate at the design level while
correctly refusing to call a validator executable before its algorithms,
encodings, limits, source bytes, implementation bytes, and capacity arithmetic
are frozen in B127-v3/B128. State evolution is imported only through exact
hashes, every cell is processed before discard, and free post-result retuning is
forbidden. This removes the earlier circular or implementation-dependent pass.

The early DR1 failure rule is valid for fixed final T: outward upper accumulators
for `E1,I4,I12` are monotone adverse, so the lower log margin cannot recover.
The exact-zero residual branch is separately defined.

This closes repair-ledger items 3 and 7.

## 8. Permanent-source scope and diagnostic scope

B125 supplies global smoothness and qualitative finiteness for the projected
center together with its stated energy, L4, H1, and H2 bounds. B126 supplies an
`L2_tH^-1` and an enormous `L2_tL2` source bound plus only energy-class
correction control. Neither supplies the quantitative `L1H1`, `L1H2`, `L1H3`,
or H3/H4 growth information needed by the three audited gates.

The launch norms, first-jet integrals, and MP3 launch coefficient remain
explicitly diagnostic. B128 does not turn them into finite-time lower bounds or
use a failed coarse upper estimate as proof that the exact gate fails. Its
NO-GO/UNDECIDABLE distinctions are sound.

## 9. Text and truth-boundary audit

No accidental duplicate paragraph or stale derivative-count clause remains.
The repeated phrase introducing `G3` and `K3` refers to two different published
constants and is intentional. The note consistently distinguishes analytic
applicability, a future executable, and a passing certificate.

The repaired B128 bytes are ready to preserve as a theorem-applicability audit
and a contract design. Promotion must retain the status exactly: analytic route
GO, current execution unavailable, endpoint pass undecidable.

## Bounded evidence commands

```text
sha256sum /tmp/b128_aposteriori_strong_solution_audit.md \
  /tmp/b128_aposteriori_strong_solution_audit_review.md \
  /tmp/b128_aposteriori_strong_solution_audit_repair_ledger.md \
  /tmp/dashti-robinson-0701341.pdf \
  /tmp/morosi-pizzocchero-1405.3421.pdf \
  /tmp/morosi-kato-1009.2051.pdf \
  /tmp/morosi-basic-1007.4412.pdf
```

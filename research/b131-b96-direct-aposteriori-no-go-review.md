# Independent hostile review: B131 B96 direct a posteriori audit

Date: 2026-08-29

## Verdict: GO for the stated narrow no-go theorem

No actionable mathematical defect was found in the frozen B131 report or its
exact replay. The report proves only that the exact finite B96 first-Picard
center `H+D^(1)` fails the two sufficient criteria with the constants frozen by
B128. Its residual sign, normalization, exact one-channel lower bound, DR1
threshold comparison, and MP3 blow-up comparison are correct.

This verdict does not promote the diagnostic quadrature, does not classify the
distinct B125 projected center `c2`, and makes no existence, nonexistence,
singularity, blow-up, continuation, B95, or Clay claim.

## 1. Frozen scope and byte locks

The independently reviewed scratch inputs matched the supplied hashes before
review:

```text
1f2847cd011d7f8a72fd983872a20aec877bd4f67643e81d573ae9ff6d9c0b07
  /tmp/b131_b96_direct_aposteriori_audit.md
f515a55f60295b0171dd67073736fc49f21fb46785eeac88145bd5dfc3c58811
  /tmp/b131_b96_direct_replay.py
```

The narrow permanent promotion preserves that provenance and locks these
repository-relative theorem/certificate bytes:

```text
714faa1c0394d1d355839c61ad5c0a8323c85e1b2dc318063b1e36ddac5555d0
  proofs/b131-b96-direct-aposteriori-no-go.md
e3d9c39434c6d8da94bbb943e0a123201479104440b55da0d49d3c81ee358201
  tests/test_b131_b96_direct_aposteriori_no_go.py
82e937c6875a5c79cf842a92c99ad6d4ff7d31138c21709358fed99994a6a324
  original independent review bytes promoted into this review
```

The five permanent inputs named by the replay also matched:

```text
c0a6c1efa181a70fa6c168599bdfb730e2a7cff418cb257a9a35339c9a4551d4
  proofs/b96-first-picard-entry-frontier.md
08e9c633b140c68562ee92917704e7bd474fe273b36f8fd630bd8df2b0a8120b
  tests/test_b96_first_picard_entry_frontier.py
eac96beaf6cb8adc5c1e5d337240041ba5c3d78ceef5bcfdd9423d9494dbd266
  proofs/b116-first-picard-defect-support.md
983b1d4bb77d29c5493b0e69dd880f835385a98f1a0ca9f381a21a0da13e370d
  tests/test_b116_first_picard_defect_support.py
caec9ac18a4a2a6fc19f28f223248091e5258b1c01cae62e2923f0408597676a
  research/b128-aposteriori-strong-solution-audit.md
```

The local theorem PDFs matched the report:

```text
e26208c756d7cfa1021b9cff8dd9cb698f98609c20d1ee01aa4d8dbb17750264
  /tmp/dashti-robinson-0701341.pdf
8dc5ab466febfce92d18005843a9cbdfdb68dd3d7ef6cdea101c8190e200abc3
  /tmp/morosi-pizzocchero-1405.3421.pdf
```

B128's two primary constant sources were also present with B128's locked
hashes:

```text
38c142b1f13f6c858a711b791b27354413092071ae4e3e086aab6187caaeab78
  /tmp/morosi-kato-1009.2051.pdf
92e36367f7512ed5e1c4f70137208ff88a67dbca14c593e0530802ac11107ffd
  /tmp/morosi-basic-1007.4412.pdf
```

The source text confirms `G3^+=0.438` and `K3^+=0.323` as certified upper
approximants. B131 obtains their provenance through the frozen B128 report; it
does not purport to re-promote those source audits.

## 2. Residual identity and sign

The repository convention is

```text
u_t-Delta u=Q(u,u),
Q(x,y)=[B(x,y)+B(y,x)]/2,
B(x,y)=P[x cross curl(y)].
```

The permanent constructor gives

```text
H_t-Delta H=0,
D1_t-Delta D1=Q(H,H).
```

For `v=H+D1`, direct substitution therefore gives

```text
r_v=v_t-Delta v-Q(v,v)
   =Q(H,H)-Q(H+D1,H+D1)
   =-[Q(H,D1)+Q(D1,H)+Q(D1,D1)]
   =-g.
```

The implementation's `_bilinear(left,right)` is the nonsymmetric `B`; hence
`_bilinear(H,D1)+_bilinear(D1,H)` is exactly
`Q(H,D1)+Q(D1,H)`, while `_bilinear(D1,D1)=Q(D1,D1)`. There is no missing
factor two and no sign error. Both DR1 and MP3 use a residual norm, so replacing
`r_v` by `g=-r_v` is harmless.

The exact center has 1,128 symbolic rows and the exact `g` has 246,460. Their
row digests replayed as

```text
center  8b759e627c30a8fe8eff72c9475bd7574d891d53155c886396dbccbf2611f63d
g       c9b7e9e2c0f59518f082996f07f041137b215c4c2c84bafbb801ecece5a8114b
```

The fields are finite sums of `c t^d exp(-r t)` with `d<=2`. Consequently the
time and spatial regularity required of the approximate solution and residual
is automatic. The permanent initial cancellation gives `D1(0)=g(0)=0`, so
`v(0)=U0` and the initial-error estimators vanish.

## 3. Norm normalization and constants

For a physical field written in B125's normalized-Haar convention

```text
f=sum_k a_k exp(i k.x),
||f||_(Hm,N)^2=sum_(k!=0)|k|^(2m)|a_k|^2,
```

the source papers' orthonormal Fourier coefficient is
`b_k=(2pi)^(3/2)a_k`. Thus

```text
||f||_(Hm,source)=(2pi)^(3/2)||f||_(Hm,N).
```

If `C_source` is a quadratic bilinear constant, cancellation of the single
factor on the left against the two norm factors on the right gives

```text
C_N=(2pi)^(3/2) C_source.
```

The direction in B131 is therefore correct:

```text
k_N  =72*2^(3/4)*(2pi)^(3/2),
G3_N =(219/500)*(2pi)^(3/2),
K3_N =(323/1000)*(2pi)^(3/2).
```

The elementary strict estimates are also valid. From `pi>3` and
`sqrt(6)>12/5`,

```text
(2pi)^(3/2)>6sqrt(6)>72/5,
k_N>72*(72/5)>1000,
G3_N>(219/500)*(72/5)>6.
```

The Dashti--Robinson Theorem 6.1 formula on PDF p. 10, with viscosity one,
zero forcing, and zero initial error, is precisely

```text
E1(T)<k_N^(-1)(27T)^(-1/4) exp(-beta1(T)),
beta1=(27k_N^4/4)I4+(k_N^2/2)I12.
```

Morosi--Pizzocchero Proposition 4.4, (4.19)--(4.22), gives exactly the scalar
control used in B131 at `n=3`.

## 4. Independent fixed-channel reconstruction

I did not rely on the replay's dynamic maximum-channel selector. A separate
exact reconstruction selected the report's fixed channel

```text
k*=(-13182,4394,0), component index 1, real part,
f(t)=Re(g_(k*)(t))_2.
```

It found 22 symbolic rows in this channel and verified exactly

```text
f(0)=0,
f'(0)=A>0,
```

with `A` equal to the printed Fraction (3). It independently recomputed the
sum `M` in (4), and it was exactly the printed Fraction. The displayed

```text
delta=A/(2M)
```

was also exactly the printed Fraction; the `min(T3,A/(2M))` branch in the
replay genuinely selects `A/(2M)`. Exact comparisons gave

```text
0<delta<10^(-9)<T3.
```

For a row `c t^d exp(-rt)`, the report's second-derivative bounds follow by
direct differentiation and `exp(-rt)<=1`:

```text
d=0: |row''|<=|c|r^2,
d=1: |row''|<=|c|(2r+r^2 T3),
d=2: |row''|<=|c|(2+4rT3+r^2 T3^2).
```

Thus `sup_[0,T3]|f''|<=M`. The mean-value estimate is correctly directed:

```text
|f'(t)-A|<=Mt<=A/2,
f'(t)>=A/2,
f(t)>=At/2                    for 0<=t<=delta.
```

No cancellation assumption is used after the exact `f(0)=0` identity.

## 5. Frequency weights and the DR1 obstruction

Exact integer arithmetic gives

```text
|k*|^2=193072360,
13895^2=193071025<|k*|^2<13896^2.
```

Hence `L=13895=floor(|k*|)`. In a homogeneous Fourier norm, one scalar
component at this mode yields

```text
||g(t)||_H1 >= |k*||f(t)| >= L|f(t)|,
||g(t)||_H3 >= |k*|^3|f(t)| >= L^3|f(t)|.
```

There is no missing Parseval, torus-volume, Hermitian-pair, square, or
square-root factor. Discarding the conjugate mode only weakens the lower bound.

Integration on `[0,delta]` gives the exact rational

```text
E1(T3)>=L A delta^2/4>1.
```

The independent comparison reproduced its 262 numerator digits, 253
denominator digits, and the non-proof decimal `8.463812090846858e8`. Since the
integrand `eps1` is nonnegative, `E1(T)>=E1(T3)>1` for every listed
`T>=T3`. This is the all-time extension used in the report.

The DR1 threshold comparison is independently sufficient without using the
large beta lower bounds. At the smallest endpoint,

```text
27T3>1/20^4,
```

so `(27T)^(-1/4)<20` for every listed `T`. Also `k_N>1000` and
`exp(-beta1)<=1`. Therefore the threshold is strictly below `1/50`, while the
left side is strictly above one.

The report's optional beta lower bounds are also correct. D1 has no
horizontally constant coefficient, so the four exact shear heat modes give

```text
N1(t)^2>=2exp(-2t)+(32/81)exp(-8t)>=2exp(-2t).
```

Thus

```text
I4(T)>=integral_0^T 4exp(-4t)dt
     >=4T-8T^2>3T
```

for all four `T<=10^-6`. With `I12>=0` and `k_N>1000`, this yields the four
printed strict beta lower bounds `6,075,000`, `7,087,500`, `8,100,000`, and
`20,250,000`.

## 6. MP3 equality control and blow-up comparison

Let the equality control be

```text
R'=-R+(G3_N N3+K3_N N4)R+G3_N R^2+eps3,
R(0)=0.
```

All estimators are nonnegative, and scalar comparison with zero gives `R>=0`.
The H3 channel bound gives

```text
integral_0^delta eps3 dt
 >=L^3 A delta^2/4
 =L^2 [L A delta^2/4]
 >L^2.
```

Dropping only nonnegative terms from the equality equation and applying the
integrating factor `exp(t)` gives

```text
R(delta)>=exp(-delta) integral_0^delta eps3 dt>L^2/2,
```

because `exp(-delta)>=1-delta>1/2`. The direction is correct.

For `t>=delta`, the equality control is a supersolution of

```text
y'=G3_N y^2-y,
y(delta)=R(delta).
```

Since `G3_N>6` and `R(delta)>L^2/2`,

```text
G3_N R(delta)>3L^2,
x=1/(G3_N R(delta))<1/(3L^2)<1/2.
```

The scalar equality has blow-up delay

```text
-log(1-x)<2x<2/(3L^2).
```

The independent Fraction comparison reproduced

```text
10^(-9)+2/(3*13895^2)
=103168523/23168523000000000
<T3.
```

A Proposition 4.4 control supersolution with the same estimators and initial
lower condition dominates the equality control up to its maximal time. It
cannot remain finite while dominating a function tending to positive infinity.
Thus equality blow-up really excludes every admissible finite control through
`T3`, not merely the particular numerical ODE solution. Pointwise larger
outward estimators preserve this obstruction.

This conclusion is correctly restricted to the B128 safe constants. It does
not exclude a sharper valid pair of Kato/basic constants or a more accurate
approximate center.

## 7. Exact replay and fail-closed scope

The required command was run exactly as follows:

```text
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python \
  /tmp/b131_b96_direct_replay.py --exact-only
```

It exited zero in 41.52 seconds. It reproduced the five permanent hashes,
`launch=44`, `groups=630`, `center=1128`, `defect=246460`, both row digests,
the fixed channel, the printed exact `A`, `M`, and `delta`, `E1_lower_T3>1`,
`delta<10^-9`, and the exact MP3 upper time below `T3`.

The replay's proof decisions use `Fraction`, integer arithmetic, and
`math.isqrt`. Its conversion of a Fraction to binary64 occurs only in printed
summaries. The exact-only branch performs no quadrature and advances no PDE
time step.

The replay fails closed on the five named permanent-source hashes, both
center/defect row count-digest pairs, loss of `E1>1`, loss of
`delta<10^-9`, or loss of the MP3 time comparison. It does not by itself lock
the B131 report bytes or assert every intermediate printed Fraction; those were
supplied externally and independently checked in this review.

The permanent exact-only replay is:

```text
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -p no:cacheprovider \
  tests/test_b131_b96_direct_aposteriori_no_go.py -q
```

The permanent promotion run passed `13` tests in `40.61s`. It locks the proof
and the five permanent predecessors, reconstructs the exact field census and
row digests, fixes the 22-row scalar channel, validates every displayed
Fraction and directed comparison used by the theorem, reconstructs the
mathematical digest
`b40409f8fefdea6b09d8c1fe025c76403e10c42f6635b7086e96948ade3f70ec`,
and exercises negative mutations.

## 8. Diagnostic and theorem boundary

The order-128/order-256 Gauss--Legendre table is plainly labeled binary64,
nondirected, and diagnostic. None of its values is used in the DR1 or MP3
proof. The exact no-go survives if that entire table is deleted.

The B125 projected center `c2` is correctly separated. Its residual is the
vertical portal source `g2`, not the first-Picard field `g` reconstructed here.
B125/B126 do not provide the local `g2''` channel cap needed to repeat the
mean-value argument. B131 therefore leaves the B125-c2 classification
`UNDECIDED`, as it must.

The report's remaining nonclaims are accurate: criterion failure is not PDE
nonexistence; there is no B95 endpoint enclosure, continuation statement,
arbitrary-data result, singularity result, or Clay claim.

## 9. Python-quality disposition, separate from mathematics

The scratch replay is adequate evidence for this bounded audit but is not yet
permanent-test quality under repository standards:

1. it imports private helpers from two test modules through `sys.path`;
2. it imports NumPy even for `--exact-only` and keeps proof and floating
   diagnostics in one script;
3. `exact_witness` returns `dict[str, object]`, uses a dynamic maximum channel,
   and relies on bare `assert` for type narrowing;
4. it prints evidence rather than emitting a strict frozen Pydantic-v2
   certificate;
5. it does not assert `f(0)=0`, the fixed channel identity, the literal `A/M`
   Fractions, the frequency-floor inequalities, all four DR threshold
   comparisons, or the intermediate MP3 inequalities as separate mutation
   gates.

These are promotion-quality limitations, not mathematical counterexamples:
the frozen source and row digests held, and this review independently replayed
the omitted bridges. A permanent packet should replace the scratch interface
with a strict frozen Pydantic-v2 test, fixed channel and literal Fractions,
self/proof/predecessor locks, exact cross-validators for every strict
comparison, and mutations for residual sign, derivative sign, degree caps,
frequency weights, normalization, DR threshold direction, and MP3 comparison
direction.

The permanent certificate closes items 2--5 and all of the listed mathematical
mutation obligations. It deliberately retains the source-locked B96/B116
private exact builders only for construction of the 246,460-row authoritative
field. Inlining those builders would duplicate the permanent B56/B96/B116
symbolic algebra rather than create an independent oracle. All B131-specific
channel selection, differentiation, second-derivative cap, frequency bracket,
DR1/MP3 comparisons, Pydantic ledgers, canonical digest, and mutations are
self-contained; the permanent exact-only path imports neither NumPy nor the
floating diagnostic and contains no `print` interface.

## 10. Final disposition

The frozen B131 report is mathematically sound within its declared scope.
Promotion may proceed narrowly after replacing or hardening the scratch replay
as described above. No scientific rerun, quadrature run, directed integrator,
or repository-source change is required to validate the theorem already stated
in the report.

The permanent certificate satisfies that promotion condition. The independent
review did not edit any frozen B131 input; the narrow promotion adds only the
proof, this provenance-preserving review, and the exact pytest certificate.

# Independent hostile review: B132 B125 `c_2` local a posteriori audit

Date: 2026-08-29

## Verdict: GO for the stated narrow two-criterion no-go

No actionable mathematical or certificate defect was found in the frozen B132
report or replay. The exact local source estimate, the independent center-coefficient
persistence estimate, the Dashti--Robinson threshold comparison, and the
Morosi--Pizzocchero Riccati blow-up comparison are all correctly directed.

The result is only this: for the exact B125 `K=2` projected center and the explicit
safe constants frozen by B128, DR1 is false at `T3`, `T35`, `T4`, and `T6`, and the
least MP3 equality control cannot remain finite through `T3`. This excludes those
two sufficient certification routes at those endpoints. It says nothing about
existence, nonexistence, regularity, singularity, or blow-up of the full
three-dimensional Navier--Stokes solution and is not a Clay-problem statement.

## Permanent promotion disposition

The independently reviewed mathematical content is preserved in
`proofs/b132-b125-c2-aposteriori-no-go.md`. The permanent executable certificate is
`tests/test_b132_b125_c2_aposteriori_no_go.py`. At promotion freeze their hashes are

```text
2ea85e5f3345deb92baa22bc124b52d910dcc401366cf555bf25c3e487dc9299
  proofs/b132-b125-c2-aposteriori-no-go.md
0a1eb7fb23b95e46357633f96329adbd1fcf80828245a648503778aed0fdf108
  tests/test_b132_b125_c2_aposteriori_no_go.py
```

The permanent certificate reconstructs the original canonical digest
`8a3248591b956ca0f426fa50911cfc35606d3fd80231e766696ddc59b52929ed`,
locks the permanent proof and seven predecessor artifacts, and retains the original
scratch report/replay/review hashes as provenance. It has no runtime dependency on
`/tmp`; the two absolute PDF paths occur only as authenticated strings in the frozen
scratch payload whose digest is being reproduced.

## 1. Frozen scope and byte locks

The two reviewed scratch inputs matched the supplied hashes before and after all
review runs:

```text
d378380a49b4e59d1b564fb6c603da9c139eddbbe513deb15d93260992c8d87e
  /tmp/b132_b125_c2_aposteriori_audit.md
56b6de9871349d42599c77d1a5c8434deb560e09d6cdd12d39e83657e5e72473
  /tmp/b132_b125_c2_replay.py
```

All nine dependencies locked by the replay were present and matched:

```text
8c44c9a613dde98afa830843d35e554f5d4211e78ab8c65c01c3cabb11edafcd
  proofs/b125-fixed-vertical-band-global-center.md
b442b923490d86d28d77dde586dcb8cec252cfebff90fd29bf820f2fb48fb577
  tests/test_b125_fixed_vertical_band_global_center.py
1f2ba8837ff062f3b92f68f8abba1e7677a5dd8b21cc7c5859080ac62dca2c31
  research/b126-fixed-band-source-relative-energy.md
caec9ac18a4a2a6fc19f28f223248091e5258b1c01cae62e2923f0408597676a
  research/b128-aposteriori-strong-solution-audit.md
6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097
  proofs/b56-attenuated-two-scale-launch.md
18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d
  tests/test_b56_attenuated_two_scale_launch.py
a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346
  tests/test_finite_support_clean_edge_obstruction.py
e26208c756d7cfa1021b9cff8dd9cb698f98609c20d1ee01aa4d8dbb17750264
  /tmp/dashti-robinson-0701341.pdf
8dc5ab466febfce92d18005843a9cbdfdb68dd3d7ef6cdea101c8190e200abc3
  /tmp/morosi-pizzocchero-1405.3421.pdf
```

The two primary sources for the B128 order-three constants were also available and
matched B128's recorded hashes:

```text
38c142b1f13f6c858a711b791b27354413092071ae4e3e086aab6187caaeab78
  /tmp/morosi-kato-1009.2051.pdf
92e36367f7512ed5e1c4f70137208ff88a67dbca14c593e0530802ac11107ffd
  /tmp/morosi-basic-1007.4412.pdf
```

No tracked repository file or frozen input was edited. The repository already had
unrelated untracked B130 and cache artifacts; they were outside this review.

## 2. Primary-source normalization, signs, and strict gates

Dashti--Robinson Theorem 6.1 and (6.2), on PDF p. 10, use

```text
A=-P_sigma Delta,
B(u,u)=P_sigma[(u dot grad)u],
```

and a strict `<` gate. For the B125 convention

```text
Q(u,u)=P_sigma[u cross curl u]=-P_sigma[(u dot grad)u],
c_t=Delta c+E_2 Q(c,c),
g_2=(I-E_2)Q(c,c),
```

the full-equation residual is exactly

```text
c_t-Delta c-Q(c,c)=-g_2.
```

Morosi--Pizzocchero Definition 4.1 uses

```text
P(v,w)=-L(v dot grad w),
e(c)=c_t-Delta c-P(c,c)=-g_2.
```

Thus the report has no sign error. The sign disappears under both residual norms,
but it was nevertheless reconstructed correctly.

Both source families use ordinary `L2` measure. Morosi--Pizzocchero make the
normalization explicit with the orthonormal expansion

```text
f=(2pi)^(-3/2) sum_k f_k exp(i k.x).
```

For B125's normalized-Haar coefficients, source Sobolev norms are therefore
`(2pi)^(3/2)` times the B125 norms. A quadratic bilinear constant gains the same
single factor after one norm on the left cancels against two on the right. The
conversion direction in B132 is correct:

```text
k_N  =72*2^(3/4)*(2pi)^(3/2),
G3_N =(219/500)*(2pi)^(3/2),
K3_N =(323/1000)*(2pi)^(3/2).
```

The Dashti--Robinson PDF gives `k=72*2^(3/4)`. The two constant papers give the
certified upper approximants `G3^+=0.438=219/500` and
`K3^+=0.323=323/1000`; these are safe constants, not sharpness claims.

At viscosity one, zero forcing, and zero datum error, (6.2) is exactly

```text
E1(T)<k_N^(-1)(27T)^(-1/4) exp(-beta1(T)),
beta1=(27k_N^4/4)I4+(k_N^2/2)I12.
```

Morosi--Pizzocchero Proposition 4.4, (4.19)--(4.22), at `n=3` gives exactly

```text
R'=(-1+G3_N||c||_H3+K3_N||c||_H4)R
   +G3_N R^2+||g_2||_H3,
R(0)=0
```

for the least equality control with tautological estimators. B125 supplies a global
smooth, mean-zero `c_2`, so the qualitative regularity assumptions hold; the datum
errors vanish because `c_2(0)=U0`.

## 3. Exact launch reconstruction and digest independence

The replay reconstructs the 44 B56 rows as literal Gaussian rationals and uses its
own Leray projection, curl, convolution, band projection, Laplacian, and exact field
digest. It imports no B96 or B116 constructor and no repository Python module.

An independent comparison against the permanent B56 constructor gave exact field
equality, not merely equal counts. A separate permanent exact-convolution
implementation then reproduced

```text
U0 count       44
U0 digest      090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4
Q(U0,U0) count 622
g_2'(0) count  160
g_2'(0) digest 3d52f95a5b5655b79fc5a90306e0f1df66a4d8258659fd5f2cfac216d4992508
```

It also independently reproduced the selected scalar

```text
k*=(6591,2197,3), component index 1, real part,
A=30889936520125956292726796700/3979371285238477>0.
```

Enumerating all nonzero real and imaginary scalar components confirmed that this
absolute value is maximal. The positive representative is deterministic under the
replay's tie break. The exact second launch jet replayed with 2,952 modes, digest

```text
4cc35e203f0fa0dc9e997dea60b3c4c2a0efee88d6de0855e4f01035178b3908,
```

and the printed selected component. Its real part divided by `A` is exactly
`-96536190`. This second launch jet is only a diagnostic cross-check; the proof uses
the uniform interval cap below.

The canonical replay digest is not self-referential: it hashes the canonical payload,
which excludes `EXPECTED_REPLAY_DIGEST`, and is then compared with the frozen
literal. The payload includes the sorted source locks, signs, launch and jet digests,
selected witness, exact local cap quantities, center-persistence quantities, and both
criterion classifications. Independently changing a material payload bit produced a
different digest and a hard failure. The supplied external SHA-256 locks separately
protect the replay program bytes; the internal payload digest is not being
misrepresented as a self-hash.

## 4. Wiener and Dini estimates

For

```text
W_s(u)=sum_(k!=0)|k|^s|u_k|_2,
```

the coefficient formula for `Q(u,v)=P_sigma(u cross curl v)`, contraction of Leray,
and

```text
|p+q|^s<=2^(s-1)(|p|^s+|q|^s)
```

give, with the reported direction,

```text
W_s(Q(u,v))
 <=2^(s-1)[W_s(u)W_1(v)+W_0(u)W_(s+1)(v)]  (s>=1),
W_0(Q(u,v))<=W_0(u)W_1(v).
```

There is no volume factor in these normalized coefficient convolutions. The rational
majorant `Y_s` is valid because `ceil(|k|)^s>=|k|^s` and the componentwise complex
`l1` norm dominates the Euclidean vector norm.

Letting `y=W_5(c)` and `z=W_7(c)`, mean zero gives `W_0,W_1<=y`, while
Cauchy--Schwarz gives `W_6<=sqrt(yz)`. The coefficientwise dissipative Dini estimate
is therefore

```text
D^+y<=-z+16y^2+16y^(3/2)sqrt(z)
     <=-z/2+16y^2+128y^3
     <=144y^3
```

on the only comparison branch where `y>=1`. That branch qualification is sufficient:
any first contact with the comparison solution occurs at its value, which starts at
the enormous `Y5>1`. Smoothness of `c_2` justifies the coefficientwise Dini argument;
the horizontal-Galerkin/lower-semicontinuity alternative gives the same bound.

For `q'=144q^3`, `q(0)=Y5`,

```text
q(t)=Y5/sqrt(1-288Y5^2 t).
```

At `tau5=1/(576Y5^2)`, `q=sqrt(2)Y5<2Y5=B`, so the asserted
`W_5(c(t))<=B` on `[0,tau5]` is conservative and correct.

The subsequent estimates preserve every derivative and comparison direction:

```text
W_j(c')<=P_j=B+2^j B^2,                       j=0,1,2,3,
W_0(c'')<=C0=P2+B(P0+P1),
W_1(c'')<=C1=P3+B(P0+2P1+P2),
|Re (g_2'')_(k*,1)|<=M=C0 B+2P0P1+B C1.
```

The first line uses `W_(j+2)(c)<=W_5(c)` and the `s=0`/`s>=1` convolution
bounds. The two `c''` lines correctly account for `Delta c'`, `Q(c',c)`, and
`Q(c,c')`. The last line correctly accounts for
`Q(c'',c)+2Q(c',c')+Q(c,c'')`; the exterior projection is contractive.

With

```text
delta=min(tau5,A/(2M))=1.172885089791367...e-96,
```

the exact cap gives

```text
|f'(t)-A|<=Mt<=A/2,
f'(t)>=A/2,
f(t)>=At/2
```

for the selected real component `f`. Since

```text
|k*|^2=48268099,
6947^2<|k*|^2<6948^2,
```

one scalar component yields

```text
E1(T)>=6947*A*delta^2/4=:E_*>10^(-200)
```

for every requested `T>=T3`. No Hermitian-pair factor, Parseval factor, square, or
square root is missing; using only one real component deliberately weakens the norm
lower bound.

## 5. Independent center-coefficient persistence

For the retained mode `k0=(6591,-2197,0)`, divergence freedom changes the
convective factor from `c_p dot q` to `c_p dot k`. Cauchy--Schwarz in the convolution
index and contraction of Leray give

```text
|Q(c,c)_k|_2<=|k| ||c||_2^2.
```

B125's exact energy identity and exact launch norm give
`||c(t)||_2<=||U0||_2<868277`. Therefore the real component initially equal to
`-402051` has the uniform derivative cap

```text
P=48268090*868277+6948*868277^2
 =5280041656150022.
```

At

```text
eta=402051/(2P)=3.807271099193924...e-11,
```

the fundamental theorem of calculus gives, throughout `[0,eta]`,

```text
|Re(c_(k0))_1|>=402051/2,
||c||_H1>=6947*402051/2,
||c||_H4>=6947^4*402051/2.
```

This does not assume that a shear coefficient follows a pure heat equation. It uses
only the energy identity and the coefficient ODE, and it is independent of the
`W_5` bootstrap. The replay verifies the necessary exact ordering `delta<eta<T3`.

## 6. Dashti--Robinson failure

The center persistence gives

```text
I4(T3)>=eta*(6947*402051/2)^4=:I_*.
```

Using `k_N>1000` and `I12>=0`,

```text
beta1(T3)>(27*10^12/4)I_*>1000.
```

The exact replayed lower bound is approximately `9.7748786466e38`; the proof uses
only the exact comparison with 1000. For every requested `T>=T3`, exact elementary
comparisons give

```text
(27T)^(-1/4)<20,
k_N^(-1)(27T)^(-1/4)<1/50,
exp(-beta1(T))<10^(-200).
```

The last inequality follows strictly from `beta1>1000` and `e^5>10`. Hence the DR1
right side is below `(1/50)10^(-200)`, while `E1(T)>10^(-200)`. The strict DR1
gate is false at `T3=3e-7`, `T35=3.5e-7`, `T4=4e-7`, and `T6=1e-6`.

## 7. Morosi--Pizzocchero Riccati failure

The least equality control is nonnegative by scalar comparison with zero. On
`[0,eta]`, `K3_N>4` and the single H4 coefficient give

```text
-1+G3_N||c||_H3+K3_N||c||_H4
 >=a0=4*(6947^4*402051/2)-1>0.
```

Since `delta<eta`, dropping only nonnegative terms on `[0,delta]` yields

```text
R(delta)>=integral_0^delta ||g_2||_H3 dt
        >=6947^3*A*delta^2/4
        =6947^2 E_*>10^(-200).
```

If the equality solution blows up before `eta`, failure is already proved. Otherwise,
on `[delta,eta]`, the positive linear coefficient gives

```text
R(eta)>=R(delta)exp(a0(eta-delta)),
a0(eta-delta)>4000,
R(eta)>10^200.
```

After `eta`, nonnegative growth and source terms may be discarded and `G3_N>6`
gives

```text
R'>=-R+6R^2.
```

The equality comparator from `R0>10^200` blows up after

```text
-log(1-1/(6R0))<2/(6R0)<1/(3*10^200).
```

The exact replay verifies

```text
eta+1/(3*10^200)<T3.
```

Thus the least equality control blows up before `T3`. Any pointwise larger valid
estimators increase the nonnegative source/growth terms, and any Proposition 4.4
control supersolution dominates the corresponding equality solution until its
maximal time. It cannot remain finite through `T3` while dominating a comparator
tending to positive infinity. This correctly excludes MP3 certification at every
listed endpoint.

## 8. Frozen replay, quality gates, and hostile mutations

The required replay command was run from the repository root:

```text
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python /tmp/b132_b125_c2_replay.py
```

It exited zero and emitted

```text
schema                              b132-b125-c2-local-wiener-replay-v1
replay_digest                       8a3248591b956ca0f426fa50911cfc35606d3fd80231e766696ddc59b52929ed
delta_decimal                       1.17288508979136712e-96
E1_lower_decimal                    1.85460229272707584e-176
beta1_lower_decimal                 9.77487864656898123e+38
MP3_linear_exponent_lower_decimal   7.13040404599454956e+10
MP3_blowup_time_upper_decimal       3.80727109919392399e-11
```

All decisive branches use `Fraction`, integers, or `math.isqrt`. Binary64 appears
only in diagnostic formatting after the exact decisions.

The permanent independent B125 checks for the exact datum, launch zero, source
oracles, and residual signs passed:

```text
3 passed, 15 deselected
```

The scratch script passed both repository quality gates:

```text
.venv/bin/ruff check /tmp/b132_b125_c2_replay.py
All checks passed!

.venv/bin/ruff format --check /tmp/b132_b125_c2_replay.py
1 file already formatted
```

Hostile in-memory mutations were piped to Python without changing either frozen
file. Every tested mutation exited nonzero at the intended gate:

| mutation | rejection |
| --- | --- |
| predecessor source SHA | `source hash drift` |
| one literal launch coordinate | `literal launch drift` |
| frozen first-jet digest | `g2'(0) drift` |
| DR residual-lower comparison direction | `exact local residual lower bound did not close` |
| MP linear-exponent comparison direction | `exact MP3 amplification/blow-up bound did not close` |
| material canonical-payload boolean | `canonical replay digest drift` |

These tests cover independent byte locks, field-oracle drift, strict comparison
directions, and payload-digest sensitivity. The external supplied SHA-256 remains the
authority for the frozen program bytes.

## 9. Final truth boundary

The frozen packet proves a center-specific local obstruction to two sufficient
a posteriori certification criteria with the B128 constants. It does not produce a
full-equation trajectory, a B95 endpoint trace, a continuation theorem, a no-go for
other centers or sharper criteria, a singularity or blow-up theorem, or any Clay
Millennium result.

Final disposition for the permanent narrow promotion: **GO**.

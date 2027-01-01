# B128: a posteriori strong-solution audit for the B125 vertical-band center

Date: 2026-08-29

## Verdict

**GO for the analytic a posteriori route and for designing a new outward
validator. NOT EXECUTABLE from the present B127-v2 contract or the present B128
scratch. UNDECIDABLE whether a future rigorous reconstruction will pass at
either B106 endpoint. NO-GO for claiming that B125 or B126 already supplies the
needed quantitative inputs.**

The weakest directly applicable published criterion found is Theorem 6.1 of
Dashti--Robinson. On the normalized `2pi` torus and at viscosity one it needs,
for a divergence-free approximate field `v` with `v(0)=U0`, only

```text
E1  = integral_0^T ||r_v||_H1 dt,
I4  = integral_0^T ||v||_H1^4 dt,
I12 = integral_0^T ||v||_H1 ||v||_H2 dt,

r_v = v_t-Delta v-Q(v,v).
```

These three directed integrals are structurally computable for a finite,
continuously reconstructed field. No such outward reconstruction or integration
procedure exists in B127-v2 or in this scratch. A separate
`integral ||r_v||_L2^2` bound can ledger the theorem's residual-space hypothesis.
Crucially, once a future validator exists, `v` need not first be proved to equal,
or even to approximate, the infinite-horizontal B125 solution. The total residual
`r_v` can include the output-projection defect, horizontal truncation,
time-reconstruction error, and rigorous arithmetic enclosure all at once. This
eliminates the proposed intermediate mathematical task of certifying an infinite
horizontal tail for the projected center before invoking an existence theorem;
it does not eliminate the need for a complete finite-reconstruction certificate.

The criterion is nevertheless extraordinarily ill-conditioned for this datum.
The permanent B125 estimates alone do not give an `H1` residual bound, and their
global `H1` constant is astronomically too large to make the exponential gate
informative. Direct launch scales also make a pass at `T35=3.5e-7` or
`T4=4e-7` look very unlikely. This is not a proof that the exact criterion fails:
upper bounds cannot prove such a failure, and no certified lower bound on the
full residual integral over either interval presently exists.

For a B106/B95 endpoint handoff rather than existence alone, the `H1` error
delivered by Dashti--Robinson Theorem 6.1 is too weak to control all three Wiener
coordinates. Theorem 6.2 would deliver an `H2` error but leaves its constants
`c,c'` unevaluated in that paper. Morosi--Pizzocchero Proposition 4.4 is fully
constant-bearing at integer order `n=3`, using the published certified upper
constants `G3=0.438`, `K3=0.323`; it asks for an `H3` residual and `H3/H4` center
norms and is quantitatively still harsher. It too lacks a frozen outward
reconstruction, quadrature, and scalar comparison implementation.

Nothing here proves a B56 trajectory, a B95 entry, arbitrary-data regularity,
blowup, or a Clay-problem conclusion.

## 1. Primary sources and exact locations

Only primary sources were used.

1. Masoumeh Dashti and James C. Robinson, *An a posteriori condition on the
   numerical approximations of the Navier-Stokes equations for the existence of
   a strong solution*, arXiv:math/0701341:
   <https://arxiv.org/abs/math/0701341>.
   Downloaded PDF SHA-256:
   `e26208c756d7cfa1021b9cff8dd9cb698f98609c20d1ee01aa4d8dbb17750264`.
   The functional setting and norms are on PDF pp. 1--2; nonlinear inequalities
   and `k` are on pp. 3--4; Theorem 4.1 and its proof are on pp. 5--6;
   Theorem 6.1 and gate (6.2) are on p. 10; Theorem 6.2 and gate (6.4) are on
   p. 12. The explicit periodic-cube value `k=72(2^(3/4))` is repeated on p. 13.

2. Carlo Morosi and Livio Pizzocchero, *Smooth solutions of the Euler and
   Navier-Stokes equations from the a posteriori analysis of approximate
   solutions*, arXiv:1405.3421v4:
   <https://arxiv.org/abs/1405.3421>.
   Downloaded PDF SHA-256:
   `8dc5ab466febfce92d18005843a9cbdfdb68dd3d7ef6cdea101c8190e200abc3`.
   The torus Fourier and Sobolev normalization is in (2.1)--(2.2), PDF p. 4;
   the basic and Kato inequalities are (2.7)--(2.10), pp. 4--5; approximate
   solution/error/growth estimators are Definition 4.1, p. 7; the control
   inequalities and conclusion are Proposition 4.4, (4.19)--(4.25), pp. 9--10;
   the lattice-sum formulas for constants are (A.1)--(A.4), p. 15.

3. Carlo Morosi and Livio Pizzocchero, *On the constants in a Kato inequality
   for the Euler and Navier-Stokes equations*, arXiv:1009.2051:
   <https://arxiv.org/abs/1009.2051>.
   Downloaded PDF SHA-256:
   `38c142b1f13f6c858a711b791b27354413092071ae4e3e086aab6187caaeab78`.
   The certified three-dimensional order-three upper value is
   `G3^+=0.438` in (3.21), with its computation in Appendix C, especially
   (C.2)--(C.8).

4. Carlo Morosi and Livio Pizzocchero, *On the constants in a basic inequality
   for the Euler and Navier-Stokes equations*, arXiv:1007.4412:
   <https://arxiv.org/abs/1007.4412>.
   Downloaded PDF SHA-256:
   `92e36367f7512ed5e1c4f70137208ff88a67dbca14c593e0530802ac11107ffd`.
   The certified three-dimensional order-three upper value is
   `K3^+=0.323` in (3.23), with its computation in Appendix C,
   (C.10)--(C.16).

The constants `0.438` and `0.323` are published safe upper approximants, not
claims of sharpness.

## 2. Common torus normalization

B125 uses normalized Haar measure on

```text
T3=(R/2pi Z)^3,
||f||_(Hm,N)^2=sum_(k != 0)|k|^(2m)|f_k|^2
```

when `f=sum f_k exp(ik.x)`. Put

```text
V=(2pi)^3.
```

Both source families use ordinary `L2` measure. Morosi--Pizzocchero make this
explicit by writing

```text
f=(2pi)^(-3/2) sum f_k exp(ik.x),
||f||_Hm^2=sum |k|^(2m)|f_k|^2.
```

Thus, for the same physical field,

```text
||f||_(Hm,source)=sqrt(V)||f||_(Hm,N).
```

A quadratic bilinear constant therefore converts as

```text
C_N=sqrt(V) C_source.
```

For Dashti--Robinson's explicit minimal-regularity constant,

```text
k_source=72*2^(3/4),
k_N=72*2^(3/4)*(2pi)^(3/2)=1907.1058384803214... .
```

For the order-three Morosi--Pizzocchero gate, safe normalized constants are

```text
G3_N=(219/500)*(2pi)^(3/2)=6.898329...,
K3_N=(323/1000)*(2pi)^(3/2)=5.087124... .
```

Mixing the published constants with B125's normalized norms without this volume
conversion would make the gate wrong.

## 3. Dashti--Robinson Theorem 6.1: the weakest existence gate

Their notation is

```text
A=-P_sigma Delta,
B(u,u)=P_sigma[(u dot grad)u]=-Q(u,u),
||u||_m=|A^(m/2)u|.
```

For mean-zero periodic fields this is the homogeneous Sobolev norm. Their
Theorem 6.1 assumes

```text
u0 in V,
v in L_infinity(0,T;V) intersect L2(0,T;V2),
v_t+Av+B(v,v) in L1(0,T;V) intersect L2(0,T;H).
```

At viscosity one and zero forcing, with `v(0)=U0`, set in normalized norms

```text
D1(t)=||v(t)||_H1,
D2(t)=||v(t)||_H2,
eps1(t)=||v_t-Delta v-Q(v,v)||_H1,

E1 = integral_0^T eps1(t) dt,
I4 = integral_0^T D1(t)^4 dt,
I12= integral_0^T D1(t)D2(t) dt,

beta1=(k_N^2/2)[(27k_N^2/2)I4+I12].
```

Equation (6.2) becomes exactly

```text
E1 < (1/k_N)(1/(27T))^(1/4) exp(-beta1).                 (DR1)
```

If (DR1) holds, a full periodic Navier--Stokes strong solution with datum `U0`
exists through `T`. The proof of Theorem 4.1 plus Lemma 2.1 also gives an
explicit `H1` error bound. With

```text
den1=1-27 k_N^4 T exp(4beta1) E1^4 > 0,
```

one may take

```text
||u(T)-v(T)||_H1 <= exp(beta1) E1/den1^(1/4).             (DR1-error)
```

The published theorem only needs the three directed integrals in (DR1) for its
scalar inequality. For a finite reconstruction, residual membership is automatic
if the reconstruction is genuinely `C1` in time. A future fail-closed validator
should still record

```text
J0=integral_0^T ||r_v||_L2^2 dt
```

as a finite directed upper bound, so the `L2_t H` part of the hypothesis is
explicit rather than inferred from floating samples.

### Direct-reconstruction consequence

There are two valid choices:

1. `v=c_2`, the exact B125 center. Then `r_v=-g_2` and the criterion reads
   directly on the exact projected source. Quantitative use requires rigorous
   time integrals for the infinite-horizontal solution, which B125/B126 do not
   provide.
2. `v=v_B127`, a finite Fourier/time reconstruction generated while solving the
   five-grade projected system. Then `r_v` is recomputed against the *full*
   Navier--Stokes operator. No theorem requires a preliminary proof that
   `v_B127=c_2`. The total residual already charges the vertical portal,
   horizontal cutoff, time discretization, and arithmetic enclosure.

Choice 2 is strictly cleaner for a future validator. It also means that a failed
projected-center tail gate need not automatically abort the a posteriori test;
only failure to enclose the full residual and growth integrals must abort it.

## 4. What Theorem 6.1 does not give for B106

The error bound (DR1-error) is in `H1`. It certifies a full strong trajectory
through `T`, but it does not by itself place the endpoint in B95's Wiener basin.
In three dimensions, `H1` does not dominate the non-horizontal coefficient
`l1` norm `R`, and on the one-dimensional shear line it does not dominate the
derivative-weighted `l1` norm `D`.

Thus:

```text
DR Theorem 6.1: GO for finite-time strong existence;
DR Theorem 6.1 alone: NO-GO for a B106 -> B95 endpoint handoff.
```

The existence result would still be a genuine extension of the currently proved
B93 time `2003/1920000000000000`, if it reaches either B106 time. It simply would
not prove global continuation without another endpoint estimate.

## 5. Dashti--Robinson Theorem 6.2: an H2 endpoint route with missing constants

For the periodic domain, Theorem 6.2 assumes

```text
v in L_infinity H2 intersect L2 H3,
r_v in L1 H2 intersect L2 H1.
```

With equal initial data, its gate is

```text
E2=integral_0^T ||r_v||_H2 dt,
beta2=integral_0^T (c_N+c'_N)||v||_H3 dt,

E2 < (1/c_N)sqrt(2/T) exp(-beta2).                       (DR2)
```

The displayed initial discrepancy in published equation (6.4) is squared; it is
zero here, so the distinction from the unsquared quantity in Theorem 4.2 has no
effect on this application.

The proof supplies

```text
den2=1-(c_N^2 T/2)exp(2beta2)E2^2 > 0,
||u(T)-v(T)||_H2 <= exp(beta2)E2/sqrt(den2).              (DR2-error)
```

The paper tracks `c,c'` through inequalities (3.2)--(3.3) but does not publish
numerical values. It only says they depend on Sobolev constants and can be
computed. Therefore (DR2) is structurally applicable but not yet a fail-closed
numerical test from that source alone. Supplying independently certified periodic
values of `c,c'` is an additional theorem task, not a runtime detail.

If an `H2` endpoint error `W2` is certified and the reconstruction remains in the
exact B56 rank-three lattice, the following homogeneous embeddings apply to the
error `e=u-v`. For the shear line, Cauchy--Schwarz gives

```text
A(e) <= (pi^2/sqrt(45)) W2 =1.471... W2,
D(e) <= (pi/sqrt(3)) W2   =1.813... W2.
```

The non-horizontal estimate must be derived in the homogeneous norm used by
Dashti--Robinson and Morosi--Pizzocchero rather than cited from B96's
inhomogeneous `(1+|k|^2)^2` definition. Write every B56-lattice mode as

```text
k=a(-46,9,0)+b(9,46,0)+m(0,0,1),
|k_h|^2=2197(a^2+b^2).
```

For a non-horizontal field, Cauchy--Schwarz in the homogeneous `H2` norm gives

```text
R(e)^2
 <= ||e||_H2^2 C_Gamma^2,
C_Gamma^2
 =sum_((a,b)!=0,m in Z)[2197(a^2+b^2)+m^2]^-2.
```

For `C=2197(a^2+b^2)`, monotone integral comparison gives

```text
sum_(m in Z)(C+m^2)^-2 <= C^-2+pi/(2C^(3/2)).
```

Grouping `(a,b)` by `j=max(|a|,|b|)`, using the `8j` shell count,
`a^2+b^2>=j^2`, `sum j^-3<=3/2`, `sum j^-2<=2`,
`sqrt(2197)>46`, and `pi<22/7`, yields

```text
C_Gamma^2
 <=12/2197^2+176/(7*2197*46)
  =195268/777116249
  <1/63^2,

1/63^2-195268/777116249
 =299651/440624913183>0.
```

Therefore

```text
R(e)<W2/63.                                               (H2-lattice)
```

Abstract error allowances `A(e)<=3` and `A(e)<=1/2` would respectively follow
from

```text
W2<=3sqrt(45)/pi^2=2.0390494876...,
W2<=sqrt(45)/(2pi^2)=0.3398415812... .
```

These are generic error conversions only. They are **not** B106 remainder boxes,
because here `e=u-v_B127`, whereas B106 uses
`w_B106=u-(H+D1)`. Section 6 gives the required endpoint replacement.

## 6. Morosi--Pizzocchero Proposition 4.4: constant-bearing at n=3

For `d=3`, the proposition permits every real `n>5/2`. There is no attained
weakest order; `n=5/2+epsilon` is the infimal choice. The simplest integer and the
one with published numerical constants is `n=3`.

For a finite `C1` B127 reconstruction define normalized estimators

```text
eps3(t)=||r_v(t)||_H3,
D3(t)=||v(t)||_H3,
D4(t)=||v(t)||_H4,
delta3=||v(0)-U0||_H3=0.
```

With the safe constants from Section 2, integrate the outward-rounded scalar
Riccati problem

```text
R3' = -R3 +(G3_N D3+K3_N D4)R3+G3_N R3^2+eps3,
R3(0)=0.                                                  (MP3)
```

If the certified upper solution remains finite through `T`, Proposition 4.4 gives

```text
full smooth solution through T,
||u(t)-v(t)||_H3 <= R3(t).
```

Since `||e||_H2<=||e||_H3` on the mean-zero `2pi` torus, the homogeneous
embeddings above apply with `W2=R3(T)`. Unlike Dashti--Robinson Theorem 6.2,
this gate has published numerical constants. Its price relative to DR1 is two
additional spatial derivatives on the total residual and two additional
derivatives on both center growth norms.

A future validator should not replace (MP3) with a coarser closed-form integral
criterion. The scalar control ODE itself is the least-coarse form of the
published proposition. Pointwise outward envelopes for `eps3,D3,D4` on each
time cell, followed by a separately verified interval Riccati comparison, would
preserve more information than global suprema. No such comparison
implementation is present now.

### Correct endpoint handoff relative to `v_B127`

The recommended route is to bypass the old B106 center and evaluate B95 directly.
At the terminal time, rigorously enclose

```text
A_v=A(v_B127(T)),
D_v=D(v_B127(T)),
R_v=R(v_B127(T)).
```

If DR2 or MP3 gives `||u(T)-v_B127(T)||_H2<=W2`, form the total corners

```text
A_total <= A_v+(pi^2/sqrt(45))W2,
D_total <= D_v+(pi/sqrt(3))W2,
R_total <  R_v+W2/63.                                    (endpoint-direct)
```

Insert directed upper bounds for these totals directly into the exact permanent
B95 function

```text
G_B95(c0;A,D,R)
 =c0+(A+R)/23+2D/2197+(6429/1162213)R^2/c0
```

for a predeclared rational `c0`, and require a strictly positive outward lower
bound for `1-G_B95`. This is the preferred endpoint certificate.

The literal B106-box alternative needs an additional center-difference proof.
Certify

```text
C2>=||v_B127(T)-(H+D1)(T)||_H2.
```

Then only `W2+C2`, not `W2`, bounds the homogeneous `H2` norm of
`w_B106=u-(H+D1)`. Apply all three embeddings to `W2+C2`. A sharper alternative
is to enclose `A,D,R` of `v_B127-(H+D1)` directly and add those three differences
componentwise. `R3(T)` alone is never a B106 handoff.

## 7. Comparison with permanent B125/B126 facts

B125 proves the exact projected center is globally smooth and gives

```text
integral ||c||_L4^4,
sup ||c||_H1^2,
integral ||c||_H2^2.
```

B126 proves

```text
g in L2 H^-1,
g in L2 L2 with an enormous bound,
relative energy only in L_infinity L2 intersect L2 H1.
```

Neither packet bounds the `L1 H1` residual required by (DR1), the `L1 H2`
residual required by (DR2), or the `H3` residual and `H3/H4` growth needed by
(MP3). Smoothness of `c` makes all these quantities finite on a fixed interval,
but qualitative finiteness is not an executable inequality.

The B125 global `H1` estimate contains

```text
B=(2025/32)*(7744/49)^2*||U0||_L2^4
 =8.98351613627841e29...,
sup ||c||_H1^2 <= ||U0||_H1^2 exp(B).
```

Thus even the derived bound

```text
integral ||c||_H1^4
 <= [sup ||c||_H1^2] integral ||c||_H1^2
 <= (||U0||_H1^2 exp(B)) ||U0||_L2^2/2
```

makes the right side of (DR1) effectively `exp(-exp(B))`. B125 also lacks an
explicit `H1` bound on `g`, so it cannot populate the left side. The correct
classification is:

```text
B125-only use of a posteriori criteria: NO-GO as an executable proof;
actual criterion for the exact c2: UNDECIDABLE from B125/B126.
```

The crude constants do **not** prove mathematical impossibility. They are upper
bounds used to lower-bound a sufficient threshold. Failure of those bounds to
close says nothing conclusive about the actual integrals.

## 8. Direct launch scale audit

As a diagnostic only, direct reconstruction of the permanently locked 44-mode
datum gives normalized homogeneous norms

| quantity | value |
| --- | ---: |
| `||U0||_L2` | `8.68276793212969e5` |
| `||U0||_H1` | `6.44419022710128e9` |
| `||U0||_H2` | `5.47419889568988e13` |
| `||U0||_H3` | `5.80012974110288e17` |
| `||U0||_H4` | `7.31385030279045e21` |

The same exact Fourier summation applied to B125's locked `g_2'(0)` field gives

| quantity | value |
| --- | ---: |
| `||g_2'(0)||_L2` | `3.11574383636704e13` |
| `||g_2'(0)||_H1` | `3.30132775689662e17` |
| `||g_2'(0)||_H2` | `4.16351377629429e21` |
| `||g_2'(0)||_H3` | `5.71350429237404e25` |

These higher weighted values are diagnostics derived in this audit, not new
permanent oracles. The sealed facts used are `g_2(0)=0` and the exact locked
160-mode `g_2'(0)` field.

For (DR1), the coefficient of `D1^4` in `beta1` is

```text
27 k_N^4/4 =8.92900272894296e13... .
```

At launch its instantaneous product with `||U0||_H1^4` is about
`1.54e53`. A formal first-jet estimate for the residual integral gives

```text
(1/2)||g_2'(0)||_H1*T35^2 ~=2.02e4,
(1/2)||g_2'(0)||_H1*T4^2  ~=2.64e4.
```

For (MP3), the launch linear coefficient is already dominated by

```text
K3_N ||U0||_H4 ~=3.72e22.
```

The high packet dissipates on a time scale near the inverse square of its large
horizontal frequencies, so multiplying launch values by the entire B106 horizon
would be an invalid estimate. Even allowing for rapid heat decay, these scales
show why global/supremum bounds will not work and why a pointwise, strongly
dissipation-aware validator is mandatory.

This evidence makes a pass at `T35` or `T4` **heuristically very implausible** for
these classical positive-norm criteria. It is not a rigorous NO-GO because:

1. the residual integral currently has no certified positive lower bound through
   either endpoint;
2. the center growth integrals currently have no certified lower bounds strong
   enough to compare with that residual; and
3. Taylor first jets without a remainder enclosure cannot decide a finite-time
   inequality.

The exact applicability classification is therefore UNDECIDABLE, not NO-GO.

## 9. Required new B127-v3/B128 validator contract

This route is not a small amendment to the frozen B127-v2 checkpoint contract.
B127-v2 has no exact continuous-time reconstruction, full residual-support proof,
outward norm integration, or interval transcendental layer. Its bytes must not be
edited in place. Before any DR1 or MP3 run, create a separately named and
byte-locked B127-v3/B128 schema, obtain an exact-byte independent review, and run
a fresh resource/capacity preflight.

The new contract must freeze all of the following before reading a gate result.

### 9.1 Exact dyadic `C1` reconstruction

- Every accepted state coefficient and endpoint time derivative is an exact
  dyadic rational, interpreted from a canonical fixed-width byte encoding rather
  than from a binary64 decimal rendering.
- Every time endpoint is an exact rational tick. On each cell, `v(t)` is the
  unique cubic Hermite polynomial determined by the two exact endpoint states
  and endpoint derivatives.
- Adjacent cells must share byte-identical endpoint values and derivatives.
  Either mismatch is fatal. This proves a global `C1` reconstruction rather than
  a list of sampled states.
- The reconstruction must preserve exact Hermitian symmetry, zero mean, Leray
  transversality, the predeclared B56 lattice, and `v(0)=U0`. Each property has a
  mutation test.
- The schema locks the state source hashes, timestep accept/reject history,
  quantization rule, coefficient ordering, time-cell ordering, and reconstruction
  digest. No post hoc amplitude threshold may delete a coefficient.

### 9.2 Full undealiased residual support

- Freeze the exact spatial support `S` of the reconstructed field on each cell.
  Form `Q(v,v)` on the complete doubled Minkowski support `S+S` in physical
  Fourier coordinates.
- Compute every coefficient of
  `r_v=v_t-Delta v-Q(v,v)` on the union of the linear support and `S+S`.
  A solver mask, strict-dealias grid, aliased FFT cancellation, discarded outer
  mode, or checkpoint-only nonlinear evaluation is not authority for the
  residual.
- Exact sparse convolution is the preferred reference. An interval FFT is
  permitted only with a separately reviewed rounding theorem that encloses every
  exact output coefficient on the full support and an exact physical/FFT index
  map.
- The certificate records support counts and canonical Merkle/digest roots for
  state, derivative, nonlinearity, and residual coefficient polynomials on every
  cell. Nonzero discarded support is fatal.

### 9.3 Outward Sobolev norms and time integrals

For each state or residual polynomial `f(t)` and each required
`m in {0,1,2,3,4}`, construct an outward range enclosure for

```text
F_m(t)=sum_(k!=0)|k|^(2m)|f_k(t)|^2.
```

The sum is polynomial with rational coefficients. Its range proof must be frozen:
for example exact Bernstein conversion/subdivision with a rational stopping rule,
or another reviewed polynomial range algorithm. Each square root and product is
then evaluated by directed interval arithmetic; sampled extrema are forbidden.

Freeze one of these integration authorities before launch:

1. a validated cell quadrature with an explicit derivative-remainder theorem and
   directed accumulation; or
2. a coarser exact range charge such as
   `cell_length*sqrt(sup_cell F_m)`.

It must emit rational upper endpoints for

```text
E1=integral ||r_v||_H1,
I4=integral ||v||_H1^4,
I12=integral ||v||_H1||v||_H2,
J0=integral ||r_v||_L2^2.
```

For MP3 it must additionally enclose `eps3,D3,D4` on every cell. The scalar
Riccati layer needs a separately proved comparison integrator whose accepted
upper solution dominates (MP3) continuously across each cell. Calling an
ordinary interval ODE library is not, by itself, that proof.

### 9.4 Directed irrational and transcendental comparison

The schema fixes interval algorithms, precision escalation, and termination
rules for `pi`, square roots, logarithms, and exponentials. Constants
`sqrt(V),k_N,G3_N,K3_N` are stored as directed rational intervals, not decimals.
Evaluate DR1 through the lower log margin

```text
log_margin_DR1
 =-log(k_N)-(1/4)log(27T)-beta1-log(E1).
```

Acceptance requires a strictly positive rational lower endpoint. `E1=0` is
accepted only if every exact residual coefficient polynomial is identically zero.
The endpoint B95 test uses (endpoint-direct) and a strictly positive directed
lower bound on `1-G_B95`; it must not substitute an MP3 error relative to
`v_B127` into a B106 box.

### 9.5 New schema, payload, and resource preflight

The B127-v3/B128 schema must import a completed state evolution only through
exact state/step hashes and process each accepted cell before its endpoint data
is discarded. It emits bounded certificate rows; it must not require retaining
all dyadic coefficient polynomials in memory.

Before launch, recompute and freeze:

- maximum state-support and doubled-support coefficient counts;
- exact bytes per dyadic coefficient, endpoint state, derivative, polynomial,
  interval row, digest/Merkle node, and final payload;
- maximum simultaneously live cells and coefficient arrays;
- peak RAM, scratch disk, final artifact size, wall-clock, and branch/subdivision
  limits;
- the exact Python/dependency/toolchain environment and source hashes;
- failure behavior when any cap is reached.

The preflight must prove all maxima fit the declared caps with headroom. A
streaming claim without byte arithmetic is a contract failure. B127-v2's prior
capacity result does not transfer because the reconstruction, doubled residual
support, range proof, quadrature, and transcendental ledgers are new payloads.

### 9.6 Early-failure grammar

Stop and report a valid route-level failure if any of the following occurs:

- the dyadic `C1` joins, source hashes, environment, or payload integrity fail;
- exact full residual support cannot be enclosed independently of solver aliasing;
- a range, norm, quadrature, or transcendental interval is non-finite;
- a declared RAM, disk, time, subdivision, or payload cap is reached;
- the rigorously accumulated lower `log_margin_DR1` is nonpositive at an
  intermediate endpoint and monotone adverse accumulation to the fixed final
  time proves it cannot recover;
- the MP3 comparison enclosure blows up; or
- the final direct B95 total-corner margin is not strictly positive.

Do not let a cheap DR1 screen bypass source, environment, reconstruction, or
payload-integrity phases. Do not retune `T`, norm order, cutoff, quantization,
subdivision rule, or reconstruction after reading a sign; each change is a new
predeclared schema and experiment.

## 10. Final truth boundary

Published a posteriori theory supplies a valid analytic route that could convert
a future rigorously reconstructed field guided by the B125 `K=2` center into a
full-B56 strong-solution certificate on a predeclared finite interval.
Dashti--Robinson Theorem 6.1 is the weakest audited existence gate.
Morosi--Pizzocchero Proposition 4.4 at `n=3` is the cleanest fully
constant-bearing endpoint-error gate. No outward validator implementing either
gate presently exists.

No audited inequality currently passes. B125/B126 alone do not furnish the
required residual/growth integrals. The crude B125 constants are quantitatively
vacuous but do not prove the exact gates impossible. At the B106 endpoints the
route remains rigorously UNDECIDABLE and numerically doubtful. No B56
trajectory, B95 entry, arbitrary-data regularity, blowup statement, global
regularity theorem, or Clay-problem solution follows.

# B88B Fourier-semigroup majorant scout

Date: 2026-08-29

## Verdict

**NO-GO for a closed certificate from the scalar Fourier-Wiener and analytic-semigroup
majorants tested here.**

There is nevertheless one substantive change of viewpoint.  The exact B56 datum is not best split
as heat plus a generic three-dimensional correction.  Its 40 `k_z=0` modes form an invariant
two-dimensional, three-component (2D3C) Navier--Stokes datum, while its four `k_h=0` modes form an
exact decaying horizontal heat shear.  The enormous planar--planar response can therefore be placed
inside a known global 2D3C background rather than charged to the three-dimensional error.

That decomposition removes the logical finite-time bridge assumption.  It does **not** yet close a
quantitative theorem for this datum.  A directly applicable Chemin--Gallagher perturbation theorem
has nonexplicit constants and an exponential stability loss in the planar-background size.  The
fully explicit scalar Wiener analogue derived below has the same structural loss and misses by an
astronomical margin.  A viable next attempt would have to validate the actual 2D3C trajectory and
its mode-resolved linear propagator, not replace that propagator by an absolute-value Gronwall
exponential.

This permanent audit preserves the scout's result and exact artifact hashes.  The `/tmp` programs
remain historical diagnostics rather than repository-owned theorem executables.  This report
proves no global result for the B56 datum, no arbitrary-data regularity, and no Clay Millennium
claim.

## Frozen inputs and scratch artifacts

The exact launch was reconstructed from

```text
18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d
  tests/test_b56_attenuated_two_scale_launch.py
```

The primary comparison source is J.-Y. Chemin and I. Gallagher, *On the global wellposedness of
the 3-D Navier--Stokes equations with large initial data*, Ann. Sci. ENS 39 (2006), 679--698:

```text
2a6d5b40821f5e0e818a3dee70dd34159d068a34112f18cd6188238a2dcb23b4
  b88b_chemin_gallagher_2006.pdf
4e38cafc1dac6279a063d3dc87d5bc6cd0b06ca16b185f5ccf37f31cff8dc2b1
  b88b_chemin_gallagher_2006.txt
```

The PDF was downloaded from
`https://www.numdam.org/article/ASENS_2006_4_39_4_679_0.pdf`.  In the frozen text extraction:

- lines 87--149 define the vertical mean `M`, heat fluctuation `u_F`, and forced 2D3C solution;
- lines 242--269 identify the perturbed system and its cross forcing;
- lines 568--610 state Theorem 4 and its Duhamel decomposition;
- lines 625--687 record the fixed-point lemma, time weight, and exponential loss;
- lines 939--966 apply Theorem 4 with zero initial perturbation and cross forcing.

Scratch programs used here are:

```text
3b72527e4efea1779a0efedee50c687c47cb9503d57b678e9968d8805e1b4d5d
  /tmp/b88b_launch_metrics.py
dfd75985335a17508eac46bec7706512ceb38d7095a07e8e37f50c9cf08b0a18
  /tmp/b88b_heat_linear_majorant.py
035a0b59e82c13f781bd2a1c1feea5c0c7d089d669cd5ff3cdba2ef277bd04f6
  /tmp/b88b_planar_shear_majorant.py
012aedbcdf004b8cd2192f469dd134d3028803d723e5eb087df3fc3b5fd3a639
  /tmp/b88_root_first_picard.py
cd8fd9af8b2a2e998b0148a2e5e8d6acb607cac76bc27619b87aa911589077b0
  /tmp/b88_root_cross_picard.py
1a5f6e37449640d3521e107f6a2350f4ed36da9f4f3090a94fc56595e994afc2
  /tmp/b88_root_launch_geometry.py
```

All numerical values from these scripts are diagnostics unless an exact rational inequality is
displayed explicitly.  The three `b88b_*.py` scripts pass focused Ruff and formatting checks.

## Fourier convention and exact launch quantities

For a mean-zero Hermitian divergence-free field, set

```text
||u||_{A^s} = sum_(k != 0) |k|_2^s |u_hat(k)|_2.
```

The Euclidean vector norm makes the Leray projector contractive.  For exact rational bookkeeping,
the scripts also use the fail-safe component box norm

```text
|z|_box = sum_(j=1)^3 (|Re z_j|+|Im z_j|),
|z|_2 <= |z|_box.
```

The exact 44-row box ledger has digest
`03d210b9276120b8e298382a2f8c2c109f7f79c2643f0f1eef0f7778160bf3a3`.
Its principal exact sums are

```text
A0_box = 94075756423248719872126 / 35814341567146293
       = 2626762.137923753...,

A2_box = 7088081614874018205171829987178 / 35814341567146293
       = 1.979118226028244e14... .
```

The corresponding binary64 Euclidean diagnostics are

```text
A0_2       = 2077634.5840216656,
A(-1)_2   = 273.7015750318125.
```

The critical norm is decisively large without relying on those floats.  Since a complex
three-vector has six real coordinates, `|z|_2 >= (2/5)|z|_box`, and since
`|k|_2 <= |k|_1`,

```text
||U0||_{A^-1}
 > (2/5) sum_k |U0_k|_box/|k|_1
 = 852729077114523827032456 / 7789726733879020166379
 = 109.46841991335087... .                                  (B88B.1)
```

A fail-safe upper bracket obtained from `|k|_2 >= |k|_infinity` is `364.1366462318711...`.

The four shear rows have exact box `A0=22/9`.  The 40-row complement has exact box

```text
31358556292360148208544 / 11938113855715431
=2626759.693479308... .
```

The complement's smallest occupied horizontal square is `48268090`, although the invariant
horizontal lattice

```text
Lambda=span_Z{(-46,9),(9,46)}
```

has abstract nonzero square gap `2197`.  The exact first nonlinear field already has 622 modes and
minimum nonzero horizontal square `15223013`; later interactions are not confined to the launch
gap.  Thus the initial `48268090` gap can sharpen an exact early-time center but cannot be used as
an invariant Poincare constant for every future nonmean mode.

## 1. Explicit whole-data semigroup contraction

Let

```text
H(t)=exp(t Delta)U0,
B(a,b)(t)=-integral_0^t exp((t-s)Delta)P div(a tensor b) ds,
u=H+w.
```

For every `tau>0`,

```text
||exp(tau Delta)P div(a tensor b)||_A0
 <= [max_(r>=0) r exp(-tau r^2)] ||a||_A0 ||b||_A0
 = (2e tau)^(-1/2)||a||_A0||b||_A0.
```

Hence on `C([0,T];A0)`,

```text
||B(a,b)|| <= K_T ||a|| ||b||,
K_T=sqrt(2T/e).                                             (B88B.2)
```

Writing

```text
w=F+Lw+B(w,w),
F=B(H,H),
Lw=B(H,w)+B(w,H),
```

and using only `a=||U0||_A0` gives `||F||<=K_T a^2` and `||L||<=2K_T a`.
The elementary quadratic fixed-point lemma closes precisely under the sufficient condition

```text
4 K_T a < 1.                                                (B88B.3)
```

Using the fail-safe box value, (B88B.3) permits only

```text
T < e/(32 A0_box^2) = 1.23113e-14...                       (diagnostic),
```

and the direct Euclidean diagnostic changes this only to `1.96791e-14`.  At the already validated
B80 physical endpoint `6.66983061143545e-13`, the box majorant product `4K_T A0_box` is `7.3605`,
not less than one.  This local algebra criterion therefore cannot even subsume the existing B80
window, much less reach the `10^-7...10^-6` heat layer.

## 2. Exact-heat-sensitive linear majorant

The preceding estimate discards the rapid modewise heat decay.  Keeping all 44 heat rates gives a
sharper explicit bound for either cross operator:

```text
J_box(t)
 = integral_0^t (2e(t-s))^(-1/2) ||H(s)||_{A0,box} ds
 = sqrt(2/e) sum_k |U0_k|_box/|k| D(|k|sqrt(t)),             (B88B.4)
```

where `D(x)=exp(-x^2) integral_0^x exp(y^2)dy` is Dawson's integral.  The sufficient linear gate is

```text
2 sup_(0<=t<=T) J_box(t) < 1.                               (B88B.5)
```

The binary64 scout finds the maximum `J_box=153.574...` near `1.58e-8`; its canonical output digest
is `4b7ce538b28c0f731e7518633d80e3bdba362c20906156040c345934b961b5e1`.
The rejection of (B88B.5) does not depend on the accuracy of that optimizer.  Since

```text
D(x)>=x exp(-x^2),
sqrt(2/e)>4/5,
exp(-x)>=1-x,
```

the exact launch sums at `t=10^-10` give

```text
J_box(10^-10)
 >= (4/5)10^-5(A0_box-10^-10 A2_box)
 = 466834741308806590258044085006411
   /22383963479466433125000000000000
 = 20.85576764530776... .                                  (B88B.6)
```

Thus the **chosen certified upper-majorant expression** has `2J_box>41.7` before the fast layer is
over.  This does not prove the true linearized operator has norm above one; it proves that the
absolute heat-sensitive Wiener estimate cannot certify otherwise.  Centering on the first Picard
iterate does not remove this linear obstruction, because its derivative at time zero still contains
the same heat-background cross operator.

## 3. Critical `A^-1` majorant

The derivative loss cancels in `A^-1`.  If

```text
y=||u||_A^-1, d=||u||_A^1, x=||u||_A^0,
```

then the Fourier equation and Cauchy--Schwarz give

```text
y'+d <= x^2 <= y d,
y'+(1-y)d <= 0.                                             (B88B.7)
```

Therefore the fully explicit classical Wiener condition `y(0)<1` yields global control.  The exact
lower bound (B88B.1) is more than 109, so this route is rejected by over two orders of magnitude.
Changing between common contraction normalizations only makes the smallness threshold stricter.

No time split repairs (B88B.7) without another theorem carrying the solution to the split time.
The heat curve has `A^-1` about `4.70` at `10^-7` and `2.24` at `2e-7`, but those are values of the
linear heat center, not enclosures of the nonlinear solution.

## 4. Why ordinary mode-dependent algebra weights do not unlock the gap

Let `omega` be a symmetric submultiplicative weight for a Hermitian Fourier algebra, normalized by
`omega(0)=1`.  Then

```text
1=omega(0)<=omega(k)omega(-k)=omega(k)^2,
```

so `omega(k)>=1`.  Any static symmetric Banach-algebra weight therefore increases, rather than
decreases, the enormous high-frequency launch norm.  Character weights `exp(lambda dot k)` do not
help either: a Hermitian pair contributes a factor
`exp(lambda dot k)+exp(-lambda dot k)>=2`.

Negative radial or negative lattice-coordinate weights would discount the launch, but fail exactly
on high-frequency cancellation `k+(-k)=0`; they are not convolution algebra weights.  Positive
analytic/Gevrey weights are legitimate but worsen the launch because its transformed coordinates
reach `|a|,|b|=754`.  The derivative-compensating `|k|^-1` weight is the strongest standard escape
from this obstruction, and (B88B.1) already rejects it.

This does not rule out a non-diagonal, mode-resolved propagator norm.  It rules out the simple claim
that the large physical `Lambda` gap alone makes an ordinary weighted `l1` contraction small.

## 5. The useful split: exact global 2D3C base plus shear

Let `M` be vertical averaging, not horizontal averaging, and decompose

```text
P0=M U0             (the 40 k_z=0 modes),
S0=(I-M)U0          (the four k_h=0 shear modes).
```

`P0` is an exact 2D3C datum and generates a unique global 2D3C solution `P(t)`.  `S(t)=exp(tDelta)S0`
is the explicit shear.  Since `S dot grad S=0`, the 2D forcing produced by the fluctuation vanishes.
Writing

```text
u=P+S+R
```

gives `R(0)=0` and a forced perturbation equation whose external forcing is exactly the cross term

```text
F=-Q(P,S),
Q(a,b)=P_Leray div(a tensor b+b tensor a).                  (B88B.8)
```

This is the decomposition in the cited Chemin--Gallagher source.  It is logically superior to a
split at a later time: `P` and `S` exist globally independently, and a successful contraction for
`R` would construct the full solution from time zero.

The exact planar coefficient `L2` square is

```text
967008584924884214706238798967162171055120200
/1282667061888222790430743663641849
=7.53904589630098e11... .                                  (B88B.9)
```

With the source's unnormalized `T^2` convention this gives `||P0||_L2=5455543.9897...`.  The shear
coefficient `L2` square is exactly `170/81`.

Theorem 4 in the source proves global `R` when an `R0+F` norm is smaller than

```text
C0^-1 exp(-C0 ||P+S||_(L2_t L-infinity)^2),                 (B88B.10)
```

but `C0` is not explicit.  The paper's Theorem 1 bounds the exponent through an expression of the
form

```text
A^2[1+A log(e+A)]^2.
```

For the B56 planar `L2` value, that expression is `2.13155e29`.  No fail-closed numerical decision
can be made from an unspecified `C0`, and a shear of order one is not visibly exponentially small
on that scale.

## 6. A fully explicit planar-background Wiener criterion

There is a simple explicit analogue of (B88B.10).  For the exact background `U=P+S`, define

```text
r(t)=||R(t)||_A^-1,
d(t)=||R(t)||_A^1,
p(t)=||U(t)||_A^0,
f(t)=||F(t)||_A^-1.
```

The cross term, quadratic term, and interpolation inequality give

```text
r'+d <= 2p sqrt(r d)+r d+f
       <= (1/2)d+2p^2 r+r d+f,

r'+(1/2-r)d <= 2p^2 r+f.                                  (B88B.11)
```

Consequently the following is a fully explicit sufficient criterion:

```text
P2=integral_0^infinity p(t)^2 dt,
F1=integral_0^infinity f(t) dt,

F1 exp(2P2) < 1/4.                                         (B88B.12)
```

Indeed, Gronwall gives `r(t)<=F1 exp(2P2)<1/4`, closes the bootstrap in (B88B.11), and retains
positive `A^1` dissipation.  This criterion does not assume the 3D solution exists through a bridge;
it requires only the independently global background `P+S` and finite, validated `P2,F1`.

The missing quantities are values for the **actual nonlinear 2D3C solution** `P`, not its heat
flow.  To gauge the scalar loss only, replacing `P` by its heat evolution gives exact box proxies

```text
integral ||exp(tDelta)(P0+S0)||_(A0,box)^2 dt
  =56795.62746609673...,

integral ||Q(exp(tDelta)P0,exp(tDelta)S0)||_(A^-1,box) dt
  <=0.22941959892553165... .                               (B88B.13)
```

The second rational is

```text
12682526451615707322848813313697251123710387521921555620967965184
/55280919812489016788316942989379027509293306304500450230446207733.
```

Even this optimistic heat-only substitution gives

```text
log(4F1)+2P2 = 113591.1690... > 0,                          (B88B.14)
```

where (B88B.12) requires the left side to be negative.  These heat numbers are **not bounds on the
actual nonlinear `P`** and therefore are not a proof that every planar-background argument fails.
They show that the scalar absolute-value/Gronwall version is numerically hopeless even before the
nonlinear planar trajectory is enclosed.  The canonical proxy-ledger digest is
`894158897a0c284d87eb14a3eba4c7639a1baae06283ed9ae79834c477ebec30`.

## 7. First-Picard diagnostics and the real bottleneck

The analytically integrated first Picard term supports the decomposition above:

- the whole nonmean physical `H1` diagnostic peaks near `2.53e11` at `3e-9`, falls to about
  `7.12e4` at `3e-7`, and is `2.56e-3` at `1e-6`;
- the planar--shear cross-only `H1` diagnostic peaks at `6.24449e6` near `3e-8` and is
  `9.65e-13` at `1e-6`;
- the planar--planar response is about `2.39e11` near its peak and is the dominant term charged by
  the naive heat split.

These are binary64 center diagnostics, not error enclosures.  Their value is structural: almost all
of the frightening first-Picard size belongs to the globally regular 2D3C subsystem.  The remaining
problem is not heat decay of the cross forcing; it is bounding all higher interactions of the 3D
perturbation through the strongly time-dependent planar linearization.

## Time-split decision

No tested time split closes without circularly assuming the 3D solution exists to the split:

1. the local `A0` contraction reaches only order `10^-14`;
2. the heat-sensitive cross majorant has already violated its linear gate by `10^-10`;
3. the critical `A^-1` gate fails at launch by a factor greater than 109;
4. evaluating heat or first-Picard smallness at `10^-6` does not enclose higher Picard terms;
5. the planar/shear split is global from time zero, but its available scalar stability constants do
   not close.

The statement “the heat center is tiny at `10^-6`” is therefore not a bridge theorem.

## Strongest next bounded experiment

Do not run another whole-field all-pairs sparse integrator and do not add a positive analytic weight
to the 44-mode launch.  The most plausible bounded successor is:

1. validate the exact global 2D3C solution `P(t)` separately on the transformed `Lambda` lattice;
2. keep vertical Fourier number `n` as a block label, since the planar linearization preserves it;
3. build outward enclosures of the nonautonomous block propagators for the initially forced
   `n=+/-1,+/-2` blocks;
4. measure the actual input-output norm of `Q(S,P)` through those propagators;
5. couple the blocks only through a quadratic tail majorant after the linear propagator has been
   absorbed exactly.

Falsifiable outputs should be: a rigorous propagator gain for each forced vertical block, a rigorous
cross-forcing image norm, and a quadratic tail constant.  A gain at or above one, an unbounded block
tail, or a final quadratic discriminant at or below zero rejects the route.  This replaces the fatal
`exp(2P2)` by a validated mode-resolved evolution operator; whether that operator is actually small
is unknown.

## Resource record

All three B88B scripts were timed with `/usr/bin/time -v` and exited zero:

| script | wall | maximum RSS |
| --- | ---: | ---: |
| launch metrics | `0:00.24` | `64,140 KiB` |
| heat-linear majorant | `0:06.03` | `62,144 KiB` |
| planar/shear majorant | `0:00.18` | `62,904 KiB` |

## Final truth boundary

B88B derives explicit sufficient criteria and proves that the ordinary launch-centered `A0`,
heat-sensitive absolute Wiener, critical `A^-1`, and symmetric static-weight versions do not certify
this datum.  It does not prove that the datum blows up, that the datum fails to enter a small-data
basin, or that every analytic-semigroup norm must fail.  The exact 2D3C-plus-shear split is a
promising representation change, not a completed regularity theorem.

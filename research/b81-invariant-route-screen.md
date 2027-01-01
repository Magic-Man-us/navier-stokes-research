# B81 invariant-route screen

Date: 2026-08-28

Status: read-only strategic scout. This report records a bounded analytic and executable-screen design from the sealed B75--B79 chain. It is not a continuation theorem, invariant-set certificate, global-regularity result, or Clay-problem claim.

## 1. Frozen inputs and truth boundary

The screen used the following exact source bytes:

| Artifact | SHA-256 |
|---|---|
| `proofs/b75-local-tube-window.md` | `8b486b7055c72a066a5d8529bf9c68219e7806bc77e39b53736359ce72b194de` |
| `tests/test_b75_local_tube_window.py` | `0f03e1fd4fb88f7e71df2102c46a5d6860b2a31bc5b6115d92c30a2c2298997b` |
| `proofs/b76-mean-zero-multiplier-gap-window.md` | `c5ae9717fdc0f62b6f0d72d83d91a0d9ff92025e69670dbf01225aba8f643f19` |
| `tests/test_b76_mean_zero_multiplier_gap_window.py` | `23fb116ef5cf31be5df62718f994f5693752e5a17954dd0f7be5a2f40b7b9014` |
| `proofs/b78-full-gram-fixed-radius-window.md` | `d374431fa4a70b7bc488ea11f1cc746ffa1e0af9d5e9e94be591af2355037c47` |
| `tests/test_b78_full_gram_fixed_radius_window.py` | `378df244679296d9c7da1f1440d42f83b25da01d9d07877b0ca7f929edc54350` |
| `proofs/b79-mode-weighted-high-window.md` | `f16615c381bf036661f7bdfb6f926cf62184aaef04b2b878c6cca58d91437109` |
| `tests/test_b79_mode_weighted_high_window.py` | `8aa93d0f0871f8ec986416c0959e5c0a6cbf1ecb3b03b8b29977733f6693f40a` |

The current ledgers prove local fixed-datum windows. They do not quantify a uniform return map, a time-uniform absorbing ball, or an invariant cone. The strongest genuinely different next route is a cyclic validated self-map on a product set consisting of a finite low-mode interval box and a spectrally damped rational-Gevrey high-mode Hilbert ball.

## 2. Why the current scalar tube cannot itself be invariant

The B75 scalar comparison has the form

```text
(1/2)(Y^2)' + Z^2
 <= mu(s) Y^2 + C Y^2 sqrt(Y^2 + Z^2) + d(s) Y,

C = 32954415/8,

Phi_C(Y) = C Y^2                       when C Y <= 2,
           Y + (C^2/4) Y^3             when C Y >= 2,

Y' <= f(s,Y) := mu(s)Y + d(s) + Phi_C(Y).
```

All three retained terms in `f` are nonnegative and increasing for `Y >= 0`. Consequently, at every constant-radius boundary `R > 0`, the present scalar envelope gives `f(s,R) > 0`. It cannot prove that a ball is forward invariant. This is structural, not an endpoint-resolution defect.

For a moving center `a(t)` with residual `r_a = a' - F(a)`, a sufficient uniform centered-ball condition is

```text
D^+ ||e|| <= -alpha(t) R + mu(t)R + d(t) + Phi_C(R) <= -eta R
```

for all `t >= t0`, every `||e|| = R`, and some `eta > 0`. Equivalently,

```text
sup_{t >= t0} [d(t) + (mu(t)-alpha(t))R + Phi_C(R)] <= -eta R.
```

The current scalar envelope has no retained signed damping term `alpha`; in this notation it corresponds to `alpha = 0` and fails the sufficient condition.

## 3. Exact endpoint screen

At the B79 endpoint,

```text
H = 1/80000,

R = 743614009699991008226779369986091
    / 1250000000000000000000000000000000000000.
```

The exact computations give the following decimal values:

| Quantity | Decimal value | SHA-256 of canonical `num/den` |
|---|---:|---|
| `mu(H)` | `29794.043362820696` | `d82d9125c0533aaebc6c59a1ab4f1f6a2a9a044c698da08ddb94e02cea0511ad` |
| `d(H)/R` | `371549.3950499896` | `fe71bffe71372dfcd1600fe24b4ba10d2cc855acb653d3705001d1eb6ea19a61` |
| `Phi_C(R)/R` | `2.5012822446941296` | `e19de1e625162ba2d4b7bc9e950f936fa2a7cf179bfb0293ceb15fd99840e4c2` |
| required `alpha` | `401345.93969505496` | `8cbf91a8ed1f98485dea68778fd38d56ee5f37c0fbe6e37834ed6efc5acf438c` |

Here

```text
alpha_required = mu(H) + d(H)/R + Phi_C(R)/R
```

and its exact fraction is

```text
39117974863013558346886904206096947157955088578051129338375282272128970095886801025980307813748244134321921305044674512573
/
97466975479397221430300425582816919552000000000000000000000000000000000000000000000000000000000000000000000000000000.
```

Thus an invariant-ball proof at this radius needs a certified signed boundary contribution exceeding approximately `4.01346e5` in the normalized differential inequality, not a marginal improvement in the already-positive absolute-value charges. The residual term `d(H)/R` is the largest of the three displayed obstructions.

## 4. The current backward-Euler tube is expansive

For each B75 backward-Euler row,

```text
G_i(r) = r - R_(i-1) - Delta f(t_i,r),
s_i = 1 - Delta[mu(t_i) + Phi_C'(R_i)] > 0.
```

For the continuous exact implicit root, differentiation with respect to the preceding radius gives

```text
dR_i/dR_(i-1) = 1/s_i > 1,
```

because every certified slope satisfies `0 < s_i < 1`. Across the B79 256 target rows,

```text
Q_BE = product_i (1/s_i)
     = 1.4510344615368758814383345274470634926637741997964...
```

with canonical decimal-ledger digest

```text
ca251fd9fb28d101b8b516b0f9fb6db14f9a9f76cb23e49fa10aaad932213482.
```

The minimum exact slope is

```text
327203207244647123526826917873292760702286984476397195970593949414481106663589377482173
/
327680000000000000000000000000000000000000000000000000000000000000000000000000000000000
```

or approximately `0.9985449439839085`; the maximum is approximately `0.9985485639505358`. Hence the existing scalar implicit comparison is expansive, not contractive. The permanent row map is quantized and therefore stepwise, so the derivative statement applies to the underlying exact implicit root. Quantization does not provide a uniform contraction factor `q < 1`.

A sufficient cyclic time-`h` self-map statement would be: there exist `h > 0`, `m >= 1`, centers `a_0,...,a_(m-1)`, radius `R`, `q < 1`, and `eps >= 0` with `eps <= (1-q)R` such that the exact strong-flow maps satisfy, for every `j` modulo `m` and every `||e|| <= R`,

```text
||S_h(a_j + e) - a_(j+1)|| <= q ||e|| + eps <= R.
```

Uniform local strong existence must hold on every source ball, and the centers must remain bounded in a continuation norm. A cyclic self-map without contraction, `S_h(K_j) subset K_(j+1)`, is already sufficient for continuation when the local theory is uniform; `q < 1` additionally supplies stability. None of these uniform reset-map quantifiers is present in the current ledgers.

## 5. Parameter-uniform rational-Gevrey action lemma

For rational `r >= 1`, define

```text
m(k) = ceil(|k|_1/L),
omega_r(k) = r^m(k).
```

Since `m(p+q) <= m(p)+m(q)`, the weight is submultiplicative:

```text
omega_r(p+q) <= omega_r(p) omega_r(q).
```

Use the weighted adapted norm

```text
||v||_(B,r)^2
 = sum_k omega_r(k)^2 (1+|k|_2^2/L^2)^2 |v_k|_2^2
```

and let

```text
g(x) = 1 + 2x + 3x^2/4,
A_i(r0) = UpperSum_p g(|p|_1/L) omega_(r0)(p) mu_i(p).
```

The B76 fixed-mode shift proof then yields, uniformly for every `1 <= r <= r0`,

```text
|D^2 S(c_i)[B,e]|
 <= L^3 A_i(r0) ||B||_(B,r) ||e||_(B,r).
```

This retains the B76 pointwise multiplier improvement while adding a parameter-uniform analytic weight. For an unreconstructed `c4`, a valid fallback is

```text
A_4(r0) <= kappa r0^m4_max M4,
kappa = 77264099/77264100,
```

provided a certified finite support-radius bound `m4_max` is supplied. The current B79 packet supplies only the `r=1` moments and does not supply that `c4` support radius or an exponentially weighted residual ledger. Even after those obligations are discharged, this action lemma only bounds magnitudes; an invariant ball still requires a signed dissipative boundary inequality.

## 6. High-mode Poincare screen

Suppose, only for this screen, that an error is supported on modes giving `Z >= nY`. Then

```text
w = sqrt(1+(Z/Y)^2) >= sqrt(1+n^2).
```

If `C R/2 <= sqrt(1+n^2)`, the exact constrained nonlinear-plus-dissipation envelope at `Y=R` is

```text
C R^2 sqrt(1+n^2) - n^2 R.
```

Using the rational upper bound `sqrt(1+n^2) <= n+1`, a sufficient inward-margin screen is

```text
M_n = n^2 R - mu(H)R - d(H) - C R^2(n+1).
```

An exact scan over `1 <= n <= 1999` gives:

### Current residual retained

The first positive index is `n=635`:

```text
M_635 =
2014964531505482106608815563067685411559638932523798368215619923908626624270229108127013985237813330632813657965291
/
10485760000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
      ~= +0.00019216199221663304,

sha256(M_635 num/den)
  = d35b4e48daab8307686b3077f0b281c94ab3461ae36ec71c6e9b3527a5870ee1.
```

The preceding value is

```text
M_634 ~= -0.000561297147831959,
sha256(M_634 num/den)
  = f337c21978f6568949f03b881afed4ca872ab9758d2583b327c19445ec786bb5.
```

### Optimistic zero residual

If `d` is set to zero solely to quantify the recentering opportunity, the first positive index is `n=174`:

```text
M_174 =
4044327831392141950765967075598649463287859357542698892977521829128638130867958191013069726129
/
128000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
      ~= +0.00003159631118275111,

sha256(M_174 num/den)
  = 72b7727aa6b6fce96f096edbd97324070b5157491ed75170e249b3cfb73fa5c4.
```

The preceding value is

```text
M_173 ~= -0.0001733731353111276,
sha256(M_173 num/den)
  = b3233713d1963fd5e561520dfd501a5e3a4de0df5098e541ec644cae6ca42c72.
```

These are high-only screens, not invariant-set certificates. The actual error has low components, and the screen omits low/high coupling. Its valid conclusion is narrower: residual elimination or periodic recentering is essential, and even the zero-residual scalar screen needs a substantial spectral gap (`n=174`). A product-set theorem must add exact low-mode facet and coupling bounds.

## 7. Finite-dimensional cone screen

Schematically, with the sealed normalization understood, the Taylor-coefficient recursion is

```text
(n+1)c_(n+1) = Delta c_n - sum_(j=0)^n B(c_j,c_(n-j)).
```

For a convex cone `K={x: ell_a(x)>=0}`, the appropriate boundary condition is the Nagumo condition

```text
ell_a(v)=0 implies ell_a(F(v))>=0
```

for every active facet and every `v in K`. A stronger sufficient coefficient-induction condition is

```text
Delta K subset K,
-B(K,K) subset K,
c0 in K.
```

For a finite Fourier subspace `V`, invariance requires `Delta V subset V` and `B(V,V) subset V`, unless the missing modes cancel exactly.

Cheap exact regeneration of `c0,c1,c2` gives support sizes

```text
(44, 658, 7478).
```

A support-generation witness is

```text
p = (-35152,-4394,0),
q = (-13858,-1014,0),
k = p+q = (-49010,-5408,0),
p,q in supp(c0),
k not in supp(c0),
k in supp(c1).
```

Thus the initial 44-mode span is not invariant. A componentwise orthant is also not preserved:

```text
mode = (-35152,-4394,0), component 2 real:
c0 = 700/19773 > 0,
c1 = -3500/1521 < 0.
```

Additional sign-reversal witnesses are

```text
(-35152,4394,0), component 2 real: 700/19773 -> -3500/1521,
(-30758,-17576,0), component 2 real: 100/19773 -> -500/1521.
```

A `c1`-to-`c2` witness is

```text
mode = (-49010,-5408,0), component 2 imaginary:
10108593040000/107443024701438879
->
-1015524808480000/107443024701438879.
```

These witnesses falsify the naive fixed-support cone and the componentwise coordinate orthant. They do not rule out every non-coordinate cone. However, the B79 absolute weighted moments discard phase and sign, so those ledgers alone cannot verify Nagumo facet inequalities.

## 8. Secondary invariant criterion already present

An earlier sealed Osgood-type route uses the barrier

```text
A <= C0[1 + log(E/E0)]
```

and would make it forward invariant if the dangerous region satisfied the signed inequality

```text
A Q <= C0 (E')^2.
```

This is a genuinely invariant continuation route. The B79 weighted action factors control the magnitude of a high stretching remainder; they do not certify the sign of `Q` or the displayed inequality uniformly. It therefore remains a separate proof obligation rather than a consequence of B79.

## 9. Strongest route: a cyclic low/high product set

Let `P_N` be a finite low-mode projection and `Q_N=I-P_N`. Define a cycle of sets

```text
K_j = {a_j + x + y:
       x in Box_j subset P_N B,
       ||y||_(B,r) <= R_h}.
```

A theorem-grade self-map needs all of the following quantified uniformly:

1. exact low-mode facet inward conditions or interval-flow map bounds;
2. a high boundary inequality including every low/high coupling, schematically

   ```text
   d_Q + b_N R_l + c_N R_l^2
     + [mu_Q + a_N R_l]R_h
     + Psi_(C,N)(R_h) < 0;
   ```

3. cyclic inclusion `S_h(K_j) subset K_(j+1)` for every `j`;
4. uniform local strong existence over every source set and bounded continuation norms;
5. fail-closed exact ledgers for all projections, equality shells, residuals, facets, and coupling constants.

This hybrid route is stronger than another scalar endpoint extension because it retains spectral dissipation in the high block and treats the low block without pretending it has a Poincare gap. The present data do not yet supply the low/high coupling ledger, the finite-box return map, or the uniform cycle.

## 10. Bounded B81 executable experiment

A falsifiable route screen can be kept cheap and exact. A future executable may define a frozen `InvariantRouteScreenLedger` that:

1. locks the eight B75/B76/B78/B79 source hashes listed above;
2. reconstructs `H`, `R`, `C`, `mu(H)`, `d(H)`, and the exact required `alpha`;
3. reconstructs the 256 exact backward-Euler row slopes and `Q_BE`;
4. scans `1 <= n <= 1024` for the high-only margins with current `d` and with `d=0`;
5. verifies rational-Gevrey submultiplicativity and records the unresolved `c4` support-radius obligation;
6. regenerates only `c0,c1,c2` to validate the support-growth and sign-reversal witnesses;
7. explicitly records that low/high coupling, low-facet, reset-map, and uniform-existence checks were not performed.

The core scout should remain below roughly 30 seconds: the exact tube screen took about 4 seconds and `c0`--`c2` regeneration about 1.5 seconds in the exploratory run. It must not invoke the full B75--B79 replay or reconstruct `c3/c4`.

Promotion must fail closed unless a later block ledger quantifies every coupling and proves strict cyclic self-map or boundary-inward margins. Required nonclaim fields are

```text
continuation_claimed = false,
global_regularity_claimed = false,
clay_claimed = false.
```

## 11. Verdict

The current scalar tube, its backward-Euler recurrence, and naive finite-mode cones are all decisively unsuitable as invariant mechanisms: the scalar boundary vector field is outward, the implicit radius map is expansive (`Q_BE > 1`), the initial Fourier support grows immediately, and coordinate signs reverse.

The rational-Gevrey action-factor extension is analytically sound as a uniform magnitude lemma, but it is not by itself an invariant-ball theorem. The best distinct route is a periodically recentered, finite-low/high-Gevrey product set with a validated cyclic self-map. The high-only screen makes the key design requirement quantitative: residual recentering is essential, and the low/high coupling ledger is the next indispensable calculation.

This report is scout evidence only. It proves no invariant set, recurrence, infinite-time continuation, global regularity, or resolution of the Navier--Stokes Millennium problem.

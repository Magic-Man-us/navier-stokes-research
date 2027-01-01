---
title: Vertical-grade finite propagation for the B106 bridge
created: 2026-08-29
status: theorem-design
---

# Vertical-grade finite propagation for the B106 bridge

## Why this angle exists

The B106 center `a=H+D1` has finite vertical Fourier bandwidth.  Its grade-zero
part preserves vertical grade, while every nonzero-grade coefficient shifts a
vertical index by at most two.  The linearization is therefore not an arbitrary
three-dimensional matrix: after horizontal modes are owned, it is an
operator-valued banded chain indexed by `m in Z`.

This suggests a finite-propagation estimate analogous to a Lieb--Robinson
bound.  A signal starting in `|m|<=m0` cannot reach `|m|>M` in fewer than

```text
N=ceil((M-m0+1)/2)                                      (1)
```

nonzero-grade interactions.  On a short time interval, the time-ordered
simplex then supplies a factorial denominator.  This can own the infinite
vertical tail without truncating it or pretending that a horizontal cutoff is
a complete Fourier cutoff.

This note is a theorem design.  No numerical constant below has yet been
validated for the B106 center, and no PDE, endpoint, B95, or Clay conclusion
follows.

## Abstract bounded-block theorem

Let

```text
X = direct_sum_(m in Z) X_m
```

be a Hilbert or Banach block space with grade projections `E_m`.  Let `M` and
`m0` be nonnegative integer grade cutoffs with `M>=m0`.  Split

```text
A(t)=A_0(t)+B(t),
B(t)=sum_(0<|r|<=b) B_r(t),
E_(m+r) B_r(t) E_m = B_r(t)E_m,                         (2)
```

where `V(t,s)` is a strongly continuous evolution family for `A_0(t)` and
preserves every grade.  Assume each `B_r(t)` is a strongly measurable,
essentially bounded operator family, the bounded-perturbation problem has the
unique evolution `U(t,s)` represented by the norm-convergent nonautonomous
Dyson series, and on `0<=s<=t<=T`

```text
||V(t,s)|| <= M0 exp(omega(t-s)),
sum_(0<|r|<=b) ||B_r(t)|| <= beta.                      (3)
```

For `omega_+=max(omega,0)`, the Dyson expansion and the volume of the ordered
time simplex give, term by term,

```text
||U_j(t,s)|| <= M0 exp(omega_+(t-s))
                 [M0 beta (t-s)]^j/j!.                 (4)
```

If the input is supported in `|m|<=m0`, every term with `j<N` vanishes after
projection to `|m|>M`, where `N=ceil((M-m0+1)/b)`.  Hence

```text
||E_(|m|>M) U(t,s) E_(|m|<=m0)||
 <= M0 exp(omega_+(t-s))
      sum_(j=N)^infinity [M0 beta(t-s)]^j/j!.           (5)
```

For a bounded forcing `f(s)` supported in `|m|<=m0`, one more time integration
gives

```text
||E_(|m|>M) integral_0^t U(t,s)f(s) ds||
 <= M0 exp(omega_+ t) ||f||_Linf_t(X)
      sum_(j=N)^infinity (M0 beta)^j t^(j+1)/(j+1)!.    (6)
```

Equations (5)--(6) are exact consequences of these hypotheses; no Galerkin
closure is used.  An alternative permanent proof may obtain them first for
bounded finite sections and pass through an explicitly stated uniform strong-
limit theorem.

## Exponentially weighted version

For `mu>0`, conjugating by a one-sided grade weight and combining the two
directions gives an off-diagonal estimate.  Define

```text
beta_mu=max_(sigma in {-1,+1})
         sum_(0<|r|<=b) exp(mu sigma r) sup_t ||B_r(t)||.
```

Then the same argument yields

```text
||E_m U(t,s)E_n||
 <= M0 exp[-mu|m-n|]
      exp[(omega_+ + M0 beta_mu)(t-s)].                 (7)
```

This is the one-sided linear vertical-grade Lieb--Robinson block bound.  To
control the symmetric analytic space with weight `exp(mu|m|)`, use the
separate outward constant

```text
beta_abs=sum_(0<|r|<=b) exp(mu|r|) sup_t ||B_r(t)||.     (8)
```

Conjugation by the symmetric weight gives the analogue of the full propagator
bound with `beta_abs`, not `beta_mu`.  The symmetric weight is compatible with
vertical convolution because

```text
exp(mu|m1+m2|) <= exp(mu|m1|)exp(mu|m2|).               (9)
```

Thus (7)--(9), paired with a horizontal norm that owns one derivative, can
feed the mixed bilinear estimate required by the B109 radii polynomial.

## Relative-parabolic finite propagation

The bounded-block theorem is not the only interface.  Suppose instead that
the grade-preserving evolution smooths each first-order shift in the precise
interaction-picture sense

```text
||B_r(t)V(t,s)||_(X->X)
 <= kappa_r (t-s)^(-alpha) exp(omega(t-s)),
0<=alpha<1.                                             (10)
```

Assume the same measurability, existence, and norm-convergent Dyson hypotheses,
with (10) supplying an integrable majorant.  Put

```text
delta=1-alpha,
kappa=sum_(0<|r|<=b) kappa_r.
```

The order-`j` time simplex is now a convolution of `j` copies of
`t^(delta-1)`.  The exact beta-function integral gives

```text
||U_j(t,s)||
 <= M0 exp(omega_+(t-s))
      [kappa Gamma(delta)]^j
      (t-s)^(j delta)/Gamma(j delta+1).                 (11)
```

The same grade-distance count therefore proves

```text
||E_(|m|>M)U(t,s)E_(|m|<=m0)||
 <= M0 exp(omega_+(t-s))
      sum_(j=N)^infinity
      [kappa Gamma(delta)]^j
      (t-s)^(j delta)/Gamma(j delta+1),                 (12)

||E_(|m|>M) integral_0^t U(t,s)f(s) ds||
 <= M0 exp(omega_+t)||f||_Linf_t(X)
      sum_(j=N)^infinity
      [kappa Gamma(delta)]^j
      t^(j delta+1)/Gamma(j delta+2).                   (13)
```

For first derivatives absorbed by parabolic smoothing, the target is
`alpha=delta=1/2`; the denominator becomes `Gamma(j/2+1)`.  Weighted block and
symmetric-space versions require, respectively,

```text
kappa_mu=max_sigma sum_r exp(mu sigma r) kappa_r,
kappa_abs=sum_r exp(mu|r|) kappa_r.                     (14)
```

## The unbounded-operator boundary

The Navier--Stokes grade-shifting blocks contain first derivatives.  The pure
mean shear contributes a horizontal derivative.  More importantly, the exact
`D1` center has 80 nonzero-grade rate rows with nonzero vertical velocity, so
`(a_p dot grad)w_q` contains a multiplier proportional to the unbounded input
grade `|q_3|`.  Consequently `beta` in (3) is not finite on the full space;
fixing only the horizontal core does not repair the vertical derivative.
Applying (5) to the complete B106 center would be invalid.  The application
must instead prove one of:

1. the relative-parabolic estimate (10), including both horizontal and
   vertical derivatives and every portal;
2. a signed energy/storage estimate that absorbs both first derivatives while
   retaining the grade-shift count; or
3. a complete finite-vertical core plus a separately validated portal into an
   infinite parabolic tail.

B105 supplies only the frozen high-horizontal diagonal.  It does not supply
any of these interfaces by itself.  The finite-horizontal remainder, time
perturbation, vertical derivative, and low/high portals must be included in
the B109 Schur or memory ledger.

## Exact application to the B106 center

The application packet must reconstruct the vertical support of every center
coefficient rather than infer it from a floating grid.  For `a=H+D1`, it must
prove

```text
vertical_support(a(t)) subset {-2,-1,0,1,2}            (15)
```

on the whole slab, place the grade-zero linearization in `A_0(t)`, and place
only the four nonzero shifts in `B_r(t)`.  Exact B96 reconstruction currently
gives 40 rate rows at each of grades `+/-1,+/-2`; of those 160 nonzero-grade
rows, 80 have a nonzero vertical component.  That fact is an input to the
design, not a cancellation opportunity.  The application must then:

1. freeze the horizontal core and the domain/range norm pair in which every
   interaction kernel `B_r(t)V(t,s)` has the smoothing bound (10);
2. derive outward bounds for `M0`, `omega`, `alpha`, and every `kappa_r` on
   every time slab, including the 80 vertical-velocity rows;
3. use (12)--(14) with predeclared `M,m0,mu`, not values chosen after a tail
   plot;
4. charge the center defect's complete vertical support;
5. handle a general nonlinear input through the weighted bilinear map, rather
   than applying the finite-support forcing formula (6) to `Q(w,w)`;
6. combine the vertical tail with the mean sector, finite horizontal box,
   B105 high-horizontal diagonal, and every portal exactly once; and
7. trace the resulting endpoint norm into all three B106 remainder
   components `A(w),D(w),R(w)`.

The most informative first experiment is not a large trajectory.  It is an
exact or outward interaction-kernel ledger for the four maps
`B_-2,B_-1,B_1,B_2`, explicitly retaining their horizontal and vertical
derivative pieces, followed by a predeclared evaluation of (12) at
`alpha=1/2`.  A bounded `beta` experiment is eligible only for a separately
proved bounded sub-block such as the pure horizontal mean shear.  If the
outward `kappa` tail is small, the Gamma denominator can make large vertical
cutoffs unnecessary.  If it is large, the result rejects this frozen
relative-parabolic realization without making a claim about the true
solution.

## Relationship to B108--B109

B108 measures the first full-launch leakage from the forced K3 core.  B109
requires a disjoint vertical tail rather than a horizontal-only complement.
The estimate here supplies a possible analytic owner for that vertical tail;
it does not replace the exact return moments, the nonautonomous memory kernel,
or the high-horizontal storage estimate.

The combined architecture is

```text
reachable signed core          exact B108/B109 arithmetic,
low-horizontal vertical tail  (10)--(14),
high-horizontal all grades     B105 plus perturbation and portals,
nonlinear correction           weighted mixed bilinear radii closure,
endpoint                       complete B106 box, then and only then B95.
```

## Truth boundary

This route replaces an infinite vertical enumeration by a theorem about the
minimum number of grade-changing interactions.  The abstract bounded-block
formulas are not yet an application theorem: their operator bounds, horizontal
closure, nonautonomous center, defect, nonlinear weighted algebra, endpoint
trace, and uniqueness identification remain open.  It proves no continuation
of B56 and no arbitrary-data regularity result.

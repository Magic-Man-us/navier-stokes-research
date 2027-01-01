# B140: sharper direct-from-zero correction horizon

Date: 2026-08-29
Status: theorem and exact arithmetic certificate on `0<=t<=1.10*10^-12`

## 1. The theorem

Let `U0`, `c2`, `W`, `W_-1`, and

```text
g2=(I-E2)Q(c2,c2)
```

be exactly as in B137--B139. Define

```text
T=11/(10*10^12)=1.10*10^-12.                           (1.1)
```

Then the periodic three-dimensional incompressible Navier--Stokes mild
equation with exact B56 datum `U0` has a unique solution in `C([0,T];W)`. The
projected center and exterior source obey

```text
sup_(0<=t<=T)||c2(t)||_W <2231500,                       (1.2)

||g2||_(C([0,T];W_-1)) <8.                              (1.3)
```

The complete causal nonautonomous linearized solution operator satisfies

```text
||S||
 <188031682201497672618081
  /1286372168765089513472000
 =0.14617206961342075... <117/800,                       (1.4)
```

and the exact correction map is a contraction on

```text
{w in C([0,T];W):w(0)=0, ||w||<=3/2}.                   (1.5)
```

The resulting full solution `u=c2+w` is analytic in space and classically
smooth. The certified endpoint exceeds B139 by

```text
T-27/(25*10^12)=1/50000000000000>0                     (1.6)
```

and exceeds the B92--B93 endpoint by

```text
T-2003/1920000000000000
 =109/1920000000000000>0.                               (1.7)
```

Its smooth endpoint has a further unquantified positive local continuation.
No reusable restart step, indefinite continuation, or global regularity is
asserted.

## 2. Exact tree rescaling

Put `tau0=10^-12` and `s=T/tau0=11/10`. B137's positive Lagrange coefficient

```text
y_n(t)=(1/n)[u^(n-1)]
       (sum_j a_j exp(2t d_j u))^n                      (2.1)
```

is homogeneous in time of degree `n-1`. Retaining the final vertical grade
does not alter that degree. Therefore

```text
y_n(T)=s^(n-1)y_n(tau0),
y_(n,m)(T)=s^(n-1)y_(n,m)(tau0).                        (2.2)
```

This is a scaling identity for positive majorant coefficients, not for the
Navier--Stokes solution.

The unresolved remainder must be rebuilt at `T`. Exact arithmetic gives

```text
x_T=104365899363/625000000000,

q_tree=(87/32)x_T
      =9079833244581/20000000000000
      <23/50<1.                                         (2.3)
```

Consequently

```text
R_21(T)
 =2142564 [21^20/21!] x_T^20/(1-q_tree)
 =0.006072234907598634... <61/10000.                    (2.4)
```

Scaling B139's already-summed remainder by `(55/54)^20` would instead give
about `0.00598180375` and undercount (2.4); the executable rejects that route.

The strict ratio in (2.3) re-runs B137's uniform M-test on `[0,T]`. The
weighted Wiener product bound makes the quadratic double series absolutely
convergent, so termwise Duhamel integration recovers the projected mild
equation. B125 uniqueness then identifies the new sum with the same exact
global projected solution `c2`.

## 3. Center and grade bounds

Exact evaluation of the first 20 rescaled coefficients and (2.4) gives

```text
sup_t||c2(t)||_W
 <=sum_(n=1)^20 y_n(T)+R_21(T)
 =2231208.7854538225... <2231209<2231500.                (3.1)
```

As in B138--B139, the entire unresolved remainder is charged independently to
every retained grade. Omitting intermediate `E2` kills only enlarges the
positive grade-resolved tree. The exact bounds are

| grade | exact upper, approximately | strict ceiling |
| ---: | ---: | ---: |
| `-2,2` | `0.7450956184071664` | `3/4` |
| `-1,1` | `2.1559403594748168` | `13/6` |
| `0` | `2231203.007670803` | `2231204` |

The six ordered exterior pairs remain

```text
(-2,-2), (-2,-1), (-1,-2),
( 1, 2), ( 2, 1), ( 2, 2).                              (3.2)
```

Their exact ledger is `7.535861822706545...`. Without using that decimal, the
simple grade caps prove

```text
||g2||_(C_TW_-1)
 <4(13/6)(3/4)+2(3/4)^2
 =61/8<8.                                                (3.3)
```

## 4. A fractional exponential cap

Repeat B138's ordered weakly singular Volterra construction with
`Cbar=2231500`. Using `pi<22/7` and `e>19/7`, its exponent satisfies

```text
q_V^2
 <(44/19)Cbar^2 T
 =2410122649/190000000
 <203/16
 =12+11/16.                                             (4.1)
```

The last strict margin is `502351/190000000`.

For `x=11/16`, let `a_n=x^n/n!`. For `n>=2`,

```text
a_(n+1)/a_n=x/(n+1)<=x/3=11/48.                         (4.2)
```

At least one later inequality is strict, hence the geometric comparison gives

```text
exp(11/16)
 <1+11/16+[(11/16)^2/2]/(1-11/48)
 =2361/1184<2.                                          (4.3)
```

B139 proves `e<87/32`. By monotonicity and exact factorization,

```text
exp(q_V^2)
 <exp(203/16)
 =e^12 exp(11/16)
 <2(87/32)^12.                                          (4.4)
```

B138's full causal series

```text
S=sum_(n>=0)(K DN(c2))^n K,
Sf=K[f+DN(c2)Sf]                                        (4.5)
```

therefore satisfies (1.4). This is the infinite-dimensional nonautonomous
mild solution operator, not an autonomous norm surrogate or finite-core
inverse.

## 5. The correction radius

On the radius `r=3/2` ball of the zero-trace space, set

```text
T_map(w)=S[g2+Q(w,w)].                                  (5.1)
```

The transparent caps `||S||<117/800` and `||g2||<8` give

```text
||T_map(w)||
 <(117/800)(8+9/4)
 =4797/3200
 <3/2,                                                  (5.2)

Lip(T_map)<2(117/800)(3/2)=351/800<1.                  (5.3)
```

The self-map margin is the small but exact value `3/3200`. The discriminant
also remains strictly positive:

```text
1-4(117/800)^2 8=6311/20000>0.                          (5.4)
```

Banach's theorem supplies the unique correction in the displayed ball.

## 6. Full equation and uniqueness

The source signs are

```text
c2=exp(tDelta)U0+K[Q(c2,c2)-g2],                         (6.1)

w=K[g2+DN(c2)w+Q(w,w)].                                 (6.2)
```

They cancel on addition. Symmetric polarization then gives the complete
Navier--Stokes mild equation for `u=c2+w`, with exact initial trace. Mean-zero,
Hermitian, and transverse subspaces are preserved.

Uniqueness is not restricted to the radius-`3/2` ball. If two `C([0,T];W)`
mild solutions exist, subtract `c2` and then subtract their corrections. The
difference obeys B138's weakly singular Volterra inequality, with coefficient
bounded by `2 Cbar` plus the finite slab norms of both corrections. On a short
enough subinterval the Volterra gain is less than one. Causality propagates
equality over finitely many such subintervals, proving uniqueness on all of
`[0,T]`.

The word and vertical-grade weights give exponential Fourier decay. Passing
to slightly smaller weights and applying the analytic-semigroup bootstrap
gives every spatial derivative and then time differentiability. Thus `u` is
spatially analytic and classically smooth through `T`.

B139, B92--B93, and B140 start from the identical exact datum. Classical
uniqueness identifies their solutions on every common interval, so (1.6) and
(1.7) are genuine extensions of one solution branch.

## 7. Exact arithmetic record

The executable is
`src/ns_persistence/certification/sharper_correction_horizon.py`, exercised by
`tests/test_b140_sharper_correction_horizon.py`. Canonical digests are

```text
rescaled unresolved tail
04999e416e0bfec3531d3b4cb7bee092bf1a1dc92bf4e18bb57714e95c1fb2a6

rescaled ungraded coefficients
b70cde0bf503f3b99a5a176423a31bcf0bfa36868744e3de50fc75f1e0906b72

total center upper
15168de7acceb3395ff2443038472e547a93b802908d032af1a6faa97ee00c0d

rescaled grade coefficients
df710aa4ff5859155c958fe9ad3f2d08bb437b7c0b5794451fdce6fee24eddd2

grade ledger
9bc23d4fc9ae577b71659d1adb3dab21ab6c5092408b61cb9d7f2062bafa8c38

ordered exterior pairs
255d612b29eeefb14d5398bc4e6e7bb865b89022ff0b276a4cd9ebff39fcf995

exact exterior source
6eb5a186b63ef7447aab8fbf88a97ccbb2d121e345fa0a52ae508fdf124fa21c

mathematical payload
f661203de99031fd0eb8faff1055d8731f6e14832b288fc863a21c09c63567ed
```

The payload is 312,979 bytes. An independent replay rebuilt the tree directly
at `T`, without importing B140, and matched all seven component digests.

## 8. Truth boundary

B140 is a direct-from-zero certified-horizon extension for the one exact,
genuinely three-dimensional B56 datum. It rebuilds the center and correction
on the entire interval from `U0`.

It is not a restart theorem. It does not turn an arbitrary certified endpoint
field into new exact launch, tree, grade, source, and correction data. It
therefore proves no indefinite iteration, B95 entry, arbitrary-data
regularity, exclusion of every possible finite-time singularity, or Clay
Millennium solution. The next theorem target is a restart map with explicitly
propagated weighted data and a step size whose cumulative sum can be analyzed.

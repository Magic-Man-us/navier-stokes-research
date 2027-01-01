# B138: projected-center correction radius

Date: 2026-08-29
Status: theorem and exact arithmetic certificate on `0<=t<=10^-12`

## 1. The theorem

Let `U0` be the exact B56 datum, `E2` the vertical projection onto
`|k_3|<=2`, and `c2` the exact global B125 solution of

```text
partial_t c2=Delta c2+E2 Q(c2,c2),       c2(0)=U0.       (1.1)
```

Use the B137 weighted Wiener spaces

```text
||u||_W=sum_(h,m) zeta(h,m)|u_(h,m)|_2,

||f||_(W_-1)
 =sum_(h,m) zeta(h,m)|f_(h,m)|_2/max(1,|kappa(h,m)|),

zeta(h,m)=(33/32)^ell(h)(1+|m|)(33/32)^|m|.             (1.2)
```

Put `tau=10^-12` and

```text
Y=C([0,tau];W_-1),
Z={w in C([0,tau];W):w(0)=0}.                            (1.3)
```

Then the exact projected-center defect source

```text
g2=(I-E2)Q(c2,c2)                                       (1.4)
```

satisfies

```text
||g2||_Y <8.                                             (1.5)
```

The zero-trace nonautonomous linearized mild equation

```text
h=K[f+DN(c2)h],
(Kf)(t)=integral_0^t exp((t-s)Delta)f(s)ds               (1.6)
```

has a unique causal solution `h=Sf` for every `f in Y`, and

```text
||S||_(Y->Z)
 <Rbar
 =285311670611/5593532203008
 =0.051007424335... <37/500.                             (1.7)
```

Consequently the complete correction equation

```text
w=S[g2+Q(w,w)]                                           (1.8)
```

has a unique fixed point in the closed `Z` ball

```text
||w||_Z<=2/3.                                            (1.9)
```

The field `u=c2+w` is the unique `C([0,tau];W)` mild periodic
three-dimensional incompressible Navier--Stokes solution with datum `U0` on
this slab. It is spatially analytic and classically smooth. Its smooth
endpoint admits a positive local continuation beyond `tau` by standard local
well-posedness.

This theorem does not give a numerical lower bound for that extra endpoint
lifespan. In particular, it does not yet improve the larger explicit B92--B93
horizon `2003/1920000000000000`, and it is not a global regularity theorem.

## 2. Grade-resolved exact center bound

For the 44 B137 launch labels, retain the signed vertical grade `m_j` in the
positive formal majorant:

```text
Phi(u,w)=sum_j a_j w^(m_j) exp(2 tau d_j u).              (2.1)
```

The coefficient

```text
y_(n,m)=(1/n)[u^(n-1)w^m]Phi(u,w)^n                     (2.2)
```

is an upper bound for the weighted mass of all `n`-leaf center trees ending
at vertical grade `m`. This is the B137 finite-ancestry proof with one label
retained. At an internal vertex the actual equation applies `E2`; the positive
formal tree in (2.1) does not. Omitting those intermediate kills only adds
nonnegative tree contributions, so (2.2) remains outward.

The certificate evaluates (2.2) exactly for `1<=n<=20` and `-2<=m<=2`.
It then adds the entire B137 unresolved `n>=21` remainder separately to every
retained grade. Thus no unknown remainder is assigned optimistically. Writing

```text
C_m=sum_(n=1)^20 y_(n,m)+R_21,                           (2.3)
```

the exact bounds are:

| grade | certified upper, approximately | simple strict ceiling |
| ---: | ---: | ---: |
| `-2,2` | `0.73690680056898794` | `737/1000` |
| `-1,1` | `2.142109810428682` | `2143/1000` |
| `0` | `2222663.7332974207` | `2222664` |

Hermitian symmetry is reconstructed exactly, but the source calculation below
keeps ordered grade pairs rather than dividing by symmetry.

## 3. Exact exterior source below eight

Both inputs to `Q(c2,c2)` have grades in `[-2,2]`. Leray projection preserves
vertical grade, so `(I-E2)` retains exactly the ordered pairs with
`|p+q|>2`:

```text
(-2,-2), (-2,-1), (-1,-2),
( 1, 2), ( 2, 1), ( 2, 2).                              (3.1)
```

The B137 convolution inequality has constant one. Therefore (2.3) gives

```text
||g2||_Y
 <=sum_(|p+q|>2) C_p C_q
 =4 C_1 C_2+2 C_2^2
 =7.4002044129314095...
 <3701951/500000
 <8.                                                        (3.2)
```

This estimate uses no cancellation such as `Q(S,S)=0`. It survives the looser
unprojected label tree and fivefold assignment of the unresolved remainder.

## 4. The full nonautonomous Volterra inverse

B137 gives the strict center bound

```text
C=sup_t||c2(t)||_W < Cbar=2222670.                       (4.1)
```

Let `B(t)=DN(c2(t))` and `Vh=K(Bh)`. Submultiplicativity gives

```text
||B(t)||_(W->W_-1)<2Cbar.                               (4.2)
```

For `r>0`, the Fourier heat multiplier obeys

```text
||exp(rDelta)||_(W_-1->W)<=(2er)^(-1/2).                 (4.3)
```

The singularity is integrable. It proves `K:Y->Z`: near time zero its norm is
at most `sqrt(2t/e)`, while continuity at a positive time follows by splitting
the integral away from its diagonal and using strong heat continuity there;
the remaining near-diagonal piece is uniformly small by (4.3). Finite-mode
approximation gives the same conclusion directly.

Preserve the order of every Volterra integration. The beta integral for `n+1`
copies of `r^(-1/2)` gives, for `n>=0`,

```text
||V^n Kf(t)||_W
 <=[1/(2Cbar)]
   q_t^(n+1)/Gamma((n+3)/2) ||f||_Y,

q_t=Cbar sqrt(2 pi t/e).                                 (4.4)
```

The positive series converges for every finite `q_t`. Hence

```text
S=sum_(n>=0)V^nK                                         (4.5)
```

converges in operator norm from `Y` to `Z`. Absolute convergence and the
Volterra identity give

```text
Sf=K[f+B Sf].                                             (4.6)
```

Thus `S` is the full infinite-dimensional causal mild solution operator, not
a finite or approximate matrix inverse. If `h=Vh`, then `f=Bh` belongs to `Y`
and `h=V^(n-1)Kf` for every `n>=1`. Equation (4.4) tends to zero with `n`, so
`h=0` and the linear mild solution is unique.

Define

```text
E_(1/2)(q)=sum_(k>=0)q^k/Gamma(k/2+1).
```

Summing (4.4) yields

```text
||S||
 <=[E_(1/2)(q_tau)-1]/(2Cbar).                           (4.7)
```

For `q>=0`, the exact identity

```text
E_(1/2)(q)=exp(q^2)(1+erf(q))<2exp(q^2)                  (4.8)
```

reduces the estimate to elementary exponential bounds.

## 5. Entirely rational inverse cap

Use

```text
pi<22/7,             e>19/7.                             (5.1)
```

The lower bound for `e` already follows from the finite exponential sum
through `1/5!`, which is `163/60>19/7`. Equations (4.1) and (5.1) give

```text
q_tau^2
 <(44/19)Cbar^2 tau
 =543428812179/47500000000
 =11.4406065721... <23/2.                                (5.2)
```

For completeness, the exponential series gives
`e<8/3+(1/24)sum_(j>=0)5^(-j)=87/32<11/4`; hence also
`sqrt(e)<5/3`. These bounds imply

```text
exp(q_tau^2)
 <e^(23/2)
 <(11/4)^11(5/3)
 =1426558353055/12582912.                                (5.3)
```

Substitution into (4.7)--(4.8) gives

```text
||S||
 <[1426558353055/12582912]/2222670
 =285311670611/5593532203008
 <37/500.                                                 (5.4)
```

There is no hidden division by an upper bound in (5.4). The factor containing
`q_tau` cancels exactly when the shifted gamma series is written as (4.7).
This repairs a rejected preliminary estimate that divided in the wrong
direction.

## 6. Nonlinear correction radius

Define on the closed ball `B_r={w in Z:||w||_Z<=r}`

```text
T(w)=S[g2+Q(w,w)].                                       (6.1)
```

Equations (1.5), (1.7), and the constant-one quadratic bound give

```text
||T(w)||_Z<Rbar(8+r^2),

||T(w)-T(v)||_Z
 <=Rbar(||w||_Z+||v||_Z)||w-v||_Z.                       (6.2)
```

With `r=2/3`, it is already enough to use the coarser `Rbar<37/500`:

```text
(37/500)(8+4/9)=703/1125 <2/3,

2(37/500)(2/3)=37/375 <1/10.                             (6.3)
```

The equivalent discriminant gate has the strict margin

```text
1-4(37/500)^2 8=12887/15625 >4/5.                        (6.4)
```

Banach's theorem gives a unique fixed point in `B_(2/3)`. The executable
stores the sharper values obtained from the exact rational `Rbar`; its
self-map upper is about `0.43073`, its Lipschitz upper is about `0.06801`, and
its discriminant lower is about `0.91674`.

Uniqueness is not limited to this ball. If two `Z`-mild solutions are given,
their difference satisfies a weakly singular Volterra inequality whose
coefficient is bounded by `2Cbar` plus the two finite `Z` norms. On a short
subinterval the corresponding heat-Volterra gain is below one. Equality at
the left endpoint then propagates across finitely many such subintervals,
giving uniqueness throughout `[0,tau]`.

## 7. Gluing to the full Navier--Stokes equation

The projected center equation and definition (1.4) give

```text
c2=exp(tDelta)U0+K[Q(c2,c2)-g2].                         (7.1)
```

The fixed-point identity and (4.6) give

```text
w=K[g2+DN(c2)w+Q(w,w)].                                  (7.2)
```

Adding (7.1) and (7.2), using the symmetric polarization of `Q`, yields

```text
u=exp(tDelta)U0+K Q(u,u),              u=c2+w.            (7.3)
```

The source sign is plus in (7.2), because `g2` is the negative of the
conventional projected-equation residual. Every construction preserves mean
zero, Hermitian reality, and transversality.

Finite `W` norm supplies exponential horizontal word decay and exponential
vertical-grade decay. The word-to-physical comparison from B137 therefore
places `u` uniformly in every spatial Sobolev space. Apply the mild equation
in successively smaller exponential weights, where every polynomial Fourier
multiplier is bounded; standard analytic-semigroup bootstrapping then gives
time differentiability and classical smoothness. The usual smooth periodic
local theory continues the endpoint for some positive time. The continuation
length is not quantified here.

## 8. Exact arithmetic record

The executable is
`src/ns_persistence/certification/projected_center_correction.py`, exercised by
`tests/test_b138_projected_center_correction.py`. Its frozen digests are

```text
grade coefficients, n major and m=-2,...,2 minor
a1a80fb20d63dd8ec6347ebf08c5a7f8e45a934ba2e1f42872ffce3af8023806

grade bounds
4c56fb22e7b6a74cd6981f7a3abed4cd6a7dc991a78b8ebd9121c938a2d00c0e

ordered exterior pairs
2381a33feb9cef7c60a879b23c6a6d217b108f099b42b1cea34d3a8f80ae0d0b

exact exterior-source fraction
019c911845f9557ff41a71cb239b20711a87048bde8e5159be5c2341adbc3b20

mathematical payload
6a254207a17ee900fa198f25c7ac156634f9c9463be9f56881c175949d43754f
```

An independent exact replay parsed the B134 launch literals without importing
B138. It matched every grade coefficient and digest, charged the complete
unresolved remainder to every grade, retained all six ordered exterior pairs,
and independently obtained (3.2).

## 9. Truth boundary

B138 proves an exact correction radius and full infinite-dimensional mild
solution around the projected center on a very short slab. It is a real
theorem-level advance over B137's tail-only result.

It does not prove a global-in-time bound, entry into B95, a continuation chain,
regularity for arbitrary smooth data, exclusion of every blowup scenario, or
the Clay Millennium problem. Its current slab is slightly shorter than the
already certified B92--B93 existence horizon. The next meaningful target is to
optimize or iterate this exact correction radius past that horizon and then
seek a quantitative continuation mechanism.

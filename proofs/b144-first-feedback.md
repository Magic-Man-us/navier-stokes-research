# B144: exact signed first feedback at the B121 critical mode

Date: 2026-08-30

## Theorem and exact scope

Let `H` be the B56 heat evolution, `D1` the exact B96 first Duhamel iterate,
and

```text
a=H+D1,
g=Q(a,a)-Q(H,H).
```

For the correction `w=u-a`, put `K` for heat Duhamel and define the first two
terms of the signed linear Volterra series by

```text
y0=K g,
y1=K[Q(a,y0)+Q(y0,a)].                                  (1)
```

At

```text
k0=(-338,1690,0),       |k0|^2=2970344,
T4=1/2500000,                                             (2)
```

the permanent exact replay proves the directed intervals

```text
|y0_k0(T4)|
 in [1460.51424901047936348646572844591169622021115358229361464555880665366844130877774867014059,
     1460.51424901047936348646572844591169622021115358229361464555880665366844130877774867014081],

|y1_k0(T4)|
 in [2765.11606896399867277583541058771012013329497357344883441151269025598053490682595327762353,
     2765.11606896399867277583541058771012013329497357344883441151269025598053490682595327762465],

|(y0+y1)_k0(T4)|
 in [2841.75810647345933572239309645995984704256435279149395542259095539432586566333167001148710,
     2841.75810647345933572239309645995984704256435279149395542259095539432586566333167001148994]. (3)
```

These are the corrected 90-digit magnitude enclosures. The original B144
record used Python's ambient-context `abs(Decimal)` operation, which rounded
90-digit directed endpoints to 28 digits before squaring. The executable now
uses context-free `Decimal.copy_abs()` and an explicit 90-digit context for
the exponential argument. Component intervals and exact symbolic ledgers did
not change; magnitude intervals and the mathematical digest did.

Thus the first exact signed linear feedback does not cancel the B121
heat-only coefficient. It rotates the transverse complex coefficient and
strictly increases its magnitude.

This is a theorem about the two-term prefix `(1)`, not the complete linear or
nonlinear correction. Higher linear Volterra terms and `Q(w,w)` can still
cancel it. B144 gives no omitted-chain bound, nonlinear radius, complete B106
endpoint box, trajectory through `T4`, B95 entry, continuation, global
regularity, or Clay result.

## Frozen dependencies

The proof-bearing test locks the following upstream bytes.

| artifact | SHA-256 |
| --- | --- |
| `proofs/b116-first-picard-defect-support.md` | `eac96beaf6cb8adc5c1e5d337240041ba5c3d78ceef5bcfdd9423d9494dbd266` |
| `tests/test_b116_first_picard_defect_support.py` | `983b1d4bb77d29c5493b0e69dd880f835385a98f1a0ca9f381a21a0da13e370d` |
| `proofs/b121-first-picard-positive-majorant-no-go.md` | `0aa2860133723ea3407dbaf60058a54c6223ddb625f0a62821d8eb9889dd4867` |
| `tests/test_b121_first_picard_positive_majorant_no_go.py` | `7d3a4d44fdaefd64e4ff0f7c0bbe40ecc9067377d2e1cf31fa6ca37368cc0d6e` |
| `proofs/b143-resonance-boundary.md` | `c3316389f9625fd751ca7f13bc520b6bdd09edf2ddd7ae11c1eae12c2d3c0ed4` |
| `tests/test_b143_resonance_boundary.py` | `2d1dcf7306e0991e5c4b7b3545badc996f008fded8c4add2ce5bb30449babee3` |
| `proofs/b106-intermediate-handoff-frontier.md` | `22630efb5c5fc3ac0f34eb5bb189bbd70fa8b0205f4c099420f3a42cca7ad8ea` |
| `tests/test_b106_intermediate_handoff_frontier.py` | `994a882d079f81a5706fb2ee5ce4a4a1badcf116af1a5bfc1ac699eb77fbb5c6` |
| `proofs/b95-lattice-shear-wiener-basin.md` | `29f3699eeb3b5ed89a5e3bdf3836c1b9e6fa7ef4c6f74356139728cbf270f66e` |
| `tests/test_b95_lattice_shear_wiener_basin.py` | `7f62fca360d6db6dfe4e2f9431525723378584d72330afda350c0c8cfcdebb04` |

The production builder consumes only the two exact symbolic fields. The test
independently reconstructs them from B96/B116. Their complete ledgers are

```text
a: 1128 rows,
   8b759e627c30a8fe8eff72c9475bd7574d891d53155c886396dbccbf2611f63d,

g: 246460 rows,
   c9b7e9e2c0f59518f082996f07f041137b215c4c2c84bafbb801ecece5a8114b. (4)
```

## 1. Equation and sign

The center satisfies

```text
a_t-Delta a=Q(H,H).
```

Substitute `u=a+w` into `u_t-Delta u=Q(u,u)`. Exact bilinearity gives

```text
w_t-Delta w-[Q(a,w)+Q(w,a)]=g+Q(w,w),                   (5)
```

with the positive `g` defined above. Consequently both terms in `(1)` have
the displayed positive sign. No convention change or antisymmetrization is
used in the executable.

## 2. Exact exponential-polynomial Duhamel transform

Every center and source row has the form

```text
gamma t^d exp(-rt)
```

with an exact Gaussian-rational vector `gamma`, integer `r`, and nonnegative
integer `d`. For the output heat rate `mu`, direct integration gives, when
`mu!=r`,

```text
K_mu[gamma t^d exp(-rt)]
 =gamma exp(-rt) sum_(j=0)^d
    [(-1)^j d!/(d-j)!/(mu-r)^(j+1)] t^(d-j)
  -gamma exp(-mu t) [(-1)^d d!/(mu-r)^(d+1)].           (6)
```

At confluence,

```text
K_mu[gamma t^d exp(-mu t)]
 =gamma t^(d+1) exp(-mu t)/(d+1).                       (7)
```

The executable applies `(6)`--`(7)` with `Fraction` and aggregates equal
`(mode,rate,degree)` rows exactly. It therefore introduces no static
`1/|mu-r|` estimate and remains regular at the B143 mismatch-two boundary.

## 3. Complete target-derived ancestry

For a center mode `p`, a free-response mode can reach `k0` in one bilinear
step only if

```text
q=k0-p.                                                  (8)
```

The complete center has 658 spatial modes. Intersecting `(8)` with the exact
source support before inspecting coefficients gives 491 ancestors. The
permanent row ledgers are

| object | count | SHA-256 |
| --- | ---: | --- |
| ancestor modes | 491 | `e77c7f950f715af834d8908a582bdd184d37a402f3bf1d12b4aae4afbbab589d` |
| restricted source | 4,788 | `8e36ff715b58a2a8c6f4b11b44e6679a39314ec9ccc68a328239ac8474230659` |
| exact `y0` ancestry | 6,227 | `74a2be7e45dca92609567394b286d23bf99c0b625761909ac3bf8db339961265` |
| active center rows | 820 | `0360960a86faed5ca073aa3b5fe65d0aeefeac7279f638ec601ec53ac11edbe1` |
| nonzero ordered interactions | 21,484 | `9f15b5fc534a4f0743e6be72a8bbfef60e085b822a9ee4d29cecddbc47efe622` |
| aggregated `DN(a)y0` source | 369 | `2dd544b839feca559510c0a00c12c6fcb9ce143e3e493ba2469e32448f110192` |
| exact `y1` response | 487 | `b15a8dd4732ee45e339f7567cdfc79c3c723f43057bc66c0672bd3b8ce688ba6` |

The executable uses the unsymmetrized rotational form
`C(x,y)=P[x cross curl(y)]`. B96's polarized nonlinearity is
`Q(x,y)=[C(x,y)+C(y,x)]/2`, so

```text
Q(a,y0)+Q(y0,a)=C(a,y0)+C(y0,a).
```

This fixes the factor of two: both ordered `C` interactions are evaluated
with the exact curl, cross product, and Leray projection before aggregation.
Repeating the entire construction at `-k0` proves exact Hermitian conjugacy.
Every source and response field in the target calculation is exactly
transverse.

The smallest forcing rate in the 369-row target source is `2970346`, only two
above the output rate. This realizes the sharp B143 phase mismatch inside the
actual first feedback.

## 4. Directed endpoint calculation

After the exact transform `(6)`--`(7)`, endpoint evaluation only needs
`t^d exp(-rt)`. The certificate evaluates every exponential with a 90-digit
nearest Decimal value enlarged by one representable number in each direction.
It converts every exact rational factor outward, sums six real component
intervals with directed contexts, and takes the Euclidean magnitude only
after signed aggregation.

The complete interval payload digests are

```text
y0       c3ae128d016f5cffb8db94b930350f9942b7703ff7802dc0dc9759d7af973097,
y1       45609321b615baa3518962e626502e460228f94911b6ad7d2718bc35b9e27d5d,
y0+y1    c536ef39ddba3985d91c6977496b6bc1f331f110a6bc0cae1e389360ec727286. (9)
```

As an independent arithmetic check, the original forcing rows are also
integrated with the direct divided difference `(6)` at 150-digit precision.
All 18 real component values for `y0`, `y1`, and their sum are enclosed: the
12 nondegenerate values lie strictly inside their outward intervals, while
the six structural third-component zeros agree exactly with degenerate
`[0,0]` intervals.

## 5. Necessary omitted cancellation

For a Hermitian field, the pair `+/-k0` contributes `2|w_k0|` to the B106
nonhorizontal Wiener functional `R`. Therefore

```text
R(w(T4))<213/50       implies       |w_k0(T4)|<213/100. (10)
```

Put `h1=w-y0-y1`, containing every higher linear and nonlinear contribution.
The reverse triangle inequality and `(3)` show that `(10)` requires

```text
|h1_k0(T4)|
 >2839.62810647345933572239309645995984704256435279149395542259095539432586566333167001148710. (11)
```

Equation `(11)` is not a lower bound on `h1` for an arbitrary solution. It is
a necessary cancellation amount conditional on the B106 endpoint gate.

## 6. Conditional Volterra--Schur omitted-chain theorem

The finite prefix becomes useful only with a rigorous remainder. Let a fixed
Hermitian Fourier projection split a Banach mild path space into `C` and `T`.
For a bounded causal linear operator `L`, assume the diagonal causal inverses

```text
S_C=(I-L_CC)^-1,       S_T=(I-L_TT)^-1                  (12)
```

exist. For `(I-L)x=f`, define

```text
c0=S_C f_C,       t0=S_T f_T,
A=S_C L_CT,       B=S_T L_TC,
d=c0+A t0,        M=AB.                                  (13)
```

Block substitution gives the exact causal memory identity

```text
x_C=d+M x_C,       x_T=t0+B x_C.                         (14)
```

Let `kappa_alpha(t)=t^(alpha-1)/Gamma(alpha)`. If the integral kernels obey

```text
||A(t,s)||<=a kappa_1/2(t-s),
||B(t,s)||<=b kappa_1/2(t-s),                            (15)
```

then `kappa_1/2*kappa_1/2=kappa_1=1`, so the kernel of `M` is bounded by
`ab`. If `D=||d||_infinity`, induction over the ordered time simplex gives

```text
||M^n d||_infinity<=D (abT)^n/n!.                       (16)
```

Consequently

```text
||x_C-sum_(n=0)^N M^n d||_infinity
 <=D sum_(n=N+1)^infinity (abT)^n/n!.                   (17)
```

No assumption `abT<1` is required. If `q=abT<N+2`, term ratios also give the
exactly executable bound

```text
sum_(n=N+1)^infinity q^n/n!
 <=[q^(N+1)/(N+1)!]/[1-q/(N+2)].                        (18)
```

The constants in `(15)` must include both diagonal resolvents, all
core-to-tail and tail-to-core portals, horizontal-mean and vertical sectors,
the analytic center tail, and the complete nonautonomous propagation. B144
does not supply finite values for them.

## Executable and truth boundary

The strict frozen Pydantic-v2 certificate reconstructs the complete inputs,
target-derived ancestry, exact Duhamel rows, raw ordered interactions,
Hermitian and transverse checks, directed endpoints, independent direct
kernels, pair budget, necessary cancellation interval, and mathematical
digest

```text
51da7457209d732099abf40249ec98e3ca3691161cd505c140197cfb01dc14a8.
```

B144 disproves only the hoped-for cancellation by the first linear feedback.
It does not enclose the full signed linear inverse or nonlinear correction.
It proves no B106 endpoint gate, `T4` trajectory, B95 entry, continuation,
arbitrary-data theorem, singularity exclusion, global regularity, or solution
of the Navier--Stokes Millennium problem.

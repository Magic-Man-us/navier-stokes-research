# B149 infinite normal form and quartic obstruction

Date: 2026-08-30
Status: exact theorem for the B148 one-dimensional cubic family and one
precisely scoped scalar-energy ansatz

## Theorem

Adopt the B148 notation

```text
k0=(-338,1690,0),
lambda=|k0|^2=2970344,
e=(0,0,1),
r1=k0-e,
T4=1/2500000,
g(s)=[exp(-lambda s)-exp(-(lambda+2)s)]/2.
```

For each nonzero integer `n`, let `C_n(u)` be the complete real-Hermitian
cubic contribution identified in B148 with Fourier factors

```text
e, n e, s_n=k0-(n+1)e.
```

Set

```text
A_n=lambda+2n^2+2n+2
```

and let `h_n` be the unique solution of

```text
h_n'+A_n h_n=g,
h_n(0)=0.
```

Then the series

```text
P3_infinity(s,u)=sum_(n!=0) h_n(s) C_n(u)
```

is absolutely defined for every divergence-free real `L2` Fourier field. On
every Leray--Hopf solution on `[0,T4]`, its finite Fourier-cylinder chain
rules pass to an integrated limit. The limit cancels the complete explicit
one-dimensional B148 cubic family, and its quartic derivative belongs to
`L1(0,T4)`.

This legal infinite storage still cannot improve B146 if the only additional
owner is a nonnegative scalar multiplier of total energy and the comparison
is required on the full energy ball. Every such multiplier satisfies

```text
beta(T4)||U0||_2^2
>226568302539101923073576954697282039386329228529079979
 /12878062717356379174174604322573473146800000
=17593352937.6080....
```

The required B146 improvement budget is only

```text
X*=150406478727049/250000000
  =601625.914908196.
```

Therefore the infinite explicit cubic normal form plus scalar total energy is
obstructed. The theorem does not cancel the other full-lattice cubic
families, reject degree-four or nonpolynomial storage, control the reachable
set, or prove any regularity statement.

## 1. Exact heat-block solution

For nonnegative `A,r`, define

```text
J(A,r;s)=[exp(-r s)-exp(-A s)]/(A-r),  A!=r,
J(A,A;s)=s exp(-A s).
```

Variation of constants gives

```text
h_n(s)=[J(A_n,lambda;s)-J(A_n,lambda+2;s)]/2.
```

Write

```text
d_n=A_n-lambda=2(n^2+n+1).
```

For `n` different from `-1,0`, this is the exact three-atom expression

```text
h_n(s)= exp(-lambda s)/(2d_n)
        -exp(-(lambda+2)s)/(2(d_n-2))
        +exp(-(lambda+d_n)s)/(d_n(d_n-2)).
```

The two integer roots of `d_n=2` are `-1` and `0`. The mean-zero family
excludes `0`; the remaining resonant coefficient is

```text
h_-1(s)= [exp(-lambda s)-exp(-(lambda+2)s)]/4
         -(s/2)exp(-(lambda+2)s).
```

Direct differentiation of the polynomial heat atoms proves

```text
h_n(0)=0,
h_n'+A_n h_n=g
```

for every admissible index, including the resonance.

Since `g` is nonnegative and `g(r)<r` for positive `r`, variation of constants
also gives

```text
0<=h_n(s)
 <=s integral_0^s exp[-A_n(s-r)]dr
 <s/A_n
 <=T4/A_n
 <=T4/n^2.
```

No floating exponential evaluation is used in this identity or bound.

## 2. Uniform cubic tensor bound

Let `p+q=r`, let `x` and `y` be transverse to `p` and `q`, and let `P_r` be
the orthogonal Leray projector. Adding the two ordered projected cross-curl
interactions used by B144 gives the algebraic identity

```text
S_r(p,x;q,y)
=-i P_r[((r dot x)y)+((r dot y)x)].
```

It follows immediately that

```text
|S_r(p,x;q,y)|<=2|r||x||y|.
```

Apply this once at the inner output `r1` and once at the target `k0`. The
complete Hermitian orbit therefore obeys

```text
|C_n(u)|<=M3 |u_e| |u_ne| |u_s_n|,
M3=4 K0 K1,
K0=K1=1724,
M3=11888704,
```

because `1724^2` strictly exceeds both `|k0|^2` and `|r1|^2`. The factor four
is the product of the two exact symmetrized constants; it already owns the
real-Hermitian normalization.

## 3. Endpoint convergence

The coefficient restrictions

```text
(u_ne)_(n!=0),
(u_s_n)_(n!=0)
```

are two subsequences of an `l2` Fourier field. Cauchy--Schwarz therefore
gives

```text
sum_(n!=0)|u_ne||u_s_n|<=E(u),
|u_e|<=E(u)^(1/2).
```

With `H0=sup_n h_n<T4`,

```text
sum_(n!=0)|h_n C_n(u)|
 <=M3 H0 E(u)^(3/2).
```

This proves absolute convergence at every endpoint. The storage vanishes at
`s=0`. It also vanishes on the frozen B56 launch: every `s_n` has horizontal
coordinate `(-338,1690)`, and neither that coordinate nor its negative occurs
in the 44-mode launch support.

## 4. Quartic derivative bound

B146 proves, for every fixed nonzero output mode `j`,

```text
|Q_j(u,u)|<=|j|E(u).
```

Define

```text
H1^2=sum_(n!=0)n^2 h_n^2,
Hs^2=sum_(n!=0)|s_n|^2 h_n^2.
```

The rational estimate

```text
sum_(n!=0)1/n^2 < 484/147 < 4
```

and `h_n<T4/A_n` yield

```text
H1^2<T4^2 sum 1/n^2 <4T4^2.
```

Also

```text
|s_n|^2=lambda+(n+1)^2<=A_n,
A_n>=n^2,
```

so

```text
Hs^2
 <T4^2 sum |s_n|^2/A_n^2
 <=T4^2 sum 1/A_n
 <=T4^2 sum 1/n^2
 <4T4^2.
```

Thus

```text
H0<T4,
H1<2T4,
Hs<2T4.
```

Differentiate the three factors of `C_n` separately. Cauchy--Schwarz on the
two untouched factors and the fixed-output bound give respectively

```text
M3 H0 E^2,
M3 H1 E^2,
M3 Hs E^2.
```

Consequently

```text
|sum_(n!=0)h_n DC_n(u)[Q(u,u)]|
 <5 M3 T4 E(u)^2.
```

A Leray--Hopf solution has `E(t)<=E(0)`, so the right-hand side is integrable
on the finite interval.

## 5. Finite-cylinder limit

Use the heat-rate truncations

```text
J_R={n!=0:A_n<=R}.
```

Each set is finite. Every fixed Fourier coefficient of a Leray--Hopf solution
is absolutely continuous: its heat term is integrable coefficientwise, and
the nonlinear term is bounded by `|j|E(0)`. Hence the ordinary chain rule is
valid for every finite polynomial

```text
P3^R=sum_(n in J_R)h_n C_n.
```

The endpoint tails tend to zero by the two `l2` subsequence tails in Section
3. The uncancelled cubic tails tend to zero by the same argument and
`h_n'+A_nh_n=g`. The three quartic tails tend pointwise to zero by the
`H0`, `H1`, and `Hs` weighted `l2` tails. Section 4 supplies the common
`L1` majorant `5M3T4E(0)^2`. Dominated convergence therefore passes the
finite integrated identities to `R=infinity`.

This proves both the chain rule and cancellation for this explicit
one-dimensional family. It does not provide the shell decay needed for a
three-dimensional family: the multiplicity of lattice indices is a genuine
unclosed boundary.

## 6. Exact quartic ladder

Set

```text
r3=k0-3e=(-338,1690,-3),
a=k0,
b=(1690,338,0),
u_+/-e=x a,
u_+/-r3=-z b.
```

Three recursive applications of the B144 bilinear map give

```text
V_r2=i lambda b,
V_r1=lambda^2 b,
V_k0=-i lambda^3 b.
```

Only `V_r2` is a raw coefficient of `Q(u,u)` on the four-mode witness.
`V_r1` and `V_k0` are the recursive bilinear substitutions inside
`DC_1(u)[Q(u,u)]`; the raw witness coefficients at `r1` and `k0` are zero.

The selected `n=1` block therefore contributes

```text
R4=1690 lambda^3 x^3 z h_1(s).
```

The raw four-mode support generates exactly these nine pair-sum modes:

```text
(-676,3380,-6), (-338,1690,-4), (-338,1690,-2),
(0,0,-2),       (0,0,0),        (0,0,2),
(338,-1690,2),  (338,-1690,4),  (676,-3380,6).
```

Summing all 16 ordered interactions leaves nonzero coefficients only at
`+/-r2` and `+/-r4`; the positive-horizontal outputs are the Hermitian
negatives of the displayed negative-horizontal coefficient. In particular,
the generated modes `0`, `+/-2e`, `k0`, and `r1` all have zero coefficients.

This enumeration isolates the complete residual.

- The B147 target quadratic term vanishes because `k0` is not generated.
- The B148 pair-storage cubic term vanishes because `r1` is not generated.
- The uncancelled cubic family vanishes: `ne` can lie in the support only for
  `n=-1,1`, while the corresponding partners `k0,r2` do not.
- Replacing the outer `e` factor in any stored block gives zero because `e`
  is not generated.
- Replacing `ne` can leave the other two factors in the support only for
  `n=2`; its generated `Q_2e` coefficient is exactly zero.
- Replacing `s_n` can leave the other two factors in the support only for
  `n=-1,1`. The `n=-1` output is `k0`, which is not generated. The `n=1`
  output is `r2`, and this is precisely the displayed ladder.

The negative Hermitian orbit is its conjugate and is already included in the
physical real normalization. Thus no omitted block or lower-degree residual
has been dropped from the obstruction.

At `x=z=251`, exact arithmetic gives

```text
E=748538569376,
D=1111712266850139552,
R4=175793104614813635707074027176960 h_1(s),
R4/(h_1 E)=234848425728228076960,
2D/E=lambda+10=2970354.
```

This witness lies strictly inside the attached launch-energy lower ball.

## 7. Scalar comparison obstruction

Let

```text
C=lambda+10,
delta=1/(2C)=1/5940708,
q0=1-lambda delta=742591/1485177.
```

On `0<s<=delta`, the elementary inequalities

```text
exp(-lambda s)>1-lambda s>=q0,
1-exp(-2r)>2r-2r^2,
exp[-A_1(s-r)]>1-A_1 delta>1/2
```

for `0<=r<=s<=delta`, inside the positive convolution formula for `h_1`,
give

```text
h_1(s)>q0(s^2/4-s^3/6).
```

The quartic witness forces every universal scalar-energy multiplier to obey

```text
beta'+C beta
 >=234848425728228076960 h_1(s).
```

Using the linear lower bound for the integrating factor on `[0,delta]`
produces the exact positive integral

```text
delta^3/24-delta^4/48
=11881415/59785251774178146085186449408.
```

The low-mode-only physical field has zero storage residual. It therefore
gives `beta'+2beta>=0` on the rest of the interval and the exact retention

```text
1-2(T4-delta)=1856470389823/1856471250000.
```

Multiplying the four positive rational factors proves

```text
beta(T4)
>4808432676871718405741198560838684533252339
 /206049003477702066786793669161175570348800000.
```

The attached launch-energy bracket then yields the theorem's cost. Its exact
gap above the B146 cap is

```text
8850021670423333922392379263344547425420616663472138587
 /503049324896733561491195481350526294796875000,
```

which is strictly positive.

## 8. Truth boundary

B149 proves that the explicit one-dimensional infinite cubic normal form is a
legal energy-space storage, cancels that family, has an integrable quartic
derivative, and is obstructed when paired only with scalar total energy in a
universal full-state comparison.

It does not own the other full-lattice cubic families, prove a degree-four or
generating-function improvement, control the frozen reachable set, enter
B106 or B95, prove strong or mild existence through `T4`, prove uniqueness or
continuation, establish global regularity, cover arbitrary data, or solve the
Clay problem.

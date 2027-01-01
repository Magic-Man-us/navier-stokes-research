# B148 degree-three storage boundary

Date: 2026-08-30
Status: exact theorem for the frozen B56 datum; one quadratic-storage ansatz
rejected and the first cubic closure boundary proved

## Theorem

Use the B147 terminal functional and write

```text
k0=(-338,1690,0),
lambda=|k0|^2=2970344,
e=(0,0,1),
r1=k0-e,
T4=1/2500000,
q(s)=exp(-lambda s).
```

Let `B2(u)` be the complete real-Hermitian contribution of the unordered
Fourier pair `{e,r1}` to `b_Psi(u,u)`. Define

```text
g(s)=[exp(-lambda s)-exp(-(lambda+2)s)]/2.
```

Then

```text
g(0)=0,
g'+(lambda+2)g=q,
q B2-partial_s(g B2)+D(g B2)[-Lambda u]=0.
```

The frozen B56 launch has no `r1` coefficient, so this quadratic storage
vanishes at both endpoints of the dual comparison.

Consider the particular ansatz consisting of the fixed B147 covector,
`g(s)B2(u)`, and a nonnegative scalar total-energy multiplier `beta(s)E(u)`.
If `beta(0)>=0` and this ansatz satisfies its universal full-state outward
comparison, then

```text
beta(T4)
>128988243601809970616644036467024669
 /115613194740999100820425029313374500000
```

and the frozen B56 energy bracket implies

```text
beta(T4)||U0||_2^2
>6077790699021557295964507161354023778783323109
 /7225824671312443801276564332085906250
=841120699.0879885....
```

This exceeds the B146 improvement threshold

```text
X*=150406478727049/250000000
  =601625.914908196
```

by the exact positive fraction

```text
48587547645141701858558425902083269002312043638299
/57806597370499550410212514656687250000000.
```

Therefore this selected-pair quadratic normal form plus scalar total energy
cannot improve B146 through a universal full-state comparison. This does not
reject other quadratic storages, matrix weights, multiple pair blocks, extra
moments, or reachable-set estimates.

The cubic remainder `R3=DB2[Q]` contains an infinite nonzero Hermitian family.
For every `n` in `Z` except zero, choose the inner split

```text
m_n=n e,
s_n=k0-(n+1)e,
```

with coefficient `a=k0` at `m_n`, coefficient `i b` at `s_n`,
`b=(1690,338,0)`, and outer coefficient `a` at `e`. Both ordered inner
interactions and both outer interactions give

```text
Q_r1(a,i b)=lambda b,
terminal pairing=1690 lambda^2=14910774478387840.
```

The total linear heat rate is

```text
A_n=lambda+2n^2+2n+2=A_(-n-1).
```

There are infinitely many distinct rates. In particular,
`A_1=A_-2=lambda+6`, while `A_2=lambda+14`. A scalar coefficient satisfying
`h'+A_1 h=g` cannot simultaneously satisfy `h'+A_2 h=g`, because subtraction
would give `-8h=0` while `g(s)>0` for positive `s`. Hence one scalar `h`
cannot close the complete cubic family.

For the selected heat block,

```text
h(s)=exp(-lambda s)/12
     -exp(-(lambda+2)s)/8
     +exp(-(lambda+6)s)/24
```

satisfies `h(0)=0` and `h'+(lambda+6)h=g`. If the same `h` were attached to
the `A_2` block, its signed residual would be `-8h`. In the actual finite
storage containing only the selected cubic orbit, however, the omitted
`A_2` orbit remains with coefficient `g`, not `-8h`. The complete infinite
cubic tail is therefore still unowned.

## 1. Exact quadratic cancellation

The two modes in `B2` have total heat rate

```text
|e|^2+|r1|^2=1+(lambda+1)=lambda+2.
```

The derivative of any bilinear form on this fixed pair along `-Lambda u` is
therefore `-(lambda+2)B2`. The two exact heat atoms of `g` give

```text
g'+(lambda+2)g
=[(lambda+2-lambda)/2]exp(-lambda s)
=q.
```

This is a full-fiber identity: it does not depend on a selected polarization
or amplitude.

## 2. Physical cubic witness

Set

```text
r2=k0-2e,
a=k0,
b=(1690,338,0),
u_+/-e=x a,
u_r2=i z b,
u_-r2=-i z b.
```

Direct use of the B144 projected cross-curl bilinear map gives, at unit
amplitude,

```text
Q_r1(u_e,u_r2)+Q_r1(u_r2,u_e)
 =(5019881360,1003976272,0)
 =lambda b,
```

and the outer target interaction is

```text
-i(14910774478387840,2982154895677568,0).
```

The B147 terminal Riesz pairing is therefore `1690 lambda^2`. At `x=z=251`,
the complete physical Hermitian field has

```text
E=748538569376,
D=1111710395503716112,
R3=235787819431140989267840,
R3/E=314997555340,
2D/E=lambda+5=2970349.
```

The next integer amplitude gives

```text
4 lambda 252^2=754514901504>868276^2,
```

so `251` is the largest integer amplitude inside the attached launch-energy
lower ball.

## 3. Exact scalar comparison

Set

```text
C=lambda+5,
delta=1/(2C)=1/5940698.
```

For `0<s<=delta`, elementary exponential inequalities give

```text
g(s)>
[(lambda+10)/(2C)](s-s^2)
=1485177/2970349 (s-s^2).
```

The physical cubic witness forces

```text
beta'+C beta>=314997555340 g(s).
```

Using `exp[-C(delta-s)]>1-C(delta-s)` and dropping the nonnegative linear term
in `s` leaves the exact integral lower bound

```text
delta^2/4-delta^3/6
=4455523/628975429622146045176.
```

On the remaining interval, the physical field supported only at `+/-e` has
zero `B2` and `R3` residual and gives `beta'+2beta>=0`. Thus

```text
beta(T4)>=beta(delta)exp[-2(T4-delta)]
         >beta(delta)[1-2(T4-delta)],
```

where

```text
1-2(T4-delta)=3712934529651/3712936250000.
```

Multiplying these exact factors proves the theorem's endpoint bound.

## 4. Cubic family and heat-block boundary

For every nonzero integer `n`, transversality follows from

```text
(n e).a=0,
[k0-(n+1)e].b=k0.b=0.
```

Moreover

```text
r1.a=lambda,
r1.b=0.
```

These identities make the inner coefficient `lambda b` independent of `n`.
The outer interaction is consequently the same nonzero target coefficient for
every family member. The heat rate expands exactly as

```text
1+n^2+|k0-(n+1)e|^2
=lambda+2n^2+2n+2.
```

Its positive quadratic leading coefficient proves that the set of rates is
unbounded, although the involution `n -> -n-1` pairs equal-rate blocks.

## 5. Truth boundary

B148 proves an exact quadratic normal-form identity, rejects one precisely
declared quadratic-storage-plus-scalar-energy comparison, and proves an
infinite nonzero cubic family that one scalar coefficient cannot cancel.

It does not bound the infinite cubic tail, prove a degree-three improvement,
control the reachable set, enter B106 or B95, prove strong or mild existence
through `T4`, prove uniqueness or continuation, establish global regularity,
cover arbitrary data, or solve the Clay problem.

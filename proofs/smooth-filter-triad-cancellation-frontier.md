# Smooth-filter cancellation on the exact B29 triad

## Exact scope

This note evaluates B29's explicit bounded-`D` three-mode family through a radial multiplier. The
general weighted formula, jump criterion, continuity and Holder estimates, `C^1` asymptotic,
compact smooth plateau cases, rational example, and narrowing-symbol counterfamily below are exact
for that family. They do not establish a universal smooth-filter flux estimate for arbitrary
unit-enstrophy fields.

The fixed torus, Fourier normalization, and nonlinear sign convention are those of B29. A real
radial multiplier acts by

```text
(M_q f)^hat(k)=m(|k|/q) fhat(k),
a(s):=m(s)^2.                                                (1)
```

The kinetic flux occurring in B30 is

```text
Phi_q^m=(M_qv,M_qN(v))_2=(a(A^(1/2)/q)v,N(v))_2.             (2)
```

The square in `a=m^2` is essential: B29's sharp projector hides it because `P_q^2=P_q`.

## Exact B29 transfer ledger

For integer `n>=2`, B29 uses

```text
p=(0,1,0),                k=(n,0,0),
r=(n,-1,0),               k=p+r,                             (3)
```

and the positive-side coefficients

```text
vhat_n(p)=(1,0,0),
vhat_n(k)=i n^(-2)(0,1,0),
vhat_n(r)=n^(-3)(1,n,0),                                    (4)
```

together with their Hermitian conjugates. Repository-native exact convolution gives the modal
energy transfers, already summed over each conjugate pair,

```text
T_p= 2n^(-5),
T_k=-2n^(-3),
T_r= 2(n^2-1)n^(-5).                                        (5)
```

They satisfy

```text
T_p+T_k+T_r=0,
T_p+n^2T_k+(n^2+1)T_r=0.                                    (6)
```

The raw squared enstrophy and dissipation are

```text
G_n=2[1+n^(-2)+(n^2+1)^2n^(-6)],
D_n^raw=2[2+(n^2+1)^3n^(-6)].                               (7)
```

For the unit-enstrophy state `w_n=v_n/G_n^(1/2)`, therefore,

```text
Phi_q^m(w_n)=Phi_q^m(v_n)/G_n^(3/2),
G_n->2,                       D(w_n)=D_n^raw/G_n<3.          (8)
```

Thus every asymptotic below remains inside one uniform `D` ceiling.

## Exact general radial-weight formula

Let `q_n>0` be arbitrary and put

```text
x_n=n/q_n.
```

The three squared multiplier weights are

```text
A_n=a(x_n/n),
B_n=a(x_n),
C_n=a(x_n sqrt(1+n^(-2))).                                  (9)
```

Multiplying the exact ledger (5) by these weights gives

```text
Phi_(q_n)^(m,raw)
 =2n^(-5)[A_n-n^2B_n+(n^2-1)C_n]

boxed:
Phi_(q_n)^(m,raw)
 =2n^(-3)(C_n-B_n)+2n^(-5)(A_n-C_n).                        (10)
```

Formula (10) is exact for every choice of the three weights; it does not assume monotonicity,
continuity, or smoothness of `m`.

## Exact jump criterion for survival of the cubic power

Take `q_n=alpha n`, `alpha>0`, and set `s_0=1/alpha`. Suppose `a(s_0+)` exists and `a` is bounded
near zero. Then `B_n=a(s_0)` while `C_n->a(s_0+)`, so (8)--(10) give

```text
boxed:
lim_(n->infinity) q_n^3 Phi_(q_n)^m(w_n)
 =alpha^3 [a(s_0+)-a(s_0)]/sqrt(2).                         (11)
```

The order-`q^(-3)` family survives exactly when the mode lying on the boundary receives a
different squared weight from modes immediately outside it. For B29's convention

```text
a(s)=1_(s<=1),                   alpha=1,
```

one has `a(1)=1`, `a(1+)=0`, and (11) is `-1/sqrt(2)`. With the strict convention
`a(s)=1_(s<1)`, both high modes receive weight zero; only `T_p=2n^(-5)` remains. Thus the sharp
family depends on the boundary inclusion convention as well as the discontinuity.

More generally, a discontinuous symbol can retain order `q^(-3)` whenever `x_n` and
`x_n sqrt(1+n^(-2))` lie on sides whose weights differ by order one. For a fixed continuous
symbol their separation is too small:

```text
x_n[sqrt(1+n^(-2))-1]=O(n^(-2)).                            (12)
```

## Continuous and Holder symbols

Assume `q_n/n->alpha>0`, so `x_n->s_0=1/alpha`. If `a` is continuous at `s_0` and bounded near
zero, then (10) implies

```text
Phi_(q_n)^m(w_n)=o(n^(-3)).                                 (13)
```

Continuity cancels the cubic coefficient but supplies no universal algebraic improvement without
a modulus of continuity.

If `a` is locally Holder with exponent `0<beta<=1` near `s_0`, then (12) gives

```text
|C_n-B_n|=O(n^(-2beta)).
```

The second difference in (10) is bounded, hence

```text
boxed:
Phi_(q_n)^m(w_n)
 =O(n^(-min{3+2beta,5})).                                  (14)
```

In particular, a fixed locally Lipschitz radial symbol makes this family `O(n^(-5))`.

## Exact C1 coefficient

Assume additionally that `a` is continuous at zero and `C^1` near `s_0`. The elementary limit

```text
n^2[x_n sqrt(1+n^(-2))-x_n]->s_0/2                          (15)
```

and the mean-value theorem give

```text
n^2(C_n-B_n)->(s_0/2)a'(s_0),
A_n-C_n->a(0)-a(s_0).                                       (16)
```

Combining (8), (10), and (16) proves

```text
boxed:
lim_(n->infinity)n^5 Phi_(q_n)^m(w_n)
 ={s_0a'(s_0)+2[a(0)-a(s_0)]}/(2sqrt(2)),

lim_(n->infinity)q_n^5 Phi_(q_n)^m(w_n)
 =alpha^5{s_0a'(s_0)+2[a(0)-a(s_0)]}/(2sqrt(2)).             (17)
```

The order-`q^(-5)` coefficient cancels precisely when

```text
s_0a'(s_0)+2[a(0)-a(s_0)]=0.                               (18)
```

Equation (18) is only a cancellation condition for this family; it is not a general flux law.

## Compact C-infinity low-pass placement

Let `m` be one fixed `C^infinity` low-pass symbol satisfying

```text
m(s)=1 for s<=rho,                 m(s)=0 for s>=R,
0<rho<R.                                                    (19)
```

For `q_n=alpha n`, the limiting high-mode position is again `s_0=1/alpha`.

1. If `s_0<rho`, all three modes eventually lie in the unit plateau. Equation (6) makes the
   filtered flux exactly zero.

2. If `s_0=rho`, smooth attachment to the constant plateau makes `a-1` flat at `rho`. For every
   integer `N>=1`,

   ```text
   C_n-B_n=O(n^(-2N)),             A_n-C_n=O(n^(-2N)).       (20)
   ```

   Hence this family decays faster than every algebraic power.

3. If `rho<s_0<R`, the cutoff lies in the transition. Equation (17) gives the generic order
   `n^(-5)` coefficient; (18) identifies exceptional further cancellation.

4. If `s_0=R` or `s_0>R`, then for all sufficiently large `n`,

   ```text
   A_n=1,                         B_n=C_n=0,
   Phi_(q_n)^(m,raw)=2n^(-5),
   n^5 Phi_(q_n)^m(w_n)->1/sqrt(2).                          (21)
   ```

Thus both common compact-filter placements cancel B29's cubic sharpness: a symbol equal to one
through `s=1` and supported through `s=2` is super-algebraically small at `q=n`, while a symbol
equal to one below `1/2` and supported through `s=1` gives exactly the order-`n^(-5)` low-mode
transfer.

## Exact rational smooth-symbol example

Take the fixed noncompact smooth symbol

```text
m(s)=1/(1+s^2),                   a(s)=1/(1+s^2)^2,
q_n=n.                                                      (22)
```

Its exact weights on the three modes are

```text
A_n=n^4/(n^2+1)^2,
B_n=1/4,
C_n=n^4/(2n^2+1)^2.                                        (23)
```

Moreover,

```text
a(0)=1,                         a(1)=1/4,
a'(1)=-1/2,
a'(1)+2[a(0)-a(1)]=1.                                     (24)
```

Therefore (17) becomes

```text
boxed:
n^5 Phi_n^(m,raw)->1,
n^5 Phi_n^m(w_n)->1/(2sqrt(2)).                             (25)
```

Every finite-`n` weight and raw flux in (23)--(25) is rational and is reconstructed in the B31
regression through the repository's exact sparse convolution.

## Exact smooth narrowing counterfamily

Smoothness without uniform symbol bounds is insufficient. Choose a fixed `C^infinity` function
`h:R-> [0,1]` such that

```text
h(t)=1 for t<=-1,                  h(t)=0 for t>=2,
```

and define a different compactly supported radial symbol at every `n` by

```text
m_n(s)=h(n^2(s^2-1)),              q_n=n.                   (26)
```

For the three B29 radii, the arguments of `h` are exactly

```text
p: 1-n^2,                         k:0,             r:1.     (27)
```

Thus, writing `H_0=h(0)^2` and `H_1=h(1)^2`, (10) gives the exact identity

```text
boxed:
Phi_n^(m_n,raw)
 =2n^(-3)(H_1-H_0)+2n^(-5)(1-H_1),

lim_(n->infinity)n^3 Phi_n^(m_n)(w_n)
 =(H_1-H_0)/sqrt(2).                                      (28)
```

The cubic family returns whenever `H_1!=H_0`. Every `m_n` is smooth and compactly supported, but
its transition width is order `n^(-2)` and its first symbol derivative is order `n^2`. A theorem
for smooth filters must exclude this narrowing at the sampled radii, for example by fixing one
scaled symbol or imposing suitable uniform local symbol bounds.

## Family-specific verdict

Every theorem above is restricted to the B29 three-mode family. For one fixed Lipschitz symbol and
`q_n/n->alpha` in `(0,infinity)`, it proves cancellation from sharp order `q^(-3)` to at least order
`q^(-5)` along this family. It also shows exactly how a discontinuity, boundary convention, or
nonuniformly narrowing smooth symbol restores the cubic power. None of those statements controls
a general Fourier field.

## Subsequent universal theorem and unsealed sharpness frontier

A universal fixed-symbol smooth-filter estimate is not proved by this family calculation alone.
The subsequent [B32 commutator theorem](smooth-flat-top-flux-commutator-frontier.md) proves the
order-`q^(-7/2)` upper bound for arbitrary fields and fixed flat-top `W^(1,infinity)` profiles.

The next sharpness target is a bounded-`D`, many-triad coherent family for one fixed flat-top
symbol. It is proposed that many-triad accumulation could offset part of the single-triad
`n^(-2)` radial cancellation and approach the universal `q^(-7/2)` upper bound. No such
construction or lower bound is proved in this note.

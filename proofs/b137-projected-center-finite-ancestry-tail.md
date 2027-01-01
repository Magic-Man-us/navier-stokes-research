# B137: projected-center finite-ancestry analytic tail

Date: 2026-08-29
Status: theorem and exact arithmetic certificate on `0<=t<=10^-12`

## 1. The theorem

Let `U0` be the exact 44-mode B56 datum, let `E2` be the projection onto
vertical grades `|k_3|<=2`, and let `c2` be the unique global smooth B125
solution of

```text
partial_t c2=Delta c2+E2 Q(c2,c2),        c2(0)=U0.       (1.1)
```

Let `G` be the symmetric set of forty nonvertical horizontal launch
generators in Gamma coordinates, and let `ell(h)` be the shortest `G`-word
length. Freeze

```text
eta=nu=33/32,
zeta(h,m)=eta^ell(h) (1+|m|) nu^|m|,
tau=10^-12.                                                 (1.2)
```

For a mean-zero transverse Fourier field define

```text
||u||_W=sum_(h,m) zeta(h,m)|u_(h,m)|_2.                    (1.3)
```

Then on `0<=t<=tau`, the exact projected center has an absolutely and
uniformly convergent homogeneous finite-ancestry expansion

```text
c2(t)=sum_(n>=1)c^[n](t),                                  (1.4)
```

where `c^[n]` contains exactly `n` launch leaves. It satisfies

```text
sup_(0<=t<=tau)||c2(t)||_W < 2,222,670,                    (1.5)

sup_(0<=t<=tau)||1_{ell>=3}c2(t)||_W < 4,453.              (1.6)
```

More generally, the strict certified upper bounds for the word tails
`ell>=R` are:

| `R` | strict upper bound |
| ---: | ---: |
| 1 | 2,222,670 |
| 3 | 4,453 |
| 4 | 296 |
| 5 | 22 |
| 6 | 2 |
| 8 | 1 |
| 10 | 1 |

The norm in (1.3) controls a genuine horizontal analytic strip. Uniformly on
the slab,

```text
sum_(h,m) exp(rho|kappa_h(h)|)|c2_(h,m)(t)|_2 < infinity,
rho=log(33/32)/35426 > 0.                                  (1.7)
```

The theorem is about the exact infinite horizontal tail of the B125 center,
not a Fourier truncation.

## 2. Algebra of the weighted Wiener spaces

The physical Fourier wave vector associated to `(h,m)` is denoted
`kappa(h,m)`. Define the derivative-loss norm

```text
||f||_(W_-1)
 =sum_(h,m) zeta(h,m)|f_(h,m)|_2/max(1,|kappa(h,m)|).      (2.1)
```

The word metric is subadditive, and

```text
1+|m+n| <= (1+|m|)(1+|n|),
nu^|m+n| <= nu^|m|nu^|n|.
```

Therefore

```text
zeta(h+h',m+m') <= zeta(h,m)zeta(h',m').                  (2.2)
```

Use the symmetric polarization

```text
Q(a,b)=-P_sigma div[(a tensor b+b tensor a)/2].           (2.3)
```

Leray projection is an Euclidean contraction at each nonzero mode, the
Frobenius norm of the symmetrized tensor in (2.3) is at most `|a|_2|b|_2`,
and (2.2) closes convolution. Consequently

```text
||Q(a,b)||_(W_-1) <= ||a||_W||b||_W.                      (2.4)
```

Both `E2` and the heat semigroup are contractions in these norms. If

```text
(Kf)(t)=integral_0^t exp((t-s)Delta)f(s)ds,
```

then

```text
|k|exp(-r|k|^2) <= 1/sqrt(2er)
```

gives the auxiliary Volterra estimate

```text
||Kf||_(C_tW) <= sqrt(2tau/e)||f||_(C_tW_-1).             (2.5)
```

Estimate (2.5) will only be used after the exact tree bound. The sharper
finite-ancestry calculation below keeps each root frequency instead of
paying the uniform square-root time loss at every vertex.

## 3. Homogeneous finite-ancestry expansion

Define finite Fourier sums recursively by

```text
c^[1](t)=exp(tDelta)U0,

c^[n](t)=K E2 sum_(j=1)^(n-1)Q(c^[j],c^[n-j]),   n>=2.   (3.1)
```

Every fixed `c^[n]` is a finite sum. It is mean zero, Hermitian,
transverse, and supported in vertical grades `|m|<=2`. A mode born from `n`
launch leaves has horizontal word length at most `n`; a pure vertical launch
leaf has word length zero. Hence

```text
1_{ell>=R}c^[n]=0                  whenever n<R.           (3.2)
```

Index the 44 signed launch rows by `j`. Let

```text
a_j=zeta(k_j) ceil_(10^-6)(|U0_(k_j)|_2),
d_j=ceil_(10^-6)(|k_j|_2).                                (3.3)
```

The micro-ceilings are outward: their squares enclose the exact rational
squares, while lowering any positive ceiling by `10^-6` destroys that
property. The exact certificate reconstructs every square before accepting
the labels.

Introduce positive formal variables `z_j`, the Euler operator

```text
D=sum_j d_j z_j partial_(z_j),                            (3.4)
```

and the coefficientwise positive formal majorant

```text
partial_t Y=D(Y^2),
Y(0,z)=sum_j a_j z_j.                                    (3.5)
```

### Tree-majorant lemma

For every multi-index `alpha` of total degree `n`, the weighted sum of all
Fourier-tree contributions to `c^[n]` having launch-label multiplicities
`alpha` is bounded by `[z^alpha]Y(t,z)`.

To prove this, start with (3.3) at a single leaf. At an internal vertex,
submultiplicativity (2.2), Leray and `E2` contraction, and (2.3) leave only
the output derivative. The output wave vector is the sum of all descendant
leaf vectors, so its length is at most the sum of their `d_j`. On the formal
monomial this is exactly the action of `D`. The ordered split
`j+(n-j)=n` is exactly the coefficient convolution in `Y^2`. Time
integration gives (3.5), completing induction over the finite binary trees.
The discarded heat factors are at most one, so every inequality is outward.

This proof also explains the factor two in the scalar characteristic below:
it comes from differentiating `Y^2`, not from an optional normalization of
`Q`.

## 4. Exact scalar solution and Lagrange coefficients

Characteristics for (3.5) give

```text
Y(t,z)=sum_j a_j z_j exp(2t d_j Y(t,z)).                  (4.1)
```

Set all label variables equal to `s` and write

```text
Y(t,s)=sum_(n>=1)y_n(t)s^n,
Phi_t(u)=sum_j a_j exp(2t d_j u).
```

Then (4.1) becomes `Y=s Phi_t(Y)`. Lagrange inversion gives the positive
coefficients

```text
y_n(t)
 =(1/n)[u^(n-1)]Phi_t(u)^n
 =(2t)^(n-1)/n!
   sum_(j_1,...,j_n)
     (product_r a_(j_r))(sum_r d_(j_r))^(n-1).            (4.2)
```

The tree-majorant lemma and positivity imply

```text
sup_(0<=s<=t)||c^[n](s)||_W <= y_n(t).                    (4.3)
```

The exact launch reconstruction gives

```text
A=sum_j a_j
 =1096992607706061/512000000
 <2142564,

max_j |k_j|^2=1254970340 <35426^2.                        (4.4)
```

Put

```text
Abar=2142564,       Fbar=35426,
x=2 Fbar Abar tau
 =9487809033/62500000000
 =0.151804944528.                                         (4.5)
```

Using `sum_j a_j<=Abar` and `d_j<=Fbar` in (4.2) yields

```text
y_n(tau) <= T_n
 =Abar n^(n-1)x^(n-1)/n!.                                (4.6)
```

Moreover,

```text
T_(n+1)/T_n
 =x(1+1/n)^(n-1)
 < e x
 < (87/32)x
 =825439385871/2000000000000
 =0.4127196929355 <1.                                    (4.7)
```

Thus the series is absolutely summable, and the unresolved part has the
exact geometric enclosure

```text
sum_(n>=21)y_n(tau)
 <=T_21/(1-(87/32)x).                                    (4.8)
```

For `1<=n<=20`, the certificate evaluates (4.2) with exact rational
arithmetic. It then combines those coefficients with (4.8). For each frozen
shell `R`,

```text
sup_(0<=t<=tau)||1_{ell>=R}c2(t)||_W
 <=sum_(n>=R)y_n(tau)                                    (4.9)
```

by (3.2). The strict ceilings in Section 1 are exactly the outward values of
(4.9).

## 5. From the formal series to the exact B125 center

Equation (4.7) and the Weierstrass M-test give absolute, uniform convergence
of (1.4) in `C([0,tau];W)`. From (2.4),

```text
sum_(j,l>=1)||Q(c^[j],c^[l])||_(C_tW_-1)
 <= (sum_n y_n(tau))^2 < infinity.                        (5.1)
```

Therefore the quadratic double series converges absolutely in
`C([0,tau];W_-1)`. Tonelli's theorem for the nonnegative norm majorant,
followed by boundedness of `K`, permits rearrangement and termwise Duhamel
integration. Summing (3.1) gives exactly

```text
c=exp(tDelta)U0+K E2 Q(c,c).                              (5.2)
```

Every term with `n>=2` vanishes at `t=0`; uniform convergence gives
`c(0)=U0`. Mean zero, Hermitian reality, transversality, and the vertical
band pass from the finite terms to the limit.

It remains to identify this constructed mild solution rather than merely a
formal one. Each horizontal launch generator has physical horizontal length
strictly below `35426`. A shortest word therefore gives

```text
|kappa_h(h)| <= 35426 ell(h),
ell(h) >= |kappa_h(h)|/35426.                             (5.3)
```

Taking `rho=log(33/32)/35426`, equations (1.2) and (5.3) imply

```text
exp(rho|kappa_h(h)|) <= eta^ell(h).                       (5.4)
```

The `W` bound hence places `c` in every horizontal Sobolev space; the finite
vertical band places it in every spatial Sobolev space. In particular, it
belongs to the `L_infinity H1 intersect L2 H2` uniqueness class constructed
in B125. The B125 uniqueness theorem identifies (5.2) with the restriction
of the unique global projected solution `c2`. This proves (1.4)--(1.7) for
the exact center.

## 6. Exact arithmetic record

The executable certificate is
`src/ns_persistence/certification/projected_center_tail.py`, exercised by
`tests/test_b137_projected_center_tree_tail.py`. It reconstructs the literal
B56 launch rather than accepting the scalar totals as inputs.

Frozen exact values include:

```text
coefficient digest, y_1 through y_20
1f724f994d69ed3a89d98c2d901fa9dfc27a4fa04d00a6b990ad192b6e675ca6

shell 1 fraction digest
f55f1e10fbd9216746962f312ab97dcccfa7579f0bf3c6aef6aa85277f369d8a

shell 3 fraction digest
ef7eeac49c07cbb76f840c6b72bff64d1733adf8593721090f2aa48cff3be319

mathematical payload digest
a3436eb30e1427885014a7509ce3b43dc8f6172249049426503c12c94bcce37c
```

The remaining shell-fraction digests are stored and recomputed by the
certificate. An independent replay parsed the frozen B134 launch rows
without importing the B137 module and matched `A`, the maximum frequency,
all twenty coefficients, all seven exact tail fractions, and every digest.

Named hostile mutations are separated by the exact ledger:

1. deleting the factor two changes the coefficient digest and creates a
   false shell-three underbound;
2. rounding the launch magnitudes or frequencies downward violates the
   exact-square outward checks; and
3. starting the shell-three tail at four leaves omits the exact positive
   three-leaf coefficient.

## 7. Immediate portal consequence and boundary

In B135, `c_remote=1_{ell>=3}c2`. From (1.6), (2.4), and (2.5),

```text
||DN(c_remote)h||_(C_tW_-1) < 8906||h||_(C_tW),

||K DN(c_remote)||
 <2 sqrt(2tau/e) 4453
 <2 sqrt(tau) 4453
 =4453/500000
 =0.008906 <0.009.                                      (7.1)
```

This closes the exact center's infinite horizontal Wiener tail and its
ordinary heat-Volterra perturbation size. It does not yet bound B135's signed
finite-core propagator, all nine block gains, or high-high-to-low return.
Opposite remote modes can convolve directly back into the low core, so no
remote Laplacian gap may be inserted into those portals without a separate
proof.

No full-equation correction, Newton radius, endpoint extension, arbitrary
data theorem, singularity result, or Clay Millennium solution is claimed.

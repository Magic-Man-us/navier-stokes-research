# B206: equality-tail depletion

## Theorem

Let `nu>0`, and let `u` be a nonzero, smooth, mean-zero Navier--Stokes solution
on the standard cubic `2pi`-periodic torus, so the Fourier wavevectors are
`kappa_k=k in Z^3`. Assume it is defined on an open interval where the B204
equality

$$
n=2\nu m
$$

holds. Fix an interior time `t0`, put `v=u(t0)`, and use the Fourier and
Parseval conventions

$$
v=\sum_k v_k e^{i\kappa_k\cdot x},\qquad
\mu_k=|\kappa_k|^2,qquad
(f,g)=c_{\mathbb T}\sum_k\operatorname{Re}(\overline{f_k}\cdot g_k),
$$

where `c_T>0`. Define shell masses

$$
a_r=c_{\mathbb T}\sum_{\mu_k=r}|v_k|^2,qquad
A_0=(v,v)=\sum_r a_r.
$$

Let `m` be the lowest active shell, and fix one active `k0` with
`mu_k0=m`. The reverse-heat representation on the open interval supplies an
`eta>0` such that

$$
M_\eta:=\sum_r e^{2\eta r}a_r<\infty. \tag{1}
$$

Then, for every active shell `r>m`, the complete low-output coefficient
identity implies the selected-pair recurrence

$$
\max_{\substack{p+q=k_0\\\mu_p+\mu_q=m+2r}}
\sqrt{a_{\mu_p}a_{\mu_q}}
\ge
\frac{2\nu c_{\mathbb T}|v_{k_0}|}{A_0\sqrt m}
\frac{(r-m)a_r}{r_3(m+4r)}, \tag{2}
$$

where `r3(n)` counts ordered integer triples of squared norm `n`. In
particular, for every `N>=0`, there are trajectory-dependent constants
`C_N,R_N` such that

$$
a_r\le C_N r^{-N}e^{-2\eta r}\qquad(r\ge R_N). \tag{3}
$$

This is tail depletion, not infinite-support rigidity. The full coupled
recurrence (2) may still force finite support; B206 does not decide that.

## Starting rate identity

The reverse-heat reduction gives the full ordered identity

$$
\sum_{\substack{p+q=k\\\mu_p+\mu_q=\sigma}}
\mathcal B_k(v_p,v_q)
=\frac{2\nu}{A_0}v_k
\sum_{\substack{s\\\mu_k+2s=\sigma}}(\mu_k-s)a_s, \tag{4}
$$

with

$$
\mathcal B_k(v_p,v_q)
=P_k\!\left[v_p\times(i\kappa_q\times v_q)\right].
$$

Equation (4) is restated here so that the B206 argument is self-contained. It
uses the complete Fourier convolution, including absent outputs.

At `k=k0` and `sigma=m+2r`, the shell sum on the right has only `s=r`.
Therefore

$$
\sum_{\substack{p+q=k_0\\\mu_p+\mu_q=m+2r}}
\mathcal B_{k_0}(v_p,v_q)
=-\frac{2\nu}{A_0}(r-m)a_rv_{k_0}. \tag{5}
$$

For active `r>m`, the right side is nonzero. Hence the selected pair set is
nonempty. Conversely, an empty selected set forces `a_r=0`; no division by an
empty count is used.

## Exact pair geometry

For any selected pair, put `s=mu_p` and `t=mu_q`. From `p+q=k0` and
`s+t=m+2r`,

$$
m=s+t+2p\cdot q=m+2r+2p\cdot q,
$$

so

$$
p\cdot q=-r. \tag{6}
$$

With `z=2p-k0=p-q`,

$$
|z|^2=2(s+t)-m=m+4r. \tag{7}
$$

Moreover,

$$
s-t=(p-q)\cdot(p+q)=z\cdot k_0,
$$

and Cauchy--Schwarz gives

$$
|s-t|\le\sqrt{m(m+4r)}. \tag{8}
$$

Equation (6) also gives

$$
st=|p|^2|q|^2\ge(p\cdot q)^2=r^2. \tag{9}
$$

Combining the sum and difference yields

$$
\min(s,t)\ge
\frac{m+2r-\sqrt{m(m+4r)}}2. \tag{10}
$$

For `r>=2m`, the right side is at least `r/2`. Indeed this is equivalent to
`r+m>=sqrt(m(m+4r))`, whose square reduces to `r>=2m`.

## Ordered symmetrization and the low-output factor

For divergence-free coefficients, `p dot v_p=q dot v_q=0`. The vector triple
product gives

$$
\begin{aligned}
&\mathcal B_{k_0}(v_p,v_q)+\mathcal B_{k_0}(v_q,v_p)\\
&\quad=-iP_{k_0}\!\left[
(k_0\cdot v_p)v_q+(k_0\cdot v_q)v_p
\right]. \tag{11}
\end{aligned}
$$

The term parallel to `k0` cancels under the Leray projector. Consequently

$$
\left|\mathcal B_{k_0}(v_p,v_q)+\mathcal B_{k_0}(v_q,v_p)\right|
\le2\sqrt m\,|v_p|\,|v_q|. \tag{12}
$$

Let `n_r` be the ordered selected-pair count. The involution `(p,q)->(q,p)`
preserves the set, and `p=q` is impossible by (6). Thus

$$
\sum_{\rm ordered}\mathcal B(p,q)
=\frac12\sum_{\rm ordered}\bigl(\mathcal B(p,q)+\mathcal B(q,p)\bigr).
$$

Using (12),

$$
\left|\sum_{\rm ordered}\mathcal B(p,q)\right|
\le\sqrt m\,n_r\max_{\rm selected}|v_p||v_q|. \tag{13}
$$

The factor `1/2` is exactly canceled by the factor `2` in (12); it does not
remove the `2nu` on the right of (5).

## Lattice count

The map `p -> z=2p-k0` is injective, and (7) places `z` in a fixed parity
class among the integer representations of `m+4r` as three squares. Hence

$$
n_r\le r_3(m+4r). \tag{14}
$$

For completeness, let `r2(n)` be the ordered two-square count and define the
modulo-four character `chi4(d)` to be `0` for even `d`, `1` for
`d=1 mod 4`, and `-1` for `d=3 mod 4`. The two-square formula is

$$
r_2(n)=4\sum_{d\mid n}\chi_4(d),
$$

so termwise absolute values give

$$
r_2(n)\le4d(n)\quad(n\ge1),\qquad r_2(0)=1,
$$

where `d(n)` is the divisor count. Fix `epsilon>0` and choose `P` so that
`2<=p^epsilon` for every prime `p>P`. For these primes and every `a>=0`,
`a+1<=2^a<=p^(epsilon*a)`. For each of the finitely many primes `p<=P`,

$$
C_{\varepsilon,p}:=\sup_{a\ge0}(a+1)p^{-\varepsilon a}<\infty.
$$

Multiplying over the prime factorization of `n` gives the elementary divisor
bound

$$
d(n)\le C_\varepsilon n^\varepsilon.
$$

Slicing a three-square representation by its third coordinate, and treating
the possible zero remainder with `r2(0)=1`, gives

$$
r_3(n)=\sum_{|z_3|\le\sqrt n}r_2(n-z_3^2)
=O_\varepsilon(n^{1/2+\varepsilon}). \tag{15}
$$

Thus, for fixed `m`,

$$
n_r=O_\varepsilon(r^{1/2+\varepsilon}). \tag{16}
$$

## Selected-pair recurrence

By the definition of shell mass,

$$
|v_p||v_q|\le
\frac{\sqrt{a_sa_t}}{c_{\mathbb T}}. \tag{17}
$$

Take norms in (5), then apply (13) and (17). This yields

$$
\max_{\rm selected}\sqrt{a_sa_t}
\ge
\frac{2\nu c_{\mathbb T}|v_{k_0}|}{A_0\sqrt m}
\frac{(r-m)a_r}{n_r}. \tag{18}
$$

Using (14) proves (2). A formula with `nu` in place of `2nu` is a valid weaker
bound, while (18) retains the exact `2nu` coefficient supplied by this
grouping.

All constants here are attached to the fixed trajectory and base time. They
depend on `k0,m,v_k0,A0,nu,c_T`, and later on `eta,epsilon,N`. In particular,
there is no uniform lower bound on `|v_k0|` across solutions.

## Bootstrap without changing the exponential weight

Equation (1) immediately gives

$$
a_s\le M_\eta e^{-2\eta s}. \tag{19}
$$

Suppose inductively that, for active `s>=R_beta`,

$$
a_s\le C_\beta s^{-\beta}e^{-2\eta s}. \tag{20}
$$

Take `r>=max(2m,2R_beta)`. By (10), both selected shells are at least
`r/2>=R_beta`, so (20) applies to both. By (9) and `s+t=m+2r`,

$$
\begin{aligned}
\sqrt{a_sa_t}
&\le C_\beta(st)^{-\beta/2}e^{-\eta(s+t)}\\
&\le C_\beta r^{-\beta}e^{-\eta m}e^{-2\eta r}. \tag{21}
\end{aligned}
$$

Combine the lower bound (2), the upper bound (21), the lattice estimate (15),
and `(r-m)^-1<=2/r` for `r>=2m`. For every fixed
`epsilon in (0,1/2)`,

$$
a_r\le C_{\beta,\varepsilon}
r^{-\beta-1/2+\varepsilon}e^{-2\eta r}. \tag{22}
$$

Thus one application improves `beta` by `1/2-epsilon` and retains the same
`eta`. Fixing `epsilon=1/4` gives a gain of `1/4`. Starting from `beta=0` in
(19), exactly `4N` finite iterations reach `beta=N`. Thresholds and constants
may grow at each step; after finitely many steps, the remaining finitely many
shells can be absorbed into `C_N`. This proves (3).

## The scalar boundary is not a recurrence counterexample

On admissible Stokes shells, consider the abstract scalar sequence

$$
a_r=e^{-2\eta r-\sqrt r},\qquad h_r=0,
$$

and put `a_r=0` off the Stokes spectrum. Writing `Lambda` for the admissible
Stokes shells, it satisfies

$$
\sum_{r\in\Lambda} e^{2\eta r}a_r
\le\sum_{r\ge1}e^{-\sqrt r}<\infty
$$

and, for every `N`,

$$
\sup_{r\in\Lambda} r^Ne^{2\eta r}a_r
\le\sup_{r\ge1}r^Ne^{-\sqrt r}<\infty.
$$

It also satisfies the terminal helicity relation `h_r=c a_r` with `c=0`.
Therefore terminal scalar decay plus shellwise helicity alone does not imply
finite support.

However, this sequence does not satisfy the selected-pair recurrence. For
selected shells `s,t`, equations (9) and `s+t=m+2r` imply

$$
(\sqrt s+\sqrt t)^2=s+t+2\sqrt{st}\ge m+4r.
$$

Consequently

$$
\frac{\sqrt{a_sa_t}}{a_r}
=e^{-\eta m+\sqrt r-(\sqrt s+\sqrt t)/2}
\le e^{-\eta m}. \tag{23}
$$

But (2) and (15), divided by `a_r`, require the maximum ratio to grow at least
like `r^(1/2-epsilon)` for any fixed `epsilon<1/2`. Thus (23) is incompatible
with the recurrence for large active `r`. The sequence is not a full-rate or
NSE counterexample.

## Why the direct high-output copy does not improve the power

Let `k` be an active high output with `rho=mu_k>m`, and inspect the rate
`sigma=rho+2m` in (4). Then

$$
\sum_{\substack{p+q=k\\\mu_p+\mu_q=\rho+2m}}
\mathcal B_k(v_p,v_q)
=\frac{2\nu}{A_0}(\rho-m)a_mv_k. \tag{24}
$$

Now `p dot q=-m`, `|2p-k|^2=rho+4m`, and the count is at most
`r3(rho+4m)=O_epsilon(rho^(1/2+epsilon))`. The symmetrized bound retains
`2sqrt(rho)`. Hence the product of the geometric factor and the count is
`O_epsilon(rho^(1+epsilon))`, canceling the order-`rho` coefficient in (24).

Moreover,

$$
|\mu_p-\mu_q|\le\sqrt{\rho(\rho+4m)}=O(\rho),
$$

so the two input shells need not both lie in a high band. The direct
high-output copy therefore yields no additional inverse power. This is a
limitation of that estimate, not a proof that the complete high-output system
contains no further information.

## Exact witnesses

The certificate reconstructs the low-output data

```text
k0=(1,0,0), p=(1,2,0), q=(0,-2,0), m=1, r=4,
mu_p=5, mu_q=4, z=(1,4,0), |z|^2=17.
```

With divergence-free polarizations `v_p=(2,-1,0)` and `v_q=(1,0,1)`, the two
real pre-`i` projected ordered vectors are `(0,-4,-2)` and `(0,5,0)`. Their
sum `(0,1,-2)` equals the real pre-`i` symmetrized formula. Actual Fourier
bilinear coefficients are `i` times these stored real vectors. The squared
symmetrized norm is `5`, below the exact squared bound `40`.

Direct enumeration gives

```text
r3(17)=48, parity-selected count=16, r3(20)=24.
```

The `z3` slices of `r3(17)` have two-square counts `(8,4,8,4,4)` for
`|z3|=(0,1,2,3,4)` and reconstruct `48` with multiplicities `(1,2,2,2,2)`.

The exact witnesses above are independent arithmetic checks; they are not
asserted to form one common Fourier datum or NSE state. For the separate
constant witness `nu=1/2`, `c_T=2`, `A0=10`, `|v_k0|=1`, `r=4`, `m=1`,
`a_r=5`, and the coarse `r3` count bound `48`, the retained-`2nu` lower bound
is `1/16`; the deliberately weakened `nu` version is `1/32`. The exact parity
count `16` is a separate lattice witness and is not substituted into this
constant check.

The high-output witness

```text
k=(0,4,0), p=(1,0,0), q=(-1,4,0)
```

has `rho=16`, input shells `(1,17)`, `p dot q=-1`, `|2p-k|^2=20`, and
explicitly displays the low/high band failure.

## Truth boundary

B206 proves an exact necessary recurrence and arbitrary inverse-power
depletion of the already exponential equality tail. It proves no uniform
constants, no finite-support conclusion for the full recurrence, no
infinite-support rigidity, no continuation, no all-data global regularity, no
Clay result, and no literature-novelty claim.

# B220 draft: the eta-four kernel scalar cannot cancel the returned fundamental

## Status and scope

**EXACT SCOPED KERNEL-CORRECTION NO-GO.** B218 leaves a nonzero
streamwise-zero, `eta=2` scalar residual when the base shear acts on the
vertical component of its forced planar response. This note tests the
smallest correction from the exact B208 kernel that can return to the same
harmonic: an `eta=4` scalar field.

The cancellation equation reduces to one first-order identity. At the
double zero of the base shear it forces an order-one second derivative, so
the correction cannot converge to zero in the stationary-root topology.
Even after abandoning smallness, periodic smoothness imposes a cell moment.
For the B218 narrow-layer response that moment converges to a strictly
nonzero limit, proved by a finite exact rational sum and an analytic tail
bound.

The result excludes only this single kernel harmonic acting on the B218
planar response. It does not exclude multiple kernel harmonics, additional
streamwise blocks, or a coupled infinite correction. It is not a stationary
root, a quartic theorem, a trajectory estimate, or a regularity result.

Work on the normalized `2pi`-periodic cube. Put

\[
 f(z)=\cos z+\cos2z,
 \qquad
 v_0=f(z)e_1,
 \qquad
 \frac32<s\le3.
\tag{1}
\]

The frozen B218 proof and research records have SHA-256 hashes

```text
1b563e56ca3c136245d64573167f7ea62e1c2de2f5b1c2bab4ab00f3cfbbfeb6
a294becc59288b774d15c20a1a9c58e5e85bec1982f5f9120c6ceb9342aecce0
```

respectively.

## 1. The returned planar response

In the B218 orientation, write the positive `eta=2` planar response as

\[
 q_\varepsilon
 =\left(\Psi_\varepsilon'(z)\cos2y,
 2\Psi_\varepsilon(z)\sin2y\right),
\tag{2}
\]

where the two displayed entries are the `e2,e3` components. The even
critical-layer forcing makes `Psi_epsilon` odd about `z=pi`. Periodicity then
gives

\[
 \Psi_\varepsilon(0)=\Psi_\varepsilon(\pi)=0.
\tag{3}
\]

B218 proves that the scalar component of the base interaction at `eta=2` is
nonzero. Its fixed-mode coefficient contains

\[
 -\frac8{25}+\frac4{11}=\frac{12}{275}.
\tag{4}
\]

The candidate kernel correction is

\[
 U_4=K(z)\cos4y\,e_1.
\tag{5}
\]

It belongs to the exact B208 kernel for every smooth periodic `K`.

## 2. Exact harmonic reduction

Direct differentiation gives

\[
 q_\varepsilon\mathbin\cdot\nabla U_4
 =-(2\Psi_\varepsilon'K+\Psi_\varepsilon K')\sin2y\,e_1
 +(-2\Psi_\varepsilon'K+\Psi_\varepsilon K')\sin6y\,e_1.
\tag{6}
\]

The `eta=2` coefficient of
`q_epsilon dot grad(f e1+U4)` is therefore

\[
 2f'\Psi_\varepsilon
 -2\Psi_\varepsilon'K
 -\Psi_\varepsilon K'.
\tag{7}
\]

The overall minus sign in `N(v)=-P((v dot grad)v)` does not change its zero
set. Exact cancellation is equivalent to

\[
 2\Psi_\varepsilon'K+\Psi_\varepsilon K'
 =2f'\Psi_\varepsilon,
\tag{8}
\]

or, after multiplication by `Psi_epsilon`,

\[
 \boxed{
 (\Psi_\varepsilon^2K)'=2f'\Psi_\varepsilon^2.
 }
\tag{9}
\]

This identity is exact. No elliptic estimate or asymptotic truncation has
entered.

## 3. The local trace already forbids a small correction

Put `x=z-pi`. The base profile satisfies

\[
 f'(\pi+x)=-3x+O(x^3).
\tag{10}
\]

For all sufficiently small layer widths, the normalized B218 response has a
simple zero at `pi`:

\[
 \Psi_\varepsilon(\pi+x)=a_\varepsilon x+O(x^3),
 \qquad a_\varepsilon\ne0.
\tag{11}
\]

The nonvanishing follows independently from the coefficient limit in
Section 5. Substitution of a smooth expansion

\[
 K(\pi+x)=k_0+k_1x+k_2x^2+O(x^3)
\]

into (8) gives, successively,

\[
 k_0=0,
 \qquad
 k_1=0,
 \qquad
 4a_\varepsilon k_2=-6a_\varepsilon.
\]

Hence every exact cancellation satisfies

\[
 \boxed{
 K(\pi)=K'(\pi)=0,
 \qquad
 K''(\pi)=-3.
 }
\tag{12}
\]

For `s>3/2`, the second-derivative trace is continuous on `H^(s+2)(T)`.
Consequently no family of exact `eta=4` cancelers can tend to zero in the
`X=H^(s+2)` stationary-root topology. The locally required profile begins

\[
 K(\pi+x)=-\frac32x^2+O(x^3),
\tag{13}
\]

which is order one after the response amplitude cancels from (8).

## 4. Periodic smoothness imposes a cell moment

Integrating (9) from zero to `pi` and using (3) gives the necessary condition

\[
 \boxed{
 \int_0^\pi f'(z)\Psi_\varepsilon(z)^2\,dz=0.
 }
\tag{14}
\]

Thus even an order-one local solution can extend smoothly through both
forced zeros only if this cell moment vanishes.

## 5. Point-layer limit of the B218 response

Let `x=z-pi`. Divide `Psi_epsilon` by the nonzero mass of the even B218
source and by the fixed orientation factor. Its vertical coefficients
converge in `H^2` to a nonzero scalar multiple of

\[
 H(x)=\sum_{n=1}^\infty a_n\sin(nx),
 \qquad
 a_n=\frac{2n}{(n^2+4)(2n^2+3)}.
\tag{15}
\]

Indeed, the normalized Fourier transform of the nonnegative bump square is
bounded by one and tends to one at every fixed centered mode. Since
`a_n=O(n^(-3))`, dominated convergence holds in `H^2`. In particular,

\[
 H'(0)=\sum_{n=1}^\infty n a_n>0,
\tag{16}
\]

which proves the simple-zero assertion used in (11) for sufficiently small
`epsilon`.

On `-pi<x<0`,

\[
 f'(\pi+x)=\sin x-2\sin2x.
\]

It remains to determine the sign of

\[
 I=\int_{-\pi}^0(\sin x-2\sin2x)H(x)^2\,dx.
\tag{17}
\]

## 6. Exact rational sign certificate

For a nonzero integer `r`, define

\[
 S(r)=\frac{(-1)^r-1}{r},
 \qquad S(0)=0,
\]

\[
 K_m(k)=\frac12\left(S(m+k)+S(m-k)\right),
\]

\[
 J_m(n,l)=\frac12\left(K_m(n-l)-K_m(n+l)\right).
\tag{18}
\]

These are exact rational numbers and direct product-to-sum integration gives

\[
 J_m(n,l)=\int_{-\pi}^0
 \sin(mx)\sin(nx)\sin(lx)\,dx.
\tag{19}
\]

Let `H_80` retain modes one through 80. Exact rational summation of

\[
 I_{80}=\sum_{n,l=1}^{80}a_na_l
 \left(J_1(n,l)-2J_2(n,l)\right)
\tag{20}
\]

gives the strict integer comparisons

\[
 I_{80}>\frac7{1000},
 \qquad
 \sum_{n=1}^{80}a_n^2<\frac1{100}.
\tag{21}
\]

No floating-point value is used in these comparisons. For reference only,
the exact fraction in (20) begins numerically at

```text
0.007747014722792972...
```

Since `0<a_n<n^(-3)`, the tail obeys

\[
 \|H-H_{80}\|_{L^2(-\pi,0)}^2
 =\frac\pi2\sum_{n>80}a_n^2
 <\frac{11}{35\,80^5}<10^{-10}.
\tag{22}
\]

The second inequality in (21) and `pi/2<11/7` give

\[
 \|H_{80}\|_{L^2(-\pi,0)}<\frac17.
\]

Finally, `|sin x-2sin2x|<=3`, so Cauchy--Schwarz yields

\[
 |I-I_{80}|
 <3\left(2\frac17\,10^{-5}+10^{-10}\right)
 <10^{-5}.
\tag{23}
\]

Therefore

\[
 \boxed{
 I>\frac{699}{100000}>0.
 }
\tag{24}
\]

The `H^2` convergence in Section 5 now shows that the normalized moment in
(14) converges to a nonzero scalar multiple squared times `I`. Hence (14)
fails for every sufficiently narrow B218 layer.

## 7. The correction would create new equations anyway

Using (8), the `eta=6` coefficient in (6) can be rewritten as

\[
 -2\Psi_\varepsilon'K+\Psi_\varepsilon K'
 =2f'\Psi_\varepsilon-4\Psi_\varepsilon'K.
\tag{25}
\]

It is not forced to vanish. Interaction of `U4` with the B218 seed blocks
also shifts their `eta=+-1` frequencies to `eta=+-3,+-5`. Thus the candidate
would open new equations even if its local and periodic obstructions were
removed.

## 8. Conclusion and truth boundary

For the B218 forced planar response and all sufficiently small layer widths:

1. exact cancellation by one `eta=4` kernel scalar forces `K''(pi)=-3`, so
   the scalar is not a small perturbation of the base;
2. no smooth periodic `K` solves the cancellation identity, because its
   necessary cell moment converges to the strictly positive quantity (24);
3. the attempted correction also creates `eta=6` and shifted seed equations.

This is a no-go for one exact kernel harmonic and one fixed B218 response.
It does not exclude a coupled cancellation involving multiple planar modes,
independent vertical profiles, or additional streamwise blocks. No stationary
root, quartic bound, trajectory control, global regularity, or Clay solution
is proved. No literature-novelty claim is made.

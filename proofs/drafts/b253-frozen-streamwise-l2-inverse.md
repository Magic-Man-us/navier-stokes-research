# B253: frozen streamwise L2 inverse bound

## Claim

For the current B234 analytic heat profile and `beta=1e-8`, the frozen
streamwise operator

\[
P_\beta=A_q+\beta D:
H^2(\mathbb T^2)\cap L^2_0\longrightarrow L^2_0
\]

is invertible and satisfies the explicit rigorous bound

\[
\boxed{\|P_\beta^{-1}\|_{L^2\to L^2}<10^{21}.}
\]

The exact rational value stored by the B253 report is approximately

\[
4.00530899192453\times10^{20}.
\]

This is an operator bound for the frozen linear streamwise equation. It does
not select an exterior source, construct its response, solve the other
stationary equations, construct a stationary root, or control a trajectory.

## 1. Exact retained coupling Gram

Let `P` be B233's projection onto the eight modes

~~~text
(-1,0), (0,-1), (0,1), (1,0),
(-1,-1), (-1,1), (1,-1), (1,1),
~~~

and put `Q=I-P` on the mean-zero space. Define `K=Q A_q P`. For a low input
`(n,m)`, horizontal profile shift `p`, and retained vertical output
`s in [-4096,4095]`, B242's cyclic binary operator uses

\[
j=\operatorname{wrap}_{8192}(s-m)\in[-4096,4095]
\]

and the exact primal coefficient

\[
i\left(m-\frac{nj}{p}\right)q_{|p|,j}.
\]

The mean row and all eight low rows are removed. Every remaining row obeys

\[
2N^2+2s^2-5\ge3,
\]

which is the doubled high-space spectral gap.

All three sealed B234 binary64 coefficient arrays have common exact dyadic
exponent `-141`. Multiplication by six clears every `p` denominator, so the
exact Gram

\[
G_{\rm bin}=K_{\rm bin}^*K_{\rm bin}
\]

is stored as Gaussian integers at common exponent `-282` with the additional
denominator `36`. The Gram is accumulated as conjugate-first times second,
after retaining all collisions. Its diagonal is exactly real and positive.
The canonical digest is

~~~text
4178631a8a6e50a5e60d09b1420feb617719fb6125cf0e6135d55bee8fdc6168.
~~~

The cyclic convention is essential. In particular,

~~~text
input m=-1, output s=4095  ->  j=wrap(4096)=-4096,
input m= 1, output s=-4096 ->  j=wrap(-4097)=4095.
~~~

Discarding these retained-output terms gives a different Gram even though it
does not change the displayed norm digits.

## 2. Exact binary norm bound

For each Gram row, bound every complex off-diagonal modulus by
`abs(real)+abs(imaginary)`. The maximum exact Gershgorin row numerator is

~~~text
3337115671175788968084597416382833293977504987664659900319297756528935744579448494.
~~~

With the common factor `1/(36*2^282)`, this gives the rational upper bound
`g_bin` for `||G_bin||`. The least multiple `u_bin` of `2^-100` satisfying

\[
u_{\rm bin}^2\ge g_{\rm bin}
\]

is checked by the two exact inequalities

\[
u_{\rm bin}^2\ge g_{\rm bin},
\qquad
(u_{\rm bin}-2^{-100})^2<g_{\rm bin}.
\]

It yields

\[
\|K_{\rm bin}\|\le u_{\rm bin}
=0.003453862079463207\ldots.
\]

No floating square root, SVD, or eigensolver is a proof premise.

## 3. Infinite analytic coupling

B242 proves for every input supported in its rectangle, hence for the eight
low modes,

\[
\|P_GK-K_{\rm bin}\|
\le\varepsilon_{242}
=4.2975972335394926\ldots\times10^{-12}.
\]

The total B242 bound includes a harmless positive diffusion-parameter error;
the low-to-high diffusion block itself is zero. B239 separately proves

\[
\|(I-P_G)K\|\le\varepsilon_{239}<10^{-152}.
\]

The retained and exterior outputs are orthogonal. The conservative triangle
bound therefore gives

\[
k:=\|K\|
\le k_+:=u_{\rm bin}+\varepsilon_{242}+\varepsilon_{239}
=0.003453862083760804\ldots<\frac1{200}.
\]

The bridge itself is checked exactly against the predeclared cap

\[
\varepsilon_{242}+\varepsilon_{239}<5\times10^{-12}.
\]

## 4. Block inverse

B252 proves strict accretivity of the exact Feshbach operator with

\[
\operatorname{Herm}F\ge\mu I,
\]

where

\[
\mu=
\frac{6045645202385743765684691537659297013}
{45671926435285412840817505683057934174670290944}.
\]

Consequently

\[
a:=\|F^{-1}\|\le\mu^{-1}.
\]

B233's high-block energy identity gives

\[
b:=\|B^{-1}\|\le\frac{2}{3\beta}=\frac{200000000}{3}.
\]

The exact inverse of

\[
L_\beta=
\begin{pmatrix}M&K^*\\-K&B\end{pmatrix}
\]

has block norms dominated by the symmetric nonnegative matrix

\[
R=
\begin{pmatrix}
a&abk_+\\
abk_+&b+ab^2k_+^2
\end{pmatrix}.
\]

Its Euclidean operator norm is at most its maximum row sum. Therefore

\[
C_0=
\max\{a+abk_+,\;abk_++b+ab^2k_+^2\}
\]

is a rigorous bound for `||L_beta^-1||`. Since `P_beta=L_beta*`,

\[
\|P_\beta^{-1}\|=\|L_\beta^{-1}\|\le C_0<10^{21}.
\]

Every equality and cap in this reduction is checked by exact rational
arithmetic.

## 5. Scope

B253 certifies a universal `L2` inverse constant for one frozen linear
streamwise operator. It uses only the conservative spectral-gap implication

\[
\|D_Q^{-1/2}K\|\le\sqrt{2/3}\,k_+;
\]

it does not yet use the sharper weighted Gram. It does not certify an `H2`
inverse constant, freeze a source, compute a response, or evaluate the other
stationary equations. Those are the next B253 packets. Navier--Stokes
regularity and the Clay problem remain open.

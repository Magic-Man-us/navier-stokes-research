# B243 draft: one exact candidate has a positive full analytic residual

## Status and theorem

**DIRECTED ONE-CANDIDATE CERTIFICATE.** Let $L_\infty$ be the B233 adjoint
formed from the infinite B234 heat profile at

\[
t=\delta=\frac1{100},\qquad \beta=10^{-8},\qquad \lambda=\frac52,
\]

with mean-zero output projection. Let $u_*$ be the unique sealed B241
`Ny=17, Nz=224` candidate, with every stored binary64 real and imaginary
part interpreted as its exact dyadic value. B243 proves

\[
\boxed{
1.2036223840735629500950779166\times10^{-4}
\le\frac{\|L_\infty u_*\|_2}{\|u_*\|_2}
\le1.20362247002550763808\times10^{-4}.
}
\tag{1}
\]

In particular, $u_*$ is nonzero and $L_\infty u_*\ne0$. This exact dyadic
candidate is not an adjoint-kernel vector.

The quantifier in (1) is one fixed candidate. It is not a lower bound over
all vectors and does not imply that the adjoint kernel is absent.

## 1. Sealed candidate

The candidate contains 15,714 coefficients on

\[
|n|\le17,\qquad |m|\le224,\qquad (n,m)\ne(0,0).
\]

Exactly 15,266 stored coefficients are nonzero; all 448 entries on the
$n=0$ row are exact zeros. Its exact squared norm is

\[
\|u_*\|_2^2=
\frac{
241622749669892253723452388219552174124352818355304053111820461089
}{
210624583337114373395836055367340864637790190801098222508621955072
}.
\tag{2}
\]

Integer square-root bracketing at scale $10^{24}$ gives

\[
1.071061433440496667163143
\le\|u_*\|_2\le
1.071061433440496667163144.
\tag{3}
\]

The B241 report, payload, final row, source candidate, and an independent
hexadecimal exact-dyadic coefficient ledger are all separately hashed.
B241's reported binary64 norm is comparison-only and is not used in (2)--(3).

## 2. Exact algebraic cyclic action

Let $G=[-4096,4095]$ and let $\kappa$ be the signed cyclic representative,
including $\kappa(4096)=-4096$. B242 defines the exact algebraic comparison
operator $C_{\rm bin}$. For $|r|\le20$ and $s\in G$,

\[
\begin{aligned}
(C_{\rm bin}u)_{r,s}
={}&-i\sum_{\ell\in\{\pm1,\pm2,\pm3\}}
\sum_{m=-224}^{224}
\left(m-\frac{r-\ell}{\ell}\kappa(s-m)\right)
b_{|\ell|,\kappa(s-m)}u_{r-\ell,m}\\
&+\beta_{\rm bin}\left(r^2+s^2-\frac52\right)u_{r,s},
\end{aligned}
\tag{4}
\]

where absent input coefficients are zero and the $(0,0)$ output is projected
away. The $b_{p,k}$ and $\beta_{\rm bin}$ are exact dyadics obtained from the
sealed binary64 inputs. Every multiplier in (4) is exact rational arithmetic.

## 3. Directed fixed-point replay

All interval endpoints are signed integers representing multiples of
$10^{-30}$. The sealed candidate and NumPy-produced profile values are treated
as exact dyadic inputs and outward-enclosed once. B227's rational enclosure of
$\pi$ and B242's directed root recurrence supply the 8192 roots. No accuracy
claim about the NumPy calculation is used: B242 separately encloses the exact
analytic-profile difference from these dyadic inputs.

The coefficient-to-physical transforms are unnormalized inverse FFTs. The
physical identity

\[
\frac{n}{\ell}(\partial_z Q_\ell)u_n-Q_\ell\partial_z u_n
\tag{5}
\]

is accumulated with outward complex products and exact rational $n/\ell$.
Normalized forward FFTs then return the coefficient intervals, after which
the exact-dyadic diffusion term is added directly. Formula (5) has Fourier
multiplier $-i[m-(n/\ell)\kappa(s-m)]$, so it is exactly (4).

The complete replay uses 76 inverse transforms, 41 forward transforms,
6,230,016 butterflies, 1,720,320 physical row/shift/grid interactions, and
335,872 output rectangles including the preprojection mean. Every output
rectangle is included in the action digest. The maximum real or imaginary
rectangle width is

\[
7.82694756\times10^{-22}.
\tag{6}
\]

For a rectangle $[a,b]+i[c,d]$, the lower squared modulus uses the exact
distance of each interval to zero and the upper uses the largest endpoint
modulus. Exact integer sums, division by (2), and rational square-root
bracketing yield

\[
1.20362242704953528549\times10^{-4}
\le\frac{\|C_{\rm bin}u_*\|_2}{\|u_*\|_2}
\le1.20362242704953530268\times10^{-4}.
\tag{7}
\]

The width in (7) is $1.719\times10^{-21}$. The exact lower and upper squared
energies separately satisfy the disjoint interior, horizontal-exterior, and
vertical-exterior Pythagorean identities. The three outgoing horizontal
shells separately sum to the horizontal exterior. The 5,289 inherited
Nyquist-edge exterior coefficients contribute between
$3.5849256067\times10^{-26}$ and $3.5876874387\times10^{-26}$ of exterior
energy. The preprojection mean modulus is below $8.7\times10^{-23}$.

## 4. Passage to the infinite analytic profile

B242 proves uniformly on this input support that

\[
\frac{\|P_G L_\infty u-C_{\rm bin}u\|_2}{\|u\|_2}
\le\epsilon_G,
\qquad
\epsilon_G<4.2975972335394922084\times10^{-12}.
\tag{8}
\]

B239's exact support-aware theorem gives

\[
\frac{\|(I-P_G)L_\infty u_*\|_2}{\|u_*\|_2}
\le\tau<10^{-148}.
\tag{9}
\]

If $c_-$ and $c_+$ denote the endpoints in (7), the reverse triangle
inequality on $G$, the triangle inequality on $G$, and orthogonality of $G$
and its complement give

\[
\max(0,c_--\epsilon_G)
\le\frac{\|L_\infty u_*\|_2}{\|u_*\|_2}
\le\sqrt{(c_++\epsilon_G)^2+\tau^2}.
\tag{10}
\]

B243 uses the larger rational display cap $10^{-148}$ in the upper endpoint
of (10). Exact rational evaluation and directed square-root bracketing give
(1). The lower endpoint exceeds the frozen $10^{-4}$ theorem gate and the
upper endpoint is below $1.3\times10^{-4}$.

## Scope boundary

B243 rigorously rejects one sealed finite dyadic vector as an exact kernel
vector. It does not prove a uniform singular-value lower bound, exclude a
different kernel vector, construct a normalized cofinal sequence, establish
source incompatibility, produce a stationary root, control a trajectory, or
prove Navier--Stokes regularity. It is not a solution of the Clay problem.

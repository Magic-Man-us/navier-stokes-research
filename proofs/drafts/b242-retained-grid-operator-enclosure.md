# B242 draft: directed retained-grid operator enclosure

## Status and theorem

**DIRECTED FINITE-SUPPORT OPERATOR CERTIFICATE.** Let $L_\infty$ be the
B233 adjoint formed from the infinite B234 heat profile with the exact
parameters

\[
t=\delta=\frac1{100},\qquad \beta=10^{-8},\qquad \lambda=\frac52.
\]

Let $C_{\rm bin}$ be the exact algebraic cyclic operator on the signed
8192 grid whose profile coefficients are the three sealed B234 binary64 DFT
arrays interpreted as exact dyadic numbers, whose transport multipliers are
evaluated as exact rationals, and whose diffusion parameter is the exact
dyadic value of B234's binary64 `beta`. For every vector $u$ supported in

\[
|n|\le17,\qquad |m|\le224,
\]

B242 proves, with $P_G$ denoting the signed vertical-grid and mean-zero
output projection,

\[
\boxed{
\frac{\|P_GL_\infty u-C_{\rm bin}u\|_2}{\|u\|_2}
<4.297597233539493\times10^{-12}<10^{-8}.
}
\tag{1}
\]

The decimal in (1) displays a rational outward bound. The persisted artifact
stores the rational exactly. This theorem is uniform over the finite support;
the B241 candidate is not used to obtain the operator norm.

The intermediary $C_{\rm bin}$ is not B241's floating-point matrix-vector
evaluation. B242 does not enclose transport-multiplier rounding, summation
rounding, the stored candidate vector's action, or its norm. Those are the
next directed-replay gate.

## 1. Operator decomposition

Let $L_{96}$ use the exact analytic profile induced by the first 96 heat
terms, and let $C_{96}$ use the exact 8192-point DFT of exact samples of
that profile. The retained comparison is

\[
P_GL_\infty-C_{\rm bin}
=P_G(L_\infty-L_{96})
+(P_GL_{96}-C_{96})
+(C_{96}-C_{\rm bin})
+D_\beta.
\tag{2}
\]

The four terms in (2) are heat truncation, cyclic sampling alias, directed
sample/coefficient error, and binary diffusion-parameter error. B239's
outside-grid theorem bounds $(I-P_G)L_\infty$ separately. It is not added
again in (2).

For an input vertical frequency $m\in[-224,224]$ and retained output
$s\in G=[-4096,4095]$, the profile difference $r=s-m$ lies in

\[
J=[-4320,4319],\qquad |J|=8640,
\qquad \sum_{r\in J}|r|=18\,662\,400.
\tag{3}
\]

These asymmetric endpoints are used in every term below.

## 2. Directed exact-sample coefficient enclosure

All interval endpoints are signed integers representing multiples of
$10^{-30}$. B227's exact rational Machin, exponential, reciprocal, and
trigonometric enclosures supply the initial intervals. The 8192 roots are
formed by a directed recurrence, and all 13 radix-two FFT stages use outward
integer multiplication, addition, subtraction, and division. Dividing every
butterfly by two gives the normalized DFT convention used by B234. No NumPy
transcendental or FFT accuracy is assumed.

For shift $p\in\{1,2,3\}$, let $d_{p,k}$ be the exact DFT coefficient and
$b_{p,k}$ the sealed binary64 coefficient interpreted as an exact dyadic.
The interval computation supplies

\[
e_{p,k}\ge |d_{p,k}-b_{p,k}|,
\quad E_{p,0}=\sum_{r\in J}e_{p,\operatorname{wrap}(r)},
\quad E_{p,1}=\sum_{r\in J}|\operatorname{wrap}(r)|
e_{p,\operatorname{wrap}(r)}.
\tag{4}
\]

Complex modulus is bounded by the directed real-plus-imaginary absolute sum,
so no square-root rounding enters (4). The exact moments are approximately

| $p$ | max $e_{p,k}$ | $E_{p,0}$ | $E_{p,1}$ |
|---:|---:|---:|---:|
| 1 | 2.41856152086e-19 | 5.3259842734333e-17 | 9.37819394699664e-14 |
| 2 | 8.132251e-24 | 2.472191019e-21 | 5.106955994301e-18 |
| 3 | 2.42364781653e-19 | 5.3209077839683e-17 | 9.363752376617612e-14 |

Young's inequality and the two signs of every horizontal shift give

\[
B_{\rm coeff}
=2\sum_{p=1}^3\left(224E_{p,0}+\frac{17}{p}E_{p,1}\right)
=4.297597213539492\times10^{-12}.
\tag{5}
\]

The 8640 true shifts reuse 448 cyclic representatives near Nyquist. The
linear-convolution bound counts those representatives twice. The
`k=-4096` coefficient is included with weight 4096.

## 3. Infinite-to-96 heat truncation

Let $e_{97}$ be a directed upper bound for $e^{-97^2/100}$. Since the
successive Gaussian terms have ratio below $e^{-195/100}<1/2$, the omitted
heat profile and phase primitive obey

\[
R_q=\frac{2e_{97}}{97^3},\qquad
R_\theta=\frac{2000e_{97}}{97^4}.
\tag{6}
\]

The second constant uses the elementary bound on the four integrated
frequencies in the B234 phase, $a_n<n^{-3}$, and $M_t>1/250$. The exact
infinite and 96-term profiles share the same normalization mass because its
only contributing frequencies are 1 and 2. Both real heat profiles are
bounded by $Q=3/16$.

With $d=1/100$, the three uniform profile errors are

\[
\epsilon_1=d^2R_\theta,
\qquad \epsilon_2=d^3R_q,
\]

\[
\epsilon_3=d^2\left[(1+2d^2Q^2)R_\theta+4d^2QR_q\right].
\tag{7}
\]

Every coefficient error on $J$ is at most the corresponding uniform error.
Using (3),

\[
B_{96}=2\sum_{p=1}^3
\left(224|J|+\frac{17}{p}\sum_{r\in J}|r|\right)\epsilon_p
<2.646691\times10^{-41}<3\times10^{-41}.
\tag{8}
\]

## 4. Wrapped cyclic alias

The B239 strip argument applies unchanged to the exact 96-term profile: every
positive majorant sum is only shortened, while the mass is unchanged. Thus

\[
|\widehat Q_p(r)|\le C_pq^{|r|},\qquad q=\frac{10}{11},
\]

with $C_1=C_3=350000$ and $C_2=1/4000000$. For $r\in J$, define the
signed representative

\[
k=\operatorname{wrap}_G(r),
\]

where $+4096$ maps to the sole $-4096$ entry. Exact sampling gives

\[
D_k=\sum_{a\in\mathbb Z}\widehat Q_p(k+8192a).
\]

Put

\[
A(r)=\frac{q^{8192+r}+q^{8192-r}}{1-q^{8192}}.
\tag{9}
\]

Then the value alias is bounded by $C_pA(r)$. The derivative identity must
retain the wrapped multiplier:

\[
r\widehat Q_p(r)-kD_k.
\tag{10}
\]

It is bounded by

\[
C_p\left[|r|A(r)+8192\,1_{r\notin G}
(q^{|r|}+A(r))\right].
\tag{11}
\]

Closed exact geometric sums of (9)--(11) over $J$ yield

\[
B_{\rm alias}<2.227805\times10^{-148}<3\times10^{-148}.
\tag{12}
\]

The extra 8192 term in (11) is mandatory. Omitting it would compare the
analytic derivative multiplier $r$ with the wrong cyclic multiplier.

## 5. Binary diffusion parameter and total

The spectral value $5/2$ is exactly representable in binary64. The B234
binary64 value of `beta`, however, is not exactly $10^{-8}$. On the support,

\[
B_\beta
=|\beta_{\rm bin}-10^{-8}|
\left(17^2+224^2-\frac52\right)
<1.055805\times10^{-20}<2\times10^{-20}.
\tag{13}
\]

Adding the exact coefficient bound (5) and the rational outward bounds in
(8), (12), and (13) gives (1). Mean-zero output projection can only decrease
the norm.

## Scope boundary

B242 closes the retained-profile bridge for every vector on one finite
support. Together with B239, it shows that analytic profile truncation and
sampling are not the source of B241's $1.2036\times10^{-4}$ residual: the
operator bridge is smaller by a factor greater than 28 million.

It does not yet certify B241's binary candidate action or normalized residual.
It constructs no vanishing sequence, adjoint kernel, source incompatibility,
stationary root, trajectory estimate, Navier--Stokes regularity theorem, or
Clay solution.

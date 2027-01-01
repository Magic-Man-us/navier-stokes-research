# B239 draft: the analytic vertical tail is not the B238 obstruction

## Status and theorem

**EXACT RATIONAL ANALYTIC-TAIL CERTIFICATE.** Let `L_beta` be the B233
adjoint built from the infinite B234 heat profile at

\[
t=\delta=\frac1{100},\qquad \rho=\frac1{10}.
\]

For every nonzero Fourier vector `u` supported in

\[
|n|\le 13,\qquad |m|\le128,
\]

including the finite B238 candidate regarded simply as a supported vector,
B239 proves

\[
\boxed{
\frac{\|1_{\{s\ge4096\ \text{or}\ s\le-4097\}}L_\beta u\|_2}
     {\|u\|_2}
<\frac{5773}{10^{156}}
<10^{-152}.
}
\tag{1}
\]

Every inequality used for (1) is rational. No binary floating-point value is
a premise. The bound preserves the asymmetric signed FFT grid
`[-4096,4095]` instead of silently replacing it by a symmetric interval.

This theorem controls only the analytic infinite-profile action outside the
8192 grid. B238 computed the resolved action from 96 heat terms sampled on
that grid. B239 does not yet enclose the difference between those resolved
sampled coefficients and the exact infinite-profile coefficients. Therefore
(1) cannot yet be added to the B238 binary64 residual to claim a full
analytic-operator residual enclosure.

## 1. Coefficient caps without transcendental interval arithmetic

B234 defines

\[
a_n=\frac{2n}{(n^2+4)(2n^2+3)},\qquad
Q_\rho=\sum_{n\ge1}a_ne^{-n^2/100+n/10}.
\tag{2}
\]

The exponent satisfies

\[
-\frac{n^2}{100}+\frac n{10}
=\frac14-\frac{(n-5)^2}{100}\le\frac14.
\tag{3}
\]

Also `a_n<=n^-3`, so an exact ten-term sum and the integral tail give

\[
\sum_{n\ge1}a_n
\le \sum_{n=1}^{10}a_n+\int_{10}^{\infty}x^{-3}\,dx
=\frac{62639900652151}{346058511799000}
<\frac3{16}.
\tag{4}
\]

The elementary inequality `e^x<1/(1-x)` for `0<x<1` yields
`e^(1/4)<4/3`. Equations (2)--(4) therefore imply

\[
Q_\rho<\frac43\frac3{16}=\frac14.
\tag{5}
\]

For the winding mass,

\[
M_t=\frac{e^{-4/100}}{22}-\frac{e^{-1/100}}{25}.
\]

Using `e^-x>1-x` and `e^-x<1/(1+x)` gives

\[
M_t>
\frac{24/25}{22}-\frac{100/101}{25}
=\frac{112}{27775}>\frac1{250}.
\tag{6}
\]

Since `(2k)!>=2^k`,

\[
\cosh x\le\sum_{k\ge0}(x^2/2)^k=\frac1{1-x^2/2}
\quad (x^2<2).
\]

Consequently

\[
F_\rho=\cosh(1/10)+2\cosh(1/5)
\le\frac{200}{199}+2\frac{50}{49}
=\frac{29700}{9751}<\frac{31}{10}.
\tag{7}
\]

The B234 strip phase constant obeys

\[
C_\rho=\frac{\rho F_\rho Q_\rho}{M_t}
<\frac1{10}\frac{31}{10}\frac14\,250
=\frac{155}{8}<20.
\tag{8}
\]

Finally, `e<3` follows directly from the factorial series, so
`cosh(C_rho)<e^20<3^20`. Substitution in the B234 coefficient estimates
gives the deliberately coarse rational caps

\[
|\widehat Q_1(j)|<350000e^{-|j|/10},
\tag{9}
\]

\[
|\widehat Q_2(j)|<\frac1{4000000}e^{-|j|/10},
\tag{10}
\]

and

\[
|\widehat Q_3(j)|<350000e^{-|j|/10}.
\tag{11}
\]

The large constants in (9) and (11) are harmless because the first omitted
profile frequency is nearly four thousand.

## 2. The asymmetric omitted shifts

The signed 8192 grid is

\[
G=\{-4096,-4095,\ldots,4095\}.
\]

If `|m|<=128` and an output satisfies `s>=4096`, then

\[
j=s-m\ge4096-128=3968.
\tag{12}
\]

If instead `s<=-4097` and `k=m-s=-j`, then

\[
k\ge-128+4097=3969.
\tag{13}
\]

Thus only profile shifts in

\[
E=\{j\ge3968\}\cup\{j\le-3969\}
\tag{14}
\]

can contribute outside `G`. The one-frequency difference between the two
tails is retained throughout.

From `e^(1/10)>1+1/10`, put

\[
q=e^{-1/10}<\bar q=\frac{10}{11}.
\tag{15}
\]

For `L>=1`, exact geometric summation gives

\[
H_0(L)=\sum_{j\ge L}\bar q^j
=\frac{\bar q^L}{1-\bar q},
\tag{16}
\]

\[
H_1(L)=\sum_{j\ge L}j\bar q^j
=\frac{\bar q^L[L-(L-1)\bar q]}{(1-\bar q)^2}.
\tag{17}
\]

Set

\[
S_0=H_0(3968)+H_0(3969),\qquad
S_1=H_1(3968)+H_1(3969).
\tag{18}
\]

## 3. Operator bound

For an exterior output, the exact B235 formula is

\[
(L_\beta u)_{r,s}
=-i\sum_{\ell=\pm1,\pm2,\pm3}
\sum_{n+\ell=r}\sum_m
\left(m-\frac{n(s-m)}{\ell}\right)
\widehat Q_{|\ell|}(s-m)u_{n,m}.
\tag{19}
\]

Diffusion is diagonal and has no output outside `G`. For each fixed nonzero
horizontal shift, (14), Young's convolution inequality, and (9)--(11) give

\[
\|1_{G^c}T_\ell u\|_2
\le C_{|\ell|}
\left(S_0\|m u\|_2+\frac{S_1}{|\ell|}\|n u\|_2\right).
\tag{20}
\]

The support restrictions imply

\[
\|m u\|_2\le128\|u\|_2,
\qquad
\|n u\|_2\le13\|u\|_2.
\tag{21}
\]

Summing the two signs of each horizontal shift yields

\[
\frac{\|1_{G^c}L_\beta u\|_2}{\|u\|_2}
\le
2\sum_{p=1}^3C_p
\left(128S_0+\frac{13}{p}S_1\right).
\tag{22}
\]

The right side of (22) is one exact rational number after substituting
`q_bar=10/11` and the three rational coefficient caps. Its canonical
numerator/denominator digest is

```text
da3d00d7574905a994bccc2b32af4cc214b1fbae0e3dacc4cf162724401ecd55
```

and exact integer comparison gives

\[
2\sum_{p=1}^3C_p
\left(128S_0+\frac{13}{p}S_1\right)
<\frac{5773}{10^{156}}.
\tag{23}
\]

This proves (1).

## 4. What changed and what remains open

B239 removes one ambiguity from B238: for the exact analytic profile, the
unseen vertical frequencies beyond the 8192 grid are far too small to explain
the observed residual near `1.56e-4`. The next rigorous gate is not a larger
vertical FFT. It is a directed enclosure of the resolved analytic
coefficients and their difference from the 96-term sampled coefficients used
to construct the candidate.

B239 does not certify the resolved B238 residual, produce a cofinal joint
cutoff sequence, prove an adjoint kernel, prove incompatibility with the
external source, construct a stationary solution, control a trajectory, prove
global Navier--Stokes regularity, or solve the Clay problem.

# B255: exact centered source and full-field residual audit

## Theorem scope

This note proves an affine equivalence for the frozen B233 streamwise
correction equation and identifies the residual left when the recentered
coefficient is instead used as the total streamwise field. It also gives an
ansatz-scoped consequence of B252 invertibility.

It does not enclose the selected response, solve the state-dependent spectral
condition, close the planar equations, construct a stationary root, control a
trajectory, prove Navier--Stokes regularity, solve the Clay problem, or assert
literature novelty.

## 1. Exact affine recentering

Work in the centered coordinate used by B225. Put

\[
 f(z)=-\cos z+\cos2z,
 \qquad
 f'(z)=\sin z-2\sin2z.
\tag{1}
\]

For the sealed real divergence-free B234 profile `q=(V,Q)`, define

\[
 A_q=V\partial_y+Q\partial_z,
 \qquad
 D=-\Delta-\frac52,
 \qquad
 P_\beta=A_q+\beta D.
\tag{2}
\]

B233's forward correction equation is

\[
 P_\beta H=-f'Q.
\tag{3}
\]

Because `f` is independent of `y`,

\[
 A_qf=Qf'.
\tag{4}
\]

Set

\[
 G=f+H.
\tag{5}
\]

Linearity and (3)--(4) give

\[
 \begin{aligned}
 P_\beta G
 &=P_\beta f+P_\beta H\\
 &=Qf'+\beta Df-f'Q\\
 &=\beta Df.
 \end{aligned}
\tag{6}
\]

Conversely, if (6) holds, then

\[
 P_\beta(G-f)=\beta Df-(Qf'+\beta Df)=-f'Q.
\tag{7}
\]

Translation by `f` is therefore a bijection between the solution sets of
(3) and (6). Since `f` is smooth and mean-zero, it is also a bijection on
`H2 intersect L2_0`.

## 2. Exact source

The only nonzero Fourier coefficients of `f` are

\[
 \widehat f_{0,\pm1}=-\frac12,
 \qquad
 \widehat f_{0,\pm2}=\frac12.
\tag{8}
\]

The multiplier of `D` at `(n,m)` is `n^2+m^2-5/2`. Hence the multipliers at
vertical frequencies one and two are `-3/2` and `+3/2`, respectively. Both
products in (8) have the same positive sign:

\[
 \widehat{Df}_{0,\pm1}=\widehat{Df}_{0,\pm2}=\frac34.
\tag{9}
\]

Equivalently,

\[
 Df=\frac32(\cos z+\cos2z).
\tag{10}
\]

At `beta=10^-8`, the centered source has exactly four nonzero coefficients,

\[
 \widehat{\beta Df}_{0,\pm1}
 =\widehat{\beta Df}_{0,\pm2}
 =\frac{3}{400000000}.
\tag{11}
\]

It is real, even in `z`, independent of `y`, and globally mean-zero. It has
horizontal frequency zero; this must not be confused with having zero
horizontal average.

With the normalized torus norm,

\[
 \|f\|_2^2=1,
 \qquad
 \|Df\|_2^2=\frac94,
 \qquad
 \|\beta Df\|_2=\frac{3\beta}{2}
 =\frac{3}{200000000}.
\tag{12}
\]

Under B233's spectral split, `(0,+-1)` is low and `(0,+-2)` is high. The two
parts have equal squared norm `9 beta^2/8`.

## 3. Correction residual versus full-field residual

B233 records the streamwise nonlinearity of the base shear, planar field, and
correction as

\[
 N_{\rm str}=-(f'Q+A_qH)e_1.
\tag{13}
\]

Substituting `H=G-f` and using (4) gives

\[
 N_{\rm str}=-A_qG\,e_1.
\tag{14}
\]

There are now two different residual ledgers.

If the diffused field is the B233 correction `H=G-f`, then

\[
 \begin{aligned}
 N_{\rm str}-\beta DH\,e_1
 &=[-A_qG-\beta D(G-f)]e_1\\
 &=[\beta Df-P_\beta G]e_1.
 \end{aligned}
\tag{15}
\]

This vanishes at every exact solution of (6).

If the diffused field is the total streamwise coefficient `G`, then

\[
 N_{\rm str}-\beta DG\,e_1=-P_\beta G\,e_1.
\tag{16}
\]

At every exact solution of (6), (16) is therefore

\[
 \boxed{
 N_{\rm str}-\beta DG\,e_1=-\beta Df\,e_1\ne0,
 \qquad
 \|\beta Df\|_2=1.5\,10^{-8}.
 }
\tag{17}
\]

Thus solving B233's forced correction equation does not, by itself, solve the
full-field streamwise equation.

## 4. Fixed-profile x-independent no-go and its boundary

Fix the complete B234 planar profile `q`, `beta=10^-8`, and `lambda=5/2`.
For an arbitrary mean-zero `G in H2(T2)`, consider the `x`-independent 2D3C
state

\[
 v=G(y,z)e_1+q(y,z)
\tag{18}
\]

Its streamwise stationarity condition is

\[
 P_\beta G=0.
\tag{19}
\]

B252 proves that the current-profile adjoint is invertible. Consequently its
adjoint `P_beta` is invertible, and (19) forces

\[
 G=0.
\tag{20}
\]

There is no nonzero total streamwise field in this complete fixed-profile
class that satisfies the streamwise stationary equation. In particular, the
B233 response (6), whose source is nonzero by (11), cannot be such a
stationary field.

Adding more `x`-independent streamwise modes does not evade this theorem:
arbitrary `G` already contains all of them. This conclusion does not exclude
a construction that changes the planar profile/operator, uses `x`-dependent
fields whose quadratic interactions force the zero-`x` streamwise projection,
or uses B214's state-dependent spectral value

\[
 \lambda(v)=\frac{(v,Lv)}{(v,v)}.
\tag{21}
\]

Relative to the frozen `lambda=5/2` operator, the complete full-vector ledger
must expose the additional term

\[
\beta(\lambda(v)-5/2)v.
\tag{22}
\]

Its streamwise component is

\[
 \beta(\lambda(v)-5/2)G\,e_1.
\tag{23}
\]

Neither this term nor any changed-profile or `x`-dependent forcing is included
in B255.

## 5. Consequence for the response program

For a dyadic centered response candidate `G_N`, define

\[
 r_N=\beta Df-P_\beta G_N.
\tag{24}
\]

B254 would give

\[
 \|G-G_N\|_{H^2}
 =\|H-(G_N-f)\|_{H^2}
 \le C_2\|r_N\|_2.
\tag{25}
\]

This remains a correct source-specific inverse enclosure. But (17) shows that
it is not yet the response that a complete stationary residual needs. The
next proof gate must first identify every term in the full stationary
streamwise ledger. Only after that audit is it meaningful to spend the
directed-arithmetic budget needed to reach the B254 threshold.

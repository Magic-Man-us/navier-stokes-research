# B248 draft: cyclic-to-true-action Gram boundary

## Status

B248 isolates the exact correction required when a finite trial map is acted
on by a cyclic vertical convolution instead of the intended convolution on
the integer Fourier lattice. The theorem separates a generally indefinite
retained-grid correction from a positive-semidefinite exterior-output Gram.
It also gives the direction needed for a finite-window upper enclosure of the
trial metric to produce a lower certificate for the B247 Schur matrix.

The theorem is exact. The accompanying rank-153 binary64 comparison uses the
stored finite DFT coefficient arrays and is nondirected reconnaissance. Those
arrays define a finite sampled profile, not the intended infinite analytic
B234 profile. No current-profile invertibility or kernel claim is made.

## 1. Exact analytic and cyclic actions

Use the B246 normalized high space, with inner product conjugate-linear in the
first argument, and fix \(\beta>0\),

\[
 T=D_Q^{-1/2}QA_qQD_Q^{-1/2},\qquad T^*=-T,
\]

and put

\[
 d_{n,m}=n^2+m^2-\lambda>0.
\]

Let the signed vertical grid have length \(L=8192\),

\[
 S=\{-4096,-4095,\ldots,4095\},
\]

and let \(\operatorname{wrap}_L(r)\) be its signed representative, with
\(+4096\) represented by \(-4096\). Let
\(V:\mathbb C^r\to H_Q\) be an injective trial map whose input vertical
support is contained in `S`.

For a B234 horizontal shift \(\ell\in\{\pm1,\pm2,\pm3\}\), the exact
analytic normalized action is

\[
 (T_\infty v)_{n+\ell,s}
 =+i\sum_{m\in S}
 \frac{m-\frac n\ell(s-m)}
 {\sqrt{d_{n+\ell,s}d_{n,m}}}
 \widehat Q_{|\ell|}(s-m)v_{n,m}.
 \tag{1}
\]

The high projection removes the B233 low modes and the origin from the input
and output census. Formula (1) otherwise acts on every output
\(s\in\mathbb Z\).

For ideal exact sampling, define

\[
 D_{p,k}=\sum_{a\in\mathbb Z}\widehat Q_p(k+aL),\qquad k\in S.
 \tag{2}
\]

The sampled derivative convention uses the wrapped frequency. Its cyclic
action on retained outputs is

\[
 (T_{\rm cyc}v)_{n+\ell,s}
 =+i\sum_{m\in S}
 \frac{m-\frac n\ell k}
 {\sqrt{d_{n+\ell,s}d_{n,m}}}
 D_{|\ell|,k}v_{n,m},
 \quad k=\operatorname{wrap}_L(s-m).
 \tag{3}
\]

If an implementation instead keeps the unwrapped multiplier `s-m`, it is a
different finite operator and must replace `k` by `s-m` everywhere in (3).

For retained `s,m`, write \(r=s-m\) and
\(k=\operatorname{wrap}_L(r)\). The exact entry difference between (1) and
(3) is

\[
 +\frac{i}{\sqrt{d_{n+\ell,s}d_{n,m}}}
 \left\{
 m\bigl[\widehat Q_p(r)-D_{p,k}\bigr]
 -\frac n\ell\bigl[r\widehat Q_p(r)-kD_{p,k}\bigr]
 \right\}.
 \tag{4}
\]

The first bracket is value alias. The second is derivative alias and contains
the mandatory multiple of `8192` when `r` is not its signed representative.
For sealed binary coefficients, add the separate exact-dyadic difference
between the ideal coefficient `D_(p,k)` and its stored binary value.

The sign here is the B246 normalized convention:
`T=D_Q^(-1/2) A_q D_Q^(-1/2)`, so the Fourier entry of `T` has the global
factor `+i`.
B233's adjoint is `L_beta=beta D-A_q`; its transport matrix therefore has
the global factor `-i`. Multiplying every stored `-A_q` action column by
`-1` recovers the `T` convention and leaves every action Gram in this theorem
unchanged.

## 2. Gram decomposition and signs

Let \(P_S\) be the orthogonal retained-output projection and
\(E_S=I-P_S\). Define

\[
 Y_c=T_{\rm cyc}V,\qquad
 \mathcal D=P_ST_\infty V-Y_c,\qquad
 W=E_ST_\infty V.
 \tag{5}
\]

The exact action is

\[
 T_\infty V=Y_c+\mathcal D+W,
 \qquad Y_c+\mathcal D\perp W.
 \tag{6}
\]

Consequently,

\[
 \boxed{
 (T_\infty V)^*(T_\infty V)
 =Y_c^*Y_c+Y_c^*\mathcal D+\mathcal D^*Y_c
  +\mathcal D^*\mathcal D+W^*W.
 }
 \tag{7}
\]

The exterior term satisfies

\[
 W^*W\succeq0.
 \tag{8}
\]

The retained correction

\[
 Y_c^*\mathcal D+\mathcal D^*Y_c+\mathcal D^*\mathcal D
 \tag{9}
\]

has no fixed sign. Hence the cyclic Gram and exact analytic Gram are not
ordered in general.

If the true retained action

\[
 Y_S=P_ST_\infty V=Y_c+\mathcal D
\]

has first been computed, then

\[
 \boxed{
 (T_\infty V)^*(T_\infty V)=Y_S^*Y_S+W^*W
 \succeq Y_S^*Y_S.
 }
 \tag{10}
\]

Thus the exterior output increases the B247 trial metric and decreases the
associated lower Schur matrix. It must not be added to the cyclic Gram without
also replacing or enclosing the retained defect (9).

## 3. Exact rational sign sentinel

Consider length-two convolution with input \(x=(x_0,x_1)^T\) and kernel
coefficients \(q_0=q_1=1\). True linear convolution has action matrix

\[
 A_{\mathbb Z}=
 \begin{pmatrix}
 1&0\\
 1&1\\
 0&1
 \end{pmatrix},
\]

whereas cyclic convolution has

\[
 A_c=
 \begin{pmatrix}
 1&1\\
 1&1
 \end{pmatrix}.
\]

Their Grams are

\[
 A_{\mathbb Z}^TA_{\mathbb Z}
 =\begin{pmatrix}2&1\\1&2\end{pmatrix},
 \qquad
 A_c^TA_c
 =\begin{pmatrix}2&2\\2&2\end{pmatrix}.
\]

Therefore

\[
 \boxed{
 A_{\mathbb Z}^TA_{\mathbb Z}-A_c^TA_c
 =\begin{pmatrix}0&-1\\-1&0\end{pmatrix}.
 }
 \tag{11}
\]

The two eigenvalues are `-1` and `+1`. Equivalently, the quadratic form is
`-2` on `(1,1)` and `+2` on `(1,-1)`. This exact rational example prevents a
cyclic-to-linear Gram correction from being assigned either Loewner sign.

## 4. Near-Nyquist boundary obstruction

A small high-frequency profile tail does not control the correction for a
trial occupying all of `S`. The resolved shift

\[
 m=4095,\qquad r=1
\]

has true output `s=4096`, outside `S`, while cyclic convolution folds it to
`-4096`. Its size is controlled by the resolved coefficient
\(\widehat Q_p(1)\), not by a coefficient with frequency near `4096`.
Similarly, `m=-4096,r=-1` exits at the lower boundary.

For each resolved shift `r`, the decisive boundary quantity is

\[
 B_rV=1_{\{m\in S:m+r\notin S\}}V.
 \tag{12}
\]

B239's tiny outside-grid estimate assumed input support far from the grid
boundary. B242's retained bridge assumes `|m|<=224`. Neither estimate applies
to `T V` when `V` has near-Nyquist support.

## 5. Expanded-output interval certificate

Choose `R>=0` and the expanded true output window

\[
 S_R=\{-4096-R,\ldots,4095+R\}.
\]

Put

\[
 Y_R=P_{S_R}T_\infty V,
 \qquad W_R=(I-P_{S_R})T_\infty V.
 \tag{13}
\]

Then

\[
 (T_\infty V)^*(T_\infty V)=Y_R^*Y_R+W_R^*W_R.
 \tag{14}
\]

Every output in `S_R^c` requires a profile shift with `|r|>=R+1`.
Using B239's coefficient majorants

\[
 |\widehat Q_p(r)|\le C_p\bar q^{|r|},
 \qquad \bar q=\frac{10}{11},
\]

define

\[
 H_0(R)=\frac{2\bar q^{R+1}}{1-\bar q},
\]

\[
 H_1(R)=
 \frac{2\bar q^{R+1}[(R+1)-R\bar q]}{(1-\bar q)^2}.
\]

Since `D_Q>=3/2`, Young's inequality gives

\[
 \|W_R\|
 \le \sqrt{\frac23}\,2\sum_{p=1}^3C_p
 \left[
 H_0(R)\|M_zD_Q^{-1/2}V\|
 +\frac{H_1(R)}p\|M_yD_Q^{-1/2}V\|
 \right]
 =:\varepsilon_R.
 \tag{15}
\]

Thus

\[
 0\preceq W_R^*W_R\preceq\varepsilon_R^2I_r.
 \tag{16}
\]

Define the exact finite-trial metric for the intended integer-lattice action,

\[
 M_\infty
 :=\beta^2V^*V+(T_\infty V)^*(T_\infty V).
 \tag{17}
\]

For exact finite `Y_R`, set

\[
 M_- =\beta^2V^*V+Y_R^*Y_R,
 \qquad
 M_+=M_-+\varepsilon_R^2I_r.
 \tag{18}
\]

Equations (14)--(16) imply

\[
 M_-\preceq M_\infty\preceq M_+.
 \tag{19}
\]

With the exact source Gram \(C_V=V^*f\), define the exact finite-trial
lower matrix

\[
 L_{V,\infty}
 :=\beta[D_P+C_V^*M_\infty^{-1}C_V].
\]

Inversion reverses (19), so

\[
 \boxed{
 \beta[D_P+C_V^*M_+^{-1}C_V]
 \preceq L_{V,\infty}
 \preceq
 \beta[D_P+C_V^*M_-^{-1}C_V].
 }
 \tag{20}
\]

By the B247 variational theorem,

\[
 \beta[D_P+C_V^*M_+^{-1}C_V]
 \preceq L_{V,\infty}
 \preceq \operatorname{Herm}(\mathcal F).
 \tag{21}
\]

The left side of (20), not the expression using `M_minus`, is the finite
lower-certificate target.  The right side of (20) upper-bounds only the
finite-trial matrix \(L_{V,\infty}\); it does not upper-bound
\(\operatorname{Herm}(\mathcal F)\). Directed uncertainty in `Y_R`, `V`, and
`C_V` must be propagated before inversion. A strict directed positive lower
bound for the complete eight-by-eight left matrix would prove the B247
current-profile gate.

Computing the full first-action Gram already includes exterior reentry through
the adjoint in `W_R*W_R`. A separate second transport action must not be added
to (14); that would double-count the exterior Gram.

## 6. Sampled compact-trial reconnaissance

A second nondirected binary64 replay hard-truncated the rank-153 trial map to
`|m|<=512`, leaving 271,616 active rows, before computing the noncyclic
`Z`-output action with the stored finite DFT coefficients. The sampled normal
metric remained well conditioned, with endpoint eigenvalues

\[
 0.984603717235040143,
 \qquad
 1.01582251943540913.
\]

The complete sampled lower-matrix minimum was

\[
 1.35639077534495768\times10^{-10},
\]

compared with the full cyclic baseline
`1.35639077508740517e-10`. The difference was
`2.57552506488159234e-20`. The metric change from the full cyclic calculation
had spectral norm `1.81084087191450872e-10`, while the source-cross change had
spectral norm `3.06808685982528185e-19`.

This is the headline sampled checkpoint because the compact trial has no
near-Nyquist input mass. The preceding full-grid unaliasing calculation remains
useful as a diagnostic of the tiny observed boundary mass, but neither run is
directed or independently replayable from persisted basis/action bytes. Both
use the stored finite DFT coefficients rather than the intended infinite
analytic B234 profile.

## Scope boundary

B248 proves the decomposition (7), the signs (8)--(10), the exact rational
indefiniteness sentinel (11), and the finite/infinite lower-certificate
direction (20)--(21). It does not direct the rank-153 binary64 calculation, replace
finite DFT coefficients by the intended infinite analytic B234 coefficients,
persist the scratch basis, prove a positive exact current-profile lower
matrix, decide the adjoint kernel, construct a nonlinear stationary root,
control a trajectory, prove Navier--Stokes regularity, or solve the Clay
problem.

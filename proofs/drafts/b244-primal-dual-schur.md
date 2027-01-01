# B244 draft: primal-dual Schur enclosure and sealed-support no-go

## Status

B244 proves a new abstract residual-product theorem for the B233 high-block
reduction and a diffusion-weighted refinement. A binary64 preflight on the
sealed B241 `(Ny,Nz)=(17,224)` response produces sampled-model proxies far
above its sampled finite margin. The theorem is exact; the preflight is
reconnaissance, not directed proof evidence for the analytic profile or its
sufficient gates.

## 1. Block convention

Use the normalized complex inner product

\[
\langle u,v\rangle=\sum_k\overline{u_k}v_k,
\tag{1}
\]

conjugate-linear in the first slot. Let $P$ be B233's exact eight-mode low
projection, $Q=I-P$, and write

\[
L_\beta=
\begin{pmatrix}
M&K^*\\
-K&\mathcal B
\end{pmatrix},
\qquad
\mathcal B=\beta D_Q-QA_qQ,
\qquad
D_Q=-\Delta-\frac52\ge\frac32 I.
\tag{2}
\]

The transport compression is skew-adjoint. Hence

\[
\operatorname{Re}\langle v,\mathcal Bv\rangle
=\beta\|D_Q^{1/2}v\|_2^2
\tag{3}
\]

and $\|\mathcal B^{-1}\|\le2/(3\beta)$. The exact Schur operator is

\[
\mathcal F=M+K^*\mathcal B^{-1}K.
\tag{4}
\]

## 2. Primal-dual residual identity

Choose arbitrary finite-rank response approximations

\[
\widehat Y:P\mathscr H\to D(\mathcal B),
\qquad
\widehat W:P\mathscr H\to D(\mathcal B^*)
\]

and define the full high-space residual operators

\[
R=K-\mathcal B\widehat Y,
\qquad
R^\dagger=K-\mathcal B^*\widehat W.
\tag{5}
\]

Set

\[
\widehat{\mathcal F}_{pd}
=M+K^*\widehat Y+\widehat W^*R.
\tag{6}
\]

Direct block algebra gives

\[
\begin{aligned}
\mathcal F-\widehat{\mathcal F}_{pd}
&=K^*\mathcal B^{-1}K-K^*\widehat Y-\widehat W^*R\\
&=(K^*-\widehat W^*\mathcal B)\mathcal B^{-1}R\\
&=(R^\dagger)^*\mathcal B^{-1}R.
\end{aligned}
\tag{7}
\]

Therefore

\[
\boxed{
\|\mathcal F-\widehat{\mathcal F}_{pd}\|
\le\frac{2}{3\beta}\|R^\dagger\|\|R\|.
}
\tag{8}
\]

The dual solve must use $\mathcal B^*$, whose transport sign is opposite to
$\mathcal B$. Reusing a primal solve as though the operator were self-adjoint
does not prove (7).

For low basis vectors $e_i,e_j$, with residual columns
$r_j=Re_j$ and $\rho_i=R^\dagger e_i$,

\[
\mathcal F_{ij}-(\widehat{\mathcal F}_{pd})_{ij}
=\langle\rho_i,\mathcal B^{-1}r_j\rangle.
\tag{9}
\]

The `vdot` argument order in (9) is mandatory.

## 3. Diffusion-weighted refinement

Put $u=\mathcal B^{-1}r$. Equation (3) and spectral calculus give

\[
\beta\|D_Q^{1/2}u\|_2^2
=\operatorname{Re}\langle u,r\rangle
\le\|D_Q^{1/2}u\|_2\|D_Q^{-1/2}r\|_2.
\tag{10}
\]

Thus

\[
\|D_Q^{1/2}\mathcal B^{-1}r\|_2
\le\frac1\beta\|D_Q^{-1/2}r\|_2.
\tag{11}
\]

Pairing once more with $D_Q^{-1/2}\rho$ yields the exact refinement

\[
\boxed{
\|\mathcal F-\widehat{\mathcal F}_{pd}\|
\le\frac1\beta
\|D_Q^{-1/2}R^\dagger\|
\|D_Q^{-1/2}R\|.
}
\tag{12}
\]

No commutation of $D_Q$ and $\mathcal B$ is used. In Fourier variables,

\[
\|D_Q^{-1/2}h\|_2^2
=\sum_{(n,m)\in Q}\frac{|h_{n,m}|^2}{n^2+m^2-5/2}.
\tag{13}
\]

The weighted synthesis norms in (12) are the square roots of the largest
eigenvalues of the corresponding eight-by-eight weighted Gram matrices. They
are not maximum column norms.

## 4. Sealed-support preflight

The B244 preflight uses B241's sealed 8192 grid and rectangle, B234's sealed
binary64 profile arrays, and the full eight-mode basis. It constructs the
15,714-dimensional matrix. With B233's sign convention it first solves for
B235's coordinate $Z_N$, then converts it to the theorem response:

\[
B_NZ_N=Q_NL_\beta P=-K_N,
\qquad \widehat Y_N=-Z_N.
\tag{14a}
\]

The independent dual response solves

\[
B_N^*\widehat W_N=(PL_\beta Q_N)^*=K_N.
\tag{14b}
\]

and evaluates the full padded residuals on horizontal outputs through
$|n|=20$ and every signed vertical grid frequency. Interior solve residuals
alone are about $1.5\times10^{-15}$ and are meaningless for the infinite
gate; exterior outputs dominate.

The corrected finite Schur margin is

\[
\sigma_{\min}(\widehat{\mathcal F}_{pd,N})
=1.890250530004722\times10^{-8}.
\tag{15}
\]

Let $\Pi_{\rm samp}$ retain the high rows in the solved rectangle and the
padded exterior rows evaluated by the preflight. The sampled residual
synthesis norms are

\[
\|\Pi_{\rm samp}R\|=5.367466754977675\times10^{-3},
\qquad
\|\Pi_{\rm samp}R^\dagger\|=5.391141934265471\times10^{-3},
\]

and their sampled-model product proxy is

\[
1929.118340235730,
\tag{16}
\]

over $10^{11}$ times (15). The sampled weighted norms are

\[
\|D_Q^{-1/2}\Pi_{\rm samp}R\|
=8.615282816620179\times10^{-5},
\]

\[
\|D_Q^{-1/2}\Pi_{\rm samp}R^\dagger\|
=8.604177263521195\times10^{-5}.
\]

Their product reduces the sampled-model proxy to

\[
0.7412742052956819,
\tag{17}
\]

but this is still 39,215,659 times the sampled finite margin. The horizontal
weighted components are about four times the vertical ones, identifying the
next direction without claiming convergence.

## Scope boundary

Equations (7)--(12) are exact operator theorems. Values (15)--(17) are
binary64 sampled-model proxies. Because neither the sampled profile/action nor
the SVDs are directed, those proxies are not upper or lower bounds for the
analytic residual products, theorem remainder, or singular margin. They only
reject the current numerical preflight as being many orders from its sampled
margin. B244 does not decide the adjoint kernel, source compatibility, a
stationary root, a trajectory, Navier--Stokes regularity, or the Clay problem.

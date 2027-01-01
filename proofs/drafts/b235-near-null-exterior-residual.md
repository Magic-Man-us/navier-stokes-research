# B235 draft: the near-null rectangle has an exact exterior residual

## Status and scope

**EXACT RESIDUAL IDENTITY AND FALSIFIABLE KERNEL/INVERTIBILITY DICHOTOMY.**
B235 identifies the quantity omitted by B234. A finite Feshbach singular vector
extends to a full finite-rectangle candidate whose interior high residual
cancels exactly. Its remaining residual is the orthogonal sum of the low
Feshbach residual and an exterior transport residual. Because the profile has
horizontal bandwidth three, every omitted horizontal output lies in three
explicit shells; only the vertical direction has an infinite tail.

The identity below is exact. The first B235 experiment evaluates only the
FFT-resolved part in binary64. It is not an outward enclosure of the infinite
vertical tail and does not prove invertibility or a kernel. Even a future
adjoint-kernel theorem would leave the external source pairing, stationary
closure, trajectory control, Navier--Stokes regularity, and the Clay problem
open.

## 1. Finite response and sign

Use B233's mean-zero space and eight-mode projection `P`. Let `R_N` project
onto the remaining modes in

\[
 \Lambda_N=\{(n,m):|n|\le N_y,\ |m|\le N_z\}\setminus\{(0,0)\},
\tag{1}
\]

and put `T_N=Q-R_N`. Write

\[
 B_N=R_NL_\beta R_N,
 \qquad
 Z_N=B_N^{-1}R_NL_\beta P.
\tag{2}
\]

The finite Schur complement is

\[
 F_N=PL_\beta P-PL_\beta R_NZ_N.
\tag{3}
\]

For a unit low vector `x`, the correct graph candidate is

\[
 \boxed{u_N=x-Z_Nx.}
\tag{4}
\]

The minus sign follows directly from the high equation
`R_N L_beta(x+y)=0`. In B233's notation `L_QP=-K` and `Y_N=-Z_N`, so
(4) is equivalently `u_N=x+Y_Nx`.

## 2. Exact Pythagorean residual identity

Equations (2)--(4) give

\[
 PL_\beta u_N=F_Nx,
 \qquad
 R_NL_\beta u_N=0,
\tag{5}
\]

and

\[
 T_NL_\beta u_N
 =T_N(L_{QP}-L_{QQ}Z_N)x.
\tag{6}
\]

The three outputs belong to mutually orthogonal Fourier subspaces. Therefore

\[
 \boxed{
 \|L_\beta u_N\|_2^2
 =\|F_Nx\|_2^2
 +\|T_N(L_{QP}-L_{QQ}Z_N)x\|_2^2.
 }
\tag{7}
\]

If `Z_N` is obtained by a numerical solve, (7) has the additional orthogonal
term

\[
 \|(R_NL_{QP}-B_NZ_N)x\|_2^2.
\tag{8}
\]

For a smallest right singular vector, the first term in (7) is
`sigma_min(F_N)^2`. The normalized candidate residual divides (7)--(8) by

\[
 \|u_N\|_2^2=1+\|Z_Nx\|_2^2.
\tag{9}
\]

Boundary energy is not present in (7). It can diagnose truncation, but only the
actual exterior action in (6) enters the operator equation.

## 3. Exterior Fourier formula

For an exterior output `(r,s)`, B233's matrix formula gives

\[
 (T_NL_\beta u_N)_{r,s}
 =-i\!\!\sum_{\substack{p=\pm1,\pm2,\pm3\\
                         (n,m)\in\Lambda_N\\ n+p=r}}
 \left(m-\frac{n(s-m)}p\right)
 \widehat Q_p(s-m)(u_N)_{n,m}.
\tag{10}
\]

Diffusion is diagonal and contributes nothing outside `Lambda_N`. Since the
only horizontal shifts are `p=+-1,+-2,+-3`, the horizontal exterior is exactly

\[
 N_y<|r|\le N_y+3.
\tag{11}
\]

For any `M>N_z`, the exterior has the exact disjoint split

\[
 \begin{aligned}
 \mathcal H_{N,M}&=\{N_y<|r|\le N_y+3,\ |s|\le M\},\\
 \mathcal V_{N,M}&=\{|r|\le N_y,\ N_z<|s|\le M\},\\
 \mathcal T_M&=\{|r|\le N_y+3,\ |s|>M\}.
 \end{aligned}
\tag{12}
\]

The first two are finite direct sums. The third requires a directed analytic
tail estimate for a theorem.

## 4. Analytic vertical-tail interface

B234 proves coefficient bounds

\[
 |\widehat Q_p(j)|\le C_p(\rho)e^{-\rho|j|},
 \qquad p=1,2,3.
\tag{13}
\]

Let `J=M-N_z` and define

\[
 S_0(J,\rho)=2\sum_{j>J}e^{-\rho j},
 \qquad
 S_1(J,\rho)=2\sum_{j>J}j e^{-\rho j}.
\tag{14}
\]

A direct Young estimate applied to (10) gives the sufficient interface

\[
 \|1_{\mathcal T_M}L_\beta u_N\|_2
 \le
 2\sum_{p=1}^3 C_p(\rho)
 \left[N_zS_0(J,\rho)+\frac{N_y}{p}S_1(J,\rho)\right]
 \|u_N\|_2.
\tag{15}
\]

The first scout may minimize the right side in binary64 to select `rho` and
`M`. A proof must outwardly enclose `C_p`, both sums, and every finite residual
coefficient.

## 5. Reflection split

Define the unitary involution

\[
 J_ye_{n,m}=e_{-n,m},
 \qquad
 \Pi_\pm=\frac{I\pm J_y}{2}.
\tag{16}
\]

The B225/B234 symmetry gives `[L_beta,J_y]=0`. Symmetric rectangles preserve
that identity. On the low space, `Pi_+` has dimension five and `Pi_-` has
dimension three. Consequently

\[
 F_N=F_N^+\oplus F_N^-,
 \qquad
 \sigma_{\min}(F_N)=
 \min\{\sigma_{\min}(F_N^+),\sigma_{\min}(F_N^-)\}.
\tag{17}
\]

The separate block singular values and the parity weights of (4), (6) are the
correct diagnostics. Alternation in co-varied rectangle sizes is not evidence
for either block until fixed-`Ny` and fixed-`Nz` sweeps agree.

## 6. Two theorem gates

### Invertibility

For all eight response columns, put `Y_N=-Z_N` and

\[
 E_N=K-L_{QQ}Y_N.
\tag{18}
\]

B233 proves full invertibility if a directed computation closes

\[
 \boxed{
 \sigma_{\min}(F_N)>
 \frac{\|K\|\,\|E_N\|}{\beta(3/2)}.
 }
\tag{19}
\]

One candidate residual cannot replace the operator norm in (19).

### Kernel

For the single fixed heat-profile operator, suppose a rigorously constructed
sequence satisfies

\[
 \|u_N\|_2=1,
 \qquad
 \|L_\beta u_N\|_2\longrightarrow0.
\tag{20}
\]

The graph norms are then bounded. Compact resolvent gives a strongly
convergent subsequence in `L2`; closedness of `L_beta` gives a nonzero limit in
`ker L_beta`. Equivalently, injectivity plus Fredholm index zero would give a
bounded inverse, contradicting (20).

A finite collection of small binary64 residuals does not prove (20). A kernel
obtained from (20) also obstructs the forward source only if its separately
enclosed pairing with the actual external source is nonzero.

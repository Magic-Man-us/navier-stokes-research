# B254 Frozen Streamwise H2 Inverse Plan

## Objective

Upgrade the B253a frozen-streamwise inverse from an `L2 -> L2` estimate to the
explicit graph-norm estimate

\[
 \|P_\beta^{-1}s\|_{H^2}
 \le C_2\|s\|_2,
 \qquad
 \|u\|_{H^2}:=\|(I-\Delta)u\|_2,
\]

with the predeclared exact gate `C2 < 10^25`. This remains a theorem about one
frozen scalar elliptic operator. It is not a stationary Navier--Stokes root or
a trajectory estimate.

## Frozen gates

- weighted coupling `c_+ < 1/4000`;
- vector-field Fourier bound `q_+ < 1/25`;
- coefficient-level analytic bridge `< 1e-10`;
- final `L2 -> H2` inverse majorant `C2 < 10^25`.

The gates are fixed before production hashes and report bytes are known.

## Exact weighted coupling

Use the same eight B233 low modes and the same B242 binary coefficient arrays
as B253a. For a retained output `(N,s)` and low input `(n,m)`, put

\[
 p=N-n,
 \qquad
 j=\operatorname{wrap}_{[-4096,4095]}(s-m),
\]

and retain the interaction only for `p in {-3,-2,-1,1,2,3}`. Remove the mean
row and all eight low rows. Every remaining output satisfies

\[
 D_Q(N,s)=N^2+s^2-\frac52\ge\frac32.
\]

If `z_i` denotes the Gaussian-integer action numerator at the common binary
coefficient scale `2^-141`, including the factor six that clears `p`, then
the exact weighted Gram entry is

\[
 (G_D)_{ij}
 =\sum_{(N,s)\in Q}
 \frac{\overline{z_i(N,s)}z_j(N,s)}
 {18\,2^{282}(2N^2+2s^2-5)}.
\]

Accumulate the integer outer products by doubled spectral gap, convert each
of the 36 upper-triangle entries to a reduced rational, and hash a canonical
serialization. Exact Gershgorin followed by a minimal dyadic square-root
bracket bounds the binary norm. The analytic bridge is

\[
 c_+
 =c_{\rm bin}
 +\rho_+(\varepsilon_{242}+\varepsilon_{239}),
 \qquad \rho_+\ge\sqrt{2/3}.
\]

## Exact coefficient bound

Use the B252 action cutoff `R=768`. For the exact binary DFT coefficients
`b_{p,j}`, define the square-root-free head

\[
 B_R=\sum_{p=1}^3\sum_{|j|\le R}
 \left(1+\frac{|j|}{p}\right)
 (|\Re b_{p,j}|+|\Im b_{p,j}|).
\]

B252 already seals, for this same cutoff, the directed sample, heat
truncation, cyclic alias, and true analytic-tail zero and first-over-shift
moments. Let `E_R` be their eight-term sum. B233's reflection convention and
`V_p=iQ_p'/p` give

\[
 \|Q\|_\infty+\|V\|_\infty
 \le q_+:=2(B_R+E_R).
\]

The factor two accounts for the negative horizontal shifts. The analytic
tail begins at `|j|=769`; no retained Nyquist convention enters this head
argument. The B242 operator-norm bridge is not substituted for these
coefficient moments.

## Forward H2 estimate

Write the B233 adjoint blocks as

\[
 L_\beta=
 \begin{pmatrix}M&K^*\\-K&B\end{pmatrix}.
\]

The forward operator is therefore

\[
 P_\beta=L_\beta^*
 =\begin{pmatrix}M^*&-K^*\\K&B^*\end{pmatrix}.
\]

For `s=s_P+s_Q` and `u=x+y`, solve

\[
 y=(B^*)^{-1}(s_Q-Kx),
 \qquad
 F^*x=s_P+K^*(B^*)^{-1}s_Q.
\]

Put

\[
 a=\mu^{-1},\quad b=\frac{2}{3\beta},\quad
 k_+\ge\|K\|,\quad
 d_+=\rho_+c_+/\beta,
\]

and use rational upper brackets `rho_+^2 >= 2/3` and
`sigma_+^2 >= 8/3`. The transport term remains skew for both signs, so the
weighted energy estimate applies to `B` and `B*` without commuting either
operator with `D_Q`. It gives

\[
 \|x\|_2\le a(\|s_P\|_2+d_+\|s_Q\|_2).
\]

On the high space,

\[
 -\Delta\le\frac83D_Q,
 \qquad
 I-\Delta=D_Q+\frac72.
\]

Thus

\[
 C_Q=\beta^{-1}+\frac43q_+\beta^{-2}+\frac72b,
\]

\[
 C_K=\beta^{-1}k_+
 +\sigma_+q_+c_+\beta^{-2}
 +\frac72\rho_+c_+\beta^{-1},
\]

and

\[
 \|y\|_{H^2}\le C_Q\|s_Q\|_2+C_K\|x\|_2.
\]

The largest low-space multiplier of `I-Delta` is three. Therefore

\[
 A_P=(3+C_K)a,
 \qquad
 A_Q=C_Q+(3+C_K)ad_+,
\]

and the safe scalar row-sum certificate is

\[
 C_2=A_P+A_Q.
\]

## Required regression boundaries

The focused suite must reject mutations of cyclic wrap, output-mode spectral
weight, gap sign, factor six, the `D_Q^-1` factor two, conjugation order,
mean/low projection, horizontal reflection factor, derivative `1/p`, any of
the four analytic bridge components, the forward block signs, the constants
`3`, `4/3`, and `7/2`, either rational square-root bracket, every acceptance
cap, and every truth-boundary field.

## Scope after success

Success proves a universal `L2 -> H2` bound for the inverse of the one frozen
streamwise operator. It still does not select a forcing, enclose a particular
response, solve the other stationary equations, construct a stationary root,
control a Navier--Stokes trajectory, prove global regularity, or solve the
Clay problem.

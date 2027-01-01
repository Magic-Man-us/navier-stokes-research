# B254 Frozen Streamwise H2 Inverse Certificate

## Statement

For the exact smooth, real, divergence-free B233/B234 canonical profile and
`beta=10^-8`, let

\[
 P_\beta=A_q+\beta(-\Delta-5/2)
\]

on mean-zero periodic scalar fields, with domain `H2 cap L2_0`. The profile
has only horizontal shifts `p in {+-1,+-2,+-3}` and obeys the frozen real
convention `Q_-p=Q_p`. Define

\[
 \|u\|_{H^2}:=\|(I-\Delta)u\|_2.
\]

The B254 certificate proves an explicit rational constant `C2 < 10^25` such
that

\[
 \boxed{\|P_\beta^{-1}s\|_{H^2}\le C_2\|s\|_2}
\]

for every mean-zero `s in L2`. The result uses the B252 lower bound for the
adjoint Feshbach operator and the B253a `L2` inverse data.

## 1. Exact weighted low-to-high coupling

Let `P` project onto the eight B233 low Fourier modes and `Q=I-P`. B253a
defines `K=QA_qP`. The B242 vertical grid uses the signed representatives
`[-4096,4095]`, including the convention `wrap(+4096)=-4096`.

For output `(N,s)` and low input `(n,m)`, set

\[
 p=N-n,\qquad j=\operatorname{wrap}(s-m).
\]

Only `p in {+-1,+-2,+-3}` occurs. The exact action coefficient is

\[
 +i\left(m-\frac{nj}{p}\right)b_{|p|,j}.
\]

The implementation multiplies this by six before integer accumulation and
stores each binary coefficient at the common dyadic scale `2^-141`. It
removes the mean output and the eight low outputs. For every retained row,

\[
 d(N,s):=2N^2+2s^2-5\ge3.
\]

Consequently the exact upper-triangle entries of
`G_D=K_bin^* D_Q^-1 K_bin` are

\[
 (G_D)_{ij}
 =\sum_{(N,s)\in Q}
 \frac{\overline{z_i(N,s)}z_j(N,s)}
 {18\,2^{282}d(N,s)}.
\]

The denominator is `36` from the action scaling and `2/d` from `D_Q^-1`.
The code groups integer outer products by `d`, reduces all rational entries,
checks Hermitian symmetry and real diagonals, and hashes their canonical
serialization. Exact Gershgorin and a minimal dyadic root bracket produce
`c_bin >= ||D_Q^-1/2 K_bin||`.

Let `epsilon242` and `epsilon239` be the sealed retained and exterior operator
bridges. Since `D_Q>=3/2`,

\[
 \|D_Q^{-1/2}\|\le\sqrt{2/3}.
\]

For the rational upper bracket `rho_+>=sqrt(2/3)`, the certificate sets

\[
 c_+=c_{bin}+\rho_+(\varepsilon_{242}+\varepsilon_{239})
 <\frac1{4000}.
\]

## 2. Exact vector-field coefficient bound

B233 writes

\[
 Q_p(z)=\sum_jq_{p,j}e^{ijz},
 \qquad V_p=\frac{i}{p}Q_p'(z),
\]

and its reflection symmetry supplies equal contributions from `p` and `-p`.
At the B252 action cutoff `R=768`, define

\[
 B_R=\sum_{p=1}^3\sum_{|j|\le R}
 \left(1+\frac{|j|}{p}\right)
 (|\Re b_{p,j}|+|\Im b_{p,j}|).
\]

This is an exact rational because the sealed binary coefficients are dyadic.
B252's persisted action bridge supplies the zero and first-over-shift moments
for four logically separate differences: directed sample enclosure, omitted
heat series, cyclic alias, and the true analytic tail beginning at `R+1`.
Let `E_R` be their eight-term sum. Coefficientwise triangle inequality gives

\[
 \|Q\|_\infty+\|V\|_\infty
 \le q_+:=2(B_R+E_R)<\frac1{25}.
\]

The factor two is the horizontal reflection. No operator-norm bridge is used
as a substitute for coefficient moments, and no floating-point modulus is a
premise.

## 3. Forward block equations

B233 and B252 give

\[
 L_\beta=P_\beta^*
 =\begin{pmatrix}M&K^*\\-K&B\end{pmatrix},
 \qquad
 F=M+K^*B^{-1}K.
\]

Taking the adjoint first is essential:

\[
 P_\beta
 =\begin{pmatrix}M^*&-K^*\\K&B^*\end{pmatrix}.
\]

For `s=s_P+s_Q` and `u=x+y`, direct elimination gives

\[
 y=(B^*)^{-1}(s_Q-Kx),
\]

\[
 F^*x=s_P+K^*(B^*)^{-1}s_Q.
\]

Put

\[
 a=\|F^{-1}\|\le\mu^{-1},
 \qquad
 b=\|B^{-1}\|\le\frac{2}{3\beta},
 \qquad
 k_+\ge\|K\|.
\]

The real part of the transport form vanishes for both `B` and `B*`. The
weighted energy argument, without a commutation claim, gives

\[
 \|D_Q^{1/2}B^{-*}r\|_2
 \le\beta^{-1}\|D_Q^{-1/2}r\|_2.
\]

Therefore

\[
 \|K^*(B^*)^{-1}\|=\|B^{-1}K\|
 \le d_+:=\rho_+c_+/\beta
\]

and

\[
 \|x\|_2\le a(\|s_P\|_2+d_+\|s_Q\|_2).
\]

## 4. High-space graph norm

On `Q`, the first spectral shell has `|k|^2=4`; hence

\[
 -\Delta\le\frac83D_Q,
 \qquad
 I-\Delta=D_Q+\frac72.
\]

Let `sigma_+>=sqrt(8/3)`. For `y=B^{-*}r`,

\[
 \|y\|_{H^2}
 \le\beta^{-1}\|r\|_2
 +\beta^{-1}\|QA_qQy\|_2
 +\frac72\|y\|_2.
\]

The coefficient estimate in Section 2 implies

\[
 \|QA_qQy\|_2\le q_+\|\nabla y\|_2.
\]

For `r=s_Q`, use

\[
 \|\nabla y\|_2
 \le\sigma_+\rho_+\beta^{-1}\|s_Q\|_2,
\]

and the exact identity `sqrt(8/3)sqrt(2/3)=4/3`. For `r=Kx`, use the
weighted coupling directly. This yields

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

The low modes have `(1+|k|^2)<=3`, so

\[
 \|x\|_{H^2}\le3\|x\|_2.
\]

Combining the last three estimates gives

\[
 A_P=(3+C_K)a,
 \qquad
 A_Q=C_Q+(3+C_K)ad_+,
\]

and

\[
 \|P_\beta^{-1}s\|_{H^2}
 \le A_P\|s_P\|_2+A_Q\|s_Q\|_2
 \le(A_P+A_Q)\|s\|_2.
\]

The production certificate reconstructs every quantity as a rational,
checks `C2=A_P+A_Q<10^25`, and binds the report to its plan, proof, upstream
source, upstream reports, and binary coefficient identities.

## 5. Truth boundary

This certificate proves only the stated universal inverse estimate for the
single frozen streamwise scalar operator. It does not choose an external
source, compute or enclose a particular response, solve the remaining
stationary equations, construct a stationary solution, control a
Navier--Stokes evolution, prove global regularity, solve the Clay problem, or
claim literature novelty.

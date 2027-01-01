# B199: exact absolute-helicity local no-go and centered-action toll

## 1. Scope

This packet proves three separate statements.

1. A positive quadratic absolute-helicity functional cannot pay for short-time growth of
   the centered spectral scale through either endpoint change or total variation. The
   counterexample is one globally smooth 2D3C trajectory.
2. The nonlinear Fisher action satisfies the pointwise comparison
   \(I_N/x\le 4E\mathcal A_c\).
3. Every completed upward doubling of \(x\) pays the lower toll
   \(\nu^{-1}\int E\mathcal A_c\,dt\ge 2\log 2\).

The third statement is a lower toll, not a global upper budget. No cumulative upper
bound over a sequence of doubling episodes is proved.

## 2. Fourier and Parseval normalization

Work on \(\mathbb T^3=(\mathbb R/2\pi\mathbb Z)^3\) with

\[
u(x)=\sum_{k\in\mathbb Z^3}u_k e^{ik\cdot x},\qquad
(f,g)_0=(2\pi)^{-3}\int_{\mathbb T^3}f\cdot g\,dx.
\]

Thus \((f,g)_0=\sum_k\operatorname{Re}(\overline{f_k}\cdot g_k)\). All exact
rationals below use this normalized inner product. The repository spectral inner
product is the unnormalized integral

\[
(f,g)_{\rm repo}=(2\pi)^3(f,g)_0.
\]

Consequently \(E,D,Q_3,S,T\) and the three absolute-helicity moments below are
multiplied by \((2\pi)^3\) in repository normalization. The ratios \(x,\beta,V,C\)
are unchanged. For

\[
\mathcal A_c=\frac{(n,Ln)}{DE},
\]

the conversion is
\(\mathcal A_{c,{\rm repo}}=\mathcal A_{c,0}/(2\pi)^3\). Hence
\(E\mathcal A_c\) and the comparison \(I_N/x\le 4E\mathcal A_c\) are independent
of the common Parseval normalization.

## 3. Exact 3-shell field

Let

\[
p=(3,0,0),\qquad q=(0,4,0),\qquad r=(-3,-4,0),\qquad p+q+r=0.
\]

The positive representatives are

\[
\begin{aligned}
u_p&=(0,1+3i,3-3i),\\
u_q&=(-3-i,0,3-i),\\
u_r&=(-84/25+8i/5,\ 63/25-6i/5,\ 1),
\end{aligned}
\]

and \(u_{-k}=\overline{u_k}\). Direct arithmetic gives \(k\cdot u_k=0\).
All modes have \(k_3=0\), so the field is 2D3C.

With \(L=-\Delta\) and

\[
N_k=P_k\sum_{a+b=k}u_a\mathbin\times(ib\mathbin\times u_b),
\]

exact Gaussian-rational convolution gives

\[
\begin{array}{c|ccccc}
 &E&D&Q_3&S&T\\ \hline
\text{value}&1138&43076&912164&81216/25&562752/5.
\end{array}
\]

Here

\[
E=\tfrac12(u,Lu)_0,\quad D=(Lu,Lu)_0,\quad Q_3=(Lu,L^2u)_0,
\quad S=(Lu,N)_0,\quad T=(L^2u,N)_0.
\]

It follows that

\[
x=\frac{D}{2E}=\frac{10769}{569},\qquad
\beta=\frac{Q_3}{D}=\frac{20731}{979},\qquad
V=\beta-x=\frac{1253088}{557051},
\]

and

\[
C=\frac{2(T-xS)}D=\frac{363207168}{153189025}.
\]

For scalar quantities paired with \(u\), only the original six Fourier modes
contribute. A norm of \(N\), however, must retain the full 19-mode nonlinear
pair-sum set; 12 projected outputs are nonzero. Keeping all of them gives

\[
\mathcal A_c(U)
=\frac{33748603978}{2179113880625}.
\]

The smaller value obtained by discarding nonlinear modes outside the original support
is not the centered action and is explicitly rejected by the regression test.

## 4. Absolute-helicity endpoint and variation no-go

In the helical decomposition, define the positive quadratic absolute-helicity content

\[
A_{\rm abs}(u)=(u,L^{1/2}u)_0
=\sum_k |k|\,|u_k|^2
=\sum_k |k|\bigl(|u_k^+|^2+|u_k^-|^2\bigr).
\]

For the base field \(U\), exact shell arithmetic gives

\[
A_{\rm abs}(U)=\frac{2772}{5},\qquad
P_{\rm abs}=2(L^{1/2}U,N(U))_0=\frac{20096}{25},\qquad
Q_{\rm abs}=(L^{1/2}U,LU)_0=9732.
\]

For initial data \(u(0)=aU\),

\[
\left.\frac{dA_{\rm abs}}{dt}\right|_{t=0}
=a^2\left(aP_{\rm abs}-2\nu Q_{\rm abs}\right).
\]

Choose

\[
a_*=\nu\frac{2Q_{\rm abs}}{P_{\rm abs}}
=\nu\frac{60825}{2512}.
\]

Then \(A_{\rm abs}'(0)=0\), while the exact centered-scale identity
\(d\log x/dt=C-2\nu V\) gives

\[
\left.\frac{d\log x}{dt}\right|_{t=0}
=\nu\left(\frac{60825}{2512}C-2V\right)
=\nu\frac{50902024032}{962027077}>0.
\]

Because the data are 2D3C, the horizontal velocity solves the two-dimensional
Navier--Stokes equations and the third component solves a passive advection-diffusion
equation. The resulting trajectory is globally smooth. Taylor expansion along this
trajectory yields, as \(t\downarrow0\),

\[
\log\frac{x(t)}{x(0)}=ct+O(t^2),\qquad
A_{\rm abs}(t)-A_{\rm abs}(0)=O(t^2),\qquad
\operatorname{Var}_{[0,t]}(A_{\rm abs})=O(t^2),
\]

with \(c>0\). Therefore, for every finite \(K\ge0\), both proposed local charges

\[
\left[\log\frac{x(t)}{x(0)}\right]_+
\le K|A_{\rm abs}(t)-A_{\rm abs}(0)|
\]

and

\[
\left[\log\frac{x(t)}{x(0)}\right]_+
\le K\operatorname{Var}_{[0,t]}(A_{\rm abs})
\]

fail for all sufficiently small positive \(t\). This is a local obstruction on one
globally smooth 2D3C trajectory, not a statement about every possible helicity-based
history functional.

## 5. Fisher action versus centered action

For a nonzero state, put \(\lambda_k=|k|^2\) and

\[
p_k=\frac{\lambda_k|u_k|^2}{2E},\qquad
n=N-\frac{S}{2E}u,\qquad
j_k=\frac{\lambda_k\operatorname{Re}(\overline{u_k}\cdot n_k)}{E}.
\]

Then \(p\) is a probability distribution. Define

\[
I_N=\sum_{p_k>0}\frac{j_k^2}{p_k}.
\]

The centering gives

\[
\sum_kj_k=0,qquad
\sum_k\lambda_kj_k=xC,qquad
\sum_k(\lambda_k-x)^2p_k=xV.
\]

Modewise Cauchy--Schwarz therefore gives

\[
(xC)^2
=\left(\sum_k(\lambda_k-x)j_k\right)^2
\le xV I_N.
\]

Also,

\[
\frac{j_k^2}{p_k}
=\frac{2\lambda_k[\operatorname{Re}(\overline{u_k}\cdot n_k)]^2}
{E|u_k|^2}
\le\frac{2\lambda_k|n_k|^2}{E}.
\]

After summing all nonlinear modes,

\[
I_N\le\frac{2(n,Ln)_0}{E}=2D\mathcal A_c=4Ex\mathcal A_c,
\qquad \boxed{I_N/x\le 4E\mathcal A_c}.
\]

For the exact field,

\[
I_N=\frac{96547015657472}{2004282940625},\quad
\frac{I_N}{x}=\frac{96547015657472}{37933432315625},\quad
4E\mathcal A_c=\frac{269988831824}{3829725625},
\]

and the displayed comparison is strict.

## 6. Per-doubling lower toll

Suppose \([t_0,t_1]\) is an upward episode with \(x(t_1)=2x(t_0)>0\). Set

\[
Y=\nu\int_{t_0}^{t_1}V\,dt,
\qquad
Z=\nu^{-1}\int_{t_0}^{t_1}\frac{I_N}{x}\,dt.
\]

Integrating \(d\log x/dt=C-2\nu V\) and applying the two Cauchy bounds gives

\[
\log2+2Y=\int_{t_0}^{t_1}C\,dt
\le\int_{t_0}^{t_1}\sqrt{V I_N/x}\,dt
\le\sqrt{YZ}.
\]

Thus \(Y>0\) and

\[
Z\ge\frac{(\log2+2Y)^2}{Y}
=\frac{(\log2)^2}{Y}+4\log2+4Y
\ge8\log2.
\]

Since \(I_N/x\le4E\mathcal A_c\),

\[
\boxed{\nu^{-1}\int_{t_0}^{t_1}E\mathcal A_c\,dt\ge2\log2}.
\]

Summing over \(m\) pairwise disjoint upward doublings gives a lower cost of
\(2m\log2\). Under the integer torus critical scaling
\(u_\lambda(x,t)=\lambda u(\lambda x,\lambda^2t)\), one has
\(E_\lambda=\lambda^4E\),
\((\mathcal A_c)_\lambda=\lambda^{-2}\mathcal A_c\), and
\(dt_\lambda=\lambda^{-2}dt\). The integrated toll is therefore scale invariant.

## 7. Truth boundary and next gate

The exact triad arithmetic, local absolute-helicity endpoint/variation no-go,
Fisher comparison, and conditional per-doubling lower toll are certified. This packet
does not prove that the B195 field lies on a trajectory completing even one doubling.
It does not upper-bound cumulative centered action, prove all-data continuation,
establish global regularity, solve the Clay problem, or make a novelty claim.

The next falsifiable gate is an upper bound for
\(\nu^{-1}\int E\mathcal A_c\,dt\) over a selected collection of disjoint upward
doubling episodes. Without such a bound, the lower toll cannot preclude infinitely
many scale advances.

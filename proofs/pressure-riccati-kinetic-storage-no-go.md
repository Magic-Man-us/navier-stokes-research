# Pressure--Riccati kinetic-ball storage no-go

## Theorem

Let $v$ be the smooth, mean-zero, divergence-free, genuinely
three-dimensional trigonometric polynomial from the sealed instantaneous
pressure--Riccati packet. On the standard $2\pi$-periodic torus, write

\[
 K(u)=\frac12\int_{\mathbb T^3}|u|^2,
 \qquad E(u)=\frac12\int_{\mathbb T^3}|\omega|^2,
 \qquad P(u)=\int_{\mathbb T^3}|\nabla\omega|^2,
\]

\[
 R(u)=\int_{\mathbb T^3}\omega^T S\omega,
 \qquad r(u)=\frac{R(u)}{E(u)},
\]

where $\omega=\nabla\times u$ and
$S=(\nabla u+\nabla u^T)/2$. Define

\[
 Q_p(u)=\int_{\mathbb T^3}
          \omega^T(S^2-\operatorname{Hess}p)\omega,
\]

\[
 Q_\nu(u)=2\int_{\mathbb T^3}\Delta\omega\cdot S\omega
          +\int_{\mathbb T^3}\omega^T(\Delta S)\omega,
\]

and

\[
 \mathcal Q_\nu(u)
 =\frac{Q_p(u)+\nu Q_\nu(u)}{E(u)}
  +\nu r(u)\frac{P(u)}{E(u)}.
\]

Consider the true unforced periodic Navier--Stokes equation

\[
 u_t=N(u)+\nu\Delta u,
 \qquad N(u)=-\mathbb P[(u\cdot\nabla)u].
\]

Fix $a,\nu,\lambda _1>0$, a finite real number $\theta$, and a fixed
finite $C_0\geq0$. Let $Z$ be any single real-valued functional on smooth,
mean-zero, divergence-free periodic fields satisfying

\[
 M_Z(a\|v\|_2)
 :=\sup_{\substack{w\in C^\infty,\ \nabla\cdot w=0,\ \int w=0\\
                    \|w\|_2\leq a\|v\|_2}}
   |Z(w)|<\infty.                                      \tag{1}
\]

Then there are constants $c,\eta _0,\rho,g,h>0$, depending only on the
source field, and an integer

\[
 n_0=n_0(a,\nu,\lambda _1,C_0,Z,M_Z(a\|v\|_2),v),
\]

such that every integer $n\geq n_0$ launches a unique classical
Navier--Stokes solution from

\[
 u_{a,n}(0,x)=-a v(nx)
\]

on

\[
 0\leq t\leq T_n:=\frac{c}{\nu n^2},                  \tag{2}
\]

and throughout this interval

\[
 r(u_{a,n}(t))<0,
 \qquad r_+(u_{a,n}(t))=0.                            \tag{3}
\]

Moreover,

\[
\begin{split}
 &\int_0^{T_n}
 \left(\mathcal Q_\nu(u_{a,n})
       -\theta r_+(u_{a,n})^2
       -C_0\nu^2\lambda _1^2\right)dt                 \\
 &\hspace{2cm}\geq
 \frac{ca^2h}{\nu}+cagn
 -\frac{C_0c\nu\lambda _1^2}{n^2}
 >2M_Z(a\|v\|_2).                                    \tag{4}
\end{split}
\]

Consequently neither endpoint orientation can make the universal estimate

\[
 \int_0^T
 \left(\mathcal Q_\nu(u)-\theta r_+(u)^2
       -C_0\nu^2\lambda _1^2\right)dt
 \leq \pm[Z(u(T))-Z(u(0))]                            \tag{5}
\]

valid for every smooth periodic Navier--Stokes trajectory and every interval
on which it is classical. Thus the literal all-state pressure--Riccati bound
cannot be repaired by endpoint functionals bounded on fixed kinetic-energy
balls. No continuity, differentiability, locality, or algebraic form of $Z$
is assumed. More generally, the proof only needs the endpoint credit along
this sequence to be $o(n)$.

This is a theorem about true three-dimensional periodic local trajectories.
It does not refute a dangerous-region-only estimate imposed when $r\geq0$,
a derivative- or frequency-sensitive storage term unbounded on the fixed
$L^2$ ball, a history term, or an estimate on a fixed positive physical
horizon. It is a route-elimination result with no Clay conclusion.

## Authenticated source and exact values

The source is reconstructed by the
[instantaneous packet](pressure-riccati-depletion-no-go.md), mathematical
payload SHA-256
`bccf961a38731df9be1ee8f6bc3ee6e98dc27fec69d5ead85a857f891c615e67`,
and inherited through the
[turnover-window packet](pressure-riccati-turnover-window-no-go.md),
mathematical payload SHA-256
`e41ebb884755c0ec46fb77ad093ac4724df5a529b9f53d9d74152b28a2995b61`.
For a self-contained description, if
$v(x)=\sum_k\widehat v(k)e^{ik\cdot x}$, its positive Fourier modes are

| $k$ | $\widehat v(k)$ |
|---|---|
| $(1,0,0)$ | $(0,-1,-1)$ |
| $(0,1,0)$ | $(-1,0,-1)$ |
| $(0,0,1)$ | $(-1,-1,0)$ |
| $(1,1,0)$ | $(-1,1,-1)$ |
| $(1,0,1)$ | $(-i,-i,i)$ |

and $\widehat v(-k)=\overline{\widehat v(k)}$. The authenticated exact
convolution gives, with $V_0=(2\pi)^3$,

\[
 \frac{K(v)}{V_0}=12,\qquad
 \frac{E(v)}{V_0}=18,\qquad
 \frac{P(v)}{V_0}=60,\qquad
 \frac{R(v)}{V_0}=4,
\]

\[
 \frac{Q_p(v)}{V_0}=\frac{536}{3},\qquad
 \frac{Q_\nu(v)}{V_0}=-16.                            \tag{6}
\]

The first value also follows directly from Parseval. On the negative ray,
quadratic pressure production is even and the two cubic quantities change
sign, so

\[
 \frac{R(-v)}{V_0}=-4,\qquad
 \frac{Q_p(-v)}{V_0}=\frac{536}{3},\qquad
 \frac{Q_\nu(-v)}{V_0}=16.                            \tag{7}
\]

Introduce the two dimensionless functions

\[
 H(V)=\frac{Q_p(V)}{E(V)},
 \qquad
 G(V)=\frac{Q_\nu(V)}{E(V)}
      +r(V)\frac{P(V)}{E(V)}.                         \tag{8}
\]

Equations (6)--(8) give

\[
 r(-v)=-\frac29,\qquad
 H(-v)=\frac{268}{27},\qquad
 G(-v)=\frac{16}{18}-\frac29\frac{60}{18}
      =\frac4{27}>0.                                  \tag{9}
\]

The positive sign in the last number is load-bearing. It is independently
reconstructed from the Fourier source by the finite certificate rather than
being trusted as a copied literal.

## Exact same-torus heat-layer covariance

For a positive integer $n$, put

\[
 \eta_n=\frac{a}{\nu n}
\]

and let $V^\eta$ solve

\[
 \partial_sV^\eta=\Delta V^\eta+\eta N(V^\eta),
 \qquad V^\eta(0)=-v.                                \tag{10}
\]

Define

\[
 u_{a,n}(t,x)=aV^{\eta_n}(\nu n^2t,nx).               \tag{11}
\]

Here integer frequency is essential: $x\mapsto nx$ is an $n^3$-fold covering
of the same torus and preserves every normalized integral. The Fourier
multiplier of the Leray projection satisfies
$\mathbb P(nk)=\mathbb P(k)$, hence

\[
 N(V(nx))=nN(V)(nx),\qquad
 \Delta[V(nx)]=n^2(\Delta V)(nx).
\]

Substituting (10) in (11) therefore gives exactly

\[
 \partial_tu_{a,n}=N(u_{a,n})+\nu\Delta u_{a,n}.       \tag{12}
\]

This is not a Galerkin, asymptotic, or modified-equation trajectory.

At a common rescaled time $s=\nu n^2t$, the covering property and derivative
counts give

\[
\begin{array}{c|c}
\text{observable}&\text{exact value on }u_{a,n}\\ \hline
K&a^2K(V)\\
E&a^2n^2E(V)\\
P&a^2n^4P(V)\\
R&a^3n^3R(V)\\
r&anr(V)\\
Q_p&a^4n^4Q_p(V)\\
Q_\nu&a^3n^5Q_\nu(V).
\end{array}                                           \tag{13}
\]

Combining (8) and (13) yields the exact split

\[
 \boxed{\mathcal Q_\nu(u_{a,n})
 =a^2n^2H(V^{\eta_n})
  +\nu an^3G(V^{\eta_n}).}                           \tag{14}
\]

The two terms in (14) must not be merged: after integration over the heat
time $dt=ds/(\nu n^2)$, their orders are respectively $n^0$ and $n^1$.

## Uniform local heat-layer limit

Let $V^0(s)=e^{s\Delta}(-v)$. Since $v$ is a trigonometric polynomial,
standard periodic parabolic local theory applied to (10) supplies
$c_0>0$, $\eta_*>0$, and $M<\infty$ such that

\[
 \sup_{0\leq\eta\leq\eta_*}
 \sup_{0\leq s\leq c_0}\|V^\eta(s)\|_{H^5}\leq M.    \tag{15}
\]

For completeness, the dissipative $H^5$ energy estimate has the form

\[
 \frac{d}{ds}\|V^\eta\|_{H^5}
 \leq C\eta\|V^\eta\|_{H^5}^2,                       \tag{16}
\]

after discarding the favorable Laplacian term. Choosing a common interval
from (16) proves (15). If $W^\eta=V^\eta-V^0$, then

\[
 \partial_sW^\eta=\Delta W^\eta+\eta N(V^\eta),
 \qquad W^\eta(0)=0.
\]

The $H^3$ energy estimate, using (15), gives

\[
 \sup_{0\leq s\leq c_0}\|W^\eta(s)\|_{H^3}
 \leq C(c_0,M)\eta.                                  \tag{17}
\]

Thus $V^\eta\to V^0$ in $C([0,c_0];H^3)$.

The maps $E,P,R,Q_p,Q_\nu$ are continuous on $H^3(\mathbb T^3)$. Indeed,
$H^2(\mathbb T^3)$ is an algebra and embeds in $L^\infty$, while

\[
 \operatorname{Hess}p
 =\nabla^2\Delta^{-1}
  [-\operatorname{tr}((\nabla V)^2)]
\]

is a zero-order periodic multiplier applied to an $H^2$ product. The
highest-order terms in $Q_\nu$ contain three derivatives of $V$ in
$L^2$, paired with first derivatives controlled in $L^\infty$. Since
$E(-v)>0$, the denominator also stays uniformly positive after shrinking the
rectangle in $(\eta,s)$.

By (9), continuity of the heat trajectory at $s=0$, and (17), there are

\[
 0<c\leq c_0,\qquad 0<\eta_0\leq\eta_*,\qquad
 \rho,g,h>0,\qquad \overline H<\infty                 \tag{18}
\]

such that, uniformly for $0\leq\eta\leq\eta_0$ and
$0\leq s\leq c$,

\[
 r(V^\eta(s))\leq-\rho,\qquad
 G(V^\eta(s))\geq g,\qquad
 h\leq H(V^\eta(s))\leq\overline H.                  \tag{19}
\]

The constants $g$ and $h$ in the theorem are precisely these uniform
positive lower bounds; they are not pointwise values reused away from
$s=0$. The interval is existential rather than numerically certified.

## Divergence of the adverse integral

Choose $n\geq a/(\nu\eta_0)$, so $\eta_n\leq\eta_0$. Equations (13) and
(19) imply (3). Integrating (14) over (2) and using
$dt=ds/(\nu n^2)$ gives

\[
\begin{split}
 \int_0^{T_n}\mathcal Q_\nu(u_{a,n})\,dt
 &=\frac{a^2}{\nu}\int_0^c H(V^{\eta_n}(s))\,ds
   +an\int_0^cG(V^{\eta_n}(s))\,ds                    \\
 &\geq\frac{ca^2h}{\nu}+cagn.                        \tag{20}
\end{split}
\]

The positive-part term vanishes for every finite $\theta$. The additive
allowance is

\[
 C_0\nu^2\lambda _1^2T_n
 =\frac{C_0c\nu\lambda _1^2}{n^2}.                   \tag{21}
\]

Consequently the left side of (5), including its two subtractions, tends to
$+\infty$ linearly in $n$.

For every classical unforced Navier--Stokes trajectory, the kinetic-energy
identity gives

\[
 \|u(t)\|_2\leq\|u(0)\|_2.
\]

The integer covering in (11) gives
$\|u_{a,n}(0)\|_2=a\|v\|_2$, independently of $n$. Hence (1) yields

\[
 |Z(u_{a,n}(T_n))-Z(u_{a,n}(0))|
 \leq2M_Z(a\|v\|_2).                                 \tag{22}
\]

Taking $n$ large enough for the lower bound from (20)--(21) to exceed (22)
proves (4) and contradicts either sign in (5).

## Boundary and falsifier

Claim: no fixed endpoint storage functional bounded on the entire relevant
kinetic-energy ball repairs the literal all-state unweighted
pressure--Riccati inequality.

Status: proven from exact same-torus covariance, authenticated rational
Fourier values, and the standard local heat-layer limit.

Clay door: none. The construction supplies neither a continuation estimate nor
a finite-time singularity. Its intervals shrink as $n^{-2}$.

The theorem is falsified by any error in the authenticated source values,
integer-cover covariance, sign $G(-v)>0$, uniform $H^3$ heat limit, or the
asserted uniform bound (1). The direction remains alive only through a
dangerous-region restriction, endpoint storage unbounded on fixed $L^2$
balls, a frequency-sensitive or history-dependent corrector, or a different
true-pressure functional that passes the Tao averaged-equation discriminator.

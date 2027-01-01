# Pressure--Riccati turnover-window no-go

## Statement

Let \(v\) be the smooth periodic rank-three trigonometric polynomial in the
sealed instantaneous pressure--Riccati packet. For a smooth, mean-zero,
divergence-free field \(u\) on \(\mathbb T^3\), set

\[
 E=\frac12\int|\omega|^2,\qquad
 P=\int|\nabla\omega|^2,\qquad
 R=\int\omega^T S\omega,\qquad r=R/E,
\]

\[
 Q_p=\int\omega^T(S^2-\operatorname{Hess}p)\omega,
\]

\[
 Q_\nu=2\int\Delta\omega\cdot S\omega
       +\int\omega^T\Delta S\omega,
\]

and

\[
 \mathcal Q_\nu(u)
 =\frac{Q_p(u)+\nu Q_\nu(u)}{E(u)}
  +\nu r(u)\frac{P(u)}{E(u)}.
\]

The equation uses

\[
 u_t=N(u)+\nu\Delta u,
 \qquad N(u)=-\mathbb P[(u\cdot\nabla)u].
\]

The following two assertions hold.

**Positive branch.** For every \(\theta<201\), there are
\(c_\theta,\delta_\theta,\epsilon_\theta>0\), depending only on \(v\) and
\(\theta\), such that the unique \(H^5\) strong solution, hence classical on
this interval,

\[
 U_s=N(U)+\epsilon\Delta U,\qquad U(0)=v,
\]

with \(0\leq\epsilon\leq\epsilon_\theta\) exists on
\([0,c_\theta]\) and obeys

\[
 r(U(s))\geq\frac19,
 \qquad
 \mathcal Q_\epsilon(U(s))-\theta r(U(s))^2\geq\delta_\theta
 \quad(0\leq s\leq c_\theta).
\]

Consequently, for every fixed \(\nu,\lambda_1>0\) and finite \(C_0\geq0\),
there is \(A_0<\infty\) such that the viscosity-\(\nu\) solution \(u_A^+\)
launched from \(Av\) satisfies, for every \(A\geq A_0\),

\[
 \mathcal Q_\nu(u_A^+(t))-\theta r_+(u_A^+(t))^2
 -C_0\nu^2\lambda_1^2>0
 \quad\text{for every }0\leq t\leq c_\theta/A.
\]

In particular, the integral of the same expression over that interval is
strictly positive.

**Negative branch.** There are \(c_-,q_-,\epsilon_->0\), depending only on
\(v\), such that the unique \(H^5\) strong solution, hence classical on this
interval, launched from \(-v\), with
\(0\leq\epsilon\leq\epsilon_-\), exists on \([0,c_-]\) and obeys

\[
 r(U(s))\leq-\frac19,
 \qquad \mathcal Q_\epsilon(U(s))\geq q_->0.
\]

Thus, for every finite real \(\theta\), every fixed
\(\nu,\lambda_1>0\), and finite \(C_0\geq0\), all sufficiently large
\(A\) give a viscosity-\(\nu\) solution \(u_A^-\) launched from \(-Av\) for
which \(r_+=0\) and the same pointwise and integrated violations hold on
\([0,c_-/A]\).

Equivalently, no universal estimate

\[
 \int_I\mathcal Q_\nu(u(t))\,dt
 \leq \theta\int_I r_+(u(t))^2\,dt
      +C_0\nu^2\lambda_1^2|I|
\]

holds on all initial nonlinear-turnover intervals. The positive branch
excludes every \(\theta<201\); the literal all-state \(r_+\) formulation is
excluded for every finite \(\theta\) by the negative branch.

This is a true three-dimensional periodic local-trajectory theorem. It is a
no-go for one unweighted integral closure, not a global regularity theorem,
and it has no Clay conclusion.

## Exact source witness

The source is the field in the
[sealed instantaneous proof](pressure-riccati-depletion-no-go.md), whose
mathematical payload SHA-256 is
**bccf961a38731df9be1ee8f6bc3ee6e98dc27fec69d5ead85a857f891c615e67**.
For self-contained reconstruction, write
\(v(x)=\sum_k\widehat v(k)e^{ik\cdot x}\), prescribe

| \(k\) | \(\widehat v(k)\) |
|---|---|
| \((1,0,0)\) | \((0,-1,-1)\) |
| \((0,1,0)\) | \((-1,0,-1)\) |
| \((0,0,1)\) | \((-1,-1,0)\) |
| \((1,1,0)\) | \((-1,1,-1)\) |
| \((1,0,1)\) | \((-i,-i,i)\) |

and set \(\widehat v(-k)=\overline{\widehat v(k)}\). The source packet
independently certifies reality, mean zero, divergence freedom, lattice rank
three, and a connected interaction graph on conjugate mode-pairs.

## Exact covariance

Fix \(A>0\), put \(\epsilon=\nu/A\), and let \(U^\epsilon\) solve the
rescaled equation from either initial sign. Define

\[
 u_A(t,x)=A U^\epsilon(At,x).
\]

Quadratic homogeneity of \(N\) gives the viscosity-\(\nu\) equation exactly.
The observables scale as

\[
 E(u_A)=A^2E(U),\quad P(u_A)=A^2P(U),\quad
 R(u_A)=A^3R(U),\quad r(u_A)=Ar(U),
\]

\[
 Q_p(u_A)=A^4Q_p(U),\qquad Q_\nu(u_A)=A^3Q_\nu(U).
\]

Therefore

\[
 \boxed{\mathcal Q_\nu(u_A)(t)
        =A^2\mathcal Q_\epsilon(U^\epsilon)(At).}
\]

Since \(dt=ds/A\),

\[
 \int_0^{c/A}
  (\mathcal Q_\nu-\theta r_+^2)\,dt
 =A\int_0^c
  (\mathcal Q_\epsilon-\theta r_+^2)\,ds,
\]

whereas the integrated lower-order allowance is

\[
 C_0\nu^2\lambda_1^2\frac cA.
\]

The two terms have opposite amplitude orders: \(A\) and \(A^{-1}\).

## Exact initial margins

The source packet certifies

\[
 r(v)=\frac29,\qquad
 \mathcal Q_\epsilon(v)=\frac{268}{27}-\frac4{27}\epsilon.
\]

Hence

\[
 \mathcal Q_\epsilon(v)-\theta r(v)^2
 =\frac{4(201-\theta)}{81}-\frac4{27}\epsilon.
\]

For \(\theta<201\), the inviscid margin is strictly positive. On the other
ray,

\[
 r(-v)=-\frac29,\qquad r_+(-v)^2=0,
 \qquad
 \mathcal Q_\epsilon(-v)=\frac{268}{27}+\frac4{27}\epsilon>0.
\]

These are exact rational consequences of the independently reconstructed
source values, not floating-point observations.

## Uniform local analytic step

Because \(v\) is a trigonometric polynomial, \(\pm v\in H^m\) for every
\(m\). The standard \(H^5\) local energy estimate for periodic Euler and
Navier--Stokes supplies \(c>0\), \(\epsilon_0>0\), and \(M<\infty\) such that

\[
 \sup_{0\leq\epsilon\leq\epsilon_0}
 \sup_{0\leq s\leq c}\|U^\epsilon(s)\|_{H^5}\leq M.
\]

The viscous term is dissipative, so the common interval can be chosen from
the same local estimate as the Euler interval. Subtracting the Euler equation
from the \(\epsilon\)-equation and estimating in \(H^3\) gives

\[
 \frac d{ds}\|U^\epsilon\|_{H^5}
 \leq C\|U^\epsilon\|_{H^5}^2,
\]

uniformly for \(0\leq\epsilon\leq\epsilon_0\). If
\(W=U^\epsilon-U^0\), the difference equation gives

\[
 \frac d{ds}\|W\|_{H^3}
 \leq C\bigl(\|U^\epsilon\|_{H^5}+\|U^0\|_{H^5}\bigr)\|W\|_{H^3}
      +\epsilon\|U^\epsilon\|_{H^5}.
\]

Since \(W(0)=0\), Gronwall implies

\[
 \sup_{0\leq s\leq c}
 \|U^\epsilon(s)-U^0(s)\|_{H^3}\longrightarrow0
 \qquad(\epsilon\downarrow0).
\]

A quantitative rate is unnecessary, although the displayed estimate gives
\(O(\epsilon)\) on this common interval.

The map \(U\mapsto(E,P,R,Q_p,Q_\nu)\) is continuous in \(H^3\). Indeed,
\(H^2(\mathbb T^3)\) is an algebra and embeds in \(L^\infty\), while

\[
 \operatorname{Hess}p
 =\nabla^2\Delta^{-1}
  [-\operatorname{tr}((\nabla U)^2)]
\]

is a zero-order periodic Riesz multiplier applied to an \(H^2\) product.
The highest derivatives in \(Q_\nu\) are third derivatives of \(U\), paired
with \(H^2\)-controlled factors. Since \(E(\pm v)=18V>0\), \(E\) remains
bounded away from zero on a smaller common interval. Thus

\[
 (\epsilon,U)\longmapsto(r(U),\mathcal Q_\epsilon(U))
\]

is jointly continuous near the two inviscid trajectories.

Continuity first preserves \(r\geq1/9\) and a positive fraction of the
positive inviscid margin, or \(r\leq-1/9\) and a positive fraction of
\(268/27\), on a fixed rescaled interval. Taking \(A\) large then makes
\(\epsilon=\nu/A\) small and makes \(C_0\nu^2\lambda_1^2\) smaller than the
resulting \(A^2\)-margin. This proves both branches.

## What has and has not been eliminated

The new conclusion survives for a fixed positive interval in rescaled
nonlinear time rather than only the initial instant. It also defeats any endpoint
allowance that is \(o(A)\) on these amplitude rays. That last observation is
only an asymptotic corollary: an order-\(A\) boundary credit can still balance
the integrated margin.

The surviving target is therefore an order-A endpoint or storage corrector,
or a genuinely different history-dependent observable. This proof does not
refute weights whose mass degenerates on the \(c/A\) layer, estimates that
begin after that layer, fixed physical-horizon averages, or a scale-critical
storage term. It does not identify the true-Navier--Stokes term absent from
Tao's averaged operator.

The theorem's falsifier is any failure of the source digest, covariance,
exact margins, or the common-interval continuity lemma. The next direction's
falsifier is an exact evaluation showing that its endpoint/storage variation
is \(o(A)\) while the positive signed density remains order \(A\).

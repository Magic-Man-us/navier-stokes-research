# Pressure--Riccati dangerous-region subquadratic storage no-go

## Theorem

Use the standard $2\pi$-periodic torus and the true unforced equation

\[
 u_t=N(u)+\nu\Delta u,\qquad
 N(u)=-\mathbb P[(u\cdot\nabla)u].
\]

For a smooth, mean-zero, divergence-free field, define

\[
 K=\frac12\int|u|^2,\quad
 E=\frac12\int|\omega|^2,\quad
 P=\int|\nabla\omega|^2,\quad
 R=\int\omega^T S\omega,\quad r=\frac RE,
\]

\[
 Q_p=\int\omega^T(S^2-\operatorname{Hess}p)\omega,
\]

\[
 Q_\nu=2\int\Delta\omega\cdot S\omega
       +\int\omega^T(\Delta S)\omega,
\]

\[
 \mathcal Q_\nu
 =\frac{Q_p+\nu Q_\nu}{E}+\nu r\frac PE.
\]

Let $v$ be the authenticated connected rank-three Fourier polynomial from the
instantaneous pressure--Riccati packet. Fix

\[
 \theta<201,\qquad
 \eta>\frac{3}{201-\theta},                           \tag{1}
\]

then fix $\nu,\lambda _1>0$, a finite $C_0\geq0$, and one real-valued
functional $Z$, independent of the integer frequency below. For $R>0$, assume

\[
 M_Z(R):=
 \sup_{\substack{w\in C^\infty,\ \nabla\cdot w=0,\ \int w=0\\
                 \|w\|_2\leq R}}
 |Z(w)|<\infty                                        \tag{2}
\]

and

\[
 \lim_{R\to\infty}\frac{M_Z(R)}{R^2}=0.               \tag{3}
\]

There exist $c,\rho,\delta>0$, depending only on $v,\theta,\eta$, and an
integer

\[
 n_0=n_0(v,\theta,\eta,\nu,\lambda _1,C_0,Z,
         \text{the modulus in (3)}),
\]

such that for every integer $n\geq n_0$, the unique classical periodic
Navier--Stokes solution with initial datum

\[
 u_n(0,x)=\nu\eta n\,v(nx)                            \tag{4}
\]

exists on

\[
 0\leq t\leq T_n:=\frac{c}{\nu n^2},                 \tag{5}
\]

stays in the dangerous region,

\[
 r(u_n(t))\geq\nu\eta n^2\rho>0,                      \tag{6}
\]

and obeys

\[
\begin{split}
 &\int_0^{T_n}
 \left(\mathcal Q_\nu(u_n)
       -\theta r_+(u_n)^2
       -C_0\nu^2\lambda _1^2\right)dt                 \\
 &\quad\geq
 c\nu\eta^2\delta n^2
 -\frac{C_0c\nu\lambda _1^2}{n^2}
 >2M_Z(\nu\eta n\|v\|_2).                             \tag{7}
\end{split}
\]

Consequently neither endpoint orientation makes

\[
 \int_0^T
 \left(\mathcal Q_\nu(u)-\theta r_+(u)^2
       -C_0\nu^2\lambda _1^2\right)dt
 \leq\pm[Z(u(T))-Z(u(0))]                             \tag{8}
\]

valid for every classical periodic Navier--Stokes trajectory. In particular,
for every $\theta<201$, the dangerous-region estimate cannot be repaired by
fixed endpoint storage that is subquadratic on kinetic-energy balls.

The quadratic boundary is not refuted. The result does not cover storage with
$M_Z(R)=O(R^2)$, storage unbounded on $L^2$ balls, a frequency-dependent
functional, a history term, $\theta\geq201$, or a fixed positive physical
horizon. It is a true-three-dimensional route elimination with no Clay
conclusion.

## Authenticated exact source

The source chain is:

- instantaneous mathematical payload
  bccf961a38731df9be1ee8f6bc3ee6e98dc27fec69d5ead85a857f891c615e67;
- turnover-window mathematical payload
  e41ebb884755c0ec46fb77ad093ac4724df5a529b9f53d9d74152b28a2995b61;
- kinetic-storage mathematical payload
  26c5d54a1fb25ceee461c2b8cf6ea85dd7090b9948fde1cb474875108879ad1a.

The positive Fourier modes of
$v(x)=\sum_k\widehat v(k)e^{ik\cdot x}$ are

| $k$ | $\widehat v(k)$ |
|---|---|
| $(1,0,0)$ | $(0,-1,-1)$ |
| $(0,1,0)$ | $(-1,0,-1)$ |
| $(0,0,1)$ | $(-1,-1,0)$ |
| $(1,1,0)$ | $(-1,1,-1)$ |
| $(1,0,1)$ | $(-i,-i,i)$ |

with $\widehat v(-k)=\overline{\widehat v(k)}$. If
$V_0=(2\pi)^3$, independent Gaussian-rational convolution gives

\[
 \frac{K(v)}{V_0}=12,\quad
 \frac{E(v)}{V_0}=18,\quad
 \frac{P(v)}{V_0}=60,\quad
 \frac{R(v)}{V_0}=4,                                 \tag{9}
\]

\[
 \frac{Q_p(v)}{V_0}=\frac{536}{3},\qquad
 \frac{Q_\nu(v)}{V_0}=-16.                           \tag{10}
\]

Set

\[
 H(V)=\frac{Q_p(V)}{E(V)},\qquad
 G(V)=\frac{Q_\nu(V)}{E(V)}
      +r(V)\frac{P(V)}{E(V)}.                        \tag{11}
\]

Then (9)--(11) give the load-bearing positive-branch values

\[
 r(v)=\frac29,\qquad H(v)=\frac{268}{27},\qquad
 G(v)=-\frac{16}{18}+\frac29\frac{60}{18}
     =-\frac4{27}.                                   \tag{12}
\]

The negative sign in $G(v)$ is reconstructed from the source; it is not
copied as a trusted constant.

## Exact joint amplitude--frequency covariance

For the fixed $\eta$ in (1), let

\[
 \partial_sV^\eta=\Delta V^\eta+\eta N(V^\eta),
 \qquad V^\eta(0)=v.                                 \tag{13}
\]

For each positive integer $n$, put

\[
 b_n=\nu\eta n,\qquad
 u_n(t,x)=b_nV^\eta(\nu n^2t,nx).                    \tag{14}
\]

Integer $n$ is essential for the same-torus statement. The covering
$x\mapsto nx$ preserves normalized integrals, and the Leray multiplier
satisfies $\mathbb P(nk)=\mathbb P(k)$. Hence

\[
 N(V(nx))=nN(V)(nx),\qquad
 \Delta[V(nx)]=n^2(\Delta V)(nx).
\]

Using $b_n=\nu\eta n$ in (13)--(14) gives

\[
\begin{split}
 \partial_tu_n
 &=b_n\nu n^2[\Delta V^\eta+\eta N(V^\eta)](s,nx)\\
 &=\nu\Delta u_n+N(u_n).
\end{split}                                          \tag{15}
\]

Thus (14) is an exact true-Navier--Stokes trajectory, not an asymptotic
family or modified equation.

Before substituting for $b_n$, derivative counting gives

\[
\begin{array}{c|c}
\text{observable}&\text{value on }b_nV(nx)\\ \hline
K&b_n^2K(V)\\
E&b_n^2n^2E(V)\\
P&b_n^2n^4P(V)\\
R&b_n^3n^3R(V)\\
r&b_nn\,r(V)\\
Q_p&b_n^4n^4Q_p(V)\\
Q_\nu&b_n^3n^5Q_\nu(V).
\end{array}                                          \tag{16}
\]

Since $\nu/(b_n/n)=1/\eta$, (11) and (16) imply

\[
 \mathcal Q_\nu(u_n)
 =b_n^2n^2\left[H(V^\eta)+\frac1\eta G(V^\eta)\right].
                                                               \tag{17}
\]

While $r(V^\eta)>0$, define

\[
 F_{\theta,\eta}(V)
 =H(V)-\theta r(V)^2+\frac1\eta G(V).                 \tag{18}
\]

Then

\[
\boxed{
 \mathcal Q_\nu(u_n)-\theta r_+(u_n)^2
 =b_n^2n^2F_{\theta,\eta}(V^\eta)
 =\nu^2\eta^2n^4F_{\theta,\eta}(V^\eta).
}                                                     \tag{19}
\]

Equivalently, without dividing by $\eta^2$,

\[
 \mathcal Q_\nu(u_n)-\theta r_+(u_n)^2
 =\nu^2n^4
  \{\eta^2[H(V^\eta)-\theta r(V^\eta)^2]
    +\eta G(V^\eta)\}.                               \tag{20}
\]

At the initial state, (12) gives

\[
 F_{\theta,\eta}(v)
 =\frac4{81}\left(201-\theta-\frac3\eta\right)>0,     \tag{21}
\]

or, in the braces in (20),

\[
 \frac{4\eta}{81}[\eta(201-\theta)-3]>0.             \tag{22}
\]

Condition (1) is exactly the strict positivity condition from this witness.
At equality the initial margin vanishes, and for $\theta\geq201$ it is
negative for every positive $\eta$.

## Fixed-eta local trajectory

No heat or inviscid limit occurs here. Once $\theta$ and $\eta$ are fixed,
standard periodic $H^5$ local theory supplies a unique strong solution of
(13), hence a classical solution for the smooth trigonometric datum, on a
positive interval. The functionals $r,H,G$, and therefore
$F_{\theta,\eta}$, are continuous in $H^3$ wherever $E>0$. The continuity
argument is the one detailed in the kinetic-storage proof: $H^2$ is an
algebra, the pressure Hessian is a zero-order periodic Riesz multiplier on an
$H^2$ product, and the highest terms of $Q_\nu$ use three derivatives in
$L^2$ paired with first derivatives in $L^\infty$.

Because (12) and (21) are strict, there are $c,\rho,\delta>0$, depending only
on $v,\theta,\eta$, such that

\[
 r(V^\eta(s))\geq\rho,\qquad
 F_{\theta,\eta}(V^\eta(s))\geq\delta
 \quad(0\leq s\leq c).                               \tag{23}
\]

No uniformity in $\theta$ or $\eta$ is claimed, and the interval is
existential rather than numerically certified.

## Endpoint comparison

Set $T_n=c/(\nu n^2)$. Combining (19), (23), and
$dt=ds/(\nu n^2)$ gives

\[
 \int_0^{T_n}
 (\mathcal Q_\nu-\theta r_+^2)\,dt
 \geq c\nu\eta^2\delta n^2.                          \tag{24}
\]

The integrated constant allowance is

\[
 C_0\nu^2\lambda _1^2T_n
 =\frac{C_0c\nu\lambda _1^2}{n^2}.                  \tag{25}
\]

The kinetic-energy identity and the integer covering give

\[
 \|u_n(t)\|_2\leq\|u_n(0)\|_2
 =R_n:=\nu\eta n\|v\|_2.                             \tag{26}
\]

Therefore

\[
 |Z(u_n(T_n))-Z(u_n(0))|
 \leq2M_Z(R_n)=o(R_n^2)=o(n^2).                      \tag{27}
\]

The right side of (7) has a strictly positive $n^2$ leading coefficient,
whereas (27) is $o(n^2)$. This proves (7) for all sufficiently large integer
$n$ and refutes either sign in (8).

The exponent two is a sharp scaling boundary only for this construction:
$R_n^2$ and the adverse integral have the same $n^2$ order. For example,
$Z(w)=\alpha\|w\|_2^2$ has an $O(R^2)$ envelope and an endpoint difference of
order $n^2$ along this family. This observation does not show that such a
quadratic storage repairs a universal estimate; it shows only why the present
scaling cannot exclude it without a coefficient or sign argument.

## Boundary and falsifier

Claim: for every $\theta<201$, fixed endpoint storage subquadratic on
kinetic-energy balls cannot repair the pressure--Riccati estimate, even when
the estimate is restricted to a full local interval in the dangerous region.

Status: proven from authenticated exact source values, exact integer-cover
covariance, fixed-eta local well-posedness, and $H^3$ continuity.

Clay door: none. No continuation norm is bounded, and no singular trajectory
is constructed.

Falsifiers are a source-sign or covariance error, a failure of the strict
threshold (1), a failure of the local continuity claim, an $n$-dependent
functional disguised as fixed, or an envelope that is not uniform on every
whole $L^2$ ball. The surviving gate is genuinely scale-critical
$O(R^2)$ storage, derivative/frequency-sensitive storage, or a history
functional that uses a named true-pressure cancellation and fails on Tao's
averaged equation.

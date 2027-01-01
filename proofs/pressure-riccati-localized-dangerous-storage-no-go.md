# Pressure--Riccati localized dangerous-storage no-go

## Theorem

Use the standard fixed torus $\mathbb T_{2\pi}^3$ and the true unforced
Navier--Stokes equation

\[
 u_t=N(u)+\nu\Delta u,
 \qquad N(u)=-\mathbb P[(u\cdot\nabla)u].                 \tag{1}
\]

For a smooth, mean-zero, divergence-free field, define

\[
 K=\frac12\int|u|^2,\quad
 E=\frac12\int|\omega|^2,\quad
 P=\int|\nabla\omega|^2,\quad
 R=\int\omega^TS\omega,\quad r=\frac RE,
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
 =\frac{Q_p+\nu Q_\nu}{E}+\nu r\frac PE.                \tag{2}
\]

Fix

\[
 \theta<201,\qquad \eta>\frac3{201-\theta}.             \tag{3}
\]

There is a nonzero $W\in C_c^\infty(\mathbb R^3;\mathbb R^3)$ with
$\nabla\cdot W=0$ and constants $c,\rho,\delta>0$ with the following
property. Fix $\nu,\lambda _1>0$, a finite $C_0\geq0$, and one real-valued
functional $Z$ on smooth mean-zero divergence-free fields on
$\mathbb T_{2\pi}^3$. Assume that for some $R_*>0$,

\[
 M_Z(R_*):=
 \sup_{\substack{w\in C^\infty(\mathbb T_{2\pi}^3),\ \nabla\cdot w=0,
                         \ \int w=0\\
                  \|w\|_2\leq R_*}}
 |Z(w)|<\infty.                                           \tag{4}
\]

Then for every sufficiently large positive integer $n$ there is a classical
solution $u_n$ of (1) on

\[
 0\leq t\leq T_n:=\frac{c}{\nu n^2}                      \tag{5}
\]

such that

\[
 \sup_{0\leq t\leq T_n}\|u_n(t)\|_2^2
 \leq\frac{\nu^2\eta^2}{n}\|W\|_{L^2(\mathbb R^3)}^2
 \longrightarrow0,                                      \tag{6}
\]

\[
 r(u_n(t))\geq\nu\eta n^2\rho>0,                         \tag{7}
\]

and

\[
\begin{split}
 &\int_0^{T_n}
 \left(\mathcal Q_\nu(u_n)-\theta r_+(u_n)^2
       -C_0\nu^2\lambda _1^2\right)dt\\
 &\qquad\geq c\nu\eta^2\delta n^2
       -\frac{C_0c\nu\lambda _1^2}{n^2}
 >2M_Z(R_*).                                             \tag{8}
\end{split}
\]

Consequently neither endpoint orientation makes

\[
 \int_0^T
 \left(\mathcal Q_\nu(u)-\theta r_+(u)^2
       -C_0\nu^2\lambda _1^2\right)dt
 \leq\pm[Z(u(T))-Z(u(0))]                               \tag{9}
\]

valid for every classical periodic Navier--Stokes trajectory. This excludes,
inside the dangerous region $r>0$, every fixed endpoint storage uniformly
bounded on one whole $L^2$ neighborhood of zero. In particular it includes
every quadratic storage locally bounded on an $L^2$ ball, including
$Z_\alpha(u)=\alpha K(u)$.

The theorem does not cover a functional unbounded on every $L^2$ neighborhood
of zero, including general derivative- or frequency-sensitive storage. It
does not cover an $n$-dependent functional, a history term, $\theta\geq201$,
a fixed positive physical horizon, or any continuation conclusion. It proves
neither global regularity nor finite-time blowup and does not solve a Clay
case.

## 1. Strict authenticated periodic source

Let $v$ be the authenticated connected rank-three Fourier polynomial in the
sealed pressure--Riccati packets. With $V_0=(2\pi)^3$, its exact normalized
values are

\[
 \frac{K(v)}{V_0}=12,\quad
 \frac{E(v)}{V_0}=18,\quad
 \frac{P(v)}{V_0}=60,\quad
 \frac{R(v)}{V_0}=4,                                    \tag{10}
\]

\[
 \frac{Q_p(v)}{V_0}=\frac{536}{3},\qquad
 \frac{Q_\nu(v)}{V_0}=-16.                              \tag{11}
\]

For fields on either a torus or $\mathbb R^3$, put

\[
 H(U)=\frac{Q_p(U)}{E(U)},\qquad
 G(U)=\frac{Q_\nu(U)}{E(U)}
       +r(U)\frac{P(U)}{E(U)},                            \tag{12}
\]

\[
 F_{\theta,\eta}(U)
 =H(U)-\theta r(U)^2+\frac1\eta G(U).                    \tag{13}
\]

Equations (10)--(13) give

\[
 r(v)=\frac29,\qquad H(v)=\frac{268}{27},\qquad
 G(v)=-\frac4{27},                                      \tag{14}
\]

\[
 F_{\theta,\eta}(v)
 =\frac4{81}\left(201-\theta-\frac3\eta\right)>0.      \tag{15}
\]

The strict signs in (14)--(15), rather than equality or a numerical
near-zero, are what make the localization below possible.

## 2. Periodic-to-compact localization lemma

### Lemma 1

For the fixed parameters in (3), there is a compactly supported smooth
divergence-free Euclidean field $W$ satisfying

\[
 E(W)>0,\qquad r(W)>0,\qquad F_{\theta,\eta}^{\mathbb R^3}(W)>0. \tag{16}
\]

### Proof

Because $v$ is a mean-zero divergence-free trigonometric polynomial, it has a
smooth periodic mean-zero vector potential $A$ with

\[
 \nabla\times A=v.                                      \tag{17}
\]

For positive integers $m$, let

\[
 Q_m=(-\pi m,\pi m)^3,\qquad h_m=m^{1/2}.                \tag{18}
\]

Choose $\chi_m\in C_c^\infty(\mathbb R^3)$ equal to one on $Q_m$, supported
in its $h_m$-neighborhood, and with
$\|D^j\chi_m\|_\infty\leq C_jh_m^{-j}$. Define

\[
 W_m=\nabla\times(\chi_m A).                             \tag{19}
\]

Then $W_m$ is smooth, compactly supported, divergence-free, and equals $v$ on
$Q_m$. Its transition region has volume

\[
 O(m^2h_m+h_m^3)=O(m^{5/2})=o(m^3).                      \tag{20}
\]

All derivatives through the order used by $K,E,P,R,Q_\nu$ are uniformly
bounded in that transition region. Since $Q_m$ contains exactly $m^3$
period cells, every local polynomial observable $I$ among
$K,E,P,R,Q_\nu$ obeys

\[
 \frac{I(W_m)}{|Q_m|}
 \longrightarrow\frac{I(v)}{V_0}.                       \tag{21}
\]

It remains to justify (21) for the nonlocal pressure part of $Q_p$.
The following elementary multiplier localization is the required point.

### Lemma 2: Følner multiplier localization

Let $f,g$ be smooth $2\pi$-periodic scalar, vector, or tensor fields, with
zero cell mean for $g$. Let $T_{\mathbb R^3}$ be an $L^2$-bounded Fourier
multiplier whose symbol $M(\xi)$ is continuous away from the origin, and let
$T_{\mathbb T^3}$ use the same symbol at nonzero integer modes. Then

\[
 \frac1{|Q_m|}
 \langle\mathbf1_{Q_m}f,
 T_{\mathbb R^3}(\mathbf1_{Q_m}g)\rangle_{\mathbb R^3}
 \longrightarrow
 \frac1{V_0}\langle f,T_{\mathbb T^3}g\rangle_{\mathbb T^3}. \tag{22}
\]

To prove it, first take single Fourier modes. The normalized Fourier energy
measure of $\mathbf1_{Q_m}$ converges weakly to a point mass at zero. Hence,
for every nonzero lattice vector $\ell$,

\[
 \frac{
 \|T_{\mathbb R^3}(\mathbf1_{Q_m}e^{i\ell\cdot x})
   -M(\ell)\mathbf1_{Q_m}e^{i\ell\cdot x}\|_2}
 {|Q_m|^{1/2}}
 \longrightarrow0,                                     \tag{23}
\]

by boundedness of $M$ and continuity at $\ell$. The normalized inner product
of two cut-off lattice modes is exactly zero unless their frequencies sum to
zero, because $Q_m$ is a union of complete period cells. This proves (22) for
trigonometric polynomials. Smooth Fourier truncation, the $L^2$ multiplier
bound, and uniform convergence of the smooth factors give (22) in general.
The zero-mean hypothesis prevents evaluation of the possibly discontinuous
degree-zero symbol at the origin.

For a divergence-free field $U$, define its pressure-Poisson source by

\[
 q(U)=\partial_iU_j\,\partial_jU_i,\qquad
 -\Delta p_U=q(U).                                      \tag{24}
\]

Integration by parts gives

\[
 \int q(U)=0                                             \tag{25}
\]

for both compactly supported and periodic $U$. The pressure Hessian is the
bounded degree-zero multiplier
$T=\operatorname{Hess}(-\Delta)^{-1}$ applied to $q(U)$.

Let $q_m=q(W_m)$ and let
$B_m$ denote the transition shell in (20). Since $W_m=v$ in $Q_m$ and
vanishes outside $Q_m\cup B_m$,

\[
 \|q_m-\mathbf1_{Q_m}q(v)\|_2=o(m^{3/2}),                \tag{26}
\]

and, with $\Omega_m=\nabla\times W_m$ and
$\omega=\nabla\times v$,

\[
 \|\Omega_m\otimes\Omega_m
   -\mathbf1_{Q_m}\omega\otimes\omega\|_2=o(m^{3/2}).  \tag{27}
\]

The $L^2$ multiplier bound shows that replacing either factor in the pressure
pairing by its cut-off periodic counterpart costs $o(m^3)$. Apply Lemma 2
with $f=\omega\otimes\omega$, $g=q(v)$, and the pressure-Hessian multiplier.
Together with the local $S^2$ part, this proves

\[
 \frac{Q_p^{\mathbb R^3}(W_m)}{|Q_m|}
 \longrightarrow\frac{Q_p^{\mathbb T^3}(v)}{V_0}.       \tag{28}
\]

Equations (21) and (28) imply convergence of $r,H,G,F_{\theta,\eta}$ because
the limiting enstrophy is positive. By (14)--(15), a sufficiently large
finite $m$ gives (16). Freeze one such $m$ and set $W=W_m$. This order is
essential: $W$ is fixed before the frequency parameter introduced below.
Finally, every compactly supported divergence-free field has zero integral,
since

\[
 \int W_j=\int\partial_i(x_jW_i)=0.                       \tag{29}
\]

This completes the proof of Lemma 1.

## 3. Fixed compact packet on expanding tori

Let

\[
 \mathbb T_n^3:=\mathbb R^3/(2\pi n\mathbb Z^3).         \tag{30}
\]

For all large $n$, one copy of $W$ fits inside a fundamental cell. Denote its
smooth periodization by $W^{(n)}$. Local integrals of $W^{(n)}$ agree exactly
with their Euclidean counterparts. The pressure term converges as well.

### Lemma 3: expanding-torus pressure convergence

For the fixed compact field $W$,

\[
 \operatorname{Hess}p_{\mathbb T_n}(W^{(n)})
 \longrightarrow
 \operatorname{Hess}p_{\mathbb R^3}(W)                  \tag{31}
\]

uniformly on the fixed support of $W$. Consequently

\[
 Q_p^{\mathbb T_n}(W^{(n)})\longrightarrow
 Q_p^{\mathbb R^3}(W),\qquad
 F_{\theta,\eta}^{\mathbb T_n}(W^{(n)})\longrightarrow
 F_{\theta,\eta}^{\mathbb R^3}(W).                     \tag{32}
\]

Indeed, $q(W)$ is smooth, compactly supported, and has zero integral by
(25). Its Euclidean Fourier transform therefore satisfies
$\widehat q(0)=0$ and $\widehat q(\xi)=O(|\xi|)$ near zero. The product of
$\widehat q$ with the bounded pressure-Hessian symbol is continuous at zero
when assigned value zero and decays rapidly at infinity. The Fourier series
for the left side of (31) is the mesh-$1/n$ Riemann sum for the Euclidean
Fourier integral on the right. It converges uniformly on compact sets.
Pairing with the compactly supported smooth vorticity tensor proves (32).

For each sufficiently large $n$, solve on $\mathbb T_n^3$

\[
 \partial_sV_n=\Delta V_n+\eta N_n(V_n),\qquad
 V_n(0)=W^{(n)},                                         \tag{33}
\]

where $N_n$ uses the Leray projection on $\mathbb T_n^3$.

### Lemma 4: uniform local dangerous interval

There are $n_1$ and $c,\rho,\delta>0$, depending only on
$W,\theta,\eta$, such that for every $n\geq n_1$, (33) has a unique $H^5$
strong solution on $[0,c]$ and

\[
 r(V_n(s))\geq\rho,\qquad
 F_{\theta,\eta}(V_n(s))\geq\delta
 \quad(0\leq s\leq c).                                 \tag{34}
\]

The raw inhomogeneous $H^5$ norm of $W^{(n)}$ is independent of $n$ once its
support fits. Inhomogeneous Sobolev algebra and embedding constants on tori of
side at least $2\pi$ can be chosen independently of the side length, by a
unit-cube partition with bounded overlap. The Leray and pressure-Hessian
multipliers have uniform $L^2$ norm. Standard $H^5$ energy estimates for
(33) therefore give one common existence interval and one common $H^5$
bound. They also give

\[
 \sup_{n\geq n_1}\|V_n(s)-W^{(n)}\|_{H^3}\longrightarrow0
 \quad(s\downarrow0).                                   \tag{35}
\]

The observables $r,H,G,F$ are locally continuous in $H^3$ wherever $E>0$,
with constants uniform in the torus size: $H^2$ is an algebra, the pressure
Hessian is a zero-order multiplier on the quadratic pressure source, and the
highest terms in $Q_\nu$ pair three derivatives in $L^2$ with first
derivatives in $L^\infty$. Equations (16), (32), and (35) now give (34) after
increasing $n_1$ and decreasing $c$.

## 4. Exact localized covariance

Fix a point $x_0$ in the fixed torus. The map

\[
 x\longmapsto y=n(x-x_0)                                \tag{36}
\]

is a diffeomorphism from $\mathbb T_{2\pi}^3$ onto
$\mathbb T_n^3$, with Jacobian $n^3$. Put

\[
 b_n=\nu\eta n,\qquad
 u_n(t,x)=b_nV_n(\nu n^2t,n(x-x_0)).                     \tag{37}
\]

The Fourier modes on $\mathbb T_n^3$ have wavevectors $k/n$; after (36) they
become the integer modes $k$ on the fixed torus. Thus the Leray symbols agree.
Direct substitution in (33) gives

\[
 \partial_tu_n=\nu\Delta u_n+N(u_n).                    \tag{38}
\]

This is an exact same-viscosity Navier--Stokes trajectory, not an asymptotic
solution. It differs from the preceding global-cover family because its
source and target tori have different sizes.

For $U$ on $\mathbb T_n^3$, the Jacobian in (36) gives

\[
\begin{array}{c|c}
\text{observable}&\text{value on }b_nU(n(x-x_0))\\ \hline
K&b_n^2n^{-3}K(U)\\
E&b_n^2n^{-1}E(U)\\
P&b_n^2nP(U)\\
R&b_n^3R(U)\\
r&b_nn\,r(U)\\
Q_p&b_n^4nQ_p(U)\\
Q_\nu&b_n^3n^2Q_\nu(U).
\end{array}                                               \tag{39}
\]

The pressure row follows from the same zero-order Leray symbol and the
quadratic pressure scaling. Equations (2), (12)--(13), and (39) imply, while
$r(U)>0$,

\[
 \mathcal Q_\nu(u_n)-\theta r_+(u_n)^2
 =b_n^2n^2F_{\theta,\eta}(U)
 =\nu^2\eta^2n^4F_{\theta,\eta}(U).                      \tag{40}
\]

With $U=V_n(s)$ and $s=\nu n^2t$, Lemma 4 gives (7) and

\[
\begin{split}
 &\int_0^{T_n}
 \left(\mathcal Q_\nu(u_n)-\theta r_+(u_n)^2
       -C_0\nu^2\lambda _1^2\right)dt\\
 &\quad\geq c\nu\eta^2\delta n^2
       -\frac{C_0c\nu\lambda _1^2}{n^2}.                \tag{41}
\end{split}
\]

The energy identity for (33) and the first row of (39) give

\[
 \|u_n(t)\|_2^2
 \leq b_n^2n^{-3}\|W\|_2^2
 =\frac{\nu^2\eta^2}{n}\|W\|_2^2=:R_n^2,               \tag{42}
\]

which is (6). This is the decisive change from the global fixed-torus cover:
the compact packet occupies only an $n^{-3}$ fraction of the physical box.

Choose $n$ so large that

\[
 \frac{\nu^2\eta^2}{n}\|W\|_2^2\leq R_*^2.              \tag{43}
\]

Both endpoint states then lie in the ball in (4), and

\[
 |Z(u_n(T_n))-Z(u_n(0))|\leq2M_Z(R_*).                   \tag{44}
\]

The right side is fixed, whereas (41) tends to positive infinity like $n^2$.
Equations (41)--(44) prove (8) and refute both signs in (9).

## 5. Genuine-three-dimensional and truth boundary

The source $W$ is nonzero and compactly supported. A nonzero field on
$\mathbb R^3$ invariant under translation along any nonzero direction cannot
have compact support. Thus $W$ is not a two-dimensional or 2D3C field after
any rotation. For sufficiently large expanding tori, its one-copy
periodization does not belong to any such invariant subclass, and the
diffeomorphism (36) preserves that fact. The counterfamily is genuinely
three-dimensional.

The result is nevertheless a local route elimination. Its physical horizons
shrink like $n^{-2}$, its high Sobolev norms diverge, and it supplies no bound
on a continuation norm. Storage unbounded on every $L^2$ ball can still see
the concentrating derivatives, and histories do not reduce to endpoint
differences. Nothing here decides global smoothness or blowup.

Claim: for every $\theta<201$, no fixed endpoint storage uniformly bounded on
one whole $L^2$ neighborhood of zero repairs the dangerous-region
pressure--Riccati estimate.

Status: analytic theorem with a machine-replayed source and covariance. The
compact witness and common local interval are existential, not numerically
enclosed.

Applies to Clay case: none.

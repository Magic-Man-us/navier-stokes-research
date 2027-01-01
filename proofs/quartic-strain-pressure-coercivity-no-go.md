# Exact no-go for universal instantaneous quartic strain coercivity

## Statement and scope

On \(\mathbb T^3=(\mathbb R/2\pi\mathbb Z)^3\), let
\(G=\nabla v\), \(S=(G+G^T)/2\), and \(\Omega=(G-G^T)/2\). Define

\[
 F_4(v)=\frac14\int_{\mathbb T^3}|S|^4,
\]
\[
 N_4(v)=-\int_{\mathbb T^3}|S|^2S:
   \left(S^2+\Omega^2+\operatorname{Hess}_{\rm dev}p\right),
\]
\[
 D_4(v)=\int_{\mathbb T^3}\left(
   |S|^2|\nabla S|^2+2\sum_{j=1}^3(S:\partial_jS)^2
 \right).
\]

Here \(N_4\) is the total Euler strain production: it includes the \(S^2\),
\(\Omega^2\), and deviatoric pressure-Hessian terms. It is not the pressure
contribution alone.

There is a smooth real mean-zero divergence-free trigonometric polynomial \(v\)
whose interaction graph on conjugate mode-pairs is connected and whose Fourier
support has lattice rank three, for which

\[
 \frac{N_4(v)}{(2\pi)^3}=\frac{2038}{15},\qquad
 \frac{D_4(v)}{(2\pi)^3}=774.
\]

Consequently, for every finite \(C\geq0\) and \(\nu>0\), every

\[
 a>C\nu\frac{5805}{1019}
\]

violates \(N_4(av)\leq C\nu D_4(av)\). This refutes only universal
instantaneous quartic dissipation domination, and therefore the route that
would make \(F_4\) a global Lyapunov functional by that domination. It does not
refute all pressure-Hessian depletion or trajectory-dependent estimates.

## Exact field

Use \(v(x)=\sum_k\widehat v(k)e^{ik\cdot x}\), prescribe the five positive
modes below, and set \(\widehat v(-k)=\overline{\widehat v(k)}\):

| \(k\) | \(\widehat v(k)\) |
|---|---|
| \((1,0,0)\) | \((0,-1,-1)\) |
| \((0,1,0)\) | \((-1,0,-1)\) |
| \((0,0,1)\) | \((-1,-1,0)\) |
| \((1,1,0)\) | \((-1,1,-1)\) |
| \((1,0,1)\) | \((-i,-i,i)\) |

This is the sign reversal \(v=-u\) of the initially searched field. Each listed
coefficient is exactly transverse to its mode; in particular the last two
dot products are \(-1+1=0\) and \(-i+i=0\). Hermitian completion proves
reality, omission of zero proves mean zero, and finite support proves
smoothness. The modes \(e_1,e_2,e_3\) have determinant one. The active triads

\[
 e_1+e_2-(1,1,0)=0,
 \qquad e_1+e_3-(1,0,1)=0
\]

share \(e_1\). After identifying each conjugate pair \(\{k,-k\}\) as one
vertex, these triads connect all five pair-vertices. The raw signed triad
hypergraph has conjugate components; no stronger signed-connectivity claim is
made. These are genuine projected Euler interactions, not only wavevector
relations: exact convolution gives

\[
 \widehat{-P[(v\cdot\nabla)v]}(1,1,0)=(0,0,-2i),\qquad
 \widehat{-P[(v\cdot\nabla)v]}(1,0,1)=(0,-2i,0).
\]

The support has lattice rank three.

## Quartic identity

For true incompressible Navier--Stokes,

\[
 D_tS=-(S^2+\Omega^2)-\operatorname{Hess}p+\nu\Delta S,
 \qquad \Delta p=-\operatorname{tr}(G^2).
\]

Multiplication by \(|S|^2S\) and integration gives no transport term because
\(\nabla\cdot v=0\). Since \(\operatorname{tr}S=0\), the scalar-trace part of
the pressure Hessian also vanishes pointwise. Integration by parts gives

\[
 \int |S|^2S:\Delta S
 =-\int\left(|S|^2|\nabla S|^2
        +2\sum_j(S:\partial_jS)^2\right).
\]

Thus the exact identity is

\[
 \boxed{\frac{d}{dt}F_4(v(t))=N_4(v(t))-\nu D_4(v(t)).}
\]

## Independent exact reconstruction

The certificate uses only `Fraction` pairs \((q_r,q_i)\) for Gaussian
rationals and complete sparse Fourier convolution. It never invokes floating
point arithmetic or SymPy.

The pressure route constructs \(G,S,\Omega\), the full convolution
\(-\operatorname{tr}(G^2)\), and for every nonzero output mode \(k\),

\[
 \widehat{\operatorname{Hess}_{\rm dev}p}_{ij}(k)
 =\left(\frac{k_ik_j}{|k|^2}-\frac{\delta_{ij}}3\right)
   \widehat{\Delta p}(k).
\]

The pressure source has zero Fourier mode exactly zero, every Gaussian-rational
trace of the deviatoric Hessian is exactly zero, and direct convolution yields
\(N_4/(2\pi)^3=2038/15\) and \(D_4/(2\pi)^3=774\).

Two separately assembled routes check the result. First, the code constructs
the Eulerian derivative

\[
 v_t=-P[(v\cdot\nabla)v]
\]

and differentiates \(F_4\) directly, obtaining \(2038/15\). Second, it uses
\(v_t=\Delta v\), differentiates \(F_4\) directly, and obtains \(-774\).
These agree with the pressure identity and the integration-by-parts diffusion
term without reusing either final contraction.

## Scaling no-go

The exact reconstructions at \(-v\) and \(2v\) give

\[
 N_4(-v)=-N_4(v),\quad D_4(-v)=D_4(v),
\]
\[
 N_4(2v)=2^5N_4(v),\quad D_4(2v)=2^4D_4(v).
\]

Homogeneity therefore gives \(N_4(av)=a^5N_4(v)\) and
\(D_4(av)=a^4D_4(v)\). Since

\[
 \frac{D_4(v)}{N_4(v)}=\frac{774}{2038/15}=\frac{5805}{1019},
\]

the claimed coercivity bound is equivalent to
\(a\leq C\nu(5805/1019)\) on this ray and fails above it. For each
\(a>0\), let \(u^{(a)}(t)\) be the local smooth Navier--Stokes solution with
\(u^{(a)}(0)=av\). Then

\[
 \left.\frac{d}{dt}F_4(u^{(a)}(t))\right|_{t=0}
 =N_4(av)-\nu D_4(av)>0
 \quad\text{whenever}\quad
 a>\nu\frac{5805}{1019}.
\]

This does not scale a pre-existing solution trajectory; fixed-viscosity
Navier--Stokes solutions do not obey that amplitude scaling.

## Tao filter and truth boundary

The displayed identity uses the local material strain equation and the exact
Navier--Stokes pressure Poisson source. The packet does not assert that this
structure persists for Tao's averaged Euler bilinear operators, and it does
not certify an absolute-value or operator-norm replacement. The universal
statewise coercivity candidate already fails for true Navier--Stokes, before
such a negative-oracle test could help it.

The surviving target is a trajectory-dependent signed pressure-alignment
estimate that exploits true Navier--Stokes structure and is separately checked
against the averaged-equation oracle. This finite-mode instantaneous
counterexample is not a continuation theorem, not a proof or disproof of all
pressure depletion, and carries no Clay conclusion.

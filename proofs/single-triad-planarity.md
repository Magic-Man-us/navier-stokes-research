# Single-triad planarity

Let $k,p,q\in\mathbb Z^3$ satisfy

\[
k+p+q=0.
\]

Let the real, divergence-free initial velocity have Fourier support contained in
$S=\{\pm k,\pm p,\pm q\}$. Zero modes and repeated modes are allowed.

## Theorem

The additive subgroup

\[
\Gamma=\operatorname{span}_{\mathbb Z}\{k,p,q\}
       =\operatorname{span}_{\mathbb Z}\{k,p\}
\]

has integer lattice rank at most two. There is a nonzero primitive
$n\in\mathbb Z^3$ such that $n\cdot m=0$ for every $m\in\Gamma$.
The continuum Navier--Stokes evolution from this datum remains supported in
$\Gamma$, is a rotated 2D3C flow, and is globally regular for positive
viscosity.

## Proof

The identity $q=-k-p$ gives the rank bound. If the rank is two, divide
$k\times p$, or the cross product of any independent pair, by the greatest
common divisor of its components. The result is a primitive common integer
normal. In rank one there are infinitely many common normals; one primitive
normal can be obtained from any nonzero generator. In rank zero every nonzero
integer vector is a common normal.

Set

\[
X_\Gamma=\{u:\operatorname{supp}\widehat u\subseteq\Gamma\}.
\]

The heat semigroup, derivatives, and Leray projection preserve each Fourier
index. The quadratic term at index $m$ is a sum over $a+b=m$. Since
$\Gamma$ is an additive subgroup, $a,b\in\Gamma$ implies
$a+b\in\Gamma$. Thus $X_\Gamma$ is invariant under the continuum equation.
Local strong-solution uniqueness identifies the solution constructed in this
invariant subspace with the ambient three-dimensional solution while it exists.

For every $m\in\Gamma$, $n\cdot m=0$, so

\[
(n\cdot\nabla)u=0.
\]

An arbitrary Euclidean rotation need not preserve the standard integer torus, so the reduction is
most cleanly stated on the quotient determined by the lattice. Define

\[
K_\Gamma=\{x\in\mathbb T_L^3:
e^{2\pi i m\cdot x/L}=1\text{ for every }m\in\Gamma\},
\qquad Q_\Gamma=\mathbb T_L^3/K_\Gamma.
\]

The compact flat torus $Q_\Gamma$ has dimension equal to the rank of $\Gamma$ and character
lattice $\Gamma$. A smooth field has Fourier support in $\Gamma$ exactly when it is pulled back
from $Q_\Gamma$. If $\Gamma$ is not primitive, its saturation

\[
\Gamma_{\rm sat}=(\operatorname{span}_{\mathbb R}\Gamma)\cap\mathbb Z^3
\]

contains it with finite index; the corresponding finite extra periodicity is already incorporated
in $Q_\Gamma$.

When the rank is two, let $P=\operatorname{span}_{\mathbb R}\Gamma$ and decompose the velocity as
$u=v+w n/|n|$, with $v$ tangent to $P$. Directional invariance makes every derivative tangential,
so the equations on $Q_\Gamma$ become

\[
\partial_t v+v\cdot\nabla v=-\nabla P+\nu\Delta v,
\qquad \nabla\cdot v=0,
\]

\[
\partial_t w+v\cdot\nabla w=\nu\Delta w.
\]

The first system is two-dimensional incompressible Navier--Stokes on a compact flat two-torus. Its
enstrophy estimate gives global regularity. The normal component is then a linear
advected-diffused scalar with smooth drift, so it remains smooth globally. Lifting this reduced
solution and invoking local strong uniqueness extends the ambient solution for all time without
assuming the desired three-dimensional continuation in advance.

For rank one, write the field as $u=c+a(s,t)$ along a one-dimensional quotient coordinate. The
nonconstant divergence-free coefficients are perpendicular to that coordinate, and the
longitudinal component of $c$ produces only constant advection. Thus $a$ solves a linear heat
equation with constant advection, which a Galilean translation removes. Rank-zero data are
spatially constant; with a zero-mean condition they vanish. These cases include closed triples
containing zero modes, repeated modes, or an opposite pair.

## Exact scope

The support need not remain the original six signed modes. Nonlinear
convolution can generate any mode in $\Gamma$. The theorem does not apply to
a union of triads whose generated lattice has rank three, and it does not prove
global regularity for general three-dimensional data. Having $k_z\ne0$ does
not establish genuine three-dimensionality: a rotated rank-two lattice can
have nonzero third coordinate in every generating mode. The invariant-subgroup
argument concerns continuum convolution, not aliasing or truncation on a fixed
pseudospectral grid.

The exact rank, primitive normal, and closure checks are implemented in
[lattice.py](../src/ns_persistence/lattice.py).

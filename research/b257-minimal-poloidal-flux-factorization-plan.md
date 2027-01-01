# B257 minimal poloidal flux-factorization plan

## Purpose

At the fixed spectral value `lambda=5/2`, B256 proves that the B233/B255
centered response can enter a stationary state only if a nonzero-`x`
remainder supplies

\[
 -\partial_z\Pi_{x,y}(w_1w_3)
 =\frac{3\beta}{2}(\cos z+\cos2z).
\]

B257 reverses the previous response-first workflow. It first constructs the
smallest finite real divergence-free support that realizes this correlation,
then enumerates its complete quadratic output before any closure attempt.

The packet is algebraic and exact. It does not run a PDE solver or claim a
stationary state. For state-dependent `lambda(v)`, the complete source also
contains the B256 term `-beta(lambda(v)-5/2)G`; B257 does not construct or
cancel that term.

## Wronskian design principle

For real periodic profiles `a(z)` and `b(z)`, put

\[
 \psi(x,z)=a(z)\cos x+b(z)\sin x,
 \qquad
 w=(\partial_z\psi,0,-\partial_x\psi).
\]

Then `w` is real and divergence-free, and direct `x` averaging gives

\[
 \Pi_x(w_1w_3)=\frac12(ab'-a'b).
\]

This shows that the B256 condition is a finite algebraic factorization
problem, not an inverse-PDE problem. A constant `a` and one antiderivative of
the target already give a ten-mode construction. B257 compresses it to six
signed modes.

## Six-mode candidate

Fix

\[
 \beta=10^{-8},
 \qquad
 A^2=\frac{27\beta}{16},
 \qquad
 A=\frac{3\sqrt3}{40000}>0,
\]

and define

\[
 \psi=A\left[
 2\cos x-\frac13\cos(x+z)+\sin(x+z)
 +\frac29\sin(x+2z)
 \right],
 \qquad
 w=(\partial_z\psi,0,-\partial_x\psi).
\]

Equivalently, the three positive Fourier representatives are

\[
 \phi_0=A,
 \qquad
 \phi_1=A\left(-\frac16-\frac i2\right),
 \qquad
 \phi_2=-\frac{iA}{9},
\]

at `(xi,eta,m)=(1,0,0),(1,0,1),(1,0,2)`, with conjugates at the negative
modes. At `k_m=(1,0,m)`,

\[
 \widehat w(k_m)=(im\phi_m,0,-i\phi_m).
\]

Every coefficient is perpendicular to its wavevector. The field is real,
mean-zero, `y`-independent, and has `Pi_x w=0`.

## Exact target correlation

If `F=Pi_(x,y)(w_1w_3)`, then for every vertical frequency `d`,

\[
 \widehat F(d)
 =-\sum_{m-n=d}(m+n)\phi_m\overline{\phi_n}.
\]

The candidate gives

\[
 \widehat F(0)=-\frac{49\beta}{48},
 \qquad
 \widehat F(1)=\frac{3i\beta}{4},
 \qquad
 \widehat F(2)=\frac{3i\beta}{8},
\]

with the negative coefficients fixed by conjugacy. Therefore

\[
 F(z)=-\frac{49\beta}{48}
 -\frac{3\beta}{2}\sin z
 -\frac{3\beta}{4}\sin2z,
\]

and hence

\[
 -\partial_zF
 =\frac{3\beta}{2}(\cos z+\cos2z)
 =\beta D_0f.
\]

The constant flux is harmless because only its derivative enters the
projected equation.

## Complete quadratic output

Use

\[
 N_{\rm raw}(w)=-(w\mathbin\cdot\nabla)w,
 \qquad
 N(w)=P N_{\rm raw}(w).
\]

The positive-representative table below is divided by `beta`; all negative
representatives are complex conjugates.

| mode `K` | `N_raw(K)/beta` | `N(K)/beta` |
|---|---|---|
| `(0,0,1)` | `(3/4,0,-13/8+3i/8)` | `(3/4,0,0)` |
| `(0,0,2)` | `(3/4,0,-3/4)` | `(3/4,0,0)` |
| `(2,0,1)` | `((-27+9i)/32,0,0)` | `((-27+9i)/160,0,(27-9i)/80)` |
| `(2,0,2)` | `(-3/4,0,0)` | `(-3/8,0,3/8)` |
| `(2,0,3)` | `((1+3i)/32,0,0)` | `((9+27i)/416,0,-(3+9i)/208)` |

There is no `(0,0,0)`, `(2,0,0)`, or `(2,0,4)` output. Leray kills the
zero-horizontal vertical coefficients and leaves exactly

\[
 \widehat N(0,0,\pm1)
 =\widehat N(0,0,\pm2)
 =\frac{3\beta}{4}e_1.
\]

Thus the desired B255 source is produced exactly. The complete collateral
projected support is

\[
 (2,0,1),(2,0,2),(2,0,3)
\]

and its three conjugate modes.

## Support minimality

For any finite real field with `Pi_x w=0`, choose from each reality pair the
unique representative with `xi>0`, then group those representatives by their
horizontal wavevector. A fully horizontal mean product can only pair a group
with its reality partner. Its nonzero vertical frequencies therefore lie in
the within-group difference sets of vertical levels.

One positive representative produces no nonzero difference. Two positive
representatives produce at most one positive difference magnitude: they
either lie in different horizontal groups and do not pair, or lie in one
group and have one vertical separation. Since the target has two distinct
positive frequencies, one and two, at least three positive representatives
are necessary. Reality doubles them. The six signed modes above attain this
lower bound.

This minimality is for finite real Fourier support satisfying `Pi_x w=0`,
independently of divergence-freeness. It does not assert minimal Sobolev norm,
energy, collateral amplitude, or closure complexity.

## Boundary and next gate

B208 proves that the smooth kernel of `DN(f e1)` has no nonzero streamwise
Fourier block. Here the failure is visible in one exact mode. At
`K=(1,0,4)`, the unique interaction of the candidate level `m=2` with the
base level `r=2` gives

\[
 \widehat{DN(f e_1)w}(1,0,4)
 =\frac{iA}{306}(-4,0,1)
 =\frac{i\sqrt3}{4080000}(-4,0,1)\ne0.
\]

The self-interaction has no `xi=1` output, and `f e1+w` itself has no
`(1,0,4)` coefficient. Hence neither `N(w)` nor
`beta(L-lambda)(f e1+w)` can cancel this witness: the bare field `f e1+w` is
not stationary for any scalar `lambda`. This does not exclude cancellation
after adjoining further fields. The six collateral `xi=+-2` modes also
require responses whose cross-interactions may start a larger cascade.

B258 must test linear compatibility before adding a correction: compute the
exact `DN(f e1)w` ledger and compare its `O(sqrt(beta))` residual with all
available `O(beta)` terms. If a near-kernel or compensating field is proposed,
its complete quadratic cross-support must be frozen before a Newton or inverse
calculation.

## Frozen gates

- exact six-mode reality and divergence identities;
- exact flux coefficients at vertical frequencies zero, one, and two;
- exact fixed-`lambda=5/2` equality
  `-d_z Pi_(x,y)(w1*w3)=beta D_0f`;
- exact raw and Leray-projected convolution table;
- exact absence of every unlisted self-interaction mode;
- exact six-signed-mode support lower bound;
- exact nonzero `(1,0,4)` linearized witness and bare-candidate no-go;
- every stationary-system, root, trajectory, regularity, Clay, and novelty
  field false.

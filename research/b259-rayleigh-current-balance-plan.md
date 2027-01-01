# B259 Rayleigh current-balance plan

Status: certified; ansatz-scoped.

Applies to Clay case: none.

## Purpose

B258 proves that a three-level `xi=1` factorizer cannot suppress its
flux-normalized absolute linear edge by vertical translation. It does not
address growing tails or critical layers. B259 stops guessing Fourier
carriers and derives the exact physical-space current identity for one
horizontal zero-`e2` poloidal block of the actual stationary equation

\[
 F(v,\beta)=N(v)-\beta(L-\lambda(v))v,
 \qquad L=-\Delta,
 \qquad N(v)=-P((v\cdot\nabla)v).
\]

The load-bearing gate is the relative factor `i/a` between the Euler and
viscous terms. A sign or missing imaginary unit here would create a false
no-go theorem.

## Convention and exact block

For a nonzero integer `a`, use the repository's real-completion convention

\[
 \psi=\phi(z)e^{iax}+\overline{\phi(z)}e^{-iax},
 \qquad
 w=(\psi_z,0,-\psi_x),
\]

and put

\[
 D_a=\partial_z^2-a^2,
 \qquad
 R_a\phi=fD_a\phi-f''\phi.
\]

For `v=f(z)e1+w`, the positive `a` block of `F=0` is exactly

\[
 \boxed{
 iaR_a\phi=\beta(D_a+\lambda(v))D_a\phi.
 }
\]

The operator `(D_a+lambda)D_a` has real coefficients because `L=-Delta` and
`lambda(v)` is real. Equivalently,

\[
 R_a\phi=-\frac{i\beta}{a}(D_a+\lambda)D_a\phi.
\]

Horizontal orthogonality gives `D lambda(f e1)[w]=0`. The nonlinear spectral
correction has no linear term and is `O(||w||^2)`; its exact quotient is
frozen in the proof and stays as the scalar `lambda(v)` in every active
block.

## Current and stress

Define

\[
 J=\operatorname{Im}(\phi'\overline\phi).
\]

The Hermitian pair, not a single complex block and not the
`Re(phi e^(iax))` convention, gives

\[
 \Pi_x(w_1w_3)=-2aJ,
 \qquad
 (\Pi_xN(w))_1=2aJ'.
\]

Since the coefficients of `R_a` are real,

\[
 \operatorname{Im}(R_a\phi\,\overline\phi)=fJ'.
\]

The exact horizontal-mean equation is

\[
 2aJ'=\beta(-f''-\lambda f).
\]

Combining the block and mean equations for `beta!=0` without dividing by `f`
gives the beta-cancelled pointwise constraint

\[
 \boxed{
 2\operatorname{Re}\left(
 (D_a+\lambda)D_a\phi\,\overline\phi
 \right)
 =f(f''+\lambda f).
 }
\]

For the translated B255 base `f=-cos(z)+cos(2z)`, `lambda_0=5/2` and
`g_0=-f''-lambda_0 f=G_lambda0 f`, where
`G_lambda0=-partial_z^2-lambda_0` is a base-source operator distinct from
`D_a`. With
`delta_lambda=lambda(v)-lambda_0`, the mean source is

\[
 2aJ'=\beta(g_0-\delta_\lambda f),
\]

and the pointwise right side is `-f*g_0+delta_lambda*f^2`.

The value `lambda_0=5/2` makes the two signed base modes acquire the same
positive source weight:

\[
 G_{\lambda_0}f=(-\partial_z^2-5/2)f
 =\frac32(\cos z+\cos2z).
\]

Thus each positive complex Fourier coefficient of `beta*G_lambda0*f` is
`3*beta/4`, exactly the B257 target coefficient.

Integrating the beta-cancelled constraint gives no new condition when
`lambda=lambda(v)` is the exact Rayleigh quotient. It reduces identically to
the definition of `lambda(v)`. No frozen-lambda `a=2` exclusion or low-mode
energy fraction is promoted from this integral.

The pointwise frequencies do give a non-tautological corollary. Put
`delta_lambda=lambda(v)-5/2`. Exact trigonometry gives

\[
 f(f''+\lambda f)
 =\frac34(\cos2z-\cos4z)
 +\delta_\lambda\left(
 1-\cos z+\frac12\cos2z-\cos3z+\frac12\cos4z
 \right).
\]

If the vertical Fourier support of `phi` has diameter at most two, then
`(D_a+lambda)D_a phi` has the same support and the left side of the pointwise
constraint has no frequency three or four. The frequency-three coefficient
on the right is `-delta_lambda`; setting it to zero leaves the nonzero
frequency-four coefficient `-3/4`. Hence, for `beta!=0`, no such isolated-pair
stationary root exists for any nonzero horizontal carrier `a`. No diameter-two
claim is made at `beta=0` because the pointwise constraint was obtained by
cancelling `beta`.

## Kolmogorov control

The mandatory control is

\[
 f=\sin z,
 \qquad a=1,
 \qquad \phi=c\ne0\text{ constant}.
\]

It must give

\[
 R_1\phi=0,
 \quad
 \lambda(v)=1,
 \quad
 (D_1+1)D_1\phi=0,
 \quad
 J'=0,
\]

constant zero stress, zero mean source, and zero doubled-block Wronskian.
The full field is then a shell-one stationary root of `F` for every `beta`.
Any failed control stops promotion.

As a negative sentinel, freeze an external scalar `Lambda!=1` while keeping
the same `f,a,phi`. The Rayleigh equation still vanishes, but
`(D_1+Lambda)D_1 phi=(1-Lambda)phi` and the zero-current mean equation fails.
This sentinel must not be confused with the actual state-dependent equation,
where `lambda(v)=1` exactly.

## Omitted doubled block

The pair self-interaction also produces horizontal frequency `2a`. Its
vorticity coefficient is proportional to

\[
 \phi'(D_a\phi)-\phi(D_a\phi)'.
\]

An isolated-pair root must set this to zero. With additional blocks, the
`a`, mean, and `2a` equations all acquire cross-interaction sources. The
current identity alone is necessary, not sufficient, for a full root.

## Kernel and near-kernel boundary

For a classical exact Rayleigh kernel and a real shear with isolated zeros,
`fJ'=0` and continuity force `J'=0`; its stress is constant and cannot
produce a nonzero smooth mean source. For a piecewise generalized mode, any
current jump source is supported at the critical set and likewise cannot
equal a nonzero smooth profile.

This does not exclude beta-dependent near-kernels. It gives no coercive lower
bound, no closed-range theorem, and no shell-escape estimate. High-frequency,
growing-norm, increasing-support, and critical-layer sequences remain open
until a quantitative fourth-order estimate is proved.

## Frozen gates

- exact `ia` block equation with `D_a+lambda`;
- exact reality of the fourth-order viscous operator;
- exact zero first variation of `lambda` in a nonzero horizontal block;
- exact factor-four stress normalization between repository and `Re`
  conventions;
- exact current identity and horizontal-mean equation;
- exact beta-cancelled undivided pointwise constraint;
- exact integrated-identity tautology boundary for state-dependent `lambda`;
- exact diameter-two pointwise frequency obstruction for an isolated pair with
  `beta!=0`;
- exact doubled-block Wronskian;
- exact Kolmogorov control;
- exact off-shell external-`Lambda` negative sentinel;
- classical-kernel smooth-source no-go;
- all cross-block, near-kernel, coercivity, shell-escape, full-root,
  trajectory, regularity, Clay, and novelty fields false.

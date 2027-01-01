# B259: exact Rayleigh current balance in one horizontal block

Status: certified; ansatz-scoped.

Applies to Clay case: none.

## 1. Stationary convention

Work on the standard cubic `2pi`-periodic torus with

\[
 L=-\Delta,
 \qquad
 N(v)=-P((v\cdot\nabla)v),
 \qquad
 \lambda(v)=\frac{(v,Lv)}{(v,v)},
\]

and

\[
 F(v,\beta)=N(v)-\beta(L-\lambda(v))v. \tag{1}
\]

Let `a` be a nonzero integer, let

\[
 f\in C^\infty(\mathbb T;\mathbb R),
 \qquad
 \phi\in H^{s+3}(\mathbb T;\mathbb C),
 \qquad s>\frac32,
\]

and use the repository's positive-coefficient-plus-conjugate convention

\[
 \psi=\phi(z)e^{iax}+\overline{\phi(z)}e^{-iax},
 \qquad
 w=(\psi_z,0,-\psi_x). \tag{2}
\]

The positive block is

\[
 \widehat w_a=(\phi',0,-ia\phi),
 \qquad
 D_a=\partial_z^2-a^2,
 \qquad
 q=D_a\phi. \tag{3}
\]

Here `q e^(iax)` is the positive `e2`-vorticity block under the convention
`curl_2 w=partial_z w_1-partial_x w_3`.

## 2. Exact nonzero-block equation

At `v_0=f(z)e_1`,

\[
 DN(v_0)w=-P(f\partial_xw+f'w_3e_1). \tag{4}
\]

Before projection, the positive block inside the minus sign is

\[
 \left(ia(f\phi'-f'\phi),0,a^2f\phi\right)e^{iax}. \tag{5}
\]

Leray projection does not change curl. Direct differentiation gives

\[
 \operatorname{curl}_2 DN(v_0)w
 =-ia\left(fD_a\phi-f''\phi\right)e^{iax}. \tag{6}
\]

Within the zero-`e2` poloidal subspace fixed by (2), a `y`-independent
divergence-free block with zero scalar `e2`-curl is zero: in vertical Fourier
mode `m`, the divergence and curl system for the `e1,e3` components has
determinant `a^2+m^2>0`. Hence equality of these scalar vorticity blocks is
equivalent to equality of the Leray-projected velocity blocks within that
poloidal subspace. This is false for a general `y`-independent solenoidal block,
whose unconstrained `e2` component is invisible to this scalar curl.

Define the zero-speed Rayleigh operator

\[
 R_a\phi=fD_a\phi-f''\phi. \tag{7}
\]

Because `L=-Delta`,

\[
 \operatorname{curl}_2(L-\lambda)w
 =-(D_a+\lambda)q\,e^{iax}. \tag{8}
\]

For a state `v=f e1+w` containing only the Hermitian horizontal pair
`+-a` besides the mean, `N(w)` has horizontal frequencies zero and `+-2a`,
not `+-a`. Therefore the positive `a` block of `F=0` is

\[
 \boxed{
 iaR_a\phi=\beta(D_a+\lambda(v))D_a\phi.
 } \tag{9}
\]

Equivalently,

\[
 R_a\phi=-\frac{i\beta}{a}(D_a+\lambda)D_a\phi. \tag{10}
\]

The plus sign in `D_a+lambda` and the factor `-i/a` are load-bearing. Since
`lambda(v)` is real, the fourth-order operator in (10) has real coefficients.
The imaginary factor rotates its pointwise quadratic form into the current;
without it one would derive a false total no-go.

## 3. Spectral-value routing

Put

\[
 \lambda_0=\frac{\int|f'|^2}{\int|f|^2}. \tag{11}
\]

The first variation at the shear is

\[
 D\lambda(f e_1)[w]
 =\frac{2\operatorname{Re}((w,Lf e_1)-\lambda_0(w,f e_1))}
 {\|f\|_2^2}=0, \tag{12}
\]

because the factors have different horizontal frequencies. Thus no linear
`delta_lambda` term is generated in the nonzero block.

For the exact state (2), orthogonality gives

\[
 \lambda(v)=
 \frac{
 \int|f'|^2+2\int|D_a\phi|^2
 }{
 \int|f|^2+2\int(|\phi'|^2+a^2|\phi|^2)
 }. \tag{13}
\]

Consequently

\[
 \lambda(v)-\lambda_0=
 \frac{
 2\left[\int|D_a\phi|^2
 -\lambda_0\int(|\phi'|^2+a^2|\phi|^2)\right]
 }{
 \int|f|^2+2\int(|\phi'|^2+a^2|\phi|^2)
 }. \tag{14}
\]

The exact scalar correction remains in every active block through
`lambda(v)`; equation (12) states only that its first variation in `w`
vanishes.

## 4. Current and Reynolds stress

Define

\[
 J=\operatorname{Im}(\phi'\overline\phi). \tag{15}
\]

Expanding both members of the Hermitian pair in (2) gives

\[
 \Pi_x(w_1w_3)
 =ia\phi'\overline\phi-ia\overline{\phi'}\phi
 =-2aJ. \tag{16}
\]

Therefore

\[
 (\Pi_xN(w))_1
 =-\partial_z\Pi_x(w_1w_3)
 =2aJ'. \tag{17}
\]

This factor belongs to convention (2). If instead
`psi=Re(phi e^(iax))`, both velocities are divided by two and the stress is
divided by four, giving `-aJ/2`.

The current derivative is

\[
 J'=\operatorname{Im}(\phi''\overline\phi). \tag{18}
\]

All other terms in `R_a` have real coefficients multiplying
`|phi|^2`, hence

\[
 \boxed{
 \operatorname{Im}(R_a\phi\,\overline\phi)=fJ'.
 } \tag{19}
\]

## 5. Mean equation and beta cancellation

The horizontal-mean streamwise block of `F=0` is

\[
 \boxed{
 2aJ'=\beta(-f''-\lambda f).
 } \tag{20}
\]

For the translated B255 profile

\[
 f=-\cos z+\cos2z,
 \qquad
 \lambda_0=\frac52,
 \qquad
 g_0=-f''-\lambda_0f=\frac32(\cos z+\cos2z), \tag{21}
\]

this is

\[
 2aJ'=\beta(g_0-\delta_\lambda f),
 \qquad
 \delta_\lambda=\lambda(v)-\lambda_0. \tag{22}
\]

To avoid overloading `D_a`, define the separate base-source operator

\[
 G_{\lambda_0}=-\partial_z^2-\lambda_0.
\]

The value `lambda_0=5/2` equalizes the signed mode weights:

\[
 G_{\lambda_0}f=(-\partial_z^2-5/2)f
 =\frac32(\cos z+\cos2z). \tag{23}
\]

Each positive complex Fourier coefficient of `beta*G_lambda0*f` is therefore
`3*beta/4`, the same coefficient frozen in B257.

Multiply (9) by `conjugate(phi)` and take real parts. Equation (19) gives

\[
 -afJ'
 =\beta\operatorname{Re}\left(
 (D_a+\lambda)D_a\phi\,\overline\phi
 \right). \tag{24}
\]

For `beta!=0`, combine (20) and (24) without dividing by `f`:

\[
 \boxed{
 2\operatorname{Re}\left(
 (D_a+\lambda)D_a\phi\,\overline\phi
 \right)
 =f(f''+\lambda f).
 } \tag{25}
\]

For (21), its right side is

\[
 -fg_0+\delta_\lambda f^2. \tag{26}
\]

This is a beta-independent necessary pointwise amplitude constraint. It does
not by itself imply a lower bound on amplitude, vertical frequency, support,
or the fourth-order form.

### 5.1 The integrated identity is tautological

Let

\[
 E_\phi=\int(|\phi'|^2+a^2|\phi|^2),
 \qquad
 A_\phi=\int|D_a\phi|^2.
\]

Integrating the left side of (25) and using self-adjointness gives

\[
 2(A_\phi-\lambda E_\phi). \tag{27}
\]

The right side integrates to

\[
 -\int|f'|^2+\lambda\int|f|^2. \tag{28}
\]

Equation (13), equivalently

\[
 \lambda\left(\int|f|^2+2E_\phi\right)
 =\int|f'|^2+2A_\phi,
\]

makes (27) and (28) identical. Thus integration supplies no new information
under the actual state-dependent Rayleigh quotient. In particular, no
frozen-`lambda` exclusion of the `a=2` block and no low-mode energy fraction
bound is claimed for `F`.

### 5.2 A pointwise diameter-two obstruction survives

For the translated profile (21), put `delta_lambda=lambda-5/2`. Exact
trigonometry gives

\[
\begin{aligned}
 f(f''+\lambda f)
 &=\frac34(\cos2z-\cos4z)\\
 &\quad+\delta_\lambda\left(
 1-\cos z+\frac12\cos2z-\cos3z+\frac12\cos4z
 \right). \tag{29}
\end{aligned}
\]

Suppose the vertical Fourier support of `phi` has diameter at most two. The
constant-coefficient operator `(D_a+lambda)D_a` preserves that support, so
the product with `conjugate(phi)` on the left of (25) has vertical frequencies
of magnitude at most two. Its frequency-three and frequency-four
coefficients vanish.

On the right of (29), the frequency-three cosine coefficient is
`-delta_lambda`. If it vanishes, `delta_lambda=0`, leaving frequency-four
coefficient `-3/4`. Therefore the two high frequencies cannot both vanish.
For `beta!=0`, no isolated-pair stationary root with vertical support diameter
at most two exists for any nonzero integer `a`. At `beta=0`, equation (25) was
not derived and this obstruction is not claimed. This includes the B257 consecutive
three-level support, but it does not include compensating horizontal blocks.

## 6. The doubled block is a separate equation

The self-interaction of the positive block has horizontal frequency `2a`.
Its vorticity coefficient is

\[
 -ia\left(\phi'q-\phi q'\right)e^{2iax}. \tag{30}
\]

There is no `2a` velocity mode for the viscous term to act on. Thus an
isolated-pair root must also satisfy

\[
 \boxed{
 \phi'(D_a\phi)-\phi(D_a\phi)'=0
 } \tag{31}
\]

pointwise, and hence distributionally, under the regularity fixed in Section 1.
Equations (9), (20), (25), and (31) are necessary for an
isolated-pair root. They are not asserted to be sufficient here. Additional
horizontal blocks create cross-interaction terms in every one of these block
equations.

## 7. Exact Kolmogorov control

Take

\[
 f=\sin z,
 \qquad
 a=1,
 \qquad
 \phi=c\ne0
\]

with `c` constant. Then

\[
 D_1\phi=-c,
 \qquad
 R_1\phi=f(-c)-f''c=0. \tag{32}
\]

Both the base and perturbation occupy Stokes shell one, so

\[
 \lambda(v)=1,
 \qquad
 (D_1+1)D_1\phi=0. \tag{33}
\]

Moreover,

\[
 J=J'=0,
 \qquad
 -f''-\lambda f=0,
 \qquad
 \phi'D_1\phi-\phi(D_1\phi)'=0. \tag{34}
\]

Thus the Rayleigh block, viscous block, mean source, and doubled block all
vanish. The full field is an exact stationary shell-one root of (1) for every
`beta`. This control checks the sign, `i/a` factor, `D_a+lambda`, stress
normalization, and omitted-block ledger.

There is a separate negative sentinel. If one freezes an external scalar
`Lambda!=1` while retaining `f=sin(z)`, `a=1`, and constant `phi`, then the
Rayleigh factor remains zero but

\[
 (D_1+\Lambda)D_1\phi=(1-\Lambda)\phi\ne0,
 \qquad
 -f''-\Lambda f=(1-\Lambda)\sin z\ne0. \tag{35}
\]

The zero-current mean equation and the viscous block therefore fail. This is
not a counterexample to the control: in the actual equation `lambda(v)` is
the state-dependent quotient and equals one. The sentinel catches any
implementation that silently treats `lambda` as an arbitrary external
parameter.

## 8. Kernel boundary

Suppose `f` is real with isolated zeros and `phi` is classical. If
`R_a phi=0`, then (19) gives `fJ'=0`. Continuity of `J'` and density of
`{f!=0}` give

\[
 J'=0. \tag{36}
\]

Thus the exact-kernel stress is constant and its mean Reynolds source
vanishes. It cannot equal a nonzero smooth target such as `beta*g_0`. If a
generalized mode is only piecewise classical and its current jumps at zeros
of `f`, the distributional derivative of its stress is supported on that
critical set and still cannot equal a nonzero smooth profile.

This exact-kernel statement does not exclude beta-dependent near-kernels.
B208/B209's kernel rigidity for the translated two-frequency shear supplies
no coercive lower bound or closed-range theorem. Growing norms, high
frequencies, increasing support, and critical-layer localization remain
possible until a quantitative estimate closes them.

## 9. Truth boundary

The stated regularity gives `q in H^(s+1)` and
`(D_a+lambda)q in H^(s-1)`, which embeds into `C^0(T)` because `s-1>1/2`.
Thus the beta-cancelled identity is pointwise. No extension below the stated
Sobolev regularity is claimed: the quadratic products would require a separately
specified multiplication theorem and weak formulation. The piecewise kernel
statement in Section 8 remains limited to its explicit piecewise-`C^2` current-
jump hypotheses. No step in the proved regularity class divides by `f` or
`phi`.

B259 is an exact, all-vertical-support identity for one `y`-independent,
zero-`e2` poloidal Hermitian horizontal pair and its mean. It is 2D and
stationary. It does not
solve the isolated-pair equations, include cross-block fields, prove a
near-kernel bound, prove shell escape quantitatively, construct or exclude a
general stationary root, control a trajectory, prove three-dimensional
Navier--Stokes regularity, solve the Clay problem, or claim literature
novelty.

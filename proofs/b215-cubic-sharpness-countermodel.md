# B215 draft: cubic-sharpness countermodel and PDE transmission tests

## Status and result

This is a no-go packet for one inference, not a Navier--Stokes sharpness
theorem.

B208 proves that the cubic coefficient of `beta` vanishes on every fixed
smooth solution jet through the shear. B209 strengthens this to flatness of
every smooth `beta` jet. B213 proves the cutoff-uniform root-set estimate

$$
|\beta|\le C_s\|v-v_0\|_X^3.
$$

Those facts do **not**, by themselves, imply a frequency-uniform quartic
bound. Section 1 gives an exact continuous polynomial model with:

- a finite-dimensional low kernel;
- an injective compact high linearization with nonclosed range;
- the exact compensated estimate corresponding to B213;
- flat `beta` jets on every fixed smooth root branch;
- exact mixed low/high roots satisfying `beta = constant * delta^3`.

The PDE calculations in Sections 2--4 then test whether the same mechanism
has actually been realized for the shear

$$
v_0=f(z)e_1,\qquad f(z)=\cos z+\cos2z.
$$

They do not produce a nonzero-`beta` PDE root. They show instead:

1. arbitrarily small moving shears create exact finite-Fourier kernel
   crossings at escaping horizontal frequency;
2. one mixed low-mode Taylor construction closes to an exact nonconstant
   `beta=0` Euler family;
3. the tempting high-`y` mixed kernel/correction fails the cubic
   nonhorizontal equation by an explicit nonzero curl.

Therefore the cubic estimate is sharp for the abstract normal-form information
in B208, B209, and B213 alone, while its sharpness for the actual PDE remains
open. B214 subsequently proves a PDE-specific uniform `o(delta^3)`
cancellation using additional structure. The calculations here are consistent
with B214 and do not prove or disprove a quartic theorem.

## 1. Exact mixed low/high polynomial countermodel

### 1.1 Spaces and map

Let

$$
K=\mathbb R^2,\qquad H=\ell^2(\mathbb N),
$$

and let `(u,w)` denote the two low-kernel coordinates. Set

$$
\alpha_n=\frac1n,\qquad Ae_n=\alpha_ne_n.
$$

The diagonal operator `A:H -> H` is bounded, self-adjoint, positive,
injective, and compact. Its range is not closed because
`||Ae_n||=alpha_n -> 0` while `||e_n||=1`.

Define the continuous degree-two polynomial map

$$
\mathcal F:K\times H\times\mathbb R\longrightarrow\mathbb R\times H
$$

by

$$
\mathcal F(u,w,x,\beta)
=\left(
\beta-\langle Ax,x\rangle,
(A-uI)x
\right).
\tag{1}
$$

The coordinate `w` is free. It records that more than one low-kernel
direction may be present without changing the escaping mechanism.

The derivative at the origin is

$$
D\mathcal F(0)(\dot u,\dot w,\dot x,\dot\beta)
=(\dot\beta,A\dot x).
\tag{2}
$$

Thus its state kernel is exactly the two-dimensional `(u,w)` plane, while
the high block is injective but has no bounded inverse on its range.

### 1.2 Exact compensated estimate

The scalar quadratic form in (1) satisfies, for every `x in H`,

$$
|\langle Ax,x\rangle|
\le \|x\|_H\|Ax\|_H.
\tag{3}
$$

This is the exact analogue of the B213 compensated estimate. No spectral
cutoff appears in its constant.

On a root of (1),

$$
Ax=ux,\qquad \beta=\langle Ax,x\rangle.
\tag{4}
$$

Consequently equality holds in (3) whenever `u>=0` and `x!=0`:

$$
\beta=u\|x\|_H^2
=\|x\|_H\|Ax\|_H.
\tag{5}
$$

Because the eigenvalues `alpha_n` are distinct, every root with `x!=0` has
`u=alpha_n` and `x=t e_n` for one `n` and one nonzero real amplitude `t`.
Roots with `x=0` have `beta=0`, so the estimate below is trivial for them. If

$$
\delta^2=u^2+w^2+\|x\|_H^2,
$$

then every root obeys the uniform cubic estimate

$$
|\beta|=|u|t^2
\le \frac{2}{3\sqrt3}(u^2+t^2)^{3/2}
\le \frac{2}{3\sqrt3}\delta^3.
\tag{6}
$$

The sharp scalar maximization in (6) uses

$$
\max_{r\ge0}\frac{r^2}{(1+r^2)^{3/2}}
=\frac{2}{3\sqrt3},
$$

attained at `r=sqrt(2)`.

### 1.3 Exact cubic roots and quartic failure

For each `n`, put

$$
u_n=\alpha_n,\qquad w_n=0,\qquad
x_n=\alpha_ne_n,\qquad \beta_n=\alpha_n^3.
\tag{7}
$$

Then

$$
(A-u_nI)x_n=0,
$$

and

$$
\langle Ax_n,x_n\rangle
=\langle \alpha_n^2e_n,\alpha_ne_n\rangle
=\alpha_n^3=\beta_n.
$$

Thus every state in (7) is an exact root. Its state distance is

$$
\delta_n=(u_n^2+\|x_n\|_H^2)^{1/2}
=\sqrt2\,\alpha_n,
$$

so

$$
\boxed{
\beta_n=\frac{1}{2\sqrt2}\delta_n^3.
}
\tag{8}
$$

In particular,

$$
\frac{\beta_n}{\delta_n^4}
=\frac{1}{4\alpha_n}\longrightarrow\infty.
\tag{9}
$$

No uniform quartic estimate holds on this exact root set.

### 1.4 Every fixed smooth branch has flat high and beta jets

Let

$$
t\longmapsto(u(t),w(t),x(t),\beta(t))
$$

be a $C^\infty$ root curve through the origin. Differentiating

$$
Ax(t)=u(t)x(t)
\tag{10}
$$

once at zero gives

$$
Ax'(0)=0.
$$

Injectivity of `A` gives `x'(0)=0`. Suppose inductively that

$$
x^{(j)}(0)=0\qquad(0\le j<m).
$$

The `m`-th derivative of (10) is

$$
Ax^{(m)}(0)
=\sum_{j=0}^m\binom mj
u^{(j)}(0)x^{(m-j)}(0)=0.
$$

Every term on the right vanishes: the `j=0` term contains `u(0)=0`, and
all other terms contain a derivative of `x` of order below `m`. Hence
`x^(m)(0)=0`. Induction proves

$$
x^{(m)}(0)=0\qquad\text{for every }m\ge0.
\tag{11}
$$

Since

$$
\beta(t)=\langle Ax(t),x(t)\rangle,
$$

all derivatives of `beta` vanish as well:

$$
\boxed{
\beta^{(m)}(0)=0\qquad\text{for every }m\ge0.
}
\tag{12}
$$

Thus fixed-branch Taylor cancellation to every order coexists with exact
frequency-escaping cubic roots. The obstruction is the nonclosed range of
`A`, not a missing derivative in the branch calculation.

On every fixed finite coordinate set, the allowed nonzero values of `u` are
the finite set of retained `alpha_n`, hence are bounded away from zero. The
same model therefore also has fixed-support isolation and frequency escape.

## 2. Exact PDE moving-shear kernel crossing

The countermodel's equation `(A-uI)x=0` has a concrete finite-Fourier PDE
analogue, although the analogue below has `beta=0`.

Let `N>=1` be an integer and set

$$
u_N=\frac1N,\qquad
d_N=e_1+u_Ne_2,\qquad
\theta_N=-x+Ny.
\tag{13}
$$

Define the small horizontal shear displacement and moved shear

$$
a_N=u_Nf(z)e_2,
\qquad
S_N=v_0+a_N=f(z)d_N.
\tag{14}
$$

For any real trigonometric polynomial `phi(z)` and real amplitude `c`, put

$$
r_N=c\,\phi(z)\cos\theta_N\,d_N.
\tag{15}
$$

The exact orthogonality

$$
d_N\mathbin\cdot\nabla\theta_N=-1+u_NN=0
\tag{16}
$$

implies that `r_N` is divergence free. More generally, every field

$$
V=\Phi(z,\theta_N)d_N
$$

satisfies

$$
(V\mathbin\cdot\nabla)V
=\Phi(d_N\mathbin\cdot\nabla\Phi)d_N=0,
\tag{17}
$$

because `d_N` has no vertical component and annihilates `theta_N`.
Consequently

$$
N(S_N+r_N)=N(S_N)=N(r_N)=0.
\tag{18}
$$

Since `N` is quadratic, (18) gives the exact linear crossing identity

$$
\boxed{
DN(v_0)r_N+B(a_N,r_N)=DN(S_N)r_N=0.
}
\tag{19}
$$

Here `B(p,q)=N(p+q)-N(p)-N(q)`. The shear displacement obeys

$$
\|a_N\|_X=\frac1N\|f e_2\|_X\longrightarrow0,
$$

while the horizontal frequency of `r_N` is `(-1,N)`.

For a fixed nonzero `phi`, choose

$$
c_N=(1+N^2)^{-(s+2)/2}.
$$

Then `||r_N||_X` stays bounded above and below, whereas direct use of
$DN(v_0)r=-P(f\partial_xr)$ gives

$$
\|DN(v_0)r_N\|_{H^s}=\Theta(N^{-2}).
\tag{20}
$$

The Leray projection does nothing in this calculation: every vertically
shifted output retains horizontal wavevector `(-1,N)`, which is perpendicular
to `d_N`.

Equations (19)--(20) are an exact moving-shear spectral crossing at
arbitrarily small distance from `v0`. The operator perturbation itself is
small from `X` to `Y`, with
`||DN(S_N)-DN(v0)||_(X->Y)=O(N^-1)`. What fails is a Neumann or
uniform-inverse argument: `DN(v0)` is not bounded below, so an arbitrarily
small perturbation can move an escaping high mode into the kernel. The family
does not produce horizontal stress: (18) is steady Euler and has `beta=0`.

## 3. Exact mixed beta-zero Euler polynomial family

The simplest nontrivial low-kernel/correction hierarchy closes exactly, but
again only at `beta=0`.

Put

$$
A(z)=1+4\cos z,\qquad G(z)=\sin z.
\tag{21}
$$

The identities

$$
f'=-GA,\qquad A'=-4G
\tag{22}
$$

are exact. Define

$$
h=(A(z)\sin y,G(z),0),
\qquad
k=(-\cos2y,0,\cos y).
\tag{23}
$$

The field `h` lies in the B208 kernel

$$
\ker DN(v_0)=\{(H(y,z),G_0(z),0)\}.
$$

Moreover,

$$
N(h)=-GA\cos y\,e_1=f'\cos y\,e_1,
$$

while

$$
DN(v_0)k=-f'\cos y\,e_1.
$$

Therefore

$$
DN(v_0)k+N(h)=0.
\tag{24}
$$

For the cubic cross term, the raw advective sum is

$$
(h\mathbin\cdot\nabla)k+(k\mathbin\cdot\nabla)h
=\left(0,\cos z\cos y,-\sin z\sin y\right).
\tag{25}
$$

The first component cancels by

$$
2G\sin2y+A'\sin y\cos y=0,
$$

and the last two components in (25) are exactly

$$
\nabla_{y,z}(\cos z\sin y).
$$

Thus Leray projection kills (25), so

$$
B(h,k)=0.
\tag{26}
$$

Also `(k dot grad)k=0`, hence `N(k)=0`. It follows from quadraticity that

$$
\boxed{
N(v_0+t h+t^2k)=0\qquad\text{for every real }t.
}
\tag{27}
$$

For completeness, the same identity can be checked without expansion. Write

$$
v_0+t h+t^2k=(U,V,W)
$$

with

$$
U=f+tA\sin y-t^2\cos2y,
\quad V=t\sin z,
\quad W=t^2\cos y.
$$

The first component of `(v dot grad)v` cancels by (22), while the last two
components equal

$$
t^3(\cos z\cos y,-\sin z\sin y)
=t^3\nabla_{y,z}(\cos z\sin y).
$$

This proves (27) exactly. It is a nonconstant steady-Euler deformation, not
a nonzero-`beta` eigenstate branch.

## 4. Exact failure of the naive high-y mixed jet

The obvious attempt to turn the B208 range-compatible check into a
high-frequency diagonal family fails before the quartic gate.

For an integer `M>=1`, define

$$
h_M=(\sin(My),f'(z),0),
\qquad
k_M=(0,0,-M\cos(My)).
\tag{28}
$$

Again `h_M` lies in `ker DN(v0)`. Direct calculation gives

$$
N(h_M)=-Mf'\cos(My)e_1,
$$

and

$$
DN(v_0)k_M=Mf'\cos(My)e_1.
$$

Thus the complete quadratic range equation holds:

$$
DN(v_0)k_M+N(h_M)=0.
\tag{29}
$$

The raw cubic cross interaction is

$$
C_M=(h_M\mathbin\cdot\nabla)k_M
 +(k_M\mathbin\cdot\nabla)h_M
=\left(
0,-Mf''\cos(My),M^2f'\sin(My)
\right).
\tag{30}
$$

In the streamwise-zero block, `DN(v0) ell` and `c g0` have only an `e1`
component. Therefore the cubic equation

$$
DN(v_0)\ell+B(h_M,k_M)=c g_0
\tag{31}
$$

requires the `yz` part of `C_M` to be a gradient. Its scalar curl is

$$
\partial_y(C_M)_3-\partial_z(C_M)_2
=M(M^2f'+f''')\cos(My).
\tag{32}
$$

Since

$$
f'=-\sin z-2\sin2z,
\qquad
f'''=\sin z+8\sin2z,
$$

one has

$$
M^2f'+f'''
=(1-M^2)\sin z+(8-2M^2)\sin2z.
\tag{33}
$$

Both coefficients in (33) could vanish only if `M^2=1` and `M^2=4`
simultaneously. Hence (32) is nonzero for every integer `M>=1`.

The high-`y` family satisfies the horizontal cancellation and the quadratic
nonhorizontal equation, but it fails the cubic nonhorizontal equation
exactly. Ignoring this curl would create a false cubic-sharpness witness.

## 5. Consequence for a quantitative quartic normal form

The branch statement and the uniform root-set statement have different
quantifiers.

- For each fixed smooth branch, B209 forces every `beta` jet to vanish.
- A uniform quartic estimate must also control frequency-dependent families
  whose relevant inverse scale tends to zero.
- The polynomial model proves that flat fixed-branch jets, fixed-support
  isolation, a compensated estimate, and a compact injective high
  linearization are compatible with exact cubic root sequences.
- The PDE moving-shear identity proves that a closely analogous spectral
  crossing really occurs near `v0`, although only on a zero-stress Euler
  family.
- The failed high-`y` calculation proves that the first natural nonlinear
  attempt does not pass the cubic transmission equation.

Therefore the B208--B209 Taylor cancellations and B213's cubic estimate do not
force a quantitative quartic normal form without an additional PDE-specific
estimate. Such an estimate would have to exclude, or gain an extra small
factor on, every moving-kernel crossing that also carries nonzero compensated
stress. B214 supplies enough additional structure for a uniform
`o(delta^3)` bound, but not a quartic power.

Conversely, this packet does not show that such an estimate is false for the
PDE. The exact crossings found here have zero stress, and the exact mixed
high-`y` candidate with stress-generating interactions fails at cubic order.

## Truth boundary

This draft certifies only the displayed algebraic identities and the logical
countermodel.

- It limits what can be inferred from B208, B209, and B213 alone.
- It does not construct a nonzero-`beta` Navier--Stokes eigenstate root.
- It does not prove that the B213 cubic PDE bound is sharp.
- It is consistent with B214's proved PDE-specific uniform `o(delta^3)`
  cancellation.
- It does not prove a quartic normal form or quartic root-set estimate.
- It makes no branch-existence, continuation, trajectory, regularity, Clay,
  or literature-novelty claim.

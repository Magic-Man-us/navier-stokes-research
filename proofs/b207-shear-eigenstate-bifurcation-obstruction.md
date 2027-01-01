# B207: shear eigenstate bifurcation obstruction

## Theorem

Work on the standard cubic `2pi`-periodic torus with real, mean-zero,
divergence-free fields. Put

$$
L=-\Delta,
\qquad
N(v)=P(v\times\operatorname{curl}v)=-P((v\cdot\nabla)v),
$$

and, for nonzero `v`,

$$
\lambda(v)=\frac{E(v)}{H(v)}
=\frac{(v,Lv)}{(v,v)},
\qquad
m(v)=(L-\lambda(v))v,
$$

$$
F(v,\beta)=N(v)-\beta m(v).
$$

Let

$$
v_0=f(z)e_1
$$

for a real, smooth, mean-zero, nonzero `f` occupying at least two distinct
Stokes shells. Let `Pi0` denote horizontal averaging, equivalently Fourier
projection to wavevectors `(0,0,n)`. Then:

1. For every mean-zero divergence-free perturbation `h`,

   $$
   DN(v_0)h=-P\left(f\partial_xh+h_3f'e_1\right),
   \qquad
   \boxed{\Pi_0DN(v_0)h=0}. \tag{1}
   $$

2. With `lambda0=lambda(v0)` and `g0=m(v0)`, multishell support gives
   `g0!=0`, while

   $$
   DF_{(v_0,0)}[h,b]=DN(v_0)h-bg_0. \tag{2}
   $$

   Hence `g0` is not in the range of `DN(v0)`, and every `C1` solution curve
   through `(v0,0)` satisfies

   $$
   \boxed{\beta'(0)=0}. \tag{3}
   $$

3. Fix `s>3/2`, take `v0` in the mean-zero divergence-free
   `H^(s+2)` space, and view `F` from a nonzero `H^(s+2)` neighborhood into
   `H^s`. There is a neighborhood of `v0` and a constant depending on `s`
   and `v0` such that every exact eigenstate in that neighborhood obeys

   $$
   \boxed{
   |\beta|\le C\left\|(I-\Pi_0)(v-v_0)\right\|_{H^{s+2}}^2.} \tag{4}
   $$

4. If a `C2` curve has expansions

   $$
   v=v_0+\varepsilon h+\varepsilon^2k+o(\varepsilon^2),
   \qquad
   \beta=b\varepsilon^2+o(\varepsilon^2),
   $$

   then necessarily

   $$
   DN(v_0)h=0,
   \qquad
   DN(v_0)k+N(h)=bg_0, \tag{5}
   $$

   and therefore

   $$
   \boxed{\Pi_0N(h)=bg_0}. \tag{6}
   $$

These are obstruction and necessary-condition statements. The full derivative
in (2) is not surjective, the usual implicit-function transversality theorem
does not apply, and B207 does not exclude a branch with
`beta=O(epsilon^2)`.

## Linearization and horizontal projection

The shear has zero advective nonlinearity because it is directed along `x`
and depends only on `z`. Differentiating the advective form of `N` gives

$$
DN(v_0)h
=-P\left((v_0\cdot\nabla)h+(h\cdot\nabla)v_0\right)
=-P\left(f\partial_xh+h_3f'e_1\right).
$$

Multiplication by `f(z)` or `f'(z)`, differentiation, and the Fourier-diagonal
Leray projector all preserve horizontal wavevector. It is therefore enough to
inspect the horizontal-zero part of `h`. Averaged incompressibility gives

$$
\partial_z(\Pi_0h)_3=0.
$$

Mean zero makes this constant vanish. Thus

$$
\Pi_0h=(a(z),b(z),0),
$$

which is itself a horizontal shear. Both terms inside the projector vanish:
`partial_x(Pi0 h)=0` and `(Pi0 h)_3=0`. This proves (1) on the full PDE; no
Galerkin truncation is involved.

## Why multishell support is essential

Write

$$
f(z)=\sum_{n\ne0}f_ne^{inz}.
$$

The Parseval factor cancels from the quotient, so

$$
\lambda_0
=\frac{\sum_n n^2|f_n|^2}{\sum_n|f_n|^2},
\qquad
(g_0)_n=(n^2-\lambda_0)f_ne_1. \tag{7}
$$

Consequently `g0=0` exactly when every active Fourier coefficient lies on one
Stokes shell. The multishell hypothesis makes `g0` nonzero.

If `f` is single-shell, then `N(v0)=g0=0`, so `F(v0,beta)=0` for every
`beta`. This is the exact exception that prevents dropping the multishell
hypothesis.

## Range and the precise non-transversality statement

At `beta=0`, differentiation of `beta*m(v)` contributes only `b*g0`, proving
(2). Applying `Pi0` and using (1) shows

$$
\Pi_0\operatorname{Range}DN(v_0)=\{0\},
\qquad
\Pi_0\operatorname{Range}DF_{(v_0,0)}=\operatorname{span}\{g_0\}. \tag{8}
$$

In particular, `g0` is not in the range of `DN(v0)`. Differentiating any
solution curve gives

$$
DN(v_0)v'(0)-\beta'(0)g_0=0.
$$

Horizontal projection proves (3).

This must not be promoted to surjectivity. The identity `(v,F(v,beta))=0`
places the natural codomain at the base point in `v0`-orthogonal fields. Even
there, every mean-zero field `psi(z)e2` is horizontal-zero, orthogonal to
`v0`, and outside the one-dimensional space in (8). The full derivative has
an infinite-dimensional cokernel. Its parameter direction complements the
range of `DN` only along `g0`; it does not satisfy the hypotheses of a
standard implicit-function or simple-eigenvalue bifurcation theorem.

## Exact quadratic tangency estimate

Put `w=v-v0` and decompose

$$
w=\Pi_0w+w_\perp,
\qquad
w_\perp=(I-\Pi_0)w.
$$

Since `N` is homogeneous quadratic,

$$
N(v_0+w)=DN(v_0)w+N(w).
$$

The first term has zero horizontal average by (1). The field `Pi0 w` is a
horizontal shear, so its self-interaction is zero. Every cross term between a
horizontal-zero factor and `w_perp` retains the latter's nonzero horizontal
wavevector. Hence the exact identity

$$
\Pi_0N(v_0+w)=\Pi_0N(w)=\Pi_0N(w_\perp). \tag{9}
$$

Define the continuous functional

$$
\ell(y)=\frac{(\Pi_0y,g_0)}{\|g_0\|_2^2}.
$$

Then `ell(g0)=1`. The map `m(v)=(L-lambda(v))v` is continuous from the
nonzero `H^(s+2)` neighborhood into `H^s`. Shrinking that neighborhood gives

$$
|\ell(m(v))|\ge\frac12. \tag{10}
$$

Because `s>3/2`, Sobolev multiplication and one derivative in `N` give a
constant `C_(s,v0)` with

$$
|\ell(N(q))|\le C_{s,v_0}\|q\|_{H^{s+2}}^2. \tag{11}
$$

For an exact eigenstate, apply `ell` to `N(v)=beta*m(v)` and use (9)--(11):

$$
|\beta|
\le2C_{s,v_0}\|w_\perp\|_{H^{s+2}}^2.
$$

This proves (4). The constant is local and base-dependent; no uniform gap is
claimed.

## Second-order equation and exact Fourier gate

Expanding the quadratic `N` and using `beta=O(epsilon^2)` gives (5). Applying
`Pi0` gives (6).

For a vertical output `K_n=(0,0,n)`, `n!=0`, the full ordered convolution can
be written in advective form as

$$
N(h)_{K_n}
=-iP_{K_n}\sum_{p+q=K_n}(h_p\cdot q)h_q.
$$

The gradient contribution from the cross-product form cancels in the complete
ordered sum. Since `h_p dot p=0` and `p+q=K_n`,

$$
h_p\cdot q=h_p\cdot K_n=n(h_p)_3.
$$

The projector at a vertical output keeps only horizontal components. Therefore

$$
\boxed{
(\Pi_0N(h))_{K_n}
=-in\sum_{p+q=K_n}(h_p)_3(h_q)_{\rm horizontal}.} \tag{12}
$$

Every contributing pair has opposite horizontal wavevectors. In block notation
`p=(a,j)`, `q=(-a,n-j)`, condition (6) is

$$
-in\sum_{a,j}(h_{a,j})_3(h_{-a,n-j})_{\rm horizontal}
=b(n^2-\lambda_0)f_ne_1. \tag{13}
$$

There is no Parseval or volume factor in this coefficient identity. The `e2`
component must vanish, as must every vertical output absent from `g0`.

## Exact quadratic forcing witness

Take

$$
f(z)=\cos z+\cos2z.
$$

The raw mass is `1`, the raw Stokes mass is `5/2`, and

$$
\lambda_0=\frac52,
\qquad
g_0=\left(-\frac32\cos z+\frac32\cos2z\right)e_1. \tag{14}
$$

Define the real divergence-free perturbation

$$
\begin{aligned}
h={}&2\cos x\,e_3
+\frac32\sin(z-x)(e_1+e_3)\\
&+2\cos2x\,e_3
-\frac34\sin(2z-2x)(e_1+e_3).
\end{aligned} \tag{15}
$$

Equivalently, its positive representative Fourier coefficients, together with
their Hermitian conjugates, are

```text
h_(1,0,0)   = e3
h_(-1,0,1)  = -(3i/4)(e1+e3)
h_(2,0,0)   = e3
h_(-2,0,2)  =  (3i/8)(e1+e3).
```

Exact full convolution reconstructs

```text
N_(0,0,+/-1) = -(3/4)e1
N_(0,0,+/-2) =  (3/4)e1
```

and every other horizontal-zero coefficient vanishes. Thus

$$
\Pi_0N(h)=g_0. \tag{16}
$$

This proves that opposite-horizontal quadratic interactions can meet the
projected second-order equation with `b=1`. It is not a branch tangent. The
same exact field gives

$$
(DN(v_0)h)_{(1,0,2)}
=\left(-\frac{3i}{5},0,\frac{3i}{10}\right)\ne0. \tag{17}
$$

Therefore (15) fails the first equation in (5). It is a forcing witness only,
not a formal or actual bifurcating branch.

## The next kernel gate

Horizontal Fourier blocks of `DN(v0)` decouple. For a block
`(xi,eta)` with `xi!=0`, write `kappa^2=xi^2+eta^2` and let `W(z)` be the
vertical component. If `DN(v0)h=0`, elimination of pressure gives the
zero-frequency Rayleigh equation

$$
\boxed{
f(W''-\kappa^2W)-f''W=0} \tag{18}
$$

with periodic boundary conditions. The `xi=0` block is separate and is not
claimed to obey (18).

The next falsifiable gate is to find a nonhorizontal periodic kernel element,
test (13) on that same element with `b>0`, and solve

$$
DN(v_0)k=bg_0-N(h)
$$

in every remaining horizontal block. Higher orders would still remain.

## Scaling, viscosity, and B205

For `c>0`,

$$
\lambda(cv)=\lambda(v),\quad
N(cv)=c^2N(v),\quad
m(cv)=cm(v),\quad
F(cv,c\beta)=c^2F(v,\beta). \tag{19}
$$

Thus no amplitude-independent positive `beta` gap is possible. A B204
equality interval requires `beta=2nu`. If a positive branch had
`beta=b epsilon^2+o(epsilon^2)`, then

$$
\nu=\frac b2\varepsilon^2+o(\varepsilon^2).
$$

B205's lower-viscosity saturation is compatible with approaching this
singular `beta=0` boundary, but it is not evidence for a branch. B205 does not
impose the kernel and second-order equations above, and its fixed shell-two
mass slice does not contain the coordinate shear (14), whose vertical shells
are perfect squares. Conversely, an instantaneous eigenstate is not an
equality interval or a trajectory-history certificate.

## Truth boundary

B207 proves the full-PDE horizontal projection obstruction, zero first
derivative of `beta`, a local quadratic tangency estimate, and exact necessary
second-order equations. It does not prove derivative surjectivity, exclude a
quadratic or flatter branch, give a uniform residual gap, validate B205 as
branch evidence, construct an equality interval, prove continuation or
all-data regularity, solve the Clay problem, or claim literature novelty.

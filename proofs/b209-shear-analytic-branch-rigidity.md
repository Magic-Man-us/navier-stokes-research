# B209: local analytic shear-branch rigidity

## Theorem

Work on the standard cubic `2pi`-periodic torus with real, mean-zero,
divergence-free fields. Put

$$
L=-\Delta,
\qquad
N(v)=P(v\mathbin\times\operatorname{curl}v)=-P((v\cdot\nabla)v),
$$

and, for nonzero `v`,

$$
\lambda(v)=\frac{(v,Lv)}{(v,v)},
\qquad
F(v,\beta)=N(v)-\beta(L-\lambda(v))v. \tag{1}
$$

Let

$$
v_0=f(z)e_1,
\qquad
f(z)=\cos z+\cos2z.
$$

Fix `s>3/2`, set

$$
X=H^{s+2}_{\sigma,0}(\mathbb T^3),
\qquad
Y=H^s_{\sigma,0}(\mathbb T^3),
$$

and regard `F` as a real-analytic map from the nonzero part of
`X times R` into `Y`. Then:

1. The restriction of `DN(v0)` to every nonzero streamwise Fourier
   frequency has trivial kernel.

2. If an `x`-independent state `v=(U,q)` satisfies `F(v,beta)=0` with
   `beta!=0`, then either

   $$
   q\ne0,\qquad Lq=\lambda(v)q, \tag{2}
   $$

   or

   $$
   q=0,\qquad LU=\lambda(v)U. \tag{3}
   $$

   In particular, no such state has `2<lambda(v)<4`. In (2), the
   conclusion applies to `q`; it does not imply `LU=lambda(v)U`.

3. Every Banach-norm real-analytic solution branch

   $$
   t\longmapsto(v(t),\beta(t)),qquad
   F(v(t),\beta(t))=0,qquad v(0)=v_0, \tag{4}
   $$

   is `x`-independent for sufficiently small `abs(t)` and obeys

   $$
   \boxed{\beta(t)=0} \tag{5}
   $$

   throughout that neighborhood.

4. For a `C-infinity` solution branch through `v0`, every streamwise-nonzero
   derivative of `v` at zero and every derivative of `beta` at zero vanish.
   This is only jet flatness. It does not exclude a nonzero flat smooth
   branch.

## Exact base arithmetic

The four nonzero Fourier coefficients of `f` have magnitude `1/2`. Omitting
the common Parseval factor, its mass and Stokes mass are

$$
M=4\left(\frac12\right)^2=1,
\qquad
D=2\left(\frac12\right)^2+2\cdot4\left(\frac12\right)^2=\frac52.
$$

Therefore

$$
\lambda_0=\lambda(v_0)=\frac52,
\qquad
g_0=(L-\lambda_0)v_0
=\left(-\frac32\cos z+\frac32\cos2z\right)e_1\ne0. \tag{6}
$$

The Parseval volume factor cancels from every quotient and zero identity.

## Self-contained streamwise-kernel proof

The linearization at the shear is

$$
DN(v_0)h=-P\left(f\partial_xh+h_3f'e_1\right). \tag{7}
$$

Fix a Fourier block `exp(i xi x+i eta y)` with integer `xi!=0`, and put
`kappa^2=xi^2+eta^2>=1`. If `DN(v0)h=0`, the expression inside `P` is a
gradient. Writing `W(z)=h_3(z)` and eliminating its pressure gives the
zero-frequency Rayleigh equation

$$
f(W''-\kappa^2W)-f''W=0. \tag{8}
$$

Here the root structure is exact:

$$
f=(2\cos z-1)(\cos z+1). \tag{9}
$$

At each simple root `cos(z)=1/2`, `f''=3/2`, so (8) gives `W=0`. At the
double root `z=pi`, `f''=-3`, so again `W=0`. Since `f=O((z-pi)^2)`, bounded
`W''` in (8) then forces `W'(pi)=0`. Thus `W/f` is bounded at every root.

On a component of `{f!=0}`, put `phi=W/f`. Direct differentiation turns
(8) into

$$
(f^2\phi')'-\kappa^2f^2\phi=0. \tag{10}
$$

The flux satisfies

$$
f^2\phi'=fW'-f'W, \tag{11}
$$

and vanishes at every endpoint. Multiply (10) by `conjugate(phi)`, integrate
over all root intervals, and sum. Boundary terms vanish and give

$$
\sum_I\int_I
f^2|\phi'|^2+\kappa^2f^2|\phi|^2=0. \tag{12}
$$

Hence `W=0`.

For completeness, the block pressure equations are

$$
\begin{aligned}
i\xi f h_1+f'W&=i\xi p,\\
i\xi f h_2&=i\eta p,\\
i\xi fW&=p'.
\end{aligned} \tag{13}
$$

With `W=0`, `p` is constant in `z`. Evaluating the first line at a root of
`f` gives `p=0` because `xi!=0`. On the open set where `f!=0`, the first two
lines then give `h_1=h_2=0`; continuity closes the roots. This proves the
full streamwise-kernel theorem without importing B208 or any other mutable
artifact.

The chosen regularity is sufficient: `s+2>7/2` gives the pointwise root
control above, while the identities also extend by density in the stated
Sobolev spaces.

## Exact 2D3C split

For an `x`-independent field, write

$$
v=(U,q),
$$

where `U` is the streamwise scalar and `q=(v_2,v_3)` is a divergence-free
field on the `yz` torus. On streamwise frequency zero, the three-dimensional
Leray projector is the identity on the first component and the planar Leray
projector `P2` on `q`. Consequently

$$
N(v)=\left(-q\cdot\nabla U,-P_2(q\cdot\nabla q)\right). \tag{14}
$$

There is no hidden streamwise pressure derivative. In the planar component,
pressure drops from pairings with both `q` and `Lq`, which are divergence
free.

## Planar energy and enstrophy pairings

Let

$$
N_2(q)=-P_2(q\cdot\nabla q),
\qquad
\omega=\operatorname{curl}_{y,z}q.
$$

The energy cancellation is

$$
(N_2(q),q)
=-\int(q\cdot\nabla q)\cdot q=0. \tag{15}
$$

For mean-zero planar divergence-free fields,
`(a,Lb)=(curl(a),curl(b))`. Since
`curl(N2(q))=-q dot grad(omega)`, the enstrophy cancellation is

$$
(N_2(q),Lq)
=-\int(q\cdot\nabla\omega)\omega=0. \tag{16}
$$

If `beta!=0`, the planar component of (1), paired first with `q` and then
with `Lq`, gives

$$
(q,Lq)=\lambda\|q\|_2^2,
\qquad
\|Lq\|_2^2=\lambda(q,Lq). \tag{17}
$$

Therefore

$$
\|(L-\lambda)q\|_2^2
=\|Lq\|_2^2-2\lambda(q,Lq)+\lambda^2\|q\|_2^2=0. \tag{18}
$$

This proves (2) whenever `q!=0`. Mean zero removes the zero mode, so

$$
\lambda=a^2+b^2
$$

for some nonzero integer pair `(a,b)`. The only integer strictly between `2`
and `4` is `3`. If `a^2+b^2=3`, then `abs(a),abs(b)<=1`, so
`a^2+b^2<=2`, a contradiction. Thus shell `3` is absent and `(2,4)` is the
maximal open planar spectral gap containing `lambda0=5/2`.

The distinction between `q` and the full state is necessary. Subtracting the
`q` Rayleigh identity from the global one gives only

$$
(U,LU)=\lambda\|U\|_2^2, \tag{19}
$$

which does not imply `LU=lambda U`. For example,

$$
U=\cos y+\cos z+\cos2y
$$

has raw mass `3/2`, Stokes mass `3`, and quotient `2`, while occupying shells
`1` and `4`. A planar shell-two field has the same quotient. This is a
pairing-compatibility witness only, not an exact eigenstate.

If `q=0`, (14) gives `N(v)=0`, and `beta!=0` makes (3) immediate. Thus in
both cases `lambda` lies in the planar Stokes spectrum, a subset of the
nonnegative integers. No such state has

$$
2<\lambda<4. \tag{20}
$$

The interval is strict. No endpoint assertion is needed.

Both pairings in (17) matter. Equal raw masses on shells `1` and `4` have

$$
B=1,
\quad A=\frac52,
\quad Q=\frac{17}{2},
$$

so `A-(5/2)B=0` while `Q-(5/2)A=9/4`. The energy pairing alone would not
force a shell.

## Banach-analytic coefficient induction

Let `Pix` be Fourier projection to streamwise frequency zero and
`Qx=I-Pix`. The projection is bounded on `X` and `Y`. Expand (4) in a norm
convergent series,

$$
v(t)=v_0+\sum_{n\ge1}t^nv_n,
\qquad
\beta(t)=\sum_{n\ge0}t^nb_n. \tag{21}
$$

Equation (6) gives

$$
F(v_0,b_0)=-b_0g_0=0,
$$

so `b0=0`.

Suppose inductively that `v1,...,v_(n-1)` are `x`-independent. Translation
equivariance makes every order-`n` expression built only from earlier
coefficients `x`-independent. The term `b_n g0` is also `x`-independent, and
`b0=0` removes the only possible order-`n` contribution in which the
derivative of `(L-lambda(v))v` acts on `v_n`. Therefore the streamwise-nonzero
part of the order-`n` equation is exactly

$$
DN(v_0)Q_xv_n=0. \tag{22}
$$

The self-contained kernel theorem gives `Qx v_n=0`. Induction proves this for
every coefficient. Banach-norm convergence and boundedness of `Qx` now imply

$$
Q_xv(t)=0 \tag{23}
$$

for all sufficiently small `abs(t)`. A merely formal or modewise analytic
series would not justify this step.

The Rayleigh quotient is continuous on the nonzero part of `X`. Shrink the
branch neighborhood so that

$$
2<\lambda(v(t))<4. \tag{24}
$$

If `beta(t)!=0` at any point, (23), (20), and (24) contradict one another.
This proves (5) pointwise throughout the neighborhood. It does not say the
`beta=0` branch is constant.

## The stronger smooth-jet statement

Let (4) be only `C-infinity`. The finite-order version of the preceding
induction still proves

$$
\frac{d^n}{dt^n}Q_xv(0)=0
\quad\text{for every }n\ge0. \tag{25}
$$

Thus, with `a=Pix v` and `r=Qx v`, the remainder `r` is flat at zero. Fourier
frequency conservation gives the exact identity

$$
\Pi_xN(a+r)=N(a)+\Pi_xN(r), \tag{26}
$$

because both cross terms retain the nonzero streamwise frequency of `r`.
The last term is quadratic in a flat function and is flat. Moreover,
`lambda(v)-lambda(a)` is flat.

Suppose `beta` had a first nonzero derivative. Pair the planar part of the
formal jet of (26) with `q` and `Lq`. Flat remainders disappear from every
jet, leaving

$$
\widehat\beta\bigl((q,Lq)-\lambda\|q\|^2\bigr)=0,
\qquad
\widehat\beta\bigl(\|Lq\|^2-\lambda(q,Lq)\bigr)=0. \tag{27}
$$

If `q` has a first nonzero jet `q_d`, the first nonzero coefficients in the
parentheses give

$$
(q_d,Lq_d)=\frac52\|q_d\|^2,
\qquad
\|Lq_d\|^2=\frac52(q_d,Lq_d). \tag{28}
$$

Hence `Lq_d=(5/2)q_d`, impossible because the planar spectrum is integral.

If every jet of `q` is zero, the streamwise part of (26) is flat. At the
first nonzero `beta` jet its right side has leading coefficient

$$
b_n(L-\lambda_0)U_0=b_ng_0, \tag{29}
$$

which cannot vanish. Both cases contradict the assumed first nonzero
derivative. Therefore

$$
\boxed{\beta^{(n)}(0)=0\quad\text{for every }n\ge0.} \tag{30}
$$

This proof is about jets. A smooth function such as `exp(-1/t^2)` has every
derivative zero at the origin without vanishing nearby. B209 does not exclude
a branch whose `beta` and streamwise part are both flat.

## Truth boundary

B209 proves a self-contained streamwise-kernel theorem for this particular
shear, the exact `x`-independent classification, local Banach-analytic
`beta=0` rigidity, and smooth jet flatness. It does not force the full field
onto one shell when `q!=0`, exclude a flat smooth branch, exclude `beta=0`
steady-Euler deformations, classify nonlocal or general streamwise-dependent
states, provide a uniform residual gap, prove continuation or all-data global
regularity, solve the Clay problem, or claim literature novelty.

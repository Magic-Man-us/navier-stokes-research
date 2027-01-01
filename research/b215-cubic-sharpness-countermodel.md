# B215 research record: cubic sharpness is logical, not yet PDE sharpness

## Question tested

B213 promotes the previous quadratic tangency estimate to

$$
|\beta|\le C_s\delta^3,
\qquad \delta=\|v-v_0\|_{H^{s+2}}.
$$

B208 separately proves that `beta'''(0)=0` on each fixed $C^3$ solution
curve, and B209 makes every smooth `beta` jet flat. The B215 question was
whether those Taylor cancellations force a quantitative quartic estimate on
the full root set, or whether frequency escape can make the cubic estimate
sharp.

## Exact logical counterexample

The clean countermodel is

$$
\mathcal F(u,w,x,\beta)
=\left(\beta-\langle Ax,x\rangle,(A-uI)x\right),
$$

on $\mathbb R^2\times\ell^2\times\mathbb R$, where

$$
Ae_n=\frac1n e_n.
$$

It retains the exact structural features relevant to the inference:

- `(u,w)` is a finite-dimensional low kernel;
- `A` is compact and injective with nonclosed range;
- the horizontal form obeys
  `|<Ax,x>| <= ||x|| ||Ax||`;
- differentiating a fixed smooth root curve proves every derivative of `x`
  and `beta` at the origin is zero;
- every fixed finite coordinate set isolates nonzero `u` away from zero.

Nevertheless,

$$
u_n=\frac1n,
\qquad x_n=\frac1n e_n,
\qquad \beta_n=\frac1{n^3}
$$

are exact roots. Their state distance is

$$
\delta_n=\frac{\sqrt2}{n},
$$

so

$$
\beta_n=\frac{1}{2\sqrt2}\delta_n^3,
\qquad
\frac{\beta_n}{\delta_n^4}=\frac n4\longrightarrow\infty.
$$

The cubic estimate is therefore sharp for the abstract normal-form logic.
Flat Taylor jets do not imply a uniform quartic root-set bound when the high
linearization has nonclosed range.

## Exact PDE analogue of the spectral crossing

For

$$
u_N=1/N,
\quad d_N=e_1+u_Ne_2,
\quad \theta_N=-x+Ny,
$$

the moved shear is

$$
S_N=f(z)d_N=v_0+u_Nf(z)e_2.
$$

Every finite-Fourier field

$$
r_N=c\phi(z)\cos\theta_N\,d_N
$$

satisfies

$$
N(S_N+r_N)=0,
$$

because `d_N dot grad(theta_N)=0` and `d_N` has no vertical component.
Thus

$$
DN(v_0)r_N+B(u_Nf e_2,r_N)=0
$$

exactly. The moving shear tends to the base like `1/N`, while the active
horizontal wavevector `(-1,N)` escapes. With `r_N` normalized in
`H^(s+2)`, its frozen-base image is `Theta(N^-2)` in `H^s`.

This is the concrete PDE version of a small low mode moving an escaping high
mode into the kernel. It blocks a uniform perturbative inverse argument. It
does not yield `beta!=0`: the entire family is steady Euler and has zero
horizontal stress.

## Exact beta-zero mixed hierarchy

Let

$$
A(z)=1+4\cos z,
\qquad G(z)=\sin z,
$$

and set

$$
h=(A\sin y,G,0),
\qquad k=(-\cos2y,0,\cos y).
$$

The identities `f'=-GA` and `A'=-4G` give

$$
DN(v_0)h=0,
\qquad DN(v_0)k+N(h)=0,
\qquad B(h,k)=0,
\qquad N(k)=0.
$$

Therefore

$$
N(v_0+t h+t^2k)=0
$$

for every real `t`. This is an exact nonconstant `beta=0` Euler family. It
shows that the low-kernel/correction equations can close nontrivially, but it
does not approach cubic sharpness for nonzero `beta`.

## The high-y attempt fails exactly

For

$$
h_M=(\sin(My),f',0),
\qquad k_M=(0,0,-M\cos(My)),
$$

the linear and quadratic equations hold:

$$
DN(v_0)h_M=0,
\qquad DN(v_0)k_M+N(h_M)=0.
$$

But the `yz` curl of the raw cubic cross interaction is

$$
M(M^2f'+f''')\cos(My),
$$

where

$$
M^2f'+f'''
=(1-M^2)\sin z+(8-2M^2)\sin2z.
$$

It is nonzero for every integer `M>=1`. Since both `DN(v0) ell` and the
`beta` forcing lie in the first component on streamwise-zero blocks, no
choice of the next correction or cubic `beta` can repair this transverse
curl. The candidate fails the cubic nonhorizontal equation and cannot be
used as a sharpness witness.

## Assessment

The audit supports four conclusions.

1. Cubic is genuinely sharp for the abstract information in B208, B209, and
   B213 alone: compensated stress, flat fixed jets, fixed-support isolation,
   and nonclosed range do not imply quartic control. B214's later
   PDE-specific cancellation uses additional structure not represented by the
   countermodel.
2. The PDE has an exact high-frequency moving-kernel mechanism at distance
   `1/N`, so the countermodel is not unrelated to the shear geometry.
3. Every exact PDE construction found here either remains at `beta=0` or
   fails the cubic nonhorizontal transmission condition.
4. A PDE quartic theorem remains possible, but it needs a new uniform
   estimate that couples the cubic range equation to compensated stress and
   excludes stress-carrying moving-kernel crossings.

## Truth boundary

This record limits an inference; it does not settle PDE sharpness.

- No nonzero-`beta` PDE root or formal branch is constructed.
- The B213 cubic PDE estimate is not proved sharp.
- The record is consistent with B214's proved PDE-specific uniform
  `o(delta^3)` cancellation.
- No quantitative quartic normal form is proved.
- No continuation, trajectory, global-regularity, Clay, or novelty claim is
  made.

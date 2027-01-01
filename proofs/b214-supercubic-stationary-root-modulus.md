# B214: supercubic stationary-root modulus and quartic normal-form obstruction

## Status and scope

**SEALED THEOREM SCOPE.** This note imports only the audited B213 diagonal
compensated estimate and proves a uniform supercubic modulus for nearby exact
roots of the stationary eigenstate equation. It does not assume or prove a
globally bounded graph factor, and it does not prove a quartic power bound.
The obstruction to obtaining such a power from ordinary compactness is
quantified below.

Work on the standard `2pi`-periodic cubic torus with normalized real `L2`
pairing. Put

\[
L=-\Delta,
\qquad N(v)=-P((v\cdot\nabla)v),
\qquad B(u,w)=N(u+w)-N(u)-N(w),
\]

\[
v_0=f(z)e_1,
\qquad f(z)=\cos z+\cos2z,
\qquad A=DN(v_0),
\]

and

\[
g_0=(L-\tfrac52)v_0
=\frac32(\cos2z-\cos z)e_1,
\qquad \|g_0\|_2^2=\frac94.
\]

Let `Pi_h` be full averaging in `(x,y)` and put `Q_h=I-Pi_h`. Fix
`s>3/2` and use

\[
X=H^{s+2}_{\sigma,0}(\mathbb T^3),
\qquad Z=H^{s+1}_{\sigma,0}(\mathbb T^3),
\qquad Y=H^s_{\sigma,0}(\mathbb T^3).
\tag{1}
\]

The stationary equation is

\[
N(v)=\beta m(v),
\qquad m(v)=(L-\lambda(v))v,
\qquad \lambda(v)=\frac{(v,Lv)}{(v,v)}.
\tag{2}
\]

Equivalently, `F(v,beta)=N(v)-beta m(v)=0`.

No statement below concerns a Navier--Stokes trajectory.

## 1. Normalizations and the assumed B213 estimate

Define, for a vector field `psi`,

\[
\ell(\psi)=\frac{(\Pi_h\psi,g_0)}{\|g_0\|_2^2},
\qquad
\mathcal Q(r)=\ell(N(r)).
\tag{3}
\]

Periodic integration by parts gives the exact scalar formula

\[
\mathcal Q(r)
=\frac49\left\langle g_0'(z)r_3r_1\right\rangle_{\mathbb T^3}.
\tag{4}
\]

Its symmetric polarization is

\[
\mathcal Q_2(r,w)
=\frac12\bigl(\mathcal Q(r+w)-\mathcal Q(r)-\mathcal Q(w)\bigr)
\]

\[
=\frac29\left\langle
g_0'(r_3w_1+w_3r_1)
\right\rangle_{\mathbb T^3}.
\tag{5}
\]

In particular,

\[
2\mathcal Q_2(r,w)=\ell(B(r,w)).
\tag{6}
\]

The only B213 input used here is the diagonal estimate

\[
\boxed{
|\mathcal Q(r)|
\le C_s\|r\|_{L^2}\|Ar\|_Y
}
\qquad (r\in Q_hX).
\tag{7}
\]

Its constant is uniform over the horizontal Fourier blocks. Equation (7) is
an imported B213 theorem rather than a result reproved here. In particular,
the diagonal inequality does **not** by itself furnish a globally defined
bounded graph factor, nor a separately bounded polarization of such a
pairing. At a simple critical root, the pole cancellation in B213 couples the
two occurrences of the same field. The proof below therefore uses only (7)
for diagonal terms and the explicit stress polarization (5) for cross terms.

B213 states the estimate first for smooth solenoidal fields. It extends to all
of `Q_hX` without an additional hypothesis. Indeed, smooth mean-zero
solenoidal fields in `Q_hX` are dense in `Q_hX`; `A:X\to Y` is continuous;
and (4) makes `mathcal Q` continuous under `L2` convergence by the
`L2 times L2 to L1` product estimate. Applying B213 to a smooth approximating
sequence and passing to the limit gives exactly (7).

## 2. Exact kernel projection and compactness modulus

On `Q_hX`, define `P_K` by retaining only the streamwise-zero first
component:

\[
P_Kq=(q_1^{\xi=0}(y,z),0,0).
\tag{8}
\]

Because `Q_hq=q`, the retained scalar has zero `y` average. As an orthogonal
Fourier projection in every inhomogeneous Sobolev norm, it obeys

\[
\|P_Kq\|_W\le \|q\|_W,
\qquad W\in\{X,Z,Y\}.
\tag{9}
\]

The B208 kernel theorem gives

\[
\ker(A|_{Q_hX})=\operatorname{Range}P_K
=\{H(y,z)e_1:\langle H\rangle_y=0\}.
\tag{10}
\]

For `t\ge0`, define the lower-norm inverse modulus

\[
\omega_s(t)=\sup\left\{
\|(I-P_K)q\|_Z:
q\in Q_hX,
\ \|q\|_X\le1,
\ \|Aq\|_Y\le t
\right\}.
\tag{11}
\]

The modulus is finite and nondecreasing. More importantly,

\[
\boxed{\lim_{t\downarrow0}\omega_s(t)=0.}
\tag{12}
\]

To prove (12), suppose instead that `t_j\to0` and admissible `q_j` satisfy

\[
\|(I-P_K)q_j\|_Z\ge\varepsilon_0>0.
\]

The `X` unit ball is weakly compact. After passing to a subsequence,
`q_j` converges weakly in `X`. Rellich compactness makes the same subsequence
converge strongly in `Z` to a limit `q`. Continuity of `A:X\to Y` and
`Aq_j\to0` give `Aq=0`, while `Q_hq=q`. Equation (10) yields `P_Kq=q`.
Boundedness of `P_K` on `Z` then gives

\[
(I-P_K)q_j\longrightarrow(I-P_K)q=0
\quad\hbox{in }Z,
\]

which is the required contradiction.

This proof is qualitative. Compact embedding supplies no power-law rate for
`omega_s`.

## 3. Critical-root cancellation lemma

The following lemma is the quantitative form of the B208 cubic
polarization.

**Lemma.** Let

\[
h=H(y,z)e_1\in\operatorname{Range}P_K,
\qquad
\alpha=(U(z),G(z),0)\in\Pi_hX,
\]

and let `p in Q_hX`, `tau>0`, and

\[
\mathfrak y=\frac{Ap}{\tau}.
\]

Then

\[
\boxed{
\left|\frac{2}{\tau}\mathcal Q_2(h,p)\right|
\le C_s\|h\|_Z\|\mathfrak y+B(\alpha,h)\|_Y.
}
\tag{13}
\]

Let `P_x` be the Fourier projection to `xi=0`. Since `h` is independent of
`x`, the full `x` average in (5) gives the exact extraction

\[
\mathcal Q_2(h,p)=\mathcal Q_2(h,P_xp).
\]

Put `q=P_xp/tau`. The projection `P_x` commutes with `A`, and on this block,

\[
(Aq)_1=-f'q_3,
\qquad
B(\alpha,h)=-G\partial_yH\,e_1.
\tag{14}
\]

By (5), every normalization factor is

\[
\frac{2}{\tau}\mathcal Q_2(h,p)
=2\mathcal Q_2(h,q)
=\frac49\left\langle g_0'Hq_3\right\rangle_{y,z}.
\tag{15}
\]

Put

\[
e=P_x\mathfrak y+B(\alpha,h).
\]

Because $B(\alpha,h)$ already lies in the $\xi=0$ block,
$e=P_x(\mathfrak y+B(\alpha,h))$; hence $\|e\|_Y$ is no larger than the
rightmost norm in (13).

Averaging its first component against `H` in the periodic `y` coordinate gives

\[
\begin{aligned}
E(z)&=\langle He_1\rangle_y\\
&=-f'\langle Hq_3\rangle_y
-G\langle H\partial_yH\rangle_y\\
&=-f'\langle Hq_3\rangle_y.
\end{aligned}
\tag{16}
\]

The last equality is periodic integration in `y`. Hence

\[
\frac{2}{\tau}\mathcal Q_2(h,p)
=-\frac49\left\langle\frac{g_0'}{f'}E\right\rangle_z.
\tag{17}
\]

Here

\[
f'=-\sin z(1+4\cos z).
\tag{18}
\]

All its zeros are simple: `z=0`, `z=pi`, and the two points
`cos z=-1/4`. The ratio `g_0'/f'` extends smoothly at `0` and `pi`, with
limits `9/10` and `5/2`, respectively. It has simple poles at the two points
`cos z=-1/4`. Equation (16) shows that `E` vanishes at every zero of `f'`.
The one-dimensional Hardy estimate in a root chart therefore gives

\[
\left|\left\langle\frac{g_0'}{f'}E\right\rangle_z\right|
\le C_s\|E\|_{H^1_z}.
\tag{19}
\]

Since `s>3/2`, Sobolev multiplication, horizontal averaging, and (16) give

\[
\|E\|_{H^1_z}
\le C_s\|H\|_{H^{s+1}_{y,z}}\|e\|_{H^s_{y,z}}
\le C_s\|h\|_Z\|\mathfrak y+B(\alpha,h)\|_Y.
\tag{20}
\]

Equations (17)--(20) prove (13). No principal value is used: the numerator
has the exact trace zero required at both poles.

If `Ap=-tau B(alpha,h)`, (13) reduces to

\[
\mathcal Q_2(h,p)=0.
\tag{21}
\]

This is precisely the scalar polarization of B208's
`Pi_h B(h,k)=0`; it is not an identity for arbitrary non-range data.

## 4. Uniform supercubic modulus for exact roots

**Theorem.** There are `\delta_0>0` and `C_s<\infty` such that every exact
root `(v,beta)` of (2) with

\[
0<\delta=\|v-v_0\|_X\le\delta_0
\]

obeys

\[
\boxed{
|\beta|
\le C_s\delta^3
\left(\omega_s(C_s\delta)+\delta^2\right).
}
\tag{22}
\]

Consequently,

\[
\boxed{
\sup_{\substack{F(v,\beta)=0\\0<\|v-v_0\|_X\le\delta}}
\frac{|\beta|}{\|v-v_0\|_X^3}
\longrightarrow0
\quad\hbox{as }\delta\downarrow0.
}
\tag{23}
\]

To prove this, decompose

\[
v=v_0+a+r,
\qquad a=\Pi_h(v-v_0),
\qquad r=Q_hv.
\tag{24}
\]

Horizontal frequency conservation gives the exact equations

\[
\beta d(v)=\mathcal Q(r),
\qquad d(v)=\ell(m(v)),
\tag{25}
\]

and

\[
Ar=\beta(L-\lambda(v))r-B(a,r)-Q_hN(r).
\tag{26}
\]

Shrink `\delta_0` so that `|d(v)|\ge1/2`. From (7), (25), (26), and the
standard products `X\times X\to Y`, one first obtains

\[
|\beta|
\le C_s\|r\|_{L^2}\|Ar\|_Y
\le C_s\bigl(|\beta|\delta^2+\delta^3\bigr).
\]

After a second shrinking of `delta_0`,

\[
|\beta|\le C_s\delta^3.
\tag{27}
\]

Normalize

\[
\alpha=\frac a\delta,
\qquad
\rho=\frac r\delta,
\qquad
h=P_K\rho,
\qquad
p=(I-P_K)\rho.
\tag{28}
\]

Then `\|\alpha\|_X,\|\rho\|_X\le1`, `Ah=0`, and (26) becomes

\[
A\rho
=\beta(L-\lambda(v))\rho
-\delta B(\alpha,\rho)
-\delta Q_hN(\rho).
\tag{29}
\]

Equations (27)--(29) imply

\[
\|A\rho\|_Y\le C_s\delta.
\tag{30}
\]

By (11),

\[
\|p\|_Z\le\omega_s(C_s\delta).
\tag{31}
\]

Put

\[
\mathfrak y=\frac{A\rho}{\delta}.
\tag{32}
\]

Equation (29) and (27) show `\|\mathfrak y\|_Y\le C_s`. Since `N(h)=0`, expanding
`rho=h+p` gives the exact residual identity

\[
\begin{aligned}
\mathfrak y+B(\alpha,h)
={}&\frac\beta\delta(L-\lambda(v))\rho
-B(\alpha,p)\\
&-Q_hB(h,p)-Q_hN(p).
\end{aligned}
\tag{33}
\]

The multiplication estimates in `Z`, (27), and (31) yield

\[
\|\mathfrak y+B(\alpha,h)\|_Y
\le C_s\left(\delta^2+\omega_s(C_s\delta)\right).
\tag{34}
\]

Finally, `rho=h+p`, `mathcal Q(h)=0`, and (5) give the exact normal-form
decomposition

\[
\frac{\beta d(v)}{\delta^3}
=\frac{\mathcal Q(\rho)}\delta
=\frac{2\mathcal Q_2(h,p)}\delta
+\frac{\mathcal Q(p)}\delta.
\tag{35}
\]

The polarized term is bounded by the cancellation lemma with `tau=delta`
and (34). For the diagonal remainder, since
$Ap=A\rho=\delta\mathfrak y$, equations (7), (31), and
$\|\mathfrak y\|_Y\le C_s$ give

\[
\frac{|\mathcal Q(p)|}\delta
\le C_s\|p\|_{L^2}\|\mathfrak y\|_Y
\le C_s\omega_s(C_s\delta).
\]

Using `|d(v)|\ge1/2` proves (22). Equation (12) then proves (23).

The important distinction is that (23) is uniform little-`o`, not merely a
statement along a preselected smooth curve. It still supplies no explicit
power beyond three.

## 5. Formal quartic corrector and its singular domain

The B208 Taylor cancellation has an explicit field-level normal form on its
range-compatible domain. Let

\[
\alpha=(U(z),G(z),0),
\qquad h=H(y,z)e_1,
\]

and suppose

\[
W=-\frac{G\partial_yH}{f'}
\tag{36}
\]

extends smoothly and periodically across every zero of `f'`. Since `H` has
zero `y` average, so does `W`. Define

\[
\mathcal C_3(\alpha,h)=W,
\qquad
\mathcal C_2(\alpha,h)=-\partial_y^{-1}\partial_zW,
\qquad
\mathcal C_1(\alpha,h)=0.
\tag{37}
\]

Then `\mathcal C` is divergence free and

\[
A\mathcal C(\alpha,h)
=-f'W e_1
=G\partial_yH e_1
=-B(\alpha,h).
\tag{38}
\]

Moreover,

\[
f'\langle HW\rangle_y
=-G\langle H\partial_yH\rangle_y=0.
\]

Continuity across the roots gives `\langle HW\rangle_y=0` everywhere, and
therefore

\[
\mathcal Q_2(h,\mathcal C(\alpha,h))=0.
\tag{39}
\]

Thus, if a genuine Taylor expansion has

\[
r=\varepsilon h+\varepsilon^2\mathcal C(\alpha,h)+\zeta,
\qquad \|\zeta\|=O(\varepsilon^3),
\]

then direct polarization of `\mathcal Q` makes its quadratic and cubic terms
zero, leaving `\mathcal Q(r)=O(\varepsilon^4)`. This recovers B208's
`beta'''(0)=0` without hiding the corrector.

The construction is not a bounded normal form on an `X` neighborhood. For
example, take

\[
G(z)=\cos z,
\qquad H(y,z)=\sin y.
\]

At a root `cos z=-1/4` of `f'`, the numerator in (36) is nonzero. Hence no
continuous `W`, and therefore no `X` corrector, solves (38). More generally,
`f'` has four simple zeros. Even after imposing the required trace zero,
division by a simple root has the Sobolev cost

\[
u\in H^{s+1},\ u(z_j)=0
\quad\Longrightarrow\quad
\frac{u}{f'}\in H^s.
\tag{40}
\]

Here `u=G\partial_yH` is naturally only in `H^{s+1}` for `X` inputs.
Equation (37) then differentiates once in `z`; `\partial_y^{-1}` is bounded
on the nonzero `y` modes but does not recover an isotropic vertical
derivative. Thus the second component is naturally only in `H^{s-1}`, far
below the required `X=H^{s+2}`. Extra trace divisibility and extra derivatives
can make an individual smooth Taylor jet legal, but there is no bounded
bilinear map

\[
\mathcal C:X\times X\longrightarrow X
\]

defined by (36)--(38) on a full neighborhood.

## 6. Exact no-go for a linear compactness rate

A quartic conclusion from (22) would follow if one could prove

\[
\omega_s(t)\le Ct.
\tag{41}
\]

Ordinary compactness cannot give (41). Use the sealed B211 double-root
toroidal quasimodes

\[
q_\varepsilon^{\rm raw}
=(0,\phi((z-\pi)/\varepsilon)\sin x,0),
\]

and normalize them to `\|q_\varepsilon\|_X=1`. They lie in `Q_hX`, have
`P_Kq_\varepsilon=0`, and localized Sobolev scaling gives

\[
\|Aq_\varepsilon\|_Y\asymp\varepsilon^4,
\qquad
\|q_\varepsilon\|_Z\asymp\varepsilon.
\tag{42}
\]

Consequently, for fixed positive constants `c,C`,

\[
\omega_s(C\varepsilon^4)\ge c\varepsilon.
\tag{43}
\]

Along `t=C\varepsilon^4`, this is the lower bound

\[
\omega_s(t)\ge c' t^{1/4}.
\tag{44}
\]

In particular, `omega_s(t)=O(t)` is false. This is a precise obstruction to
turning the compactness step in Section 4 into a quartic estimate.

The quasimodes in (42) are toroidal and satisfy

\[
N(q_\varepsilon)=0,
\qquad \mathcal Q(q_\varepsilon)=0.
\]

Therefore (44) is not a counterexample to a more refined, stress-aware
quartic normal form. It proves only that such a result must quotient or
cancel the toroidal null sector rather than rely on distance to the full
kernel and ordinary compactness.

## 7. Exact next gate

The next falsifiable gate is one of the following.

1. Prove a stress-aware replacement for (41) after removing both the exact
   kernel and the toroidal nonlinear-null quasimodes. Its rate must be at
   least linear to turn (22) into `|beta|<=C delta^4`.
2. Construct a mixed poloidal/kernel quasimode for which the normal-form
   pairing in (35) is nonzero and decays more slowly than linearly in the
   residual. Such a family would obstruct the quartic route itself, rather
   than only its generic compactness proof.
3. Establish extra range compatibility for exact roots that makes the
   singular corrector (36)--(37) bounded in `X`. This must include explicit
   trace conditions at all four zeros of `f'` and the missing derivative
   ledger.

## Truth boundary

B214 proves the supercubic modulus (22) and uniform little-`o` statement (23),
using the sealed B213 diagonal estimate. It recovers the cubic Taylor
cancellation on range-compatible smooth jets and proves that ordinary
compactness has no linear inverse modulus.

B214 does **not** prove an `O(delta^4)` bound, exclude a flat smooth branch,
produce a nonzero stationary root, establish local isolation, control a
Navier--Stokes trajectory, prove global regularity, or solve the Clay
Navier--Stokes problem.

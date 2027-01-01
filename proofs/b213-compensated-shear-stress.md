# B213: compensated shear-stress theorem

## Status

**SEALED THEOREM SCOPE.**  The cutoff-uniform weighted transmission estimate
is proved below by a meromorphic multiplier.  The proof does not invert the
Rayleigh operator and does not use the tentative maximal-weak-kernel route
retained later as failed-route history.  The result is a local stationary
eigenstate theorem, not a trajectory or global-regularity theorem.

## 1. Setting and target

On the standard periodic cube put

\[
 f(z)=\cos z+\cos2z,\qquad v_0=f(z)e_1,
\]

\[
 g_0=(L-\lambda_0)v_0
 =\frac32(\cos2z-\cos z)e_1,\qquad \lambda_0=\frac52,
\]

and

\[
 A h=DN(v_0)h=-P\bigl(f\partial_xh+f'h_3e_1\bigr).
\]

Let \(\Pi_h\) be full averaging in \((x,y)\).  The compensated estimate proved
in this packet is

\[
 \boxed{
 |(\Pi_hN(h),g_0)|
 \le C_s\|h\|_{L^2}\|Ah\|_{H^s},\qquad s>\frac32,
 } \tag{1}
\]

for smooth, mean-zero, divergence-free fields with zero horizontal-average
block.  The constant must be independent of every Fourier cutoff and every
horizontal block.

The regularity index in (1) is load-bearing.  The proof chooses
\(\sigma\in(1/2,\min\{s-1,1\})\).  The inequality
\(H^\sigma(\mathbb T)\hookrightarrow C^{0,\alpha}(\mathbb T)\), with
\(0<\alpha<\sigma-1/2\), makes division by each simple-root coordinate
integrable.  This is exactly where \(s>3/2\) enters.  The proof makes no
endpoint claim.

## 2. Exact block reduction

Fix a horizontal mode

\[
 (\xi,\eta)\in\mathbb Z^2,\qquad \xi\ne0,qquad
 \kappa=(\xi^2+\eta^2)^{1/2}.
\]

Use the horizontal orthonormal frame

\[
 e_\parallel=\frac1\kappa(\xi,\eta,0),\qquad
 e_\perp=\frac1\kappa(-\eta,\xi,0),
\]

and write the block coefficient as

\[
 h=u_\parallel e_\parallel+t e_\perp+w e_3.
\]

Define the vertical block energy norm before using it:

\[
 \|w\|_{E_\kappa}^2
 =\|w\|_{L^2(\mathbb T_z)}^2
 +\kappa^{-2}\|w'\|_{L^2(\mathbb T_z)}^2. \tag{2a}
\]

Incompressibility is exactly

\[
 u_\parallel=\frac{i}{\kappa}w',\qquad
 h_1=\frac{i\xi}{\kappa^2}w'-\frac\eta\kappa t. \tag{2}
\]

Before Leray projection the linearized force is

\[
 F=i\xi f h+f'w e_1,
\qquad Ah=-PF. \tag{3}
\]

The transverse component is untouched by pressure:

\[
 (Ah)_\perp=-i\xi f t+\frac\eta\kappa f'w. \tag{4}
\]

Define the Rayleigh residual

\[
 R_\kappa w=f(w''-\kappa^2w)-f''w. \tag{5}
\]

Taking curl removes Leray projection and gives, up to the harmless orientation
sign of \(e_\perp\),

\[
 (\operatorname{curl}Ah)_\perp=\frac\xi\kappa R_\kappa w. \tag{6}
\]

Consequently

\[
 \|R_\kappa w\|_{H^{s-1}}
 \le \frac\kappa{|\xi|}\|Ah\|_{H^s}. \tag{7}
\]

Here and below a scalar \(H^r\) norm is the one-dimensional vertical norm.
It is bounded by the isotropic three-dimensional block norm, so the constant
in (7) is independent of the horizontal frequency.

For a real field, the pair of conjugate blocks contributes

\[
 Q_{\xi,\eta}(h)
 =2c_T\int_{\mathbb T}g_0'(z)
 \operatorname{Re}(w\overline{h_1})\,dz, \tag{8}
\]

where \(c_T>0\) is the fixed horizontal Parseval factor.  With

\[
 J=\operatorname{Im}(w'\overline w),\qquad
 Z=\operatorname{Re}(w\overline t),
\]

equations (2) and (8) become

\[
 Q_{\xi,\eta}(h)
 =-2c_T\int g_0'
 \left(\frac\xi{\kappa^2}J+\frac\eta\kappa Z\right)dz. \tag{9}
\]

## 3. Exact transverse compensation

There is no Rayleigh inversion in the \(Z\) term.  From (4),

\[
 \operatorname{Re}\bigl((Ah)_\perp\overline t\bigr)
 =\frac\eta\kappa f'Z, \tag{10}
\]

and

\[
 \operatorname{Im}\bigl(w\overline{(Ah)_\perp}\bigr)
 =\xi fZ. \tag{11}
\]

Choose a smooth partition \(\chi_{f'}+\chi_f=1\) such that

- \(g_0'/f'\) is smooth and bounded on \(\operatorname{supp}\chi_{f'}\);
- \(|f|\) has a positive lower bound on \(\operatorname{supp}\chi_f\).

Such a partition exists by the exact root ledger in Section 5.  Equations
(10)--(11), \(|\eta|/\kappa\le1\), and \(|\xi|\ge1\) give

\[
 \left|\frac\eta\kappa\int g_0'Z\right|
 \le C\|h\|_{L^2}\|Ah\|_{L^2}. \tag{12}
\]

This constant is uniform in \((\xi,\eta)\).

## 4. Exact cohomological multiplier

For a real smooth scalar \(a(z)\), define

\[
 T_a h=ah+\frac{i a'w}{\kappa}e_\parallel. \tag{13}
\]

The correction is chosen so that \(T_a h\) is exactly divergence free, and

\[
 \|T_a h\|_{L^2}
 \le C_a\|h\|_{L^2},\qquad \kappa\ge1. \tag{14}
\]

Direct substitution into (3) gives

\[
 \operatorname{Re}(F,T_a h)
 =-\int\left[
 \frac\xi{\kappa^2}(af)'J
 +\frac\eta\kappa af'Z
 \right]dz. \tag{15}
\]

Since \(T_a h\) is divergence free, pressure drops exactly:

\[
 (Ah,T_a h)=-(F,T_a h). \tag{16}
\]

Thus (15) is an exact blockwise cohomological factorization, modulo a scalar
phase-current remainder and the already-controlled transverse remainder.
Equivalently, Euler energy cancellation gives the coordinate-free identity

\[
 (N(h),g_0)=-(DN(g_0)h,h), \tag{17}
\]

so (1) is relative form boundedness of \(DN(g_0)\) by \(DN(v_0)\).

## 5. Exact root ledger

The factorization

\[
 f=(2\cos z-1)(\cos z+1)
\]

gives simple roots at \(z=\pm\pi/3\) and a double root at \(z=\pi\).
At the simple roots,

\[
 |f'|=\frac{3\sqrt3}{2},\qquad f''=\frac32,qquad
 |g_0'|=\frac{3\sqrt3}{4},\qquad \frac{g_0'}{f'}=\frac12.
\]

At the double root, with \(q=z-\pi\),

\[
 f=-\frac32q^2+O(q^4),\qquad
 f'=-3q+O(q^3),\qquad
 g_0'=-\frac{15}{2}q+O(q^3),
\]

so \(g_0'/f'\to5/2\).  The remaining zeros of \(f'\) are

\[
 z=0,\ \pi,\quad\hbox{and}\quad \cos z=-\frac14.
\]

At zero, \(g_0'/f'\to9/10\) and \(f(0)=2\).  At
\(\cos z=-1/4\), one has \(f=-9/8\), so division by \(f\) in (11) is
uniformly safe.  This proves the partition assertion used in Section 3.

## 6. Closed weighted transmission estimate

The phase-current term has an exact factorization that avoids Rayleigh
inversion.  Define the meromorphic periodic coefficient

\[
 p(z)=\frac{g_0(z)-3}{f(z)}
 =\frac32\,\frac{2\cos z-3}{2\cos z-1}. \tag{18}
\]

The second expression follows from

\[
 g_0-3=\frac32(\cos z+1)(2\cos z-3),\qquad
 f=(\cos z+1)(2\cos z-1).
\]

Thus the apparent double pole at \(z=\pi\) cancels exactly.  The only poles
of \(p\) are simple poles at

\[
 z_+=\frac\pi3,\qquad z_-=-\frac\pi3. \tag{19}
\]

For a smooth complex scalar \(w\), put

\[
 H=\operatorname{Im}(R_\kappa w\,\overline w).
\]

All zero-order terms in \(R_\kappa\) have real coefficients, and hence

\[
 H=f\operatorname{Im}(w''\overline w)=fJ'. \tag{20}
\]

Multiplying by (18) and integrating by parts on the circle gives the exact
identity

\[
 \boxed{
 \int_{\mathbb T}g_0'J\,dz
 =-\int_{\mathbb T}pH\,dz.
 } \tag{21}
\]

Although \(p\) has two poles, the right side is an ordinary improper
integral, not a principal value.  Indeed, at either root \(z_j\), smoothness
and the definition of \(R_\kappa\) give

\[
 R_\kappa w(z_j)=-f''(z_j)w(z_j)=-\frac32w(z_j),
\]

and therefore

\[
 H(z_j)=\operatorname{Im}\left(-\frac32
 w(z_j)\overline{w(z_j)}\right)=0. \tag{22}
\]

The needed local statement is elementary but contains the entire regularity
threshold.

**Pole lemma.**  Let \(p\) be a smooth periodic function away from finitely
many simple poles \(z_j\).  If \(U\in H^\sigma(\mathbb T)\),
\(\sigma>1/2\), and \(U(z_j)=0\) at every pole, then

\[
 \left|\int_{\mathbb T}pU\,dz\right|
 \le C_{p,\sigma}\|U\|_{H^\sigma}. \tag{PL}
\]

To prove it, choose \(0<\alpha<\sigma-1/2\).  One-dimensional Sobolev
embedding gives, in a signed coordinate \(q=z-z_j\),

\[
 |U(z_j+q)|
 \le C_{\sigma,\alpha}|q|^\alpha\|U\|_{H^\sigma}.
\]

Consequently, for any fixed smooth root-chart cutoff \(\chi_j\),

\[
 \left|
 \int\chi_j(q)\frac{U(z_j+q)}q\,dq
 \right|
 \le C_{\sigma,\alpha}\|U\|_{H^\sigma}
 \int_0^\rho q^{\alpha-1}\,dq
 \le C_{\sigma,\chi_j}\|U\|_{H^\sigma}. \tag{23}
\]

Writing \(p\) as a bounded smooth remainder plus its finitely many cutoff
principal parts proves (PL).  Notice that the integral is absolutely
convergent; no cancellation across a pole is used.

Apply the lemma as follows.  For definiteness, fix

\[
 \sigma=\frac{\frac12+\min\{s-1,1\}}2,
 \qquad \frac12<\sigma<\min\{s-1,1\}.
\]

The residues of (18) in the signed coordinates \(q_j=z-z_j\) are explicit:

\[
 c_+=\lim_{q_+\to0}q_+p(z_++q_+)=\sqrt3,
 \qquad
 c_-=-\sqrt3.
\]

With disjoint cutoffs equal to one near the roots,

\[
 p_{\rm reg}=p-\sum_{j\in\{+,-\}}c_j\frac{\chi_j(q_j)}{q_j}
\]

extends to a smooth bounded periodic function.  Applying (23) to \(H\),
or directly applying (PL), and using (22), gives

\[
 \left|\int pH\right|
 \le C_\sigma\|H\|_{H^\sigma}. \tag{24}
\]

The one-dimensional Sobolev product theorem

\[
 H^\sigma\cdot H^1\longrightarrow H^\sigma,
 \qquad \frac12<\sigma\le1,
\]

then gives

\[
 \|H\|_{H^\sigma}
 \le C_\sigma\|R_\kappa w\|_{H^\sigma}\|w\|_{H^1}. \tag{25}
\]

Because \(\kappa\ge1\),

\[
 \|w\|_{H^1}
 \le C\kappa\|w\|_{E_\kappa}. \tag{26}
\]

Equations (21), (24)--(26), and
\(\|R_\kappa w\|_{H^\sigma}\le
\|R_\kappa w\|_{H^{s-1}}\) prove the scalar transmission estimate

\[
 \boxed{
 \left|\int g_0'J\right|
 \le C_s\kappa\|w\|_{E_\kappa}
 \|R_\kappa w\|_{H^{s-1}}.
 } \tag{27}
\]

The constant is independent of \(\kappa\), every vertical Fourier cutoff,
and the manner in which a weak transmission profile is smoothed.

Multiplying (27) by the coefficient \(|\xi|/\kappa^2\) in (9), then using
(7), gives

\[
 \left|
 \frac\xi{\kappa^2}\int g_0'J
 \right|
 \le C_s\|w\|_{E_\kappa}\|Ah\|_{H^s}
 \le C_s\|h\|_{L^2}\|Ah\|_{H^s}. \tag{28}
\]

Combining (28) with the transverse estimate (12) proves the block
estimate (1) for every \(\xi\ne0\).

### Why there are no cutoff commutators

The cutoffs in (23) decompose the fixed scalar coefficient \(p\); they are
never applied to \(w\) and never commuted through \(R_\kappa\).  Therefore
the usual terms

\[
 [R_\kappa,\chi]w=f(\chi''w+2\chi'w')
\]

do not occur.  Their absence is an exact feature of (21), not an omitted
estimate.

### Weak kernels, double-root concentration, and large \(\kappa\)

No quotient by a weak kernel is required.  If a normalized smooth sequence
approaches any weak transmission state and
\(R_\kappa w_n\to0\) in \(H^\sigma\), then (27) directly forces its weighted
phase current to zero.  At the double root, \(p\) is smooth, so even the
normalized truncated \(q^{-1}\) profiles described in Section 7 are covered
by the regular part of (24).

There is also no hidden large-horizontal-frequency limit.  All
\(\kappa\)-dependence is displayed in (26), and its single factor \(\kappa\)
cancels exactly against \(|\xi|/\kappa^2\) from (9) and
\(\kappa/|\xi|\) from (7).  Thus the rescaled simple- and double-root models
cannot change the constant in (28).

## 7. Superseded quotient route and its exact defect

The direct factorization above is necessary because the more obvious
Rayleigh-quotient route is too strong.  If \(\mathcal K_\kappa\) denotes a
fixed finite-dimensional candidate periodic \(H^1\) weak kernel, the estimate

\[
 \operatorname{dist}_{E_\kappa}(w,\mathcal K_\kappa)
 \le C_s\|R_\kappa w\|_{H^{s-1}} \tag{Q1}
\]

fails for \(3/2<s<2\).  Near the double root, set \(q=z-\pi\), fix
\(\kappa=1\), and smoothly truncate

\[
 w_\delta(q)=\delta^{3/2}q^{-1}
\]

on \(\delta<|q|<\rho\).  Direct scaling of the inner smoothing layer gives

\[
 \|w_\delta\|_{E_1}\asymp1,
 \qquad
 \|R_1w_\delta\|_{H^{s-1}}
 \lesssim\delta^{2-s}+O(\delta^{3/2}). \tag{Q2}
\]

Moreover \(w_\delta\rightharpoonup0\) weakly in \(H^1\), so its projection
onto any fixed finite-dimensional \(\mathcal K_1\) tends to zero, whereas
\(\|w_\delta\|_{E_1}\asymp1\).  Hence the excluded indicial branch destroys
(Q1) below \(s=2\).  It does not affect (27): the multiplier \(p\) is bounded
at the double root, and (27) estimates the phase current rather than the full
distance to a kernel.

This also explains why no weak-kernel projection appears in the completed
proof.  At a simple root, smoothing the \(q\log|q|\) weak branch creates a
residual trace.  Equations (22)--(25) measure exactly that trace once
\(s-1>1/2\).  At the double root, no division occurs.  Thus all weak-kernel
and concentration defects relevant to the quadratic form are handled without
asserting a dimension or closed-range theorem for the maximal weak kernel.

## 8. Block summation

For a real field, use the half-lattice

\[
 \Lambda_+
 =\{(\xi,\eta)\in\mathbb Z^2:\xi>0\}
 \cup\{(0,\eta):\eta>0\}. \tag{32}
\]

Each element represents its conjugate pair exactly once.  Thus the
\(Q_{\xi,\eta}\) defined in (8) is summed over \(\Lambda_+\), never over both
a block and its conjugate.

For a block coefficient, orthogonality of the frame in Section 2 gives

\[
 \|h_{\xi,\eta}\|_{L^2}^2
 =\|t\|_{L^2}^2+\|w\|_{E_\kappa}^2. \tag{33}
\]

Equations (12) and (28) therefore yield

\[
 |Q_{\xi,\eta}(h)|
 \le C_s\|h_{\xi,\eta}\|_{L^2}
 \|(Ah)_{\xi,\eta}\|_{H^s} \tag{34}
\]

with the same constant for all \(\xi\ne0\), all \(\eta\), and all vertical
frequencies.  Horizontal Fourier orthogonality and Cauchy--Schwarz give

\[
 \sum_{\xi>0,\eta}|Q_{\xi,\eta}(h)|
 \le C_s
 \left(\sum_{\xi>0,\eta}
 \|h_{\xi,\eta}\|_{L^2}^2\right)^{1/2}
 \left(\sum_{\xi>0,\eta}
 \|(Ah)_{\xi,\eta}\|_{H^s}^2\right)^{1/2}. \tag{35}
\]

This proves (1) on all nonzero-streamwise blocks with no cutoff-dependent
constant.

## 9. The streamwise-zero blocks

If \(\xi=0\) and \(\eta\ne0\), then Leray leaves the first component and

\[
 Ah=-f'w e_1. \tag{37}
\]

At \(z=0,\pi\), the ratio \(g_0'/f'\) is smooth.  At the two roots
\(\cos z=-1/4\), \(f'\) has a simple zero while \(g_0'\ne0\).  Put
\(q=f'w\).  Since \(q\in H^1\) and \(q(z_*)=0\), the local Hardy estimate

\[
 \left\|\frac{q}{z-z_*}\right\|_{L^2}
 \le C\|q\|_{H^1}
\]

at those two roots, together with the bounded part of \(g_0'/f'\), gives

\[
 \|g_0'w\|_{L^2}
 \le C\|f'w\|_{H^1}. \tag{38}
\]

Therefore

\[
 |Q_{0,\eta}(h)|
 \le C\|h\|_{L^2}\|Ah\|_{H^1}, \tag{39}
\]

which is stronger than needed.  The exact \(\xi=0\) kernel has \(w=0\), so
its quadratic contribution vanishes.

Summing the \(\xi=0,\eta>0\) representatives in \(\Lambda_+\) and applying
Cauchy--Schwarz gives

\[
 \sum_{\eta>0}|Q_{0,\eta}(h)|
 \le C_s
 \left(\sum_{\eta>0}\|h_{0,\eta}\|_{L^2}^2\right)^{1/2}
 \left(\sum_{\eta>0}\|(Ah)_{0,\eta}\|_{H^s}^2\right)^{1/2}. \tag{39a}
\]

Combining (35) and (39a) proves the full estimate (1).

## 10. Cubic full-root consequence

Consider the exact eigenstate equation

\[
 N(v)=\beta m(v),\qquad m(v)=(L-\lambda(v))v.
\]

Let a root near the base be decomposed as

\[
 v=S+r,\qquad S=\Pi_hv,\qquad r=(I-\Pi_h)v,\qquad a=S-v_0.
\]

Horizontal frequency conservation gives

\[
 \Pi_hN(v)=\Pi_hN(r). \tag{40}
\]

Define the symmetric cross term by

\[
 B(a,r):=DN(a)r.
\]

The nonzero-horizontal equation is exactly

\[
 Ar
 =\beta(L-\lambda(v))r-B(a,r)-(I-\Pi_h)N(r). \tag{41}
\]

For \(X=H^{s+2}\), Sobolev multiplication gives

\[
 \|Ar\|_{H^s}
 \le C_s\left(
 |\beta|\|r\|_X+\|a\|_X\|r\|_X+\|r\|_X^2
 \right). \tag{42}
\]

Let \(\ell(y)=(\Pi_hy,g_0)/\|g_0\|_2^2\).  Near the base,
\(|\ell(m(v))|\ge1/2\), so (1), (40), and the root equation imply

\[
 |\beta|
 \le C_s\|r\|_{L^2}\|Ar\|_{H^s}. \tag{43}
\]

Put

\[
 \varepsilon=\|r\|_X,\qquad
 \delta=\|v-v_0\|_X.
\]

Equations (42)--(43) give

\[
 |\beta|
 \le C_s\left(
 |\beta|\varepsilon^2+\|a\|_X\varepsilon^2+\varepsilon^3
 \right). \tag{44}
\]

After shrinking the neighborhood and absorbing the first term,

\[
 \boxed{
 |\beta|
 \le C_s\varepsilon^2(\|a\|_X+\varepsilon)
 \le C_s\delta^3.
 } \tag{45}
\]

Thus the compensated estimate proved here promotes B207's quadratic root-set
tangency to a cubic bound on the full infinite-dimensional exact root set.
It still does not exclude
a flat smooth branch, prove a uniform finite-mode radius, control a
Navier--Stokes trajectory, or imply global regularity.

## 11. Moving-shear defect

Treating \(DN(S)-DN(v_0)=DN(a)\) as a small operator from \(L^2\) to
\(H^s\) is invalid.  Directly,

\[
 \|DN(a)h\|_{H^s}
 \lesssim\|a\|_{W^{s+1,\infty}}\|h\|_{H^{s+1}}, \tag{46}
\]

and a high horizontal mode sees the coefficient
\(\xi a_1+\eta a_2\).  Smallness of \(a\) alone is not uniform as
\(|\eta|\to\infty\).  Equation (41), rather than perturbative inversion of
\(DN(S)\), is the derivative-safe way to use the frozen-base estimate.

## Truth boundary

This sealed packet proves the cutoff-uniform compensated estimate (1) for
\(s>3/2\).  The cubic consequence (45) concerns only nearby exact roots of
the stationary eigenstate equation.  It does not exclude a flat branch,
produce a uniform isolation radius, control a Navier--Stokes trajectory, or
solve the Navier--Stokes regularity problem.

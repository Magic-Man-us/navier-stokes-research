# B216 draft: stress-aware quartic gate

## Status

This checkpoint does not prove a quartic stationary-root estimate. It isolates
two estimates which would upgrade B214's uniform \(o(\delta^3)\) modulus to
\(O(\delta^4)\), proves the scalar weighted Hardy lemma behind the proposed
diagonal estimate, and records the exact block and trace identities that any
proof must preserve.

The two unproved estimates are labelled (D) and (M). Nothing below treats
them as theorems.

Work on the normalized periodic cube with

\[
f(z)=\cos z+\cos2z,\qquad
v_0=f(z)e_1,\qquad A=DN(v_0),
\]

\[
g_0=\frac32(\cos2z-\cos z)e_1,\qquad
\mathcal Q(p)=\frac49\langle g_0'p_3p_1\rangle.
\]

Fix \(s>3/2\) and retain the B214 spaces

\[
X=H^{s+2}_{\sigma,0},\qquad
Z=H^{s+1}_{\sigma,0},\qquad
Y=H^s_{\sigma,0}.
\]

No statement in this note concerns a Navier--Stokes trajectory.
All torus integrals and angle brackets below use normalized Haar measure;
this convention fixes the constants in the exact stress identities.

## 1. A proved scalar weighted Hardy lemma

The following lemma explains why concentration at the double zero of \(f\)
does not by itself obstruct a quadratic residual estimate for the stress.

**Lemma.** For every \(s>3/2\), there is a constant \(C_s\), depending only
on \(s\), \(f\), and \(g_0\), such that every pair of smooth periodic complex
scalars \(u,v\) satisfies

\[
\boxed{
\left|\int_{\mathbb T}g_0'(z)u(z)v(z)\,dz\right|
\le C_s\|fu\|_{H^s(\mathbb T)}
       \|fv\|_{H^s(\mathbb T)}.
}
\tag{1}
\]

The same conclusion holds with \(v\) replaced by \(\overline v\).

### Proof

Put

\[
U=fu,\qquad V=fv.
\]

The zero set of

\[
f=(\cos z+1)(2\cos z-1)
\]

consists of the two simple zeros \(z=\pm\pi/3\) and the double zero
\(z=\pi\). Choose disjoint root charts and a smooth partition of unity
subordinate to those charts and their complement.

On the complement of the root charts, \(f\) is bounded away from zero.
There

\[
\left|\int \chi\,g_0'uv\right|
\le C\|U\|_{L^2}\|V\|_{L^2}.
\tag{2}
\]

Consider a simple root and use the signed coordinate \(q=z-z_*\). Smooth
nonvanishing functions \(a,b\) satisfy

\[
f(q)=q\,a(q),\qquad g_0'(q)=b(q).
\]

Consequently

\[
g_0'uv=\frac{b(q)}{q^2a(q)^2}UV.
\tag{3}
\]

Both \(U\) and \(V\) vanish at \(q=0\). Since \(s>3/2\),
\(H^s(\mathbb T)\) embeds continuously into \(C^1(\mathbb T)\). Therefore

\[
|U(q)|\le C|q|\|U\|_{H^s},\qquad
|V(q)|\le C|q|\|V\|_{H^s}.
\tag{4}
\]

The apparent \(q^{-2}\) singularity in (3) is cancelled by (4), and

\[
\left|\int \chi\,g_0'uv\right|
\le C_s\|U\|_{H^s}\|V\|_{H^s}
\tag{5}
\]

on each simple-root chart.

At the double root, use \(q=z-\pi\). Smooth nonvanishing functions
\(a_2,b_1\) satisfy

\[
f(q)=q^2a_2(q),\qquad g_0'(q)=q\,b_1(q).
\]

Thus

\[
g_0'uv=\frac{b_1(q)}{q^3a_2(q)^2}UV.
\tag{6}
\]

Because \(f\) has a double zero,

\[
U(0)=U'(0)=V(0)=V'(0)=0.
\tag{7}
\]

Choose

\[
0<\alpha<s-\frac32.
\]

The one-dimensional embedding

\[
H^s(\mathbb T)\hookrightarrow C^{1,\alpha}(\mathbb T)
\]

and (7) give

\[
|U(q)|\le C_s|q|^{1+\alpha}\|U\|_{H^s},
\qquad
|V(q)|\le C_s|q|^{1+\alpha}\|V\|_{H^s}.
\tag{8}
\]

Substitution into (6) leaves the integrable majorant

\[
C_s|q|^{-1+2\alpha}\|U\|_{H^s}\|V\|_{H^s}.
\tag{9}
\]

Adding (2), the two estimates (5), and the double-root estimate (9) proves
(1). The proof uses absolute integrability and no principal value.
\(\square\)

The positive Hölder exponent in (8) is exactly where \(s>3/2\) enters.
This proof makes no endpoint assertion at \(s=3/2\).

## 2. Exact block reduction of the diagonal stress

Fix a nonzero horizontal block

\[
(\xi,\eta)\in\mathbb Z^2,\qquad
\xi\ne0,\qquad
\kappa=(\xi^2+\eta^2)^{1/2}.
\]

Use

\[
e_\parallel=\frac1\kappa(\xi,\eta,0),\qquad
e_\perp=\frac1\kappa(-\eta,\xi,0)
\]

and write its solenoidal coefficient as

\[
p=\frac{iw'}{\kappa}e_\parallel+t e_\perp+w e_3.
\tag{10}
\]

Define the two exact residual variables

\[
\tau=(Ap)_\perp
=-i\xi f t+\frac{\eta}{\kappa}f'w,
\tag{11}
\]

\[
R_\kappa w=f(w''-\kappa^2w)-f''w.
\tag{12}
\]

For a vertical scalar \(a\), let

\[
\|a\|_{H^r_\kappa}^2
=\sum_{n\in\mathbb Z}(1+\kappa^2+n^2)^r|\widehat a(n)|^2.
\tag{13}
\]

The pressure-free transverse identity and the curl identity imply

\[
a_\kappa:=\|\tau\|_{H^s_\kappa}
\le \|(Ap)_{\xi,\eta}\|_{H^s},
\tag{14}
\]

\[
b_\kappa:=
\frac{|\xi|}{\kappa}\|R_\kappa w\|_{H^{s-1}_\kappa}
\le C\|(Ap)_{\xi,\eta}\|_{H^s}.
\tag{15}
\]

For a real field, the conjugate pair contributes, up to the fixed normalized
Parseval factor,

\[
\mathcal Q_{\xi,\eta}(p)
=-2c_T\int g_0'
\left(
\frac{\xi}{\kappa^2}J+\frac{\eta}{\kappa}Z
\right)dz,
\tag{16}
\]

where

\[
J=\operatorname{Im}(w'\overline w),\qquad
Z=\operatorname{Re}(w\overline t).
\tag{17}
\]

### 2.1 Exact transverse residual identity

Solving (11) only algebraically gives

\[
t=\frac{i}{\xi f}
\left(\tau-\frac{\eta}{\kappa}f'w\right).
\]

The term proportional to \(f'w\) contributes only a purely imaginary
multiple of \(|w|^2\) to \(w\overline t\). Therefore

\[
\boxed{
Z=\frac1{\xi f}\operatorname{Im}(w\overline\tau).
}
\tag{18}
\]

Thus the part of \(t\) which exactly cancels the poloidal contribution in
\(\tau\) carries no transverse stress. All transverse stress is
residual-bearing.

The quotient \(g_0'/f\) has simple poles at the two simple zeros of \(f\) and
also a simple pole at its double zero. The numerator in (18) has the exact
trace cancellation needed at every pole:

- at a simple zero of \(f\), equation (11) gives
  \(\tau=(\eta/\kappa)f'w\), so
  \(w\overline\tau=(\eta/\kappa)f'|w|^2\) is real;
- at the double zero, \(f=f'=0\), so \(\tau=0\).

Hence

\[
\int\frac{g_0'}f\operatorname{Im}(w\overline\tau)
\tag{19}
\]

is an ordinary trace-cancelled improper integral, not a principal value.

### 2.2 Exact phase-current trace identity

Let

\[
p_{\rm mer}(z)=\frac{g_0(z)-3}{f(z)}
=\frac32\frac{2\cos z-3}{2\cos z-1}.
\tag{20}
\]

The double-root factor cancels in (20); its only poles are the two simple
zeros of \(f\). As in B213,

\[
\int g_0'J
=-\int p_{\rm mer}\operatorname{Im}(R_\kappa w\,\overline w).
\tag{21}
\]

At either pole,

\[
R_\kappa w=-f''w=-\frac32w,
\]

so the numerator in (21) vanishes exactly.

The cancellation survives symmetric polarization. For smooth \(u,v\), put

\[
\mathfrak b_\kappa(u,v)
=\frac12\int p_{\rm mer}
\operatorname{Im}\left(
R_\kappa u\,\overline v+
R_\kappa v\,\overline u
\right)dz.
\tag{22}
\]

At a pole the expression inside the imaginary part becomes

\[
-\frac32(u\overline v+v\overline u),
\]

which is real. Thus (22), too, has exact zero trace and requires no principal
value. This observation does not prove that \(\mathfrak b_\kappa\) is bounded
in residual norms.

## 3. The unproved diagonal gate

The exact estimate needed on every nonzero-streamwise block is

\[
\boxed{
\begin{aligned}
&\frac{|\xi|}{\kappa^2}
\left|\int g_0'J\right|
+
\frac{|\eta|}{\kappa|\xi|}
\left|
\int\frac{g_0'}f
\operatorname{Im}(w\overline\tau)
\right|\\
&\hspace{4em}\le
C_s\left(a_\kappa^2+b_\kappa^2\right),
\end{aligned}
}
\tag{D}
\]

with \(C_s\) independent of \(\xi,\eta,\kappa\), and every vertical cutoff.

Estimate (D) is not proved here. The first term requires a polarized,
residual-only version of the simple-pole Hardy estimate. One precise
subproblem is

\[
|\mathfrak b_\kappa(u,v)|
\le C_s
\|R_\kappa u\|_{H^{s-1}_\kappa}
\|R_\kappa v\|_{H^{s-1}_\kappa},
\tag{23}
\]

with the frequency weights in (D) retained in the final block estimate.
The second term requires the corresponding two-residual estimate coupling
\(\tau\) and \(R_\kappa w\). The trace identities in Sections 2.1--2.2 are
necessary for these estimates but do not imply them.

If \(p\in(I-P_K)Q_hX\), its \(\xi=0\) first component is zero. The exact
formula for \(\mathcal Q\) then gives

\[
\mathcal Q(P_xp)=0.
\tag{24}
\]

If (D) held, (14)--(16), half-lattice summation, and (24) would give

\[
\boxed{
|\mathcal Q(p)|\le C_s\|Ap\|_Y^2,
\qquad p\in(I-P_K)Q_hX.
}
\tag{25}
\]

For the normalized B214 root variables, \(Ap=A\rho=O(\delta)\).
Consequently (25) would improve the diagonal remainder to

\[
\frac{|\mathcal Q(p)|}{\delta}=O(\delta).
\tag{26}
\]

This conditional implication is exact; (25) remains unproved.

## 4. A stronger component estimate is not the right gate

Lemma (1) might suggest trying to prove

\[
\|fp_1\|_{H^s}+\|fp_3\|_{H^s}
\le C_s\|Ap\|_{H^s}.
\tag{27}
\]

Then (1) would imply (25) immediately. This route discards the exact
phase/transverse cancellation in (18)--(22), however, and finite-block
generalized eigenvalue scouts show strong growth in the putative constant as
horizontal and vertical cutoffs are increased.

For example, for \(s=1.6\), \((\xi,\eta)=(1,16)\), and vertical cutoffs
\(M=8,16,32,64\), the squared generalized quotients for (27) were

\[
18.76,\quad48.56,\quad106.96,\quad174.86.
\tag{28}
\]

This calculation is not a theorem that (27) fails. It is sufficient to reject
(27) as the proof route for this checkpoint. The stress quotient itself does
not show the same growth, so (28) is not evidence against (D).

## 5. The independent mixed gate

The diagonal estimate (25), even if proved, would not by itself close a
quartic root bound. The kernel/corrector cross term needs a separate gain.

Use the normalized B214 variables

\[
\rho=h+p,\qquad
h=H(y,z)e_1=P_K\rho,\qquad
p=(I-P_K)\rho,
\]

\[
\alpha=(U(z),G(z),0),\qquad
\delta=\|v-v_0\|_X.
\]

Define the range functional

\[
\mathfrak T_h(z)
=-\frac49\int
\frac{g_0'}{f'}
\left\langle
H(P_xz)_1
\right\rangle_y dz
\tag{29}
\]

whenever the displayed numerator has zero trace at the two poles of
\(g_0'/f'\).

Put

\[
z=Ap+\delta B(\alpha,h).
\tag{30}
\]

Since

\[
(P_xAp)_1=-f'(P_xp)_3,
\qquad
B(\alpha,h)=-G\partial_yH\,e_1,
\]

periodic integration in \(y\) gives

\[
\left\langle H(P_xz)_1\right\rangle_y
=-f'\left\langle H(P_xp)_3\right\rangle_y.
\tag{31}
\]

Thus \(z\) is trace compatible and

\[
\boxed{
\mathfrak T_h(z)=2\mathcal Q_2(h,p).
}
\tag{32}
\]

For an exact root, the normalized nonhorizontal equation gives

\[
\begin{aligned}
z={}&\beta(L-\lambda(v))\rho\\
&-\delta\left[
B(\alpha,p)+Q_hB(h,p)+Q_hN(p)
\right].
\end{aligned}
\tag{33}
\]

The individual terms on the right of (33) need not satisfy the pole trace
condition separately. Any proof which splits them before applying
\(\mathfrak T_h\) loses the exact cancellation (31).

The second missing estimate is the following root-compatible bound:

\[
\boxed{
|\mathfrak T_h(z)|
\le C_s\|h\|_Z
\left(
|\beta|+\delta\|Ap\|_Y
\right),
}
\tag{M}
\]

for normalized exact-root variables
\(\|\alpha\|_X,\|\rho\|_X\le1\), with \(z\) kept in the combined form
(30)--(33).

Estimate (M) is not proved here. B214 supplies only

\[
|\mathfrak T_h(z)|
\le C_s\|h\|_Z\|z\|_Y
\lesssim \delta\,\omega_s(C_s\delta)+\delta^3.
\]

If (M) held, B213's \(|\beta|=O(\delta^3)\) and
\(\|Ap\|_Y=O(\delta)\) would imply

\[
\frac{|2\mathcal Q_2(h,p)|}{\delta}=O(\delta).
\tag{34}
\]

Combining (26) and (34) with

\[
\frac{\beta d(v)}{\delta^3}
=\frac{2\mathcal Q_2(h,p)}{\delta}
+\frac{\mathcal Q(p)}{\delta}
\]

would yield the conditional conclusion

\[
|\beta|\le C_s\delta^4.
\]

This conclusion is not available until both (D) and (M) are proved.

## 6. Non-load-bearing finite Fourier scout

For each fixed block and vertical cutoff, the Hermitian matrix of
\(\mathcal Q\) was compared with the positive matrix of the
\(H^s\)-norm of \(A\). The reported number is

\[
\sup_{p\ne0}
\frac{|\mathcal Q_{\xi,\eta}(p)|}
{\|(Ap)_{\xi,\eta}\|_{H^s}^2}
\]

on that finite-dimensional block.

For \((\xi,\eta)=(1,0)\):

| \(s\) | \(M=8\) | \(M=16\) | \(M=32\) | \(M=64\) |
|---:|---:|---:|---:|---:|
| 1.51 | 0.267 | 0.332 | 0.383 | 0.429 |
| 1.60 | 0.211 | 0.256 | 0.287 | 0.313 |
| 2.00 | 0.094 | 0.101 | 0.104 | 0.105 |
| 3.00 | 0.017 | 0.018 | 0.018 | 0.019 |

At \(s=1.6\) and \(M=64\), increasing \(\eta\) gave:

| \(\eta\) | 0 | 1 | 4 | 16 | 64 |
|---:|---:|---:|---:|---:|---:|
| quotient | 0.313 | 0.272 | 0.157 | 0.070 | 0.009 |

These deterministic samples are consistent with (D). They do not prove
cutoff convergence, horizontal-frequency uniformity, or the infinite-
dimensional estimate, and they are not used in any conclusion.

## 7. Scaling attacks

The sealed B211 toroidal packet has \(p_3=0\), hence
\(\mathcal Q(p)=0\) exactly. It cannot obstruct (25).

At the double root, two multiplication-degenerate packets of width
\(\varepsilon\) have stress scale \(\varepsilon^2\) and residual-product
scale \(\varepsilon^{5-2s}\). Their ratio is

\[
\varepsilon^{2s-3},
\]

which tends to zero for \(s>3/2\).

For the truncated double-root \(q^{-1}\) Rayleigh packets, a polarized
phase-current pairing scales relative to the residual product like

\[
\varepsilon^{2s-2},
\]

which also tends to zero throughout the B213 range. These are scaling
checks, not proofs of (D), but they show that the already known
nonclosed-range sequences are not counterexamples.

No explicit PDE family violating (D) or (M) was found.

## Truth boundary

This checkpoint proves only the scalar weighted Hardy lemma (1) and the exact
algebraic identities (10)--(24) and (29)--(33).

- Estimate (D) is an unproved stress-aware diagonal gate.
- Estimate (M) is an unproved, independent root-compatible mixed gate.
- The finite Fourier tables and scaling attacks are non-load-bearing scouts.
- No quadratic residual theorem for \(\mathcal Q\) is certified.
- No quartic stationary-root bound or quantitative isolation radius is
  proved.
- No nonzero stationary root or branch is constructed.
- No Navier--Stokes trajectory, global-regularity, Clay, or literature-
  novelty claim is made.

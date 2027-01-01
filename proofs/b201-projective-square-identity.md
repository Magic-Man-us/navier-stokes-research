# B201: projective square identity and conditional centered-action continuation

## 1. Scope

This packet proves an exact square identity for the enstrophy-normalized shape of a
smooth periodic Navier--Stokes solution. Every upward change \(x_b=q x_a\), \(q>1\),
pays \(J\ge 2\log q\), and finite total centered action is a sufficient continuation
hypothesis. An abstract two-shell path shows that the coefficient \(2\) cannot be
improved from projective Hilbert geometry alone. An exact globally smooth periodic
Navier--Stokes shear shows that zero centered action can coexist with positive
projective speed and spectral variance.

The geometric saturator is not a Navier--Stokes trajectory. No upper bound on total
centered action is proved.

## 2. Setting and zero branch

Let \(L=-\Delta\), \(N=P(u\times\operatorname{curl}u)\), and

\[
u_t=N-\nu Lu,\qquad \nu>0.
\]

Write \((f,g)\) for the physical \(L^2\) pairing and
\((f,g)_1=(f,Lg)\) for the homogeneous \(H^1\) pairing. Define

\[
\begin{aligned}
H&=\tfrac12(u,u),& E&=\tfrac12(u,Lu),& D&=(Lu,Lu),\\
Q_3&=(Lu,L^2u),& S&=(Lu,N),& T&=(L^2u,N),
\end{aligned}
\]

and, on an interval where \(E>0\),

\[
x=\frac{D}{2E},\quad \beta=\frac{Q_3}{D},\quad V=\beta-x,
\quad C=\frac{2(T-xS)}D.
\]

The normalized shape and centered vectors are

\[
\phi=\frac{u}{\sqrt{2E}},\qquad
\alpha=\frac{S}{2E},\qquad
n=N-\alpha u,\qquad
m=Lu-xu,
\]

so that \(\|\phi\|_1^2=1\). The centered action is

\[
\mathcal A_c=\frac{(n,Ln)}{DE}\ge0.
\]

The qualification \(E>0\) is essential. A nonzero constant periodic flow has
\(E=0\), so “nonzero” by itself is insufficient. For mean-zero data, \(E=0\)
implies \(u=0\). Constant harmonic flows are a separate stationary branch.

## 3. Exact pointwise identities

The balances are

\[
E'=S-\nu D,\qquad D'=2T-2\nu Q_3.
\]

Since \(E'/(2E)=\alpha-\nu x\), differentiation gives

\[
\boxed{\phi_t=\frac{n-\nu m}{\sqrt{2E}}}.
\]

Set

\[
g=L\phi-x\phi=\frac{m}{\sqrt{2E}}.
\]

Centering and \(D=2Ex\) give

\[
(n,Ln)=DE\mathcal A_c,\qquad
(n,Lm)=T-xS=\frac{DC}{2},\qquad
(m,Lm)=Q_3-xD=DV.
\]

In particular, \(\|g\|_1^2=xV\). Expanding the first square yields

\[
\boxed{
\|\phi_t\|_1^2=x\bigl(E\mathcal A_c-\nu C+\nu^2V\bigr).
}
\]

Also

\[
\frac{d}{dt}\log x=C-2\nu V.
\]

Completing a different square gives the stronger identity

\[
\frac{\|n-2\nu m\|_1^2}{\nu D}
=\frac{E\mathcal A_c}{\nu}-2C+4\nu V.
\]

Therefore

\[
\boxed{
\frac{E\mathcal A_c}{\nu}
=2\frac{d}{dt}\log x
+\frac{\|n-2\nu m\|_1^2}{\nu D}
}
\]

and, equivalently,

\[
\boxed{
\frac{E\mathcal A_c}{\nu}
=2\frac{d}{dt}\log x
+\frac{\|\phi_t-\nu g\|_1^2}{\nu x}
}.
\]

The executable certificate checks these expansions on the exact rational witness

\[
(E,D,Q_3,S,T,(n,Ln),\nu)
=\left(2,10,34,3,\frac{21}{2},17,\frac23\right).
\]

It reconstructs

\[
x=\frac52,\quad V=\frac9{10},\quad C=\frac35,\quad
(n,Lm)=3,\quad (m,Lm)=9,
\]

\[
\mathcal A_c=\frac{17}{20},\quad
(\log x)'=-\frac35,\quad
\|\phi_t\|_1^2=\frac{17}{4},
\]

and

\[
\|n-2\nu m\|_1^2=25,\qquad
\frac{\|n-2\nu m\|_1^2}{\nu D}=\frac{15}{4}.
\]

This rational row is an algebraic witness for the expansion, not an asserted
Navier--Stokes state.

## 4. Self-contained Fisher comparison

Use the Fourier convention

\[
u(x)=\sum_k u_k e^{ik\cdot x},\qquad
(f,g)=c_T\sum_k\operatorname{Re}(\overline{f_k}\cdot g_k),
\qquad c_T>0,
\]

and let \(\lambda_k\) be the eigenvalue of \(L\) on mode \(k\). Define

\[
p_k=\frac{c_T\lambda_k|u_k|^2}{2E},\qquad
j_k=\frac{c_T\lambda_k
\operatorname{Re}(\overline{u_k}\cdot n_k)}{E}.
\]

Then \(\sum_kp_k=1\), while centering gives

\[
\sum_kj_k=\frac{(Lu,n)}E
=\frac{S-\alpha(2E)}E=0.
\]

Set

\[
I_N=\sum_{p_k>0}\frac{j_k^2}{p_k}.
\]

For every mode with \(p_k>0\), scalar Cauchy--Schwarz gives

\[
\frac{j_k^2}{p_k}
=\frac{2c_T\lambda_k
[\operatorname{Re}(\overline{u_k}\cdot n_k)]^2}
{E|u_k|^2}
\le\frac{2c_T\lambda_k|n_k|^2}{E}.
\]

Summing, including any additional modes of \(n\) only on the right, yields

\[
I_N\le\frac{2(n,Ln)}E
=2D\mathcal A_c
=4Ex\mathcal A_c.
\]

Thus the exact normalization-independent comparison is

\[
\boxed{\frac{I_N}{x}\le4E\mathcal A_c}.
\]

If

\[
\operatorname{Fisher}[a,b]
=\frac1\nu\int_a^b\frac{I_N}{x}\,dt,
\]

then

\[
\operatorname{Fisher}[a,b]\le4J[a,b].
\]

Consequently finite \(J\) implies finite Fisher action. This derivation is internal
to B201; it does not import or assert a theorem from another evidence packet.

## 5. Integrated identity, direct toll, and equality case

On a smooth interval \([a,b]\), define

\[
\begin{aligned}
J[a,b]&=\frac1\nu\int_a^b E\mathcal A_c\,dt,\\
K[a,b]&=\int_a^b\frac{\|\phi_t\|_1^2}{\nu x}\,dt,\\
A[a,b]&=\nu\int_a^bV\,dt,\\
R[a,b]&=\int_a^b\frac{\|n-2\nu m\|_1^2}{\nu D}\,dt.
\end{aligned}
\]

The speed and logarithmic identities first give

\[
J=K+\log(x_b/x_a)+A.
\]

The completed square gives the sharper exact formula

\[
\boxed{J=2\log(x_b/x_a)+R},\qquad R\ge0.
\]

Therefore, if \(x_b=q x_a\) with \(q>1\),

\[
\boxed{J\ge 2\log q}.
\]

Equality holds precisely when \(n=2\nu m\) almost everywhere on the episode,
equivalently \(\phi_t=\nu g\) almost everywhere. This proof does not pass through
the Fisher comparison and loses no Cauchy--Schwarz constant.

For an initial interval \([0,t]\), nonnegativity of \(R\) gives

\[
x(t)\le x(0)\exp\!\left(\frac{J[0,t]}2\right).
\]

## 6. Conditional continuation

Suppose a strong mean-zero periodic solution has a finite maximal smooth time
\(T_*<\infty\), remains in the \(E>0\) branch, and satisfies

\[
J[0,T_*)=\frac1\nu\int_0^{T_*}E\mathcal A_c\,dt<\infty.
\]

Then the endpoint estimate bounds \(x\) uniformly. Spectral Cauchy--Schwarz gives

\[
2E^2\le HD,
\]

and hence

\[
E\le Hx\le H(0)x,
\]

because \(H'=-2\nu E\le0\). Thus the \(H^1\) norm remains bounded. The standard
periodic strong-solution blow-up alternative continues the solution beyond \(T_*\),
a contradiction.

This is conditional continuation only: finite centered action is an additional
hypothesis. The self-contained comparison in Section 4 shows that finite \(J\)
implies finite Fisher action; it does not establish finite \(J\) for arbitrary
data.

## 7. Abstract two-shell equality path

Let \(h_1,h_4\) be \(H^1\)-orthonormal eigenvectors with
\(Lh_1=h_1\), \(Lh_4=4h_4\), and set

\[
\phi=\sqrt{1-p}\,h_1+\sqrt p\,h_4.
\]

Pure Hilbert-space arithmetic gives

\[
x=1+3p,\qquad xV=9p(1-p),\qquad
\|\phi_t\|_1^2=\frac{p_t^2}{4p(1-p)}.
\]

Choose

\[
p_t=6\nu p(1-p),\qquad p(a)=\frac14,\qquad p(b)=\frac56.
\]

Then \(\phi_t=\nu(L\phi-x\phi)=\nu g\), so the projective alignment
defect vanishes, while \(x(a)=7/4\) and \(x(b)=7/2\). Direct integration gives

\[
A=\frac12\log2,\qquad K=\frac12\log2,
\]

and therefore the geometric action is

\[
K+\log2+A=2\log2.
\]

Thus the coefficient \(2\) is sharp for the projective Hilbert geometry. This path
is not a Navier--Stokes trajectory: no NSE nonlinearity or velocity trajectory is
constructed.

## 8. Exact decaying NSE shear no-go

On the normalized \(2\pi\)-torus pairing, consider

\[
u(t,z)=\bigl(2e^{-\nu t}\cos z+e^{-4\nu t}\cos2z,0,0\bigr).
\]

This divergence-free field has \((u\cdot\nabla)u=0\), so \(N=0\), and it is an
exact globally smooth periodic Navier--Stokes shear. At \(t=0\), using
\((\cos(kz),\cos(kz))=1/2\),

\[
E=2,\qquad D=10,\qquad Q_3=34,\qquad x=\frac52,\qquad V=\frac9{10}.
\]

Since \(N=n=0\), \(\mathcal A_c=0\) and \(J=0\) on every interval. Both modes are
nonzero at every finite time, so \(V>0\) and the normalized shape moves. Initially,

\[
\frac{\|\phi_t\|_1^2}{\nu^2}=xV=\frac94,
\]

and the three densities in \(J=K+\Delta\log x+A\), divided by \(\nu\), are

\[
\frac9{10},\qquad -\frac95,\qquad \frac9{10}.
\]

They sum to zero. Consequently \(J\) cannot control total projective speed \(K\) or
variance action \(A\) without the signed logarithmic endpoint. This is an exact
no-go on a genuine smooth NSE trajectory, not a numerical observation.

## 9. Parseval normalization and scaling

If the physical pairing is rescaled by a common factor \(c>0\), then

\[
E\mapsto cE,\quad D\mapsto cD,\quad \phi\mapsto c^{-1/2}\phi,
\quad \mathcal A_c\mapsto c^{-1}\mathcal A_c.
\]

Thus \(E\mathcal A_c\), the pointwise identities, and all integrated actions are
unchanged. With raw Fourier coefficients on a \(2\pi\)-torus the same Parseval
factor \(c_T=(2\pi)^3\) must be included in \(E,D,Q_3,S,T\); it cancels exactly.

For a base unit-viscosity solution \(v\), the real-parameter change

\[
u_{\nu,\Lambda}(t,x)
=\nu\Lambda v(\nu\Lambda^2t,\Lambda x)
\]

maps to the shrinking torus \(\mathbb T^3_{2\pi/\Lambda}\). Its factors are

\[
\begin{array}{c|cccccc}
 &x,V&C&\mathcal A_c&E\mathcal A_c&\|\phi_t\|_1^2&dt\\ \hline
\text{factor}
 &\Lambda^2&\nu\Lambda^2&\Lambda&\nu^2\Lambda^2
 &\nu^2\Lambda^4&(\nu\Lambda^2)^{-1}.
\end{array}
\]

Hence \(J,K,A,R\), and the logarithmic ratio are invariant. On the fixed
\(2\pi\)-torus, integer replication
\(u_\ell(t,x)=\ell u(\ell^2t,\ell x)\) instead gives

\[
E\mapsto\ell^4E,\quad D\mapsto\ell^6D,
\quad\mathcal A_c\mapsto\ell^{-2}\mathcal A_c,
\quad E\mathcal A_c\mapsto\ell^2E\mathcal A_c,
\]

with \(dt\mapsto\ell^{-2}dt\), again preserving the actions. No arbitrary-real
fixed-torus replication is claimed.

## 10. Truth boundary and next gate

This packet certifies the exact square identity, direct \(2\log q\) upward toll,
finite-\(J\) conditional continuation, abstract geometric saturator, and exact
decaying-shear obstruction. It does not prove a total centered-action bound, a
strictly stronger NSE toll, all-data continuation, global regularity, a Clay result,
or literature novelty.

The next falsifiable NSE-only gate is to prove that some \(\delta>0\) satisfies

\[
R[a,b]\ge\delta\log(x_b/x_a)
\]

on every smooth upward NSE episode, or to construct smooth periodic upward episodes
for which \(R[a,b]/\log(x_b/x_a)\to0\). The abstract path proves that any positive
gap must use an NSE-specific residual constraint.

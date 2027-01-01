# B208: exact shear-kernel Taylor obstruction

Let

\[
F(v,\beta)=N(v)-\beta(L-\lambda(v))v,
\quad N(v)=-P((v\cdot\nabla)v),\quad L=-\Delta,
\]

on the mean-zero solenoidal fields of the \(2\pi\)-periodic cube.  Set

\[
v_0=f(z)e_1,\qquad f(z)=\cos z+\cos2z.
\]

Here \(\Pi_0\) means average over both \(x\) and \(y\), equivalently the
horizontal Fourier block \((0,0)\).  It is not the mean-zero Leray projector.

The Rayleigh quotient and defect are

\[
\lambda_0=\frac{1^2+2^2}{2}=\frac52,
\qquad g_0=(L-\lambda_0)v_0
=\frac32(\cos2z-\cos z)e_1\ne0. \tag{1}
\]

## Kernel calculation

For a horizontal block \(e^{i(\xi x+\eta y)}\), write

\[
h=(h_1,h_2,w),\qquad \kappa^2=\xi^2+\eta^2.
\]

The linearization is

\[
DN(v_0)h=-P\left(f\partial_xh+f'we_1\right). \tag{2}
\]

Suppose \(\xi\ne0\) and \(DN(v_0)h=0\).  The unprojected force is a
gradient \(\nabla p\).  Its three components and incompressibility give

\[
i\xi fh_1+f'w=i\xi p,\quad i\xi fh_2=i\eta p,\quad
p'=i\xi fw,
\]

and hence

\[
f(w''-\kappa^2w)-f''w=0. \tag{3}
\]

The factorization

\[
f=(2\cos z-1)(\cos z+1) \tag{4}
\]

has simple zeros at \(\cos z=1/2\), where \(f''=3/2\), and a double zero at
\(z=\pi\), where \(f(\pi+t)=-3t^2/2+O(t^4)\).  Equation (3) forces \(w=0\)
at each simple zero.  At the double zero, the indicial equation has exponents
\(2,-1\); smoothness selects the exponent \(2\).  Thus \(w=fy\) with smooth
periodic \(y\), including across all zeros.  Equation (3) becomes

\[
(f^2y')'-\kappa^2f^2y=0. \tag{5}
\]

Multiplication by \(\overline y\) and periodic integration gives

\[
\int f^2\left(|y'|^2+\kappa^2|y|^2\right)=0.
\]

As \(\kappa^2>0\), \(w=0\).  The pressure is constant and the first two
component equations, evaluated at a zero of \(f\), give \(p=0\), then
\(h_1=h_2=0\).  Hence every \(\xi\ne0\) block is trivial, including
\(\eta=0\).

For \(\xi=0,\eta\ne0\), \(f'h_3e_1\) is divergence-free and Leray leaves it
unchanged.  Hence \(f'h_3=0\), so \(h_3=0\), and incompressibility gives
\(h_2=0\).  In the \((0,0)\) block, incompressibility makes \(h_3\) constant
and the ambient mean-zero condition makes that constant zero.  Both horizontal
components remain.  Consequently

\[
\ker DN(v_0)=\{(H(y,z),G(z),0)\}. \tag{6}
\]

## Quadratic coefficient

For a \(C^2\) solution curve, differentiate \(F(v(\varepsilon),
\beta(\varepsilon))=0\).  Since

\[
\Pi_0DN(v_0)q=0 \tag{7}
\]

for every solenoidal \(q\), the first derivative and (1) imply
\(\beta'(0)=0\).  The second derivative is exactly

\[
DN(v_0)v''(0)+2N(h)-\beta''(0)g_0=0,\qquad h=v'(0). \tag{8}
\]

For (6), direct calculation gives

\[
N(h)=-G(z)\partial_yH(y,z)e_1.
\]

Its full horizontal average is zero.  Applying \(\Pi_0\) to (8) therefore
gives \(\beta''(0)g_0=0\), hence

\[
\boxed{\beta''(0)=0.} \tag{9}
\]

## Cubic coefficient

Assume now a \(C^3\) curve and write

\[
v=v_0+\varepsilon h+\varepsilon^2k+\varepsilon^3\ell+o(\varepsilon^3),
\qquad
\beta=c\varepsilon^3+o(\varepsilon^3).
\]

The second-order range equation and the cubic equation are

\[
DN(v_0)k+N(h)=0, \tag{10}
\]

\[
DN(v_0)\ell+B(h,k)=cg_0, \tag{11}
\]

where \(B(p,q)=N(p+q)-N(p)-N(q)\).  Block preservation and the trivial
\(\xi\ne0\) kernel make \(k\) \(x\)-independent.  From (10),

\[
f'k_3=-G\partial_yH. \tag{12}
\]

For \(x\)-independent solenoidal fields, horizontal averaging of the first
component of \(B(h,k)\) gives

\[
\Pi_0B(h,k)=-\partial_z\langle Hk_3\rangle_y\,e_1. \tag{13}
\]

No division by \(f'\) is used: multiplying the average by \(f'\) and applying
(12) gives

\[
f'\langle Hk_3\rangle_y
=-G\langle H\partial_yH\rangle_y=0.
\]

The average consequently vanishes on the open set \(f'\ne0\), and by
continuity at its zeros.  Thus \(\Pi_0B(h,k)=0\).  Averaging (11) and using
(1) proves

\[
\boxed{\beta'''(0)=0.} \tag{14}
\]

An exact range-compatible check is \(h=(\sin y,f'(z),0)\) and
\(k_3=-\cos y\).  Then \(N(h)=-f'\cos y\,e_1\),
\(DN(v_0)k=f'\cos y\,e_1\), and
\(\langle\sin y(-\cos y)\rangle_y=0\).

## First remaining gate

The first unexcluded Taylor coefficient is quartic.  If
\(\beta=d\varepsilon^4+o(\varepsilon^4)\), the necessary equations are

\[
DN(v_0)m+N(k)+B(h,\ell)=dg_0,
\qquad
\boxed{\Pi_0(N(k)+B(h,\ell))=dg_0.} \tag{15}
\]

This is a necessary finite-order gate only.  It establishes neither existence
nor exclusion of a nonzero branch, and makes no continuation, all-data,
global-regularity, Clay, or literature-novelty claim.

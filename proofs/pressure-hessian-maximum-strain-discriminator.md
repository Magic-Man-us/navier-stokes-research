# Exact pressure-Hessian maximum-strain discriminator

## Statement and boundary

Let \(u\) be a smooth real divergence-free velocity field on the \(2\pi\)-periodic
three-torus. Use the convention

```text
A_ij=partial_j u_i,  S=(A+A^T)/2,  Omega=(A-A^T)/2,
Q=-tr(A^2)/2,       R_A=-tr(A^3)/3.
```

The exact finite-Fourier calculation below certifies the true pressure closure,
the material identities for \(Q\), \(R_A\), and \(V=4Q^3+27R_A^2\), and the
maximum-strain identity for \(X=|S|^2/2\). It also states an analytic-only,
conditional Dini--Osgood continuation theorem. The packet is a machine
prefilter: it proves no all-data maximum-point pressure inequality and no
continuation result for Navier--Stokes.

## True pressure closure

Taking divergence of Navier--Stokes gives

\[
 \Delta p=-\partial_i u_j\,\partial_j u_i=-\operatorname{tr}(A^2)=2Q.
\]

For nonzero Fourier modes define

\[
 H^{\rm dev}=2\left(\operatorname{Hess}\Delta^{-1}-\frac13I\right)Q,
 \qquad
 \operatorname{Hess}p=H^{\rm dev}+\frac{2Q}{3}I.
\]

The deviatoric tensor is symmetric, trace-free, and mean-zero. Importantly,
Hdev is not row-curl-free. Direct differentiation gives

\[
 \partial_kH^{\rm dev}_{ij}-\partial_jH^{\rm dev}_{ik}
 =\frac23\left(\delta_{ik}\partial_jQ-\delta_{ij}\partial_kQ\right),
 \qquad
 \partial_jH^{\rm dev}_{ij}=\frac43\partial_iQ.
\]

The isotropic term cancels the structured curl, so the full pressure Hessian,
and only the full pressure Hessian in general, has row-wise zero curl.

## Material invariant identities

The velocity-gradient equation is

\[
 D_tA=-A^2-\operatorname{Hess}p+\nu\Delta A.
\]

Using \(\operatorname{tr}A=0\), cyclicity of trace, and the trace-free
three-dimensional Cayley--Hamilton identity yields

\[
 D_tQ=-3R_A+S:H^{\rm dev}-\nu\operatorname{tr}(A\Delta A),
\]

\[
 D_tR_A=\frac23Q^2+(S^2+\Omega^2):H^{\rm dev}
          -\nu\operatorname{tr}(A^2\Delta A).
\]

Writing \(\Pi=S:H^{\rm dev}\) and
\(\Xi=(S^2+\Omega^2):H^{\rm dev}\), the restricted-Euler terms cancel exactly:

\[
 12Q^2(-3R_A)+54R_A\left(\frac23Q^2\right)=0.
\]

Consequently

\[
 D_tV=12Q^2\Pi+54R_A\Xi
 -\nu\left[12Q^2\operatorname{tr}(A\Delta A)
 +54R_A\operatorname{tr}(A^2\Delta A)\right].
\]

Both viscous trace contractions are retained in the certificate and checked
against direct directional differentiation.

## Maximum strain

Since

\[
 \Omega^2=\frac14(\omega\otimes\omega-|\omega|^2I),
\]

contracting the strain equation with \(S\) gives

\[
 \boxed{D_tX=B-\Pi+\nu\Delta X-\nu|\nabla S|^2},
 \qquad
 B=-\operatorname{tr}(S^3)-\frac14\omega^TS\omega.
\]

The vorticity term is part of the complete source \(B\); dropping it would
change the identity.

## Exact six-mode check

The physical trigonometric polynomial is

\[
 u=(2\sin y+2\sin(x+z),\;
    2\sin x+2\sin(x+z),\;
    2\sin x+2\sin y-2\sin(x+z)).
\]

Equivalently, its three positive Fourier coefficients are

| \(k\) | \(\widehat u(k)\) |
|---|---|
| \((1,0,0)\) | \((0,-i,-i)\) |
| \((0,1,0)\) | \((-i,0,-i)\) |
| \((1,0,1)\) | \((-i,-i,i)\) |

and negative modes are their conjugates. The modes have determinant one,
every coefficient is transverse, and the field vanishes at the origin. If
\(a=\cos x\), \(b=\cos y\), and \(c=\cos(x+z)\), exact expansion gives

\[
 X=2a^2+2b^2+6c^2+2ab+2ac+4bc\leq18.
\]

Equality holds at the origin. There

\[
 Q=-16,\quad R_A=-24,\quad \Pi=-\frac{56}{3},\quad
 \Xi=-\frac{256}{3},
\]

\[
 D_t^{\rm Euler}Q=\frac{160}{3},\quad
 D_t^{\rm Euler}R_A=\frac{256}{3},\quad
 D_t^{\rm Euler}V=53248,
\]

and the two unit-viscosity trace contributions are \(44\) and \(96\). For the
maximum-strain identity,

\[
 \operatorname{tr}(S^3)=66,\quad S:\Omega^2=2,\quad B=-68,
 \quad D_t^{\rm Euler}X=-\frac{148}{3},\quad S:\Delta S=-54.
\]

The machine reconstruction compares complete sparse Fourier fields
coefficientwise; the displayed point values are additional exact regressions.
At mode \((0,0,1)\), one row-curl component of \(H^{\rm dev}\) is
\(2i/3\), while the corresponding full-Hessian component is zero.

## Exact shear guard

For \(u=(2\sin y,0,0)\), \(A^2=0\). At a strain maximum,

\[
 Q=R_A=V=H^{\rm dev}=B=\Pi=0,\qquad X=1,
\]

while \(\Delta X=-2\), \(|\nabla S|^2=0\), and the unit-viscosity material
derivative is \(-2\). Scaling the amplitude makes the strain arbitrarily
large without creating a pressure-depletion ratio. Thus \(Q\), \(R_A\), or
\(V\) alone cannot diagnose the maximum-strain gate.

## Conditional Dini--Osgood theorem

Let \(u\) be smooth on its maximal interval \([0,T_*)\),
let \(Y(t)=\max_xX(t,x)\), and let \(M(t)\) be the set of all spatial maximizers.
Suppose \(\Phi\) is positive, continuous, and nondecreasing with

\[
 \int_1^\infty\frac{dy}{\Phi(y)}=\infty,
\]

and suppose a nonnegative \(a\in L^1(0,T_*)\), whose bound is external to \(Y\) and
to the target continuation norm, satisfies for almost every time

\[
 \max_{x\in M(t)}[B(t,x)-\Pi(t,x)]_+
 \leq a(t)\Phi(Y(t)).
\]

At every maximum, \(\nabla X=0\), \(\Delta X\leq0\), and
\(-\nu|\nabla S|^2\leq0\). The maximum Dini lemma therefore gives

\[
 D^+Y(t)\leq a(t)\Phi(Y(t)).
\]

If \(T_*<\infty\), Osgood comparison bounds \(Y\) uniformly on \([0,T_*)\).
Hence \(\|S\|_{L^\infty}=\sqrt{2Y}\) lies in
\(L^1(0,T_*;L^\infty_x)\), and the standard strain continuation criterion
extends the solution past \(T_*\), a contradiction. Therefore \(T_*=\infty\)
whenever the stated hypotheses hold. This paragraph is an analytic theorem
conditional on the displayed hypothesis; the finite certificate does not
prove that hypothesis for Navier--Stokes.

## Truth boundary and falsifier

No averaged or Tao operator is defined, so this packet does not pass the Tao
filter. It certifies no universal sign, no Osgood hypothesis, no control of a
continuation norm for all data, no continuation or global regularity theorem,
and no Clay conclusion.

The next falsifiable gate must freeze a concrete energy-preserving averaged
operator and propose a noncircular maximum-point bound for the difference
between its source and the true pressure source. One exact counterexample at
an actual maximizer kills that proposal; a survivor must then prove the
all-data analytic estimate rather than infer it from this prefilter.

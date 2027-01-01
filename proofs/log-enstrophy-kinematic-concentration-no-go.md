# A kinematic concentration no-go for log-enstrophy action

## Scope

This note asks how much of the missing log-enstrophy history estimate follows
from the identities already available in this project.  It strengthens the
abstract Hilbert-space no-go in
`log-enstrophy-history-action-no-go.md` by using actual smooth, real,
mean-zero, divergence-free periodic fields and their actual Navier--Stokes
functionals.

The constructed curve is **not** asserted to solve Navier--Stokes.  Its point
is sharper and narrower: even the exact enstrophy clock, the exact kinetic
energy equality, the cubic estimate, the normalized kinetic identity and
spectral scaling facts, the dangerous scale branch, and the residual chain rule do not
control the orthogonal residual action.  A proof for genuine solutions must
use the full vector equation, rather than only these scalar projections.

No global regularity conclusion is claimed.

## 1. Exact normalized equations for a genuine solution

Use the notation of `fixed-ray-tangential-obstruction.md`.  Write

\[
 u=c v,
 \qquad c=(2E)^{1/2},
 \qquad \|v\|_{\mathcal E}=1,
 \]

and abbreviate

\[
 s=S(v),\qquad d=D(v),\qquad
 a=cs-\nu d=\frac{R(u)}{c^2}>0.
\]

Let

\[
 P=N(v)-s v,
 \qquad
 Z=\Lambda v-dv.
\]

Both are tangent to the unit enstrophy sphere:

\[
 (v,P)_{\mathcal E}=(v,Z)_{\mathcal E}=0.
\]

For a genuine Navier--Stokes solution, direct differentiation gives

\[
 \sigma_t=\frac{E'}E=2a,
 \qquad
 \frac{c_\sigma}{c}=\frac12,
 \qquad
 \boxed{v_\sigma=\frac{cP-\nu Z}{2a}}.
 \tag{1.1}
\]

This is the full vector identity that is lost when one keeps only the scalar
energy and enstrophy balances.

Put

\[
 k(v)=\frac12\|v\|_2^2.
\]

The Euler cancellation \((v,N(v))_2=0\), together with
\((v,\Lambda v)_2=\|v\|_{\mathcal E}^2=1\), yields

\[
 k_t=-2ak-\nu
\]

and hence

\[
 \boxed{
 k_\sigma=-k-\frac{\nu}{2a}
          =-k-\frac{L\nu^2}{AE}.
 }
 \tag{1.2}
\]

Equivalently, since the physical kinetic energy is
\(K(u)=2E k(v)\),

\[
 \boxed{K_\sigma=-\frac{2L\nu^2}{A}}.
 \tag{1.3}
\]

These identities are exact, but they expose only one scalar projection of the
shape velocity.

The analogous exact formulas for the spectral scale and shape speed are

\[
 \boxed{
 d_\sigma
 =\frac{c(P,Z)_{\mathcal E}-\nu\|Z\|_{\mathcal E}^2}{a},
 }
 \tag{1.4}
\]

and

\[
 \boxed{
 \|v_\sigma\|_{\mathcal E}^2
 =\frac{\|cP-\nu Z\|_{\mathcal E}^2}{4a^2}.
 }
 \tag{1.5}
\]

Formula (1.4) has no sign because its first term is the uncontrolled nonlinear
tangent interaction \(c(P,Z)_{\mathcal E}\).  Formula (1.5) is an identity,
not an upper bound.  Thus neither \(k\), \(d\), nor their elementary
combinations supply the missing finite-action estimate from the current
inputs.

If \(g_v\) is the enstrophy Riesz representative of
\(D\log\Theta(v)\), then

\[
 \frac{d}{d\sigma}\log\Theta(v(\sigma))
 =(g_v,v_\sigma)_{\mathcal E}.
 \tag{1.6}
\]

This observes only the component of \(g_v\) parallel to \(v_\sigma\).  A
derivative of a sharp-deficit functional has the same structural limitation:
without a new PDE sign or commutator estimate, it is another evaluation on the
material direction rather than control of the full dual norm.

## 2. The concentrating profile

The state-only no-go theorem in
`dynamical-alignment-state-no-go.md` supplies a smooth compactly supported
solenoidal profile \(W\) with

\[
 e(W)=\frac12,
 \qquad
 s_0=S(W)>0,
 \qquad
 d_0=D(W)>0,
 \qquad
 k_0=\frac12\|W\|_2^2>0,
 \tag{2.1}
\]

and a scale-independent residual lower bound

\[
 r(W_\lambda)\geq \delta>0
 \tag{2.2}
\]

for its sufficiently concentrated periodic embeddings.  Here

\[
 W_\lambda(x)=\lambda^{1/2}W(\lambda(x-x_0))
 \tag{2.3}
\]

inside a fixed torus chart, with the harmless spatial mean subtracted.  The
subtraction is in fact zero here: for each component,
\(\int W_i=\int\operatorname{div}(x_iW)=0\) because \(W\) is compactly
supported and solenoidal.  Thus the kinetic scaling below is exact as well.
Exact critical scaling gives

\[
 e(W_\lambda)=\frac12,
 \quad
 S(W_\lambda)=s_0\lambda^{3/2},
 \quad
 D(W_\lambda)=d_0\lambda^2,
 \quad
 k(W_\lambda)=k_0\lambda^{-2},
 \quad
 \Theta(W_\lambda)=\Theta_0.
 \tag{2.4}
\]

Let

\[
 G_\lambda=\partial_{\log\lambda}W_\lambda.
\]

Critical scaling is an enstrophy isometry, so

\[
 \|G_\lambda\|_{\mathcal E}=g_0>0.
 \tag{2.5}
\]

Scale invariance of \(\Theta\) also gives the exact orthogonality

\[
 D\log\Theta(W_\lambda)[G_\lambda]=0.
 \tag{2.6}
\]

Thus concentration moves in a direction invisible to the derivative of the
sharp quotient while the full residual remains bounded below.

## 3. A spatial kinematic history satisfying every current scalar input

Fix \(c_0>0\) and set, for \(\sigma\geq\sigma_0\),

\[
 c(\sigma)=c_0e^{\sigma/2},
 \qquad
 E(\sigma)=\frac{c_0^2}{2}e^\sigma,
 \qquad
 \lambda(\sigma)=y(\sigma)e^{\sigma/2},
 \tag{3.1}
\]

where \(y(\sigma)>0\) will be chosen below.  Define

\[
 v(\sigma)=W_{\lambda(\sigma)},
 \qquad
 u(\sigma)=c(\sigma)v(\sigma).
 \tag{3.2}
\]

Every state on this curve is a smooth, real, mean-zero, divergence-free
periodic field, and therefore is admissible smooth initial data for a local
Navier--Stokes solution.  Its actual dimensionless efficiency is

\[
 \begin{aligned}
 A(\sigma,y)
 &=4L\nu\left(\frac{S(v)}c-\nu\frac{D(v)}{c^2}\right)\\
 &=a_1e^{\sigma/4}y^{3/2}-a_2y^2,
 \end{aligned}
 \tag{3.3}
\]

with positive constants

\[
 a_1=\frac{4L\nu s_0}{c_0},
 \qquad
 a_2=\frac{4L\nu^2d_0}{c_0^2}.
\]

The physical kinetic energy along the curve is

\[
 K(u)=c^2k(v)=C_Ky^{-2},
 \qquad C_K=c_0^2k_0.
 \tag{3.4}
\]

Choose \(y\) as the solution of

\[
 \boxed{
 y_\sigma=\frac{L\nu^2y^3}{C_KA(\sigma,y)},
 \qquad y(\sigma_0)=y_0>0.
 }
 \tag{3.5}
\]

Taking \(\sigma_0\) sufficiently large makes \(A>0\).  It also makes the
solution global and bounded.  Indeed, on the bootstrap region
\(y_0\leq y\leq2y_0\), enlarge \(\sigma_0\) until

\[
 A(\sigma,y)\geq\frac{a_1}{2}e^{\sigma/4}y^{3/2}.
\]

Then

\[
 0<y_\sigma
 \leq \frac{2L\nu^2}{C_Ka_1}
       e^{-\sigma/4}y^{3/2}.
 \tag{3.6}
\]

The right-hand side has an integrable coefficient.  Increasing \(\sigma_0\)
once more closes the bootstrap, so

\[
 y(\sigma)\uparrow y_\infty\in(y_0,2y_0).
 \tag{3.7}
\]

Equation (3.5) makes (1.3) exact:

\[
 K_\sigma=-2C_Ky^{-3}y_\sigma
          =-\frac{2L\nu^2}{A}.
 \tag{3.8}
\]

Since \(k(v)=k_0y^{-2}e^{-\sigma}\), it also makes the normalized identity

\[
 k_\sigma=-k-\frac{L\nu^2}{AE}
 \tag{3.9}
\]

exact.

Define physical time by

\[
 \frac{dt}{d\sigma}=\frac{L\nu}{AE}.
 \tag{3.10}
\]

Then the curve obeys both scalar Navier--Stokes balances exactly:

\[
 E_t=\frac{AE^2}{L\nu}=R(u),
 \qquad
 K_t=-2\nu E.
 \tag{3.11}
\]

Moreover, (3.3) and (3.7) show

\[
 A(\sigma)\sim a_1y_\infty^{3/2}e^{\sigma/4},
 \qquad
 E(\sigma)=E_0e^\sigma.
 \tag{3.12}
\]

Thus \(A\asymp E^{1/4}\).  If a nondecreasing function \(G\) with
\(\int^\infty dr/(rG(r))=\infty\) satisfied \(A\lesssim G(E)\) on this
tail, then \(G(r)\gtrsim r^{1/4}\) for all sufficiently large \(r\), which
would make that integral finite.  Hence this kinematic history outruns every
such Osgood control.  In particular,

\[
 \frac{A}{1+\log E}\longrightarrow\infty.
 \tag{3.13}
\]

The time endpoint is finite because the integrand in (3.10) is
\(O(e^{-5\sigma/4})\).  The kinetic energy has the positive limit
\(C_Ky_\infty^{-2}\).

The scale-class variable satisfies

\[
 x=\frac{3cS(v)}{4\nu D(v)}
   =C_xy^{-1/2}e^{\sigma/4}\longrightarrow\infty.
 \tag{3.14}
\]

Consequently the exact factorization
\(\theta=\Theta(v)\phi(x)\) gives

\[
 \theta\asymp e^{-3\sigma/4}\longrightarrow0.
 \tag{3.15}
\]

The cubic bound still holds because every member of the curve is an actual
periodic field.  If the scalar-history curvature is denoted by

\[
 Q_{\rm kin}=E\frac{d}{dt}R(u(t))-2R(u(t))^2,
\]

then directly from the calibrated scalar identities,

\[
 \frac{Q_{\rm kin}}{R^2}
 =\frac{d}{d\sigma}\log A\longrightarrow\frac14.
 \tag{3.16}
\]

This does not assert equality with the Navier--Stokes material curvature
\(E\,DR(u)[F(u)]-2R(u)^2\); that equality is another consequence of the
missing full vector equation.

The normalized spectral scale diverges:

\[
 d(v)=d_0\lambda^2
     \sim d_0y_\infty^2e^\sigma.
 \tag{3.17}
\]

Finally,

\[
 v_\sigma
 =\left(\frac12+\frac{y_\sigma}{y}\right)G_\lambda,
 \tag{3.18}
\]

so (2.5)--(2.6) imply

\[
 \|v_\sigma\|_{\mathcal E}\geq\frac{g_0}{2},
 \qquad
 D\log\Theta(v)[v_\sigma]=0.
 \tag{3.19}
\]

Together with (2.2), this proves

\[
 \boxed{
 \int_{\sigma_0}^{\infty}
 r(v(\sigma))\|v_\sigma(\sigma)\|_{\mathcal E}\,d\sigma
 =\infty.
 }
 \tag{3.20}
\]

The entire residual is orthogonal to the material direction observed by the
chain rule, even though the orthogonal residual action is infinite.

## 4. What the construction does and does not rule out

The curve satisfies:

1. the exact log-enstrophy clock and actual enstrophy production;
2. the exact kinetic energy equality;
3. the exact normalized kinetic identity (1.2);
4. the actual critical spectral scale and its concentration law;
5. the cubic estimate and the exact \(\theta=\Theta\phi\) factorization;
6. the exact residual chain rule, with zero material projection;
7. the super-Osgood dangerous branch on a finite physical-time interval.

It does **not** satisfy the full vector identity (1.1).  This is not a Navier--Stokes counterexample.
It is an exact obstruction to deriving a
finite residual-action or exit estimate from the enumerated scalar and
statewise inputs alone.

The smallest useful additional input must distinguish (3.2) from a genuine
solution by exploiting (1.1).  A sufficient example would be a
scale-uniform, bounded-below modulated functional \(\mathcal M\) for which,
on every dangerous component,

\[
 \boxed{
 \frac{d}{d\sigma}\mathcal M(v)
 +c_*\left(
    \|D\log\Theta(v)\|_{\mathcal E^*}^2
    +\|v_\sigma\|_{\mathcal E}^2
  \right)
 \leq \frac{C_*}{A},
 \qquad c_*>0,
 }
 \tag{4.1}
\]

with uniform endpoint control compatible with exit, overshoot, and re-entry.
After integration, Cauchy--Schwarz would bound the residual-speed action.  An
equivalent coercive commutator or modulation estimate is enough; its essential
feature is control of the component orthogonal to \(v_\sigma\), not another
scalar chain-rule projection.  Since \(\int A^{-1}d\sigma<\infty\) on the
constructed dangerous branch while both squared terms stay bounded below,
(4.1) is precisely the kind of genuinely PDE input that the kinematic history
cannot satisfy for free.

Without such a full-vector coercive estimate, the current identities do not
prove finite action or exit.

# Exact pressure--Riccati depletion no-go

## Statement and scope

Let \(u\) be a smooth, real, mean-zero, divergence-free velocity field on
\(\mathbb T^3=(\mathbb R/2\pi\mathbb Z)^3\). Write
\(\omega=\nabla\times u\), \(S=(\nabla u+\nabla u^T)/2\), and

\[
 E=\frac12\int|\omega|^2,\qquad
 P=\int|\nabla\omega|^2,\qquad
 R=\int\omega^T S\omega,\qquad r=R/E.
\]

Define

\[
 Q_p=\int\omega^T(S^2-\operatorname{Hess}p)\omega,
\]

\[
 Q_\nu=2\int\Delta\omega\cdot S\omega
       +\int\omega^T\Delta S\omega,
\]

and

\[
 \mathcal Q_\nu=\frac{Q_p+\nu Q_\nu}{E}
                 +\nu r\frac{P}{E}.
\]

For every smooth Navier--Stokes trajectory on its interval of existence,

\[
 \boxed{r'=\mathcal Q_\nu-r^2.}
\]

There is an explicit smooth trigonometric polynomial \(v\), genuinely
three-dimensional in Fourier support, for which the following two claims
hold.

1. The literal all-state estimate

   \[
   \mathcal Q_\nu(u)\leq\theta r_+(u)^2+C_0\nu^2\lambda_1^2
   \]

   fails for every finite real \(\theta\), every finite \(C_0\geq0\), and
   every \(\nu,\lambda_1>0\). The counterexamples are \(u=-Av\) for all
   sufficiently large \(A>0\).
2. Even after restricting the estimate to the dangerous region \(r\geq0\),
   it fails for every \(\theta<201\), finite \(C_0\geq0\), and
   \(\nu,\lambda_1>0\). The counterexamples are \(u=Av\) for all sufficiently
   large \(A>0\).

On the stated \(2\pi\)-periodic torus, \(\lambda_1=1\); retaining a positive
\(\lambda_1\) makes the lower-order constant's scaling explicit. Since each
\(\pm Av\) is smooth initial data for a local smooth Navier--Stokes solution,
these are also counterexamples to the corresponding statewise estimate along
all smooth trajectories at their initial times.

This is a no-go theorem for one instantaneous scalar Riccati closure. It is
not a global regularity theorem, does not refute trajectory-dependent or
time-integrated pressure depletion, and carries no Clay conclusion.

## Exact witness

Use \(v(x)=\sum_k\widehat v(k)e^{ik\cdot x}\), prescribe the five positive
modes below, and set
\(\widehat v(-k)=\overline{\widehat v(k)}\):

| \(k\) | \(\widehat v(k)\) |
|---|---|
| \((1,0,0)\) | \((0,-1,-1)\) |
| \((0,1,0)\) | \((-1,0,-1)\) |
| \((0,0,1)\) | \((-1,-1,0)\) |
| \((1,1,0)\) | \((-1,1,-1)\) |
| \((1,0,1)\) | \((-i,-i,i)\) |

Hermitian completion proves reality, every coefficient is transverse to its
mode, omission of the zero mode proves mean zero, and finite support proves
smoothness. The support contains the determinant-one basis \(e_1,e_2,e_3\),
so it has lattice rank three. Its conjugate-pair interaction graph is
connected, as independently certified by the source witness packet.

## Riccati identity

The vorticity and strain material equations are

\[
 D_t\omega=S\omega+\nu\Delta\omega,
\]

\[
 D_tS=-(S^2+\Omega^2)-\operatorname{Hess}p+\nu\Delta S,
 \qquad \Omega=(\nabla u-\nabla u^T)/2.
\]

Because \(\Omega\omega=0\) and transport integrates to zero,

\[
 E'=R-\nu P,\qquad R'=Q_p+\nu Q_\nu.
\]

The quotient rule then gives

\[
 r'=\frac{R'}E-\frac{R E'}{E^2}
   =\frac{Q_p+\nu Q_\nu}{E}+\nu r\frac PE-r^2.
\]

If a bound with \(\theta<1\) held, this identity would imply
\(r'\leq-(1-\theta)r_+^2+C_0\nu^2\lambda_1^2\). Scalar comparison would bound
\(r\) above, and then \(E'\leq rE\) would bound enstrophy on every finite time
interval. This explains why the refuted coefficient range contains the range
needed by this direct regularity argument.

## Independent exact reconstruction

All values below are divided by the torus volume \(V=(2\pi)^3\). Complete
sparse convolution over Gaussian-rational Fourier coefficients gives

\[
 E(v)/V=18,\qquad P(v)/V=60,\qquad R(v)/V=4,
\]

\[
 DR(v)[-P((v\cdot\nabla)v)]/V=\frac{536}{3},
 \qquad DR(v)[\Delta v]/V=-16.
\]

The directional reconstruction splits these values as

\[
 \frac{536}{3}=168-\frac{472}{3}+168,
 \qquad -16=-8+0-8.
\]

A separately assembled material-equation route gives

\[
 Q_p(v)/V=168+\frac{32}{3}=\frac{536}{3},
\]

where \(168\) is the strain-square term and \(32/3\) is the signed pressure
Hessian term, and

\[
 Q_\nu(v)/V=-16+0=-16.
\]

It also reconstructs \(DE(v)[N(v)]/V=4=R(v)/V\) and
\(DE(v)[\Delta v]/V=-60=-P(v)/V\). Thus both identities are checked without
reusing either final contraction.

## Positive ray

For \(u=Av\), \(A>0\), homogeneity gives

\[
 r(Av)=\frac{2A}{9},\qquad
 \mathcal Q_\nu(Av)=\frac{268}{27}A^2-\frac{4}{27}\nu A,
\]

and therefore

\[
 \frac{\mathcal Q_\nu(Av)}{r(Av)^2}=201-\frac{3\nu}{A}.
\]

For \(\delta=201-\theta>0\), the exact choice

\[
 A=\nu\left(1+\frac6\delta+\frac{27}{4}C_0\lambda_1^2\right)
\]

strictly violates the candidate bound. Indeed, after writing \(A=\nu x\)
and multiplying its margin by \(81/(4\nu^2)\), it is enough to check

\[
 \delta x^2-3x-\frac{81}{4}C_0\lambda_1^2>0.
\]

The displayed \(x\) satisfies
\(\delta x^2>6x\) and
\(3x>(81/4)C_0\lambda_1^2\), proving the claim.

## Negative ray

For \(u=-Av\), \(A>0\),

\[
 r(-Av)=-\frac{2A}{9},\qquad r_+(-Av)^2=0,
\]

while

\[
 \mathcal Q_\nu(-Av)=\frac{268}{27}A^2+\frac{4}{27}\nu A.
\]

The right side tends to \(+\infty\), independently of \(\theta\). More
constructively,

\[
 A=\nu\left(1+\frac{27}{268}C_0\lambda_1^2\right)
\]

already makes
\(\mathcal Q_\nu(-Av)>C_0\nu^2\lambda_1^2\). This proves failure of the
literal \(r_+\)-bound for every finite \(\theta\).

## Truth boundary and next falsifier

The theorem does not say that the pressure Hessian never depletes vortex
stretching. On this witness its signed contribution to \(Q_p\) is positive.
Nor does it exclude a functional with memory, an auxiliary geometric
variable, a corrector depending on the trajectory, or a signed estimate that
holds only after time integration.

The surviving candidate must therefore be a trajectory-dependent or
time-integrated signed pressure corrector. Its falsifier is an exact smooth
trajectory segment for which the proposed corrected differential or integral
inequality has the wrong sign. Any survivor must also identify structure of
the true pressure Poisson coupling that is absent from Tao's averaged
equation. This packet makes no claim about that still-open gate.

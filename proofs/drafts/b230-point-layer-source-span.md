# B230 draft: exact local source-span incompatibility at a canonical point

## Status and scope

**EXACT INTERVAL LOCAL INCOMPATIBILITY FOR THE B228 `eta=3,5,6` SYSTEM AT
ONE CANONICAL PARAMETER POINT.**  B228 reduces simultaneous local solvability
to a two-dimensional source-span test.  B230 evaluates that test at both
certified B227 point-layer phase zeros for

\[
 \delta=\frac1{100},\quad B=\delta^2,\quad q_{\rm low}=\delta^3,
 \quad \beta=\delta^4,\quad \lambda=\frac52,
 \quad h\ne0.
\tag{1}
\]

At both phases, an exact outward-rational determinant excludes the source
from the span of the two fundamental responses.  Thus no smooth local pair
`(H4,H5)` solves the displayed three equations near either zero at this
parameter point.  The strict signs persist in an unspecified open
neighborhood of the normalized parameter triple and, profilewise, for each
fixed sufficiently narrow B218 layer.

No uniform parameter box or finite-width threshold is supplied.  The other
generated shells, a global periodic solve, monodromy, a stationary root,
trajectory control, a regularity theorem, and any Clay claim remain open.

## 1. One normalization and one derivative coordinate

Every prime below is `d/dz`.  Put

\[
 S=\frac WB=\sin\vartheta,
 \qquad Q=\frac qB=t\bar q,
 \qquad t=\frac{q_{\rm low}}B=\frac1{100},
 \qquad \kappa=\frac\beta B=\frac1{10000}.
\tag{2}
\]

The B225 coefficient is

\[
 \frac{Q_3}{B}=-S R,
 \qquad R=1-2Q^2.
\tag{3}
\]

This section does not change from `z` to the B228 `y` coordinate.  B227's
orientation-normalized variable is used only to reconstruct the derivatives
of `S` at the unknown certified root.

## 2. Exact adjacent flow and its two fundamental solutions

Write

\[
 Y=\binom KJ=\binom{H_4}{H_5}.
\tag{4}
\]

After division by `B`, the B228 `eta=3,6` equations are

\[
 A Y'+C Y=0,
\tag{5}
\]

where

\[
 A=\begin{pmatrix}S&Q\\Q&S\end{pmatrix},
 \qquad
 C=\begin{pmatrix}
 4S'&\frac52Q'\\
 -2Q'&-5S'
 \end{pmatrix}.
\tag{6}
\]

On a neighborhood where

\[
 \Delta=S^2-Q^2\ne0,
\tag{7}
\]

the system is

\[
 \boxed{Y'=M Y,\qquad M=-A^{-1}C,}
\tag{8}
\]

with

\[
 M=\frac1\Delta
 \begin{pmatrix}
 -(4SS'+2QQ')&-(\frac52SQ'+5QS')\\
 4QS'+2SQ'&\frac52QQ'+5SS'
 \end{pmatrix}.
\tag{9}
\]

Let `z0` be either B227 zero.  The fundamental matrix is the unique local
solution

\[
 \Phi'=M\Phi,
 \qquad \Phi(z_0)=I.
\tag{10}
\]

Its columns

\[
 \Phi_1(z_0)=\binom10,
 \qquad
 \Phi_2(z_0)=\binom01
\tag{11}
\]

are the two fundamental solutions.  Every solution of (5) is
`Y=Phi c` for one constant vector `c`.

At a zero of `S`, (9) becomes

\[
 M(z_0)=
 \begin{pmatrix}
 2Q'/Q&5S'/Q\\
 -4S'/Q&-(5/2)Q'/Q
 \end{pmatrix},
\tag{12}
\]

which exactly reproduces the B228 simple-zero trace formulas.

## 3. The scalar source and covariant row test

Put

\[
 \mu_5=25-\lambda=\frac{45}{2},
 \qquad P=M'+M^2.
\tag{13}
\]

Since `Y''=P Y`, the normalized beta-complete `eta=5` equation

\[
 S K'-4S'K+\kappa(-J''+\mu_5J)=hF,
 \qquad
 F=-\frac23(SR)'
\tag{14}
\]

is the row constraint

\[
 L_0Y=hF,
\tag{15}
\]

where

\[
 \boxed{
 L_0=\left(
 SM_{11}-4S'-\kappa P_{21},
 SM_{12}+\kappa(\mu_5-P_{22})
 \right).
 }
\tag{16}
\]

Along the flow (8), define

\[
 \boxed{L_{n+1}=L_n'+L_nM.}
\tag{17}
\]

Then every simultaneous solution satisfies

\[
 L_n(z_0)Y(z_0)=hF^{(n)}(z_0),
 \qquad n=0,1,2.
\tag{18}
\]

Equivalently, if

\[
 \psi_i(z)=L_0(z)\Phi_i(z),
\tag{19}
\]

then local solvability requires `hF` to lie in the span of the two scalar
functions `psi1,psi2`.

Use the column order `(K,J,F)` and define the normalized determinants

\[
 T=\det\begin{pmatrix}
 L_{0,1}&L_{0,2}\\
 L_{1,1}&L_{1,2}
 \end{pmatrix}_{z=z_0},
\tag{20}
\]

\[
 \boxed{
 D=\det\begin{pmatrix}
 L_{0,1}&L_{0,2}&F\\
 L_{1,1}&L_{1,2}&F'\\
 L_{2,1}&L_{2,2}&F''
 \end{pmatrix}_{z=z_0}.
 }
\tag{21}
\]

Nonzero `D` is already an incompatibility certificate.  Nonzero `T` also
shows that the first two equations select a unique candidate trace, which
the third equation rejects.

Before normalization, the first two determinant columns each acquire one
factor `B`, while the source column acquires `hB`.  Hence

\[
 T_{\rm phys}=B^2T,
 \qquad
 D_{\rm phys}=hB^3D.
\tag{22}
\]

The displayed signs below use `h=1` only as a convention.  Negative `h`
reverses the physical `D` sign but cannot restore compatibility; `h=0` is
excluded in (1).

## 4. Directed interval evaluation

B230 reuses B227's exact `Fraction` endpoint arithmetic, rational enclosures
of `pi` and `sqrt(3/2)`, and certified point-layer root brackets.  It forms
fourth-order Taylor jets in `z`, with coefficients `f^(n)(z0)/n!`, and
propagates every addition, multiplication, and reciprocal outward.

The two root brackets are

\[
 z_0\in[0.22810110266,0.22810110267]
 \quad(\theta_0=+\pi/4),
\tag{22a}
\]

\[
 z_0\in[0.34872505512,0.34872505513]
 \quad(\theta_0=-\pi/4).
\tag{22b}
\]

For the whole certified root brackets, `|S|` is bounded by the certified
phase-residual radius, using `|sin u|<=|u|`, while B227 encloses `bar q`
away from zero.  Therefore

\[
 \begin{array}{c|c}
 \theta_0&\Delta=S^2-Q^2\text{ on the root bracket}\\ \hline
 +\pi/4&[-5.907150313068502,-5.907150310860779]10^{-7}\\
 -\pi/4&[-9.380973144563202,-9.380973142309005]10^{-7}
 \end{array}
\tag{23}
\]

is strictly negative.  Thus every reciprocal used in (9) is certified on
the bracket, not merely at a floating root.

The determinant enclosures are

\[
 \begin{array}{c|c|c}
 \theta_0&T&D\text{ for }h=1\\ \hline
 +\pi/4&
 [-5.990700160057820,-5.990700133123194]10^{15}&
 [-1.115973671809223,-1.115973662064855]10^{26}\\
 -\pi/4&
 [3.703285572939003,3.703285583683943]10^{16}&
 [-2.593367076796474,-2.593367062193080]10^{27}
 \end{array}
\tag{24}
\]

Both source-span intervals are strictly negative.  Equations (18)--(21)
therefore prove:

\[
 \boxed{
 \text{At both B227 point-layer zeros, no smooth local }(H_4,H_5)
 \text{ solves the exact }\eta=3,5,6\text{ system under (1).}
 }
\tag{25}
\]

## 5. Qualitative persistence and exact boundary

The entries of `D` are rational functions of the normalized fourth jets and
the parameters `(t,kappa,mu5)` wherever (7) holds.  The strict signs in
(23)--(24) therefore persist in some open neighborhood of

\[
 (t,\kappa,\mu_5)=\left(\frac1{100},\frac1{10000},\frac{45}{2}\right).
\tag{26}
\]

No numerical parameter box is certified.

The derivative count closes at `C4`: local `C4` convergence of `Q` gives the
needed `C4` convergence of `theta` and `S`; then `M` is `C3`, `L0` is `C2`,
`L1` is `C1`, `L2` is continuous, and `F` is `C2`.  B227's periodic-
convolution argument supplies that local `C4` convergence on root
neighborhoods separated from the layer center, together with simple-root
continuation.  Consequently, for each fixed admissible even layer density,
there is an existential sufficiently small width for which both continued
determinants remain nonzero at the fixed parameters (1).  This conclusion is
profilewise; no uniform width threshold is proved.

The theorem is local and ansatz-scoped.  It does not solve the other
`eta=1,2,4,7,8` equations or the beta equation for `H4`, construct periodic
coefficients across all zeros, settle monodromy, construct a stationary
root, control a trajectory, establish Navier--Stokes regularity, or solve a
Clay problem.

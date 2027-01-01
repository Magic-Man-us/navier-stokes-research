# B221 draft: common-profile toroidal closure classification

## Status and scope

**EXACT FINITE-SUPPORT CLASSIFICATION.**  This note closes the finite
horizontal search requested after B220, under one precise ansatz: every
horizontal coefficient is toroidal and carries the same nonconstant real
vertical factor.  If the horizontal zero coefficient is excluded, no finite
support in any lattice box can produce only a nonzero pure-streamwise
`(0,2)` quadratic output.  In particular, no finite addition inside
`|xi|,|eta|<=3` can cancel all B220 companion shells while retaining its
target.

There is one sharp escape.  If a horizontally constant transverse drift is
allowed, the complete solution is a drift plus a streamwise shear, and the
desired harmonic is generated with no other output.  This zero-mode escape
is not a nonzero-horizontal toroidal coefficient; it is also excluded by the
full mean-zero condition whenever the common vertical factor has nonzero
mean.

The result concerns a finite common-profile algebraic ansatz.  Different
vertical profiles, poloidal coefficients, infinite support, and cancellation
through additional stationary equations remain outside its scope.  Nothing
below is a stationary root, branch, trajectory, regularity theorem, or Clay
claim.

## 1. Exact problem

Let

\[
 \chi\in C^\infty(\mathbb T;\mathbb R)
\tag{1}
\]

be nonzero and nonconstant, and let

\[
 U=(u,v):\mathbb T^2\longrightarrow\mathbb R^2
\tag{2}
\]

be a real trigonometric polynomial satisfying

\[
 \partial_xu+\partial_yv=0.
\tag{3}
\]

Define the three-dimensional horizontal field

\[
 h(x,y,z)=\chi(z)(u(x,y),v(x,y),0).
\tag{4}
\]

Every nonzero horizontal Fourier coefficient of `U` is toroidal because
the divergence-free polarization space in two horizontal dimensions is
one-dimensional.  Reality is exactly the usual conjugate symmetry.

Let

\[
 W=-(U\mathbin\cdot\nabla_{x,y})U.
\tag{5}
\]

Since `h3=0`, the unprojected three-dimensional nonlinearity is simply

\[
 -(h\mathbin\cdot\nabla)h=\chi^2(W,0).
\tag{6}
\]

The desired closed output is

\[
 N(h)=\chi(z)^2G(y)e_1,
\tag{7}
\]

where

\[
 G(y)=F e^{2iy}+\overline F e^{-2iy},
 \qquad F\ne0.
\tag{8}
\]

Equation (7) says that the Leray-projected quadratic output has the
prescribed pure streamwise `(0,+-2)` coefficients and no other horizontal
output.

## 2. Three-dimensional Leray forces raw horizontal closure

Because `chi` is nonconstant, `chi^2` is nonconstant.  Hence there is an
integer

\[
 n_*\ne0
 \qquad\hbox{with}\qquad
 \widehat{\chi^2}(n_*)\ne0.
\tag{9}
\]

For a horizontal wavevector `K`, the corresponding raw coefficient of (6)
at full wavevector `(K,n_*)` is

\[
 \widehat{\chi^2}(n_*)(\widehat W_K,0).
\tag{10}
\]

The kernel of the three-dimensional Leray projector at `(K,n_*)` is the
one-dimensional span of `(K,n_*)`.  A horizontal vector with zero third
component can lie in that kernel only when it is zero, because `n_*` is
nonzero.  Applying this observation to the difference between (6) and (7)
gives

\[
 \boxed{W(x,y)=G(y)e_1.}
\tag{11}
\]

Thus pressure cannot hide any companion horizontal coefficient in a
nonconstant common-profile ansatz.  Full projected closure is equivalent to
raw two-dimensional closure.

This is the load-bearing difference from a purely two-dimensional Leray
calculation.  If `chi` were constant, (9) would fail and horizontal gradient
outputs could be removed by the two-dimensional projector.  That separate
constant-profile problem is not covered here.

## 3. Determinant and rank rigidity

Put

\[
 M=\nabla U
 =\begin{pmatrix}
 u_x&u_y\\
 v_x&v_y
 \end{pmatrix}.
\tag{12}
\]

Equation (3) says

\[
 \operatorname{tr}M=0.
\tag{13}
\]

The target in (11) is divergence free.  On the other hand,

\[
 \operatorname{div}((U\mathbin\cdot\nabla)U)
 =\sum_{i,j}\partial_iU_j\,\partial_jU_i
 =\operatorname{tr}(M^2).
\tag{14}
\]

For a two-by-two matrix,

\[
 \operatorname{tr}(M^2)
 =(\operatorname{tr}M)^2-2\det M.
\tag{15}
\]

Equations (11), (13)--(15) therefore imply

\[
 \boxed{\det\nabla U=0\quad\hbox{everywhere}.}
\tag{16}
\]

Because `G` is a nonzero trigonometric harmonic, there is a nonempty open
strip on which `G(y)` is nonzero.  On that strip,

\[
 MU=(U\mathbin\cdot\nabla)U=-G(y)e_1\ne0.
\tag{17}
\]

Hence `M` has rank at least one.  Equation (16) makes its rank exactly one,
and (17) shows that its image contains `e1`.  Consequently

\[
 \operatorname{im}M=\operatorname{span}\{e_1\}
\tag{18}
\]

throughout that open strip.  The second row of `M` vanishes there:

\[
 v_x=v_y=0.
\tag{19}
\]

Equation (3) then also gives

\[
 u_x=0.
\tag{20}
\]

The derivatives in (19)--(20) are trigonometric polynomials.  Vanishing on
a nonempty open set implies that they vanish identically.  We have proved
the global form

\[
 \boxed{U(x,y)=(u(y),c)}
\tag{21}
\]

for a real constant `c`.

Substitution back into (5) completes the classification:

\[
 \boxed{W(y)=-c\,u'(y)e_1.}
\tag{22}
\]

## 4. Nonzero-toroidal no-go and the zero-mode escape

The constant transverse coefficient `c e2` in (21) is the horizontal
Fourier mode `(xi,eta)=(0,0)`.  Standard toroidal lattice searches exclude
that mode because a nonzero horizontal wavevector is needed to define the
toroidal polarization.

If the horizontal zero mode is excluded, then `c=0`, and (22) gives

\[
 W=0,
\tag{23}
\]

contradicting `F!=0` in (8).  Therefore no finite reality-completed set of
nonzero horizontal toroidal modes with one common nonconstant vertical
factor can have only a nonzero pure streamwise `(0,+-2)` quadratic output.
Equivalently, under the stated support restriction,

\[
 \boxed{G=0.}
\tag{24}
\]

This excludes the entire `|xi|,|eta|<=3` search box and every larger finite
box at once.  In particular, the `(2,+-2)` companions of the B220
three-representative compensator cannot all be cancelled by finitely many
additional common-profile nonzero toroidal modes without creating another
output.

If the horizontal zero mode is allowed, (21)--(22) give the unique escape
form.  Write

\[
 u(y)=u_0+a e^{2iy}+\overline a e^{-2iy}.
\tag{25}
\]

For any nonzero real `c`, choosing

\[
 \boxed{a=\frac{iF}{2c}}
\tag{26}
\]

gives

\[
 -c u'(y)e_1
 =F e^{2iy}e_1+\overline F e^{-2iy}e_1.
\tag{27}
\]

There are no other quadratic outputs.  Its horizontal support is exactly

\[
 \boxed{\{(0,0),(0,2),(0,-2)\},}
\tag{28}
\]

apart from an optional dynamically inert constant streamwise coefficient
`u0 e1`.

## 5. Mean-zero and stationary-equation boundaries

The three-dimensional spatial mean of (4), (21) is

\[
 \langle h\rangle
 =\widehat\chi(0)(u_0,c,0).
\tag{29}
\]

Thus, if the phase space has zero total mean and

\[
 \widehat\chi(0)\ne0,
\tag{30}
\]

the transverse drift `c` is forbidden and the escape (25)--(28) disappears.
This applies, for example, to a one-signed localized bump.  If `chi` has
zero vertical mean, the total mean condition alone does not remove the
horizontally constant transverse coefficient; the nonzero-horizontal
toroidal restriction still does.

The escape is algebraically exact but is not a stationary root.  It closes
only the prescribed quadratic output.  Its beta-elliptic equations,
couplings to the B218 planar response and base shear, and compatibility with
a target vertical profile must be checked separately.  No such completion
is claimed here.

## Verdict

The B221 finite search has a sharp structural answer:

- with the standard nonzero-horizontal toroidal support, finite closure is
  impossible for every lattice size;
- with a horizontal-zero transverse drift, the smallest support
  `{(0,0),(0,+-2)}` plus conjugacy closes exactly and is the only possible
  horizontal form;
- nonzero vertical mean plus the full mean-zero phase-space condition removes
  that escape.

The next falsifiable gate is therefore not a larger common-profile toroidal
lattice.  It must use at least one ingredient outside this theorem: distinct
vertical profiles, a poloidal coefficient, an admissible horizontal-zero
mode with its full stationary equations, or infinite support.

## Truth boundary

- The Leray reduction, determinant identity, rank argument, and zero-mode
  construction are exact.
- The no-go covers finite horizontal trigonometric polynomials with one
  common nonconstant vertical factor and no horizontal-zero transverse drift.
- It is not a no-go for different profiles, poloidal modes, infinite support,
  or the full stationary equation.
- No stationary root, quartic theorem or counterexample, branch, trajectory,
  regularity, Clay, or novelty claim is made.

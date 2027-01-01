# B221 research record: finite common-profile toroidal closure is impossible

## Question

B220 gives a three-representative toroidal compensator whose pure
streamwise `(0,2)` output cancels the `12/275` failure without changing the
`282/275` planar-stress channel.  It also creates unavoidable companion
shells.  B221 asks whether finitely many additional toroidal modes in a
small horizontal lattice can cancel every companion while retaining only
the target.

## Exact reduction

Let

\[
h(x,y,z)=\chi(z)(U(x,y),0),
\]

where `chi` is real and nonconstant and `U=(u,v)` is a real divergence-free
horizontal trigonometric polynomial.  Put

\[
W=-(U\cdot\nabla)U.
\]

Because `chi^2` has a nonzero vertical Fourier mode, a nonzero raw
horizontal coefficient cannot lie in the kernel of the three-dimensional
Leray projector: the projector kernel at `(K,n)` is spanned by `(K,n)`,
which is not horizontal when `n!=0`.  Therefore projected closure to only

\[
\chi^2G(y)e_1
\]

forces the exact raw identity

\[
\boxed{W=G(y)e_1.}
\]

## Rigidity

Let `M=grad U`.  Since `div U=0`, `tr M=0`.  Since the target is divergence
free,

\[
0=\operatorname{div}((U\cdot\nabla)U)
=\operatorname{tr}(M^2)
=-2\det M.
\]

On any open strip where `G!=0`, `MU=-G e1` is nonzero.  Thus `M` has rank
one, and its image is exactly `span(e1)`.  Its second row vanishes, and
incompressibility also gives `u_x=0`.  Trigonometric-polynomial analyticity
extends these identities globally:

\[
\boxed{U=(u(y),c),\qquad W=-c u'(y)e_1.}
\]

The constant `c e2` is precisely the horizontal zero mode.

## Sharp dichotomy

If the horizontal zero coefficient is excluded, `c=0`, so `W=0`.  No finite
reality-completed set of nonzero horizontal toroidal modes can produce the
nonzero target with every other output cancelled.  This excludes the full
`|xi|,|eta|<=3` box and every larger finite box, not just the B220 support.

If the horizontal zero coefficient is allowed, it is the unique escape.
For

\[
G(y)=F e^{2iy}+\overline F e^{-2iy},
\]

choose any nonzero real `c` and

\[
u(y)=\frac{iF}{2c}e^{2iy}
+\overline{\frac{iF}{2c}}e^{-2iy}.
\]

Then `-c u'=G` exactly, and there are no other outputs.  The horizontal
support is `{(0,0),(0,+-2)}` plus conjugacy.

If `mean(chi)!=0`, the full three-dimensional mean-zero condition excludes
the constant transverse drift and removes this escape.  If `mean(chi)=0`,
the mean condition alone does not remove it.

## Assessment

A larger finite common-profile toroidal lattice cannot repair B220.  Any
next closure attempt must change the ansatz by using distinct vertical
profiles, a poloidal mode, an admissible horizontal-zero coefficient with
all of its stationary equations, or infinite support.

This is an exact finite-ansatz theorem, not a stationary root, quartic
theorem or counterexample, trajectory, regularity result, Clay claim, or
novelty claim.

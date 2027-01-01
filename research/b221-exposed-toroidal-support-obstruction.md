# B221 research record: exposed toroidal support obstruction

## Question

Can a finite reality-completed horizontal toroidal packet have all of its
quadratic output confined to `(0,+-2)`, or to those targets plus its input
support?

Not without a profile hypothesis. Collinear packets, constant vertical
profiles on one horizontal circle, and disjoint vertical supports give
exact counterexamples with empty projected output. A sharp exposed-pair
criterion survives.

## Exact pair algebra

For `k=(xi,eta)`, use `e_k=Jk/|k|` with `Jk=(-eta,xi)`. If

\[
u_p=g_p(z)e_p,
\qquad
u_q=g_q(z)e_q,
\]

then the raw coefficient at `p+q` is exactly

\[
-i\frac{\det(p,q)}{|p||q|}J(q-p)g_pg_q.
\]

It vanishes before Leray exactly for a parallel pair or zero profile
product. A nonparallel nonzero pair is killed by three-dimensional Leray
exactly when

\[
|p|=|q|
\quad\hbox{and}\quad
g_pg_q\ \hbox{is vertically constant}.
\]

Nonzero vertical frequencies always survive. At vertical frequency zero,
the surviving transverse factor is proportional to `|q|^2-|p|^2`.

## Exposed-pair theorem

For every finite symmetric support `S` spanning `R^2`, a generic functional

\[
\ell_\gamma(\xi,\eta)=\xi+\gamma\eta
\]

with sufficiently small nonzero `gamma` selects a unique maximal vector `p`
and a unique maximal vector `q` not parallel to `p`, both with positive
functional value. Their sum is the unique maximal nonparallel pair output
and satisfies

\[
p+q\notin S\cup\{(0,2),(0,-2)\}.
\]

If `g_p g_q` is nonzero and not the equal-radius constant exception, the
projected coefficient at `p+q` is nonzero and has no second pair available
to cancel it.

In particular, if every coefficient is `c_k*g(z)` with a common real `g`,
with `c_k!=0`, reality convention `c_(-k)=-conjugate(c_k)`, and `g^2`
nonconstant, no finite spanning support can confine its output to the target
plus its input support. The minus sign compensates for `e_(-k)=-e_k`. This
covers a common critical-layer profile.

## Exact exceptions

- Collinear support makes every polarization determinant zero.
- Constant vertical profiles on one horizontal circle make every raw pair
  a horizontal gradient after projection. The smallest noncollinear example
  is `S={+-(1,0),+-(0,1)}`.
- Two nonparallel reality pairs with smooth profiles on disjoint vertical
  intervals have zero cross product and hence zero nonlinearity, even when
  their horizontal lengths differ.

These counterexamples show why the unrestricted arbitrary-profile theorem
is false. Their output is empty; they do not produce `(0,+-2)` nontrivially.

## Next gate and truth boundary

The remaining exact classification problem is whether distinct overlapping
profiles can make every exposed pair exceptional without decomposing into
single-circle or pointwise-disjoint pieces. No such classification, target
construction, stationary root, inverse theorem, trajectory, global
regularity, Clay, or novelty claim is made.

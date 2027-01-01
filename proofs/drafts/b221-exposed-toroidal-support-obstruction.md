# B221 draft: exposed toroidal support obstruction and exact exceptions

## Status and scope

**EXACT SCOPED FINITE-SUPPORT THEOREM AND COUNTEREXAMPLES.** A universal
horizontal-support obstruction is false for arbitrary vertical profiles:
different horizontal lines may have disjoint vertical supports, and a
vertically constant packet on one horizontal Fourier circle has zero
projected Euler nonlinearity. Both mechanisms give finite noncollinear
counterexamples whose quadratic output is empty.

There is nevertheless an exact outer-pair theorem. Every finite
reality-completed horizontal support which spans `R^2` has a unique exposed
nonparallel pair whose sum lies outside the input support and outside the
prescribed target `(0,+-2)`. Its raw toroidal coefficient is an explicit
polarization determinant. The output survives three-dimensional Leray
unless the pair has equal horizontal length and its scalar profile product
is vertically constant. Because the exposed representation is unique, no
other convolution can cancel it.

Consequently a common nonconstant vertical profile cannot have its
quadratic output confined to the target, or to the target plus its input
support. The result is a finite-support obstruction, not a stationary-root,
inverse, trajectory, or global-regularity theorem.

## 1. Toroidal packet and exact pair coefficient

Let `S` be a finite subset of `Z^2` such that

\[
S=-S,
\qquad
0\notin S.
\tag{1}
\]

For `k=(xi,eta)`, put

\[
Jk=(-\eta,\xi),
\qquad
e_k=\frac{Jk}{|k|}.
\tag{2}
\]

A horizontal toroidal packet has coefficients

\[
u_k(z)=g_k(z)e_k,
\qquad
g_{-k}=-\overline{g_k},
\tag{3}
\]

where every `g_k` is smooth and periodic. Multiple toroidal coefficients at
one horizontal wavevector have already been combined into `g_k`. The minus
sign is required because `e_(-k)=-e_k`; it gives
`u_(-k)=conjugate(u_k)` and hence a real field.

For distinct representatives `p,q`, the coefficient at horizontal output
`h=p+q` before Leray is

\[
\begin{aligned}
R_{p,q}
&=-i\left[(u_p\mathbin\cdot q)u_q
+(u_q\mathbin\cdot p)u_p\right]\\
&=-i\frac{\det(p,q)}{|p||q|}
J(q-p)g_p g_q.
\end{aligned}
\tag{4}
\]

Thus parallel pairs, including self and opposite pairs, vanish. A
nonparallel pair has a nonzero raw vector whenever `g_p g_q` is not
identically zero.

## 2. Exact three-dimensional Leray exception

Let

\[
b(z)=g_p(z)g_q(z)
=\sum_{n\in\mathbb Z}\widehat b(n)e^{inz}.
\]

At vertical frequency `n`, three-dimensional Leray sends the horizontal raw
vector in (4) to

\[
P_{(h,n)}(J(q-p),0)
=(J(q-p),0)
-\frac{(h,n)\,[h\mathbin\cdot J(q-p)]}{|h|^2+n^2}.
\tag{5}
\]

For `n!=0`, a nonzero horizontal vector cannot be parallel to `(h,n)`, so
(5) is nonzero. At `n=0`, its component along the horizontal divergence-free
direction `Jh` is proportional to

\[
J(q-p)\mathbin\cdot Jh
=(q-p)\mathbin\cdot(p+q)
=|q|^2-|p|^2.
\tag{6}
\]

It follows that a nonparallel pair with nonzero product is killed completely
by Leray if and only if

\[
\boxed{
|p|=|q|
\quad\hbox{and}\quad
g_p g_q\ \hbox{is vertically constant}.
}
\tag{7}
\]

The zero constant corresponds to disjoint profile supports. Equation (7)
is the complete pairwise exception, not only a sufficient condition.

## 3. Exposed active-pair lemma

Let

\[
T=\{(0,2),(0,-2)\}.
\tag{8}
\]

Assume `S` spans `R^2`. There is a real linear functional `ell` and an
ordered pair `p,q` in `S` with the following properties:

1. `p` is the unique maximizer of `ell` on `S`;
2. `q` is the unique maximizer of `ell` among vectors not parallel to `p`;
3. `ell(q)>0`;
4. `{p,q}` is the unique nonparallel unordered pair maximizing
   `ell(r+s)`;
5. `p+q` does not belong to `S union T`.

Here is a direct construction. Because `S` spans the plane, it contains a
vector with nonzero first coordinate. Take

\[
\ell_\gamma(\xi,\eta)=\xi+\gamma\eta
\tag{9}
\]

with `gamma` nonzero, sufficiently small, and outside the finite set of
values producing ties. Symmetry and integrality give a unique maximizer `p`
with `ell_gamma(p)>0`. The nonparallel subset is nonempty and symmetric, so
its unique maximizer `q` also has `ell_gamma(q)>0`. Shrinking `|gamma|` if
necessary gives

\[
|\ell_\gamma(0,2)|
<\ell_\gamma(p).
\tag{10}
\]

Every nonparallel pair either contains a vector parallel to `p`, in which
case its functional sum is at most `ell(p)+ell(q)`, or contains two vectors
not parallel to `p`, in which case its sum is at most `2ell(q)`. Since
`ell(p)>ell(q)`, the unique maximum is `{p,q}`. Finally,

\[
\ell(p+q)>\ell(p)
=\max_{k\in S}\ell(k)
\quad\hbox{and}\quad
\ell(p+q)>\max_{t\in T}\ell(t),
\tag{11}
\]

so `p+q` is outside `S union T`.

## 4. Outer-support theorem

Apply the lemma and suppose its exposed pair satisfies

\[
g_p g_q\not\equiv0
\tag{12}
\]

and is not the exception (7). Then the projected quadratic coefficient at
`p+q` is nonzero.

Indeed, (4)--(7) prove nonvanishing. If another nonparallel pair produced
the same horizontal output, its functional sum would equal
`ell(p+q)`, contradicting the unique maximum in the lemma. Parallel pairs
have zero raw coefficient. Hence no other convolution can cancel this
output. By (11), it lies outside both the input support and the prescribed
target.

This proves:

> **Exposed toroidal support obstruction.** A finite reality-completed
> toroidal packet satisfying (12) and avoiding (7) on one exposed pair
> cannot have its quadratic horizontal output confined to `T`, or to
> `S union T`.

A useful profile-level corollary removes the pairwise hypothesis. Suppose
`g` is real and

\[
g_k(z)=c_k g(z),
\qquad
c_k\ne0,
\qquad
c_{-k}=-\overline{c_k},
\tag{13}
\]

for every `k` in `S`, and `g^2` is not vertically constant. Then the product
on every nonparallel pair is nonzero and nonconstant, so (7) never applies.
Every finite symmetric spanning support with a common nonconstant profile
therefore generates an output outside `S union T`.

This includes the common critical-layer profile used by the minimal B218
and B220 toroidal packets.

## 5. Exact exceptions and smallest counterexamples

The assumptions above are necessary.

### 5.1 Collinear support

If `S` is collinear, every determinant in (4) vanishes. Therefore

\[
P((u\mathbin\cdot\nabla)u)=0
\]

for arbitrary scalar vertical profiles. A single reality pair `+-p` is the
smallest counterexample to any universal statement.

### 5.2 One circle with constant vertical profiles

Suppose every `k` in `S` has the same horizontal length and every `g_k` is
vertically constant. Each nonparallel pair satisfies (7), so again

\[
P((u\mathbin\cdot\nabla)u)=0.
\]

The smallest noncollinear example is

\[
S=\{(1,0),(-1,0),(0,1),(0,-1)\}.
\tag{14}
\]

It is the Fourier form of the familiar fact that a two-dimensional velocity
whose streamfunction is supported on one Laplace eigenspace has vorticity
proportional to streamfunction and hence zero projected Euler nonlinearity.

### 5.3 Disjoint vertical supports

Arbitrary symbolic profiles permit a still broader counterexample. Take

\[
S=\{+-(1,0),+-(0,2)\},
\tag{15}
\]

put the profiles on the first reality pair in one open `z` interval, and put
the profiles on the second pair in a disjoint interval. Cross products
vanish pointwise and same-line determinants vanish, so the projected
quadratic nonlinearity is zero although
the support spans the plane and uses two horizontal radii.

Thus no theorem for completely arbitrary vertical profiles can omit an
overlap or active-pair hypothesis.

## 6. Verdict and next gate

The convex-hull route gives a sharp finite-support statement:

- a unique exposed nonparallel pair always exists for a spanning symmetric
  horizontal support;
- its output lies outside the input and `(0,+-2)` target support;
- only a zero product or the equal-radius vertically constant Leray
  exception can silence that pair.

The common nonconstant-profile ansatz is therefore closed by an exact
outer-support no-go. The unrestricted arbitrary-profile question has the
counterexamples in Section 5.

The next falsifiable gate is to allow distinct overlapping profiles and ask
whether every exposed pair can be made exceptional simultaneously without
forcing a common single-circle or pointwise-disjoint decomposition. That
classification is not proved here.

## Truth boundary

- Equations (4)--(7) and the exposed-pair lemma are exact.
- The theorem is conditional on one exposed product being active and not
  Leray-exceptional; the common-profile corollary supplies a concrete broad
  sufficient condition.
- The counterexamples have empty projected quadratic output; they do not
  generate the prescribed target nontrivially.
- No classification of all distinct-profile cancellations is claimed.
- No stationary root, branch, inverse theorem, trajectory, global
  regularity, Clay, or novelty claim is made.

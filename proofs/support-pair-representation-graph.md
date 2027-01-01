# A support-size-independent pair-representation graph obstruction

## Scope

Let `K=-K` be the exact nonzero Fourier support of a real Hermitian, mean-zero,
divergence-free trigonometric polynomial on the three-torus. Thus

```text
u_hat(-k)=conjugate(u_hat(k)),       k.u_hat(k)=0,
u_hat(k)!=0 exactly when k is in K.
```

The actual-absent characters are

```text
A(K)=(-(K+K)) \ (K union {0}).
```

Because `K=-K`, the underlying set is also `(K+K) \ (K union {0})`. The leading
minus records that inputs summing to `w` contribute to the derivative at character `-w`.

This note gives two exact results with no support-count or Fourier-bandwidth bound:

1. a directed plane-label theorem that turns the complete singleton part of the actual
   pair-representation graph into an exact-support contradiction or an `S=0` certificate;
2. a sharp bound of at most nine antipodal pairs for a local core shielding all generic
   differences of one non-equal-shell active triad.

Neither result says that its graph hypotheses hold for every finite rank-three support. A known
six-pair support is an exact frontier for the first theorem, and a known rank-two field is an
outer-system counterexample with nonzero stretching. The residual statement needed to go beyond
the graph theorem is isolated as an unproved conjecture below.

## The sum-fiber factor hypergraph

For every output `w in K+K`, define its complete unordered representation fiber, including
repeated inputs, by

```text
R_K(w)={{x,y}_multi: x,y in K and x+y=w}.                 (1)
```

The **sum-fiber factor hypergraph** has signed mode vertices `x in K`, output vertices
`w in K+K`, and one factor incidence `(w;{x,y})` for every member of (1). Output vertices are
colored zero, occupied, or actual-absent. A repeated-input representation `{x,x}` is a loop.
The antipodal involution sends

```text
(w;{x,y}) to (-w;{-x,-y}).                               (2)
```

Two elementary facts are exact and useful.

**Fiber-matching lemma.** Distinct representations in one fiber share no signed input. If
`{x,y}` and `{x,z}` both represent `w`, then `x+y=x+z` gives `y=z`; the two representations were
the same. This also covers loops. Thus each `R_K(w)` is a matching with possible loops.

**Hermitian-fiber lemma.** Negation is a bijection from `R_K(w)` to `R_K(-w)`. This is (2), and
its inverse is the same map. It is therefore enough to enumerate one output from each antipodal
pair, provided the signed inputs and their signs are retained.

These facts do not make a multiply represented output separable. The actual transverse `DS`
row at `-w` is the sum of the tensor contributions of every pair in `R_K(w)`. Matching means the
monomials use disjoint signed input vertices; it does not prevent cancellation between them.

## The one-sided local input

Suppose `w=x+y` is nonzero and actual-absent, `R_K(w)={{x,y}}`, and `x,y` are noncollinear. The
one-sided unique-pair theorem in
[`finite-support-clean-edge-obstruction.md`](finite-support-clean-edge-obstruction.md) says that

```text
|x|^2!=|y|^2 and |x|^2!=|w|^2
```

together with the two transverse outer equations forces

```text
u_hat(x) in span_C{x,y}.                                  (3)
```

No comparison between `|y|` and `|w|` is needed for (3). The symmetric condition at `y` forces
the analogous conclusion there. When all three squared lengths are distinct, both endpoints are
forced into the pair plane.

The exact determinant used at `x`, up to a common nonzero geometric factor, is

```text
4 |x|^2 |y| |w| (|x|^2-|y|^2)(|x|^2-|w|^2)
  * (a_+-a_-)^2.                                          (4)
```

If the coefficient at `x` were not planar, (4) would make the two outer rows invertible on the
other exact-supported coefficient, forcing that coefficient to vanish. Hence (3). The argument
does not divide by an individual helicity coordinate and remains valid when `|y|=|w|`.

## The directed plane-label theorem

For a singleton absent fiber `R_K(w)={{x,y}}`, attach the real plane

```text
Pi(x,y)=span_R{x,y}
```

as a directed label at `x` precisely when

```text
x cross y != 0,
|x|^2 != |y|^2,
|x|^2 != |w|^2.                                           (5)
```

Let `P(x)` be the set of all planes attached at `x`. Antipodal fibers attach the same real
planes at `-x`, so this can equivalently be stored on the antipodal vertex `[x]={x,-x}`. Define

```text
U_x = x_C^perp intersect (intersection over Pi in P(x) of Pi_C),   (6)
```

where the empty plane intersection is `C^3`.

**Theorem (directed plane-label theorem).** If both transverse components of `DS(u)` vanish at
every character in `A(K)`, then

```text
u_hat(x) in U_x                                             (7)
```

for every `x in K`.

If two distinct planes occur in `P(x)`, no exact-support field can satisfy the actual-absent
outer system. If no such conflict occurs and every non-equal-shell active triad has two endpoints
whose spaces in (6) lie in the complexified triad plane, then

```text
S(u)=0.                                                     (8)
```

This theorem is support-size-independent and has no Fourier-bandwidth parameter.

**Proof.** Apply the one-sided theorem independently to every label at `x`. Each application
gives membership in the corresponding complex pair plane, while divergence freedom gives
membership in `x_C^perp`. Their intersection is exactly `U_x`, proving (7).

Every plane in `P(x)` contains the radial line `C x`. Two distinct such complex planes intersect
in exactly `C x`. Since `x` is nonzero,

```text
C x intersect x_C^perp={0}.
```

Thus two labels force `u_hat(x)=0`, contradicting exact support.

Now let `p+q+r=0` be a noncollinear active triad and put
`L=span_R{p,q}`. If two of its coefficient spaces `U_p,U_q,U_r` lie in `L_C`, the corresponding
two coefficients are planar. The exact two-planar-endpoints identity makes the complete
symmetrized contribution of that triad zero for every value of the third coefficient. An
equal-shell active triad is already zero because its helical Vandermonde has two repeated curl
eigenvalues. Collinear closing triples vanish by divergence freedom. Under the stated incidence
hypothesis every cubic contribution is therefore zero, proving (8). `QED`

The theorem is a certificate, not an assertion that every support passes the certificate. It
also uses only actual-absent rows. It says nothing about occupied equations or full stationarity.

## Ordinary two-sided graph components

Let `G_2(K)` be the ordinary graph on antipodal supported vertices. Join `[x]` and `[y]` when some
signed pair `{x,y}` is a singleton actual-absent fiber, is noncollinear, and

```text
|x|^2, |y|^2, |x+y|^2 are pairwise distinct.               (9)
```

The edge carries `span_R{x,y}`. This plane is unchanged by changing either representative sign.
Condition (9) attaches the edge plane to both endpoints.

**Component-planarity corollary.** Under the hypotheses of the directed theorem and exact
support, every nontrivial connected component of `G_2(K)` lies in one real two-plane, and every
coefficient at a vertex of that component lies in its complexification. In particular, a
component whose wavevectors span `R^3` is an exact-support contradiction. If two modes of an
active noncollinear triad belong to one component, that triad has zero stretching.

**Proof.** Two incident edges with different planes give two labels at their common vertex and
contradict exact support. Planes therefore agree along every path. Fixing one edge propagates one
plane throughout its connected component. Every edge endpoint and every forced coefficient lies
in that plane. Two noncollinear modes of an active triad determine its wave plane, so their common
component plane is the triad plane and the two-planar identity applies. `QED`

## A sharp nine-pair shielding core

Let `T={p,q,r}` be a noncollinear triad with `p+q+r=0`. Its signed differences are represented by

```text
p-q: {p,-q},       q-r: {q,-r},       r-p: {r,-p}.        (10)
```

Call a difference generic when its two endpoint squared lengths and its output squared length
are pairwise distinct. The exact Gram lemma in
[`arbitrary-bandwidth-five-support-obstruction.md`](arbitrary-bandwidth-five-support-obstruction.md)
shows that every non-equal-shell triad has at least two generic differences.

A generic difference is **shielded in `K`** when it is occupied by a supported mode or its fiber
has another representation besides the one in (10). An unshielded generic difference is a
two-sided edge in `G_2(K)` and immediately kills the triad.

**Lemma (shielding core).** If every generic difference of `T` is shielded in a finite signed
support `K`, there is an antipodally closed subset `C_T` containing `T` with

```text
|C_T/{+-1}| <= 3+2g(T) <= 9,                              (11)
```

where `g(T)` is the number of generic differences. Every generic difference remains occupied or
multiply represented in `C_T`.

**Proof.** Start with the three antipodal pairs of `T`. For each generic difference, retain its
occupied antipodal pair if the output belongs to `K`. Otherwise choose one representation in
`R_K(w)` different from the base representation (10) and retain the at most two antipodal input
pairs that it uses. There are at most three differences. Hence at most six pairs are added to the
three triad pairs, proving (11). Each selected occupation or second representation remains in the
resulting subset, so every generic difference remains shielded. Repeated-input representations,
shared protectors, and already retained modes only decrease the bound. `QED`

The bound is sharp for this precise combinatorial statement. Take

```text
p=(1,0,0),        q=(0,2,0),        r=(-1,-2,0),

a1=(10,0,1),      b1=(-9,-2,-1),
a2=(20,0,2),      b2=(-19,4,-2),
a3=(30,0,3),      b3=(-32,-2,-3),
```

and

```text
K=+-{p,q,r,a1,b1,a2,b2,a3,b3}.                            (12)
```

The three differences have squared endpoint/output triples

```text
p-q: (1,4,5),       q-r: (4,5,17),       r-p: (5,1,8),
```

so all are generic. Their complete fibers are exactly

```text
R_K(p-q)={{p,-q},{a1,b1}},
R_K(q-r)={{q,-r},{a2,b2}},
R_K(r-p)={{r,-p},{a3,b3}}.                                (13)
```

To check completeness without a search, note that every old mode has third coordinate zero.
An old-plus-extra pair therefore cannot produce a difference in (13). An extra-plus-extra pair
has zero third coordinate only when its two third coordinates have equal magnitude and opposite
sign. At each magnitude `1,2,3`, the only resulting nonzero sums are the displayed difference
and its antipode; the other opposite-height pairings give zero. Different magnitudes cannot sum
to zero. A direct check of the six signed old modes leaves only the base representations in
(10). Thus (13) is complete.

The six alternative pairs use six distinct antipodal modes. Removing any one destroys the only
alternative representation of its corresponding difference, so every sub-support preserving all
three shields has all nine pairs.

### Why the outer equations do not descend

The shielding core is only an additive witness. The outer system does not descend from `K` to
`C_T`. The derivative row at `-w` is the sum of the tensor terms from the entire fiber `R_K(w)`;
deleting modes outside `C_T` deletes terms and can remove exact cancellations. Truncation can also
make formerly occupied characters newly absent, creating rows that the actual-absent system on
`K` never constrained. Therefore

```text
DS_K=0 does not imply DS_C_T=0.                            (14)
```

The arbitrary-bandwidth theorems through six pairs cannot simply be applied to an extracted
core. Any size-independent completion needs either representation-closed rows or a proof that
the contributions from outside the core can be peeled without changing the conclusion.

## Hostile exact boundaries

### The two-shell prism defeats exposed-edge-only propagation

Take the planar cycle

```text
(-2,3), (-3,2), (0,-4), (2,-3), (3,-2), (0,4)
```

at heights `+-1`. Its vertices lie on squared shells `14` and `17`. The directed labels from
prism edges alone never give two planes at one antipodal vertex. The complete actual pair graph,
however, contains the singleton nonedge pairs

```text
{(-3,2,1),(0,4,1)},       {(-2,3,-1),(0,-4,-1)}.
```

Their primitive normals are `(2,-3,12)` and `(7,2,-8)`. The pairs meet the same antipodal vertex
`[(0,4,1)]`, so the full graph gives an exact-support contradiction. This is why the theorem uses
all actual pair representations, not only hull edges.

### Cube, cross-polytope, and equal-shell supports

The regular cross-polytope `+-{e1,e2,e3}` and the cube with positive representatives

```text
(1,1,1), (1,1,-1), (1,-1,1), (-1,1,1)
```

have no directed labels: every noncollinear singleton pair has equal-length endpoints. They also
have no noncollinear active triad, so their stretching is zero for the separate no-triad reason.
The anisotropic cross-polytope `+-{e1,2e2,3e3}` instead gives distinct plane labels and is
excluded by the graph despite having no active triad.

The rank-three support

```text
+-{(1,-1,0),(0,1,-1),(-1,0,1),(1,1,0)}
```

has an equal-shell active triad and no plane label. Its triad vanishes by the helical Vandermonde.
Thus an empty graph does not by itself indicate a gap.

### The six-pair protector triangle is a genuine graph frontier

Let

```text
p=(0,1,-1),       q=(-1,1,2),       r=(1,-2,-1),
a=(2,-1,-1),      b=(-1,1,-2),      c=(1,2,-1).
```

All modes except `p` have squared length six, while `|p|^2=2`. The exact relations

```text
a+b=p-q,             -a+c=p-r                              (15)
```

multiply represent both generic old differences. The third difference `q-r` is a singleton but
has equal-length endpoints. The complete two-sided singleton graph has one component on
`[p],[b],[c]`, all carrying normal `(1,-1,-1)`. It has no label conflict. The old triad plane has
normal `(3,1,1)`, so none of its endpoints carries the old triad-plane label and the
non-equal-shell triad remains unresolved.

This is an exact counterexample to the stronger claim that the complete generic-singleton graph
always decides a rank-three support. It is not an outer solution. After the generic planar
restrictions, the multiply represented absent rows at `(-2,0,2)` and `(2,-2,0)` give two
independent covectors on the coefficient at `(2,-1,-1)` and force both of its transverse
coordinates to vanish. That additional tensor step is outside the plane-label theorem.

### Any universal extension must retain rank three

The sealed bandwidth-two nine-pair proof contains the exact rank-two support

```text
(0,0,1), (0,0,2), (0,1,-2), (0,1,-1), (0,1,0),
(0,1,1), (0,2,-2), (0,2,-1), (0,2,0).
```

Its documented positive-mode coefficients are

```text
(0,0, 1) -> (351,       0,       0)
(0,0, 2) -> (  0,   -702i,       0)
(0,1,-2) -> (  0,   2496i,   1248i)
(0,1,-1) -> (702,       0,       0)
(0,1, 0) -> (351,       0,    351i)
(0,1, 1) -> (  0,   -702i,    702i)
(0,2,-2) -> (  0,   2288i,   2288i)
(0,2,-1) -> (  0,   1248i,   2496i)
(0,2, 0) -> (  0,       0,    702i).
```

There are 42 signed actual-absent characters. The independent Cartesian and curl/Leray
regression in `test_bandwidth_two_nine_rank_three_obstruction.py` proves all 84 transverse rows
zero and obtains

```text
S(u)=-172,974,204.
```

Negating the field preserves the quadratic outer equations and reverses the cubic sign. Hence no
theorem of the form "finite exact support and actual-absent `DS=0` imply `S=0`" is true without an
additional hypothesis. This example is rank two and 2D3C; it does not refute a rank-three
conjecture and is not blowup evidence.

Its pair graph has six labeled antipodal vertices, all with the common support-plane normal
`(1,0,0)`, no conflict, twelve non-equal-shell active triads, and four triads left uncovered. The
new regression checks this graph boundary independently. It deliberately leaves the exact tensor
and stretching reconstruction to the already independent test named above instead of importing
its private helpers.

## Unproved residual peeling conjecture

The following is a proposed next lemma, not a result of this packet.

After imposing all directed plane labels, restrict each coefficient to its remaining transverse
space. At every absent output retain every representation term whose exact restricted tensor is
not identically zero. This gives a residual bipartite factor graph between output rows and
coefficient monomials.

**Conjecture.** For a finite exact rank-three support containing an uncovered non-equal-shell
triad, exact tensor propagation on the residual graph must do at least one of the following:

1. expose a singleton or an invertible two-row block that zeros an exact-supported coefficient;
2. produce two incompatible radial-plane constraints at one coefficient;
3. give an exact row-module identity that kills the unresolved triad's stretching contribution.

A stronger formulation worth trying is that a closed residual cycle carrying nonzero stretching
must lie in a common wave plane, while an exact off-plane supported mode creates a peelable
cross-output factor. The rank-two nine-pair field shows that residual cycles themselves need not
be inconsistent. Any proof must use rank three and the complete actual representation fibers.

No residual peeling conclusion is implemented or assumed here. A bounded search can falsify this
conjecture but cannot establish its finite-support quantifier.

## Executable regression and truth boundary

The independent test `test_support_pair_representation_graph.py` rebuilds signed supports, every
unordered pair fiber with repetition, directed labels, ordinary components, active triads, and
shielding cores. It pins all examples above and exhausts all `2^13` antipodal subsets of `B_1`.
Exactly 5,784 rank-three subsets contain a non-equal-shell active triad; every one has a directed
plane conflict. This is a bounded hostile falsifier only. The arbitrary-support quantifiers in
the directed theorem and shielding lemma come from their proofs, not that enumeration.

This packet proves neither that every finite rank-three support satisfies the graph certificate
nor the residual peeling conjecture. It does not classify occupied equations, full stationarity,
arbitrary infinite Fourier support, Navier--Stokes dynamics, regularity, or blowup.
It does not solve the Clay Millennium problem.

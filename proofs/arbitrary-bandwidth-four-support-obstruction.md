# An arbitrary-bandwidth obstruction through four representative modes

## Scope and theorem

Let `K=-K` be the exact nonzero Fourier support of a real Hermitian, mean-zero,
divergence-free trigonometric polynomial on the three-torus. Choose one mode from each antipodal
pair and call these the positive Hermitian representative modes; this choice is bookkeeping and
does not impose a coordinate sign convention. Assume that the real span of `K` has dimension
three.

Write the set of actual-absent characters as

```text
A(K) = (-(K+K)) \ (K union {0}).
```

Because `K=-K`, this is the same set as `(K+K) minus (K union {0})`; the leading minus records
the Fourier-character convention explicitly. Thus a pair `{p,-q}` contributes at character
`-(p-q)=q-p`, equivalently at the antipodal character `p-q` by Hermitian symmetry.

**Theorem.** If `K` has at most four positive Hermitian representative modes and both transverse
components of `DS(u)` vanish at every character in `A(K)`, then

```text
S(u)=0.
```

There is no bound on the wave numbers: this is an arbitrary Fourier bandwidth theorem. It is an
outer necessary-system result, not a classification of occupied equations or full stationarity.
It does not address five representative modes, infinite Fourier support, continuum extremizers,
dynamics, regularity, or blowup, and it does not solve the Clay Millennium problem.

## Three support-independent inputs

The proof uses three exact lemmas already established by the mixed-helicity triad calculation.
They are restated here to make the short support argument self-contained.

### Unique-pair planarity

Let `p,q` be noncollinear supported modes. Suppose `p+q` is absent and `{p,q}` is its unique
unordered supported representation, including repeated-input pairs in the representation count.
If

```text
|p|, |q|, |p+q| are pairwise distinct,
```

then the two actual-absent equations force

```text
u_hat(p), u_hat(q) in span_C{p,q}.                         (1)
```

This is the two-sided specialization of the one-sided theorem in
`finite-support-clean-edge-obstruction.md`. Its fixed-input determinants contain respectively

```text
(|p|^2-|q|^2)(|p|^2-|p+q|^2),
(|p|^2-|q|^2)(|p+q|^2-|q|^2),
```

and no individual helicity coordinate is divided out.

### A generic difference in every nonequal-shell triad

Let `p+q+r=0` be noncollinear and put `P=|p|`, `Q=|q|`, and `R=|r|`. If the three lengths are not
all equal, some pair, relabeled `p,q`, satisfies

```text
P, Q, |p-q| pairwise distinct.                             (2)
```

To see this, first suppose `P` is the unique largest length. The identity

```text
|p-q|^2=2(P^2+Q^2)-R^2
```

shows that `|p-q|=P` would give `R^2=P^2+2Q^2`, while `|p-q|=Q` would give
`R^2=2P^2+Q^2`; both contradict maximality of `P`. If two largest lengths tie, write
`P=Q>R` and use the pair `p,r`. Then

```text
|p-r|^2=P^2+2R^2,
```

which differs from both `P^2` and `R^2`.

If all three lengths agree, every mixed-helicity cubic monomial has three curl eigenvalues drawn
from the two values `{L,-L}`. Two eigenvalues repeat, so the exact helical Vandermonde vanishes.
Thus an equal-shell triad has zero stretching without using an outer equation.

### Two planar endpoints

If two coefficients of a noncollinear triad lie in its complex wave plane, the complete
symmetrized stretching contribution of that triad is zero for every value of the third
coefficient. Decompose the third coefficient into its wave-plane and normal components. The
all-planar part is the two-dimensional enstrophy cancellation; every contraction with the normal
part vanishes by planar parity. This is a complex-linear statement, so it includes every real
Hermitian quadrature.

## The four-pair support lemma

Fix a noncollinear supported triad

```text
p+q+r=0,                 L=span_R{p,q}.
```

The three antipodal pairs of this triad are distinct. If there is a fourth representative `s`,
rank three says exactly that the fourth representative lies outside the triad plane:

```text
s not in L.                                                   (3)
```

The following two conclusions include all signs and all possible uses of that fourth pair.

**Lemma.** In the signed support

```text
K=+-{p,q,r,s},           s not in L,
```

the only noncollinear wave triads are `{p,q,r}` and its negative. Moreover, each of

```text
p-q, q-r, r-p                                               (4)
```

is absent and has exactly its single-triad unordered representation

```text
{p,-q}, {q,-r}, {r,-p},                                    (5)
```

respectively.

**Proof.** A wave triad using one of `+-s` and two old signed modes would write `s` as a linear
combination of `p,q`, contrary to (3). A triad using both `s` and `-s` would require zero as its
third mode. A repeated use of one sign would have the form `+-2s+x=0` with `x in L`, again
contradicting (3). Three occurrences from the fourth pair cannot sum to zero. Direct coordinates
in the basis `p,q` show that the old signed support

```text
+-{(1,0),(0,1),(-1,-1)}
```

has only the displayed triad and its negative.

The same coordinates prove (4)--(5) before `s` is added, and show that no difference in (4) is an
old supported mode. An occupied difference supplied by `+-s` would put `s` in `L`. For a second
pair representation, a pair containing one old mode and one of `+-s` again solves for `s in L`.
A pair containing only the fourth antipodal pair is one of

```text
{s,-s}, {s,s}, {-s,-s},
```

with sums `0,2s,-2s`. The first cannot equal a nonzero difference; either other equality would put
`s` in `L`. This also covers every repeated-input pair and every multiply represented branch.
`QED`

An equivalent useful contrapositive is that every way a lone fourth pair can occupy or protect a
triad difference keeps that fourth mode in the triad plane. Rank-three additive protection needs
at least two modes beyond the triad, hence at least five representative pairs.

## Proof of the theorem

If `K` contains no noncollinear triad, every closing wave triple is collinear. Its velocity and
curl coefficients lie in the common wave-normal plane, so their cross product is radial and the
Leray projection kills it. Hence `S=0`. This covers every no-triad support, including rank-three
supports whose representatives are linearly independent but additively unconnected.

Otherwise fix a noncollinear triad. With at most four representative pairs and rank three, the
four-pair support lemma shows that it is the only active triad up to sign. If it is equal-shell,
its helical Vandermonde vanishes. If it is not equal-shell, choose the pair `p,q` supplied by (2).
The actual output `p-q` is absent and uniquely represented by `{p,-q}`. Applying (1) to that pair
puts both coefficients in the triad plane. The two planar endpoints lemma then makes the complete
triad contribution zero. Since there is no other active triad, `S=0`.

The conclusion is unconditional in the sign of `S`. For the fixed-ray saturation functional it
obstructs a stationary point only on `S!=0`, because at `S=0` the first derivative of the `S^4`
numerator vanishes without requiring the actual-absent `DS` system.

## Exact hostile checks

The regression does not use the theorem as an enumeration oracle. It independently builds all
534 noncollinear signed triad supports in `B_2`, adjoins every rank-raising representative in
`B_3`, and checks 83,130 distinct four-pair supports. Of these, 54,402 use a fourth mode outside
`B_2`. For every support it reconstructs all signed and repeated-input pair sums, verifies that
the three differences are absent and uniquely represented, and verifies that no new
noncollinear triad appears.

A second exact pass builds an algebraic superset of signed protection candidates for every
oriented triad difference. Its occurrence counts are:

| candidate category | signed occurrences | antipodal-pair occurrences |
| --- | ---: | ---: |
| all candidates | 22,992 | not used |
| already-supported old modes | 6,408 | not used |
| new modes | 16,584 | 8,292 |
| new modes inside `B_3` | 5,940 | 2,970 |

The 6,408 old-mode occurrences are deliberately retained in the algebraic superset but are not
literal choices of a fourth antipodal pair. Candidate coordinates reach `B_6`, even though the
original triads lie in `B_2`; the `B_3` row records the portion directly comparable to the first
pass. Every candidate has zero determinant with the original triad plane. Independent integer
contraction checks verify the two-planar-endpoint cancellation, while all helicity signs are
checked on every equal-shell triad.

These finite checks are hostile falsifiers for sign, representation, and tensor mistakes. The
arbitrary-bandwidth conclusion comes from the human linear-span proof, not from the finite boxes.

## Why exposed edges alone do not prove a spherical hull

The nearest-edge obstruction cannot by itself replace the additive argument. For example, let
the cyclic planar polygon have vertices

```text
x_1=(-2,3), x_2=(-3,2), x_3=(0,-4), -x_1, -x_2, -x_3
```

and take the signed Fourier support given by the vertices of its prism at heights `+-1`. The six
successive planar cross products are `9,15,1,9,15,1`, so the polygon and prism are strictly
convex. Their hull vertices lie on the two squared shells 14 and 17. Vertical edges and two
horizontal edges are equal-shell, and at a shell-17 vertex

```text
c=(0,-4,1), b=(-3,2,1),       |c+b|^2=17=|c|^2.
```

Thus the local incident-edge test has no conflicting pair of generic radial planes. Nevertheless,
actual nonedge sums attach the independent normals `(2,-3,12)` and `(7,2,-8)` to one supported
mode, contradicting exact support. The example is not an outer solution; it shows why complete
actual pair representations, rather than hull-edge propagation, are essential. Nothing here
asserts that arbitrary larger supports have spherical hulls.

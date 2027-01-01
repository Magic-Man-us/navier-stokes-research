# A rank-three bandwidth-two obstruction through nine representative modes

## Result and exact scope

Let

```text
B2={k in Z^3: max_i |k_i|<=2} \ {0}.
```

Let `u` be a real Hermitian divergence-free finite Fourier field with exact signed support
`K=-K` contained in `B2`. Write

```text
A(K)=(-(K+K)) \ (K union {0})
```

for the complete actual absent set. The outer equations mean that both transverse components of
`DS(u)` vanish at every character in `A(K)`.

**Theorem.** If `K` has at most nine positive Hermitian representatives,
`span_R(K)` has rank three, and the outer equations hold on the complete actual absent set, then

```text
S(u)=0.
```

The rank hypothesis is necessary for this statement at nine representatives: the explicit
rank-two field below has all outer equations zero and `S(u)=-172,974,204`.

This is an exact finite-dimensional `B2` result. It does not classify ten-representative support,
dense `B2` support, arbitrary Fourier bandwidth, occupied-mode equations, full fixed-ray
stationarity, continuum extremizers, dynamics, regularity, or blowup. It is not a proof of global
regularity, blowup, or the Clay Millennium problem.

## Inputs already sealed at smaller support

The proof uses three earlier repository theorems.

1. The bandwidth-one outer system has zero stretching for arbitrary exact support.
2. A unique absent noncollinear pair whose two endpoint shells and output shell are pairwise
   distinct forces both coefficients into the pair's complex radial plane.
3. The complete bandwidth-two outer system has zero stretching through eight positive Hermitian
   representatives.

If a coefficient in a nominal nine-mode support is zero, its exact support has at most eight
representatives and item 3 applies. Thus every propagation argument may use nonvanishing exactly
where exact support says it may, without dividing by an unproved nonzero coordinate.

An active signed triad cannot lie in one nonzero parity class: reducing
`p+q+r=0` modulo two would give `3c=c=0`. A one-parity active support is therefore all even and,
after division by two, is covered by item 1. No-triad supports and equal-shell triads have zero
stretching. The exhaustive work below is needed only for mixed-parity supports containing a
non-equal-shell active triad.

## The exact raw filter

For an active non-equal-shell signed triad, inspect its three signed differences. The triad is
killed by the generic-pair theorem if one difference

- is absent from the actual support;
- has exactly one unordered signed-pair representation in that support; and
- has squared length distinct from both endpoint squared lengths, which are also distinct.

A support is a raw survivor when at least one active triad is not killed this way. Adding
representatives cannot destroy a witness if the parity bookkeeping gate is omitted: an absent
difference can become occupied and a unique pair can acquire more representations, but neither
change creates a new killing block.

## Complete no-parent generator

The canonical augmentation starts from every raw size-eight support. It remains to generate every
raw size-nine support with no raw size-eight parent. The following bounded-witness lemma supplies
that missing class.

Fix a witnessing triad `T` in a nine-representative support `K`, and suppose deleting any
representative destroys the gated raw-survivor property. There are six representatives in
`K\T`. For each such representative `x`, the triad remains active after deleting `x`. Consequently
either the parity gate fails, or at least one of the three difference blocks becomes absent,
generic, and uniquely represented.

At most one of the six representatives can be parity-critical. If deleting two distinct
representatives left a single parity class, the seven common representatives would force those
classes to agree, and `K` would itself have only that parity class.

For a fixed dangerous difference `d=p-q`, the base representation `{p,-q}` lies in `T` and
survives every deletion under discussion.

- If `d` is supported, only deletion of its one canonical representative can make it absent.
- If `d` is absent, let the non-base supported pair representations of `d` have representative
  masks `M_1,...,M_j`. Deleting `x` leaves only the base representation precisely when every
  `M_i` contains `x`. The critical set is therefore contained in `intersection_i M_i`, whose size
  is at most two. This includes repeated signed representations and equal-input singleton masks.

Choose the supported-difference singleton or one present alternate-pair mask for each nonempty
critical set. The three chosen masks cover every non-parity-critical representative outside `T`.
The union is therefore either all nine representatives or eight representatives plus the single
parity-critical representative. Enumerating all ambient triads, all three shield choices, and all
possible final singletons is complete.

The exact bounded generator checks every generated candidate against the full raw filter and all
nine deletions. It gives

```text
   818,082  shield-option products
11,831,958  distinct generated nine-support candidates
   235,416  labeled raw survivors with no raw parent
     9,820  proper-cube no-parent orbits
```

The parity scope matters. Without the parity gate, the witness argument bounds a deletion-minimal
seed by `3+2+2+2=9` representatives. With the parity gate, the structural bound is only ten. Its
only extra pattern is nine even plus one odd representative. An independent temporary check of
the 35,035 possible supports found no deletion-minimal survivor, but that check is not part of the
committed certificate and is not used here. This proof does not claim a global parity-gated
minimal-seed bound of nine.

## Canonical augmentation and exhaustive census

The committed verifier freshly enumerates the complete `C(62,8)` size-eight universe and rebuilds

```text
45,800,223  labeled raw size-eight survivors
 1,923,744  proper-cube parent orbits.
```

For each canonical parent and each of its 54 missing representatives, it emits and canonicalizes
the child. This produces 103,882,176 extension occurrences and 25,573,784 distinct child orbits.
Adjoining the 9,820 no-parent orbits gives the complete size-nine raw set:

```text
C(62,9) = 20,286,591,270  total supports
             612,142,827  raw supports with a raw parent
                 235,416  raw supports without a raw parent
             612,378,243  raw labeled supports
              25,583,604  proper-cube raw orbits.
```

Completeness of the parent augmentation is immediate: rotate any raw parent to its canonical
representative; the same rotation sends its child to one of the 54 emitted extensions, and final
canonicalization recovers the child's orbit. The bounded-witness lemma covers exactly the case in
which no raw parent exists.

The proper-cube orbit distribution is

```text
orbit size  3:         23
orbit size  4:         22
orbit size  6:      2,183
orbit size  8:          1
orbit size 12:    132,335
orbit size 24: 25,449,040.
```

Expanding every canonical orbit through all 24 proper rotations gives weighted count
`612,378,243` and the four-component commutative fingerprint

```text
44db6883919d79979d850a781d65dfd15f249d4f9a30c31695cadf376c051d59.
```

An independent direct nine-nested-loop census, used as hostile cross-check rather than as a
runtime dependency, gave

```text
20,286,591,270  total
14,431,987,643  containing a noncollinear signed triad
 5,854,603,627  containing no such triad
           712  all-even triad-containing supports
13,819,608,688  killed by the first exact triad filter
   612,378,243  raw survivors.
```

Its discovery source SHA-256 was
`f05a5cccff7467d85e0124d9bfc33f47372e96cdb0e62760020c67b3dcd301ae`, and its deterministic
output SHA-256 was
`cd3c048591d0fcf649b6e371c40ad5fab03c86d07995fc6852a4f8ad63b77f46`.
The committed augmentation verifier reproduces the decisive raw count and fingerprint without
reading that source or output.

## Proper-cube classification

For every raw orbit, the verifier reconstructs all unordered signed-pair representations of every
actual quadratic output. Each generic unique absent pair attaches its primitive pair-plane normal
to both endpoints. Two different attached normals at one supported representative make its
coefficient radial; divergence freedom then makes it zero, contradicting exact support. If no
such conflict occurs, every active triad with two endpoints carrying its wave-plane normal has
zero stretching contribution.

The complete cross-tab is

```text
rank two:             0 conflict, 61 all active triads zero, 125 frontier
rank three: 25,583,415 conflict,  0 all active triads zero,   3 frontier
overall:    25,583,415 conflict, 61 all active triads zero, 128 frontier.
```

The populated exposed-edge theorem independently applies to 25,543,624 of the conflict orbits.
The 128 frontier masks have orbit sizes

```text
orbit size 4:   3
orbit size 6:  20
orbit size 12: 105
```

and their sorted decimal file has SHA-256
`46de80f90792676ecf30ea30d8b1639df515b2d3101ac349af5c27f81ec6bbdb`.

## Exact tensor closure of the rank-three frontier

An independent Python engine reconstructs the complete actual absent set for each frontier orbit,
both transverse rows at every absent character, all six placements of the variation in the cubic
form, the forced radial-plane bases, Hermitian conjugate signs, and the restricted stretching
polynomial. Across all 128 orbits it finds

```text
4,412  nonzero restricted outer rows
1,260  nonzero restricted stretching monomials
```

with taxonomy

```text
13  restricted stretching identically zero
65  singleton propagation kills every stretching monomial
 3  exact-support contradictions
47  residual rank-two systems
```

The three rank-three frontier records are sorted indices 124, 126, and 127. In records 124 and
127, Hermitian singleton propagation zeros both transverse coordinates of a supported mode. In
record 126, exact support makes both factors in a remaining singleton outer row nonzero, so that
row cannot vanish. Each alternative contradicts the hypotheses. All 47 residual records are rank
two and are irrelevant to the stated rank-three theorem. The complete deterministic tensor
serialization has SHA-256
`9c4fd6240ab1d3f504fd2401ec68c83520615b9da0cd4d8b8409f12edcc367ed`.

This closes every possible rank-three case: smaller exact support is covered through eight;
one-parity support reduces to bandwidth one; first-filter failure kills every active stretching
triad; 25,583,415 raw rank-three orbits contradict exact support by two plane labels; and the last
three contradict exact support in the full restricted tensor.

## Sharp rank-two outer counterexample

Let `i^2=-1`. On the following nine positive representatives set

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

Set `u_-k=conjugate(u_k)`. Every listed coefficient is nonzero, every coefficient is transverse,
and all wavevectors lie in the plane `x=0`; the field is an exact rank-two 2D3C datum.

The complete actual absent set has 42 signed characters. A direct Cartesian trilinear expansion
checks both complex transverse rows at all 42 characters: all 84 rows are exactly zero. A separate
curl, convolution, and Leray-projection calculation checks all 84 corresponding real Hermitian
directions and obtains the same zero result. Nevertheless, in the repository's physical Fourier
convention,

```text
S(u) = -172,974,204.
```

The stripped cubic sum is `172,974,204 i`; restoring the Fourier curl factor multiplies it by `i`.
Negating every coefficient preserves the quadratic outer equations and gives the positive branch
`S(-u)=172,974,204`.

This is not a full stationary point. For the occupied Hermitian sine direction supported at
`(0,0,1)` with positive coefficient `(0,-i,0)`, exact differentiation gives

```text
DE(u)[h] = 0,
DD(u)[h] = 0,
DS(u)[h] = 492,804.
```

No two-multiplier relation `DS=lambda DE+mu DD` can hold. Because the datum is 2D3C, it belongs to
a globally regular invariant class; it is not blowup evidence. Its role is precise: the
unrestricted bandwidth-two theorem through eight representatives is sharp at nine, while the
rank-three nine-representative theorem remains valid.

The discovery counterexample serialization had SHA-256
`c2566771fccf06485bc812c01b82d70154f83d67fd874ee9d280a5f9cdcd1908`; an independently written
hostile engine had source SHA-256
`a9683e1f92cc43425ea7b6feb94e585f8975d42ed9c623cb821ffcf43a235db3`. The committed test contains
its own exact Cartesian and curl/Leray reconstruction and depends on neither temporary artifact.

## Reproduction

From the repository root:

```bash
g++ -std=c++20 -O3 -fopenmp -Wall -Wextra -Wpedantic \
  proofs/bandwidth-two-nine-rank-three-verify.cpp -o /tmp/verify-nine
/tmp/verify-nine verify 28 /tmp/frontier-nine.txt
pytest -q tests/test_bandwidth_two_nine_rank_three_obstruction.py
```

The C++ invocation consumes no precomputed ledger, mask list, or `/tmp` discovery artifact. It
freshly enumerates the size-eight parent set, regenerates every bounded-witness no-parent seed,
performs the complete canonical augmentation and classification, and writes only the 128-mask
frontier needed by the independent tensor test.

# A bandwidth-two obstruction through seven representative modes

## Exact scope and theorem

Let

```text
B_2={k in Z^3: max_j |k_j|<=2} minus {0}.
```

Let `u` be a real Hermitian divergence-free trigonometric polynomial with exact signed Fourier
support `K=-K` contained in `B_2`. The complete potentially nonzero absent set for the first
variation of cubic stretching is the actual absent set

```text
A(K)=(-(K+K)) minus (K union {0}).                         (1)
```

It includes holes inside `B_2`; it is not merely the exterior of the bounding cube.

**Theorem.** If `K` has at most seven positive Hermitian representative modes and both transverse
components of `DS(u)` vanish at every character in `A(K)`, then

```text
S(u)=0.                                                    (2)
```

This is a finite-dimensional theorem about a necessary absent-mode derivative system. It does
not classify eight-representative support, dense bandwidth-two support, arbitrary finite Fourier
support, occupied-mode equations, full stationarity, or continuum extremizers. It is not a proof
of regularity or blowup and is not a proof of the Clay Millennium problem.

## The exact generic-pair lemma

Call an unordered supported pair `{p,q}` generic unique when its sum has exactly one unordered
representation in `K+K`, the corresponding derivative character is absent, `p,q` are
noncollinear, and

```text
|p|, |q|, |p+q|
```

are pairwise distinct. Direct expansion of its two transverse outer covectors has fixed-input
determinants

```text
4 P^2 Q d (P^2-Q^2)(P^2-d^2)(a_+-a_-)^2,
4 P Q^2 d (P^2-Q^2)(d^2-Q^2)(b_+-b_-)^2,                 (3)
```

where `P=|p|`, `Q=|q|`, and `d=|p+q|`. The only branches are a zero coefficient or the common
radial-plane branch. Exact support excludes the zero branch, so

```text
u_p,u_q belong to span_C{p,q}.                             (4)
```

Attach the primitive normal of `span{p,q}` to both endpoints. Three exact consequences are used:

1. Two distinct attached normals at one supported mode force its coefficient into two radial
   planes. Their intersection is radial, and divergence freedom then forces that coefficient to
   be zero.
2. An equal-shell active triad has zero helical Vandermonde and hence zero stretching.
3. A non-equal-shell active triad has zero stretching if two endpoints carry the triad-plane
   normal.

The first enumeration filter is the same lemma in a cheaper local form. For an active triad
`a+b+c=0`, the pair `{a,-b}` produces the absent difference `a-b`. If that difference is generic
unique, (4) puts two triad coefficients in the wave plane and kills that triad. A support survives
only when at least one non-equal-shell active triad escapes this local certificate.

This lemma is support-independent. The exhaustive computation supplies its incidence hypotheses
using the actual support and complete actual sumset.

## Complete seven-support census

There are 62 positive representatives in `B_2`, 534 unoriented noncollinear signed triads, and

```text
C(62,7)=491,796,152.                                      (5)
```

The committed C++20 verifier directly visits all 491,796,152 seven-subsets. It obtains

```text
292,938,609  supports containing no noncollinear triad,
198,857,543  supports containing a noncollinear triad,
      1,603  all-even triad-containing supports,
196,201,108  supports whose active triads all close locally,
  2,654,832  raw survivors,
    113,595  proper-cube survivor orbits.                  (6)
```

A no-triad support has no nonzero incompressible stretching monomial. If all seven
representatives of a triad-containing support lie in one parity class, reducing an active
relation modulo two shows that the class must be zero. Thus the 1,603 recorded same-parity cases
are all even. There are 113 further all-even seven-subsets already in the no-triad branch, for
`C(13,7)=1,716` total. Dividing the support by two reduces the triad-containing cases to the
sealed bandwidth-one theorem.

The 24 proper signed-coordinate rotations give

```text
orbit size  3, stabilizer 8:       8 orbits,
orbit size  6, stabilizer 4:     270 orbits,
orbit size 12, stabilizer 2:   5,535 orbits,
orbit size 24, stabilizer 1: 107,782 orbits.               (7)
```

The verifier applies every rotation to every canonical survivor and checks that the actual orbit
size equals the number of raw members. In particular,

```text
8*3 + 270*6 + 5,535*12 + 107,782*24 = 2,654,832.
```

Its complete generic-pair graph pass over all 113,595 orbits gives

```text
distinct pair planes force a zero supported mode: 113,156,
all active triads have zero stretching:                407,
provisional exceptions:                                 32. (8)
```

The support-rank distribution is zero rank-one, 436 rank-two, and 113,159 rank-three. A convex
hull check supplies the populated-exposed-edge version of the conflict certificate for 112,803
of the 113,156 conflicts; the remaining 353 use the general incidence graph.

The verifier writes only the 32-record frontier, not the 1.9 GB discovery shards or the 34 MB full
orbit ledger. Its deterministic frontier contains the support, orbit and stabilizer sizes, rank,
active-triad count, positive half of (1), and every generic unique signed block. Its SHA-256 is

```text
65987e96cc350431355845405301c68b0a3f1174dd5c9605dd24cb378dadaafe. (9)
```

## Exact raw-tensor closure of the 32 exceptions

The frontier has 29 rank-two and three rank-three orbits. Their orbit sizes are ten of size six,
21 of size twelve, and one of size twenty-four.

For a rank-two support, let `n` be its primitive support-plane normal. A generic-constrained mode
keeps the coordinate multiplying `n cross k`; an unconstrained mode keeps that planar coordinate
and a normal coordinate multiplying `n`. Negative-mode coordinates are Hermitian conjugates in
the same canonical basis. The exact closures are

```text
 5  restricted stretching polynomials identically zero,
24  singleton absent rows kill every stretching monomial. (10)
```

Every selected singleton row is a nonzero forced-planar exact-support amplitude times one normal
coordinate. Its Hermitian-paired row kills the conjugate coordinate. Every remaining stretching
monomial contains a killed coordinate, which proves `S=0` in all 29 cases.

For rank three, all generic blocks on each support share one primitive normal. Forced modes have
the one nonzero coordinate multiplying `n cross k`; unforced modes use the deterministic integer
transverse basis

```text
e0=reference cross k,  e1=k cross e0,
```

with `reference=(0,1,0)` on the x-axis and `(1,0,0)` otherwise. The three supports are

```text
29 {(0,0,2),(1,-2,-1),(1,-2,1),(1,1,-2),(1,1,2),(2,-1,-1),(2,-1,1)}
30 {(1,-2,-1),(1,-2,1),(1,1,-2),(1,1,0),(1,1,2),(2,-1,-1),(2,-1,1)}
31 {(0,1,1),(1,-2,-1),(1,1,-2),(1,1,2),(1,2,-1),(2,-1,1),(2,1,-1)}. (11)
```

For support 29, four singleton restrictions have surviving terms

```text
216*x17*x20, -96*x16*x21, -216*x16*x18, -144*x10*x19.
```

The first factors are forced nonzero; Hermitian propagation gives `x18=x19=0`, both coordinates
of `(2,-1,-1)`. Support 30 similarly uses

```text
216*x17*x20, -216*x15*x18, -576*x6*x21, -576*x4*x19
```

and again forces both coordinates of `(2,-1,-1)` to vanish. Support 31 uses

```text
-960*x17*x19, -96*x14*x18
```

to force both coordinates of `(2,1,-1)` to vanish. Each conclusion contradicts exact support.

The Python regression independently reconstructs the complete raw tensor, not just these selected
rows. In the convention used by the committed six-support tensor helpers, its integer contraction
is

```text
T((k,a),(p,b),(q,c))
  = 1_{k+p+q=0} |k|^2 a dot (b cross (q cross c)).          (12)
```

It symmetrizes the three derivative slots and both input orders, builds both transverse
components at every character of (1), and reconstructs `S` by one-third of the contracted first
variation. Across all 32 supports it checks 626 nonzero restricted outer rows and 138 nonzero
restricted stretching terms, including the Hermitian conjugate signs. The deterministic complete
certificate serialization has SHA-256

```text
2813e5c16a15cc0e80e6b772181dd276cda31521bb596e3192f789d85bd1cf18. (13)
```

## Exact-support branches and sealed dependencies

If a nominal seven-representative coefficient vanishes, the actual support has at most six
positive representatives. That zero branch is covered by
`bandwidth-two-six-support-obstruction.md`, commit
`cf51bf2`, SHA-256
`393d3bfa268cf90bf670aa87d9e3c325fba77e5963e9292ea377cd850631ead4`.

The all-even branch uses `bandwidth-one-outer-system-reduction.md`, tag
`breakthrough-8-bandwidth-one-no-go`, commit
`58777862b1ef97e1ee468b338111e9ce59530bd6`, SHA-256
`4d7d9fc734ff30ef42dd12da12bc61d728b9d6a577a958fd3de19f05b071a030`.
On contributing even characters, `A(2K')=2A(K')`, and each exact tensor row gains only a nonzero
common dilation factor. These two dependencies, the no-triad branch, and the exact size-seven
enumeration prove (2) for every support size from zero through seven.

## Reproduction and audits

The repository gate requires GCC with C++20 and OpenMP. It uses portable optimization flags, caps
OpenMP at 28 threads, and writes its executable and frontier only to pytest temporary storage.
The committed source uses a 64-bit unsigned support mask with only 62 bits occupied; global counts
are `uint64_t`; an orbit count is at most 24. Compile-time assertions require eight-bit bytes and a
64-bit mask. The verifier also checks every weighted orbit identity and all expected census and
classification counts before emitting its deterministic JSON result. Parallel classification
uses byte vectors, not packed `vector<bool>` storage.

```text
uv run pytest -q tests/test_bandwidth_two_seven_support_obstruction.py
uv run ruff check tests/test_bandwidth_two_seven_support_obstruction.py
uv run mypy tests/test_bandwidth_two_seven_support_obstruction.py
```

The runtime imports no `/tmp` artifact, uses no NumPy or SciPy for exact conclusions, commits no
binary or giant ledger, and produces no nondeterministic timing field. On the integration host,
the full 28-thread compact gate took about 2.3 seconds and about 51 MB maximum RSS.

A hostile independent C++ census has SHA-256
`991d2bd60e01508254a3154ea51b8364c03b8edb13c458f0e998f8b2e435bb09`.
A separate hostile geometry audit reconstructed all 113,595 orbits, stabilizers, actual absent
sets, planarity reasons, and 112,803 populated-edge flags; its SHA-256 is
`97bdedd29af11ca640e82aa64ac7805302778468973a13a6e6deb2765fb4e860`.
A third hostile tensor implementation reconstructed all 626 rows and 138 cubic terms and found no
hidden division or Hermitian sign discrepancy; its SHA-256 is
`a0495b3f484a34bfed053c9d687cba5bf31c4ca1bb34e1924758e8ed54a42aa7`.

## First unresolved support size

No `S!=0` exact-support solution of this absent-mode system exists in `B_2` with seven or fewer
positive representatives. A bandwidth-two counterexample to (2), if one exists, requires at least
eight positive representatives, sixteen signed modes, mixed parity, a non-equal-shell active
triad, and enough multiply represented absent sums to escape these incidence and raw-tensor
certificates. This lower bound is still strictly finite-dimensional and makes no continuum or
Clay claim.

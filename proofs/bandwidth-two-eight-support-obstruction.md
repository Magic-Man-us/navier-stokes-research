# A bandwidth-two obstruction through eight representative modes

## Result and exact scope

Let

```text
B2={k in Z^3: max_i |k_i|<=2} \ {0}.
```

Let `u` be a real Hermitian divergence-free finite Fourier field with exact signed support
`K=-K` contained in `B2`. Define the complete actual absent set, equivalently the quadratic
sumset

```text
A(K)=(-(K+K)) \ (K union {0}).
```

**Theorem.** If `K` has at most eight positive Hermitian representatives and both
transverse components of `DS(u)` vanish at every mode in `A(K)`, then

```text
S(u)=0.
```

The size-eight proof is complete at the finite-dimensional outer-system level. It does not classify
nine-representative support, arbitrary bandwidth-two support, arbitrary finite Fourier support,
occupied-mode equations, full fixed-ray stationarity, continuum extremizers, regularity, blowup,
or the Clay Millennium problem. It is not a proof of global regularity, blowup, or the Clay
Millennium problem.

## Exhaustive census

The 62 positive representatives in `B2` give

```text
C(62,8) = 3,381,098,545
```

supports. A direct eight-nested-loop pass, not a triad-owned shard union, gives

```text
1,907,446,919  supports containing a noncollinear signed triad
1,473,651,626  supports containing no noncollinear signed triad
3,381,098,545  total
```

There are 534 ambient unoriented noncollinear signed triads. The first exact filter splits the
triad-containing supports as

```text
        1,260  one-parity supports, all in the all-even class
1,861,645,436  every active triad killed locally or equal-shell
   45,800,223  raw first-filter survivors
1,907,446,919  total triad-containing
```

No active-triad support occupies a single nonzero parity class. The all-even supports reduce by
division by two to the sealed global bandwidth-one theorem. No-triad supports and supports for
which every active triad is killed have `S=0`.

## Exact proper-cube orbit split

Canonicalization under the 24 proper signed-coordinate rotations gives

```text
1,923,744  survivor orbits
```

with orbit sizes

```text
orbit size  3, stabilizer 8:         13
orbit size  6, stabilizer 4:        846
orbit size 12, stabilizer 2:     29,511
orbit size 24, stabilizer 1:  1,893,374
```

The independently checked weighted identity is

```text
13*3 + 846*6 + 29,511*12 + 1,893,374*24 = 45,800,223.
```

The complete generic-pair planarity classification is

```text
1,923,347  distinct pair planes force a supported coefficient to vanish
      305  every active non-equal-shell triad has two planar endpoints
       92  survive the planarity classifier
1,923,744  total
```

The support ranks across all survivor orbits are

```text
rank 2:       395
rank 3: 1,923,349
```

The populated exposed-edge diagnostic applies to 1,919,312 of the old pairwise-distinct conflict
orbits.

## Exact generic-pair input

The sealed mixed-helicity determinants are

```text
4 P^2 Q d (P^2-Q^2)(P^2-d^2)(a_+-a_-)^2,
4 P Q^2 d (P^2-Q^2)(d^2-Q^2)(b_+-b_-)^2.
```

For a unique unordered supported pair `{p,q}` producing an absent derivative
character, assume `p,q` are noncollinear and `P,Q,d` are pairwise distinct.
The two transverse outer equations and exact support then force both coefficients into
`span_C{p,q}`. Attach the primitive pair-plane normal to both endpoints.

Two distinct attached normals at one supported mode force its coefficient into two radial
planes. Their intersection is radial, and divergence freedom then forces that coefficient to
vanish. An equal-shell active triad has zero helical Vandermonde. A non-equal-shell active triad
also has zero stretching when two endpoints carry its wave-plane normal. These facts are
support-independent; the exhaustive computation supplies their incidence hypotheses using the
complete actual sumset.

## Complete closure of the 92-orbit frontier

An independent raw tensor engine rebuilt all actual absent modes, both transverse rows, all six
trilinear permutations, the restricted coordinate bases, Hermitian conjugate signs, and the
restricted stretching polynomial for every frontier orbit. It checked

```text
1,746  nonzero restricted outer rows
  354  nonzero restricted stretching monomials
```

The frontier has 90 rank-two and two rank-three orbits. Its exact closure taxonomy is

```text
17  rank-two: restricted S identically zero
70  rank-two: Hermitian singleton propagation kills every S monomial
 2  rank-three: propagation zeros both coordinates of an exact-support mode
 3  rank-two: residual four-term systems closed by the identities below
92  total, all closed
```

The frontier orbit sizes are

```text
orbit size 3:   3
orbit size 6:  19
orbit size 12: 70
```

Propagation seeds every forced-planar signed scalar as nonzero. The zero set is closed under
Hermitian conjugation. If one coordinate of an unforced exact-support representative is zero, its
only remaining coordinate and its conjugate are nonzero. A singleton restricted outer row then
zeros its other factor. The process stops only when every stretching monomial meets the zero set
or exact support is contradicted.

### Residual orbit 30, mask 2797

The support is

```text
((0,0,1),(0,1,-2),(0,1,-1),(0,1,1),
 (0,1,2),(0,2,-2),(0,2,0),(0,2,2)).
```

Put `e=x12`, `f=x17`, `g=x15`, and let forced exact-support amplitudes include
`u=x13`, `v=x18`, `w=x19`, and `t=x21`. The hostile raw rows are

```text
11 f v = 24 e t,
32 conjugate(g) t = -9 e v,
conjugate(e) f = e g,
24 conjugate(e) w = 11 u g.
```

If `e=0`, the first and fourth rows force `f=g=0`. If `e!=0`, use the central row and
the conjugate of the first row in the second row. Since `v,t` are nonzero, this gives

```text
768 |t|^2 = -99 |v|^2,
```

which is impossible. Thus `e=f=g=0`; every one of the four restricted stretching monomials
vanishes.

### Residual orbit 81, mask 2886221561857

The support is

```text
((0,0,1),(1,-1,-2),(1,-1,-1),(1,-1,1),
 (1,-1,2),(2,-2,-2),(2,-2,0),(2,-2,2)).
```

With the same coordinate roles, the corresponding raw rows are

```text
7 f v = 16 e t,
16 conjugate(g) t = -5 e v,
conjugate(e) f = e g,
16 conjugate(e) w = 7 u g.
```

The zero branch again gives `e=f=g=0`. The nonzero branch gives

```text
256 |t|^2 = -35 |v|^2,
```

which is impossible. Hence all four stretching monomials vanish.

### Residual orbit 85, mask 3710853578754

The support is

```text
((0,0,2),(1,-1,-1),(1,-1,0),(1,-1,1),
 (2,-2,-2),(2,-2,-1),(2,-2,1),(2,-2,2)).
```

Put `e=x13`, `f=x15`, `g=x17` and forced nonzero amplitudes `W=x20`, `T=x21`. The raw rows are

```text
conjugate(f) g = conjugate(e) f,
19 g W = 40 f T,
64 e T = -17 f W.
```

If `f=0`, the far rows force `g=e=0`. Otherwise set `alpha=e/f`. The central row gives
`g/f=conjugate(alpha)`, and substitution of the first far row into the second gives

```text
(1216/40) |alpha|^2 = -17,
```

which is impossible. Thus `e=f=g=0`, again killing all four stretching monomials.

## Explicit analytic supports

The rank-three union support

```text
((0,0,2),(1,-2,-1),(1,-2,1),(1,1,-2),
 (1,1,0),(1,1,2),(2,-1,-1),(2,-1,1))
```

is frontier orbit 88, canonical mask 43983283724290. The independent raw tensor has 64 nonzero
restricted outer rows and 24 stretching terms. Singleton propagation zeros both coordinates of
the supported mode `(2,-1,-1)`, contradicting exact support. A separate hostile three-row
reconstruction gives, among other rows,

```text
216*x19*x22,
192*x12*x22 + 144*x12*x23,
```

so forced nonzero `x19,x12` imply `x22=x23=0`.

The no-hard-seven-parent analytic support is canonical frontier orbit 53, mask 1236953595907. Its
independent restricted tensor has 18 nonzero rows and four stretching terms; two singleton rows
and exact-support propagation kill all four stretching terms.

## Seven-parent diagnostic

Across the eight deletions of each of the 92 frontier representatives, the number of parents in
the 2,654,832 raw seven-survivor set has distribution

```text
2:3, 3:4, 4:4, 5:4, 6:18, 7:32, 8:27.
```

Every size-eight frontier orbit therefore has at least two raw seven-survivor parents. The number
of parents among the 32 hard seven-orbit frontier has distribution

```text
0:41, 1:26, 2:9, 3:16.
```

Thus induction through only the 32 hard seven-orbit parents is false. Totals over all 736
deletions are

```text
508  all-active-triads-zero parents
  2  planarity-conflict parents
134  parents failing the seven first filter
 92  seven-frontier parents
```

## Independent enumeration and determinism

The compact gate stores each survivor in a thread-local ordinary vector, transforms disjoint mask
elements to canonical proper-rotation images, and sorts those images before orbit reduction.
Every counter written in parallel is thread-local. No packed-bit container is shared. Orbit
member mismatches are accumulated per thread and checked only after leaving the OpenMP region.
The mask has 64 bits with only 62 occupied; global counts use `uint64_t`, and an orbit
multiplicity is checked to be at most 24 before conversion to `int`.

A separately written hostile C++ census constructs signed triads by sign enumeration, uses a
different representation table and filter loop, and accumulates canonical orbit membership
directly in per-thread hash maps. It reproduces every count and emits the same 1,923,744 sorted
`(canonical mask, member count)` records. The matched files have SHA-256
`10cacf4faec34535d99bc4fe6420ebce7c8320014047fbe9ee4780f514b7be0a`.

The sealed direct-discovery and independently re-sorted raw survivor streams both have SHA-256
`8645bc1d3a5fb0fdba30ea98baacfae42f3f512bba2a4194f0bfc19ff4e57a0a`.

## Repository reproduction and sealed hashes

```text
uv run pytest -q tests/test_bandwidth_two_eight_support_obstruction.py
uv run ruff check tests/test_bandwidth_two_eight_support_obstruction.py
uv run mypy tests/test_bandwidth_two_eight_support_obstruction.py
```

The repository gate requires GCC with C++20 and OpenMP. It caps OpenMP at 28 threads and writes
only its executable and 92-record frontier to pytest temporary storage. It has no runtime
dependency on `/tmp`, uses no floating-point conclusion, and commits no binary, raw-survivor
dump, or giant orbit ledger. Its deterministic frontier SHA-256 is
`684a37819c3c5b19777f8fd968cbf940db64c8ae3c40b6b830550e00dae31f07`.

The independent repository-native Python tensor serialization has SHA-256
`b6eda84779a4dfe36cb9fc39e489ace0e0ae9def83437cc3e01c7074397debfc`.
The three-cycle serialization has SHA-256
`e0fdeb055d1a2eaa37e5893befacac859d44f591613f26189e5af650169e948a`.
One 28-thread compact run took 87.30 seconds and used 519,032 KiB maximum RSS.

The large discovery artifacts remain external audit evidence:

```text
e74bd1109f1d122c528303ab0f7842ea30ef0d347bbab58492301cd504d5bc4d  t42_eight_frontier.cpp
8c910c05965e7053b55a67b71ceada3df59af8137ffff07fec6aab70dd723b31  t42_eight_frontier
8645bc1d3a5fb0fdba30ea98baacfae42f3f512bba2a4194f0bfc19ff4e57a0a  sealed raw survivors
f6cb2a107ca59aca5ad65f44754e3101c73f0a193726498634df677ca9b7782d  orbit ledger
684a37819c3c5b19777f8fd968cbf940db64c8ae3c40b6b830550e00dae31f07  92-orbit frontier
10cacf4faec34535d99bc4fe6420ebce7c8320014047fbe9ee4780f514b7be0a  primary and hostile orbit pairs
b0b9e0fa36dccf0d408b6813a6c4df2094741344086cd6a18b26ee36b97e9a9e  hostile census source
051ff41cf1bf2b48e6e15b87039c8cf3a6dd6f5b50819947bef59abeca804a26  hostile census binary
b4c8643e5370221b5d369117400c9d0acb7ddaf06c01a258d7b871473388f902  all-92 tensor source
ce87e7d213c5c497bc248a9b1e2f4b91d5c5bf31b1bbf6130082a7c6e78f163f  all-92 tensor summary
803721ec7cf794ddde454b0273ef4e1ffbc23ac5a53d11297896550eba4ef668  cycle certificate source
42a931f0950eccbf086aa25218aa8575d8eb74ea65ccad34724f1eca6b0fa94e  cycle certificate ledger
c4dc9c53cf3f7ada41528295ec9f875d09af6da7051a9a026cd61486d9b85fa0  parent diagnostic source
24ac7524b92d22fe05597995fbf3db22bf68ab792d334cb6e73401e8f471eadb  explicit K8 hostile tensor
918f39b420159681dd40e9547a0ccbf3836a340365570bf044ee0cd53776fe45  no-hard-parent K8 hostile tensor
```

## Exact-support branches and sealed dependencies

If a nominal eight-representative coefficient vanishes, the actual support has at most seven
positive representatives. That branch is the theorem in
`bandwidth-two-seven-support-obstruction.md`, commit `4ed547f`, SHA-256
`73a274909988088885e23c9caae0f7036de9992322644733926e7b09d219bd6d`.

The all-even branch is the theorem in `bandwidth-one-outer-system-reduction.md`, tag
`breakthrough-8-bandwidth-one-no-go`, commit
`58777862b1ef97e1ee468b338111e9ce59530bd6`, SHA-256
`4d7d9fc734ff30ef42dd12da12bc61d728b9d6a577a958fd3de19f05b071a030`.
On contributing even characters, `A(2K')=2A(K')`, and every tensor row changes by
only a common nonzero dilation factor. These two dependencies close every zero-coefficient and
all-even branch; nominal support is never substituted for actual support.

## Remaining limitations and next frontier

There is no unresolved size-eight orbit under the exact outer-system hypotheses. The immediate
finite problem is size nine, not a claim about all bandwidth-two supports. The computation depends
on the already sealed bandwidth-one and size-at-most-seven theorems for the all-even and lower-size
branches. A coefficient-zero branch always has smaller actual support and must be routed to those
earlier theorems; nominal support must never substitute for actual support.

The new theorem remains an outer necessary-condition result. Turning it into a statement about
arbitrary Fourier support or continuum Navier-Stokes would require new uniform arguments across
support size and bandwidth, plus the occupied-mode and analytic compactness/coercivity steps. None
of those quantifiers is supplied here.

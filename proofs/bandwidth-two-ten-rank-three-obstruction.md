# A rank-three bandwidth-two obstruction through ten representative modes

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

**Theorem.** If `K` has at most ten positive Hermitian representatives,
`span_R(K)` has rank three, and the outer equations hold on the complete actual absent set, then

```text
S(u)=0.
```

This is an exact finite-dimensional `B2` theorem. It does not classify the 32 residual rank-two
cycles at ten representatives. It does not assert occupied-mode stationarity, cover eleven or
more representatives, larger bandwidth, arbitrary Fourier support, continuum extremizers,
Navier--Stokes evolution, global regularity, or blowup exclusion. It is not a proof of global
regularity, blowup, or the Clay Millennium problem.

## Certified dependencies and zero branches

The proof uses the earlier repository theorems that the complete bandwidth-one outer system has
zero stretching, and that the rank-three bandwidth-two result holds for at most nine positive
Hermitian representatives. The size-nine verifier is included by the size-ten program with
`BANDWIDTH_TWO_NINE_EMBEDDED`; this suppresses only the older command-line `main`. Compiling and
running the size-nine verifier alone is unchanged.

The at-most-ten statement is partitioned by actual support. Actual rank-three supports with at
most nine representatives are covered by the earlier theorem. In the exactly-ten analysis every
occupied Fourier coefficient is nonzero by definition. If an outer equation forces both
transverse coordinates of an occupied coefficient to vanish, that contradicts exact support; it
does not invoke the smaller theorem for a possibly rank-two reduced field. Every division below
is only by a one-dimensional amplitude whose nonvanishing follows from exact support. Other
coordinate-zero branches are retained and propagated without division.

An active signed triad cannot occupy one nonzero parity class: modulo two, its three entries would
sum to that class rather than zero. A one-parity active support is therefore all even. Dividing
its wave numbers by two reduces it to bandwidth one. No-triad supports and equal-shell active
triads have zero stretching. Only mixed-parity supports containing a non-equal-shell active triad
need the exhaustive certificate.

## Raw survivors and the parity loophole

For an active non-equal-shell signed triad, inspect its three signed differences. The triad is
killed by the generic unique-pair theorem if one difference

- is absent from the actual support;
- has exactly one unordered signed-pair representation in that support; and
- has squared length distinct from both endpoint squared lengths, which are also distinct.

In that case the two endpoint coefficients lie in the triad's complex radial plane and the
triad's stretching contribution is zero. A support is a raw survivor when at least one active
non-equal-shell triad is not killed by this test.

Without the mixed-parity gate, the fixed-witness argument in the size-nine proof bounds a
deletion-minimal raw support by the three triad representatives and at most two shielding
representatives for each of three differences, hence nine. With the gate, deletion can destroy
mixed parity. At most one representative can be parity-critical, so the only possible size-ten
loophole has nine all-even representatives and one odd representative.

The committed verifier exhausts all

```text
C(13,9) * 49 = 35,035
```

such supports. Exactly 18,854 pass the complete raw predicate, and none is deletion-minimal. The
number of raw parents has histogram

```text
0,0,1644,6576,5160,2340,2342,744,48,0,0.
```

Therefore every raw size-ten support has a raw size-nine parent. This parity census is part of the
committed certificate; unlike the temporary check recorded in the size-nine proof, it is used by
the present completeness argument.

## Fresh parent generation and deterministic external deduplication

The verifier does not read a parent ledger. It freshly repeats the complete size-eight census,
rebuilds the parent-generated size-nine orbits, runs the bounded no-parent generator, and obtains

```text
45,800,223  labeled raw size-eight supports
 1,923,744  proper-cube raw size-eight orbits
25,573,784  size-nine child orbits with a raw parent
     9,820  size-nine no-parent orbits
25,583,604  complete canonical raw size-nine orbits.
```

Each size-nine orbit has 53 missing representatives. Canonicalizing every extension under the 24
proper cube rotations emits

```text
25,583,604 * 53 = 1,355,931,012
```

occurrences. A fixed SplitMix64 bucket map sends duplicates to the same one of 32 buckets. Sorting
and deduplicating each bucket produces 272,834,323 unique canonical raw size-ten orbits. Expanding
each canonical orbit under the proper cube group gives 6,541,777,383 labeled raw supports.

The complete orbit distribution is

```text
orbit size  3:          65
orbit size  4:          49
orbit size  6:       5,140
orbit size  8:           7
orbit size 12:     512,616
orbit size 24: 272,316,446.
```

Both the orbit count and the weighted orbit-size identity reproduce their totals. The
four-component commutative fingerprints are

```text
canonical e65e94d02699b040fb20c74fc7c903436c0c520635b0c8f9a2325834d1869154
labeled   1bdba371b8833872543c9185d8914e9207e29a98dca0aa1f1ff919dd9c74cb3e.
```

## Exact classification

For every raw orbit, the verifier reconstructs every unordered signed-pair representation of
each actual quadratic output. A generic unique absent pair supplies its primitive pair-plane
normal to each endpoint whose shell differs from the other endpoint and output shells. Two
different normals at one supported representative force its coefficient to be radial;
divergence freedom then forces it to vanish, contradicting exact support. If no conflict occurs,
every active triad with two correctly labeled endpoints has zero stretching contribution.

The classic two-sided and directed one-sided implementations agree on every orbit:

```text
                              conflict   all triads zero   frontier
rank two                             0                 3         58
rank three                 272,834,256                 1          5
overall                    272,834,256                 4         63.
```

The populated exposed-edge theorem independently recognizes 272,493,111 conflicts. The unique
rank-three all-active-triads-zero orbit has canonical mask `1407392176685570` and positive
representatives

```text
(0,0,2), (0,2,0), (1,-2,0), (1,0,-2), (1,0,-1),
(1,0,1), (1,0,2), (1,2,0), (2,0,-1), (2,0,1).
```

An independent Python classification confirms rank three and that every active triad is killed
by equal-shell cancellation or two forced planar coefficients. Its stretching therefore
vanishes without tensor propagation. It is included in the theorem rather than silently counted
as a conflict.

The 63 frontier orbits comprise 58 rank-two and five rank-three cases. Their orbit sizes are

```text
orbit size 3:  4
orbit size 4:  1
orbit size 6: 16
orbit size 12: 42,
```

for 616 labeled supports. The sorted decimal frontier has SHA-256
`e0de97521ad3b4cfabd9733d9a34e52b14b7d01c33787d4184724da307860e5f`.

## Independent tensor closure of the rank-three frontier

The Python test reconstructs all 63 supports from their masks rather than reading an exhaustive
artifact. For each support it independently rebuilds the complete actual absent set, both
transverse rows at every absent character, all six placements of the variation in the cubic
form, the forced radial-plane bases, Hermitian conjugate signs, and the restricted stretching
polynomial. Its deterministic 63-record serialization has SHA-256
`c2e767d5b385d20eff528802ad45b26b36b70371ff4cb37fa4c50d2a51da557a` and contains 3,168 nonzero
outer rows and 1,268 nonzero stretching monomials. Singleton propagation gives

```text
 4  exact-support contradictions
24  cases where propagation kills every stretching monomial
 2  cases where stretching is identically zero
33  residual cycles.
```

The five rank-three frontier cases are sorted indices 58 through 62. Indices 58 through 61 are
the four exact-support contradictions. All 24 propagation kills, both identically-zero cases,
and the other 32 residual cycles are rank two.

The last rank-three case has canonical mask `9051188446273544`. An independent implementation,
separate from the tensor producer, reconstructs its support and pair restrictions. Let `f0,f1`
be the two amplitudes of the occupied mode `(1,1,-2)`, and let `I,J` be the one-dimensional
amplitudes of the forced modes `(2,-1,1)` and `(2,1,-1)`. Exact support gives `I != 0` and
`J != 0`. The complete outer system contains

```text
J*(-544*f0 - 288*f1) = 0,
I*( -56*f0 -  72*f1) = 0.
```

The coefficient determinant is 23,040. Dividing by the exact-support factors gives an invertible
linear system, hence `f0=f1=0`, contradicting exact support. Thus every one of the five
rank-three frontier cases is impossible under the hypotheses.

Combining the earlier at-most-nine theorem, the bandwidth-one and zero-stretching cases, the raw
completeness argument, 272,834,256 rank-three conflicts, the one rank-three all-zero orbit, and
the five exact-support frontier contradictions proves the stated theorem.

## Independent hashes and hostile oracles

The committed test checks the following deterministic artifacts produced during a fresh run:

```text
parity census       fddeb4c39a60fb6386b621ef57d8beb67000f3bf4a082731c10df86476b20614
18-mode oracle      68068fef6dff5309244f00a094537ce00b5778bf990775a0891dd8c86e5a9458
size-nine parents   96604a0d6f1e856f38fac3145355e1a32ef7bf72babd3ee3c02b22f025dfaf20
frontier             e0de97521ad3b4cfabd9733d9a34e52b14b7d01c33787d4184724da307860e5f
```

The 18-representative oracle directly enumerates 22,911 raw size-nine parents and 30,190 raw
size-ten supports. Parent augmentation gives exactly the same 30,190 supports and 21,540 proper
cube orbits. This tests direct enumeration against augmentation without using the production
bucket path.

The 32 sorted unique-bucket SHA-256 values, in bucket order, are

```text
29af3f7c6fdbe3469328674ca11397f476fb76c933058fbc2e965aba0e5c415a
04f552b702f1eeaa1573fef72c6dcb7d771ac201f092232fd33e844fa845da1d
681d4f6159a1464569def5f216291b78a7a8ecd48ab5580c8e9345b982131af4
4aeb8a72cdb0849ca06d8a23ef04517728f257b491009049a396ad7bcb4432c2
39723d6db076cf16b9e4760a5fde27f9920b954554f61dcf054b155293108f16
444703543f30914630e6b309c4a4e82a28a850d44b4af0e202597871a6b3b0e5
a0c940ffd9f590aa587d2c26aff1f005e23f394b6690bcc7bd9c26ae447cf0f7
9e13c5d98fb4c0045525cceae4e8606eb73e009a6a183d8c2297ebe6d504c37a
526960a5c9c6baff8e1b771c3c50471cd358c69afe993152f57f4ae84866d1d7
9cc4e27721ab9819ea964ad009d60b0d4395b52621599f370e38cead7002546d
0b6712f095545f770de9abc9160f2673e97df554746eba2d89d004314b2e241d
be8b31499166fcd0ed6aa3174061af759dd37f0bb86c48330310cc28040ad553
38debd9214a67fd556d01f2b95da85c031945930fc69dfecbdc4cb359ecc5d54
7ff5524532940f9950d9dbf608ba11fd562025efc0d1d23b76f7d420ab53803a
53fb97ed97591a61e1cd42b324d76a2270154df3701a95892f3a68ca7183387e
00d2770d0a3fa0cb69b79b57f57c3e5dea973dd61a74651d002bbe9e6ded127a
121d0adea1d1b9c4a69468db90323b4c186afd24b596c97b13dd030036ce4932
164f677860992e18fb18d0cec6c9a730587ae6b2197018b90c7633a74d8f7de2
565967c42611c999557bd936da9515191c53d408fad6edfadc1535562fa65bda
8173348891ffedd06fa6e04ae0d3f234cf365838f58d629e6d1757a2bf871f62
e5e584cea76ec645abb532cb02b97fff3f26e95e0f2d2302e9ed0cb15a7d72a0
23f17d4436bea502c3923cdf64baa0e0d99565695ec73c079c097594d51420bf
1bf35974808d16f609c41817cc07c3fa815c2c7a5d79ff467cfb98b421e08b8e
9cd5e2f72f9d7fdc43f7269b4eaacba01420064761e7bc94bbd37aec994358e3
41b7e4e4046a2a67f94e14d92156fe8602e777c20c1ca5d9b20ae52696e89110
4eee2750a6951dca8d0123658c5bb46e513584fd54ff46be33f911a989dd82a5
3d565c19593dd49414cd9bbb9730aea53358caf3f6a0932c3521d44d9e3bb990
e57100482429f4a2611fa4779b371d5dea4a2025077710a04f21db814d2beeef
725dcbb517fc64fd13ab2daeefe78d7e7e8e9deb20341d9364bced54ae76759f
a1ece572fca996bd7f0555a01459da16d83d605a7f5e58e737cbcb9af7cda410
770015281ca6f5900d94c8612c8c128528e18701ca108893be16f45529293ca1
0464a1049d17b4d0999bc11974e0e85ff6412b3b55119b9c65b7a0bc5a9dc03e
```

They are byte-level checks in addition to the orbit counts, canonical and labeled fingerprints,
canonicality, popcount, orbit identities, and rank/classification cross-tab. No fingerprint is
used as the sole proof of set equality.

## Reproduction and resources

The lightweight tensor and proof checks run normally:

```bash
pytest -q tests/test_bandwidth_two_ten_rank_three_obstruction.py
```

The exhaustive test is explicit because it creates about 13 GiB of temporary data and takes
about 15 minutes on the recorded 32-core machine:

```bash
NS_RUN_SIZE_TEN_EXHAUSTIVE=1 \
pytest -q tests/test_bandwidth_two_ten_rank_three_obstruction.py \
  -k exhaustive_size_ten
```

The test compiles with GCC in C++20 mode, OpenMP, `-O3`, `-Wall`, `-Wextra`, and `-Wpedantic`.
It runs the parity census and small oracle, freshly generates all size-nine parents, emits
10,847,448,096 occurrence bytes, sorts and deduplicates 2,182,674,584 unique bytes in 32 buckets,
classifies every orbit, and validates the frontier and all bucket hashes. The sealed discovery
run used 28 threads, took about 15 minutes in classification, peaked below 10 GiB resident memory
during merge and below 2 GiB during classification, used about 13 GiB disk, and used no swap. The
committed program has no `/tmp` include and reads no precomputed ledger, binary, or discovery
artifact.

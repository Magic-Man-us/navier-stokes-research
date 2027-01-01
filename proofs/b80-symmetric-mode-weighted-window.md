# B80: symmetric mode-weighted fixed-datum window

## Scope and sealed source

This packet proves one exact fixed-datum local extension of B79.  It does not change the center,
the two charts, the B65 vertex lemma, the B75 tube constructor, the B78 full-Gram transfer, or any
of the other four analytic high remainders.  Its only analytic change is to use the full symmetry
of the cubic stretching polarization when bounding the degree-five-and-higher stretching tail.

The source is the final sealed B79 proof and executable:

```text
proofs/b79-mode-weighted-high-window.md
f16615c381bf036661f7bdfb6f926cf62184aaef04b2b878c6cca58d91437109

tests/test_b79_mode_weighted_high_window.py
8aa93d0f0871f8ec986416c0959e5c0a6cbf1ecb3b03b8b29977733f6693f40a
```

The B80 nondeferred certificate locks those bytes and reconstructs `b79._certificate_values()`
ordinarily.  The named deferred test `test_deferred_full_b79_transitive_source_certificate`
owns the much longer replay through B78 and its sealed predecessors.

## The three symmetric placements

Let `mathcal T` be the symmetric trilinear polarization of the cubic scalar stretching functional
`S`, normalized by

```text
S(v)=mathcal T(v,v,v),
D^2S(v)[w,e]=6 mathcal T(v,w,e).
```

Consequently the exact identity used by the executable is

```text
D^2S(c_i)[c_j,c_k]=6 mathcal T(c_i,c_j,c_k).             (1)
```

Because `mathcal T` is symmetric in all three arguments, the scalar in (1) is unchanged when the
weighted center is placed at `i`, `j`, or `k`.  B79 proved, for each center coefficient `c_r`,

```text
|D^2S(c_r)[B,e]| <= L^3 A_r ||B||_B ||e||_B,

A_r=W_r  for r=0,1,2,3,       A_4=kappa M_4.             (2)
```

The last entry remains only the uniform B76 fallback; B80 does not claim a direct weighted
reconstruction of `c_4`.  Applying (2) to the three equal presentations of (1), and using the
same sealed `||c_r||_B<=M_r` bounds as B79, gives three valid upper bounds on that one scalar:

```text
A_i M_j M_k,       A_j M_i M_k,       A_k M_i M_j.       (3)
```

Therefore that scalar is bounded by

```text
B_(i,j,k)=min(A_i M_j M_k, A_j M_i M_k, A_k M_i M_j).    (4)
```

This is the minimum of three upper bounds on the same scalar.  It is not a sum of three new
terms.  Every `A_r` and `M_r` is a positive upward enclosure, so taking their minimum preserves a
valid upper bound and introduces no downward-rounding argument.

## Ordered normalization and the symmetric high polynomial

B69's locked ordered polarization remains

```text
S(p_4(s))
 = (1/6) sum_(0<=i,j,k<=4)
     s^(i+j+k) D^2S(c_i)[c_j,c_k].                       (5)
```

The sum in (5) already contains every permutation and every repeated-index multiplicity.  B80
retains exactly 90 ordered records of total degrees five through twelve.  It neither quotients by
permutation orbits nor adds copies of a record.  Thus the sole polarization factor `1/6` stays
exactly where it was, with no factor `3`, `1/3`, or other symmetry multiplier.

The B80 stretching high remainder is

```text
rho_T^B80(b)
 = (L^6/6)
   sum_(0<=i,j,k<=4, i+j+k>=5)
      B_(i,j,k) b^(i+j+k).                               (6)
```

The exact record inventory is:

```text
ordered record count:        90
strictly improved records:   51
unchanged records:           39
minimum ties, 1/2/3 ways:    66 / 21 / 3
canonical placements 0/1/2: 39 / 29 / 22

ordered records:
3d7b10544a0c35a5f7c05d3e547a36fc08f67c836d3ca54075efe6de91072eb1
degree coefficients:
6a9f07a88de2b2ba64f57c4cf4b278e19506890cb88045852f72a6ca7cffe54d
degree recoveries:
47d849d98e15dc11b99e524bc1fdc5d249b8ae5ce04caf50100d846a56c2f5ed
canonical selection bytes:
4ec4218236f567f16f3dfb69fa92b12fad1aaccf9ce7ee269499bc48a894c719
```

## Exact recovery at the B79 endpoint

At `12500000000000000/10^21 = 1/80000`, the B79 one-sided high value, B80 symmetric
value, and their positive difference have digests

```text
B79 old: 44d3e0857cced404457a2000742383b14d07f3749e46441304954dca7a8247b2
B80 new: 52a6feb8d33cf01367c963942ef9e6def7cbe6fde12a599f3f0a24f34ea05436
recovery:d490c9fa28b869ee93cecc925331fc4337e2959edecd7c08f3b1c1f746ca0dbb
```

The exact new-to-old ratio is

```text
9241920579840693004829594626856921941055958539802409716695857359872175109910725276503615219087198531169062331648537140497591744055311731148075724284021319433492602288234609053383308113
----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
9790828147347592532798251086400734768273088932428386790672422058891850350754331363264475610785918198126632668263383261774811115757557917354018617616315370188074401570988719296152748113
```

Its fraction digest is
`abc773fde48450535f5328d642ba1fd194a46287ebca7c6bc015210198f90541`.
Numerically, only as a diagnostic, the ratio is approximately `0.943936553757650954`, a
`5.606344624234903%` reduction of this one stretching-high enclosure.  This percentage is not a
statement about the full gate margin or the true solution.

At the older `13/10^6` probe, symmetry does not make `T` positive.  The old high, new high,
recovery, equal two-chart `T` pair, and single `T` value have digests

```text
375fefdedfc49858b2e73b7ccfcee51b132c3a5a010354fa529293341248ba2c
ea00352b464229ad60d5f182c59ff10297c8b45fabad613735571124369710b6
b58c92ae45011f4faec1718f7ad12e1e04f0d31ec440fbf56c949ebf348fced2
b1b7ac0fc1bcb34bf9a3019ac8848b2a2a55aed974b9fd9af05b69cf85689b1c
cd4b21716b3ec5ceaac7138a2655c582909ed8d25becd5206ee6eebdb3f9ac67
```

Both chart values remain equal and negative.  No other gate or corner is inferred there.

## Two independently rebuilt tubes

The schedule target is

```text
H_* = 12877599369500853/10^21.
```

The exact B75 row constructor is rerun for all 256 rows at this horizon.  The terminal radius is

```text
864686140958824632119701765648919
-----------------------------------------
1250000000000000000000000000000000000000
```

There are 18 cubic rows, beginning at row 239.  The radius, row, row-margin, slope, parameter,
branch, and minimum-row-margin digests are

```text
a075087ce150179664fdf02e73efd79572de1dfdcba036af7db5b11c64682146
1207db8e92fe060d81595bfeb05fa324c1d58bca8de3d6317dd6a7160c80e147
170bc859d59beb73887361ece1e18b709162c31bc5f5bd56c7e7d145cb6b8581
70f05516deae52adb39bd6b8da9d08ef7cf59dae7f190ef52766a9cffbf3c3ee
280e65b5bae7d2d5d8c32f579320ef187b7d01e5fc25564cec1d60c55062e2d6
5ccf6c0922ab80f1fd5a8067c2e128c7dee4f5293350594fe445a5e08c874683
18ba471d1d0eef65c8dc03362bd20a86cc994a177004342be4a9a4e315ffc4d9
```

The same terminal radius is held fixed on every schedule slab.

For the next point `12877599369500854/10^21`, B80 independently rebuilds another 256-row tube.
It again has 18 cubic rows beginning at row 239.  Its seven corresponding digests are

```text
6095a2df39ec853b12febf10339b171a7b6d7da85fbb02caba454f8fb5c3f4ad
2824a3c345eae422107cb47a529bc36f6ab5f927e5178963b94a1c220100c6b4
e0b2baf4e17b72b467a5d5c221b50385ae8ae082d210b9f870d5345cd34898f0
5afb10a767974962560b665698df735cc1f5a58873c94e2c826ab4f8f59acc02
f2c391c66e4ad0ff5336d472c0a9b2a4642a437e375a30615238f8689628fcbf
5ccf6c0922ab80f1fd5a8067c2e128c7dee4f5293350594fe445a5e08c874683
64fdfd3fd9603322228410edc3ca2e86731bae4441bfe14bc715b0f68c480c39
```

## Fail-closed gap-free schedule

Starting at the B79 endpoint, the executable first generates the deterministic geometric
recurrence

```text
right = H_* - floor((H_*-left)/5)
```

on the locked `10^-21` grid.  It produces 21 initial proposals.  Every proposal is assessed in
the following order:

1. construct only the high-chart primitive intervals and inspect the `T` lower enclosure;
2. if `T<=0`, record a `rejected_high_t` ledger and midpoint-refine the parent;
3. only if `T>0`, construct both chart slabs and invoke all B65 gates and corners.

No `H_gamma` value or corner is assessed for a rejected high-`T` parent.  Accepted and rejected
records are a Pydantic discriminated union, so a rejected record has no optional slab, margin,
corner, or positivity fields that could be forged into an H/corner claim.

Two initial parents fail high-chart `T`; each is split once.  The exact result is

```text
evaluations:               25
accepted domains:          23
rejected high-T parents:    2
chart slabs:               46
gate margins:             368
B65 corners:             1472
transfer values:          230
five-entry high values:   115
symmetric T-high values:   23
Gram ceilings:             23
```

The accepted domains are contiguous from `1/80000` through
`12877599369500853/10^21`.  The extension length is exactly
`377599369500853/10^21`, approximately `3.77599369500853e-7`, or
`3.020794956006824%` relative to the B79 endpoint.

The initial-domain, rejected-parent pair, and rejected-`T` tuple digests are

```text
5dffe5d53b2b831ed15ba656ea74e5cb16956b217a08bba1951c20614b1a81aa
f4b4d40e61ad54f2c519960acb531f8fabb78052d327bf7f1f59863d51e593e6
66c5d447f673f8c3d2ee1b9a4f0a676c78f4879b083d4de1b91882b09dc157d8
0d328b0c6c9cb65f794cf70751f32fbfbabfd89fdbda302efa4cf24e272ce4b5
```

The accepted-domain, margin, corner, transfer, full-high, symmetric-`T`-high, Gram-ceiling, and
minimum digests are

```text
253c3ba48f0de0ade987d11abd042445d515a109694efe98d24c8a038cf5f05c
ef106c10887812adf306a25d78fefaa4040b1655f90e5051ceea4aa419ee479f
be59b8e71335eb1462ca618eb95e71e34ecc907ae1eba0fd0466655dc0d5a31a
b73be77d65f883151b7d3818bc73a071943cb8bb799c7de0c07ec0980dc73bd6
0f143791fb998c87d4ddc317ce9c5c67d011af3fd98d839a6c5b350585e3a711
0dbe5d702512563da73f2664da609576eb4be9a4e22e3ba814c017e97e3c5031
55d6729983cbc8b9d65525faa6ad01119baceec97f3cef1570a5679eae969eca
b80e80f48f16535bec9efd2acb9e30f3b8e0497ea64f1cfc300554fbed3da87d
```

## Point versus one-tick enclosure semantics

At the schedule target, the degenerate endpoint point and its preceding one-tick enclosure both
pass.  Their minimum digests are respectively

```text
1901d19483605a14e1a3bb97b97ebb852cee80d996b687f0157c50452cab7611
b814c5e0cd6d8de7db63fd7affad1107ccf343d9aad8b214dea9ac3ba220f53b
```

The passing one-tick enclosure's combined margin/corner digest is
`32b8d44d5f3f06739a4038dc4a4f367d9e849e29ffb7a92b1167a34c5e3c5d81`.

At the next grid tick, the degenerate point passes while its preceding one-tick enclosure fails.
The point's combined margin/corner digest and minimum digest are

```text
fcce96a70d970c6e02ea213bb30c082ff85976fcc22aed8686caa9e7a0afbe42
3b1ec67d0155d9efa72380fd89825618a391c86f6505550675fbd694cbf1be23
```

The one-tick interval

```text
[12877599369500853,12877599369500854]/10^21
```

is rejected at high-chart `T`, flattened gate index 2, with digest
`d10d2c03ca3edbf0150ce7ca7966b874a79c519d24cba609454512f15313385f`.
It stops there; its other gates, `H_gamma` values, and corners are unassessed.

There is no contradiction.  A degenerate point and a nonzero-width interval use different
interval enclosures.  The failed interval does not imply that either endpoint fails.  These two
adjacent tested records are enclosure semantics, not a maximality theorem, not a point- or
enclosure-monotonicity theorem, and not an exclusion of later reentry.

## Exact fixed-datum conclusion

Subject to the sealed B79 antecedent certificate, the B80 executable proves all two-chart gates
and all B65 corners strictly positive on a gap-free cover of

```text
[1/80000, 12877599369500853/10^21]
```

for this one locked center, these locked chart formulas, and the one fixed schedule-target tube.
This is a fixed-datum local enclosure theorem.  It proves no arbitrary-data continuation or
blowup exclusion, no global regularity theorem, and no Clay Millennium problem solution.

## Reproduction

The ordinary permanent packet is reproduced by

```bash
uv run pytest -q tests/test_b80_symmetric_mode_weighted_window.py -k "not deferred"
uv run ruff check tests/test_b80_symmetric_mode_weighted_window.py
uv run ruff format --check tests/test_b80_symmetric_mode_weighted_window.py
uv run mypy src tests
```

The named long transitive chain is separate:

```bash
uv run pytest -q tests/test_b80_symmetric_mode_weighted_window.py \
  -k "deferred_full_b79_transitive_source_certificate"
```

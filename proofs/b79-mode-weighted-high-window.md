# B79: a mode-weighted finite-center high bound reaches 1/80,000

## Claim and exact scope

For the one fixed datum sealed by B78, the result is a fixed-datum local extension from

```text
12281092098032386/10^21
```

through

```text
12500000000000000/10^21 = 1/80000.
```

Only the degree-five-and-higher finite-center contribution to the `T` high remainder is changed.
The B78 transfers, the other four high entries, the full-Gram formula, the flux formula, the
generic bounds, and the tube recurrence are unchanged.

This theorem proves no arbitrary-data continuation, blowup exclusion, crossing, recurrence,
endpoint maximality, global point monotonicity, global regularity, or Clay Millennium result.

## Sealed predecessor

B79 locks B78's final proof and executable bytes, then reconstructs B78 transitively:

```text
B78 proof SHA-256: d374431fa4a70b7bc488ea11f1cc746ffa1e0af9d5e9e94be591af2355037c47
B78 test  SHA-256: 378df244679296d9c7da1f1440d42f83b25da01d9d07877b0ca7f929edc54350
```

The ordinary B79 source lock hashes the B78 artifacts and reconstructs B78's complete ordinary
certificate.  The separately named
`test_deferred_full_b78_transitive_source_certificate` reconstructs B78 and invokes B78's full
deferred B77 chain.  The dependency is mathematically mandatory; only its expensive replay is
separated by name.

## The modewise inequality retained from B76

Let `L=4394`.  For a finite-center mode `p`, set

```text
x=|p|_1/L.
```

B76 proved, before taking its uniform mean-zero gap, that the mixed adapted-Hilbert multiplier is
bounded pointwise by

```text
g(x)=1+2x+3x^2/4=(1+x)^2-x^2/4.                       (1)
```

For the exact signed coefficient field `c_i`, let

```text
mu_i(p)=sum over vector components of (|Re c_i(p)|+|Im c_i(p)|),
M_i=UpperSum_p ((1+x)^2 mu_i(p)),
W_i=UpperSum_p (g(x) mu_i(p)).                         (2)
```

`mu_i(p)` is exactly the same component-box magnitude used by the sealed B57 `_wiener` routine.
`UpperSum` is also the sealed B57 rule: each nonnegative rational summand is individually rounded
upward to the `10^-40` lattice before the integer numerators are added.  B79 does not round only
the final total, substitute a Euclidean norm, or subtract a rounding correction.

In the sealed source, the reused primitives are
`tests/b57_two_scale_p4_generator.py:361` (`_vector_box_norm`), line 368 (`_upper_sum`), and line
378 (`_wiener`).  B79's `_exact_standard_moment` and `_exact_weighted_moment` implement the audit
sums; `_rounded_weighted_moment` directly calls the sealed `_upper_sum` and `_vector_box_norm`;
and `_effective_moment_values` independently rebuilds the old prefix with `_wiener(field,2)`.
Thus all
old and new moment paths use the same component-box value.  Every rounded path uses the same
per-positive-summand ceiling; only the audit-only exact sums omit rounding so their nonnegative
rounding excess can be checked.

Keeping `g(x)` inside the finite Minkowski sum in the proof of B76 gives

```text
|D^2 S(c_i)[B,e]| <= L^3 W_i ||B||_B ||e||_B.         (3)
```

This is the same argument as B76 through its pointwise estimate (1); the only difference is that
the mode dependence is retained until the positive finite sum is complete.

The executable directly rebuilds only `c_0,c_1,c_2,c_3`.  It therefore defines the effective
sequence used by B79 as

```text
A_i=W_i                    for i=0,1,2,3,
A_4=kappa M_4,
kappa=77264099/77264100.                                  (4)
```

The notation in (4) is essential.  B79 does **not** claim to have directly reconstructed a value
`W_4`.  Since B76 proved `g(x)<=kappa(1+x)^2` for every occupied nonzero center mode, the fallback
`A_4=kappa M_4` is a valid upper bound.  The executable requires B76's transitive `c_4` mean-zero
lock before using this fallback.  Thus (3), with `A_i` in place of `W_i`, is proved for all five
coefficient indices.

## Exact field, moment, and rounding ledger

The rebuilt prefix supports and exact signed-field digests are

| coefficient | support | field SHA-256 |
| --- | ---: | --- |
| `c_0` | 44 | `2a0cd26a1536110f4619a73a2c13ff88b9571a0d16ef08eecbcb1f78275ba608` |
| `c_1` | 658 | `d6b2f9295fe8163b04738881a88fb8bebdf633078cd21dc908b1c73897b009df` |
| `c_2` | 7,478 | `1e63f625c5c7ef14c7ff4c4d8a218ccd6e9b8b0895fd551ca10fa505491e1555` |
| `c_3` | 58,142 | `585f81d801464b84fd30108fafb530b09c2357680ac509047ba2135c7c346b7a` |

Every prefix field is checked to omit `(0,0,0)`.  The transitively locked `c_4` has support
`341258` and digest
`20884b8a3761ae3c615426421d82fb6bf4612cf37627d70e65e5f455ca668b64`.

The sealed upward-rounded `M_0,...,M_4` value digests are

```text
1613fa9826861f82053a4c212c12dabe323e253476999a68fb4b606ebd30b2a6
b60946a5003a8fd996fd2713b7fdb7744c2c40b332e3853993406152b2380ff6
c49c96dbb37f61368666887df5239c1c9f5b158ff628cd6c71e382e3e69e3ab1
fdbf18804b7b1065c9a3d1462c8556c60af3a5ff905249cde16687b6c3b84d7a
e478ea7d89bd5cc42090c6a739d33a43de7bc19b6d67945af3c052d284d74355
```

The rebuilt `W_0,...,W_3` digests, followed separately by the `A_4=kappa M_4` digest, are

```text
6c342ba4f5b504518781bcc02ba0f567735622405a09044c17a6e55cd2b8e949
8f15083d9221369e73c6747ec1cbe98643ec1cbde253eea33190e4c187f86240
49dc30473b994f5f2ce49b8da15a0656cb07fe3d21eb7a51790dd30f60c2ed8a
f982ac1024e080379ad5414dbed92d6aae7988b33dad48d01a2f9e7c65f64a23
3071b66b4fa793e56a36ef00f323444feb7bea37b0b021cd1554c987e478ed03
```

The ordered digest of the five effective values `(A_0,...,A_4)` is
`020d24441871958880f40cf78479511ac90a1e15659b07c4a0be10d81aa51234`.

For `i<4`, the executable separately forms the exact unrounded standard sum, exact unrounded
weighted sum, rounded standard sum, and rounded weighted sum.  The corresponding digest rows are:

```text
exact standard:
6519a8ace39b751d6e99658e49b1233e827ddfaccc361fd3d59e87418c6f1c01
ca8f9e2bc2193bc3f927c5d30cf4ddcae1bb632766f402986bfc56650e427b94
d1334f903dc33d57489cbc6a735db46ddc3f43724c7c47e25a2923b7f0b050a9
9d4f7fc40315d587849778b54aaa316274cf689fde2b2b94d230dc20c6685c8e

exact weighted:
38a278a00de9ae6d36384069a4cc7be6b5f580cf8dc76cf95082ec84e58ea2d3
173f5a8c503b31699eb575c703c19a7980f950f6745f1b0105f9ff901d46adc3
b19745b9ff2d0de7adb0ea5b93664fe74d45b496d577119232b36e34bc2c31f0
be284a0beadecdc1523578eb92d8e00c5b51d52ddcb09a987be84f70c25cd020

standard rounding excess:
27d70040e581729e74ad3bd8b58eddafdf47e17fb77a2efdbf7cec92c27b30b1
613768a4bd900ccedeb2c892ec4898d25fe57fa118900df02b2bd8414665d19c
21ebf272f8f775a24e53166c0051f1508e6618f7101456662f101a53d377ebb5
bf7f3ce636e82b6644dde9b8cf48fe1ad0ea798d1cef10a6c4ad1ec30abba57d

weighted rounding excess:
4aa599169d641d0cbdd78039edeea4a61ab5aaa7d4265aa36eb004d7dbea7d0c
dc0f7970b90daa6ce2deef33b47eabe60a5df5f5a7dedb11f3338df74b655999
bbadabdc386cd64019abe0dba073927eef19efd6b5e4aea4d520dd1ab0500d0a
ed17a1560eb1fd33ee75c7feaf3825980c62f6807eb4c2d56b336f3e1dfda844
```

Every rounding excess is checked nonnegative, and the four rebuilt standard moments are required
to equal the sealed `M_i` values exactly.

## Ordered cubic polarization and the sole changed high entry

For the degree-four center `p_4(s)=sum_(i=0)^4 s^i c_i`, cubic homogeneity gives the already locked
B69 identity

```text
S(p_4(s))
 = (1/6) sum_(0<=i,j,k<=4)
     s^(i+j+k) D^2S(c_i)[c_j,c_k].                    (5)
```

The sum is ordered.  It already contains all permutations and repeated-index records.  B79 keeps
exactly the same sole factor `1/6`; it adds no symmetry factor and removes none.  Applying (3)-(4)
only in the first argument and the sealed elementary bounds in the other two arguments gives

```text
rho_T^B79(b)
 = (L^6/6)
   sum_(0<=i,j,k<=4, i+j+k>=5)
       A_i M_j M_k b^(i+j+k).                         (6)
```

There are exactly 90 ordered records, with degrees five through twelve.  Their record digest is
`1b9f59a543f1311ae0ef51a6b3586366a8400c1f6c4a122837eab7547f13b92b`; the eight degree-subtotal
digest is `2d52d94979a932a1f07f78ca94cf574cd67e0c524bab6beffbb64cf259070d5c`.
All coefficients are positive, so right-endpoint evaluation encloses every schedule slab.

B79 deliberately does not use cubic symmetry to replace a record by a minimum over weighted
slots.  That stronger theorem is reserved for B80, keeping B79's proof surface one-sided.

The B79 high quintet copies B76 entries zero, one, two, and four exactly and replaces only entry
three with (6).  The 21 schedule endpoints give 105 high values with digest
`8349efa773fb70a715cf0604ac1a89f2b92d405a03400c963bb0470658d956b8`; the 21 changed stretching
values alone have digest
`791a152a9da3658299dbdd87fdd9d54061daed740f9ef191a7df0a6799730438`.

## One canonical target tube

B79 rebuilds the exact B75 row constructor at `1/80000` for all 256 rows.  B75's older endpoint
wrapper has a frozen branch inventory for its own endpoint, so B79 does not call that stale
wrapper.  It calls the sealed row constructor and rechecks every root bracket, branch, residual,
slope, and parameter at the new endpoint.

The terminal radius is

```text
743614009699991008226779369986091
------------------------------------------------
1250000000000000000000000000000000000000
```

with digest `9bee1e9f2f96fd3d09d010cecbee6360c752d4e1e9c8c3146dce55a87a3af04e`.
The new canonical inventory contains 11 cubic rows, the first at row 246.  Its fingerprints are

```text
rows:       dbaabcef6280c39b266cd7cf683cb474e8e07086d951df361cffc321ed1b8059
root margin:5c606f46a52eeadd744aef3d12c839d717c4ed48e63891e5acb0f73fa28f46a2
slope:      f971179d8da5549bb50c7fadd223cbc30840d3e61ecbcf3f0203dcafc26e4aef
parameters: b4eff91f8382706531f6d7bb9e5002e220c7b4c88a8acb2cee30c1cd00189bb8
branches:   b0e5c6a7c978a36c916edd86f09090f668f7cc09dd28546e2ca023b9a1581480
minimum row:82f248998ae0be8d8b30b396d498a9a01f1b8b113fec75d4ec0677c848b15725
```

The same terminal radius is held fixed on all 21 schedule domains.

## Exact 21-domain schedule

Starting at the B78 endpoint, B79 applies the unmodified integer recurrence

```text
right = target - floor((target-left)/5)
```

until it reaches the target.  Every natural proposal passes; no refinement occurs.  In `10^-21`
units, the exact domains are

```text
 1  [12281092098032386,12456218419606478]
 2  [12456218419606478,12491243683921296]
 3  [12491243683921296,12498248736784260]
 4  [12498248736784260,12499649747356852]
 5  [12499649747356852,12499929949471371]
 6  [12499929949471371,12499985989894275]
 7  [12499985989894275,12499997197978855]
 8  [12499997197978855,12499999439595771]
 9  [12499999439595771,12499999887919155]
10  [12499999887919155,12499999977583831]
11  [12499999977583831,12499999995516767]
12  [12499999995516767,12499999999103354]
13  [12499999999103354,12499999999820671]
14  [12499999999820671,12499999999964135]
15  [12499999999964135,12499999999992827]
16  [12499999999992827,12499999999998566]
17  [12499999999998566,12499999999999714]
18  [12499999999999714,12499999999999943]
19  [12499999999999943,12499999999999989]
20  [12499999999999989,12499999999999998]
21  [12499999999999998,12500000000000000]
```

For each proposal, B79 first evaluates the high-chart `T` lower enclosure.  It invokes the B65
vertex and corner step only after that parent gate passes.  All 21 proposals pass, so both chart
slabs are then fully assessed.  The schedule contains 42 accepted slabs, 336 ordered margins,
1,344 corners, 210 transfer values, 105 high values, and 21 stretching-high values.  Every checked
margin and corner is strictly positive.

The ordered digests are

```text
domains:         c006514a796e7a35571ac0be2a2ce1d60ba5841b3d9389a7d6f4e8606f56b8d7
margins:         bff700cd451c3471604dbd45fac42d3fa9fc82c88b99799c3f027d3a1b35d007
corners:         67418c880b6aefbd22e12bc1b8091404dd8e26b0cf0a79af606b08fcee7b0af2
unchanged transfer:
                 254a48a3d0f073b42d473b49fcf0ab59caa723e9119f6adf02dbaa968d3d96c5
five-entry high: 8349efa773fb70a715cf0604ac1a89f2b92d405a03400c963bb0470658d956b8
T high only:     791a152a9da3658299dbdd87fdd9d54061daed740f9ef191a7df0a6799730438
Gram ceilings:  a2d01d86d437550aa5f723ec09a3eccba1d9a894a5266cc5bf798786c40a1266
minimum:         d2255718c154700a11dc59b7311599aa767925cd65d6aab70102737932c96776
```

The minimum is approximately `6.482365735214108e16`; it is high-chart `-F`, flattened margin
index seven, on the first domain.  The 21 Gram ceilings are

```text
7096044103128, 7095989683352, 7095978800260, 7095976623676,
7095976188361, 7095976101298, 7095976083885, 7095976080403,
7095976079706, 7095976079567, 7095976079539, 7095976079534,
7095976079532, 7095976079532, 7095976079532, 7095976079532,
7095976079532, 7095976079532, 7095976079532, 7095976079532,
7095976079532.
```

## Boundary semantics and the rejected external probe

The target `1/80000` belongs to the last accepted slab.  B79 does not assess the adjacent one-tick
point.

For one wider external diagnostic only, B79 independently rebuilds the canonical 256-row tube at
`13/1,000,000`.  It evaluates the two chart `T` lower enclosures, verifies they are exactly equal
and negative, and stops before any later gate or B65 call.  The T-only fingerprints are

```text
single T: ea4408fb851bdc942256bf939fa4f36cee3441d9be5b1ed0484c9e5f13881258
T pair:   d1ab6c27ddab9dc46cfa3d9d7efa1e9748906da9973bba9158e506dc0f3af53b
```

The independent probe tube has 20 cubic rows, first at row 237, and fingerprints

```text
radius:     0b9cf9dca0929d17fe37c00421ebe8dca8eeb5f9fc9a2be3223d9b161128ff62
rows:       427d58afc1dc6526b24232ce434892256015ff76c66309367204dacd816f37d0
root margin:7bccec3279ec82f0649c694d25731073cbda9dffd30ae1bed1b8f7587f104427
slope:      30fdd48806659021f7f5185ba2ae540951a62f68c405c17b355ad39110576274
parameters: d2c3f80534238b7b18b27a5d4c5e209aa625930816ed4b0c4deb2d905fc51121
branches:   47843b242daa230dc3cca8140371e62eeb192aea963ba8c2bcc60c949ff81121
```

No other gate, `H_gamma` value, or corner is assessed or frozen at `13/1,000,000`.  This T-only
failure is not a full point box and is not part of the accepted-window proof.  It cannot support
endpoint maximality, point monotonicity, or exclusion of later reentry.

## Fail-closed executable design

The strict frozen Pydantic-v2 ledgers reconstruct all fields from sealed repository
code; they do not import a scratch artifact.  Promotion requires:

1. the frozen B78 proof/test hashes and the named deferred B78 transitive replay;
2. exact `c_0,...,c_3` supports and field digests, the transitive `c_4` lock, and absent prefix zero
   modes;
3. the identical sealed component-box magnitude and per-positive-summand upward rounding rule;
4. separate exact, rounded, and rounding-excess digests;
5. the effective notation `A_i=W_i` for `i<4`, `A_4=kappa M_4`, with no asserted direct `W_4`;
6. exactly 90 ordered one-sided records with the sole denominator six;
7. byte-equal non-`T` high entries and the unchanged B78 transfer formulas;
8. the parameterized canonical 256-row target tube and all branch/row fingerprints;
9. the exact 21-domain gap-free schedule, with `T` checked before any B65 call; and
10. the independent `13e-6` T-only rejection with all later gates and corners unassessed; and
11. forgery rejection for changed digests, values, denominator, record count, schedule, extra
    fields, or a fabricated direct `c_4` weighted value.

No adjacent one-tick ledger is part of the certificate.

## Reproduction

From the theorem repository root, the ordinary exact replay is

```bash
PYTHONDONTWRITEBYTECODE=1 /usr/bin/time -v .venv/bin/python -m pytest -q \
  tests/test_b79_mode_weighted_high_window.py -k 'not deferred'
```

The separately named transitive replay is

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q \
  tests/test_b79_mode_weighted_high_window.py \
  -k 'deferred_full_b78_transitive_source_certificate'
```

Static gates are

```bash
.venv/bin/ruff check tests/test_b79_mode_weighted_high_window.py
.venv/bin/ruff format --check tests/test_b79_mode_weighted_high_window.py
.venv/bin/mypy --no-incremental --cache-dir=/tmp/ns-mypy-b79-review src tests
```

## Scout provenance, not a proof dependency

The bounded one-sided schedule scout used `690.670743 s` wall, `691.270987 s` user,
`0.529000 s` system, `1,103,780 KiB` maximum process RSS, and zero swaps.  Its final script and log
digests were

```text
9ac1b7acc615480ff9a01ba5e3c0b2c7676d6f4533e6417954f7ad07233e62ce  schedule scout
2ff966d5244e370ce36e9e7bdbc118a33e6bf3a8c573e1e03141c2d26652cba3  schedule log
```

These scratch files are not imported by the permanent executable.  The permanent executable
rebuilds its certificate from the sealed repository and locks the resulting exact ledgers.

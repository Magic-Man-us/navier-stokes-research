# B68 Phase-1 one-worker `g_4` bucket pilot

## Scope

This record certifies one cold, one-process capacity and exact-arithmetic pilot for the proposed
order-four stretching covector

```text
g_4[e] = D^2S(c_0)[c_4,e] + D^2S(c_1)[c_3,e] + DS(c_2)[e].
```

The run reconstructs the sealed `c_0,...,c_4` coefficients, executes the separate zero-output
pass, builds the complete representative envelope and density table, and contracts five
predeclared representative buckets. It does not construct the other 109 buckets or the full
`g_4` field. It therefore gives no new time-horizon theorem.

The later analytic B68 theorem supersedes the full-field contraction as a
theorem dependency: a direct Hilbert pair estimate bounds the complete
unextracted finite-center one-tail contribution without materializing `g_4`.
This Phase-1 record remains valid as an optional exact-arithmetic and capacity
cross-check. Its measurements and finite-bucket identities are not retracted,
and no unexecuted Phase-2 or full-field result is promoted by that supersession.

The compact machine-readable record is
[the Phase-1 certificate](b68-g4-phase1-one-worker-certificate.json). The
[historical executed source](../research/b68_g4_phase1_pilot.py.txt),
[historical executed tests](../research/test_b68_g4_phase1_pilot.py.txt),
[design](../research/b68-g4-phase1-python-design.md),
[findings](../research/b68-g4-phase1-python-findings.md), and
[freeze manifest](../research/b68-g4-phase1-freeze-manifest.json) are archived byte-for-byte.

## Frozen inputs

The run used repository HEAD `80a8e11d4e3849c367827d88b00eebf92ec485d6` and B67 theorem
commit `132aae3ae776114304b7f78ce68adea3c262f161`. The B67 proof and executable hashes were

```text
8c8b48831c5f637bb61d0cc9b54716d32c1ad6bf14c193bc2657b0714f1ba862  proof
1ded1d4883bee82423070f863da9bdae186c40701b3c0b76b8e15add56dfdae4  executable
```

The Phase-1 freeze manifest has digest
`54c711604a875728e6434bfd62a9a9dc03bc93257e2904b183a3159783a287af`. The archived
executed files retain their original hashes:

```text
3439dd17b967879a377fa675c1740baaf832ae0b2488d58dcb6b8fb85b94e912  harness
ae17e553a099c21d4932e2d904082421e58106aa3ba4b30712b5bb6caf44b728  tests
0e5c7fefde468b088ac9353255cb5814a8eac1d72cd7510a59027303edd566f0  design
74187899f36812a03bb7959c2f14023ae7700f574f166a006207a50d4cff5f41  findings
```

The archive is an exact audit artifact, not a path-portable live module: the executed source
deliberately locks the original absolute repository and scratch roots. Future runs must use a new
reviewed freeze rather than weakening those locks. The `.py.txt` suffixes are deliberate: these
files preserve historical bytes without presenting them to live Ruff or pytest discovery. They
must not be renamed and run outside the original frozen source/worktree context.

## Exact census

The five coefficient fields reproduced the sealed supports and digests:

| Order | Support | Digest |
|---:|---:|---|
| 0 | 44 | `2a0cd26a1536110f4619a73a2c13ff88b9571a0d16ef08eecbcb1f78275ba608` |
| 1 | 658 | `d6b2f9295fe8163b04738881a88fb8bebdf633078cd21dc908b1c73897b009df` |
| 2 | 7,478 | `1e63f625c5c7ef14c7ff4c4d8a218ccd6e9b8b0895fd551ca10fa505491e1555` |
| 3 | 58,142 | `585f81d801464b84fd30108fafb530b09c2357680ac509047ba2135c7c346b7a` |
| 4 | 341,258 | `20884b8a3761ae3c615426421d82fb6bf4612cf37627d70e65e5f455ca668b64` |

The dedicated 4,441-record zero pass sums to the exact zero vector. The complete 932,105-mode
representative envelope divides into 114 ordered, gap-free buckets: 113 have 8,192 keys and the
last has 6,409. The exact representative pair-density sums are

```text
(7,507,654, 19,128,389, 13,980,121).
```

The archived [density artifact](b68-g4-phase1-bucket-density-table.json) has digest
`8d153cfb402a400a22b3a489ac0bb7407a222d6a15fafdd2d5050fceef7e41e0`.
The predeclared selection consists of first, last, median, and the two densest remaining buckets:

| Bucket | Reason | Pair records | Projected support | Signed digest |
|---:|---|---:|---:|---|
| 0 | first | 506,359 | 8,109 | `2952e204a50c7dd4913d885057f3ecdb0b1d2fdb14f416ef02422b4048fc4ec8` |
| 113 | last | 50,869 | 6,407 | `230755776377f1c52004cd1c0acfd959e0a6c818fc5176f6931895be8d3f0d27` |
| 57 | median | 353,972 | 8,117 | `53aa24c6ff27374fe3a80c634ba21fcece536f961c88a0c989941ddc8bc42ab9` |
| 4 | densest | 557,622 | 8,125 | `86880964f29702cdbd99c2ac64d9da0685438f8539a8d5b7479c94f7530eada4` |
| 16 | second densest | 549,438 | 8,128 | `d581febc784c821f25800b8c37eaaa24c9d91306c96ff083f7735d48b886e1e9` |

All 38,886 canonical representative records were independently streamed and checked for grammar,
reduced positive denominators, strict order, representative half-space, nonzero value, bucket
containment, line count, file hash, and negative-reverse/positive-forward Hermitian digest. A
separate readback independently recomputed all five exact adapted norms from the canonical
artifacts and matched the enormous certificate rationals; the compact JSON stores their hashes and
digit lengths.

## Measured capacity

The cold recurrence completed in `358.816304719` wall seconds. The complete pilot emitted 1,247
raw events and ended after `635.572499162` seconds. Independent reduction of all 1,230 telemetry
samples gives:

```text
peak process-tree RSS       1,910,538,240 bytes  (1.779 GiB)
peak process-tree PSS       1,898,954,752 bytes  (1.769 GiB)
minimum MemAvailable      117,790,478,336 bytes  (109.701 GiB)
launch/peak swap used           1,536,000 bytes  (no growth)
scratch high-water mark       108,546,698 bytes
```

No memory or swap gate fired. The raw-ledger digest is
`91a89eb09095de6ff2ed79a0c2f0fa6246b56d69f015f860cc991e8c3cde1029`; the full summary
digest is `cba926ee8123c49a4fc574cfbf50d3006e4f83f92e5daa032accf92f0781e903`.

The nominal 0.25-second in-process monitor had a maximum observed gap of `3.669620175` seconds.
The large safety margins make that gap nonfatal for this completed run, but it forbids treating the
sampled peak as a hard bound or inferring linear worker scaling. The next phase must use an
external supervisor process with a declared staleness failure.

## Independent decision

The final frozen hostile audit returned GO for treating this as completed one-worker Phase-1
evidence. It validated all 1,247 events, telemetry reductions, density selection, canonical
artifacts, source hashes, and protected worktree scope; the focused suite returned
`19 passed in 0.92s`. An initial report wrote 40,886 records, but direct `wc`, an independent
accumulator, and the five support counts all give 38,886. The reviewer confirmed that this was a
report-only typo and left the GO verdict unchanged.

The separate decision for Phase 2 is GO to design and freeze a genuine four-worker replay, but
NO-GO to execute it until its workload, source locks, memory gates, external telemetry, and failure
semantics receive another hostile frozen-byte review. Eight workers and the full 114-bucket
contraction remain later decisions.

## Truth boundary

This pilot certifies a finite exact subset and converts an earlier memory heuristic into one
measured point. It is not the full `g_4` covector, a crossing, recurrence, open-neighborhood result,
P1 or critical Morrey estimate, arbitrary-data continuation criterion, singularity, blowup,
global-regularity proof, or solution of the Clay problem.

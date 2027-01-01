# B88 Phase 1B fine cross preflight: fail-closed stop

## Terminal outcome

The fine 2560^2 x 30 Q(P0,S0) packet failed its target-global L2 gate and stopped.

- terminal status: `KernelMismatch`
- reason: `cross global L2 error exceeds the binary64 gate`
- exit status: `3`
- `/usr/bin/time -v` wall: `34.59 s`
- user/system CPU: `30.64 s / 3.94 s`
- maximum RSS: `17090436 KiB`
- `/usr/bin/time -v` swaps: `0`
- process VmSwap before/final: `0 KiB / 0 KiB`

No rerun, threshold change, grid change, or post-failure script edit was made.

## Mathematical target and reached gates

The pass target was strictly

`Q(P0,S0) = Pi_(m != 0) B(U0,U0)`,

not the full B(U0,U0). The exact split established:

- U0 support: 44
- P0 support: 40
- S0 support: 4
- full exact nonlinear support: 622
- exact Q support: 160
- exact Q bands: `m in {-2,-1,1,2}`
- fine strict-mask retained Q support: all 160
- exact B(S0,S0): zero
- exact full nonzero-vertical field: exactly Q
- exact P-P support: 462
- fine retained P-P control census: 414
- total fine retained full support: 574

The 414 P-P modes were used only as a negative/control census. Before measuring
Q, the output was projected to nonzero vertical grade. P-P did not enter the Q
reference norm, error, complement scan, or pass metric. Every retained mode
outside the 160-mode exact Q support was included in the exact-zero complement
scan after that grade projection.

The dense run completed input inverses, vorticity inverses, the physical cross
product, all three nonlinear forward transforms, physical Leray projection,
strict masking, the entire exact-zero complement scan, and Q-only Hermitian and
divergence scans. It then failed while constructing the strict Pydantic
`CrossMetrics` ledger.

## Exact sparse reference metrics

A post-stop sparse-only diagnostic, with no dense allocation, records:

- Q support: `160`
- reference L2: `8856690265.310022`
- reference maximum mode norm: `2793267354.915197`
- reference minimum mode norm: `56715.44184671903`
- exact Q digest:
  `1bbe779371f9982abafd5916b11bf9bf5585ab1d339478a0f8deb34b47233ea6`

Shared dense inverse diagnostics emitted before the target comparison were:

- input inverse maximum imaginary: `8.149072527885437e-10`
- vorticity inverse maximum imaginary: `6.626210008692928e-06`
- full-output pre-zero mean norm: `0.024012455498915057`

The script's failure record preserved the gate name but not the rejected
candidate `CrossMetrics` values because Pydantic rejected the model before it
could be serialized. Therefore the numerical Q error L2, complement maximum,
and divergence values are not recoverable from this run. That is a fail-report
schema defect and must be repaired in a new packet before any rerun. It would be
incorrect to invent or estimate those missing values.

## Resource ledger

- grid cells: `196608000`
- one complex128 scalar grid: `3145728000 B`
- one float64 scalar grid: `1572864000 B`
- declared peak: `63367544832 B` = `59.015625 GiB`
- 64 GiB cap: `68719476736 B`
- declared margin: `5351931904 B` = `4.984375 GiB`
- host MemAvailable before allocation: `120417615872 B`
- FFT workers: at most 32
- wall guard: 1800 s
- RLIMIT_AS: 64 GiB
- process-record wall: `34.451043205335736 s`

## Frozen files, locks, and command

- script: `/tmp/b88_phase1b_cross_preflight.py`
- script SHA-256:
  `ba5a99d443cff909624545d7e0eb878e662047f7f77468387e4b8f369234081f`
- v1 adapter SHA-256:
  `01fc1db40e89cfe33fc3b913c4cf6fb43965411a06534fae1fbeceae8705a74e`
- promoted Phase 1A SHA-256:
  `d1350bfc9034fe68b408bdbadc2bc3588a6f7050ad65c4106315f48305f64889`
- launch source SHA-256:
  `18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d`
- exact source SHA-256:
  `a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346`

```bash
PYTHONDONTWRITEBYTECODE=1 \
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 \
PYTHONPATH=local-dependencies:tests:src \
/usr/bin/time -v .venv/bin/python \
  /tmp/b88_phase1b_cross_preflight.py
```

## Truth boundary and next falsifiable repair

This run does not pass the fine Q kernel preflight. A new packet should first
serialize the ungated candidate metrics into the failure record, then decide
whether direct bilinear evaluation of P x curl(S) + S x curl(P) removes the
large P-P numerical background that contaminates an FFT of the combined U0.
No threshold should be relaxed without a separately justified error model.

There is no time integration, truncation enclosure, bridge, basin entry, general
regularity statement, or Clay claim here.

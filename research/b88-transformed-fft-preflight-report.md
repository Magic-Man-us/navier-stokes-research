# B88 Phase 1A transformed-lattice FFT preflight

Date: 2026-08-29

## Terminal outcome

The predeclared terminal outcome is **`KernelPass`** for exactly one dense
transformed-lattice FFT evaluation of the 44-mode launch and exactly one exact
sparse reference evaluation in the terminal run.

This is a retained-kernel feasibility result.  It is not a time integration,
not a full-PDE closure, not a validated trajectory enclosure, and not evidence
for global regularity.  In particular, the minimal grid deliberately omits 80
of the 622 nonzero exact modes of the first nonlinear evaluation.

The three outcomes were frozen before allocation:

- `BudgetFailure`: the predeclared array ledger, live process, wall clock, or
  FFT runtime cannot stay inside the fixed resource limits;
- `KernelMismatch`: any exact support, lattice, mask, Hermitian, mean,
  divergence, alias-forgery, projection-forgery, or binary64 comparison gate
  fails;
- `KernelPass`: every frozen gate passes without changing the numerical
  configuration.

## Frozen numerical configuration

| item | frozen value |
| --- | ---: |
| horizontal grid | `N_a=N_b=2304` |
| horizontal retained mask | strict `abs(a)<768`, `abs(b)<768` |
| vertical grid | `N_z=24` |
| vertical retained mask | strict `abs(m)<8` |
| spectral/physical arithmetic | `complex128` / binary64 (`float64`) |
| FFT implementation | SciPy `scipy.fft`, resolved version `1.18.0` |
| NumPy | `2.4.3` |
| Python | `3.14.3` |
| requested FFT workers | `32` |
| process address-space guard | `64 GiB` via `RLIMIT_AS` |
| wall guard | `1800 s` via process alarm |

SciPy was not installed into or added to the theorem repository.  The run used
the already cached, read-only SciPy 1.18.0 tree at
`local-dependencies` through
`PYTHONPATH`.  No network access or package mutation occurred.

The transformed coordinates and physical wave vector are

```text
k(a,b,m)=a(-46,9,0)+b(9,46,0)+m(0,0,1),
a=(-46 k_x+9 k_y)/2197,
b=(9 k_x+46 k_y)/2197.
```

The horizontal basis vectors are orthogonal, both have squared length 2,197,
and the exact 44-mode launch has transformed extents `(754,754,2)`.  All 44
launch modes therefore pass the strict mask.

## Preallocation memory ledger

The grid has exactly `127,401,984` scalar cells.  One scalar complex128 grid is
`2,038,431,744 B`; one scalar float64 grid is `1,019,215,872 B`.

| declared simultaneous allocation or reserve | count | bytes each | total bytes |
| --- | ---: | ---: | ---: |
| spectral velocity, complex128 | 3 | 2,038,431,744 | 6,115,295,232 |
| physical velocity, float64 | 3 | 1,019,215,872 | 3,057,647,616 |
| physical vorticity, float64 | 3 | 1,019,215,872 | 3,057,647,616 |
| physical cross product, float64 | 3 | 1,019,215,872 | 3,057,647,616 |
| raw nonlinear spectrum, complex128 | 3 | 2,038,431,744 | 6,115,295,232 |
| complex transform result | 1 | 2,038,431,744 | 2,038,431,744 |
| complex arithmetic scratch | 2 | 2,038,431,744 | 4,076,863,488 |
| real arithmetic scratch | 1 | 1,019,215,872 | 1,019,215,872 |
| SciPy worker/transpose reserve | 1 | 17,179,869,184 | 17,179,869,184 |
| interpreter, reference, modes, masks, allocator reserve | 1 | 2,147,483,648 | 2,147,483,648 |

The deliberately conservative line sum is `47,865,397,248 B = 44.578125 GiB`.
The frozen cap is `68,719,476,736 B = 64 GiB`, leaving
`20,854,079,488 B = 19.421875 GiB`.  Host `MemAvailable` immediately before
allocation was `120,625,242,112 B`.  The preflight process had `VmSwap=0 KiB`
both before and after the evaluation.  The host's unrelated pre-existing swap
occupancy was not used as a rejection condition; process swap was.

## Exact reference and anti-alias gates

The terminal run reconstructed the launch through
`test_b56_attenuated_two_scale_launch._composite(AMPLITUDE)` and compared the
FFT result with
`test_finite_support_clean_edge_obstruction._nonlinear(launch)`.

Exact structural results:

| check | result |
| --- | ---: |
| exact launch support | 44 |
| exact nonlinear support | 622 |
| exact nonlinear support retained by the strict mask | 542 |
| exact nonlinear modes omitted by the mask | 80 |
| ordered launch-pair alias checks | 1,936 |
| ordered pairs whose wrapped sum is retained | 1,622 |
| launch Hermitian / mean-zero / divergence-free | pass / pass / pass |
| pair sum aliases into retained mask | none |

Two explicit alias forgeries were rejected before allocation:

1. The boundary mode `(768,0,0)` is accepted by a forged inclusive `<=768`
   mask but rejected by the frozen strict `<768` mask.
2. The noncanonical mode `(2305,0,0)` would modularly collide with `(1,0,0)`;
   canonical embedding rejects it before index conversion.

The code also sampled the raw FFT convolution before projection and deliberately
projected it with the wrong transformed wave vector `(a,b,m)`.  That forgery had
relative L2 error `1.0459805191713887`, whereas projection with the required
physical vector `k(a,b,m)` passed.  This negative check would detect replacing
the physical Leray projector by a transformed-coordinate projector.

## Binary64 comparison

The predeclared scale gate was `2^-38 = 3.637978807091713e-12`.  Each exact
retained mode was compared, the exact-zero retained complement was scanned, and
the full retained L2 error included both sources.  The absolute per-mode/noise
gate induced by the largest reference mode was `1,353.4276556814`.  A separate
per-mode relative ceiling of `2^-5` was also frozen to prevent a small exact
mode from disappearing behind the global scale.

| metric | observed |
| --- | ---: |
| reference retained L2 | `8.217255301421458e14` |
| FFT L2 on exact support | `8.217255301421456e14` |
| full retained FFT L2 | `8.217255301421456e14` |
| exact-support error L2 | `1.8569155226575612e-1` |
| full retained error L2 | `1.2711955888793012` |
| full retained relative L2 error | `1.5469831984645824e-15` |
| maximum exact-mode error | `9.179835641152648e-2` |
| maximum mode error / largest reference mode | `2.4675162632379377e-16` |
| maximum per-mode relative error | `1.0189657878939764e-9` |
| largest reference mode norm | `3.7202736119382794e14` |
| smallest reference mode norm | `5.671544184671903e4` |
| largest exact-zero retained residue | `2.4937966224922872e-1` |
| exact-zero modes above the gate | 0 |
| exact-zero modes bitwise nonzero below the gate | 35,342,832 |
| pre-zero output mean residue | `5.694108345425489e-2` |
| mean residue / largest reference mode | `1.5305617111475928e-16` |
| output Hermitian error | `0` |
| maximum physical divergence residue | `2.8835625e3` |
| divergence / (`max |k|` times largest reference mode) | `1.5245058417672668e-16` |
| maximum velocity inverse imaginary residue | `8.232203004329233e-10` |
| maximum vorticity inverse imaginary residue | `6.6244835787001915e-6` |

The bitwise nonzero complement is ordinary transform roundoff, not additional
mathematical support.  It is reported rather than silently thresholded; none of
those residues approaches the frozen binary64 gate.

## Digests and provenance

| artifact or canonical record | SHA-256 |
| --- | --- |
| `/tmp/b88_transformed_fft_preflight.py` | `d1350bfc9034fe68b408bdbadc2bc3588a6f7050ad65c4106315f48305f64889` |
| B56 launch source | `18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d` |
| exact sparse convolution source | `a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346` |
| exact launch in physical coordinates | `adea32b428a0028eeeb5daab2f3534f32e9fc16ac63f3eba89d0cb5d3ead2b7b` |
| exact launch in transformed coordinates | `f833d064e5aa5bd7b9a2c1c5c1d69d85358a6c0a45361248a1f3166a57af946e` |
| exact retained reference | `1fc1072f50535934eeaef65a84ef2d715bdf1e98bf45a40c034c55caa381d33a` |
| FFT values on the exact retained support | `4bd4150b496151bd4609748b41dac4cecd84e2e833cdfe45741cdf0895d97cd9` |
| exact-zero noise summary | `515663a52316c5bce1e6008a4d17f198815f6578f0f735630769cdea48b678b5` |
| transformed-coordinate projection forgery | `e8be254cc953208d1dd0dcb41b180a9c8491d0459817b8e511e5eafda26c54b1` |

The support digests serialize sorted modes and exact Gaussian-rational
components.  The floating digests serialize sorted transformed modes and
binary64 real/imaginary values in explicit big-endian order.

## Actual resource record

The terminal process reported internally:

```text
wall_seconds=22.149952712934464
maximum_rss=11,123,336 KiB = 10.608039855957031 GiB
VmSwap before=0 KiB
VmSwap final=0 KiB
```

`/usr/bin/time -v` independently reported:

```text
user=19.81 s
system=2.64 s
wall=22.48 s
CPU=99 percent
maximum_rss=11,123,336 KiB
major_page_faults=18
minor_page_faults=367,102
voluntary_context_switches=19
involuntary_context_switches=232
swaps=0
filesystem_inputs=1,440
filesystem_outputs=0
exit_status=0
```

The exact terminal command was

```text
/usr/bin/time -v env \
  PYTHONDONTWRITEBYTECODE=1 \
  PYTHONPATH=local-dependencies:tests:src \
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  NUMEXPR_NUM_THREADS=1 \
  .venv/bin/python /tmp/b88_transformed_fft_preflight.py
```

Before the terminal run, one schema-only attempt stopped in 0.32 seconds and
88,928 KiB before the memory ledger, allocation, or any FFT.  Pydantic rejected
tuple-valued `Literal` annotations for the two basis vectors.  The only repair
was to spell them as tuples of component Literals; no numerical constant, grid,
mask, tolerance, resource budget, or kernel operation changed.  That attempt is
recorded as a preflight schema failure, not as `BudgetFailure`,
`KernelMismatch`, or a nonlinear evaluation.

## Truth boundary and next-step relevance

The exact retained comparison does **not** make this minimal grid a closed
representation of the first PDE nonlinearity.  An independent exact diagnostic
(`/tmp/b88_root_first_nonlinear_tail.py`, SHA-256
`015b6305fbe65ddd3975469c68843c24f1600509b8e27e9c2360920346b068d4`)
found for the 80 omitted exact modes:

```text
omitted L2^2 fraction = 1.391931e-5
omitted H1^2 fraction = 1.587804e-4
omitted A1 fraction   = 1.666608e-2
minimum omitted physical |k|^2 = 1,399,774,610
maximum transformed nonlinear index = 1,048
```

Those values are an exact-support diagnostic supplied independently of this
FFT run; this report does not reinterpret them as a propagated error bound.
Any B88 integration must either enlarge the representation or rigorously charge
the omitted tail.  It must also charge binary64 rounding, time-discretization
error, and all later out-of-mask nonlinear production.

For planning only, the independent first heat-plus-Duhamel diagnostic
`/tmp/b88_root_first_picard.py` (SHA-256
`012aedbcdf004b8cd2192f469dd134d3028803d723e5eb087df3fc3b5fd3a639`)
reported nonmean physical H1 values near `7.12e4` at `3e-7`, `2.56e-3` at
`1e-6`, and `4.7e-17` at `3e-6`, after a peak near `2.53e11` at `3e-9`.
That is a first-Picard heuristic, not a certificate.  If a rigorous tail bridge
is designed later, a checkpoint near `1e-6` is more evidence-aligned than
blindly marching first to `1e-3`.

No time step was taken in Phase 1A.

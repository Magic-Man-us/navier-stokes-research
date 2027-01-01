# B89 computational feasibility audit: dyadic NTT/CRT nonlinear residuals

Date: 2026-08-29

## Verdict

**REVISE.**

The listed 31-bit prime families and roots are correct, and a custom integer NTT can remove the
unproved DUCC roundoff from a convolution of a *frozen dyadic center*. It does not make the PDE
trajectory exact, does not remove dyadic quantization or semigroup errors, and does not by itself
enclose modes outside a cyclic mask.

The direct proposal--replace every B88 nonlinear evaluation by a twelve-prime NTT/CRT
evaluation--is a resource **NO-GO under B88's eight-hour cap**. A local exact 4096-square benchmark
gives an optimistic transform-only projection of 14.25 hours even if each accepted step costs only
one bilinear evaluation. The literal ETD2 center needs nearly two nonlinear evaluations per step,
and CRT conversion, tail work, disk I/O, and retries are additional.

A narrower hybrid remains worth one bounded preflight: compute fast floating candidate paths,
freeze and dyadically quantize them, and use integer NTT/CRT only to validate the residual of a
piecewise time reconstruction. DUCC then supplies candidate data, not evidence. This is not yet a
validated bridge: the number of exact residual nodes, between-node defect, analytic tail, and CRT
lifecycle must still close.

No repository file was edited.

## Frozen inputs

```text
f211b84e4e72755c82a2dd988139447f96a19fe185abc1e4b4d7a314163e78a7
  /tmp/b88_phase1b_split_bridge_design.md

6488dea43e810641303c460b7060cdba87d367b556fdde521bc944ee169d629d
  /tmp/b89_ntt_prime_probe.py
```

The probe was treated as a claim to check, not as an oracle.

## Findings

### [High] Twelve primes are not a coefficient-capacity theorem

Location: `/tmp/b89_ntt_prime_probe.py:81-86`

Failure scenario: the executor reads `bit_sum=372` as permission to reconstruct every convolution
coefficient, then an integer coefficient has magnitude at least half the CRT product. Symmetric CRT
returns a different integer with the same residues.

Impact: the supposedly exact nonlinear coefficient, its Leray projection, residual, and final norm
can all be wrong without any modular check failing.

Evidence: the probe sums individual prime bit lengths. For each of the three twelve-prime families
the actual product also happens to have bit length 372, but only magnitudes below a full 370-bit
power-of-two bound are universally safe under signed reconstruction. The required condition is the
exact inequality

```text
product(primes used) > 2 * B_stage,
```

where `B_stage` is proved before the transform from the exact integer inputs and the operation
being reconstructed. It is not `sum(bit_length(p)) >= nominal_bits`.

Correction: freeze a dyadic scale and a per-stage integer convolution bound. Select the smallest
prefix whose exact product exceeds twice that bound, cap it at twelve, and fail closed if no prefix
does. Serialize the product, bound, selected count, and signed reconstruction interval. Prefer CRT
of the raw cross-curl followed by arbitrary-precision integer Leray projection; this materially
reduces the modular dynamic range.

### [High] The probe does not cover the direct `3200 x 3200` coarse planar transform

Location: `/tmp/b89_ntt_prime_probe.py:6` and
`/tmp/b88_phase1b_split_bridge_design.md:158-167`

Failure scenario: the implementation claims to reproduce the B88 coarse `3200` grid, but uses one
of the three probed roots. Neither 2304, 4096, nor 7680 is divisible by 3200, so none directly gives
an order-3200 root.

Impact: the coarse planar branch either has no declared NTT or silently becomes a different cyclic
convolution.

Correction: choose and freeze exactly one of these routes:

1. add independently checked primes and exact roots of order 3200; or
2. embed the masked `abs(a),abs(b)<=1066` coarse field into a 4096 cyclic convolution and prove that
   sums in `[-2132,2132]` can wrap only into `[-2048,-1964] union [1964,2047]`, never back into the
   retained interval `[-1066,1066]`.

The second route reuses the 4096 family but must be called padded coefficient convolution, not a
3200-grid NTT. The probe can find twelve apparent order-3200 candidates, so this is a specification
gap rather than an arithmetic obstruction.

### [High] NTT removes floating convolution roundoff but not fixed-point or Leray division error

Location: `/tmp/b88_phase1b_split_bridge_design.md:196-205` and `:257-283`

Failure scenario: exact modular convolutions are described as exact nonlinear PDE evaluations.
The exact B56 launch already has odd rational denominators; after one step, heat, `phi_1`, and
`phi_2` introduce non-dyadic values. Independent component rounding can also break Hermitian
symmetry and `k dot u=0`.

Impact: the NTT can be exact for the wrong center while quantization, divergence, exponential, and
time-discretization defects remain uncharged.

Correction: define the actual boundary:

1. for each nonzero integer physical mode `k`, build a deterministic integer basis for the lattice
   `k^perp intersect Z^3` and quantize the two modal coordinates, pairing `-k` by conjugacy;
2. keep the mean mode as its separately declared Leray case;
3. charge the exact rational difference between the incoming center and its dyadic image;
4. evaluate semigroup and `phi` factors by directed MPFR or rational remainders, then charge the
   re-quantization at each reconstructed time node;
5. after CRT, form the exact integer Leray numerator
   `D*c-k*(k dot c)`, `D=|k|^2`, in arbitrary precision and only then divide and outward-round.

Do not invert `D` modulo a prime. Besides obscuring signed recovery, such an inverse is undefined
if a retained `D` is zero modulo that prime. At `k=0`, apply the frozen mean-mode convention rather
than the nonzero-mode formula.

### [High] Exact cyclic convolution still does not produce the B88 tail enclosure

Location: `/tmp/b88_phase1b_split_bridge_design.md:312-340`

Failure scenario: the masked NTT exactly reproduces retained cyclic coefficients and the validator
therefore sets resolved-to-tail forcing to zero. Integer arithmetic changes coefficient error, not
the support of the calculation.

Impact: the infinite-dimensional Duhamel tail remains unproved.

Evidence: the complete finite resolved products require at least

| product | exact bounding-box shape |
| --- | ---: |
| fine `P-P` | `5461 x 5461` |
| fine `R-R` | `3413 x 3413 x 37` |
| fine `P-R` | `4437 x 4437 x 19` |

The `P-R` vertical extent is 19, not 37, because `P` has `m=0` and retained `R` has
`abs(m)<=9`. A combined `(P+R)^2` rectangular allocation can be larger.

NTT-friendly supersets such as `6144^2`, `3456^2 x 40`, and `4608^2 x 24` have transform-array
working sets below 64 GiB when processed one modular scalar at a time. They require new root orders
6144, 17280, and 4608, none sealed by the current probe. More importantly, full six-component CRT
storage would be approximately 8.00, 115.60, and 100.33 GiB respectively. The latter two fail the
cap even though their uint32 transforms fit.

Correction: first try a fully analytic Wiener bound for resolved-to-tail forcing. If it does not
close, specify an overlap-add/block/slab calculation that processes all primes for one output block,
reconstructs and accumulates its rigorous norm, then discards it. Freeze local transform orders,
block ownership, overlap, accumulator bounds, peak RSS, temporary disk, and wall budgets. A cyclic
NTT without this ledger only moves the previous zero-padding defect.

### [High] Direct all-step exact NTT is incompatible with the frozen eight-hour wall cap

Location: `/tmp/b88_phase1b_split_bridge_design.md:184-214`

Failure scenario: every coarse and fine ETD2 nonlinear evaluation is replaced by an exact
twelve-prime vector convolution.

Impact: the run exhausts the declared wall budget before CRT, tail reconstruction, local
contractions, or replay.

Evidence: on the actual Ryzen 9 9950X (16 physical cores, 32 logical CPUs, AVX512F/DQ/IFMA present),
a simple 16-thread, in-place, exact order-4096 C++ NTT completed a `4096 x 4096` forward transform
in `0.0557679 s`, an exact inverse in `0.0680180 s`, and an exact roundtrip at peak RSS
`200208 KiB`. The forward rate was `3.61008e9` radix-2 butterflies/s. This is an optimistic anchor:
it excludes mixed radix, 3D transposes, complex cross products, CRT, output division, and I/O.

Using 18 real scalar transforms per complex vector cross-curl and twelve primes gives the following
optimistic equivalent-butterfly extrapolation with one bilinear evaluation per accepted step:

| branch | seconds/evaluation | scheduled transform hours |
| --- | ---: | ---: |
| direct coarse `P`, order 3200 | 7.13 | 0.22 |
| fine `P`, order 4096 | 12.05 | 0.75 |
| coarse `R`, `2304^2 x 24` | 102.62 | 3.19 |
| fine `R`, `2560^2 x 30` | 162.05 | 10.08 |
| total | | **14.25** |

Literal ETD2 cannot generally reuse `F(y_*)` as `F(y_(n+1))`; over many steps it needs almost two
nonlinear evaluations per accepted step. Additional split bilinears or any dyadic refinement only
increase the cost. Fewer primes may be valid after a sharp stage bound, but that must be proved;
twelve cannot be silently reduced to meet the clock.

Correction: reject direct exact-center integration under the current eight-hour contract. Test the
hybrid residual route below, whose exact-node count can be materially smaller and is fixed before
looking at the terminal basin margin.

### [Medium] CRT conversion and checkpoint I/O need their own lifecycle

Location: `/tmp/b88_phase1b_split_bridge_design.md:413-432`

Failure scenario: transform arrays fit, but every residue, multi-limb CRT value, candidate center,
and coarse/fine checkpoint remains live simultaneously or is written without a disk budget.

Impact: the process breaches 64 GiB or the validation spends most of its wall time converting and
moving data.

For the fine cyclic remainder grid:

```text
one uint32 scalar grid                         0.732421875 GiB
15-grid u/curl/output/transpose NTT lifecycle 10.986328125 GiB
strict binary64 complex-vector center          2.474924818 GiB
six-limb CRT for six strict modal scalars     14.849548906 GiB
above plus the inherited 18 GiB reserve       46.310801849 GiB
```

This shows that cyclic NTT memory can plausibly fit, but only with a concrete in-place component
schedule. Keeping twelve uint32 residues instead of six CRT limbs costs the same 14.85 GiB. An
all-stage strict checkpoint set costs approximately 22.98 GiB (`P` coarse), 75.02 GiB (`P` fine),
178.54 GiB (`R` coarse), and 556.86 GiB (`R` fine), before predictor stages, radii, hashes, or
filesystem overhead. The current `/tmp` has about 1.6 TiB free, but two complete fine paths plus
predictors can consume it.

Correction: freeze either streamed comparisons or deterministic replay. Store only strict packed
coefficients, declare predictor-stage ownership, hash each block, use preallocation, and record an
I/O byte budget. Benchmark vectorized RNS-to-binary conversion on the full retained count
`55,363,131 x 6` scalars; a transform benchmark alone is insufficient.

## Independent prime and root verification

All 36 printed prime candidates passed independent deterministic trial division through their
square roots. For each row, independent checks established

```text
p < 2^31,
order divides p-1,
r^order = 1 mod p,
r^(order/q) != 1 mod p for every prime q dividing order.
```

Derived axis roots also passed exact-order tests:

| generator order | required axes | derivation |
| ---: | --- | --- |
| 2304 | 2304 and 24 | `r`, `r^(2304/24)` |
| 4096 | 4096 | `r` |
| 7680 | 2560 and 30 | `r^3`, `r^256` |

For every family, the exact twelve-prime product has bit length 372 and the largest universally
safe signed power-of-two magnitude has 370 bits. Inverse roots are `r^(p-2)` and inverse transform
normalizations are `N^(p-2)` because every listed `N` is nonzero modulo `p`.

The use of primes below `2^31` is sound for an audited kernel: canonical residue addition fits in
uint32, a single product fits in uint64, and physical wave-number multiplication fits in uint64.
Cross-product terms must be reduced after each modular multiplication/addition; accumulating many
unreduced products in uint64 is not safe.

## Exact launch and conservative coefficient budget

The B56/B88 exact reconstruction was replayed independently:

```text
support U0/P0/S0                         44/40/4
support B(P0,P0)/Q(P0,S0)/B(S0,S0)      462/160/0
support B(U0,U0)                         622
B(P0,P0)+Q(P0,S0) == B(U0,U0)           exact true
```

All 462 planar outputs fit the 3200 coarse mask, all 160 launch cross outputs fit both remainder
masks, and the exact extents remain `(1048,1012,0)` and `(754,754,2)`.

The largest exact launch scalar coefficient is

```text
1599915001822423276575 / 3979371285238477
= 402052.20552234625...
```

It is not dyadic. A scale `q` therefore changes the center and requires an explicit initial error
ball.

For scale scouting only, take `X_q=402053*2^q+1`, dense fine-remainder pair count
`M=55,363,131`, and physical component bound `K=55*853=46,915`. Conservative bounds are

```text
raw cross-curl:       8 M K X_q^2,
projected numerator: 48 M K^3 X_q^2.
```

They give:

| fractional bits `q` | raw bits | projected-numerator bits |
| ---: | ---: | ---: |
| 64 | 210 | 244 |
| 80 | 242 | 276 |
| 96 | 274 | 308 |
| 112 | 306 | 340 |
| 128 | 338 | 372 |

Thus twelve primes do not cover the conservative `q=128` projected numerator, while reconstructing
the raw cross-curl first does. This table is **not** a future-time proof: launch amplitude is not a
bound for every validated center. At each node use exact integer `l1`/maximum input norms to build a
sharper stage bound, including all center and radius terms, before choosing the prime prefix.

## Modular complex/vector algorithm that would be exact

For a common dyadic denominator on each bilinear input:

1. map signed real and imaginary modal integers to canonical residues;
2. form the curl in coefficient space with exact physical integers
   `(-46a+9b, 9a+46b, m)`;
3. transform the six real/imaginary planes of the vector and six planes of its curl;
4. form each pointwise complex product as
   `(ac-bd, ad+bc)` and each cross component by its exact two-term determinant, reducing after each
   modular operation;
5. inverse-transform six output planes and extract only the declared coefficient set;
6. reconstruct signed raw cross-curl integers by CRT under the prechecked bound;
7. form `D*c-k*(k dot c)` over arbitrary-precision integers and divide by the exact
   `D*2^(q_left+q_right)` scale with outward rounding or a declared nearest-dyadic center plus error.

This has no floating convolution error and no extra analytic factor. Hermitian symmetry, mean-mode
handling, and divergence are properties to reconstruct and test, not consequences of modular
arithmetic.

## What B89 fixes and what it moves

| B88 obstruction | B89 effect |
| --- | --- |
| DUCC transform roundoff/source theorem | **Fixes the convolution part** if the custom NTT source, compiler, ISA, roots, and modular reductions are frozen. |
| semigroup, `phi`, norm summation, and time defect | **Does not fix.** These still require directed interval/rational bounds. |
| non-dyadic center and divergence-preserving rounding | **Moves to a fixed-point error ledger.** |
| cyclic-mask unseen tail | **Does not fix.** Exact cyclic zero is still not an infinite-dimensional tail bound. |
| dense zero-padding memory | **Improves transform memory** with uint32 streaming, but moves the bottleneck to CRT output, blocks, disk, and wall time. |
| coarse/fine checkpoints | **Does not fix.** Packed strict checkpoints or replay remain necessary. |
| eight-hour wall cap | **Worsens for direct integration.** A residual-only hybrid may reduce exact evaluations. |

## Most plausible hybrid

1. Run the coarse/fine DUCC solver only to produce candidate endpoint and predictor paths.
2. Freeze each path as a piecewise time polynomial and dyadically quantize its modal coefficients
   with exact Hermitian/divergence-preserving rules.
3. At a predeclared set of validation nodes, compute `B(c,c)` by integer NTT/CRT and construct the
   exact discrete residual of that frozen polynomial.
4. Bound the residual between nodes using interval time derivatives and the local contraction
   theorem. Endpoint sampling alone is not sufficient.
5. Use analytic Wiener estimates for the outside-mask tail first. Add an exact block shell only if a
   measured analytic bound is too loose.
6. Treat the DUCC path as an arbitrary approximate center. No DUCC error theorem is needed for
   correctness; a poor path merely creates a residual too large to validate.

This is conceptually stronger than exact NTT time stepping because exact work scales with the
validation mesh rather than every floating integrator stage. It remains falsifiable: failure of any
residual, interpolation, tail, or contraction row is `NO-GO`.

## Smallest decisive preflight

Before implementing a bridge, run one bounded `B89-0` executable with these gates:

1. **Prime ledger:** serialize exact primality/order/inverse checks, true CRT products, signed bounds,
   and the selected prime prefix. Include order 3200 or the explicit 4096 padding proof.
2. **Quantized launch:** choose one frozen scout scale, reconstruct the 44 modes in an integer
   solenoidal basis, and compare NTT output with direct sparse integer convolution over the complete
   finite pair-sum support, including zero/cancelled outputs and alias forgeries. Separately replay
   the original rational field's 622-output support; quantization is not allowed to inherit that
   count without reconstruction. Charge the exact rational-to-dyadic launch error separately.
3. **Actual fine cyclic evaluation:** execute one complete all-selected-prime
   `2560 x 2560 x 30` vector cross-curl, CRT all `55,363,131 x 6` retained scalars, perform exact
   integer Leray projection, and hash the rounded dyadic output. Enforce `RLIMIT_AS=64 GiB`, process
   `VmSwap=0`, and record wall, CPU, RSS, I/O, prime count, and limb count.
4. **Independent replay:** reproduce the output digest with a different thread count and block
   schedule.
5. **Hard resource decision:** for a direct all-step route, require the complete fine evaluation,
   including CRT, to finish below 45 seconds and RSS below 60 GiB. A slower result is immediate
   direct-path `BudgetFailure`; passing only permits further design work.
6. **Tail decision:** compute the analytic Wiener resolved-to-tail bound on that launch row. Only if
   it is too loose, benchmark one frozen `P-R` or `R-R` overlap-add block with a temporary-disk cap
   no larger than 256 GiB. Do not allocate a full reconstructed shell.

The 45-second threshold reserves less than three hours for 224 fine steps and leaves time for every
other branch, residual, tail, and replay. The current transform-only extrapolation is about 162
seconds before CRT, so the direct route is expected to fail this gate; the benchmark makes that
failure executable rather than rhetorical.

## Verification artifacts and resource facts

```text
a2352370f3d2019f13c2dd71dee72b28e524a59c5ea1f9f83e8e79fdc4b29309
  /tmp/b89_ntt_independent_check.py

f05d75691981ac6788dd8a2298ec521ffc454d9a586c6fbeb29d35f3e75d291f
  /tmp/b89_ntt_4096_benchmark.cpp

5e9f6e4c7d43c04662b3cad8bccce1458cf2717a51fe07052cf913d26df070e4
  /tmp/b89_ntt_4096_benchmark
```

The independent Python checker passed focused Ruff and format checks. The benchmark was compiled
with GCC 13.3.0 using `-O3 -march=native -fopenmp`, 16 threads, and passed an exact forward/inverse
roundtrip. Its source and binary are scratch feasibility artifacts, not an audited NTT library.

At audit time the host exposed 112 GiB `MemAvailable`, 1.6 TiB free on `/tmp`, 32 logical CPUs on a
16-core Ryzen 9 9950X, and AVX512F/DQ/IFMA flags. These resources support the bounded preflight but
do not override B88's declared 64 GiB process and eight-hour wall caps.

## Truth boundary

This audit proves the printed prime/root rows and exact launch support facts and supplies one local
throughput measurement. It proves no full-grid implementation, no CRT capacity for a future path,
no validated time slab, no tail inequality, no basin entry, no continuation, and no global or Clay
claim.

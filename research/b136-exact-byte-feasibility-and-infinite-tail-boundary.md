# B136 exact-byte feasibility and infinite-tail boundary

Date: 2026-08-29
Status: rigorous implementation-feasibility audit and theorem boundary; no scientific run

## 1. Question

B135 froze a 180-real-degree-of-freedom signed Newton-core experiment but did
not implement it. B136 asks two logically separate questions before investing
in that implementation:

1. Can every exact-byte, typed-boundary, mutation, and watchdog obligation be
   implemented and tested before the scientific interval solver exists?
2. If all of those obligations passed, would B135 already contain enough
   mathematics to certify the exact infinite-dimensional correction?

The answers are respectively **yes** and **no**.

## 2. Independent exact replay

A read-only independent replay from the locked 44 launch rows reproduced:

| object | modes | additional invariant | frozen digest reproduced |
| --- | ---: | --- | --- |
| `U0` | 44 | Hermitian and transverse | `090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4` |
| `C1` | 658 | directed center support | `4710065107a6c656d0759c19ed87ec5823822ac54463f08190e433101118219a` |
| `G1` | 160 | grades `{-4,-3,3,4}` | `3d52f95a5b5655b79fc5a90306e0f1df66a4d8258659fd5f2cfac216d4992508` |

The strongest `G1` coefficient was independently recovered as

```text
A=30889936520125956292726796700/3979371285238477,
physical mode=(6591,2197,3), Gamma mode=(-129,73,3),
component=1, part=real.
```

All six finite mode sets and their frozen Gamma digests were independently
reproduced:

| set | count | digest |
| --- | ---: | --- |
| `B2` | 759 | `aa2b263e029a13ba886ab5d915808ac05a0f2f0b8c5fecc9c943f6a917fb0693` |
| `C_dir` | 658 | `7063518cea8f45503255f4e7b0a57af6a4054de8fed1c1e5c24301e023c56641` |
| `C_near` | 3136 | `7e571e6fc61bd2974010d49366a212f6fddd8a04530bfb67d546abf86be1bb44` |
| `H_sig` | 90 | `8beb6225f2f358dfb5d9d920bc0a0624e565fc2bc939ba239b434d5fa3719083` |
| `H_ball` | 9866 | `0536d675dcdb82357d33fce4182faadea72d0661aa29f385d45a832884edbb02` |
| `H_near` | 9776 | `b53b2acdb949a85f5db74968d8afe5ed80dcedfd5ac7879ed7d1ee25192f5994` |

`H_sig` is mean-free and Hermitian, has 45 conjugate pairs, and therefore has
180 real transverse degrees of freedom. `H_sig` and `H_near` are disjoint and
their union is `H_ball`.

The decisive B135 remote-to-core column was also recomputed through the actual
convolution, physical Leray projection, and transverse-frame conversion:

```text
p=(0,0,-2), U0_p=(2/9,0,0),
q=(-129,73,5), r=(-129,73,7),
Cartesian output at q=(9653618/3 i,-9653618 i,0),
z1=-4394/3 i, z2=0.
```

Therefore `P DN(U0) T` is exactly nonzero. This is algebraic evidence, not a
sampled floating-point observation.

## 3. Exact-byte implementation feasibility

Every B135 mutation M01--M29 has an independent finite witness that can run
before the 16-subslab enclosure exists. They divide into five executable
classes:

1. source, launch, kernel, mode-set, and sign operations: M01--M14;
2. dyadic rounding and retry control flow: M15--M17;
3. block, matrix, nonlinear, and affine operations: M18--M24;
4. strict typed boundaries and mathematical digests: M25, M27--M29;
5. deterministic worker assignment and process-tree execution: M26.

The detailed operation/input/oracle matrix is preserved in
`research/b136-python-design.md`. The central test rule is that a mutation is
detected only when the named production operation executes on the frozen input
and produces the distinct frozen trace. A changed configuration field, a
generic validation error, an outer digest failure, or an unrelated earlier
failure is not evidence for the mutation.

The smallest auditable implementation is a feature package separating exact
algebra, strict Pydantic models, witness execution, runner orchestration, and
the process-tree watchdog. This separation is mathematically relevant because
B135 requires their bytes and hashes to be frozen independently.

## 4. Environment boundary

The tracked project declares Python `>=3.12` and Pydantic `2.12.5`. The ambient
interpreter is CPython 3.12.3 with Pydantic 2.13.4 and pydantic-core 2.46.4.
The available `uv run --locked` environment is CPython 3.14.3 with Pydantic
2.12.5 and pydantic-core 2.41.5.

The available `uv.lock` is pre-existing and untracked, so B136 neither changes
nor adopts it. A later exact-byte packet must create a repository-owned exact
runtime contract before schema or fixture hashes are authoritative. This is a
packaging blocker, not the principal mathematical blocker.

## 5. The missing infinite-dimensional theorem

B125 proves that `c2` is a global smooth solution of the five-grade
output-projected equation. It does **not** give `c2(t)` finite horizontal
Fourier support. B135's finite sets therefore do not by themselves enclose the
exact center, the nonautonomous propagator, or the tail-return portals.

The missing result must supply computable, outward bounds for at least:

1. the infinite horizontal tail of `c2` in the declared weighted Wiener norm;
2. the nonautonomous signed-core evolution driven by the exact `c_dir`;
3. all nine operator suprema `e_ij` and the three source-to-state gains `d_i`;
4. high-high-to-low return in the complete `Q(h,h)` remainder; and
5. uniqueness identifying the corrected certificate with the full-PDE mild
   solution.

B135's phrases “strict Taylor--Picard inclusion” and “compute directed upper
enclosures” do not yet define the infinite-tail enclosure map, its analytic
radii, or a finite algorithm bounding those operator suprema. Estimating a
portal from the observed correction and then using that estimate to certify
the same correction would be circular.

This is stronger than an unimplemented numerical task. It is a missing
analytic localization/portal lemma.

## 6. Consequence for the research order

The exact-byte implementation remains feasible and useful, but completing all
29 witnesses first cannot change the theorem status. The next proof attempt
must formulate and prove or falsify an explicit weighted-Wiener analytic-tail
and nonautonomous portal theorem whose constants feed the B135 `D,E,M` matrix.

An alternative with the same logical force is an a posteriori theorem for an
arbitrary finite Fourier--time center that charges its **total full-PDE
residual**, including every omitted center and correction tail, without
identifying that finite center with the exact `c2`.

Only after one of these two bridges exists is a B135 scientific launch capable
of certifying an infinite-dimensional first Newton correction.

## 7. Verification record

Before this audit, the focused B130/B132/B134 suite passed 22 tests. In the
locked project environment, Ruff passed and strict mypy reported no issues in
179 source files. The independent feasibility work made no repository edits.

The general and Pydantic scanner inventories had zero parse failures. Their
pre-existing review findings are recorded in `research/b136-python-findings.md`;
they do not supply mathematical evidence.

## 8. Truth boundary

B136 proves that the reviewed finite exact substrate and every hostile witness
are implementable before the scientific solver. It independently corroborates
the frozen exact algebra, all finite partitions, the 180-real-DOF count, and
the nonzero tail-to-core mechanism.

B136 also proves that B135, as written, is not yet an executable certificate
of the exact infinite-dimensional correction: its analytic horizontal-tail
and nonautonomous portal theorem is missing.

No interval trajectory, right inverse, Newton correction, endpoint extension,
B95 entry, continuation theorem, arbitrary-data regularity theorem,
singularity, blowup result, or Clay Millennium solution is claimed.

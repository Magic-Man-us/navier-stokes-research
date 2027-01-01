# B145 exact signed second-feedback certificate

Date: 2026-08-30

## Theorem proved here

Let `a=H+D1` and `g=Q(a,a)-Q(H,H)` be the exact B96/B116 fields sealed by
B144, and let `K` denote the heat Duhamel operator on `[0,T4]`, where

```text
T4=1/2500000,
k0=(-338,1690,0),
|k0|^2=2970344.
```

With the executable rotational form `C(x,y)=P[x cross curl(y)]`, set

```text
Lz=K[C(a,z)+C(z,a)],
N(w)=KQ(w,w),
y0=Kg,
y1=Ly0,
y2=Ly1.
```

The exact exponential-polynomial replay proves the directed endpoint
enclosures

```text
|y2_k0(T4)|
 in [1146625.10663240605217883835924974081553084507263206575112314805666238703634600899827349424,
     1146625.10663240605217883835924974081553084507263206575112314805666238703634600899827382084],

|(y0+y1+y2)_k0(T4)|
 in [1145514.31971040524395068684682528631767339233044199579546057011033376901638283775085761667,
     1145514.31971040524395068684682528631767339233044199579546057011033376901638283775085794327].
```

These are the corrected 90-digit magnitude enclosures. The original B145
attempt exposed two ambient-context Decimal defects: unary negation collapsed
the independently evaluated negative endpoints to 28 digits, and inherited
absolute values rounded both signs before directed squaring. The permanent
path now uses `copy_negate()` and `copy_abs()`. The independently derived
positive and normalized-negative magnitude intervals are exactly equal, and
the hard signed component and magnitude overlap checks remain mandatory.

The second signed feedback is therefore much larger than the first signed
prefix and does not provide early cancellation. This is a finite-prefix
theorem. It neither proves divergence of the causal series nor excludes later
linear or nonlinear cancellation.

## Sign and finite substitution identity

Subtracting the B96 center equation from Navier--Stokes gives exactly

```text
w_t-Delta w-[Q(a,w)+Q(w,a)]=g+Q(w,w),
w=y0+Lw+N(w).
```

Two finite substitutions, without a Neumann-series assumption, give

```text
w=y0+y1+y2+L^3w+(I+L+L^2)N(w).
```

Thus, for `h2=w-y0-y1-y2`,

```text
h2=L^3w+(I+L+L^2)N(w).
```

This identity owns every omitted term, but it supplies no size bound by
itself.

## Complete depth-two reverse reach

Every path to a signed target `k` is parameterized by two complete center
modes:

```text
q1=k-p2,
q0=q1-p1=k-p2-p1.
```

Both `p1` and `p2` range over all 658 center modes before intersection with
the complete B116 defect. For `+k0`, the permanent replay freezes:

| object | exact count | SHA-256 |
| --- | ---: | --- |
| intermediate `q1` modes | 658 | `7fe1d82ebe5a22d272925f128e85ddcc44cf205389f5bc2103673035875a014f` |
| source ancestors | 14,074 | `7415958bd0ef0e2e54a1272cd3d8bfeed96cf93d57d20afcae49eb7afe553b35` |
| source-core rows | 96,419 | `4af2a581641189c7dd0e96d69df81fa8269b7f18f8669f20eace9cc878e6060c` |
| free-response rows | 143,885 | `64c50e1e195f136f3553273da61162c247f5d6cddd8f9133880720c6bc6766ae` |
| aggregated outer-source rows | 30,923 | `dd1d69683aabab142fa6d10ed7711b5a6dd27753950c84dad79f245dfa3c1eb4` |
| exact `y2` rows | 37,000 | `dc4fcc1aa0124921290f2fd54d866c2f2e7d0bf4c938f147ffe783f21d2e4652` |

The computation evaluates 128,483 active inner mode pairs, 4,277,984 nonzero
ordered inner interactions, and 1,221,949 nonzero ordered outer interactions.
The complete 658-row intermediate ledger occupies 171,438 canonical JSON
bytes and has digest
`1cf8ecaf1df4afed9fbdac027b6c32f8a4936c72d86dc6b1dcd72671d22486e8`.

## Independent signed replay

The production certificate does not construct `-k0` by conjugating the
positive result. It derives a separate reverse ancestry, source core, free
core, 658-task work ledger, outer source, second response, first feedback,
and combined prefix from the negative target.

Only after both calculations finish does it check coefficientwise Hermitian
conjugacy for:

1. the source core;
2. the free core;
3. every normalized intermediate work packet;
4. the aggregated outer source;
5. the second response;
6. the combined forcing; and
7. the combined response.

The normalized negative intermediate ledger is byte-identical to the
positive ledger. The outer sources and responses are exactly transverse.
Both target signs receive separate 150-digit direct Duhamel-kernel checks.

## Combined-forcing check

For each target sign, the certificate constructs the forcing first:

```text
g_k + [C(a,y0)+C(y0,a)]_k + [C(a,y1)+C(y1,a)]_k.
```

It applies exact Duhamel to this aggregate and separately constructs
`y0+y1+y2` from the three response fields. Exact dictionary equality is
required before endpoint evaluation. A 150-digit direct integration of the
aggregate forcing must then lie strictly inside all nondegenerate 90-digit
outward component intervals. This avoids treating endpoint addition as an
independent integration check.

## Conditional B106 consequence

If a solution exists through `T4` and satisfies B106
`R(w(T4))<213/50`, Hermitian symmetry implies
`|w_k0(T4)|<213/100`. The reverse triangle inequality then requires

```text
|h2_k0(T4)|
 >1145512.18971040524395068684682528631767339233044199579546057011033376901638283775085761667.
```

This is a conditional necessary cancellation by the aggregate omitted
response. It is not an unconditional lower bound on `h2` and is not a
contradiction.

## Provenance and execution boundary

The builder first runs the public sealed B144 certificate on the complete
`center` and `defect` inputs. It records the returned B144 mathematical digest,
so an input mutation outside B145 reverse reach cannot inherit false B144
provenance.

The strict mathematical payload digest is
`00e4f238b8921f260888c8ea9399d567559ff18de279b13be4c981e914bed2c1`.

The worker count is a strict execution configuration in `[1,32]`. It is absent
from the certificate schema and mathematical digest. A one-worker replay is
serial. Parallel execution requires POSIX `fork`, the main process, the main
thread, and no active secondary thread. Positive and negative targets run in
separate pools to bound memory. Worker results are checked for exact task-set
completeness and sorted before aggregation.

## Truth boundary

This certificate proves no bound on `L^3w`, no bound on
`(I+L+L^2)N(w)`, no complete endpoint box, no existence through `T4`, no B95
entry, no continuation theorem, no global regularity, and no Clay solution.
The second prefix cannot classify the route until a rigorous omitted linear
allowance and nonlinear allowance fit below the displayed cancellation
margin.

## Reproduction

From the repository root:

```sh
UV_CACHE_DIR=/tmp/ns-b143-uv-cache uv run pytest -q tests/test_b145_second_feedback.py
UV_CACHE_DIR=/tmp/ns-b143-uv-cache uv run ruff check src tests
UV_CACHE_DIR=/tmp/ns-b143-uv-cache uv run mypy --strict src tests
```

The test source-locks this proof, the B145 implementation and design record,
the project manifest, and the sealed B144/B121/B116/B106/B95 dependencies.
The audited replay used CPython 3.14.3, NumPy 2.4.3, Pydantic 2.12.5 with
pydantic-core 2.41.5, pytest 9.0.2, mypy 1.19.1, and Ruff 0.15.7. The manifest
pins every direct runtime and verification dependency; the mathematical
digest and source locks fail closed if a future compatible environment changes
the result. This recipe is fail-closed but not hermetic: `uv.lock` remains a
pre-existing untracked workspace artifact, and the audited Python build is
documented rather than source-locked. A future hermetic distribution must
track and source-lock its lockfile and invoke `uv run --locked`. Runtime and
resource measurements are execution evidence, not mathematical payload
fields.

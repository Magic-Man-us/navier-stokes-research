# G2 Gate 8B v2 production evidence

## Decision

G2 Gate 8B v2 passed as an **E2 numerical calibration**. The authorized
production command ran exactly once and returned exit code `0`. Two independent
auditors then invoked the unmodified public replay in separate fresh processes;
both replays returned exit code `0` on unchanged retained bytes.

The claim is finite-dimensional, finite-time, and finite-resolution: on the
frozen fixtures and three frozen fixed-step schedules, the implemented discrete
adjoint agrees with the implemented strict-dealiased IFRK4 tangent and centered
finite differences, and the implemented H1 Riesz projection gives the terminal
objective derivative on the frozen fixed-enstrophy manifold arcs.

Classification: `calibration`. Evidence level: `E2`. Optimizer certified:
`false`. Continuum theorem proved: `false`. Clay door: `none`.

## Frozen lineage and authority

The acyclic v2 sequence remained distinct throughout:

| Identity | Object | Evidence |
|---|---|---|
| `P2` | `537f0c7248d2a16cce9411e87cf13ef3435d6edf` | committed v2 preregistration; `private-plans/g2-adjoint-manifold-v2-gate.md` SHA-256 `cbb71b327eee2a826aee375a2cea569201e0f39ace21f91d10371b3f8f6e2af5` |
| `I2` | `ab6ec5238c8e58cb65d2e16b78d970d4a64d5b70` | reviewed implementation and tests |
| `L2` | `b13abace029d9c1cb037fab78b2b8f9dcb50cc21` | commit containing only `F2` |
| `C2` | `d927028206d40d1b5bd4e9fe533cf9e6eefbfe65` | compiled production source commit |
| `F2` | `private-plans/g2-adjoint-manifold-v2-final-literals.md` | 1,325,818 bytes; SHA-256 `3631c4584c204f1f4049912ce4c726bbfb6a3c5e21ccea1a3e0676cfe790e2d9` |
| `F2` payload | sole canonical JSON line | 1,325,806 bytes; SHA-256 `bcb5a6408a4bcd725da6469f6a852392a521c68de862df16c45b3a75a8f6b2f9` |
| `M2` | canonical authorization manifest | 1,329,857 bytes; SHA-256 `26b0742a8969d6c9359924893e06b8af69fd2ace4b5b5fc8923fc0b115f9861f` |
| `T2` | strict annotated tag object | `161a3187f0074d5a3223c7928389f8a994cb3f62`; peels to `C2` |
| `T2` raw tag | tag content | 1,330,076 bytes; SHA-256 `5e04916840df52138868a8dfdae874e22af2f6d489dc3472e75d286b4a294570` |
| v2 ref | `refs/tags/g2-adjoint-manifold-v2-production-authorization` | points only to `T2` |

The authorization manifest records the exact bytewise-sorted, unique 77-path
source closure with SHA-256
`4d1a23107767c4e4aec40d8991d70558f15d73d951264f27e3925ca6e984c89d`.
It targets `C2`, uses Git object format `sha1`, locks all eleven effective-plan
records through `F2`, and preserves the complete v1 identity and artifact graph.

Two fresh post-`C2` renders produced byte-identical `M2` and raw-tag messages.
Two independent hostile source/commit reviews of exact `C2` returned GO: they
found the compiled `F2` authority exact, the scientific graph unchanged, and
the v1-preservation and public-replay boundaries intact. After the unreferenced
`T2` object was created, two independent hostile pre-ref reviews of exact
`C2`/`M2`/`T2` returned GO: both confirmed the target and peel, canonical
manifest and tag framing, 77-path closure, v1 locks, command/runtime locks, and
absence of the v2 ref and production artifacts before authorization.

The render multiplicity and stream observations; verification and procedural-
negative counts, timings, and exits; one-shot production exit; replay counts,
timings, exits, and stream observations; and all four review conclusions are
tool-output transcript evidence. This evidence commit contains no standalone
execution or review logs and no log digests, so none is invented here. The
Git, tag, retained-artifact, strict-report, ledger, and payload identities
remain independently recoverable from the committed repository state.

## Production execution

The exclusive marker records start time `2026-09-04T22:58:16.827185Z`. The
exact production command was invoked once, without retry:

```text
env -u VIRTUAL_ENV UV_CACHE_DIR=/tmp/ns-g2-uv-cache OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=/tmp/ns-persistence-g2-adjoint-manifold-v2-pycache uv run --no-sync python -m ns_persistence.experiments.g2_adjoint_manifold --output-directory research/runs/g2-adjoint-manifold-v2
```

It returned exit code `0` and performed the real private-staging-to-canonical
atomic publication. The retained provenance records historical staging path
`.g2-adjoint-manifold-v2-stage-6jpd4tl5`; that path is absent after publication.
The command must never be invoked again under this identity.

## Retained bytes

The six production artifacts are regular retained files. Their exact current
sizes and SHA-256 digests are:

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| `research/runs/g2-adjoint-manifold-v2-attempt.json` | 1,583 | `049bfda57c8975183dbee92ec638846ef98900b92fc3590289a27ce93574abb0` |
| `g2-adjoint-manifold-v2-config.json` | 2,401 | `0b7bdbf59a6595ab46edd580d9d29b0e84c14281750fe62ea7c2b42027a2d6c0` |
| `g2-adjoint-manifold-v2-fixtures.npz` | 15,731,460 | `f4115ab507af28f3c83ff99df1c9ed7ed5a47c26d554c2efc6601eaafe3f7efd` |
| `g2-adjoint-manifold-v2-ledger.md` | 349,735 | `0525695d492b9e9995d9204053f9f3545e350580fd19c4204d615c03503a261d` |
| `g2-adjoint-manifold-v2-report.json` | 5,569,670 | `756ed0a746a9d9f1379036d79e3150a493e11520195e4e90d370e4aec2f72267` |
| `g2-adjoint-manifold-v2-results.npz` | 245,419,778 | `6005463620285dd9e52be657ecb4a3ee3d388fc9467cd7ce6f6c6d933fcab7a1` |

The report's embedded payload SHA-256 is
`0a18cd8db215495e50fead0a1a408401233aa0f94bb39dd6979f5ee7bb25da5b`.
Both public auditors recomputed this complete six-file hash vector before and
after replay and found it byte-for-byte unchanged.

## Scientific result

The report and its 3,346-row ledger have status `passed`. All 21 component
verdicts and the aggregate verdict are true, including source locks, retained
Gate 8A fixture replay, structural invariants, nonlinear and trajectory
transpose checks, independent scalar finite differences, terminal-enstrophy
transpose, fixed-enstrophy retractions, H1 Riesz identities and projections,
analytic-zero controls, nonvacuity, trajectory digests, numerical margins, and
archive links. All 3,209 preregistered mandatory ledger rows are present.

The narrowest recorded mandatory margin is
`9.791554068929708e-13` at
`gate:g2-adjoint-dt-2p5e-4:unit_shear_target`. Starting from enstrophy `100`,
the three retained terminal enstrophies are:

```text
101.35506286875147
101.35506286886894
101.3550628688767
```

These values calibrate the frozen discrete machinery. They are not an
optimization result or evidence of singularity.

## Verification matrix

The required checks were run both before and after the authority was compiled:

| Check | Result |
|---|---|
| precommit `C2` candidate, complete Gate 8B module | 342 passed in 2,703.86 seconds |
| committed `C2`, complete Gate 8B module | 342 passed in 2,690.60 seconds |
| committed adjacent eight-file solver suite | 156 passed in 80.78 seconds |
| committed unchanged Gate 8A regression | 119 passed in 174.86 seconds |
| retained Gate 8A audit | passed twice; 34 source locks, six artifacts, `replay: true` |
| Ruff check | passed |
| Ruff format check | passed |
| repository-wide mypy | 392 source files passed |
| diff and closure checks | `git diff --check` passed; 77 closure paths exact, sorted, and unique |
| hostile source review | two independent GO reports on exact `C2` |
| hostile pre-ref review | two independent GO reports on exact `C2`/`M2`/`T2` |

The verification record also preserves three procedural negatives:

1. An initial Gate 8A invocation used the v2 Gate 8B pycache prefix instead of
   the frozen Gate 8A v3 prefix. The environment guard correctly produced 12
   failures and 107 passes in 123.35 seconds. The corrected precommit Gate 8A
   command then passed all 119 tests in 180.52 seconds; the committed exact run
   passed all 119 in 174.86 seconds.
2. The first static `uv` invocations omitted the writable
   `UV_CACHE_DIR=/tmp/ns-g2-uv-cache`. They exited `2` at the read-only default
   cache before Ruff, formatting, or mypy was invoked. The corrected commands
   passed.
3. A narrower mypy invocation over `src` passed 125 source files. It did not
   satisfy the registered gate; the required repository-wide `src tests` run
   subsequently passed all 392 source files.

These are negative harness and scope evidence, not failed candidate gates.

## Postproduction public replay

Exactly two independent fresh processes invoked the registered, unmodified
public replay command:

```text
env -u VIRTUAL_ENV UV_CACHE_DIR=/tmp/ns-g2-uv-cache OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=/tmp/ns-persistence-g2-adjoint-manifold-v2-pycache uv run --no-sync python -m ns_persistence.experiments.g2_adjoint_manifold --replay-checkpoint research/runs/g2-adjoint-manifold-v2
```

| Replay | Exit | Wall time | stdout | stderr | Retained bytes |
|---|---:|---:|---|---|---|
| independent audit 1 | 0 | approximately 230.19 seconds | empty | empty | all six sizes and SHA-256 values unchanged before/after |
| independent audit 2 | 0 | approximately 224.28 seconds | empty | empty | all six sizes and SHA-256 values unchanged before/after |

Each replay strict-loaded the canonical checkpoint, required the historical
staging path to remain absent, reconstructed the archives, numerical graph,
evidence, trajectory digests, ledger, report, and payload, and preserved both
authorization refs. No caller monkeypatch or private replay substitute was
used. No third replay was run.

## V1 preservation

Gate 8B v1 remains `infrastructure_invalid`. V2 does not rehabilitate or
relabel it. Its source commit `d51ee3641769ed0cd729b90a3b0b6fb1ddd4dfe8`,
evidence commit `ef48842b7cca73feb8440242138f7e5a1e3c2081`, final
literals, manifest, annotated tag object
`1c843e4145a2cde14960382f4901be553bf00b73`, canonical ref, marker, and five
checkpoint files remain separately preserved under their original identities.
The v1 ref still peels to its original source commit. Its failed public replay
remains the authoritative v1 disposition.

## Claim boundary, missing implications, and falsifier

Claim: one frozen finite-dimensional, finite-time, finite-resolution Gate 8B
discrete-adjoint and fixed-enstrophy manifold-gradient graph is reproducible
across its three frozen timestep schedules and its retained public artifact is
independently replayable.

Status: passed E2 numerical calibration. Classification: calibration. Optimizer
certified: false. Continuum theorem proved: false. Clay door: none.

Missing implications remain:

- a validated optimizer using this gradient;
- reproduction of the finite-time extreme-vortex result;
- grid-resolution, timestep, and domain continuation;
- a posteriori or analytic continuum error control;
- a proof of any sustained cascade, let alone infinitely many generations on
  one smooth periodic trajectory;
- finite-time loss of smoothness or an all-time regularity estimate; and
- every quantifier required by Clay door D.

This calibration is falsified if any retained artifact, `F2`, `M2`, `T2`, ref,
source-closure member, or v1 preservation lock changes; if public replay needs
a caller monkeypatch; if recorded historical staging is normalized on the live
side or a recreated historical staging file, directory, or symlink is accepted;
if the decisive publication test mocks the atomic rename or public replay; if
either of the two registered replay results is not reproducible on the retained
bytes; if production is retried under the same identity; if the gradient is
used as though an optimizer were validated; or if the claim is promoted above
E2 calibration or assigned to any Clay door.

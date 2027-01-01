# G2 Gate 8A v3 production pass

## Classification

Claim: the implemented strict-dealiased fixed-step IFRK4 tangent is the
derivative of the implemented discrete forward map for the two frozen Gate 8A
fixtures, and its terminal-enstrophy directional derivative agrees with
centered finite differences under the frozen schedules and tolerances.

Status: **passed**. Evidence level: **E2 numerical calibration**. Clay door:
**none**. Classification: **calibration**.

This is not a G2 optimizer pass. It does not certify a reverse adjoint, the
fixed-enstrophy projected gradient, an extremizer, a finite-time scaling law, a
continuum trajectory, global regularity, finite-time blowup, or any Clay case.

## Frozen authority

The effective protocol is the immutable v1 plan plus its v2 and v3 amendments:

| Record | SHA-256 |
|---|---|
| `private-plans/g2-gradient-oracle-gate.md` | `4245db8c4ed2a36692bbd9b56ad1316eaee4c95eece10793bd13ac44bb3aa686` |
| `private-plans/g2-gradient-oracle-gate-v2.md` | `9887ae62e92d568b28f0f7c29531f20ab763703a787884d6fb04d3fbeee628a2` |
| `private-plans/g2-gradient-oracle-gate-v3.md` | `f63e8e65f5c6e37c91695fb5574cebc44f2d9d921d73fcecba273d3275610bb3` |
| `research/g2-gate8a-v1-preproduction-no-go.md` | `514d38c1d38dd53887879786634bdd8346730ff1ffbb903b7590005fe8042cf5` |
| `research/g2-gate8a-v2-production-invalid.md` | `afdd08b4f63c4f78a20d30703b4de9e70e6c61de18f11758ab6b3187d041b0e1` |

The final reviewed production source is commit
`c5d3785e03b10773b73363ae349248bad7761cb4`.

## Preproduction failures that were retained

Production was stopped twice after hostile review found programmer-generated
false-pass paths.

1. Commit `3af0a17` accepted an internally rehashed, structure-preserving
   subnormal Fourier-coefficient mutation because replay compared derived
   scalars within tolerance rather than reconstructing exact arrays. The repair
   regenerates all four fixtures from the strict config and all 22 terminals
   from those regenerated fixtures, then compares ordered names, shapes,
   little-endian dtype, C layout, and every coefficient byte before semantic
   replay.
2. Commit `f2b7ced` did not require the numerical bootstrap to precede NumPy
   import and did not reject an existing or symlinked canonical bytecode prefix
   during replay. The repair now fails closed on those states, captured or live
   thread drift, bytecode or prefix drift, and Python, NumPy, Pydantic, or
   project-version drift. A fresh-process control exercises the real package
   import without test substitution.

After the second repair, two independent hostile reviews returned `GO` on the
exact clean production commit. The full Gate 8A suite passed independently as
`119 passed` in each review. The implementation worker and root also obtained
independent `119 passed` runs, with adjacent G1/core tests, strict mypy, Ruff,
and formatting clean.

## One-shot invocation

The following command was invoked exactly once from
`/tmp/ns-g2-gate8a-impl`:

```text
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=/tmp/ns-persistence-g2-gate8a-v3-pycache uv run python -m ns_persistence.experiments.g2_gradient_oracle --output-directory research/runs/g2-gradient-oracle-v3
```

The durable exclusive attempt marker was created before source snapshotting,
fixture construction, or numerical integration. The invocation completed
normally and published a strict report with status `passed`; the runner maps
that status to exit code zero. No second production invocation was made.

Production began at `2026-09-03T04:23:31.608866Z`. Its report records Python
`3.14.3`, NumPy `2.4.3`, Pydantic `2.12.5`, project version `0.1.0`, one worker,
and all four numerical thread limits equal to one.

## Immutable artifacts

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| `research/runs/g2-gradient-oracle-v3-attempt.json` | 1,319 | `a3c1916dee380a5a77d8b09c7ad5f0d5cf07ebc50482f14b6729fa3b67c6ecd5` |
| `g2-gradient-oracle-v3-config.json` | 2,390 | `85d9f374e1fbbc9a0c9f6acf58883a08c858aea2b3fbd07d6af347c2c7b01204` |
| `g2-gradient-oracle-v3-fixtures.npz` | 6,292,566 | `0906b5dd40ac4439405cd36f90280a590b6b591f14be4a52077a016384138edb` |
| `g2-gradient-oracle-v3-ledger.md` | 4,430 | `e13c4ae4c02cf8f8da4c5fddd4b940df57fa35fe30650081fe0c73e0263793a8` |
| `g2-gradient-oracle-v3-report.json` | 59,323 | `0afa426007c9f8ab823c81d53e43e23d2cb391387f041f5c69d1f7b077803e39` |
| `g2-gradient-oracle-v3-terminals.npz` | 34,609,252 | `0d4227e56b03e1f9a57bee407a9b4188adf89d96b44b463639818b925aa55081` |

The report's embedded payload SHA-256 is
`a941e36ed16a6ccdcfb4847cf096b0c6e0c19e1212ca96a8ff5731301f6849ec`.

## Scientific result

All 16 component verdicts and the aggregate verdict passed. Decisive values
include:

| Gate | Value |
|---|---:|
| Primary `epsilon=1e-4` centered derivative | `134.338137485841` |
| Tangent derivative | `134.33813741496942` |
| Primary relative derivative error | `5.275611241466044e-10` |
| Nonlinear state refinement order | `4.000591252764313` |
| Nonlinear tangent refinement order | `4.000076782964584` |
| JVP polarization relative error | `4.457241000650168e-16` |
| Maximum structural relative divergence | `2.219976801760531e-17` |
| Minimum structural gate margin | `9.899778002319823e-13` |
| Narrowest non-null modeled gate margin | `5.1471597739887685e-14` |

For the nonlinear terminal, the independently recomputed curl,
negative-Laplacian, and positive-Laplacian pairings are respectively
`134.33813741496942`, `134.33813741496954`, and
`-134.33813741496954`. The corresponding ratios are
`1.0000000000000009` and `-1.0000000000000009`, fixing the source sign and
rejecting the positive-Laplacian mutant.

## Independent post-production audit

Two independent auditors returned `PASS` without invoking production again.
They strictly reconstructed the report and payload digest, rehashed the marker
and all five checkpoint artifacts, checked all 34 source-closure entries
against both disk and `git show c5d3785:path`, verified all 14 immutable locks,
rebuilt both canonical archives, regenerated all 26 arrays exactly, regenerated
the 69-row ledger byte-for-byte, and independently reconstructed every
scientific gate and verdict. Fresh exact-environment replay returned `true`.
A second attempt-marker creation was rejected without changing its bytes.

Because this sealing commit updates `README.md`, which is one of the frozen
source-closure entries, every future exact replay must restore all 34 closure
files to their exact `c5d3785` bytes and separately materialize the six
retained production artifacts at their canonical paths. The resulting
worktree cannot be Git-clean at `c5d3785` because those artifacts postdate that
commit. The later README change records the result; it does not alter or
supersede the audited production source.

Fifteen in-tree `.pyc` paths created by the final test preflight approximately
28 seconds before production are recorded in both production Git-status
snapshots. The inherited protocol explicitly treats such visible in-tree
bytecode as non-authoritative. Production set a distinct alternate bytecode
prefix and disabled bytecode writes; that canonical alternate prefix was absent
and not a symlink before, during, and after production. The audit found no use
or creation of those in-tree files by the production process.

## Boundary and next gate

Gate 8A establishes only the frozen discrete tangent and terminal-enstrophy
directional derivative on two fixtures. The missing implications to any Clay
door include a validated optimizer, cutoff-uniform continuum control, a single
smooth trajectory with infinitely many cascade generations or a new global
continuation estimate, and a theorem closing the corresponding quantifiers.

Falsifier: any strict schema, source closure, runtime, marker, artifact hash,
exact coefficient, ledger, sign, numerical-margin, verdict, or retained-replay
discrepancy.

The next executable checkpoint is a new preregistered plan for the exact
reverse-stage discrete adjoint and the fixed-enstrophy projected-manifold
gradient check. No optimizer output may be inspected or used to tune that plan.

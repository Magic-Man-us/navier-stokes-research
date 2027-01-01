# G2 Gate 8A v2 production evidence invalidation

## Decision

Gate 8A v2 is **invalid as scientific evidence**. Its one authorized production
command ran once and returned exit code `1`, but the resulting `FAILED` verdict
was caused entirely by a programmer error in the structural diagnostic. It is
not evidence that the discrete tangent, its terminal-enstrophy derivative, or
the Navier--Stokes solver failed.

Classification: `infrastructure_invalid`. Scientific conclusion: none.

The five production artifacts are retained byte-for-byte. They remain useful
as an auditable witness that the preregistration, hostile review, and tests
missed a formula transcription and a human-ledger completeness defect. They
must never be relabeled as a scientific Gate 8A result.

This record is E2 calibration work with `Clay door = none`.

## Frozen execution

The reviewed source revision was
`1f714836de5fa5869dcd694cf16410128aba13a8`. The effective v2 plan was
`private-plans/g2-gradient-oracle-gate-v2.md`, SHA-256
`9887ae62e92d568b28f0f7c29531f20ab763703a787884d6fb04d3fbeee628a2`.

The exact command was executed once, with no retry:

```text
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=/tmp/ns-persistence-g2-gate8a-pycache uv run python -m ns_persistence.experiments.g2_gradient_oracle --output-directory research/runs/g2-gradient-oracle
```

It returned exit code `1` and produced exactly these artifacts:

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| `g2-gradient-oracle-config.json` | 2,387 | `3f43c6049a7fff431939441ed1a6678917e2d1b828608db88dc07cbf4c0c36f4` |
| `g2-gradient-oracle-fixtures.npz` | 6,292,566 | `0906b5dd40ac4439405cd36f90280a590b6b591f14be4a52077a016384138edb` |
| `g2-gradient-oracle-ledger.md` | 1,383 | `c436dbe0b71eae9f9103924937643fd6b23b6b615f91dce8f50b088e1ec3c3f4` |
| `g2-gradient-oracle-report.json` | 43,966 | `b8ef1c1a286cb5cfb1545241934ba0fad9f7564a6fc95ec3a6c96fa4d6aa33b9` |
| `g2-gradient-oracle-terminals.npz` | 34,609,252 | `0d4227e56b03e1f9a57bee407a9b4188adf89d96b44b463639818b925aa55081` |

The report's embedded payload SHA-256 is
`d88122811c7aad332e279dace82464f75ad08e04c65c83bb3d5018315703f6d1`.

## What remained intact

Independent post-production replay established all of the following:

1. The report strict-loads through the v2 Pydantic schema.
2. The payload digest and all four support-artifact hashes reconstruct.
3. The exact twenty-four-path source closure and Git revision reconstruct.
4. The fixture and terminal archives retain their canonical member names,
   order, shapes, dtypes, bytes, and SHA-256 digests.
5. A fresh in-memory integration of the midpoint shear schedule reproduced its
   retained state and tangent fields byte-for-byte and did not mutate either
   input field.
6. Retained-artifact replay passes under the exact recorded single-thread
   environment. Running the semantic comparison under a different ambient
   BLAS thread environment can change tiny floating diagnostics, so the
   recorded environment is mandatory for replay.

These checks rule out artifact corruption, a successful retry or overwrite,
state mutation in the reproduced midpoint integration, aliasing as the cause of
the implicated coefficients, and an omitted terminal projection. They do not
repair the diagnostic definition.

## Root cause

The frozen v1 definition, inherited unchanged by v2, was

```text
div_rel(q) = ||k dot q_hat||_2 / max(|| |k| q_hat||_2, 1e-30),
```

where the denominator includes every velocity component. The implementation
instead evaluated

```text
||k dot q_hat||_2 / max(||(k_1 q_1, k_2 q_2, k_3 q_3)||_2, 1e-30).
```

For the transverse shear, the order-one coefficients are
`q_1(0,+/-1,0)` while `k_1=0`. The implemented denominator therefore discarded
the physical shear and collapsed to roundoff. At the middle timestep schedule,
one Hermitian longitudinal roundoff pair at `(0,+/-2,0)` supplied the entire
numerator.

| Retained member | Numerator | Wrong denominator before floor | Frozen denominator | Reported ratio | Correct ratio |
|---|---:|---:|---:|---:|---:|
| `shear_state_dt_2p5e_4` | `2.6739629031269816e-35` | `2.6739629031269816e-35` | `4.407941465489395` | `2.6739629031269814e-5` | `6.066239590661405e-36` |
| `shear_tangent_dt_2p5e_4` | `5.347925806253963e-35` | `5.347925806253963e-35` | `4.407941465489395` | `5.347925806253963e-5` | `1.213247918132281e-35` |

The exact factor two is expected: on this shear the computed tangent leakage
satisfies `DN(u)[u] = 2 N(u)` at the implicated coefficient. The two correct
ratios pass the unchanged `1e-12` structural tolerance by more than twenty
orders of magnitude. No threshold or tolerance change is justified.

Every other scientific gate passed, including all exact-shear state and tangent
errors, the nonlinear JVP checks, signed finite differences, the shear
derivative identity, curl versus `-Delta`, and rejection of the printed
`+Delta` sign. The two misnormalized structural rows were the only causes of
the aggregate `FAILED` verdict.

## Why this is an infrastructure failure

The v2 plan explicitly classifies a programmer or formula failure as
infrastructure and forbids it from emitting a scientific verdict. The process
mechanically mapped report status `failed` to exit code `1`, but that status was
semantically misclassified because it came from a nonconforming implementation
of the preregistered ratio.

The human-readable ledger is independently incomplete. Its writer omitted all
structural rows, the nonlinear-JVP rows, the sixteen verdict components, the
aggregate `verdict.passed` field, and the separate top-level report status.
Consequently the ledger contains no `false` row even though the report says
`failed`. This violates v2 Task 8's requirement that the report and ledger
agree.

## Test and review gap

The pre-production suite did not exercise the evidence path that failed:

1. The exact-shear test ran only the finest schedule and did not pass the real
   terminal fields through structural-evidence construction.
2. Some neighboring tests copied the same incorrect denominator, so they could
   only confirm the transcription rather than the registered mathematics.
3. Retained-replay tests used all-zero terminal fixtures for the structural
   path.
4. The orchestration test mocked terminal and scientific-evidence builders.
5. No test reconciled every report verdict component and aggregate status with
   the rendered human ledger.

The source/math review checked the projector and identity signs but did not
diff the implemented denominator against the frozen formula. The evidence
review checked hashes, categorical bytes, and replay but did not require the
ledger to enumerate the complete verdict. Both reviews were therefore
insufficient even though their narrower checks were real.

## Effect on the earlier G1 pass

The same denominator transcription appears in the shared G1 diagnostic. It is
conservative for a pass. For every Fourier velocity field,

```text
||(k_1 q_1,k_2 q_2,k_3 q_3)||_2 <= || |k| q||_2.
```

Taking the maximum with the same positive floor preserves that ordering, so
the recorded ratio is greater than or equal to the frozen ratio. Every retained
G1 sample passed the stricter, inflated quantity. Therefore this defect cannot
turn the G1 divergence subgate from pass to fail. The mislabeled scalar values
still require a durable corrected replay, but the logical G1 pass is not
reversed by this formula correction.

The retained report gives the following rigorous upper bounds for the maximum
corrected ratio in each run. These are not recomputed corrected maxima; they are
the recorded maxima of the larger implemented ratio.

| Run | Corrected maximum is at most |
|---|---:|
| `g1-tg-n128-h` | `5.6755118257072979e-17` |
| `g1-tg-n64-h` | `6.7305768987149351e-17` |
| `g1-tg-n64-h2` | `6.3483028922184344e-17` |
| `g1-tg-n64-h4` | `6.3450664981128627e-17` |
| `g1-inviscid-h` | `2.3834571337241589e-19` |
| `g1-inviscid-h2` | `2.3836589524468837e-19` |
| `g1-inviscid-h4` | `2.3232117327916013e-19` |

All seven bounds are far below the frozen `1e-12` ceiling. The wrong formula
was already present at G1 production revision `66788ae`, so this is a
retrospective audit of the actual production implementation rather than a
later regression.

The G1 durability record has a separate limitation: only its config, ledger,
and report remain in this checkout. The seven retained-state NPZ files, their
seven metadata files, and three dirty-source inventories named by the report
are absent. Exact corrected maxima and full archive replay are therefore not
available and are not claimed. The retained file hashes are:

| G1 artifact | SHA-256 |
|---|---|
| config | `0b977b24a000d8b4560c63f08be604ac0a48125d214fe90451044fe88255de6f` |
| ledger | `c1223928ae28824a54ec5ec7fe5757af784b4b0c4dca41ddaee124a54ea35ee8` |
| report | `6fd46352953a7eadff7bfbd7855307360ba0defc4965506c5973779777a7dedf` |

The current strict report model also rejects the historical G1 JSON because
later model field-order changes alter payload serialization. Replaying G1 A2
requires its original source revision and the missing SHA-matching artifacts.
No file may be silently regenerated and called part of A2. A future need for
exact maxima or current-code replay requires a separately preregistered G1 A3.

## Disposition and v3 requirements

V2 is retired. Its source revision, plan, report, and archives remain immutable.
The production command must not be rerun and the v2 output path must never be
reused.

A separately preregistered v3 is required before another production attempt.
At minimum it must:

1. use the exact frozen denominator `|| |k| q_hat||_2` with every component;
2. retain the numerator norm and denominator norm as raw measurements and
   reconstruct the ratio, margin, and status through strict models;
3. preserve every v2 scientific schedule, threshold, radius, and epsilon;
4. use v3-only schema identities, run ID, output directory, pycache directory,
   provenance command, source closure, and runtime locks;
5. lock this invalidation record and all five v2 artifact hashes;
6. run every real shear schedule through structural evidence before production;
7. include sentinels that distinguish the two denominators on a nonzero
   transverse field and reject a reintroduced componentwise denominator;
8. render every structural, nonlinear-JVP, identity, derivative, refinement,
   sixteen-component verdict, aggregate `verdict.passed`, and top-level report
   status row in the ledger;
9. regenerate the expected ledger from the strict report during replay and
   require byte-exact equality and hash agreement;
10. correct the shared G1 diagnostic and retain the conservative
   no-verdict-change proof above without claiming unavailable exact maxima; and
11. receive fresh independent source/math and evidence/replay GO reviews on one
    immutable commit before its one authorized production execution.

## Falsifier

V3 is not authorized if a real terminal field from any frozen schedule can pass
tests without traversing the registered structural formula, if the two
denominators are not distinguished by an adversarial transverse fixture, if a
single report verdict/status mutation can leave the ledger byte-valid, or if
the corrected formula can change the earlier G1 pass classification. Exact G1
archive replay is not a v3 authorization condition because the required A2
artifacts are absent; claiming that replay occurred is itself a falsifier.

## Claim boundary

This invalidation proves only that the v2 aggregate failure was produced by a
diagnostic implementation error and that the retained fields satisfy the
registered divergence tolerance when evaluated with the registered formula.
It does not establish a Gate 8A pass until a frozen v3 implementation reproduces
all evidence end-to-end. It does not certify an optimizer, reproduce an
extreme-vortex scaling law, prove convergence to a continuum solution, provide
infinitely many cascade generations, or solve any Clay case.

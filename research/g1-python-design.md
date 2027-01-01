# G1 typed implementation design

Status: production attempt A2 passed the frozen G1 internal calibration; E2,
Clay door `none`.

Date: 2026-09-02.

## Boundary rule

Validate configuration once at ingress, keep Fourier arrays internal to the
numerical kernel, and serialize only typed scalar evidence plus hashes of raw
artifacts. All new domain data structures are strict frozen Pydantic v2 models.

## Semantic types

Add G1-specific aliases to `types.py` for:

- integration: nonnegative viscosity, final time, timestep, step count, saved
  prefix stride, step index, and physical time;
- diagnostics: helicity, palinstrophy, vortex stretching, kinetic-energy
  derivative, CFL number, Lu-Doering ratio, and shell fraction;
- evidence: budget residuals, quadrature values, refinement differences,
  observed order, wall time, run ID, artifact path, software version, and Git
  revision;
- enums: G1 run kind, refinement kind, quantity, run status, and dealias
  convention.

The existing strictly positive `Viscosity` alias remains unchanged.

## Pydantic model graph

1. `G1IntegrationConfig` owns run identity, kind, grid, nonnegative viscosity,
   fixed-step schedule, prefix stride, and tolerances. It validates
   `T=step_count*dt`, even Simpson prefixes, divisibility, positive viscosity
   for Taylor-Green, and zero viscosity for the inviscid oracle.
2. `G1CalibrationConfig` contains the frozen run schedule and gate thresholds.
   It is the JSON input boundary through `model_validate_json()`.
3. `G1DiagnosticSample` stores one accepted endpoint's scalar diagnostics. Its
   enclosing run ledger requires Lu-Doering data exactly for positive-viscosity
   samples.
4. `G1BalancePrefix` and `G1BalanceLedger` store Simpson integrals and normalized
   kinetic/enstrophy residuals at ordered even prefixes.
5. Temporal and spatial refinement rows form a discriminated
   `G1RefinementRow` union. Each variant requires only its defined quantities.
6. `G1ArtifactDigest` and `G1Provenance` store revision, runtime versions,
   commands, and sorted unique `(path,sha256)` artifacts.
7. `G1ComparisonRow` implements only the G1-specific comparison schema. It does
   not fabricate optimizer or `E(T)/E0^1.5` fields.
8. `G1GateVerdict` has one explicit Boolean per frozen gate and validates that
   `passed` equals their conjunction.
9. `G1RunLedger` and `G1CalibrationReport` cross-check run IDs, schedules,
   sample order, terminal samples, balances, comparisons, refinements, and
   provenance. Persistence uses `model_dump_json()` and strict replay uses
   `model_validate_json(...,strict=True)`.

## Integrator

The implementation uses a fixed-step integrating-factor RK4 object that receives one
validated G1 config, precomputes half/full heat factors, projects every stage
and terminal state, and calls only `SpectralOperators.nonlinear_hat`. The
inviscid limit reduces to classical RK4.

A private semilinear RK4 kernel with injected projection and nonlinear
callables is allowed only to test fourth-order convergence against an exact
nonlinear scalar solution. The public Navier-Stokes path always uses
`SpectralOperators` and the strict existing mask.

## Red-green order

Task 3:

1. viscous/inviscid config acceptance and kind-viscosity rejection;
2. integral schedule, even-prefix, strict-type, and extra-field rejection;
3. report lossless round trip and ordered sample/balance cross-checks;
4. discriminated refinement rejection;
5. explicit verdict conjunction and artifact uniqueness/hash validation.

Task 4:

1. exact heat-mode decay;
2. fourth-order semilinear convergence;
3. projection at every stage;
4. Hermitian/divergence preservation and exact cutoff sentinel;
5. exact sample indices;
6. the frozen inviscid energy/helicity order-or-floor rule.

Task 5:

1. exact Taylor-Green `K=pi^3`, `E=3pi^3`, and zero helicity;
2. `dK/dt=-2 nu E`;
3. independent Fourier-RHS versus physical `S-nu P` identity;
4. exact Lu-Doering convention and inviscid absence;
5. Simpson exactness for cubic endpoint data at every even prefix;
6. heat-mode integrated budgets and sign/factor mutation sentinels;
7. initial-shell fraction detection after mode generation.

Each cycle begins with one behaviorally failing test, makes the smallest code
change, and reruns focused pytest, Ruff, strict mypy, and adjacent spectral and
diagnostic tests.

## Truth boundary

Completing this design can establish a typed and internally calibrated periodic
solver at evidence level E2. It cannot establish convergence to a singular
continuum solution, infinitely many cascade generations, or any Clay case.

## Implemented evidence pipeline

The runner now has these additional frozen boundaries:

1. Every accepted endpoint has a scalar diagnostic sample. Only step zero and
   accepted even prefixes retain the full strict-mask Fourier coefficients.
2. Each run streams a deterministic ZIP64 `.npz`: fixed member timestamps,
   uncompressed little-endian arrays, explicit retained mode numbers, explicit
   saved step indices, and one member per retained state. The runner never
   accumulates a trajectory in memory.
3. Every retained state is replayed from the published archive. The verifier
   derives the stride and member schedule from the frozen run config, requires
   the exact NPZ/JSON artifact roles, reconstructs the strict-mask field, and
   recomputes the corresponding scalar diagnostic sample. Archive metadata
   cannot weaken the retention schedule. Exact member order, mode numbers,
   indices, shapes, dtypes, artifact roles, and worker-close SHA-256 digests
   protect the bytes before any tolerant replay. Recomputed floating-point diagnostics use a frozen, quantity-specific
   physical scale and relative tolerance `1e-12`; replay also preserves each
   directly applicable pointwise gate classification and fails closed inside
   its threshold uncertainty. Energy and helicity in the inviscid oracle use
   the tighter `32 eps_machine` replay uncertainty required by its
   `256 eps_machine` invariant floor. A separate verdict gate rejects uncertain
   budget, refinement, peak-ordering, growth, transfer, and invariant
   classifications. Stage CFL is labeled `recorded_not_recomputed` because an
   accepted-state archive does not contain the four RK stage fields.
4. Per-run evidence is written into a same-filesystem staging directory. An
   existing destination is rejected, files and directories are synced, and a
   completed or controlled numerical-failure archive is atomically renamed.
5. Nonfinite RK stages and CFL violations are scientific aborts. Schema,
   programmer, worker, Git, hashing, and I/O failures are infrastructure
   failures and cannot produce a scientific report.
6. Terminal and invariant refinement scales are reconstructed from all three
   runs. A report cannot inflate a scale to manufacture an absolute or
   roundoff-floor pass.
7. Seven independent runs use at most seven spawned workers with numerical
   library thread counts fixed to one before NumPy loads. Production fails fast
   if any startup or live thread variable differs. Provenance distinguishes
   requested from effective workers and records the environment-prefixed exact
   invocation. The parent restores canonical order before building comparisons
   and refinements.
8. Git revision, branch, tags, every non-ephemeral dirty path, every dirty-file
   hash, every run artifact, the frozen config, and the Markdown run ledger are
   recorded. The checkout must remain byte-identical throughout execution.
9. The report, run ledgers, raw archives, config, ledger, and dirty-source
   provenance are verified entirely inside a checkpoint staging directory.
   Only then is the checkpoint renamed and its parent synced; a parent-sync
   failure rolls the rename back. CLI status is `0` only for a full scientific
   pass, `1` for a sealed scientific failure, and `2` for infrastructure
   failure.

Focused verification at this checkpoint:

```text
G1 runner/schema tests: 36 passed
G1 plus integrator/spectral/diagnostic tests: 81 passed
strict mypy: 386 source files, no issues
Ruff lint and changed-file format checks: clean
```

The repository-wide Ruff format check remains historically non-clean across
58 files, including retained source snapshots and certification modules that
are outside this change. The owned G1 files are formatted and checked
separately. Production attempt A2 subsequently produced the seven-run report
and passed strict replay.

Three independent pre-production reviews returned GO on the final replay
repair. The last review first found a mismatch between the helicity comparator
scale and aggregate invariant margin, supplied a concrete gate-flipping
counterexample, and then confirmed that the corrected invariant-scale replay
and endpoint-specific bounds reject it. These are execution reviews, not a G1
scientific verdict.

## Production attempt A1: infrastructure failure

Attempt A1 ran commit `51965cd` with seven workers. All seven integrations
completed and each worker-local archive replay passed. The retained archives
were approximately 84 GiB in total: 6.1, 12.2, 24.4, and 47.2 GB for the four
viscous runs, plus the three small inviscid archives. Before any report or
scientific verdict was published, the parent process rejected the first
cross-process replay with:

```text
RuntimeError: G1 archive diagnostic replay drifted from run ledger
```

The CLI returned infrastructure status `2`, the atomic staging directory was
cleaned, and no `research/runs/g1-taylor-green-calibration` checkpoint exists.
Therefore A1 is neither a G1 pass nor a G1 scientific failure.

Three independent reproductions isolated the cause. NumPy loaded in the parent
before `execute_g1_runs` set the thread environment, so the parent retained its
existing OpenBLAS reduction order while spawned workers initialized with one
thread. Recomputing the same archived `complex128` state then changed ordinary
diagnostics by a few ULPs and cancellation quantities such as near-zero
helicity by tiny absolute values. The NPZ, pickle, and JSON round trips were
exact; exact Pydantic equality was the incorrect semantic contract.

The repaired gate separates byte and semantic integrity. It retains exact
archive structure and SHA-256 checks, requires all four numerical thread limits
at process startup, derives replay time from `step*dt`, and compares only the
diagnostics actually recomputable from an accepted state. Regressions cover a
real spawned-worker/parent boundary, several-ULP acceptance, `1e-8` semantic
drift rejection, significant near-zero helicity drift, threshold crossing,
subtolerance state corruption through the worker-close digest, aggregate
growth-margin rejection, and the explicit non-replayability of stage CFL. A new
production run was therefore mandatory.

## Production attempt A2: passed internal calibration

A2 ran the repaired source at revision
`66788ae62a1f54bc0eb5627fc2e4a458429ed564` with seven single-threaded
workers. The exact invocation is retained in report provenance. The atomic
checkpoint contains all seven ledgers, 20 hashed artifacts, the canonical
report, and approximately 84 GiB of local raw state archives.

Every frozen verdict field is true. The main `128^3` run has
`E(0)=93.01883004089945`, an interior saved-state peak
`E=160.92770202752837` at `t=4.885`, growth ratio
`1.7300551077321664`, and peak off-shell fraction
`0.8182032596351546`. The worst CFL is `0.050929581789406514`; the worst
relative divergence and derivative-identity mismatch are
`6.730576898714935e-17` and `2.7108587738347345e-14`. The worst kinetic and
enstrophy prefix-budget residuals are `3.3057041203224e-12` and
`5.1021044435362204e-12`. The maximum Lu-Doering ratio is
`4.891668369382795e-10`.

The report-file SHA-256 is
`6fd46352953a7eadff7bfbd7855307360ba0defc4965506c5973779777a7dedf`; the
embedded payload SHA-256 is
`920fb4697377d45cf0fabad97a34d76b5b0d13b31ec81824bf30f7131a68113a`.
Two independent post-publication audits reconstructed the strict Pydantic
report and ledger, rehashed all 20 artifacts, and replayed the decisive raw
states. One audit replayed all inviscid archives end to end and every `N=64`
terminal state; the other replayed 13 gate-critical states. Both returned GO.

Claim: internally calibrated periodic solver. Status: passed at E2. Clay door:
`none`. The observed growth passes the frozen `1.6` gate, not a factor-two
gate. Missing implications include cutoff-uniform continuum convergence,
infinitely many cascade generations on one smooth trajectory, and divergence
of a continuation-controlling norm.

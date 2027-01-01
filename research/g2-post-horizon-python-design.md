# G2 post-horizon implementation design

Status: design frozen before implementation and before any post-horizon
trajectory.

## Purpose

Implement a deterministic certificate for the preregistered post-horizon
peak/refinement experiment. The software decides only whether the two fixed
fields satisfy the frozen finite-dimensional gates. It does not search for a
better field, extend the horizon, define a cascade generation, or infer a
continuum solution.

## Architecture

Add a self-contained experiment module rather than generalizing the sealed
`g2_trajectory_depletion_diagnostics` certificate. The new module owns strict,
frozen Pydantic v2 models for:

- protocol, thresholds, scope, and truth boundary;
- source and transferred-field preflights;
- endpoint diagnostics and spectral tails;
- Simpson balance prefixes and complete balances;
- first-sign-change peak events and sampled analysis anchors;
- per-configuration between-field comparisons;
- temporal and spatial refinement rows;
- gate decision, attempt status, provenance, and complete result.

The output uses nested discriminated models. Each per-run execution envelope
is either `completed` or `failed_prefix`. A valid `failed_prefix` makes the
aggregate checkpoint `resolution_inconclusive`; it is not an infrastructure
failure and cannot be padded into an apparently completed trajectory. A
complete twelve-envelope aggregate may end as `scientific_passed`,
`scientific_failed`, or `resolution_inconclusive`. The outer attempt becomes
`infrastructure_invalid` only when preflight, process, filesystem,
serialization, atomic publication, or replay cannot produce or validate the
required aggregate. Nonfinite/stage-CFL/structure failures are retained as
valid failed prefixes.

All derived values and pass flags are reconstructed by validators. A coherent
scientific or resolution failure may serialize as a failed result. A forged
pass, changed protocol literal, missing hierarchy member, reordered role,
mutated derived value, or mismatched hash must fail validation.

## Data flow

The runner performs these operations in order:

1. verify the single-thread numerical environment;
2. regenerate and hash-check the sealed reconnaissance and fixed-field
   results;
3. replay the sealed trajectory diagnostic against that already reconstructed
   fixed execution and require its canonical result hash;
4. verify both old transfers and raw `N=48` preflights;
5. recover the exact once-projected `N=48` integration states;
6. construct and validate the complete frozen protocol;
7. transfer each projected state to `N=96` by signed modes;
8. verify embedded coefficients, zero new modes, structure, enstrophy, and
   hashes for both target states;
9. bind every `(role, configuration, initial-state hash)` manifest row;
10. pass the frozen disk/RSS/concurrency preflight;
11. only then start the first post-horizon integration;
12. build each trajectory, event, comparison, refinement ledger, and final
    conjunction in fixed canonical order.

Every hierarchy member integrates from `t=0`; no old terminal state is spliced
into a longer trajectory.

## Streaming and persistence

Each integration retains only the current Fourier state and the current RK
stages. Stage references are released before endpoint diagnostics allocate
velocity-gradient and strain arrays. Scalar endpoint rows are streamed to the
run ledger. Fourier states are written only at the fixed common analysis
lattice, with their content hashes recorded in the ledger. Canonical ordering
is by configuration, role, and time, independent of process completion order.

Artifact persistence belongs to a typed boundary service; Pydantic validators
perform no filesystem I/O. Each state artifact is raw little-endian
`complex128`, C-contiguous, with shape `(3,2*M_N+1,2*M_N+1,2*M_N+1)` and each
axis ordered by ascending signed mode. Each run writes to its own staging
directory and publishes by atomic rename only after its ledger and digest
manifest close. An aborted run preserves a separately named immutable prefix
bundle. The campaign requires at least 64 GiB free before launch, caps workers
at six, requires at least 64 GiB reported by `/proc/meminfo` `MemAvailable`,
and requires pre-spawn process-tree RSS at most 16 GiB. Each worker receives a
16-GiB address-space guard; aggregate process-tree RSS is capped at 96 GiB,
each worker at 12 monotonic hours, and the campaign at 24 monotonic hours.

A dense `96^3` three-component complex state is 42,467,328 bytes. The design is
bounded by a small fixed number of state-sized work arrays per process, not by
the number of timesteps. Parallel process execution is permitted only after
the fixed resource preflight; numerical libraries remain single-threaded.
The public replay checks manifests, reconstructs every common-lattice state,
and reintegrates all twelve runs to verify native-endpoint scalar ledgers.
The independent implementation separately recomputes both N96/h2 reference
trajectories and all derived arithmetic.

## Peak and refinement separation

Peak detection consumes only the fifth-field native endpoint series and uses
the preregistered first derivative-sign-change rule. It returns a Hermite event
estimate plus a noninterpolated common-lattice anchor. The corresponding
initial-field values are always evaluated at that already selected physical
anchor; they never participate in event selection.

Each observable is first computed inside one configuration. Spatial and
temporal differences are then computed from those complete rows, and combined
only by the frozen uncertainty formula. Contrasts and balance components are
refined as observables in their own right; rounded component uncertainties are
not added after the fact.

## Test strategy

The red test is introduced only after a minimal importable module boundary
exists; it must fail a behavioral assertion for a missing protocol rule, not
fail test collection. The implemented suite then proves:

- the old result JSON and its 30-test suite are unchanged;
- generic `N=48` samples reproduce every old primitive diagnostic;
- projected `N=48` to `N=96` transfer preserves common coefficients exactly
  and introduces exactly zero new-mode mass;
- every provenance or transfer mutation aborts before a long integration call;
- the protocol rejects a missing/reordered configuration or changed literal;
- cutoff masks include and exclude their exact boundary modes correctly;
- terminal peaks, plateaus, wrong sign brackets, nonpersistent signs, late
  peaks, and ambiguous Hermite roots fail deterministically;
- primitive, balance, tail, event, refinement, and derived-field tampering
  cannot manufacture a pass;
- coherent failures retain their actual failed status;
- in-process and fresh-process JSON are byte deterministic;
- no state-history array, rejected evaluator import, or unapproved adaptive
  branch enters the module.

After focused tests, run the old 30-test suite, the adjacent reconnaissance and
solver suites, Ruff, strict mypy, both Python scanners on touched files, and
`git diff --check`.

## Scientific ceiling

Passing produces at most E2 resolution-stable spectral evidence for two fixed
smooth trigonometric data over one finite interval. It does not prove a
continuous maximum, a causal pressure mechanism, a cascade generation,
cutoff-uniform convergence, singularity formation, regularity, or any Clay
case. `eta`, `tau`, and `sigma` remain undefined after this checkpoint.

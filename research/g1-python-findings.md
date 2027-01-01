# G1 Python and Pydantic findings

Status: reconnaissance reconciled to implementation; production attempt A2
passed G1 internal calibration at E2, Clay door `none`.

Date: 2026-09-02.

## Scope

This inventory covers the typed boundary and numerical kernel needed for the
G1 internal Taylor-Green identity/refinement calibration. It does not review or
repair the historical certification modules.

Commands:

```text
uv run --script skills/python-engineer/scripts/python_scanner.py \
  <repo>/src/ns_persistence --output /tmp/g1-python-inventory.json
uv run --script skills/python-engineer/scripts/pydantic_scanner.py \
  <repo>/src/ns_persistence --output /tmp/g1-pydantic-inventory.json
```

The focused Python scan parsed 118 files and reported 431 review prompts for
possibly incomplete annotations, with no parse errors. The focused Pydantic
scan found 1,275 models, 10,713 fields, 568 boundary calls, 32 review prompts,
and no parse errors. None of its Pydantic prompts was in `types.py`, `models.py`,
`spectral.py`, or `diagnostics.py`. Existing annotation prompts in `models.py`
and `spectral.py` are outside G1 unless the corresponding function is changed;
the implementation will not annotate unrelated code.

## Current reusable assets

- `SpectralOperators` uses the required strict componentwise mask
  `abs(k_i)<N/3`, projects before and after the rotational nonlinearity, and
  supplies normalized forward/inverse transforms.
- The adversarial `N=24` cutoff test and the projection/energy-skew tests are
  already deterministic and pass.
- The existing minimal connected rank-three helical network is a suitable
  nontrivial inviscid energy/helicity fixture. Its field construction is
  independent of viscosity.
- `diagnostics.py` already contains critical-efficiency computations, but its
  enstrophy derivative is RHS-based. It cannot also serve as the independent
  physical-space side of the G1 identity gate.
- No time integrator or complete G1 report model existed at the baseline.

Focused baseline:

```text
tests/test_spectral.py tests/test_diagnostics.py: 10 passed
```

## Load-bearing compatibility findings

1. `Viscosity` and `SpectralRunConfig` require a strictly positive value. The
   frozen G1 inviscid oracle requires `nu=0`. Broadening either existing type
   would silently change schemas used by mode-network and viability work.
   G1 therefore uses `G1IntegrationConfig`, a validated specialization of
   `SpectralRunConfig` that overrides only its viscosity field with the
   additive nonnegative alias. `SpectralOperators` keeps its original
   `SpectralRunConfig` contract, so unrelated consumers do not acquire a union
   type. A full strict-mypy run caught and forced this hierarchy correction.
2. The integrating-factor step must call `nonlinear_hat`, not `rhs_hat`.
   `rhs_hat` already adds viscosity, which would double-count dissipation.
3. Pydantic belongs at JSON/config/report boundaries, not around NumPy arrays in
   the RK4 hot loop. Full fields remain NumPy arrays; retained arrays are `.npz`
   artifacts referenced by typed paths and SHA-256 digests.
4. Composite-Simpson evidence requires scalar diagnostics at every accepted
   endpoint even though full trajectory states are retained only every two
   steps.
5. A direct `dE/dt` check must independently compute physical-space vortex
   stretching and palinstrophy. Reusing the RHS-based critical-efficiency
   diagnostic on both sides would be circular.
6. The active environment is Python 3.14.3 while the project contract is
   Python 3.12 or newer. Verification must retain the exact interpreter and
   dependency versions in provenance.

## Evidence boundary

These findings determine implementation structure only. They prove no solver
accuracy, G1 pass, trajectory property, or Clay implication.

## Post-implementation scanner reconciliation

The prescribed scanners were rerun on the whole repository after the G1
replay repair. Both parsed all 428 Python files with zero parse errors.

- The general scanner emitted 878 review prompts: 875 annotation prompts and
  three broad-exception prompts. Ruff and strict mypy independently confirm
  the G1 callables are fully annotated. Two broad catches belong to G1: one is
  the atomic-staging cleanup boundary that always re-raises; the other is the
  CLI translation boundary that maps infrastructure failures to exit code 2.
  Neither catches `BaseException`, so interruption semantics are preserved.
- The Pydantic scanner emitted 217 review prompts across the historical tree.
  Eleven are G1 required-nullable fields. They are deliberate evidence: run
  kind and execution state decide whether a field must be explicitly null or
  non-null, and omission must fail. Their enclosing model validators enforce
  those conditional contracts.
- No G1 use of `model_construct`, v1 Pydantic APIs, in-function `TypeAdapter`,
  or unvalidated report deserialization was found.

Hostile runner review found and closed a metadata-trust exploit: a valid
stride-two archive could previously be thinned and relabeled as stride four.
The archive verifier now derives the schedule from the frozen run config,
requires the exact NPZ artifact role and retained-mode count, and has separate
regressions for state thinning and NPZ/JSON role relabeling.

The isolated Pydantic scanner initially failed because the sandbox blocked its
PyPI dependency resolution. It was rerun with the explicitly approved narrow
scanner command and completed successfully. Scanner output is retained in
`/tmp/g1-python-inventory-replay-final.json` and
`/tmp/g1-pydantic-inventory-replay-final.json`; those temporary review artifacts are
not scientific evidence and are not part of the checkpoint.

## A1 replay failure and corrected boundary

The first full seven-run execution reached worker-local completion but failed
before publication when the parent demanded exact equality from recomputed
floating-point diagnostic models. NumPy had initialized the parent before the
runner set OpenBLAS, OMP, MKL, and NumExpr thread counts; spawned workers loaded
under the later one-thread environment. Different valid reduction orders moved
several diagnostics by a few ULPs. The raw `complex128` states and serialization
round trips did not drift.

Exact model equality is now rejected as the archive's scientific replay
contract. Exact structure and worker-close SHA-256 bind the state bytes before
the parent performs tolerant replay or establishes provenance. Semantic replay
uses frozen physical scales and relative tolerance `1e-12`, requires gate-side
classification stability, and fails closed at a threshold margin. Physical
time is derived from the step schedule. Stage CFL remains ledger evidence only
and is explicitly marked `recorded_not_recomputed`, because its four RK stages
are not present in the accepted-state archive. Production additionally refuses
to start unless all numerical thread variables were one before NumPy import.
Inviscid kinetic energy and helicity use a tighter `32 eps_machine` replay
uncertainty so their `256 eps_machine` floor remains distinguishable. Inviscid
helicity is normalized by its frozen nonzero initial invariant, not by the
looser Cauchy bound. The final verdict propagates the comparator's exact
`r/(1-r)` endpoint bounds through each invariant defect, its floor, and the two
observed-order ratios; it separately rejects margins that could change any
budget, refinement, peak, growth, transfer, or invariant classification.

The final hostile review reproduced a concrete helicity gate flip against the
intermediate repair. That counterexample is now rejected by replay, and three
independent reviews returned GO for one full production rerun. This is not a G1
pass in advance of the run.

Attempt A1 produced no report and no G1 verdict. The automatic cleanup of its
unpublished staging data was correct: the source must change to repair the
verifier, so those raw files cannot become evidence for the repaired revision.

## A2 production finding

The repaired revision `66788ae62a1f54bc0eb5627fc2e4a458429ed564`
completed the seven-run frozen schedule and atomically published a passing
report. Two independent post-publication reviews verified the strict schema,
external config, Markdown ledger, source provenance, all 20 artifact hashes,
and decisive raw-state replays. The report-file SHA-256 is
`6fd46352953a7eadff7bfbd7855307360ba0defc4965506c5973779777a7dedf` and
the embedded payload SHA-256 is
`920fb4697377d45cf0fabad97a34d76b5b0d13b31ec81824bf30f7131a68113a`.

The finding is exactly an E2 internal solver calibration. The main enstrophy
growth ratio is `1.7300551077321664`, which passes the frozen `1.6` gate and
does not pass a factor-two gate. No continuum convergence, trajectory
singularity, or Clay conclusion follows.

# G2 Packet 2B Amendment 3: frozen-environment command correction

Status: frozen command-contract correction; exact corrected runs authorized

Date: 2026-09-05

## Binding inputs

This narrow amendment binds:

- frozen Packet 2B implementation repair SHA-256
  `5117cce3608ab26bbddf55ca0d9c041a2234f2af11f3f128347282945606938b`;
- repository base commit `a111600`;
- proposed R1 `src/ns_persistence/types.py` SHA-256
  `27a7956ab05cac47202dec1017d73dc10095e869451b9f5fb2eeefa6c2e8c5ef`;
- unchanged `src/ns_persistence/g2_optimizer_models.py` SHA-256
  `3ec9cc065c6f26fa029fd40e249f9c26f243c33769a28866f9cd00be7c12fc4c`;
- proposed R1 `src/ns_persistence/g2_optimizer_evaluator.py` SHA-256
  `67125c432bbaa3cb692cf73fad224d556dcea9551eecd2f485dfa280891df8da`;
  and
- proposed R1 `tests/test_g2_optimizer_evaluator.py` SHA-256
  `e893c891e2eed9bf9cba1603d4cb704339c0a029c55b3029d034693de5473b61`.

The frozen repair's verification commands at lines 569 and 575 omit the five
environment values which that same test module requires before its module-
autouse early RSS coordinator may start. This amendment supersedes only those
two command invocations. It changes no requirement, test, fixture, source file,
scientific calculation, or other command.

## Exact reproduced failure

The root reviewer and both independent reviewers reproduced the unamended
focused command at frozen repair line 569 with:

```text
fixture setup raises RuntimeError: frozen one-thread environment
1 error, 92 deselected
```

The hostile reviewer separately reproduced the unamended science command at
frozen repair line 575 with:

```text
fixture setup raises RuntimeError: frozen one-thread environment
1 error, 149 deselected
```

The omitted five-value fixture precondition was independently identified as the
same cause of both setup failures. This record does not claim that the root and
both reviewers each ran the science command.

The failure occurs before any selected repair or science test executes. It is
therefore a command-contract defect, not evidence that an R1--R4 assertion
passed or failed.

As a diagnostic only, supplying all five exact environment values produced:

```text
focused R1--R4 selection: 65 passed, 92 deselected
science-compatibility selection: 8 passed, 149 deselected
```

Those two diagnostic results are not authority. They were obtained before this
amendment was independently accepted and frozen, and they do not authorize
Packet 2B, Packet 2C, Gate 8C, optimizer output, or a scientific claim.

## Frozen correction proposed for review

The fixture continues to verify, without setting, repairing, deleting, or
restoring, that these inherited values are exact strings equal to `"1"`:

```text
OMP_NUM_THREADS=1
OPENBLAS_NUM_THREADS=1
MKL_NUM_THREADS=1
NUMEXPR_NUM_THREADS=1
VECLIB_MAXIMUM_THREADS=1
```

The shell command, rather than the fixture, supplies them. This starts the
already-required early coordinator under the same frozen one-thread environment
used by the RSS protocol and prevents a non-RSS selection from failing during
module fixture setup for an omitted launcher precondition.

### Replacement for frozen repair line 569

```bash
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2b-implementation-repair-uv-cache uv run --no-sync pytest -q tests/test_g2_optimizer_evaluator.py -k 'one_shot or capability or registry_managed_alias or role_history or physical_overlap or retained_alias' --maxfail=1 --tb=short
```

### Replacement for frozen repair line 575

```bash
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2b-implementation-repair-uv-cache uv run --no-sync pytest -q tests/test_g2_optimizer_evaluator.py -k 'checkpointed_adjoint_matches_packet2_order_full_history_byte_for_byte or packet2_projection_order_retains_bounded_legacy_roundoff_diagnostic or checkpointed_adjoint_passes_formed_terminal_covector_directly_to_reversal or checkpointed_calibration_adjoint_satisfies_independent_pairing or checkpointed_objective_gradient_matches_centered_manifold_difference or underlying_numpy_fft_calls_equal_typed_state_evidence' --maxfail=1 --tb=short
```

For each command, the sole semantic delta from the frozen invocation is the
insertion of the five exact environment assignments between the existing
`PYTHONDONTWRITEBYTECODE=1` and `UV_CACHE_DIR=...` assignments. The pytest path,
selection expression, cache path, `--no-sync`, `--maxfail=1`, and traceback
setting remain exact.

## Preserved boundaries

This amendment does not alter:

- the module-autouse fixture or its fail-closed environment verification;
- the R1--R4 implementation or tests;
- either authoritative Amendment 2 RSS command;
- the early coordinator topology, process identities, IPC protocol, or cleanup;
- any RSS schedule, hidden-history size, threshold, baseline-first order, or
  scientific-equality requirement;
- any Repair 2A parity, transpose, finite-difference, transform-count,
  checkpoint, objective, or terminal-covector requirement;
- any owned implementation path or public API; or
- the rule that repository-wide RSS runs remain diagnostic unless separately
  authorized.

No production run, optimizer run, source-anchor run, or expensive RSS run is
authorized by this candidate document. Freezing the command correction would
authorize only the two exact corrected verification invocations above under
the already frozen repair review sequence.

## Reviewer gate

Before freezing this amendment, two independent read-only reviewers must:

1. verify the frozen repair, base commit, and four proposed R1 hashes above;
2. compare each replacement token-for-token with its frozen source line and
   confirm that only the five exact assignments were inserted;
3. verify that the fixture still inspects rather than mutates all five values;
4. verify that the Amendment 2 RSS commands, schedules, sizes, and thresholds
   are untouched; and
5. run the two corrected commands against the exact proposed R1 pins, requiring
   respectively `65 passed, 92 deselected` and
   `8 passed, 149 deselected`, with no setup error.

A review of prose alone is insufficient. Results from a different source/test
hash, a shell with repaired environment inside the fixture, or a broader pytest
selection do not satisfy this gate.

## Falsifier and ceiling

This amendment is falsified if either corrected command still raises the frozen
environment error; any of the five values is missing or differs from `"1"`;
the fixture sets or repairs a value; the two exact pinned selections do not
produce their recorded pass/deselection counts; any token other than the five
assignments changes; any RSS command, schedule, hidden-history size, threshold,
or launch-order rule changes; or any code, test, other document, or commit is
modified under this documentation-only packet.

Passing the amended commands would prove only that the exact focused R1--R4 and
science-compatibility selections execute under their required inherited
one-thread environment against the pinned proposed R1 candidate. It would not
by itself accept R1, Amendment 2, Packet 2B, Packet 2C, Gate 8C, optimizer
output, or any Navier--Stokes or Clay claim.

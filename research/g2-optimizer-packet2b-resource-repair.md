# G2 Packet 2B: live-storage and RSS repair

Status: frozen preregistration; implementation authorized

Date: 2026-09-05

Base commit: `661ef47`

This packet closes the resource-truth defects found after Repair 2A. It does
not authorize the optimizer, a resource-only Gate 8C benchmark, Gate 8C
production, or an `E0=50` source-anchor trajectory.

## Ownership and boundary

The implementation worker may modify only:

- `src/ns_persistence/types.py`;
- `src/ns_persistence/g2_optimizer_models.py`;
- `src/ns_persistence/g2_optimizer_evaluator.py`; and
- `tests/test_g2_optimizer_evaluator.py`.

It may not modify shared spectral/integrator code, Packet 1 geometry, sealed
Gate 8A/8B code or artifacts, this preregistration, or the audit/journal. It
must preserve Repair 2A's exact trajectory, objective, terminal covector,
transpose, finite-difference, transform-count, and parity outputs.

## Runtime allocation registry

A context-managed allocation registry is created only after the public call is
consumed. Capability registration occurs only after the registry exits with
zero internal entries. The registry owns strong token identities and records
for each live payload:

- semantic role;
- backing owner identity;
- exact address interval when addressable;
- exact byte length;
- whether it contributes to accepted-state history; and
- every temporary alias handle.

It must register, replace, release, and transfer accepted fields; register the
single comparison buffer; validate writer/read/compare aliases; assert an empty
segment history; derive high-water evidence; and release all retained backing
references on every exit. Integer `id()` values are not authority.

An accepted Fourier array is an owning, C-contiguous native little-endian
`<c16` ndarray with `base is None`, `OWNDATA`, exact shape `(3,N,N,N)`, and
exactly `field_bytes`. `np.memmap`, views into stacked or oversized bases,
noncontiguous/wrong-endian arrays, overlapping distinct accepted roles, and
undeclared caches fail. Address intervals use NumPy byte bounds. Writer views
must alias exactly one registered accepted field. Comparison views must alias
the one registered comparison bytearray. Aliases are deduplicated by backing
owner and span, and accumulated fragments fail.

Immutable output bytes are tracked by strong object identity and exact length.
A full-field `.tobytes()` or `bytes(memoryview(...))` history copy is not
permitted. Returned immutable snapshots may survive only after ownership is
explicitly transferred out of the registry.

Let `F=field_bytes` and `Q=comparison_chunk_bytes`. Caller-owned immutable
request snapshots are outside evaluator ownership; they remain bound through
the typed request and may never be relabeled as evaluator outputs or history.
The complete evaluator-owned taxonomy is:

| Call | Registry role | Backing | Maximum live bytes | Accepted-history contribution | Operation event | Release or transfer |
|---|---|---|---:|---|---|---|
| state | current accepted state | ndarray | `F` | yes | `accepted_state`, `M+1` replacements | release after terminal freeze |
| state | accepted-initial output | immutable bytes | `F` | no | non-event output transition | transfer only to `accepted_initial_state` |
| state | terminal output | immutable bytes | `F` | no | `terminal_state_snapshot` | transfer only to `terminal_state` |
| tangent | current accepted state | ndarray | `F` | yes | `accepted_state`, `M+1` replacements | release after terminal freeze |
| tangent | current tangent | ndarray | `F` | no; RSS role | non-event working transition | replace each step, then release |
| tangent | accepted-initial outputs | two immutable byte objects | `2F` | no | two non-event output transitions | one each to accepted state/tangent fields |
| tangent | terminal outputs | two immutable byte objects | `2F` | no | `terminal_state_snapshot`, `terminal_tangent_snapshot` | one each to terminal state/tangent fields |
| adjoint | forward current state | ndarray | `F` | yes | `accepted_state`, `M+1` replacements | release after terminal validation |
| adjoint | accepted-initial replay | ndarray | `F` | yes | `accepted_initial_replay` | release before first segment load |
| adjoint | reverse segment states | owning ndarrays | at most `(s+1)F` | yes | `checkpoint_load` and `regenerated_state` | release all at segment exit |
| adjoint | comparison buffer | bytearray | `Q` | yes | `comparison_chunk` | release after reversal |
| adjoint | current covector | ndarray | `F` | no; RSS role | non-event working transition | replace each reverse step, then release |
| adjoint | terminal-state reload buffer | owning ndarray | `F` | no | `terminal_state_snapshot` | release after output bytes register |
| adjoint | terminal-state output | immutable bytes | `F` | no | non-event output transition | transfer only to `terminal_state` |
| adjoint | terminal-covector output | immutable bytes | `F` | no | non-event output transition | transfer only to `terminal_covector` |
| adjoint | initial-covector output | immutable bytes | `F` | no | `initial_adjoint_covector_snapshot` | transfer only to `initial_covector` |
| adjoint | raw checkpoint files | regular files | `C*F` on disk | disk only | `raw_checkpoint_file`, `C` creations | delete before accepted result |

Opaque RK-stage and FFT temporaries remain named RSS-only roles under the
parent design. Every output transfer token binds by strong object identity,
exact bytes, byte length, and SHA-256 to exactly one named result field. Only
the transfer roles in this table are permitted, and extra or duplicated
transfers fail. A typed pending-output bundle retains those exact immutable
objects until the final result binds the same objects; this prevents arbitrary
history from being relabeled as output and hidden by the zero-entry check.
The terminal-state transition temporarily contains the reload ndarray and
immutable output simultaneously, so the registry records `2F` physical live
bytes even though the operation trace records one logical snapshot event. The
terminal-covector immutable output is formed and registered before the first
reverse replacement; its source ndarray is released as soon as it ceases to be
the current covector.

## Evaluator lifetime order

State-only and state-tangent calls register one current accepted state and
replace it at every accepted step. They must not retain the initial ndarray
only to construct a later result. Their returned immutable snapshots are
registered as output roles and transferred at return.

Checkpointed adjoint must:

1. register the forward current state and replace it at every forward step;
2. record a checkpoint allocation before its fallible raw write;
3. accept only a registered-state token at the raw checkpoint writer;
4. register and release the accepted-initial replay before first segment load;
5. register one reusable comparison bytearray;
6. register each loaded left endpoint before its fallible read and every
   regenerated accepted state;
7. release all segment tokens and delete `segment_states`, `left_state`,
   `regenerated`, `expected_terminal`, and recomputed/superseded temporaries at
   segment exit;
8. assert no prior segment history before the next load and before output
   snapshot creation;
9. register terminal-state immutable output bytes before releasing the reload
   ndarray, observing the temporary `2F` physical overlap without double-
   counting the single logical snapshot operation event;
10. release the comparison buffer and every internal field before authority;
    and
11. exit the registry before capability registration.

The scratch adapter is the outer resource context and the allocation registry
is inner. On success, the exact order is:

1. construct the typed pending-output bundle and complete scalar/storage
   evidence while both contexts remain open;
2. write and validate `adjoint-precleanup.json`;
3. delete every raw checkpoint and the manifest through the adapter, releasing
   each raw-file registry token only after its successful unlink and required
   directory `fsync`;
4. validate the exact transfer set, assert zero registry entries, and exit the
   registry;
5. write and validate `adjoint-result.json`, remove the precleanup record, and
   exit the scratch adapter; and
6. register the capability.

A registry leak, raw-cleanup failure, or registry-cleanup failure is therefore
caught while the scratch adapter remains open and can durably write the typed
operational failure record; no accepted capability follows it. On an earlier
deterministic, operational, or interruption failure, forensic raw files may
remain on disk, but registry backing references are released during unwinding
and no authority is returned. That failure release is not represented as the
successful zero-after-unlink gate. State and tangent calls have no scratch
lifecycle but must likewise exit a zero-entry registry before return.

Registry cleanup is a `finally` obligation for deterministic, operational,
cleanup, and interruption paths. A failure trace records allocations when the
payload enters a role, even if the following read or write fails.

## Independent evidence

Storage evidence is derived from registry high-water observations, never
`len(segment_states)`. It records:

```text
maximum_live_accepted_states <= s+1
maximum_live_comparison_buffers = 1
maximum_live_comparison_bytes = comparison_chunk_bytes
maximum_live_historical_bytes <=
    (s+1)*field_bytes + comparison_chunk_bytes
```

Successful validators reconstruct the formulas independently. A coherent
mutation of both a reported maximum and aggregate bytes must fail. A test-only
barrier fires after the complete manifest and all checkpoints are durable and
validated, but before reversal and cleanup. At that exact point, tests use
their own retained directory descriptor, independent expected `state-*.c16`
names, `openat`/`fstat`, and regular-file checks to require exactly `C` raw
checkpoint files and total raw bytes `C*F`. They do not sum manifest or result
JSON, use result storage evidence, or treat the production inventory as their
oracle.

Registry attacks cover exact owned arrays, stacked slices, oversized bases,
noncontiguous arrays, wrong endian, memmap, overlapping roles, a full-field or
second comparison buffer, copied/sliced writer data, accumulated memoryview
fragments, role relabeling, and every allocation-count `+1/-1` mutant.

Lifetime tests collect external weak references to every registry-observed
evaluator-owned or history-capable ndarray. Opaque RK/FFT temporaries remain an
RSS obligation. After success, forced collection must leave no internal array
alive. After propagated failure, the caller first releases the exception,
`ExceptionInfo`, and traceback, then forces collection and applies the same
gate; traceback frames are not mistaken for evaluator retention. Immutable
bytes are checked through zero registry cardinality and exact one-to-one
transfer/result binding because they cannot be weak-referenced. The evaluator
context and scratch adapter retain no full field. Repeated calls test
accumulation.

## Fresh-process N=24 oracle

Use the already frozen dense state, tangent, and probe seeds and these exact
registered schedules:

| M | s | C | checkpoint disk bytes | historical ceiling bytes | hidden history H bytes | RSS threshold KiB |
|---:|---:|---:|---:|---:|---:|---:|
| 16 | 4 | 5 | 3,317,760 | 3,649,536 | 11,280,384 | 5,508 |
| 64 | 8 | 9 | 5,971,968 | 6,303,744 | 43,130,880 | 21,060 |
| 144 | 12 | 13 | 8,626,176 | 8,957,952 | 96,215,040 | 46,980 |

Each baseline and mutant runs in a fresh Python interpreter via multiprocessing
`spawn`, never `fork`, with BLAS/OpenMP thread limits set before child start, a
unique scratch directory, identical fixture construction, and identical
synchronization points. Pairs run serially.

Only a mutant child allocates and page-touches
`H=(M+1)*field_bytes`; its paired baseline allocates no sentinel. The three
exact mutant representations are:

- one owning C-contiguous `<c16` stacked ndarray of shape
  `(M+1,3,N,N,N)`;
- one immutable `bytes` object of exact length `H`; and
- one ordered Python container of `M+1` independent owning C-contiguous
  `<c16` field arrays of shape `(3,N,N,N)`, totaling exactly `H`.

The mutant retains the exact owner or container and every member across an
in-call registry barrier and after evaluation, checking their identities,
lengths, and presence at every barrier. Immediately before the final RSS
sample, the stacked and immutable variants recompute SHA-256 by streaming one
memoryview. The cache variant page-touches every owner and recomputes one
SHA-256 by streaming member memoryviews in frozen index order. Each must match
its original digest without concatenation or another full-history copy. Then
require:

```text
mutant_ru_maxrss - baseline_ru_maxrss >= floor(H/(2*1024)) KiB.
```

The detector matrix is fixed: the registry rejects internal accepted-state
representations and aliases, weak references catch retained ndarray/cache
lifetimes, RSS independently catches deliberately unregistered stacked-array,
immutable-bytes, and Python-cache histories, and descriptor inventory catches
undeclared raw checkpoint siblings. Memoryview and memmap variants are direct
registry attacks; a disk sibling is never required to move RSS. Every one of
the three unregistered in-memory history variants gets its own baseline/mutant
fresh-process pair. Linux,
`/proc`, page-size discovery, and KiB `ru_maxrss` semantics are mandatory;
unsupported infrastructure is a failure, not a skip. `tracemalloc` is not the
NumPy memory oracle.

Each pair uses byte-identical input and configuration and must return exact
matching small evidence for terminal-state, `z_T`, `z_0`, objective binary64
bits, every reverse digest, every accepted-checkpoint digest, and transform and
step counts. Scratch-bound payload/envelope/file hashes are excluded because
paths differ. The RSS sample occurs before IPC/report construction. A child
returns only scalar and digest evidence after that sample and never serializes
result field bytes through multiprocessing. Thus a mutant cannot pass by
skipping work or by creating only a transient IPC peak.

## Red-green and verification

Every mutant must first fail an assertion against a live public or registry
boundary, never import or collection. Independently derive `field_bytes`,
checkpoint count, disk bytes, ceilings, allocation counts, and RSS thresholds
inside tests rather than importing the evaluator's formulas.

Required verification is the complete evaluator module, Packet 1 optimizer
tests, adjacent spectral/time-integration tests, Ruff, format check, strict
mypy, `git diff --check`, Python/Pydantic scanners, and the forbidden-source
search. Fresh-process storage tests run serially under the frozen environment.

## Falsifier and ceiling

Packet 2B fails if any named storage representation survives undetected; any
registry-observed internal full field remains referenced after the applicable
traceback-release boundary; actual raw
file count/bytes differ from the schedule; any high-water value comes from a
self-reported container length; the RSS control fails to distinguish retained
history at the frozen threshold; paired baseline/mutant numerical evidence
differs; an extra output transfer is accepted; or any Repair 2A mathematical
output changes.

Passing Packet 2B proves only that this finite-dimensional evaluator enforces
its preregistered live-storage ceiling against the named Python/NumPy and OS
mutants. Packet 2 authority still waits for the scratch durability/race/loader
packet and final counter/corruption closure. Clay door: none.

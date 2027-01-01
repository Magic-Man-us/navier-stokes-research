# G2 Packet 2B Amendment 2: early-coordinator RSS oracle

Status: frozen correction; implementation authorized

Date: 2026-09-05

Frozen dependency:

- Packet 2B preregistration SHA-256
  `587704e22de873450b6905306edd4805d76d41bbed5ec67fbbe7da383935ed60`.

Held implementation/test candidate pins:

- `src/ns_persistence/types.py` SHA-256
  `2553f48bca756d1b9118be1185473492de9fc1f8d12e0fdf3673e138ead50333`;
- `src/ns_persistence/g2_optimizer_models.py` SHA-256
  `3ec9cc065c6f26fa029fd40e249f9c26f243c33769a28866f9cd00be7c12fc4c`;
- `src/ns_persistence/g2_optimizer_evaluator.py` SHA-256
  `eaecd2fb6252ee24a0a3921d66fe52e1c1abd6a821d4fe38fc28dde08b2ce1fb`;
  and
- `tests/test_g2_optimizer_evaluator.py` SHA-256
  `9a8f37bc2d963c504d106124c5ee515e1120420b28de5f6a5b119a8985f4bee8`.

These hashes identify the held NO-GO candidate against which this correction is
written. The first three source hashes are preservation gates. The test hash is
the pre-amendment base and must change if this amendment is implemented.
Amendment 2 implementation may modify only
`tests/test_g2_optimizer_evaluator.py`; production types, models, and evaluator
source remain byte-identical to the three pins above.

This amendment supersedes only Packet 2B's direct fresh-process launch topology
and the associated RSS-oracle ordering. It preserves the worker computation,
Linux `ru_maxrss`, all three schedules, hidden-history sizes, thresholds,
baseline-first order, scratch isolation, evidence timing, and exact scientific
equality. It does not weaken any allocation-registry, weak-reference, disk,
counter, transpose, finite-difference, or mathematical gate. It does not
authorize Packet 2C, Gate 8C production, an optimizer run, a source-anchor run,
or a Clay claim.

## Exact observed failure evidence

The held full evaluator-module run completed with `79 passed, 3 failed in
102.50s`. The only failures were the three RSS parameter cases. Each reported
an observed baseline/mutant delta of exactly `0 KiB`. Default capture did not
print the six absolute peaks, so those full-run absolute values are unavailable
and must not be inferred.

Two independent standalone runs of the same three pairs passed. Their absolute
peaks and deltas are kept as separate runs; values from them may not be blended.

| Run | Wall | Variant | M | Baseline KiB | Mutant KiB | Delta KiB | Required KiB | Result |
|---|---:|---|---:|---:|---:|---:|---:|---|
| A | 19.15s | stacked | 16 | 116,188 | 125,884 | 9,696 | 5,508 | pass |
| A | 19.15s | bytes | 64 | 116,724 | 158,572 | 41,848 | 21,060 | pass |
| A | 19.15s | cache | 144 | 121,004 | 214,488 | 93,484 | 46,980 | pass |
| B | 18.95s | stacked | 16 | 115,576 | 126,288 | 10,712 | 5,508 | pass |
| B | 18.95s | bytes | 64 | 118,268 | 159,796 | 41,528 | 21,060 | pass |
| B | 18.95s | cache | 144 | 120,488 | 213,476 | 92,988 | 46,980 | pass |

An earlier attempted report mixed absolute peaks from one run with deltas from
the other. That blend was corrected before this amendment: only the internally
consistent Run A and Run B rows above are evidence.

Two minimal Linux reproductions isolated the cause:

- one launching parent rose from `25,276 KiB` to `215,132 KiB` after touching
  `192 MiB`, and a fresh exec child began at `215,132 KiB`;
- a separate launching parent measured `306,632 KiB`, and its fresh child also
  began at `306,632 KiB`.

Thus, on the required runtime, a multiprocessing `spawn` child is a new Python
interpreter but does not supply a clean `ru_maxrss` high-water mark when its
launching parent is already contaminated. Linux fork/exec launch preserves that
inherited high-water floor. A late direct launch from the pytest parent can make
both members of a pair report the same inherited maximum, producing the
observed zero deltas.

The adjacent suite remained green with `105 passed in 3.54s`. The direct held-
candidate hostile selection remained green with `28 passed, 54 deselected in
2.65s`. Those results show that the failure is isolated to RSS-launch ordering;
they do not override the overall held-candidate NO-GO.

The exact historical command for that `28/54` evidence was:

```bash
PYTHONDONTWRITEBYTECODE=1 UV_CACHE_DIR=/tmp/ns-g2-gate8c-packet2b-uv-cache uv run --no-sync pytest -q tests/test_g2_optimizer_evaluator.py -k 'live_backing_registry or registered_storage_evidence or raw_checkpoint_barrier or registry_observed_arrays or repeated_state_and_tangent or cleanup_failure_releases or stacked_accepted or raw_checkpoint_sibling or allocation_count or allocations_precede or load_allocation' --maxfail=1 --tb=short
```

It predates the module-autouse coordinator and therefore is historical held-
candidate evidence only. The amended rerun later in this document supplies all
five environment values required by the new fixture.

## Frozen ruling

A direct RSS worker launched from the late pytest parent is invalid, even when
it uses `multiprocessing.get_context("spawn")`. The RSS oracle must instead use
one early, low-high-water coordinator created before any heavy evaluator test.
The coordinator remains idle and serially launches a brand-new spawn worker for
every baseline or mutant job.

The oracle remains:

```text
mutant_ru_maxrss_kib - baseline_ru_maxrss_kib
    >= floor(hidden_history_bytes / (2*1024)).
```

Both values are absolute worker `resource.getrusage(RUSAGE_SELF).ru_maxrss`
samples in Linux KiB. The comparison never subtracts a worker's starting HWM,
uses current RSS, samples `/proc` `VmRSS`, or adjusts for the coordinator floor.
The paired workers inherit the same low coordinator floor; the baseline/mutant
absolute-peak difference remains the oracle.

## Typed wire protocol

All coordinator and worker IPC uses strict, frozen Pydantic v2 models with
`ConfigDict(extra="forbid", frozen=True, strict=True)`, semantic aliases for
every field, and discriminator fields whose literal values are unique across
the union. The command union has exactly four variants:

| Command variant | Role-specific fields beyond its discriminator |
|---|---|
| readiness | none |
| probe | one test-generated job identity |
| measurement | job identity, existing step count, checkpoint stride, RSS variant, and canonical unique scratch path |
| shutdown | none |

The worker-success union has distinct probe and measurement variants. Probe
success contains only job identity, worker PID, worker PPID, worker start
method, positive entry `ru_maxrss`, and the fixed protocol digest. Measurement
success contains only job identity, RSS variant, worker PID, worker PPID,
worker start method, final positive `ru_maxrss`, hidden-history byte count and
digest, barrier count, and the preserved small scientific evidence.

The coordinator-success union has distinct readiness, broker-probe,
measurement, and shutdown variants. Readiness contains only coordinator PID,
PPID, spawn method, positive start `ru_maxrss`, and protocol digest. A broker-
probe or measurement success contains the validated job identity, coordinator
PID, the coordinator's immediate pre-`Process.start` `ru_maxrss`, and the
corresponding validated worker-success variant. Shutdown success contains only
the coordinator PID and fixed protocol digest.

Failures are also a discriminated union rather than one model with optional
success fields. An invalid raw or noncanonical message produces a protocol-
failure variant with only the receiving role, fixed failure code, and protocol
digest. A failure after command validation uses a distinct readiness, probe,
measurement, or shutdown failure variant containing only the validated role
identity, the failure phase/code, and launcher/worker identity fields that were
actually observed before failure. It cannot invent a worker PID, PPID, start
method, launcher HWM, job identity, variant, scientific evidence, or exit code
that was not reached and measured. No response mixes success and failure
fields. No failure variant uses `None` placeholders for unreached observations;
where the truthful field set differs, a phase-specific discriminator variant
is required.

Every sender first constructs its exact model and emits
`model_dump_json().encode("utf-8")`. Every receiver calls
`recv_bytes(maxlength=1_048_576)`, validates the raw bytes through the strict
discriminated-union `TypeAdapter`, reserializes the resulting variant with
`model_dump_json().encode("utf-8")`, and requires byte-for-byte equality with
the received record. Thus whitespace changes, alternative field order,
unknown fields, coercion, a wrong discriminator, duplicate role fields, or a
valid but noncanonical encoding fails. A payload is nonempty and at most
`1_048_576` bytes before every `send_bytes`; oversize is never sent.

The coordinator validates a command this way before child construction, but
that is not sufficient for a worker command. The coordinator forwards the
exact canonical probe or measurement command bytes through a new one-way
command connection. The worker independently performs the same bounded receive,
strict union validation, and canonical-reserialization equality check. No
preconstructed request model or raw dict is passed to a worker through
`Process(args=...)` or pickle.

## Coordinator lifecycle

Before coordinator start, the launching pytest process verifies, without
setting, repairing, deleting, or restoring, this exact one-thread environment:

```text
OMP_NUM_THREADS=1
OPENBLAS_NUM_THREADS=1
MKL_NUM_THREADS=1
NUMEXPR_NUM_THREADS=1
VECLIB_MAXIMUM_THREADS=1
```

Each of the five named values must already equal the exact string `"1"`; a
missing or different value fails before coordinator construction. The
authoritative commands below supply all five values. The coordinator and every
child independently verify the same inherited values before reporting
readiness or doing probe/measurement work.

The test obtains only `multiprocessing.get_context("spawn")`. The coordinator is
a non-daemon spawn process with a module-level importable entrypoint. It starts
before any heavy evaluator test and blocks idle on its control connection. The
parent sends the canonical readiness command and receives exactly one bounded
readiness response before any probe command; unsolicited startup bytes are
forbidden. It may import the test module as required by spawn, validate small
control records, start and join children, and proxy their small evidence. It
may not construct a spectral operator, integrator, N=24 fixture, evaluator
request, Fourier field, hidden-history sentinel, or scratch payload.

The coordinator accepts one typed canonical command at a time. It contains no
callable, ndarray, Fourier bytes, cache, arbitrary object, or executable data.
Raw dict IPC, pickle-carried domain payloads, and result-field transfer are
prohibited. Multiprocessing connections are internal process capabilities, not
model fields. The parent waits for one bounded response to each command before
sending the next and requires no queued second response. Readiness and shutdown
commands never construct a worker.

For every accepted request, the coordinator:

1. validates the complete JSON request before worker construction;
2. creates a new non-daemon child from its own spawn context, with fresh
   one-way command and evidence connections and no prior worker state;
3. establishes one absolute deadline using the preserved `600.0`-second job
   timeout, samples its positive `ru_maxrss`, and calls `Process.start`
   immediately, with no intervening allocation or operation;
4. closes its duplicate copies of the two child-owned connection endpoints,
   sends exactly one bounded command through the retained launcher endpoint,
   closes that sending endpoint, and receives exactly one bounded evidence
   record through the retained receiving endpoint while the worker is live and
   unjoined under that same deadline;
5. joins the child using only the time remaining to the deadline, requires
   zero exit status, then performs one final bounded receive for which exact
   `EOFError` is success and any bytes are forbidden trailing IPC;
6. rejects timeout, signal exit, nonzero exit, missing evidence, trailing IPC,
   oversized evidence, canonical/strict-model failure, or identity mismatch
   without retry;
7. closes every per-job process and connection resource while preserving the
   original failure as primary; and
8. proxies only the validated small evidence or a typed small failure record.

The wait order is fixed: poll/one `recv_bytes(maxlength=1_048_576)` under the
shared deadline, then join/exit validation, then the EOF/trailing-record check.
Joining before receiving is forbidden because a bounded pipe can deadlock; an
unbounded `recv_bytes()` is forbidden because it defeats the payload ceiling.

On deadline expiry or any primary child failure after `Process.start` returns,
the launcher calls `terminate()` if the process is alive, joins for exactly
`10.0` seconds, then calls `kill()` and joins for exactly `10.0` seconds if it
is still alive. A start failure has no terminate step. These are bounded reap
graces, never extensions of a scientific job's deadline. The launcher closes
every locally owned pipe endpoint and every process handle eligible for close
even if a cleanup action fails; successful reap is required to close the
child's inherited endpoints. Cleanup failures remain secondary and never mask
the primary.
Coordinator shutdown uses the same bounded-message, shared-deadline, response-
before-join, exact-zero-exit, exact-EOF, close, and terminate/join/kill/join
protocol with the same two reap graces. A live coordinator, child, connection,
or process handle after teardown fails the gate.

The coordinator never overlaps workers. A worker cannot service a second job.
The same coordinator remains alive across the complete six-job matrix so every
worker inherits the same uncontaminated coordinator HWM rather than the evolving
pytest-parent HWM. Its PID must equal the readiness PID in every response and
must not change. Every worker reports `PPID == coordinator PID` and start method
`"spawn"`; all broker probe and measurement worker PIDs are positive and
pairwise distinct. Coordinator exit is explicit after the module gate; missing
shutdown response, PID mismatch, nonzero exit, trailing IPC, a live child, or
an open process/connection handle fails teardown.

## Preserved worker and pair contract

The existing worker computation and these exact values are unchanged:

| Variant | M | s | C | Hidden history H bytes | RSS threshold KiB |
|---|---:|---:|---:|---:|---:|
| stacked | 16 | 4 | 5 | 11,280,384 | 5,508 |
| bytes | 64 | 8 | 9 | 43,130,880 | 21,060 |
| cache | 144 | 12 | 13 | 96,215,040 | 46,980 |

Each pair runs baseline first and mutant second. Every job has a distinct,
initially nonexistent scratch root. Baseline and mutant use byte-identical
scientific inputs, configuration, synchronization points, and worker code. Only
the mutant allocates and page-touches its frozen `H` representation. Increasing
`H`, lowering a threshold, changing a schedule, reversing pair order, or
sharing scratch is prohibited because each would make the detector easier or
change its registered target.

Every measurement response binds the readiness coordinator PID, the
coordinator's immediate pre-`Process.start` HWM, and the worker's PID, PPID, and
start method. Within each baseline/mutant pair, the two launcher-HWM values must
be exactly equal as integers. The worker PIDs must be distinct, both PPIDs must
equal the unchanged readiness coordinator PID, and both start methods must be
exactly `"spawn"`. Any launcher-HWM drift fails that pair; it is never
compensated by subtraction, offsetting, threshold adjustment, resampling, or
retry. Across the broker probe and all six measurement jobs, coordinator
identity remains exact and every worker PID is distinct.

The worker retains the exact hidden owner and members through the registered
in-call barrier and after evaluation, recomputes the frozen streaming digest,
and samples `ru_maxrss` before constructing IPC evidence. It returns only
scalars, digests, exact counts, storage evidence, and exit status. It never
serializes a Fourier field, hidden owner, result snapshot, checkpoint bytes, or
other large payload through multiprocessing.

Each pair must preserve exact equality of:

- terminal-state, terminal-covector, and initial-covector SHA-256;
- terminal objective JSON SHA-256 and binary64 SHA-256;
- every reverse-step and accepted-checkpoint digest;
- operation-trace and allocation-evidence SHA-256;
- forward/inverse transform counts;
- forward, regenerated, and reverse step counts; and
- complete accepted storage evidence.

The RSS threshold is evaluated only after exact scientific equality passes.
Skipping work, changing science, or producing a transient IPC peak cannot pass.

## Mandatory launch-order nonvacuity regression

The exact single-file gate includes this ordered regression. Its module-autouse
coordinator fixture performs steps 1 through 7 before yielding; the selected RSS
test consumes that same coordinator for step 8:

1. verify that the command supplied all five frozen one-thread values as exact
   strings equal to `"1"`, without setting or repairing any value;
2. spawn the coordinator and validate readiness, PID, spawn method, and its
   positive start `ru_maxrss` before any heavy evaluator test;
3. sample the pytest parent's positive `ru_maxrss` as
   `parent_hwm_before_contamination_kib`;
4. allocate one exactly `268_435_456`-byte `bytearray` named
   `parent_hwm_contaminant`, write one byte at every runtime page boundary and
   the final byte, then sample the parent HWM;
5. release `parent_hwm_contaminant`, force collection, and prove
   `parent_hwm_after_contamination_kib - parent_hwm_before_contamination_kib
   >= 131_072`;
6. construct the direct probe's process and fresh pipes, immediately sample the
   contaminated parent's launcher HWM, call `Process.start` with no intervening
   operation, and bind that launcher HWM plus the child's PID, PPID, spawn
   method, and entry HWM before evaluator or N=24 construction, requiring child
   PPID equal to the pytest PID, method `"spawn"`, and
   `direct_child_start_hwm_kib >= parent_hwm_after_contamination_kib`;
7. ask the already-running coordinator to spawn the identical probe-only child,
   validating the unchanged readiness coordinator PID, its immediate pre-start
   HWM, and the distinct child's PID, PPID, spawn method, and entry HWM;
   require child PPID equal to coordinator PID, method `"spawn"`, and both
   coordinator and broker-child start HWM at least `131_072 KiB` below
   `parent_hwm_after_contamination_kib`; and
8. after that contamination remains in the parent's monotone HWM, run all three
   baseline-first RSS pairs through the coordinator and require every frozen
   scientific and threshold gate to pass.

The probe-only children return only PID, parent PID, start method, positive
entry `ru_maxrss`, and a fixed protocol digest as strict bounded JSON. They
perform no evaluator call and construct no N=24 fixture, hidden-history
sentinel, or scratch path. Unavoidable spawn/module imports are identical for
the direct and broker probes. Both execute the same entrypoint, preventing a
lighter broker-specific child from manufacturing the separation.

The regression also sends independently mutated records for every command and
response discriminator: extra field, missing role field, wrong role field,
coercible primitive, reordered or otherwise noncanonical JSON, empty bytes,
and an encoded record over `1_048_576` bytes. Coordinator and worker boundaries
must reject the applicable mutant without starting numerical work. A worker-
side mutant that accepts coordinator validation without independently
validating the exact forwarded bytes is killed. Separate deadline, missing-
record, two-record, nonzero-exit, signal-exit, and trailing-record children
prove the receive/join/EOF order and complete terminate/join/kill/join resource
cleanup.

This regression must fail if the coordinator is started lazily after parent
contamination, if a pair is launched directly from the pytest parent, or if the
broker child is not measurably below the contaminated parent floor. It also
proves that releasing memory does not reset `ru_maxrss`.

## Test-order scope

A module-autouse fixture is sufficient only for the exact isolated command that
collects and runs `tests/test_g2_optimizer_evaluator.py` without earlier test
modules. It starts the coordinator before that module's first heavy evaluator
test and deliberately contaminates the pytest parent before yielding.

It is not a repository-wide ordering guarantee. If another test module runs
first, a module fixture can inherit an already elevated parent HWM before it
starts the coordinator. Repository-wide RSS authority would require a session-
start coordinator in a session `conftest.py`, started before any heavy test.
That file and broader test-topology change are outside Packet 2B Amendment 2.
Therefore repository-wide ordering may be run diagnostically, but it cannot be
cited as this RSS oracle's pass. The authoritative amended RSS command is the
isolated single-file command below.

## Prohibited false repairs

The implementation must not:

- launch a measured worker from the late pytest parent;
- use `fork`, `forkserver`, a daemon coordinator, or a reused worker;
- start the coordinator lazily in the RSS test;
- set, repair, or monkeypatch any of the five required environment values from
  the fixture;
- subtract worker start HWM from final HWM;
- replace `ru_maxrss` with current RSS, `VmRSS`, `tracemalloc`, self-reported
  allocation size, or registry bytes;
- increase any `H`, lower any threshold, change any schedule, or run mutant
  before baseline;
- preallocate a large buffer in the coordinator;
- serialize fields, histories, result bytes, or checkpoint data through IPC;
- allow concurrent pair workers or shared scratch;
- accept launcher-HWM drift, launch a child whose PPID is not the readiness
  coordinator, reuse a PID, or compensate for an identity mismatch;
- pass a preconstructed Pydantic model or raw dict to a worker, omit worker-side
  canonical revalidation, use unbounded `recv_bytes`, join before receiving,
  accept trailing IPC, or leak a process/connection endpoint;
- skip the order regression because standalone pairs pass;
- infer missing full-run absolute peaks; or
- claim repository-wide RSS authority from a module-autouse fixture.

## Verification

The authoritative amended evaluator-module command is:

```bash
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-gate8c-packet2b-amendment2-uv-cache uv run --no-sync pytest -q tests/test_g2_optimizer_evaluator.py --maxfail=1 --tb=short
```

The RSS gate is also run directly, with the module-autouse coordinator and order
regression still active:

```bash
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-gate8c-packet2b-amendment2-uv-cache uv run --no-sync pytest -q tests/test_g2_optimizer_evaluator.py -k 'fresh_process_rss_detects_every_unregistered_history_representation' --maxfail=1 --tb=short
```

The exact held-candidate hostile selection expression is rerun with the five
required environment values supplied to the amended module fixture:

```bash
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-gate8c-packet2b-uv-cache uv run --no-sync pytest -q tests/test_g2_optimizer_evaluator.py -k 'live_backing_registry or registered_storage_evidence or raw_checkpoint_barrier or registry_observed_arrays or repeated_state_and_tangent or cleanup_failure_releases or stacked_accepted or raw_checkpoint_sibling or allocation_count or allocations_precede or load_allocation' --maxfail=1 --tb=short
```

Adjacent and static gates are:

```bash
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-gate8c-packet2b-amendment2-uv-cache uv run --no-sync pytest -q tests/test_g2_optimizer.py tests/test_spectral.py tests/test_time_integration.py --maxfail=1 --tb=short
uv run ruff check src/ns_persistence/types.py src/ns_persistence/g2_optimizer_models.py src/ns_persistence/g2_optimizer_evaluator.py tests/test_g2_optimizer_evaluator.py
uv run ruff format --check src/ns_persistence/types.py src/ns_persistence/g2_optimizer_models.py src/ns_persistence/g2_optimizer_evaluator.py tests/test_g2_optimizer_evaluator.py
uv run mypy --strict src/ns_persistence/types.py src/ns_persistence/g2_optimizer_models.py src/ns_persistence/g2_optimizer_evaluator.py tests/test_g2_optimizer_evaluator.py
uv run python local-tools/python_scanner.py src --output /tmp/g2-packet2b-amendment2-python-scan.json
uv run python local-tools/pydantic_scanner.py src --output /tmp/g2-packet2b-amendment2-pydantic-scan.json
git diff --check
```

These amendment-specific searches are also mandatory:

```bash
rg -n 'monkeypatch\.(setenv|delenv)|os\.environ\[[^]]+\][[:space:]]*=|os\.putenv' tests/test_g2_optimizer_evaluator.py
rg -n 'get_context\("(fork|forkserver)"\)|recv_bytes\(\)' tests/test_g2_optimizer_evaluator.py
```

Both searches return zero. The accepted reviewed line inventory must account
for every `get_context("spawn")`, `recv_bytes(maxlength=1_048_576)`,
`Process.start`, `terminate`, `kill`, `join`, connection close, and process
close in the RSS protocol. A static hit is not sufficient evidence for cleanup;
the live deadline and shutdown mutants remain mandatory.

Implementation review must also prove that the three held source hashes remain
exact, only the owned evaluator test changed, both coordinator and worker use
spawn, all IPC models reject oversized or executable payloads, each received
message uses the bounded canonical-JSON path, every process and endpoint is
reaped/closed, and source/test searches find no fork/forkserver, current-RSS
oracle, start-HWM subtraction, threshold relaxation, schedule drift,
environment repair, unbounded receive, preconstructed worker request, or large
multiprocessing payload.

## Falsifier and ceiling

Amendment 2 fails if the coordinator starts after a heavy evaluator test; its
readiness/start-HWM evidence is absent; the exact 256 MiB order regression does
not raise the parent HWM by at least 128 MiB; the direct child does not inherit
the contaminated floor; the broker child is not separated from that floor by
at least 128 MiB; any of the three pairs fails after deliberate parent
contamination; a worker is reused or launched from the pytest parent; a
measurement omits coordinator PID, immediate pre-start coordinator HWM, worker
PID/PPID, or start method; the coordinator identity changes; a child PPID or
spawn method is wrong; worker PIDs repeat; paired launcher HWMs differ by even
one KiB or that drift is compensated; the fixture sets or repairs a frozen
environment value; a wire variant is not strict, frozen, discriminated,
canonical, role-minimal, or independently validated by the worker; receive is
unbounded, occurs after join, or accepts a second record; timeout or shutdown
leaves a process or connection endpoint; pair order, schedule, `H`, threshold,
scratch isolation, sample timing, or exact scientific equality changes; IPC
carries a large payload; or a module fixture is cited as repository-wide
authority.

Passing this amendment proves only that, under the exact isolated single-file
launch topology on the required Linux runtime, Packet 2B's three named hidden-
history mutants remain distinguishable at their frozen `ru_maxrss` thresholds
despite deliberate contamination of the pytest parent. It is not a general
memory bound, a repository-wide ordering proof, a power-loss result, Packet 2C
acceptance, Gate 8C authority, optimizer evidence, or a Clay case.

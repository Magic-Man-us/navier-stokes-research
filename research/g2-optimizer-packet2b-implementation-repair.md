# G2 Packet 2B implementation repair: authority, aliases, and RSS protocol

Status: frozen implementation preregistration; implementation authorized

Date: 2026-09-05

## Binding inputs

This repair is subordinate to the frozen Packet 2B preregistration at SHA-256
`587704e22de873450b6905306edd4805d76d41bbed5ec67fbbe7da383935ed60`
and its frozen RSS Amendment 2 at SHA-256
`b9a4622ebe7467a959a66b790008ec0b40f9dc589db7d48e791eb5df905f8e8e`.

It repairs the held, rejected implementation identified by these exact hashes:

- `src/ns_persistence/types.py`:
  `2553f48bca756d1b9118be1185473492de9fc1f8d12e0fdf3673e138ead50333`;
- `src/ns_persistence/g2_optimizer_models.py`:
  `3ec9cc065c6f26fa029fd40e249f9c26f243c33769a28866f9cd00be7c12fc4c`;
- `src/ns_persistence/g2_optimizer_evaluator.py`:
  `eaecd2fb6252ee24a0a3921d66fe52e1c1abd6a821d4fe38fc28dde08b2ce1fb`;
  and
- `tests/test_g2_optimizer_evaluator.py`:
  `4bf6932b77d9736ae66ec336641aaf5641ac96f9e1ff081c2fe780e5fdd69c91`.

The held production hashes differ from the Repair 2A source pins only because
Packet 2B added resource-accounting behavior. This repair supersedes Amendment
2's requirement that the three production files remain byte-identical, but
only for the four production defects frozen below. Every mathematical,
trajectory, checkpoint-schedule, FFT-count, objective, terminal-covector,
transpose, finite-difference, and Gate 8B parity result remains immutable.

## Scope, ceiling, and ownership

Implementation may modify only:

- `src/ns_persistence/types.py`;
- `src/ns_persistence/g2_optimizer_models.py`;
- `src/ns_persistence/g2_optimizer_evaluator.py`; and
- `tests/test_g2_optimizer_evaluator.py`.

Types and models change only when a semantic alias or strict Pydantic boundary
is necessary. The evaluator owns the private authority and registry repair.
The evaluator test owns every red mutant and the complete Amendment 2 protocol.
Every changed function has complete semantic annotations and at most five
arguments; argument groups and wire/failure evidence use strict frozen Pydantic
v2 models. No raw dict, dataclass, `TypedDict`, `NamedTuple`, bare generic, or
call-site coercion is introduced. Opaque authority tokens may remain identity
objects because they carry no serializable data.
No shared spectral, time-integration, optimizer-geometry, Gate 8A/8B, sealed
artifact, source-anchor, audit, journal, or other research document may change.

Passing this repair proves only that the finite-dimensional Packet 2 evaluator
enforces the named authority, backing-lifetime, and Linux RSS-test contracts.
It does not prove a general memory bound, scratch durability, Packet 2C, Gate
8C authority, optimizer output, a Navier--Stokes theorem, or a Clay case.

The repair is falsified by any surviving named mutant, any public path that can
mint or rebind authority, any unregistered evaluator-created alias, any changed
scientific byte or scalar, any relaxed schedule or RSS threshold, or any change
outside the four owned implementation paths.

## Held failures

The following are frozen defects, not optional hardening:

1. `G2OptimizerEvaluatorContext.note_registry_clean()` and
   `register_capability()` permit a caller to mark a fresh context clean and
   register arbitrarily many caller-created capabilities. The clean Boolean is
   neither call-bound nor consumed. It is also set before accepted-result
   publication completes, so a post-registry publication failure leaves the
   context armed.
2. Checkpoint authorities validate one disposable full-field memoryview, after
   which the writer, reader, and comparator independently create unregistered
   full and sliced memoryviews. Their retention is invisible to registry
   cardinality and high-water evidence.
3. `register_array()` consults semantic role history, but `replace_array()`
   does not. A released but still-live checkpoint backing can therefore return
   as the current accepted state under a new role.
4. The physical-live byte maximum is updated but never checked. Removing or
   corrupting the terminal reload/output overlap observation does not fail a
   gate.
5. The held Amendment 2 tests permit impossible failure phase/code pairs, do
   not cover every union discriminator substitution, do not bind every worker
   response to the launched child and exact command, can lose a primary error
   during cleanup, and do not exhaust response overflow/EOF, start, shutdown,
   and fixture-teardown failures.

Two minimal, non-numerical reproductions on the held production code returned
`forged_capabilities_accepted=2` after arbitrary manual clean/register calls and
`role_relabel_passed` after a released `checkpoint_load` owner replaced an
`accepted_state`. These behaviors must become red before implementation and
green only through the production repair.

An independent static pass on the held `4bf6932b...` test candidate collected
exactly 94 tests. Strict mypy passed. Ruff did not pass: it reported `B904` at
held test lines 1103 and 1127, where a new exception is raised inside an
exception handler without explicit chaining. These observations are diagnostic
evidence only; they do not make the current test schema authoritative or reduce
any repair requirement below.

## R1: one-shot evaluator authority

### Call and context identities

Every context entry creates a fresh opaque context-generation identity. Every
successful `consume()` creates a fresh opaque call identity and invalidates all
pending clean-registry receipts and all previously completed capabilities in
that context. These are identity capabilities, not serializable domain data. A
call identity is bound to exactly one call kind. Only one call may be in its
finalization state, and at most one completed capability may be live, at a
time.

A registry created for a call captures both identities and its exact call kind.
Only a successful registry exit with zero entries can return a private,
one-shot clean-registry receipt to that same context. Registry cleanup after
`BaseException`, a nonempty exit, or a foreign/stale call produces no receipt.
State-only and state-tangent registry exits may complete their own result
return, but can never create a receipt eligible for adjoint capability commit.

The context must expose no supported `note_registry_clean` or arbitrary
`register_capability` authority. A caller-constructed opaque receipt or
capability has no authority merely because its class and bytes exist. Authority
comes only from exact identity in context-owned pending state.

### Accepted-adjoint commit

The adjoint success order is exactly:

1. consume one `checkpointed_adjoint` call and bind its call identity;
2. exit its allocation registry successfully with zero entries, creating one
   pending clean-registry receipt bound to context generation and call;
3. finish accepted-envelope write, precleanup removal, required `fsync`, final
   inventory, accepted-record reread, final pathname checks, and scratch-adapter
   exit;
4. construct the exact typed result and verify every transferred immutable
   object's identity, byte length, and digest against its pending bundle;
5. compute the canonical accepted payload and file SHA-256 values; and
6. atomically consume the pending receipt, mint the capability, and register
   exactly `(context generation, call identity, payload SHA-256, file SHA-256)`.

The final commit accepts no caller-supplied capability. It is callable only
from the evaluator's finalization path and consumes the receipt even if a later
step raises. A second commit for the same call, a different pair of digests, a
different call, or a different context fails. Capability lookup uses exact
capability object identity and all four stored binding values.

Result-object identity is not authority. `g2_optimizer.py` reconstructs the
typed adjoint result before geometry evaluation, so a model-copied or
reconstructed result is accepted and required to work when it carries the
exact original capability object and its canonical content reproduces the
unchanged bound payload and file digests. Copying, reconstructing, replacing,
or substituting the capability itself fails, as does changing any digest-bound
result content. This compatibility rule does not authorize a change to
`g2_optimizer.py`. Geometry evaluation performs capability lookup without
starting a new evaluator `consume()` call, so the original result and an exact
reconstruction may be used for geometry while that capability remains the one
live completed capability.

Any exception or interruption before completed final commit clears the pending
receipt and revokes any partially installed capability for that call. This
includes failure after clean registry exit, accepted write, cleanup, inventory,
reread, pathname revalidation, adapter exit, result construction, immutable
identity validation, digest construction, and commit itself. Context exit
invalidates every capability and pending receipt. Beginning any subsequent
state-only, state-tangent, objective-adjoint, or calibration-adjoint evaluator
call invalidates both abandoned receipts and the prior completed capability
before validating or executing the new call. That invalidation is one-way even
if the new call later fails. A geometry use without a new evaluator `consume()`
does not invalidate the live capability.

Required positive compatibility cases are:

- the original result with its exact capability and unchanged content performs
  geometry before another evaluator call begins;
- a model-copied result carrying the exact original capability and unchanged
  digest-bound content performs the same geometry; and
- an independently reconstructed result carrying the exact original capability
  and unchanged digest-bound content performs the same geometry.

Required rejecting mutants are:

- post-registry failure followed by manual capability registration;
- state-only and state-tangent success followed by capability fabrication;
- two registrations or a second commit from one clean exit;
- a capability or receipt moved to another context generation;
- copied, reconstructed, or substituted capabilities, which must be rejected;
- a reconstructed result with changed digest-bound content, which must be
  rejected;
- a clean receipt paired with another call identity or changed payload/file
  digest;
- sequential authority calls A then B using the same exact canonical payload
  and file digest fixtures, proving that A's capability is invalid as soon as
  B begins and that A/B capability cross-substitution is rejected even when
  both digest pairs are equal;
- public adjoint A then numerically identical adjoint B, using their required
  distinct scratch roots, proving the same prior-capability invalidation across
  the complete evaluator lifecycle;
- any state-only or state-tangent call begun after adjoint A, proving that A is
  invalidated before the later call's validation or execution;
- failure at every step after registry exit and before final commit; and
- interruption immediately after internal binding but before return, proving
  rollback.

Every rejecting mutant must fail at the live authority boundary. Merely failing
later during a geometry calculation is insufficient if the forged binding
entered the context. The three positive compatibility cases must succeed and
produce identical geometry; they are never included in a reject/fail matrix.

## R2: registry-managed I/O aliases

### Alias records

The one comparison-buffer exporter is a private weak-referenceable subclass of
`bytearray`, not a base `bytearray`. It has exact length `Q`, remains compatible
with the buffer protocol, and is accepted only under the comparison role. The
registry records a weak reference to this exporter and to every managed
memoryview it creates. A retained derived or sibling comparison view therefore
keeps the exporter live and fails the same post-traceback lifetime gate; a base
`bytearray` cannot silently replace this observable owner.

Every memoryview created by evaluator-owned checkpoint write, read, or compare
code has a registry-owned alias token and an observed weak reference for its
complete lifetime. Each alias record binds:

- the exact parent backing token and semantic I/O role;
- the ultimate backing owner by strong identity;
- the exact address interval and byte length;
- whether it is a full-span or current-slice alias; and
- the context generation and call identity of its registry.

Full aliases must cover exactly their registered field or private comparison
exporter.
Slice aliases must be a nonempty, contiguous subinterval of the full alias and
must equal the exact offset and requested length for that one system call or
comparison. A copied, sibling, oversized, truncated, strided, wrong-owner,
stale-token, cross-role, or cross-context view fails before I/O.

Alias byte accounting deduplicates by ultimate owner and address span. An alias
does not add its parent's bytes to physical or historical totals a second time.
Alias-handle cardinality is tracked separately. At most one current slice per
full alias and semantic operation may be live. The current slice is released
immediately after its `os.write`, `os.readv`, digest, or comparison use and
before the next slice is created. Full aliases are released before the
registered adapter operation returns. Registry exit requires zero alias tokens
in addition to zero backing tokens.

### Adapter boundary

Registered adapter APIs receive an authority that yields registry-managed
views. They may not validate a throwaway view and then call an unregistered
raw helper which recreates memoryviews. The raw JSON writer remains outside
field-alias accounting because its bounded immutable JSON content is not a
Fourier field.

The registered checkpoint writer uses one managed full state view and one
managed current slice per short-write iteration. The registered checkpoint
reader uses one managed full target view and one managed current slice per
`readv`. The registered comparator uses managed full expected and comparison
views, then exact managed expected and comparison slices for each chunk.
Digest and byte-equality operations execute while those exact tokens are live.

On ordinary return, `OSError`, validation error, `KeyboardInterrupt`, or any
other `BaseException`, every slice and full alias token is released in reverse
ownership order without masking the primary exception. A retained alias mutant
must remain detectable: active accumulation fails cardinality immediately, and
a reference retained after token release keeps its registered array or private
comparison exporter alive and fails the post-traceback weak-reference lifetime
gate. Tests require both exporter and every managed memoryview weak reference
to be dead at that boundary.

Required attacks cover writer, reader, expected-comparison, and comparison-
chunk roles with:

- retained full view;
- retained current slice;
- two simultaneous slices from one full alias;
- copied, truncated, shifted, sibling, and strided view;
- stale and foreign parent or alias token;
- alias release omitted, duplicated, or moved after the next slice; and
- ordinary and `BaseException` exits at first, interior, and final chunks.

Every attack first fails on the held implementation or demonstrates a retained
owner, then passes only under the registry-managed implementation. Tests may
not substitute a self-reported byte count for exact address/identity evidence.

## R3: permanent semantic owner history

One central helper enforces semantic role history for both `register_array()`
and `replace_array()`. While an observed owner remains live, it may re-enter
only under its original semantic array role. Releasing its active token does
not erase that history. A dead weak reference may be pruned without changing
authority.

Replacement still requires an exact owning `<c16` field and disjoint active
address interval. Before replacement mutates the active token, it rejects a
released-but-live owner previously observed as checkpoint load, regenerated
state, replay state, tangent, covector, terminal reload, or any other different
role. The rejection is atomic: the original token, owner, counters, history,
and high-water evidence remain unchanged.

Tests retain the old owner directly and through a cache/container, release its
token, and attempt both registration and replacement under every incompatible
role. Same-role replacement remains valid. A `replace_array()` mutant that
skips the common history helper must be killed.

## R4: exact terminal physical overlap

No public result or durable payload field changes. Physical bytes are the sum
of unique live backing owners, never alias tokens or raw-file tokens. The
adjoint terminal-state transition invokes a private synchronous live-overlap
hook after output registration and before reload release. That hook observes
the actual live registry records, not a supplied or previously stored scalar.
It proves that the two selected records have exact roles
`terminal_state_reload` and `terminal_state_output`, contain two distinct live
owner identities, have exact individual lengths `F`, exclude every alias and
raw-file record, coexist at that instant, and total exactly `2F`.

The production registry may retain scalar occurrence and maximum values after
this live validation, but neither a hardcoded `2F` nor scalar-only test seam is
evidence. A test-only synchronous observer independently inspects the actual
two live records, roles, owners, and lengths at the hook. It retains neither
record nor owner after returning. The final zero-entry registry check requires
exactly one successful live observation for a checkpointed-adjoint call. Other
simultaneous output or covector objects do not alter this role-scoped `2F`
assertion and may make the all-role physical maximum larger.

State-only and state-tangent calls do not require this adjoint transition.
Removing the observation, invoking only a hardcoded scalar hook, reporting `F`
or `3F`, double-counting an alias, sharing the two owners, changing either role,
observing after reload release, or incrementing the count twice must fail. The
private live observer may not add a field to `G2StorageEvidence`, an accepted
record, or a public evaluator result.

## R5: Amendment 2 test-harness closure

R5 changes tests only. It preserves Amendment 2's early coordinator, exact five
environment variables, Linux `ru_maxrss`, 256 MiB parent contamination,
baseline-first order, schedules, hidden-history sizes, thresholds, scratch
isolation, one worker per job, exact science equality, and small JSON-only IPC.

### Union and phase locks

The strict top-level discriminated unions have these exact variant counts:

| Boundary | Variants | Ordered cross-discriminator mutations |
|---|---:|---:|
| coordinator command | 4 | `4 * 3 = 12` |
| worker command | 2 | `2 * 1 = 2` |
| coordinator response | 11 | `11 * 10 = 110` |
| worker response | 5 | `5 * 4 = 20` |

Tests construct one truthful canonical instance of every variant, assert the
four union counts, and substitute each instance's discriminator with every
other discriminator in that same union. All 144 ordered mutations must fail
acceptance at the complete receiving boundary. A structurally impossible
substitution fails strict parsing or canonical reserialization. A substitution
which is itself a well-formed different variant fails the receiver's expected
lifecycle-state, command-correlation, or response-role binder before work or
authority. Generic union parsing alone is not expected to reject a complete
valid alternate variant such as the two zero-payload coordinator commands.
Readiness is accepted only in the initial state, shutdown only in teardown, and
each response only for its outstanding exact command. An unknown discriminator,
extra field, missing role field, wrong role field, coercible primitive,
reordered JSON, empty record, and oversized record remain separate gates.

Models may not admit a Cartesian product of independently valid phase and code
literals. Each model enforces only these reachable pairs:

- protocol receive: `protocol_failure`, with receiving role and no phase;
- readiness environment: `environment_validation/environment_failure`;
- process start: `process_start/start_failure`;
- worker receive: `worker_receive/timeout`,
  `worker_receive/missing_evidence`, or
  `worker_receive/invalid_evidence`;
- worker exit: `worker_exit/timeout` or `worker_exit/nonzero_exit`;
- trailing IPC: `trailing_ipc/trailing_evidence`;
- worker probe after validated command:
  `environment_validation/environment_failure`;
- worker measurement after validated command:
  `environment_validation/environment_failure` or
  `measurement_execution/invalid_evidence`; and
- shutdown or resource cleanup: `cleanup/cleanup_failure`.

Every other phase/code pairing is generated and rejected. Validators belong to
the smallest strict frozen Pydantic model that owns the pair; call-site casts
or independent membership tests are not authority.

### Truthful response provenance

Before proxying any worker success or failure, the coordinator binds it to the
exact validated command and launched process. It requires exact job identity,
variant where applicable, `worker_pid == Process.pid`, worker PPID equal to the
coordinator PID, start method `spawn`, unchanged protocol digest, and the
expected response role. A measurement response cannot answer a probe command
or another measurement variant, and a failure cannot claim an observation not
reached.

Coordinator worker-failure variants retain a strict discriminated detail that
distinguishes launcher-observed failure from a validated worker-reported
failure while keeping the top-level coordinator-response union at exactly 11
variants. Launcher detail contains only values the launcher observed. Worker-
reported detail preserves the exact validated worker failure, including its
reported child identity, and is accepted only after it matches the launched
process and command. Wrong-role worker responses become typed invalid-evidence
failure; they do not escape as an unhandled coordinator exception.

Worker-reported identity and scientific evidence are never inferred, repaired,
or copied from the request; a missing or mismatched worker field fails. For a
process-start or launcher-observed failure, the coordinator-owned reached
`job_identity` and `variant` come from the exact canonically validated command,
because no worker report exists at that point. The launcher-observed child PID
comes only from the created `Process` after successful start. Each response
model distinguishes those coordinator/launcher provenance fields from any
worker-reported fields.

Every coordinator response is also bound in the pytest parent to the unchanged
readiness coordinator PID and exact command. Measurement pair assertions use
the response's immediate pre-`Process.start` coordinator HWM, exact child PID,
PPID, start method, job identity, variant, and scientific evidence. The parent
never fills a missing or changed worker-reported value from its request.

### Receive and resource lifecycle

One absolute deadline covers send, bounded receive while the relevant process
is live, join where the pipe is terminal, exit validation, and the applicable
completion check. Every receive uses
`recv_bytes(maxlength=1_048_576)`. A record is received before a terminal
process is joined.

The fresh worker evidence pipe has exactly one record, followed by worker exit
and exact EOF. The persistent coordinator response pipe has different ordinary
semantics: readiness, probe, and measurement each return exactly one correlated
record and leave the coordinator alive, so the parent requires no queued second
response but does not require EOF. The parent checks for a queued response after
each ordinary reply and again before sending the next command. Final shutdown
returns exactly one correlated shutdown record, then the coordinator exits and
the parent requires exact EOF. An ordinary coordinator response followed by EOF
is premature coordinator death, not success.

Cleanup attempts every owned action in deterministic reverse-acquisition
order: child terminate/join/kill/join when required, child-process close,
coordinator-process close, and every local pipe-end close. A cleanup exception
never stops later cleanup. If a primary failure exists, the same primary object
is re-raised and carries a typed ordered tuple of secondary cleanup failures.
If cleanup alone fails, the result is exactly `cleanup/cleanup_failure` with
that tuple. No secondary replaces or silently discards a primary.

Connection- and process-close fault hooks are post-real-close only: the wrapper
calls the real Linux close exactly once, proves that the resource has entered
its closed state, and only then raises the injected `OSError` or
`KeyboardInterrupt`. A synthetic close fault may prove error ordering and that
cleanup continues to later resources; it may not stand in for evidence that a
resource was actually closed. Independent unpatched spawned-process tests prove
ordinary endpoint closure, child/coordinator join and reap, process-handle
closure, and zero live resources.

The tests inject failure before and after `Process.start`, command send,
worker-response poll/receive/decode, join, exit-status read, trailing EOF read,
terminate, both reap joins, kill, every post-real connection close, and every
post-real process close.
They separately exercise coordinator readiness, ordinary probe, all measurement
roles, shutdown, and module-fixture teardown. Every case asserts the surviving
primary classification, ordered secondary failures, no active child, and no
open locally owned connection or process handle.

Response overflow and completion are bidirectional gates. A worker sends an encoded
response larger than `1_048_576` bytes and then exits; the coordinator rejects
and reaps it. A coordinator sends an oversized response to the parent; the
parent rejects and reaps the coordinator. Worker-to-coordinator and
coordinator-to-parent EOF before a record are distinct missing-evidence cases.
Two worker records, worker bytes after the first record, or shutdown bytes after
the shutdown record fail the trailing-IPC gate. A second queued coordinator
record after ordinary readiness/probe/measurement fails without requiring EOF.
No test uses an unbounded receive merely to inspect the mutant.

### Exact nonvacuity

The coordinator is created before heavy evaluator work and remains the same
process through probe and all six measurement jobs. Tests require:

- exact five-value environment verification without setting or repair;
- the frozen parent contamination and direct-child inherited HWM result;
- broker coordinator and child at least `131_072 KiB` below the contaminated
  parent floor;
- unchanged coordinator PID and exact immediate pre-start HWM equality within
  each baseline/mutant pair;
- eight distinct worker PIDs across direct probe, broker probe, and six
  measurements, with exact PPIDs and `spawn` method;
- exact baseline/mutant science equality before RSS comparison; and
- all three frozen RSS deltas meeting their unchanged thresholds.

Test ordering or collection must not supply authority. The isolated single-file
command is authoritative exactly as Amendment 2 states; repository-wide runs
remain diagnostic until a session-start coordinator is separately authorized.

## Ordered implementation packets

### Packet R1: production authority and registry repair

Owner: one Python/Pydantic implementation worker.

Allowed paths: all four owned paths, but changes in the test file are limited
to R1--R4 regression tests. Implement R1, then R2, then R3, then R4 because the
alias and overlap tests depend on the repaired receipt/registry lifecycle.

Before implementation, preserve the two direct held counterexamples and add
tests that fail for the intended reason. After each substep, run only its
focused tests. Do not run an optimizer or source anchor.

### Packet R2: RSS harness repair

Dependency: accepted R1 source hashes and focused green evidence.

Owner: one Python test implementation worker. Allowed path:
`tests/test_g2_optimizer_evaluator.py` only. Implement the exact R5 model,
identity, response-mapping, receive, cleanup, and mutation matrix. It may not
change production to accommodate the harness. R2 runs after R1 because both
packets own the same test module and same-tree writes are serial.

### Independent review

After R2, one read-only reviewer re-pins all four hashes, checks the complete
diff against this document, reruns focused authority/alias tests, and inspects
the 144 discriminator mutations and exhaustive cleanup matrix before the
expensive isolated RSS run is accepted. Packet 2C remains blocked until this
repair and Amendment 2 both pass.

## Acceptance matrix

| ID | Criterion | Required evidence |
|---|---|---|
| `R1-AUTH-1` | only a successful exact adjoint call can mint authority | state/tangent/manual/cross-context mutants reject |
| `R1-AUTH-2` | clean receipt and final capability are one-shot and digest-bound | repeat, changed-digest, changed-call, copied/substituted capability and A/B cross-substitution reject |
| `R1-AUTH-3` | every post-registry failure clears pending and installed authority | fault at every finalization step, followed by direct authority probe |
| `R1-AUTH-4` | exact result copying/reconstruction remains compatible until another evaluator call begins | original, model-copied, and reconstructed result with exact capability/content produce identical geometry; any later `consume()` invalidates all three |
| `R2-ALIAS-1` | every actual I/O full/slice view has a live exact alias token | writer/read/compare barrier records exact roles/spans/counts |
| `R2-ALIAS-2` | aliases cannot accumulate, escape, relabel, or hide retention | array and private-comparison-exporter full/slice/stale/foreign/copied/retained mutants reject or fail exporter/view weakref gate |
| `R3-ROLE-1` | role history applies identically to register and replace | released-but-live direct/cache owner matrix rejects atomically |
| `R4-PHYS-1` | adjoint terminal reload/output role overlap is exactly `2F` once | private hook inspects actual simultaneous role/owner/length records; scalar-only and missing/wrong/double/shared-owner mutants fail |
| `R5-WIRE-1` | union counts and all ordered discriminator substitutions are exact | `4/2/11/5` and `12/2/110/20`, all 144 reject |
| `R5-WIRE-2` | only reachable phase/code pairs validate | full invalid Cartesian complement rejects |
| `R5-ID-1` | every response binds exact command, child, coordinator, and role | PID/PPID/job/variant/method/role substitutions reject |
| `R5-LIFE-1` | primary and every cleanup secondary survive exhaustive faults | post-real-close synthetic action matrix plus independent unpatched spawned zero-resource teardown |
| `R5-LIFE-2` | every pipe uses its exact completion rule | worker one-record/exit/EOF; ordinary coordinator one correlated record/no queued second/no EOF; shutdown one-record/exit/EOF |
| `R5-RSS-1` | early coordinator and three frozen RSS pairs remain nonvacuous | Amendment 2 order regression and unchanged pair thresholds |
| `COMPAT-1` | scientific behavior is byte-for-byte Repair 2A compatible | parity, direct-covector, transpose, centered-FD, counts, digests all exact |
| `SCOPE-1` | only four implementation paths change | independent path and forbidden-source inventory |

Every criterion has one owning test layer. Private pure registry invariants use
unit tests; actual adapter aliases use component tests with real local I/O;
capability finalization uses evaluator lifecycle tests; and RSS/process behavior
uses real spawn-process tests. Mock-only evidence cannot replace the real
boundary it is meant to certify.

## Verification

The first gate after R1 is the focused, non-RSS repair set:

- `test_exact_reconstructed_result_uses_original_capability_until_next_consume`
  owns the three positive compatibility cases and exact geometry equality;
- `test_any_new_evaluator_call_invalidates_prior_completed_capability` owns
  public sequential call invalidation; and
- `test_equal_digest_call_identities_reject_capability_cross_substitution`
  owns the same-digest A/B authority control independently of scratch and job-
  ledger differences in complete evaluator results.

```bash
PYTHONDONTWRITEBYTECODE=1 UV_CACHE_DIR=/tmp/ns-g2-packet2b-implementation-repair-uv-cache uv run --no-sync pytest -q tests/test_g2_optimizer_evaluator.py -k 'one_shot or capability or registry_managed_alias or role_history or physical_overlap or retained_alias' --maxfail=1 --tb=short
```

Then rerun the exact science-compatibility set:

```bash
PYTHONDONTWRITEBYTECODE=1 UV_CACHE_DIR=/tmp/ns-g2-packet2b-implementation-repair-uv-cache uv run --no-sync pytest -q tests/test_g2_optimizer_evaluator.py -k 'checkpointed_adjoint_matches_packet2_order_full_history_byte_for_byte or packet2_projection_order_retains_bounded_legacy_roundoff_diagnostic or checkpointed_adjoint_passes_formed_terminal_covector_directly_to_reversal or checkpointed_calibration_adjoint_satisfies_independent_pairing or checkpointed_objective_gradient_matches_centered_manifold_difference or underlying_numpy_fft_calls_equal_typed_state_evidence' --maxfail=1 --tb=short
```

The Amendment 2 wire/lifecycle gate runs before its expensive RSS cases:

```bash
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2b-implementation-repair-uv-cache uv run --no-sync pytest -q tests/test_g2_optimizer_evaluator.py -k 'rss and (wire or discriminator or phase or identity or lifecycle or oversized or eof or cleanup or shutdown or launch)' --maxfail=1 --tb=short
```

The two authoritative Amendment 2 commands remain byte-for-byte those in the
frozen amendment. Their schedules, `H`, thresholds, pair ordering, and
assertions may not change:

```bash
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-gate8c-packet2b-amendment2-uv-cache uv run --no-sync pytest -q tests/test_g2_optimizer_evaluator.py --maxfail=1 --tb=short
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-gate8c-packet2b-amendment2-uv-cache uv run --no-sync pytest -q tests/test_g2_optimizer_evaluator.py -k 'fresh_process_rss_detects_every_unregistered_history_representation' --maxfail=1 --tb=short
```

After the focused and RSS gates:

```bash
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2b-implementation-repair-uv-cache uv run --no-sync pytest -q tests/test_g2_optimizer.py tests/test_spectral.py tests/test_time_integration.py --maxfail=1 --tb=short
uv run ruff check src/ns_persistence/types.py src/ns_persistence/g2_optimizer_models.py src/ns_persistence/g2_optimizer_evaluator.py tests/test_g2_optimizer_evaluator.py
uv run ruff format --check src/ns_persistence/types.py src/ns_persistence/g2_optimizer_models.py src/ns_persistence/g2_optimizer_evaluator.py tests/test_g2_optimizer_evaluator.py
uv run mypy --strict src/ns_persistence/types.py src/ns_persistence/g2_optimizer_models.py src/ns_persistence/g2_optimizer_evaluator.py tests/test_g2_optimizer_evaluator.py
uv run python local-tools/python_scanner.py src --output /tmp/g2-packet2b-implementation-repair-python-scan.json
uv run python local-tools/pydantic_scanner.py src --output /tmp/g2-packet2b-implementation-repair-pydantic-scan.json
git diff --check
```

The complete diff review proves that no path outside the four owned
implementation files changed. It also inventories every call to
`memoryview`, `np.frombuffer`, `os.write`, `os.readv`, `recv_bytes`,
`Process.start`, `terminate`, `kill`, `join`, process close, and connection
close. Each field I/O memoryview must map to an alias token; each process/IPC
operation must map to one lifecycle-matrix row.

These searches must return zero unexplained hits:

```bash
rg -n 'note_registry_clean|register_capability' src/ns_persistence tests/test_g2_optimizer_evaluator.py
rg -n 'get_context\("(fork|forkserver)"\)|recv_bytes\(\)' tests/test_g2_optimizer_evaluator.py
rg -n 'monkeypatch\.(setenv|delenv)|os\.environ\[[^]]+\][[:space:]]*=|os\.putenv' tests/test_g2_optimizer_evaluator.py
rg -n 'ru_maxrss[^\n]*(start|entry)|VmRSS|tracemalloc' tests/test_g2_optimizer_evaluator.py
```

The first search permits a reviewed private replacement symbol only if its
name is different, its identity-bound receipt is inaccessible through the
supported context API, and all authority mutants fail. The last search permits
only recorded entry/start provenance and forbids subtracting either from the
final worker peak. Static absence never substitutes for the live tests.

## Stop rule

Stop and retain NO-GO if a receipt cannot be made call-bound without changing
optimizer geometry or public result schemas; if an exact reconstructed result
with the original capability cannot perform geometry before another evaluator
call, or if any subsequent evaluator `consume()` does not irrevocably
invalidate the prior completed capability; if registry-managed real I/O
aliases require copying a Fourier field; if exact science parity changes by one
bit outside the already frozen projection diagnostic; if any RSS threshold,
schedule, environment, or launch order must be weakened; if cleanup cannot
preserve both primary and ordered secondary failures; or if an implementation
path outside the four-file boundary is required. Any such change requires a
new reviewed amendment rather than an in-place interpretation.

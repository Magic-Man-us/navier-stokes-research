# Gate 8C Packet 2 Python design

Date: 2026-09-04
Status: frozen after three GO votes on candidate SHA `3732e5598b94be7babafad459372c702a86b2e06375f47ff6c8b60d3c1a22885`; Packet 2 implementation authorized; production forbidden
Parent plan SHA-256:
`2c53a413b63d1d359b72a14f48fe5c112ef7e5b7f7246d7e8354ac408055544f`

## Owned paths

Packet 2 may modify only:

- `src/ns_persistence/types.py`;
- `src/ns_persistence/g2_optimizer_models.py`;
- `src/ns_persistence/g2_optimizer.py`;
- `src/ns_persistence/g2_optimizer_evaluator.py` (new);
- `tests/test_g2_optimizer_evaluator.py` (new).

The parent owns this design, the Packet 2 findings, the preregistration audit,
and journal. They are read-only to the implementation worker.

It must not change `spectral.py`, `time_integration.py`, Gate 8A/8B source,
existing artifacts, experiment runners, authorization refs, or publication
paths. Production code must not import `ns_persistence.experiments`.

## Typed roles

Add semantic aliases only where existing `StepIndex`,
`IntegrationStepCount`, `ArtifactPath`, `Sha256Digest`, `PhysicalTime`,
`MeasuredEnstrophy`, and `FourierFieldByteLength` do not express the role.
New aliases cover checkpoint stride/count, call/FFT/allocation counts,
historical and disk byte counts, and the scratch-directory path.

Strict frozen durable models own:

- the trajectory context and its identity;
- production square-root and explicit-calibration checkpoint policies as a
  discriminated union;
- reconstructed checkpoint schedule;
- raw Fourier checkpoint metadata and manifest;
- bound objective record;
- FFT, allocation, call, storage, reverse-step, and scratch evidence;
- durable checkpointed-adjoint success and failure records.

Transient array-bearing request/results own immutable Fourier snapshots for
state-only, state-tangent, and checkpointed-adjoint calls. Checkpointed adjoint
uses a discriminated request: `objective_enstrophy` accepts no terminal
covector and derives it from the terminal state; `calibration_probe` accepts
only a registered immutable probe plus its frozen fixture identity. Both paths
structurally validate the terminal covector inside the counted boundary.

Checkpointed-adjoint results carry the same `covector_kind` discriminator. For
`objective_enstrophy`, validation reconstructs
`z_T=P(q^2 P(u_M))` byte-for-byte; the returned `z_0` role is
`terminal_enstrophy_gradient` and is eligible for fixed-enstrophy optimizer
geometry. For `calibration_probe`, validation requires the terminal covector
bytes, SHA-256, fixture identity, grid, and context to equal the registered
request probe. Its returned role is `calibration_initial_covector`, it records
`objective_gradient=false`, and no geometry or optimizer request may accept it.
Request/result discriminator mismatch, an objective request containing a
probe, a probe request lacking its registered identity, and relabeling a
calibration covector as an objective gradient all fail validation.

The existing `G2FixedEnstrophyGeometryRequest` remains an explicitly
non-authoritative diagnostic boundary because it accepts bare covector bytes.
Packet 2 adds a separate optimizer-facing geometry request that accepts only a
same-process, capability-bound `objective_enstrophy` adjoint result, never a
bare coefficient field or separately supplied base. Its base is derived only
as `canonical(project(result.request.optimized_initial_field))`; its raw bytes
are used as `u_0`, and their SHA-256 must equal the result's bound
`accepted_initial_digest`. Its
covector comes only from the bound `terminal_enstrophy_gradient` snapshot. The
objective request carries the fixed target enstrophy and requires the accepted
initial state to lie on that manifold at the frozen structural tolerance. This
manifold measurement occurs in the counted evaluator immediately after initial
acceptance and structural validation, never in data-only request construction.
Later optimizer code must use only this optimizer-facing request. A complete
calibration result, its copied snapshot, copied bytes, and a new snapshot
reconstructed through `as_array()` must all fail at that boundary.

`G2AcceptedAdjointPayload` contains the covector discriminator, complete
trajectory-context/config identity, target enstrophy, raw optimized and
accepted-initial digests, terminal digest, complete objective record, terminal-
covector digest, initial-covector digest and role, retained-manifest digest,
checkpoint schedule, and all call, transform, allocation, storage, reverse,
and scratch evidence. Its canonical bytes are exactly
`payload.model_dump_json().encode("utf-8")`, without a newline. The accepted
envelope contains `lifecycle="accepted"`, the payload, and SHA-256 of those
payload bytes. Its canonical JSON file bytes have a separately retained
SHA-256.

Only after the accepted file and final root inventory are fsynced, the final
pathname identity check passes, and every scratch/allocation context exits
successfully does the evaluator issue and register a nonserializable capability
as its final authority commit. The registry retains the token object itself and
compares with `is`; it never stores or compares an integer `id()`. Registration
binds the token against both exact digests. There is no fallible production
operation after that commit except the completed return. Any exception between
registration and return rolls the entry back before propagation, and closing
the evaluator job context invalidates every capability it issued.

Optimizer-facing geometry independently rebuilds the payload and envelope
bytes from the retained result and snapshots, recomputes both digests, verifies
the capability by strong object identity against the evaluator-context
registry, and then derives `u_0` and `z_0` as above. An exact
`model_copy` or `model_construct` retaining the identical registered capability
and byte-identical content is accepted because authority is content-plus-token
based; any field substitution, one-ULP change, coherent field/context/objective
swap, result-digest change, or foreign capability fails. The capability
registry retains only token identities and digests, never coefficient arrays.

The public request surface has no caller objective, terminal state/hash,
gradient, trajectory, history, or cache field. Unknown fields are forbidden.
Durable JSON contains artifact identities and hashes, never coefficient lists.
Request construction is data-only: it validates scalar metadata, immutable
coefficient bytes, shapes, and identities. It performs no projection,
structural transform, FFT, spectral-operator or integrator construction,
trajectory work, or private numerical caching. Construction tests install FFT,
operator, and integrator spies, require zero calls, and inspect the validated
request for no private numerical payload.

Every public operation accepts one strict Pydantic request or context model.
No changed function or constructor exceeds five arguments. Every new parameter,
return, and model field uses an existing or newly introduced semantic alias;
filesystem and counter dependencies are grouped in a typed evaluator context.

## Canonical identities

The trajectory context is a strict frozen model. It contains `N`, `nu`, `T`,
the timestep binary64 value and its exact `as_integer_ratio()` numerator and
denominator, step count, side length, seed, active bandwidth, absolute and
relative tolerances, and these exact literals:

```text
integrator = fixed-step-integrating-factor-rk4
domain = unit-periodic-box
fourier_normalization = forward-divide-N-cubed-inverse-multiply-N-cubed
nonlinearity = rotational-leray-u-cross-curl-u
projection = fourier-leray-zero-mean
dealiasing = strict-componentwise-abs-k-less-than-N-over-3
```

Validation requires side length `1.0`, exact agreement between the timestep
ratio and binary64 value, and consistency with the inherited fixed-step
configuration. The separately frozen source closure binds the implementation
behind those literals. The trajectory-context byte identity is exactly
`context.model_dump_json().encode("utf-8")`, without a newline. Its SHA-256 is
the config identity. The actual terminal binary64 time is computed as
`step_count * time_step`; `final_time` remains separately bound by the context
digest and the existing schedule validator. The objective record requires the
derived time, terminal step `M`, and exact context digest. A mutation of any
forward-map field or literal must change or invalidate the digest.

The optimized-field and terminal-field digests are SHA-256 over raw C-order
little-endian complex128 bytes. The evaluator constructs
`ObjectiveEvaluationRecord`; callers cannot supply `J`. A transient result
validator independently checks direct terminal enstrophy and every retained
hash, context, time, and objective consistency relation from its retained
terminal snapshot. It does not call the evaluator, and it cannot prove from a
result model alone that the terminal equals
`Phi_T(optimized_initial_field)`. That provenance is established only by the
evaluator-owned forward/checkpoint lifecycle and the independent Gate 8B
terminal replay/parity tests. Direct construction of a coherent transient
result model is not an authoritative evaluator result.

## Policy and schedule

The production policy fixes `s=ceil(sqrt(M))`. The explicit calibration policy
is allowed only for `(N,M,s)` in:

```text
(32,80,1), (32,80,9), (32,80,80),
(24,16,4), (24,64,8), (24,144,12).
```

Reject `s>M`. For any accepted policy,

```text
indices = sorted({0,s,2s,...,floor(M/s)*s,M})
checkpoint_count = ceil(M/s)+1
field_bytes = 3*N^3*16
comparison_chunk_bytes = min(floor(field_bytes/2),1048576)
checkpoint_disk_bytes = checkpoint_count*field_bytes
historical_ceiling = (s+1)*field_bytes+comparison_chunk_bytes.
```

Tests derive every expected value without calling the production
schedule/formula helpers. Public-policy tests cover all six admitted explicit
calibration triples and representative production square-root policies.
`M=s-1` is an explicit rejection test because it has `s>M`. Separate pure
schedule-arithmetic tests cover `M=s,s+1,2s-1,2s,2s+1`, including divisible
and final-partial-segment cases, without weakening the admitted-policy model.

## Scratch and raw-file protocol

Each checkpointed request supplies one absolute, lexically canonical,
nonexistent scratch root whose parent is an existing nonsymlink directory.
After the cumulative job call is consumed, the scratch adapter starts at `/`
and traverses every requested parent component through retained directory file
descriptors using `O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC`, recording every
device/inode identity. It creates the root with `mkdirat`, fsyncs the parent
descriptor, opens the new root with the same flags, and verifies its identity.
All later operations use the retained root descriptor; ancestor replacement or
symlink races cannot redirect writes or cleanup. Tests race replacement and
symlink insertion at every ancestor before and after creation, inject an
interruption before parent `fsync`, and require an external witness to remain
byte-identical.

Descriptor safety alone does not preserve the requested pathname identity.
Immediately before accepted-record publication and again before returning
same-process authority, repeat the no-follow component walk from `/` and
require every component plus the lexical root to match the retained identity
chain. Any absence, symlink, rename, or replacement mismatch is an operational
failure and cannot return authoritative success. Race tests require both an
unchanged external witness and no authoritative result under the rejected
case. The fixed successful layout is:

```text
<scratch>/segment-checkpoints/state-00000000.c16
<scratch>/segment-checkpoints/state-<step:08d>.c16
<scratch>/segment-checkpoints/checkpoint-manifest.json
<scratch>/adjoint-precleanup.json
<scratch>/adjoint-result.json
```

The two adjoint records coexist only between accepted-record durability and
pre-cleanup-record removal. The final successful layout contains only
`adjoint-result.json`.

Failures use `<scratch>/adjoint-failure.json`. Unique `.<name>.tmp-*` files
may exist only during an atomic write. A raw checkpoint is headerless C-order
`<c16` and exactly `field_bytes` long. The manifest records relative path,
role, step, shape, dtype, layout, raw/no-header format, length, and SHA-256 in
schedule order. No checkpoint set is readable before the complete manifest is
durable.

Every raw or JSON writer performs unique temporary creation, complete write,
flush, file `fsync`, atomic replace while the file descriptor remains open,
parent-directory `fsync`, then close. The raw writer streams a registered
memoryview that aliases exactly the accepted-state field; it never calls
`tobytes()` or creates another full-field payload. An incomplete temporary or
manifest-free raw set is never a reload source.

Before and after every segment, recursive scratch inventory must equal the
phase-specific allowlist. Any symlink, nonregular file where a file is
required, missing path, duplicate step, undeclared path, wrong payload length,
or wrong aggregate raw byte count fails closed.

On success, `adjoint-precleanup.json` is written and validated before the
segment directory is removed. It is required pass evidence, not standalone
authority. After checkpoint unlinking, segment-directory `fsync`, directory
removal, and scratch-root `fsync`, the evaluator atomically writes and fsyncs
`adjoint-result.json` with `lifecycle="accepted"`, removes the pre-cleanup
record, fsyncs the scratch root, and validates the exact final inventory
`{adjoint-result.json}`. The evaluator returns an authoritative same-process
adjoint result only after that sequence, using its retained terminal and
initial-covector snapshots, expected result digest, and a nonserializable
evaluator-held capability. A crash after either record is durable, during
deletion, or before the final root `fsync` returns no accepted adjoint result.

The disk loader parses a durable result only as non-authoritative audit
evidence. It never reconstructs or returns covector coefficients and cannot
prove authorship or that a directory `fsync` completed before a crash. A
fabricated one-file inventory therefore cannot become an accepted adjoint
result.

Failures are a discriminated union. Deterministic failures cover nonfinite or
structural data, checkpoint corruption, and completed-call counter mismatch.
Operational failures cover scratch preflight, filesystem/I/O, cleanup, and
interruption. A typed failure record is written when possible. All remaining
forensic scratch is retained because partial cleanup cannot be reversed; the
cleanup-failure allowlist permits the pre-cleanup result, accepted record when
already written, operational failure
record, and only those segment files that remain. Neither record is an
optimizer restart source.

Every filesystem mutation, including exclusive scratch-root creation, goes
through the single typed scratch adapter. It accepts only normalized relative
paths and anchors open/create/replace/unlink/mkdir/rmdir operations to the root
with Linux directory-relative descriptors and the preceding no-follow walk.
Missing `dir_fd`, `O_NOFOLLOW`, `O_CLOEXEC`, or directory-fsync support is a
typed preflight failure after the cumulative call counter is consumed; it never
falls back to unrestricted path mutation. The adapter rejects absolute paths,
`..`, symlinks, and boundary escapes and exposes no unrestricted path writer.
Tests require an attempted write, temporary file, or replacement outside the
root to fail.

## Numerical algorithm

The initial accepted state is `canonical(project(request_state))`. Every step
terminal is `canonical(integrator_terminal)` with no second projection, and
every returned covector is `canonical(integrator_covector)` with no second
projection. The internally recomputed terminal uses the same canonicalization
before comparison. Structural checks inspect their input and never repair it.
Forward evolution holds one current state and writes only scheduled registered
memoryviews; writing must not create a dedicated checkpoint array or
full-field bytes copy.

The terminal state passes counted structural validation. Direct curl/Parseval
produces `J`, its raw digest is retained, and the existing positive-sign
terminal covector is formed. No immutable terminal snapshot remains resident
during segment reversal.

The evaluator retains the immutable manifest model created by the forward pass
and its SHA-256 in memory. A disk manifest is never its own authority: every
reread must match that retained digest exactly. The evaluator separately binds

```text
optimized_initial_digest =
  SHA256(raw request optimized_initial_field bytes)
accepted_initial_digest =
  SHA256(canonical(project(optimized_initial_field)) bytes).
```

Checkpoint zero must equal `accepted_initial_digest`; it is not required to
equal `optimized_initial_digest`. The objective record continues to bind the
original optimized-field digest. Before the first adjoint call, independently
recompute the accepted initial state from the retained request in one
registered `accepted_initial_replay` buffer and require its raw bytes and
digest to equal checkpoint zero. Discard that buffer before loading the first
reverse-segment left endpoint. The manifest context digest must
equal the request context digest, and checkpoint `M` must equal the retained
terminal digest and objective record. A coherently replaced checkpoint graph
or disk manifest therefore fails before reversal. A dense regression fixture
requires the two initial digests to differ and verifies their deterministic
relation.

For each descending adjacent checkpoint pair `[left,right]`:

1. verify retained-manifest/file identity and load only `left` with `readinto`
   on one preallocated C-order `<c16` ndarray, never `read_bytes()` followed by
   `frombuffer()`;
2. regenerate and retain accepted states `left..right`, at most `s+1`;
3. stream raw `right` through one reusable bytearray of the exact comparison
   chunk size while checking its length, SHA-256, and byte equality with the
   regenerated endpoint;
4. perform no adjoint step in the segment before that comparison passes;
5. reverse `right-1..left` through existing `step_with_adjoint`;
6. canonicalize each covector and require the internally recomputed terminal
   to equal the corresponding regenerated accepted state in raw bytes; and
7. discard all segment states before loading the next left checkpoint.

The corruption-timing guarantee is segment-local: checkpoint zero, an interior
checkpoint, and checkpoint `M` mutations are each rejected before any adjoint
step in the affected segment and always before adjoint-result acceptance. It does not
claim that a mutation in an as-yet-unvisited interior segment is detected
before adjoint work in a later segment.

After all segments, validate the initial covector structurally. Reload the
final raw checkpoint directly into the single `terminal_state_snapshot`
allocation role, without first allocating it under `checkpoint_load`; reverse
left endpoints therefore account for exactly `C-1` checkpoint-load events.
Construct the initial-adjoint-covector snapshot outside the historical segment
phase, bind the transient and durable results, durably write the pre-cleanup
result, then clean the segments and cross the strict final-inventory acceptance
boundary.

## Counted transforms

A Packet 2-local `CountingSpectralOperators` observes every trajectory
`forward`, `inverse_real`, and structural inverse transform. A local IFRK4
subclass installs it without modifying the shared solver. Operator and
integrator construction is lazy and occurs only after the mutually exclusive
lowest call counter has been consumed. No direct uncounted `np.fft.fftn` or
`np.fft.ifftn` is allowed in the evaluator boundary. Tests independently spy
on the underlying NumPy FFT functions and require their calls to equal the
typed FFT evidence.

For step count `M`, freeze:

| Call | Forward FFT | Inverse FFT | Total |
|---|---:|---:|---:|
| state-only | `4M` | `8M+2` | `12M+2` |
| state-tangent | `8M` | `24M+4` | `32M+4` |
| checkpointed-adjoint | `20M` | `36M+4` | `56M+4` |

The constants are structural checks: initial/terminal for state-only;
initial-state/initial-tangent/terminal-state/terminal-tangent for tangent; and
initial-state/terminal-state/terminal-covector/final-initial-covector for
adjoint.
Checkpointed adjoint
contains `M` original state steps, `M` explicit regeneration steps, and `M`
adjoint steps whose solver routine itself recomputes the forward state.

Expected counts are source-derived literals. Observed counters never define or
update them. Every expected or observed `+1/-1` mutant must fail. Full formulas
apply to successful completed calls. A failed call records and validates its
append-only observed low-level event trace and still consumes its trajectory-
call counter; early corruption is not relabeled a counter mismatch merely
because it stops before `M` steps. Typed failure phases and progress coordinates
locate preflight, lazy construction, initial validation, forward step/write,
terminal validation, manifest/endpoint validation, segment regeneration,
adjoint step, result durability, and cleanup. Tests independently freeze the
expected event-trace prefix at every injected failure boundary and reject every
expected-prefix `+1/-1` mutant. A production failure preserves observed partial
counters without claiming a universal source-derived prefix formula.

## Registered allocation taxonomy

An allocation event means a full retained payload entering a registered role,
not every ephemeral NumPy arithmetic temporary.

| Event | state-only | state-tangent | checkpointed-adjoint |
|---|---:|---:|---:|
| `accepted_state` | `M+1` | `M+1` | `M+1` |
| `checkpoint_load` | `0` | `0` | `C-1` |
| `regenerated_state` | `0` | `0` | `M` |
| `comparison_chunk` | `0` | `0` | `1` |
| `terminal_state_snapshot` | `1` | `1` | `1` |
| `terminal_tangent_snapshot` | `0` | `1` | `0` |
| `accepted_initial_replay` | `0` | `0` | `1` |
| `initial_adjoint_covector_snapshot` | `0` | `0` | `1` |
| `raw_checkpoint_file` | `0` | `0` | `C` |

Typed metadata is inventoried but is not accepted-state payload. RK stages,
tangent and covector working fields, FFT temporaries, and spectral setup arrays
are named RSS roles without exact allocation-event counts.

`G2JobCallLedger` belongs to the evaluator context and accumulates for the
entire job. It increments the mutually exclusive call kind before preflight,
scratch creation, operator/integrator construction, allocation, or numerical
work; a failed call remains consumed. `G2PerCallOperationTrace` starts empty for
each call and records FFT, allocation, state-step, reverse-step, and failure-
prefix events. `G2FixtureRenderTrace` is separate and enters neither trajectory
evidence stream. The evaluator context contains only an inert scratch-adapter
factory until after the job call is consumed.

The scratch adapter and per-call allocation registry are context-managed. A
`finally` boundary closes every ancestor, parent, root, file, and temporary
descriptor and releases every internal backing-object reference on success,
deterministic failure, operational failure, cleanup failure, or interruption.
The persistent job ledger retains scalar evidence only. Repeated-success and
every injected-failure tests require a stable `/proc/self/fd` count and zero
retained per-call full-field references after each return or propagation; the
transient result's explicitly returned snapshots are not registry references.

The common snapshot allocation carries a discriminated semantic role without
copying its coefficient payload. Only the `objective_enstrophy` result factory
may expose that snapshot as `terminal_enstrophy_gradient`; the
`calibration_probe` factory exposes it only as `calibration_initial_covector`.
Optimizer-facing models reject the calibration result type. A hostile relabel
or attempted calibration-to-geometry feed must fail.

During reversal:

```text
live accepted-state buffers <= s+1
live comparison buffers = 1
live comparison bytes = comparison_chunk_bytes
resident historical bytes <= historical_ceiling
raw checkpoint count = C
raw checkpoint bytes = C*field_bytes.
```

Register every ndarray/base/memoryview/bytearray span and every immutable
`bytes` object by identity and exact length; resolve memoryview aliases through
their backing object and deduplicate aliases by underlying address and byte
span. Each accepted-state array must have exact
shape/dtype/layout, an exact one-field backing span, and storage distinct from
every other live accepted state. Permit writer views only when they alias
exactly one registered accepted state, and permit exactly one comparison
bytearray of the frozen chunk size. Permit terminal-snapshot bytes only after
segment history has been discarded. Reject additional backing payloads,
oversized bases, accumulated views or fragments, memmaps, caches, relabeled
roles, and unregistered history. Scratch inventory rejects undeclared raw
history. Packet 2 fresh-process RSS sentinels cover opaque solver working
allocations and named hidden-history mutants; later cost measurement has a
separate resource role.

The N=24 storage sentinels use one frozen deterministic, dense, nonzero
nonlinear state, tangent, and terminal covector shared across all three
schedules. For role seeds `2026090401`, `2026090402`, and `2026090403`, create
`np.random.Generator(np.random.PCG64(seed))`, draw one C-order
`standard_normal((3,24,24,24), dtype=np.float64)` physical field, apply the
counted normalized forward transform and Leray projection, multiply by
`1e-4`, then whole-complex-zero canonicalize. The configuration has `N=24`,
`nu=0.01`, side length `1.0`, `dt=1e-4`, seed `20260904`, no active-bandwidth
shortcut, and the frozen `1e-12` absolute and relative tolerances; only `M`
and `T=M*dt` vary. The recipe and independently computed raw identities are
test literals, and tests require nonzero projected nonlinear and linearized
responses so a zero/sparse data shortcut cannot satisfy the storage gate.
Role seed `2026090401` is the common request state for all three call kinds.
Role seed `2026090402` is the initial tangent for `state_tangent`. Role seed
`2026090403` is the registered terminal probe for the `calibration_probe`
checkpointed-adjoint variant; N=24 checkpointed sentinels may not substitute
the objective-enstrophy terminal covector or leave the third fixture unused.

Fixture rendering completes before the public trajectory call and FFT-spy
window begins. `G2FixtureRenderTrace` counts its transforms separately. It does
not enter the cumulative `G2JobCallLedger` or a `G2PerCallOperationTrace`.
Every evaluator call receives a fresh per-call trace, while the job ledger
continues accumulating. The NumPy FFT spy window covers the complete evaluator
call and result validation but not fixture or request construction. The
preceding data-only request gate makes that exclusion observable and safe.

All three N=24 storage sentinels run in fresh child processes during Packet 2.
They require the exact registered historical ceiling, raw file count and bytes,
and scratch inventory. Stacked-array, `.tobytes()`, `bytes(memoryview)`, memmap,
raw-file, and cache mutants must fail through registered accounting, scratch
inventory, or a fresh-process peak-RSS comparison; Packet 2 does not postpone
these hostile tests to later resource benchmarking.

For an intentionally unregistered history mutant, freeze hidden payload
`H=(M+1)*field_bytes`. Immediately before the public evaluator call, the mutant
allocates and page-touches every byte page, then retains the full payload
continuously through identical pre-call, in-call, and post-evaluation
synchronization barriers and the final sample. Tests assert that the payload is
still live at every barrier. The child reports Linux
`resource.getrusage(RUSAGE_SELF).ru_maxrss` in KiB. Baseline and mutant use the
same fixture, thread limits, environment, lifecycle phase, barriers, and fresh-
process launcher. Require

```text
mutant_peak_rss_kib - baseline_peak_rss_kib >= floor(H/(2*1024)).
```

Unavailable Linux sampling, page-size discovery, synchronization, or expected
separation is a test failure. Exact registered accounting remains primary; RSS
is the independent oracle for deliberately unregistered immutable-bytes,
stacked-array, and cache mutants.

## Red-green sequence

1. policy discrimination, extra-field rejection, exact/partial schedules,
   independent byte formulas, and a trajectory digest that changes or rejects
   every mutated forward-map literal;
2. raw headerless checkpoint round trip and metadata reconstruction;
3. truncation, append, NumPy header, path/shape/dtype/layout/step/hash,
   missing/duplicate/swapped/symlink/nonregular/nonfinite corruption;
4. incoherent one-ULP SHA failure and coherent rehashed endpoint failure,
   including an active `+0.0 -> -0.0` byte mutation, plus coordinated rehashed
   alternate checkpoint-graph and whole-manifest replacement failures before
   any adjoint in the affected segment and before adjoint-result acceptance;
5. writer crash injection at temporary write, flush, file fsync, replace,
   directory fsync, pre-cleanup/result durability, each cleanup phase, and
   final-root fsync; standalone loading remains non-authoritative and no
   partial-cleanup state produces a same-process accepted adjoint result;
   every-ancestor replacement/symlink races and pre-parent-fsync interruption
   also produce no authority or external witness mutation;
6. objective binding and rejection of supplied/stale/swapped/wrong-time,
   wrong-config, wrong-terminal, and one-ULP objective evidence, plus
   discriminator mismatch and calibration-covector relabeling through a whole
   result, copied snapshot, copied bytes, and `as_array()` reconstruction;
   optimizer-facing capability tests mutate or coherently swap `u_0`, `z_0`,
   context, objective record, accepted payload/result digest, and token, while
   accepting exact byte-identical `model_copy` and `model_construct`
   reconstructions with the identical registered capability; fault injection
   immediately before and after registration and during final resource cleanup
   captures any local token/result, requires registry cardinality to return to
   baseline, and proves the captured value is rejected; job-context closure
   invalidates all previously accepted capabilities;
7. exact Gate 8B terminal/initial-covector parity at strides `1`, `9`, `80`;
8. proof that right-endpoint comparison precedes the first affected adjoint
   step;
9. fresh-process N=24 storage sentinels `(M,s)=(16,4),(64,8),(144,12)`, frozen
   dense fixture nonlinearity, and every named stacked-array, full-field
   `.tobytes()`, `bytes(memoryview)`, memmap, raw-file, cache, and data-shortcut
   mutant;
10. actual call/step/FFT/allocation counters, lazy construction after call
    consumption, equality with independently spied NumPy FFT calls, typed
    failure-phase/progress traces, and every complete or injected-prefix
    `+1/-1` mutant; repeated success and every injected failure also restore
    the file-descriptor baseline and release all internal field references;
11. independent tangent/adjoint pairing at relative error `<=1e-11`;
12. centered manifold objective differences at
    `epsilon=(1e-3,3e-4,1e-4,3e-5,1e-5)`, with primary `1e-4 <=1e-6`, at
    least one adjacent `<=1e-5`, and the frozen nonvacuity check.

Both derivative gates use the middle Gate 8B schedule
`N=32, nu=0.01, T=0.02, dt=0.00025, M=80`. For the arbitrary transpose gate,
invoke only `calibration_probe`, with `h_0=nonlinear_direction_hat` and
`z_T=connected_rank_three_probe_hat`. With
`h_T=D Phi_T(u_0) h_0` and `z_0=D Phi_T(u_0)^* z_T`, define

```text
pair_scale = max(
  |<z_T,h_T>_L2|, |<z_0,h_0>_L2|,
  ||z_T||_L2 ||h_T||_L2, ||z_0||_L2 ||h_0||_L2, 1e-30)
```

Require pairing relative error `<=1e-11` and
`min(|<z_T,h_T>|,|<z_0,h_0>|)/pair_scale >= 1e-10`.

The manifold finite-difference gate invokes only `objective_enstrophy` and uses
the sealed Gate 8B raw manifold direction obtained by applying `DR_E0(u_0,0)` to
`nonlinear_direction_hat` and normalizing by the sealed Gate 8B construction.
For each registered epsilon,

```text
d_fd = (J(R_E0(u_0,+epsilon*d))-J(R_E0(u_0,-epsilon*d)))/(2*epsilon)
d_adj = <a_0,d>_L2
fd_error = |d_fd-d_adj|/max(|d_fd|,|d_adj|,1e-30).
```

Require the primary and adjacent tolerances already stated and
`|d_adj|/max(J,1e-30) >= 1e-10`. Retain both signed endpoint objectives.

Red evidence must be a failing assertion against an implemented public
boundary, never a collection/import failure. Gate 8B supplies the full-history
parity oracle only in tests. Tests independently derive schedule and count
expectations.

## Verification

The focused functional gate is the existing optimizer tests plus the new
evaluator test module. Adjacent tests are `test_spectral.py` and
`test_time_integration.py`. Ruff, formatting, strict mypy, `git diff --check`,
and a zero-result evaluator-source search for experiment imports, `np.save`,
`np.savez`, `np.memmap`, full-field `.tobytes()`, `Path.read_bytes()`, and
unregistered `np.fft` calls are mandatory. The Python and Pydantic scanners are
rerun on the live package; any delta in owned paths must be explained.

Packet 2 stops after exact parity, bounded-storage, corruption, transpose, and
centered-difference gates pass and independent hostile review approves the
final hashes. Gate 8C production and every source-anchor run remain forbidden.

## Falsifier and ceiling

The packet fails if the public evaluator accepts caller-supplied objective,
terminal, gradient, history, or cache data; if any incoherent stale or modified
result passes reconstruction; if evaluator-owned terminal provenance fails
independent forward replay; if any raw mutation reaches an adjoint step in its
affected segment or reaches adjoint-result acceptance before detection; if exact
parity changes; if an owned history-capable allocation, scratch file, or
filesystem mutation escapes accounting; if a counter mutant passes; or if a
result is accepted before its evidence is durable and cleanup has produced the
exact one-file final inventory.

Passing Packet 2 proves only a bounded-memory implementation of the already
verified finite-dimensional discrete objective gradient. It proves no
optimizer convergence, source reproduction, continuum statement, singularity,
regularity, or Clay case.

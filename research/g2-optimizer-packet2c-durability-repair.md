# G2 Packet 2C: scratch durability and audit-only recovery

Status: frozen preregistration; implementation blocked pending accepted Packet 2B hashes

Date: 2026-09-05

Frozen dependencies:

- parent Packet 2 design SHA-256
  `da4d181f4e4dcc2c3f8e7e292c61db7d873131068cb0682fe39d1a794ed08704`;
- Packet 2B preregistration SHA-256
  `587704e22de873450b6905306edd4805d76d41bbed5ec67fbbe7da383935ed60`;
- Repair 2A base commit `661ef47`.

The implementation base is not frozen yet. Packet 2C implementation may begin
only after Packet 2B has passed its complete gate and its accepted source,
model, type, and test hashes have been recorded. Packet 2B and Packet 2C own the
same paths and may not be implemented concurrently.

This packet closes only scratch containment, durability ordering, descriptor
cleanup, crash-state interpretation, and audit-only disk inspection. It does
not authorize the optimizer, a resource-only Gate 8C benchmark, Gate 8C
production, an `E0=50` source-anchor trajectory, or a Clay claim.

## Ownership and frozen names

The future implementation worker may modify only:

- `src/ns_persistence/types.py`;
- `src/ns_persistence/g2_optimizer_models.py`;
- `src/ns_persistence/g2_optimizer_evaluator.py`; and
- `tests/test_g2_optimizer_evaluator.py`.

It may not modify this preregistration, the audit or journal, shared spectral or
time-integration code, Packet 1 geometry, or sealed Gate 8A/8B code or
artifacts. It must preserve the accepted Packet 2B mathematical fields,
objective bits, terminal and initial covectors, reverse-step digests,
transform/allocation evidence, transpose result, finite-difference result, and
resource evidence.

The existing production names retained by this packet are
`G2OperationalAdjointFailure`, `G2DeterministicAdjointFailure`,
`G2PrecleanupAdjointRecord`, `G2AcceptedAdjointEnvelope`,
`G2AdjointCapability`, `G2ScratchEvidence`, and `_ScratchAdapter`. New semantic
aliases and strict frozen Pydantic v2 evidence variants must be added before
their use, but this preregistration does not preselect their Python class or
function names. No dataclass, `TypedDict`, `NamedTuple`, untyped dictionary, or
callable field in a public request is permitted. Every new function obeys the
five-argument rule.

Test fault hooks are private implementation seams. They are installed by tests
through the adapter boundary or its context-owned inert factory after the
cumulative call is consumed. They are never request fields, serialized data,
or production authority.

## Boundary order and platform preflight

Every checkpointed call has this initial order:

1. consume the mutually exclusive cumulative `checkpointed_adjoint` call;
2. revalidate the complete preconstructed request from dumped Python data;
3. perform signature checks and the real requested-parent traversal and
   directory-fsync probes;
4. construct and enter the scratch descriptor boundary, then finish the real
   feature-specific probes inside that root; and
5. only then construct the schedule, spectral operators, integrator,
   allocation registry, or any numerical payload.

Platform preflight must establish Linux semantics and actual runtime support
for:

- `O_DIRECTORY`, `O_NOFOLLOW`, `O_CLOEXEC`, and `O_EXCL`;
- directory-relative `open`, `stat`, `mkdir`, `unlink`, `rmdir`, and
  source/destination-relative `replace`;
- no-follow stat and descriptor-based directory scanning;
- `readv`, file `fsync`, and a successful actual `fsync` of an opened
  directory; and
- `/proc/self/fd` for the mandatory descriptor gate.

Support is decided feature by feature from the real callable signature and an
actual successful call, not from universal membership in
`os.supports_dir_fd`. That set may be recorded only as corroboration for APIs
that CPython advertises through it. In particular, lack of membership for
`os.replace` or `os.scandir` is not rejection evidence: on the required runtime
`os.replace` accepts and executes `src_dir_fd` and `dst_dir_fd`, and
`os.scandir(fd)` executes successfully, although neither callable belongs to
`os.supports_dir_fd`.

The original broad preflight wording is narrowed in exactly two ways:

1. signatures, flags, non-mutating operations, requested-parent traversal, and
   a real parent-directory `fsync` are proven before requested-root creation;
   mutating capabilities are proven immediately after creation and before any
   numerical work; and
2. an unsupported pre-root check creates no requested root, but a failure while
   live mutation qualification is in progress may leave the requested root and
   exact stage-reachable probe debris as non-authoritative forensic state.

Linux exposes no atomic create-and-open-directory operation at this boundary:
directory-relative `mkdir` returns before the new directory can be opened with
`openat` semantics. Packet 2C therefore freezes one threat-model precondition.
From immediately before requested-root mkdir until the returned name has been
opened with `O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC`, checked with `fstat`, and adopted
as the retained root, the already retained requested parent is caller-controlled
and exclusive: no same-privilege actor may rename, remove, replace, or create the
requested leaf. This is a scope precondition, not a property inferred from mode
bits or pathname checks. The integration fixture owns that parent and uses an
explicit barrier to prove that its test mutators are quiescent during adoption.
A call whose environment cannot establish this precondition cannot cite Packet
2C authority.

Packet 2C makes no race-resistance claim for the interval between successful
mkdir and retained-root open. Removing that precondition would require the
caller to supply an already-open trusted directory capability under a different
public boundary; such an interface is outside this packet. After adoption, the
adapter is the sole authorized mutator inside the mode-`0700` root, and all
component-race gates below resume against retained descriptors.

The first phase performs the real no-follow open/stat traversal of the requested
existing parent and an actual directory `fsync`. Signature, flag, `/proc`, or
this pre-root phase failing is an operational pre-root failure after call
consumption. It invokes no requested-root `mkdir`, creates no probe artifact,
constructs no integrator, performs no FFT, and has only the operational
exception and consumed job ledger as evidence.

The second phase creates the requested root relative to the retained parent,
fsyncs that parent, opens the root without following links, and verifies the
retained root descriptor under the frozen exclusivity precondition. Before any
numerical object is constructed, one private probe inside that root performs
actual directory-relative mkdir, immediately fsyncs the root, opens and verifies
the probe directory, then performs exclusive temporary-file creation, complete
stream write and flush, no-follow stat/open, file `fsync`, same-directory
`replace` with both directory-fd keywords while the file descriptor remains
open, probe-directory `fsync`, descriptor-based `scandir`, positive `readv`,
unlink, rmdir, and final root-directory `fsync`. No probe file creation may
precede the root fsync that makes the probe-directory entry durable. Successful
qualification ends with an independently derived empty-root inventory after the
final root fsync. All probe paths remain inside the requested retained root;
preflight never creates a sibling probe or any separate path outside the
request.

Every mutating qualification operation has distinct before-call and
after-success fault points, so the last completed boundary is unambiguous. On
the first ordinary qualification failure, the adapter stops all destructive
mutation, exhaustively closes its descriptors, and retains this exact visible
inventory:

| Last completed qualification boundary | Retained ordinary-failure inventory | Process-loss durability claim |
|---|---|---|
| before requested-root mkdir call | no requested root | none exists |
| requested-root mkdir returned, parent fsync incomplete | requested root | root may be present or absent after crash |
| requested-parent fsync complete, retained-root open or identity check incomplete/failed | requested root; no trusted root descriptor | root creation is durable |
| retained-root open and identity complete | empty requested root | root creation is durable |
| private probe-directory mkdir returned, root fsync incomplete | requested root plus probe directory | probe entry durability is not claimed |
| root fsync complete, retained probe-directory open or identity check incomplete/failed | requested root plus empty probe directory; no trusted probe descriptor | probe entry is durable |
| retained probe-directory open and identity complete | requested root plus empty probe directory | probe entry is durable |
| exclusive probe temporary created or partly written | same plus probe temporary | temporary name or content durability is not claimed |
| stream flush and temporary-file fsync complete | same plus complete probe temporary | file data is fsynced; name durability is not claimed |
| replace complete, probe-directory fsync incomplete | probe destination replaces temporary | replacement durability is not claimed |
| probe-directory fsync, scan, and readv complete | probe destination only | destination entry and fsynced payload are durable |
| probe-destination unlink complete | empty probe directory | unlink durability is not claimed |
| probe-directory rmdir complete, root fsync incomplete | empty requested root | removal durability is not claimed |
| final root fsync and independent empty inventory complete | empty requested root | mutation qualification succeeded |

An abrupt process exit may expose only a filesystem-valid namespace state
permitted by the last completed directory-fsync boundary; visibility after
process loss is never promoted to proof of an uncompleted durability step. This
is not a power-loss persistence claim. A live qualification failure constructs
no numerical object and returns no authority. Because the atomic-writer
qualification is not committed until the final root fsync and empty-inventory
check complete, no durable failure record is required or attempted before that
boundary. The operational exception, consumed job ledger, stage ledger, and
audit-only inspection of any remnants are the only evidence.

Every before-call and after-success qualification point is tested once with an
ordinary exception, once with `KeyboardInterrupt` as the `BaseException` case,
and once in a spawned child that invokes `os._exit`. The parent derives the
observed inventory through its independent read-only descriptors, checks it
against the table and last durable boundary, and proves that no numerical-work
or authority marker exists. A test that merely trusts the production stage
ledger is not a pass.

The consumed call is never retried. If live qualification leaves the requested
root, a later evaluator request naming the same path is rejected by the
existing-root gate; no probe remnant is a reload, resume, recovery, or cleanup
input. External removal followed by a new job is a new identity, not a retry.
Neither phase may fall back to path-based filesystem mutation.

The scratch semantic type validates raw input without filesystem I/O before
`Path` normalization can erase lexical defects. It accepts one absolute
canonical POSIX lexical path. It rejects a relative or empty path, `/`, NUL,
`.` or `..` components, repeated separators, a trailing separator, and a
double-leading separator. A caller that already converted a string to a
canonical `Path` is judged by that canonical value; raw string inputs are
judged before coercion. Only the post-consumption runtime preflight checks that
every ancestor and parent is an existing nonsymlink directory and that the leaf
does not exist. Request construction therefore remains data-only.

One required-runtime regression first records that
`os.replace not in os.supports_dir_fd`,
`os.scandir not in os.supports_dir_fd`, and
`os.rename in os.supports_dir_fd`; it then executes the real replace and
descriptor-scan probes and requires preflight success. A mutant that requires
all supported operations to appear in `os.supports_dir_fd` must falsely reject
that control and is killed. Other preflight mutants independently remove each
required flag or directory-relative capability, alter a required signature,
substitute a no-op directory `fsync`, claim support while the real call fails,
construct the integrator early, accept an existing root, leave probe debris
after successful qualification, destructively clean debris after a failed
qualification, attempt a failure record before atomic-writer qualification, or
fall back to unrestricted paths. Every mutant must fail the public boundary
with exactly one consumed adjoint call and no numerical work.

## Retained descriptor and pathname identity contract

The mutable adapter and the audit-only reader share one descriptor traversal
mechanism, not a root-creating API. The common mechanism:

1. opens `/` with `O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC`;
2. opens each requested component relative to the retained preceding
   descriptor with the same flags;
3. records the component spelling and `st_dev/st_ino` obtained from the opened
   descriptor;
4. retains the descriptors required to anchor later work; and
5. reopens and compares the complete name/device/inode chain when pathname
   identity is revalidated.

For a new mutable root, the adapter proves the leaf absent, creates it with mode
`0700` relative to its retained parent, fsyncs that parent, opens the leaf
without following links, records its identity, and verifies that the retained
root is a directory. This sequence is conditional on the frozen exclusive-
parent adoption precondition and does not claim atomic protection across mkdir
and open. A requested-parent-fsync success followed by root-open or identity
failure leaves a durable requested root but no trusted root descriptor and no
failure-record obligation. All operations after successful adoption start from
the retained root descriptor. Normalized relative paths are nonempty and reject
absolute paths, `.`, `..`, empty components, and boundary escape.

Every child directory created beneath the adopted root has the same mandatory
durability prefix: directory-relative mkdir, immediate scratch-root fsync, then
no-follow open and identity verification. Packet 2C has exactly two child-
directory roles, the qualification probe directory and
`segment-checkpoints`. No file may be created within either child before its
creation fsync succeeds. Both roles have before-call and after-success fault
points for mkdir, root fsync, child open, and child identity verification.
Before root fsync, an ordinary failure retains the visible child but makes no
durability claim; after root fsync, the empty child entry is durable. Failure to
open or verify a durably created child retains it as forensic state and creates
no authority.

The audit-only reader opens an existing root without mutation and exposes no
write, replace, unlink, mkdir, rmdir, repair, or cleanup method. Reusing the
root-creating adapter entry path for audit loading is a failure.

Two complete pathname-identity walks are mandatory on successful evaluation:

- after precleanup durability and raw cleanup, immediately before
  `adjoint-result.json` publication; and
- after accepted-file durability, precleanup removal, final root fsync, final
  inventory, and accepted-record reread, as the last pathname operation before
  adapter exit and capability registration.

Absence, symlink substitution, directory replacement, rename, spelling drift,
or any device/inode mismatch is operational failure. A visible accepted file is
not authority after such a failure.

## Componentwise race matrix

Real race tests use a path of the form
`/tmp/<retained-anchor>/level-a/level-b/requested-parent/scratch-leaf`. The
test creates and independently opens `<retained-anchor>` before evaluator entry.
`/`, `/tmp`, and `<retained-anchor>` are the retained immutable prefix: the test
must not rename, replace, or symlink-substitute them while the evaluator is
live. This grants no production trust exception; the adapter records and later
checks their spelling and device/inode identity exactly like every other
component.

Every test-owned component of the requested path below the anchor (`level-a`,
`level-b`, the requested parent, and, once created, the scratch leaf) receives
both a real directory-replacement attack and a symlink-substitution attack. The
original is renamed through a test-harness retained descriptor, and its lexical
name is replaced either by a different directory or by a symlink to a
separately opened external directory containing a frozen witness file. No
attack mutates `/`, `/tmp`, an unrelated system-owned prefix, or the retained
anchor. The injection points are:

| Race point | Components attacked | Required observation |
|---|---|---|
| retained chain complete, before leaf absence/create | `level-a`, `level-b`, requested parent | creation remains anchored to the retained original parent; later identity check fails |
| root open and identified, before first checkpoint write | `level-a`, `level-b`, requested parent, scratch leaf | writes remain under retained descriptors; no write reaches substitute |
| immediately before first final identity walk | `level-a`, `level-b`, requested parent, scratch leaf | first walk rejects before accepted publication |
| immediately after first walk, before accepted writer | `level-a`, `level-b`, requested parent, scratch leaf | second walk rejects; any visible accepted record remains audit-only |
| immediately before second final identity walk | `level-a`, `level-b`, requested parent, scratch leaf | second walk rejects before capability registration |

The missing row between requested-root mkdir return and retained-root
open/identity is intentional. A same-privilege mutation there violates the
exclusive-parent precondition and is not claimed to be detected. No test,
result, or review may describe that interval as race-hardened. Every listed
attack after `root open and identified` remains mandatory.

Every case requires an operational outcome, no returned or registered usable
capability, no mutation of the external witness, and writes confined to the
retained original tree. Tests restore and dispose of their own renamed test
directories only after all evaluator descriptors are closed.

The real replacement matrix is supplemented, not replaced, by non-mutating
component-index fault injection. At the initial traversal and at each complete
pathname revalidation, a test hook targets every component ordinal, including
`/`, `/tmp`, the retained anchor, all test-owned descendants, the requested
parent, and the scratch leaf when it exists. One case substitutes a mismatching
device/inode observation immediately after the real open/stat; another raises a
component-specific syscall error at the same production traversal step. The
stage ledger must identify the exact spelling and ordinal reached, and each case
must produce operational failure with no usable authority. This proves the
production loop indexes and checks the immutable prefix without authorizing a
dangerous system-directory mutation.

Race mutants omit one component, compare names without device/inode, follow a
symlink, check only the leaf, drop either final walk, redirect one operation to
the lexical path, special-case the retained prefix as trusted, or
publish/register authority after a mismatch. Explicit case-count locks cover
both real attacks for every mutable descendant and both non-mutating injections
for every component ordinal at every applicable traversal. Each mutant must
fail a live boundary.

## Atomic writer and temporary cleanup

The same atomic writer protocol applies to raw checkpoints, the checkpoint
manifest, `adjoint-precleanup.json`, `adjoint-result.json`, and
`adjoint-failure.json`:

1. open the normalized parent from a retained descriptor;
2. create one unique same-directory `.<leaf>.tmp-*` regular file with
   `O_WRONLY|O_CREAT|O_EXCL|O_NOFOLLOW|O_CLOEXEC` and mode `0600`;
3. stream the complete payload, handling short positive writes and rejecting
   zero progress;
4. invoke an actual observable stream flush; a synthetic stage label is not a
   flush;
5. fsync the open file;
6. atomically replace the destination in the same retained directory while the
   temporary file descriptor is still open;
7. fsync the parent directory; and
8. close the file and parent descriptors.

The raw writer accepts only Packet 2B's live registered-state token and streams
its exact full-span memoryview. It creates no full-field bytes object. JSON
reads and writes retain the existing bounded-record ceiling of `4_194_304`
bytes. A file visible after replace but before successful parent fsync is not
durable evidence and can never produce authority in that call.

Before replacement, any ordinary exception or caught `BaseException` performs
best-effort temporary unlink followed by parent-directory fsync.
`FileNotFoundError` for an already absent temporary is tolerated. A secondary
unlink, fsync, or close failure never masks the primary exception; it is
retained as structured secondary evidence. If there is no primary exception, a
cleanup error becomes the operational failure. Once replacement has occurred,
error handling never deletes or rolls back the destination. `os._exit` runs no
Python cleanup or failure writer. An interrupted temporary is never a reload,
resume, or audit authority source.

## Atomic writer fault matrix

The stage labels below are test identifiers, not frozen public API names. Every
`yes` cell participates in the complete cross-product gate defined below.

| Stage | Raw | Manifest | Precleanup | Accepted | Failure record | Required result |
|---|---:|---:|---:|---:|---:|---|
| parent open | yes | yes | yes | yes | yes | no destination transition; no authority |
| exclusive temporary open | yes | yes | yes | yes | yes | no overwrite or boundary escape |
| first, middle, and final write | yes | yes | yes | yes | yes | short writes complete; zero/error fails |
| stream flush | yes | yes | yes | yes | yes | failure precedes file fsync/replace |
| file fsync | yes | yes | yes | yes | yes | failure precedes replace |
| replace while file descriptor open | yes | yes | yes | yes | yes | descriptor is demonstrably open at hook |
| parent-directory fsync | yes | yes | yes | yes | yes | visible destination remains nonauthoritative |
| file close | yes | yes | yes | yes | yes | real Linux close consumes the descriptor before injected post-close failure; every other descriptor still closes |
| temporary unlink after primary failure | yes | yes | yes | yes | yes | cleanup error cannot replace primary |
| cleanup directory fsync | yes | yes | yes | yes | yes | leftover temporary is forensic only |

For ordinary injected exceptions after live mutation qualification succeeds,
the adapter attempts its specified local cleanup, writes
`G2OperationalAdjointFailure` when the retained root remains trusted and the
failure writer succeeds, restores descriptor/reference baselines, and
propagates. Pre-root and live-qualification failures instead follow the
record-free rules above. Failure-record injection is one-shot when the test
needs to observe the original failure record path; a separate injection keeps
the failure writer broken and proves that inability to record failure still
cannot create authority.

Every `yes` cell is a cross-product gate over all five writer roles, its exact
substage, fault position, and failure kind. The write row expands to separate
first, middle, and final positive-write substages. Each substage has a
before-call hook and an after-success hook. At both positions tests inject:

- one ordinary exception;
- one `KeyboardInterrupt` as the required caught-`BaseException` case; and
- one spawned-child `os._exit`.

The test module freezes the resulting explicit case table and separately locks
its case count. For each role, an independent harness defines `phase_prefix` as
the exact inventory valid before that writer begins. Required namespace states
are:

| Last successful writer substage | State added to `phase_prefix` |
|---|---|
| before parent or temporary open | nothing |
| temporary open through stream flush and file fsync | exactly one role-named temporary; destination absent |
| replace | destination present; temporary absent; destination durability not yet claimed |
| parent-directory fsync | same destination, now at the role's durability boundary |
| real file close | same namespace; captured payload descriptor is closed |
| failure-cleanup temporary unlink | temporary absent; removal durability not yet claimed |
| failure-cleanup directory fsync | temporary absence is at its durability boundary |

The before-call expectation is exactly the state after the preceding successful
substage; the after-success expectation is exactly the row for the invoked
substage. Independent directory-descriptor inventory, file length, bytes, and
digest checks establish both. For ordinary exceptions and `KeyboardInterrupt`,
the final observed state additionally reflects the specified local cleanup and,
when eligible, the separately tested operational-failure writer. Failure of the
failure-record role never recursively invokes another failure writer. For
`os._exit`, no local cleanup or failure record is permitted: the parent must see
the exact before- or after-hook namespace left by the child.

The spawned `os._exit` cases prove only abrupt-process behavior, namespace
ordering, and the absence of Python `finally` execution. They do not emulate
power loss, storage-cache loss, filesystem recovery, or persistence across a
machine crash. File and directory persistence claims come only from the frozen
fsync ordering and injected fsync success/failure boundaries.

Close-failure injection never replaces `os.close` with a stub that merely
raises. The mandatory post-close fault calls the real Linux `os.close` exactly
once, clears adapter ownership, confirms the captured descriptor returns
`EBADF`, and only then raises the injected `OSError`. A separate pre-close
`KeyboardInterrupt` hardening case proves the surrounding `finally` path still
performs exactly one real close and yields the same `EBADF`; it must not double-
close a descriptor number that the kernel has reused. Foreign witness
descriptors remain open and unchanged in both cases.

Mutants remove `O_EXCL`, reuse a stale temporary, accept zero-progress writes,
skip or reorder flush/fsync/replace, close before replace, perform cross-
directory replacement, skip parent fsync, delete a replaced destination, mask
the primary exception, accept a leftover temporary as input, or call a direct
path API. Every mutant is killed at the writer or public evaluator boundary.

## Exhaustive descriptor cleanup

Descriptor cleanup always attempts every open temporary, payload, child,
root, parent, and ancestor descriptor even when an earlier close fails. Each is
closed at most once, all internal references are cleared, and cleanup order is
deterministic. With a primary exception, later cleanup failures are attached as
secondary evidence. Without a primary exception, the first cleanup failure is
the operational error and later failures remain attached.

For every adapter-owned descriptor role, the close-failure hook is post-close:
it invokes the real Linux close once, removes the descriptor from the ownership
registry, verifies `EBADF`, and then raises. First, middle, and last cleanup
positions are covered. The separate pre-close-`KeyboardInterrupt` case enters
the real finally path and also performs exactly one close. A fake close that
raises while leaving the descriptor live, a retained stale integer, or a second
close of a potentially reused integer fails the gate.

Best effort applies to descriptor closure and the current atomic temporary. It
does not authorize broad deletion of durable forensic scratch. After the first
raw-cleanup mutation fails, destructive cleanup stops because partial deletion
cannot be reversed. The remaining phase-valid raw files, manifest,
precleanup/accepted record if already present, and failure evidence are
retained.

Descriptor tests combine three independent checks:

- `/proc/self/fd` cardinality returns to its forced-collection baseline;
- separately opened foreign witness descriptors remain open with unchanged
  device/inode and content; and
- every descriptor captured as adapter-owned returns `EBADF` after exit.

Count equality alone is not a pass. Repeated success, deterministic failure,
operational failure, `KeyboardInterrupt`, writer failure, inventory failure,
every cleanup stage, and injected close failure all run the three checks. A
mutant that leaks one adapter descriptor while closing an unrelated descriptor
must fail.

## Cleanup and final-publication fault matrix

The successful Packet 2B resource order is retained. Let `P` denote the durable
precleanup record, `A` the accepted record, `M` the manifest, and `S(R,M)` the
segment directory containing the ordered remaining raw-checkpoint suffix `R`
and manifest. These symbols describe independently inspected namespace state,
not production reports.

Every non-writer semantic instance below has the same mandatory six-case cross-
product:

```text
fault position = before call | after successful call
failure kind   = OSError | KeyboardInterrupt | spawned os._exit
```

An ordinary or `KeyboardInterrupt` case must preserve its exact raised
classification and may add exactly the separately verified operational-failure
record when that writer succeeds. The broken-failure-writer companion retains
only the base inventory. `os._exit` has no raised classification: the parent
asserts only the exact before/after namespace, process exit status, external
witness, and absence of same-process authority. All after-success hooks run
after the real operation has completed but before the next boundary.

| Boundary | Semantic instances | Before-call base inventory | After-success base inventory and state |
|---|---:|---|---|
| segment-directory mkdir | 1 | qualified empty root | visible `S(empty,none)`; creation durability not claimed |
| scratch-root fsync after segment creation | 1 | visible `S(empty,none)` | durable `S(empty,none)` |
| retained segment-directory open/identity | 1 | durable `S(empty,none)` | same namespace with trusted segment descriptor; no checkpoint file before success |
| checkpoint unlink | 3: first, interior, last | `P + S(R_i,M)` | `P + S(R_(i+1),M)`; destructive cleanup stops at injected failure |
| checkpoint-manifest unlink | 1 | `P + S(empty,M)` | `P + S(empty,none)`; unlink durability not claimed |
| segment-directory fsync after unlinks | 1 | `P + S(empty,none)` | same namespace; checkpoint and manifest removals durable |
| segment-directory rmdir | 1 | `P + S(empty,none)` | `P`; directory removal durability not claimed |
| scratch-root fsync after segment removal | 1 | `P` | `P`; segment removal durable |
| first full pathname revalidation | 1 | `P` | `P`; identity check complete |
| accepted-record atomic writer | 12 writer substages | writer matrix above | after complete writer: durable `P + A`; intermediate states use the writer table |
| precleanup unlink | 1 | durable `P + A` | visible `A`; unlink durability not claimed |
| final scratch-root fsync | 1 | visible `A` | durable `A` and durable precleanup removal |
| final exact inventory | 1 | durable `A` | same namespace; exact accepted-only inventory confirmed |
| accepted-record reread/strict validation | 1 | durable `A` | same namespace; exact bytes and strict model confirmed |
| second full pathname revalidation | 1 | durable `A` | same namespace; complete path identity confirmed |
| adapter exit/descriptor close | 3: first, middle, last | durable `A` plus owned descriptors | durable `A`; each successful close consumes exactly its real descriptor |
| capability registration | 3: eligibility, registry insertion, result handoff | durable `A`; no usable returned authority | same namespace; ordinary/BaseException failure rolls back the exact token, while process exit leaves no live process authority |

`R_i` is independently derived for a fresh case at the selected first,
interior, or last checkpoint. The after-success checkpoint case includes the
successful unlink before the injected fault and therefore advances to the exact
next suffix. Non-mutating validation faults retain their namespace while still
distinguishing before-call from after-success stage evidence. Existing
component-mismatch, syscall, truncation, append, one-ULP, coherent-replacement,
extra, missing, symlink, and nonregular mutants remain mandatory in addition to
this exception/exit cross-product.

The accepted-writer row reuses, without duplicating, the accepted role's twelve
substage rows from the atomic-writer matrix. Descriptor-exit cases obey the real-
close rules above. Capability registration exposes the three named semantic
instances separately; after registry insertion, ordinary and `KeyboardInterrupt`
faults must revoke the inserted token before propagation. An `os._exit` after
insertion ends the process and permits only audit-only inspection of `A`; it is
not assigned an exception classification or a restart capability.

The frozen count lock is:

```text
nonwriter semantic instances = 22
nonwriter lifecycle cases = 22 * 2 positions * 3 failure kinds = 132
accepted-writer lifecycle cases = 12 substages * 2 positions * 3 failure kinds = 72
cleanup/final-publication lifecycle cases = 132 + 72 = 204
```

The test module materializes all `204` cases from explicit immutable tables and
asserts all three counts independently before execution. The full atomic-writer
suite remains `5 roles * 12 substages * 2 positions * 3 failure kinds = 360`
cases; its accepted-role `72` are referenced by, not rerun for, the lifecycle
count. Removing, merging, xfail-marking, or deselecting one case is a gate
failure.

An accepted record written during a failed call is never removed merely to make
the directory look unaccepted. The operational failure record and exact
forensic inventory reveal the failure. `G2DeterministicAdjointFailure` remains
for structural/nonfinite inputs, checkpoint corruption, and completed-call
counter mismatch. Pre-root and live-qualification failures are operational but
record-free. After atomic-writer qualification succeeds, pathname, filesystem,
writer, fsync, cleanup, interruption, and descriptor failures use
`G2OperationalAdjointFailure` whenever a trusted root permits a durable record.
The failure evidence must discriminate the exact semantic substage from the
existing broad phase; the Python evidence-model name is left to implementation
review.

## Two-record lifecycle and abrupt-process oracle

This lifecycle begins only after successful live mutation qualification.
Pre-root failures and qualification remnants are governed exclusively by the
earlier qualification table and never enter the two-record state machine. The
exact lifecycle is:

| Last completed durability boundary | Permitted scratch state | Same-process authority |
|---|---|---|
| live mutation qualification complete | empty requested root | none |
| segment-directory mkdir returned, scratch-root fsync incomplete | visible empty segment directory; creation durability not claimed | none |
| scratch-root fsync complete, retained segment open or identity check incomplete/failed | durable empty segment directory; no trusted segment descriptor | none |
| retained segment open and identity complete | durable empty segment directory | none |
| before complete manifest durability | raw subset and possibly one interrupted temporary | none |
| complete manifest durable | segment directory, exactly `C` raw checkpoints, manifest | none |
| precleanup durable | complete segment set plus precleanup | none |
| partial raw cleanup | precleanup plus the exact remaining forensic segment suffix | none |
| segment removed and scratch root fsynced | precleanup only | none |
| accepted temporary-file fsync complete, replace complete, destination-parent fsync not complete | precleanup and possibly accepted | none |
| accepted parent fsync complete | precleanup and accepted coexist | none |
| precleanup unlinked but final root fsync incomplete | accepted may be visible | none |
| final root fsync, exact inventory, accepted reread, second pathname check | accepted only | eligible but not yet registered |
| capability registration complete and evaluator returns | accepted only | authoritative only in that live evaluator context |

The two records coexist only between accepted-record durability and durable
precleanup removal. The final successful inventory is exactly
`("adjoint-result.json",)`. A failure record may coexist only with the
phase-valid forensic state left by its failing boundary. A unique temporary may
remain only after an actual interruption or failed best-effort cleanup and is
always forensic.

Each lifecycle boundary is tested three times:

1. a raised ordinary exception tests typed classification, failure-record
   attempts, registry/reference cleanup, and descriptor cleanup;
2. a raised `KeyboardInterrupt` exercises the `BaseException` cleanup path; and
3. a fresh spawned child invokes `os._exit` at the boundary so Python `finally`
   blocks do not run, while the parent inspects the resulting directory through
   its own descriptors.

The child sends only a small stage token over a control channel outside scratch
from the invoked hook before exiting. It sends no result field or checkpoint
bytes. The parent requires the expected nonzero exit, exact phase-valid
inventory, an unchanged external witness, and an audit-only loader outcome. A
spawned-exit test never treats process visibility as proof that an omitted
fsync completed. It is an abrupt-process and namespace oracle, not a simulated
power-loss or filesystem-recovery test.

Lifecycle mutants publish capability from precleanup, delete precleanup before
accepted durability, accept both records as final, accept a visible but
unfsynced result, infer power-loss persistence from `os._exit`, continue cleanup
after its first failure, manufacture success from a failure record, or retain a
capability after registration throws. All must fail.

## Audit-only loader boundary

Packet 2C adds one public read-only inspection boundary, with final Python names
chosen during implementation review. Its input is one typed canonical existing
scratch root. Its output is a discriminated strict frozen Pydantic union whose
authority field is exactly the literal `"audit_only"`.

The union distinguishes at least:

- final accepted-record presence;
- precleanup or partial-cleanup state;
- accepted-plus-precleanup crash state;
- typed failure and its forensic inventory; and
- invalid, corrupt, temporary-bearing, or otherwise incomplete state.

The loader uses only the read-only retained descriptor mechanism, bounded
regular-file reads, strict `model_validate_json`, canonical inventory, direct
SHA-256 computation, and a final complete pathname-identity check. It may
return observed lifecycle, inventory, record kind, failure kind/phase/substage,
file digest, payload digest, and scalar metadata. It explicitly states that
prior file or directory fsync cannot be proven after process loss.

It never returns or reconstructs a Fourier field, immutable Fourier snapshot,
terminal state, terminal covector, initial covector,
`G2AcceptedAdjointEnvelope` as authority, either transient adjoint result type,
or `G2AdjointCapability`. It accepts no evaluator context, registers no token,
performs no write or cleanup, and is never a reload, resume, optimizer, or
geometry input.

A syntactically and digest-coherent fabricated one-file accepted inventory can
at most produce audit-only metadata. A copied record whose embedded scratch
identity differs is flagged, but even a coherently rehashed copy never becomes
authority. Passing the audit union, its `model_copy`, or a `model_construct`
variant to optimizer-facing geometry must fail before numerical work. Tests
snapshot complete inventory and file bytes before and after every loader call
and require exact equality.

Loader mutants reuse the root-creating adapter, follow a symlink, use a direct
path read, ignore extra files, repair/delete a temporary, return coefficients,
return a capability-bearing result, register a capability, claim durability,
or promote accepted-only disk state to same-process authority. Every mutant
must fail a live loader, type, or optimizer boundary.

## Nonvacuous test requirements

Every injected stage is proven reached by a test-owned scalar stage ledger. A
test that fails before its intended hook, during collection, or during import is
not red evidence. For each mutant the unmutated control passes the identical
path and reaches the same hook.

Independent tests never use production self-reports as their sole oracle. They
open scratch through their own retained directory descriptor and derive:

- exact phase-valid path names and file types;
- raw checkpoint count, individual length, and aggregate bytes;
- absence of symlinks and nonregular paths;
- file and payload digests;
- unchanged external witness identity and bytes;
- consumed cumulative call count;
- absence of a registered usable capability; and
- exact final accepted-only inventory on success.

All component-race, writer-stage, cleanup-stage, lifecycle, loader, and
descriptor mutants are parameterized from explicit frozen case tables in the
test module. Removing one row from a parameter table changes a separately
asserted expected case count and fails. Fault hooks cannot alter public request
serialization or the scientific trajectory.

## Verification commands

The final accepted hashes must pass, from the repository root:

```bash
uv run pytest tests/test_g2_optimizer_evaluator.py -q
uv run pytest tests/test_g2_optimizer.py tests/test_spectral.py tests/test_time_integration.py -q
uv run ruff check src tests
uv run ruff format --check src tests
uv run mypy --strict src tests
git diff --check
uv run python local-tools/python_scanner.py src --output /tmp/g2-packet2c-python-scan.json
uv run python local-tools/pydantic_scanner.py src --output /tmp/g2-packet2c-pydantic-scan.json
```

The scanner outputs are reviewed against the accepted Packet 2B baseline; an
owned-path delta must be explained. Fresh-process crash and descriptor tests
run serially on Linux and never skip for absent `/proc` or required syscall
support.

These source searches are mandatory:

```bash
rg -n '(\.write_bytes|\.read_bytes|shutil\.|tempfile\.|np\.save|np\.savez|np\.memmap)' src/ns_persistence/g2_optimizer_evaluator.py
rg -n --pcre2 '(?<!os\.)\bopen\(' src/ns_persistence/g2_optimizer_evaluator.py
rg -n '(ns_persistence\.experiments|g2_adjoint_manifold)' src/ns_persistence/g2_optimizer_evaluator.py
rg -n '(^|[[:space:]])from os import|(^|[[:space:]])import os as' src/ns_persistence/g2_optimizer_evaluator.py
rg -n 'os\.(open|close|stat|fstat|scandir|read|readv|write|writev|fdopen|fsync|mkdir|unlink|rmdir|replace|rename)\b' src/ns_persistence/g2_optimizer_evaluator.py
rg -n 'os\.(writev|rename)\b' src/ns_persistence/g2_optimizer_evaluator.py
```

The first four searches and the final zero-return search must return zero.
Every hit from the complete OS filesystem inventory is classified in a frozen
reviewed line inventory. The exhaustive production classification is:

| API | Permitted production locus and operand |
|---|---|
| `os.open` | mutable adapter or common read-only descriptor traversal/reader; only the initial `/` open may be absolute, and every other open is a normalized relative name with retained `dir_fd` |
| `os.close` | mutable-adapter or read-only-reader ownership registry; exactly one close per owned descriptor |
| `os.stat` | mutable adapter or common read-only traversal; normalized relative name, retained `dir_fd`, and `follow_symlinks=False` |
| `os.fstat` | mutable adapter or common read-only traversal/reader; owned open descriptor only |
| `os.scandir` | mutable adapter or audit-only reader; retained directory descriptor only |
| `os.read` | mutable adapter or audit-only reader; owned open regular-file descriptor and bounded requested length only |
| `os.readv` | mutable adapter or audit-only reader; owned open regular-file descriptor and bounded registered destination views only |
| `os.write` | mutable adapter only; owned atomic-writer or qualification-probe descriptor with short-write and zero-progress handling |
| `os.writev` | forbidden; the zero-return search is mandatory |
| `os.fdopen` | mutable atomic-writer/probe boundary only, solely to perform the observable stream flush, with `closefd=False` so the adapter registry still owns and closes the descriptor exactly once |
| `os.fsync` | mutable adapter only; owned regular-file or retained directory descriptor at the frozen durability boundary |
| `os.mkdir` | mutable adapter only; normalized relative name and retained parent `dir_fd` |
| `os.unlink` | mutable adapter only; normalized relative name and retained parent `dir_fd` |
| `os.rmdir` | mutable adapter only; normalized relative name and retained parent `dir_fd` |
| `os.replace` | mutable adapter only; normalized source and destination names with the same retained directory descriptor supplied as both `src_dir_fd` and `dst_dir_fd` |
| `os.rename` | forbidden; the zero-return search is mandatory |

The audit-only reader and shared read-only traversal expose no write, mutation,
`fdopen`, or `fsync` path. Test code may use the same APIs only in independent
fixture/oracle infrastructure; those calls are separately inventoried and can
never satisfy a production-locus assertion. A mutant that moves one listed
call outside its allowed adapter/reader locus, passes an absolute pathname,
omits `dir_fd`, enables link following, supplies an unowned descriptor, changes
`fdopen(closefd=False)`, introduces a forbidden call, or hides a call behind an
alias must fail the static inventory and a live boundary test.

## Falsifier and ceiling

Packet 2C fails if a platform/preflight fault performs numerical work; any
post-adoption path or symlink race redirects an operation or mutates the
external witness; a test claims protection during the excluded mkdir-to-open
adoption gap; a child directory receives a file before its root fsync; an
internal descriptor survives; a foreign descriptor is closed; a close-failure
test raises without first consuming the real descriptor; an atomic stage is
skipped or reordered; any writer role/substage lacks ordinary-exception,
`BaseException`, or abrupt-process coverage at both hook positions; a secondary
cleanup error masks the primary; a partial-cleanup state is erased or promoted;
either final pathname check is omitted; any state before final inventory and
capability registration returns authority; an `os._exit` state is treated as a
power-loss persistence test; the audit loader writes, repairs, returns
coefficients or capability, or feeds optimizer geometry; a fault-matrix row is
absent; the cleanup/final-publication table does not materialize exactly `22`
nonwriter instances, `132` nonwriter cases, `72` accepted-writer cases, and
`204` total lifecycle cases while the full writer table remains exactly `360`;
or any accepted Packet 2B mathematical or resource output changes.

The root-adoption precondition is a proof ceiling. A same-privilege actor with
write access to the retained parent can replace the requested leaf after mkdir
and before open, and Packet 2C does not prove detection of that substitution. If
exclusive caller control cannot be established for that interval, the packet's
scratch-confinement result is falsified for that deployment and no Packet 2C
authority may be claimed. Removing this ceiling requires a caller-supplied,
already-open trusted directory capability and a separately reviewed public
boundary; it is not deferred implementation inside this packet.

Conditional on the exclusive-parent adoption precondition, passing Packet 2C
proves only that this finite-dimensional evaluator confines its named scratch
operations to retained descriptors after root adoption, follows the frozen
durability and cleanup state machine under the enumerated faults, and exposes
disk remnants only as non-authoritative audit evidence. Packet 2 authority
still waits for final counter/corruption closure and independent hostile review.
Clay door: none.

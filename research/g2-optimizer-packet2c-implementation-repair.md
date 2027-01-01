# G2 Packet 2C implementation repair: nonvacuous durability evidence

Status: frozen implementation-repair contract; implementation authorized

Date: 2026-09-05

## Purpose and binding state

This contract repairs the first Packet 2C implementation candidate. It does not
reinterpret that candidate's green tests as acceptance. The candidate passed
`1132` evaluator tests and `105` adjacent optimizer, spectral, and time-
integration tests, but two independent hostile reviews returned `NO-GO`. They
reproduced authority, public-boundary, digest, syscall-observation, descriptor,
and matrix-oracle defects which those green runs did not detect.

The rejected implementation is preserved at repository commit
`abb74cb160b6327a832f1aaf408d7655907cd31d`. Its exact owned-path hashes are:

- `src/ns_persistence/types.py`:
  `fb2db85d0c4a0dd58a5bb4488192e2113ff0679b519c17357030ff556c2955b6`;
- `src/ns_persistence/g2_optimizer_models.py`:
  `f1f0e1a967243f1f7ac2ae5ca5ee52c59d0afb263b3909cbe2f6245578694edf`;
- `src/ns_persistence/g2_optimizer_evaluator.py`:
  `23c2ef52ded8859724f9089f25db4dd126d71841491daad656609f44c283f015`;
  and
- `tests/test_g2_optimizer_evaluator.py`:
  `e659dbe0e974ec5b3d7c0e23e904825175da7e6825686e7f10375df074899f71`.

The governing frozen inputs remain:

- Packet 2C durability preregistration SHA-256
  `582c44e437df8390d2535693754464602ec9d68b43d0429e9092e9afee2f0100`;
  and
- Packet 2C accepted-base Amendment 1 SHA-256
  `c85398517a6dca66ca4cedeba98d44a4a5b62208b62d03d6f685e8f73087eccd`.

This document supersedes those inputs only where it explicitly strengthens an
oracle, corrects a false reuse of a matrix row, or adds the single governed
`os.dup` locus below. Every other frozen boundary, count, threat-model
precondition, durability order, failure ceiling, and nonclaim survives.

## Ownership and preserved invariants

Repair implementation may change exactly these four paths and no others:

1. `src/ns_persistence/types.py`;
2. `src/ns_persistence/g2_optimizer_models.py`;
3. `src/ns_persistence/g2_optimizer_evaluator.py`; and
4. `tests/test_g2_optimizer_evaluator.py`.

No implementation edit may touch a plan, audit, journal, solver, spectral
operator, time integrator, optimizer, source anchor, or sealed Gate 8A/8B
artifact. Documentation review and implementation are serial phases. No second
writer may edit an owned path during the implementation phase.

The repair must preserve Packet 2B's exact mathematical and scientific map,
including objective bytes, terminal and initial covectors, reverse-step
digests, projection order, transpose and finite-difference evidence, transform
and allocation counts, storage/RSS evidence, process behavior, private receipt
and reservation order, digest-bound capability commit, reconstruction
compatibility, and next-call invalidation. The repair cannot run an optimizer
or issue an authority-bearing result from disk.

## Universal nonvacuity rule

Every negative test needs a positive control using the same production entry
point, phase prefix, fixtures, and independent oracle. Each injection records:

- the expected production role, semantic stage, and real operation;
- exactly one selector match;
- the actual operation trace immediately before and after the target;
- exactly one consumed public call wherever this contract names the evaluator
  boundary; and
- the independent postcondition on bytes, namespace, descriptors, authority,
  and numerical-construction counters.

A failure before the selected target is not a pass. A stage label without an
observed real operation is not a pass. A private helper substituted for a named
public boundary is not a pass. A case count without exact set equality and
uniqueness is not a pass. A production report used as its own oracle is not a
pass.

## R1: raw authority and role-correct atomic writes

`_ScratchAdapter.write_atomic` must reject a path ending in `.c16` before any
filesystem operation. It remains the bounded canonical-JSON route for the four
small-record roles only. Before any filesystem operation it must infer the
exact role from the exact canonical path, strict-validate the bytes as that
role's model, reserialize the model canonically, and require byte equality.
Manifest, precleanup, accepted, and failure paths accept only
`G2CheckpointManifest`, `G2PrecleanupAdjointRecord`,
`G2AcceptedAdjointEnvelope`, and the strict adjoint-failure union respectively.
Wrong-model valid JSON, semantically equivalent but noncanonical JSON, invalid
JSON, a mismatched path, and an unknown path are mandatory pre-mutation
rejections. The rejected behavior

```python
adapter.write_atomic("segment-checkpoints/state-00000000.c16", b"unregistered")
```

is a mandatory red control.

A raw checkpoint may reach `_write_atomic_view` only through
`write_registered_checkpoint` with the live Packet 2B registry, exact call and
state tokens, exact raw-file token and path, exact owning field, and registry-
managed full-span alias. The written span must cover the registered field from
byte zero through `field.nbytes`; no full-field `bytes`, `bytearray`, copied
array, unregistered memoryview, sliced span, stale token, released token,
foreign registry, wrong state token, or wrong path may pass.

All `360` writer cases must consume exactly one public
`evaluate_checkpointed_adjoint` call and reach their selected real production
occurrence. Direct adapter tests may supplement this matrix but cannot count
toward it. The public cases enter through their actual role path:

- raw uses the live registered checkpoint route;
- manifest writes strict canonical `G2CheckpointManifest` bytes after the
  complete valid raw set exists;
- precleanup writes strict canonical `G2PrecleanupAdjointRecord` bytes after a
  durable manifest and complete valid raw set exist;
- accepted writes strict canonical `G2AcceptedAdjointEnvelope` bytes from the
  durable precleanup state `P` defined in R5; and
- failure record is triggered by one public evaluator primary failure at a
  frozen phase-valid state, then injects the selected failure-record writer
  substage while preserving the primary and ordered secondary evidence.

Required mutants restore generic raw acceptance, swap a valid model onto the
wrong path, accept recoded equivalent JSON, substitute a copied field,
manufacture full-field bytes, bypass registration, transplant a token, reuse a
released token, or mismatch path/state/registry. Every mutant must fail before
durable raw publication or authority creation.

## R2: actual syscall and durability observation

A test-owned observer must wrap and delegate to the real callable. Independent
records must identify completion, descriptor identity, operands, and order for:

- exclusive temporary-file open;
- every positive `os.write` call;
- the actual stream `flush()`;
- file `fsync`;
- same-directory `replace` while the payload descriptor remains open;
- containing-directory `fsync`;
- failure cleanup `unlink` and cleanup-directory `fsync`; and
- every real descriptor close.

The `os.fdopen` observer must prove `closefd=False`, the exact registry-owned
descriptor, one explicit `flush()` call, and continued registry ownership after
the stream wrapper exits. The qualification writer and five-role writer need
separate observations. Synthetic barriers may select injection sites; they may
not stand in for the operation evidence.

For a `before` injection, the selected real operation is absent. For an
`after` injection, it completed exactly once and after every required
predecessor. Required mutation controls omit, duplicate, or reorder the flush;
omit or reorder each fsync; fsync the wrong descriptor; close before replace;
replace across directories; delete the real call while retaining its stage
labels; and return zero from `os.write`.

The atomic-writer zero-progress test must first complete live adapter
qualification, then install the zero-write patch, then call the selected writer
route. It must prove an atomic-writer write hook was reached and reject the
operation without publication. Qualification zero progress is a separate
public-evaluator case and cannot satisfy this gate.

Abrupt children may transmit only a bounded typed token containing the
selected stage, one consumed-call flag when applicable, no-numerics counters,
and the operation prefix observed before `os._exit`. They may not transmit a
Fourier field, checkpoint payload, or other large bytes.

## R3: independent retained-descriptor filesystem oracle

The tests must implement an oracle which does not call a production inventory,
audit, digest, or pathname helper. It must:

1. open and retain its own immutable anchor before evaluator entry;
2. traverse each component with directory-relative no-follow operations;
3. retain directory descriptors while observations are made;
4. inventory each directory with `os.scandir(fd)`;
5. open every file relative to its retained parent;
6. prove spelling, regular/directory type, device, inode, length, exact bytes
   for bounded JSON, and streaming SHA-256 for raw checkpoints;
7. revalidate the complete pathname identity after observation; and
8. close every oracle-owned descriptor exactly once.

No acceptance assertion after evaluator entry may use `Path.rglob`,
`Path.read_bytes`, lexical reopening, or a production inventory as the evidence
for namespace, bytes, identity, or digest. `Path` may still construct the
initial test request before the retained oracle anchor is opened.

Raw hashing is sequential and bounded: one fixed-size buffer and one raw file
descriptor at a time. Every surviving raw path, length, dtype, shape, layout,
format, and SHA-256 must match the strict manifest and an independently frozen
expected digest. Aggregate count or byte length is insufficient. Same-length
one-byte corruption and a same-size wrong-file substitution are mandatory red
controls.

The independent positive oracle is the canonical objective-adjoint request
used by the Packet 2C lifecycle matrix: grid `6`, viscosity `0.01`, final time
`0.002`, time step `0.0005` with numerator
`1152921504606847` and denominator `2305843009213693952`, four steps, side
length `1.0`, seed `20260904`, no active bandwidth, absolute and relative
tolerances `1e-12`, the frozen integrating-factor RK4/rotational-Leray/strict-
dealiasing conventions, production-sqrt checkpoint policy, objective-
enstrophy covector, field id `packet2c_lifecycle`, target enstrophy `100.0`, and
structure tolerance `1e-12`. Its optimized request snapshot has shape
`(3,6,6,6)`, dtype `<c16`, and SHA-256
`5cd499fd0a3c9b53cc400ad4c7f4908e34b9973feffbad5c95827c8f70a85687`.
The separately projected and canonicalized accepted initial state has the same
shape and dtype but SHA-256
`6598a05221e1a8226541711a068ca75a89b3ba9836eab05a2807a864be1e05e6`,
which is exactly the step-zero raw checkpoint digest. Tests freeze and assert
both identities; they may not substitute the request snapshot for the accepted
state.

For those exact inputs, the trajectory-context, schedule, and canonical
manifest SHA-256 values are respectively
`bf9599ce04db6b912e8b865ba7920ad3c89bf273cecd0774ba921e2185abd0ab`,
`e1016384496a399c02ec9917f3de4888536f56a8cbbe218d83a05b4b42b8d0c1`,
and `3d44e33eb44270f44b8538e827686c62d04b009377f65839c01b0ee59d46836f`.
The independently frozen raw tuple is:

| step | path | bytes | SHA-256 |
|---:|---|---:|---|
| 0 | `segment-checkpoints/state-00000000.c16` | 10368 | `6598a05221e1a8226541711a068ca75a89b3ba9836eab05a2807a864be1e05e6` |
| 2 | `segment-checkpoints/state-00000002.c16` | 10368 | `f80f09f98090845407b3792e07b565bf92577fc22244a4a1dddde375ea01fa38` |
| 4 | `segment-checkpoints/state-00000004.c16` | 10368 | `008ef6ce01246f571f80f2874ae0b79608770d201d0b1099d92eebb589a67fd3` |

Tests encode this tuple as a literal independent of the manifest, failure
record, production metadata list, and parameter generator. Recomputing it from
the artifact under test is not an oracle. Exact Packet 2B science-preservation
tests must reproduce every value before it is used for Packet 2C state checks.

Every race mutation and restoration below the retained test anchor must also
use test-owned directory descriptors. Lexical `Path.rename` during a live race
is forbidden.

## R4: public 108-case qualification matrix

Every qualification case must call `evaluate_checkpointed_adjoint`; no case
may call `_ScratchAdapter` as its asserted boundary:

```text
18 qualification stages x 2 positions x 3 failure kinds = 108 unique cases
```

Each case proves exactly one checkpointed-adjoint call was consumed, complete
request revalidation preceded scratch access, and no schedule, spectral
operator, integrator, live-backing registry, FFT, numerical field, receipt,
reservation, result, or capability was constructed. No durable failure record
may be emitted for a scratch-qualification failure.

The retained-descriptor oracle distinguishes all of these states rather than
mapping them to one empty tuple:

- requested root absent;
- requested root present and empty;
- probe directory present and empty;
- probe temporary file present with its exact partial prefix; and
- replaced probe destination present with exact bytes.

Each case also proves the external witness unchanged. Any retained requested
root or probe remnant rejects same-root replay and resume. A pre-root failure
which leaves no root may permit a new evaluator call with a fresh call identity,
but the consumed failed call itself is never resumable. The abrupt child sends
the bounded stage/call/no-numerics token before exiting; the parent checks the
exact exit status and independently observes the namespace.

Required mutants call the adapter directly, construct an integrator early,
omit call consumption, issue a receipt or capability, emit a failure record,
conflate absent with existing-empty root, or retry retained debris.

## R5: exact role prefixes and the 360/204 lifecycle realization

The writer set must equal the independently constructed Cartesian product and
contain no duplicates:

```text
5 roles x 12 substages x 2 positions x 3 failure kinds = 360
```

The two cleanup substages remain target dimensions in all five roles but are
never writer primaries. Each such row first injects the frozen prerequisite
`file_fsync/after` `OSError` with exact message
`packet2c cleanup prerequisite` for that same role, then injects the selected
`cleanup_unlink` or `cleanup_fsync` position. For same-process `OSError` and
`KeyboardInterrupt` selected faults, the serialized or structured-note primary
remains that prerequisite and the selected cleanup fault is an ordered strict
secondary. For `os._exit`, the matrix failure-kind field describes the selected
cleanup injection, not a raised exception. The parent instead proves from the
bounded child token that the prerequisite was entered and the selected cleanup
hook was reached, then proves the exact namespace/prefix, exit status, and
absence of any post-exit record, note, or exception classification. Fabricating
structured secondary evidence after exit is a failure. This rule applies to
raw, manifest, precleanup, accepted, and failure-record roles and preserves the
360 key membership. Promoting either cleanup target to primary, omitting it,
changing the frozen prerequisite, or substituting another role is a failure.

The real starting state is role-specific:

- raw: an empty retained `segment-checkpoints/`, with the canonical step-zero
  accepted state, its live state token, and the live raw token for
  `segment-checkpoints/state-00000000.c16`;
- manifest: the directory plus exactly `C` valid manifest-ordered raw files;
- precleanup: the directory, complete valid raw set, and durable manifest;
- accepted: durable precleanup `P`, after raw/manifest/segment cleanup, the
  first pathname revalidation, and clean registry exit has produced exactly one
  pending call-bound receipt; and
- failure record: one public evaluator call forced to a canonical
  `initial_validation` primary failure after successful qualification and
  before segment creation, followed by the selected failure-record writer
  substage. The root is otherwise empty and the original validation failure
  remains primary.

The nonwriter set also equals its independently constructed Cartesian product
and contains no duplicates:

```text
22 nonwriter instances x 2 positions x 3 failure kinds = 132
accepted writer cases = 12 x 2 x 3 = 72
complete lifecycle set = 132 + the same 72 accepted cases = 204
```

Every one of the `204` lifecycle rows consumes exactly one public
`evaluate_checkpointed_adjoint` call and reaches its selected production
occurrence. The accepted `72` are the same public accepted-writer cases which
begin at `P`; counting empty-root helper cases a second time is forbidden. A
successful accepted write transitions `P` to `P+A` before later cleanup.
Each accepted-writer fault revokes that exact receipt and leaves no reservation,
result, committed capability, or handoff. Mutants which begin accepted writing
before receipt creation or retain the receipt after writer/finalization failure
are mandatory failures.

Every ordinary and `KeyboardInterrupt` lifecycle case asserts exact exception
class, broad phase, semantic substage including before/after position, primary
message, ordered secondary failures, operation/event prefix, progress, call
ledger, phase-valid base inventory, failure-record presence or exact reason it
could not be written, and absence of usable authority. Cleanup stops after the
first destructive raw-removal failure.

Every `os._exit` case asserts exact phase-valid inventory, selected nonzero
exit, unchanged witness, and an audit-only result. It does not claim same-
process descriptor closure. Required mutants use a constant phase/substage,
start accepted from an empty root, continue cleanup after a removal failure,
delete forensic remnants, publish visible accepted state early, or retain a
capability after any finalization failure.

## R6: exact audit lifecycle and digest validation

Write `D` for the retained `segment-checkpoints/` directory, `M` for its strict
manifest, `P` for the strict precleanup record, `A` for the strict accepted
record, and `R[j:]` for an exact suffix of the manifest-ordered raw checkpoint
list. Ignoring a phase-valid failure record for the moment, the only states
which may type as nonfailure audit results are:

```text
A exactly                                      -> accepted
P + A exactly, with identical payloads         -> accepted_and_precleanup
P exactly                                      -> precleanup
P + D, with D empty                            -> precleanup
P + D + M + R[j:], 0 <= j <= C                 -> precleanup
```

`P+D+M` is the `j=C` state after every raw was removed. Any raw requires `P`,
`D`, and `M`; remaining raws form one exact deletion suffix. A prefix, gap,
reordering, duplicate, extra raw, raw without manifest, or raw outside `D` is
invalid. `P+D` permits no manifest or raw. `P+A` permits no `D`, manifest, or
raw. `A` permits no artifact other than a phase-valid failure record. Any
temporary, symlink, nonregular path, unknown path, or state without `P`, `A`,
or a typed failure record is invalid.

For any `P` or `A`, strict validation must prove the embedded root equals the
inspected root and recompute its canonical payload digest. When `P` and `A`
coexist their payloads are identical. If `M` exists, strict validation must
prove:

- raw and canonical manifest SHA-256 equal `payload.retained_manifest_sha256`;
- `manifest.trajectory_context_sha256` equals
  `payload.trajectory_context.digest`;
- `manifest.schedule` equals `payload.checkpoint_schedule`; and
- every surviving raw file matches its metadata and the independent expected
  digest by a bounded streaming read.

Inventory and pathname identity are revalidated after all content reads and
before returning. The audit result carries only strict scalar/file metadata and
hashes, never bytes, arrays, reconstructed fields, context, receipt, or
capability.

The rejected failure schema is unconditionally insufficient: its free-form
`substage`, trace, progress, and ledger do not bind the scratch root, schedule,
raw metadata, raw digests, manifest state, fault position, or exact filesystem
prefix. The repair must replace that free-form substage evidence with the
following strict discriminated forensic structure. Names may follow repository
style, but the fields, variants, and validators are frozen here.

`failure_point` is a discriminated union with exactly six primary variants:

- `writer`: point kind, broad failure phase, one of raw, manifest, precleanup,
  or accepted primary-writer roles, one of the ten primary-eligible writer
  substages excluding `cleanup_unlink` and `cleanup_fsync`,
  `before|during|after`, and one strict coordinates object from the table below;
- `lifecycle`: point kind, broad failure phase, one of the exact sixteen
  record-eligible nonwriter instances from `segment_mkdir` through
  `second_pathname_revalidation`, `before|during|after`, and one strict
  coordinates object;
- `setup`: point kind, phase `scratch_preflight`, one of
  `integrator_construction`, `operator_construction`,
  `registry_configuration`, or `registry_entry`, `before|during|after`, and
  singleton coordinates;
- `computation`: point kind, broad phase, one finite computation substage from
  the complete table below, `before|during|after`, the exact append-only
  operation-trace event index and spelling last completed before failure, and
  one strict coordinates object;
- `finalization`: point kind, phase `cleanup`, one of
  `raw_token_release`, `comparison_token_release`, `covector_token_release`,
  `pending_output_construction`, `output_transfer_prepare`,
  `terminal_state_transfer`, `terminal_covector_transfer`,
  `initial_covector_transfer`, `output_transfer_completion`, `registry_exit`,
  `envelope_construction`, `accepted_write_confirmation`,
  `precleanup_removal_confirmation`, `accepted_fsync_confirmation`,
  `final_inventory_confirmation`, `accepted_reread_confirmation`,
  `pathname_revalidation_confirmation`, or `result_components_capture`, plus
  `before|during|after` and one strict coordinates object; and
- `resource_cleanup`: point kind, broad phase, one strict nonresource
  enclosing-operation variant, one strict alias- or descriptor-cleanup origin,
  and the exact enclosing coordinates.

`before` and `after` mean the injected barrier positions. `during` means the
real operation raised after its before barrier and before its after barrier.
The serialized failure record and `G2ScratchAuditFailure` carry this union,
not an unconstrained `NonblankText` substage. The union phase must equal the
outer failure phase. Writer role, substage, lifecycle instance, and coordinate
variant are mutually constrained by their named primary variant and the exact
applicability table below. Qualification points are record-free and cannot
appear.

The `resource_cleanup` primary is mandatory when an otherwise successful
operation first fails while releasing an alias or closing a descriptor. Its
enclosing-operation union cannot contain another resource-cleanup point and
has exactly these variants: `atomic_writer` with role, writer substage, and
coordinates; `checkpoint_io` with one of `registered_checkpoint_write`,
`registered_checkpoint_read`, or `registered_checkpoint_compare`, coordinates,
and writer substage only for a write slice; `lifecycle`, `setup`, `computation`,
and `finalization` with their
exact named instance and coordinates; and `failure_record_preparation` with
its exact preparation stage and singleton coordinates. Its cleanup-origin
union is exact:

- `alias_release` carries the semantic full or slice alias role, enclosing
  operation, `release_barrier_before|registry_release|release_barrier_after`,
  release ordinal within that operation, and the strict alias span union; and
- `descriptor_close` carries semantic descriptor role, retained device and
  inode, close ordinal within the enclosing operation, and one of
  `ownership_validation`, `close_barrier_before`, `os_close`,
  `ebadf_validation`, or `close_barrier_after`.

Enclosing-operation applicability is disjoint. Every alias release from a
registered checkpoint write, read, or comparison uses `checkpoint_io`; a write
slice additionally names its writer substage, while a full write alias and all
read/comparison aliases forbid that field. `atomic_writer` is legal only for a
descriptor cleanup inside the atomic writer. Descriptor cleanup inside a
registered read or comparison uses `checkpoint_io`; every other descriptor
cleanup uses the unique lifecycle, setup, computation, finalization, or
failure-record-preparation operation which owns it. The alternate encoding of
one real cleanup event is validation-invalid.

The alias span union has a `full` variant with byte offset zero, exact complete
owner byte length, and no chunk ordinal, and a `slice` variant with chunk
ordinal, byte offset, and exact positive view length. The enclosing operation
and coordinates determine the owner bytes. For write slices the chunk ordinal
is local to one writer substage and the offset advances by the preceding
positive writes. For read slices it is local to one checkpoint read and the
offset advances by preceding positive reads. For comparison slices it is local
to one comparison and also carries
`read_buffer|observed_buffer|expected_state`; read- and observed-buffer offsets
are zero, expected-state offsets advance by prior chunks, and the three view
lengths equal the requested or returned byte count as appropriate. Nested
comparison releases are expected-state then observed-buffer; comparison-full
then expected-full closes the operation. Every release ordinal is unique and
strictly increasing in actual release order. Validators bind role, span,
ordinal, and enclosing coordinates to these relations.

Primary-without-prior-error controls cover write full, write slice, read full,
read slice, both comparison full roles, and all three comparison slice roles.
At least one control makes a later alias or descriptor cleanup fail too and
requires the first cleanup failure to remain primary with the later one in the
ordered strict secondary tuple. Mutants omit the primary cleanup variant, use
the enclosing operation as a false primary, swap a full/slice or expected/
comparison role, substitute another loop occurrence, change offset or length,
or reorder primary and secondary cleanup failures.

The discriminants are disjoint. A barrier failure at a writer `file_close`
before/after point remains a writer primary; a failure of descriptor ownership,
the real `os.close`, the EBADF check, or a descriptor-specific close barrier is
a resource-cleanup primary when no earlier error exists. Every alias-release
failure is a resource-cleanup primary when no earlier error exists. With an
earlier error, the same exact cleanup-origin model appears only in the ordered
secondary tuple.

The failure-record writer is not a primary variant: it cannot recursively
serialize its own failure. Such a fault is record-free unless replacement has
already made the original primary's record visible; that pre-existing record
continues to describe only the original primary. The propagated original
exception must instead carry one strict discriminated
`failure_record_write_failure` object. Its `preparation` variant records one of
`forensics_snapshot`, `failure_model_construction`, `canonical_serialization`,
or `strict_writer_preflight`, plus `before|during|after`, exception kind,
message, a strict `stage_operation|resource_cleanup` origin, and an ordered
tuple of strict secondary cleanup points. Its `atomic` variant records role
`failure_record`, a strict `writer_stage|resource_cleanup` primary origin,
exception kind and message, booleans recording destination replacement and
parent-fsync completion, and an ordered tuple of strict secondary writer-
cleanup or descriptor-close points. A `writer_stage` origin admits only the ten
primary-eligible substages; a descriptor failure during file closure uses the
same exact resource-cleanup origin schema with enclosing atomic-writer role
`failure_record`. The object is
serialized canonically into one parseable exception note; free-form prose is
not its only evidence.

Every preparation stage has a positive injection and record-free failure case.
One `forensics_snapshot` case completes its read or hash and makes descriptor
close the resource-cleanup primary; another injects a read or hash primary and
a post-real-close descriptor secondary. Preparation secondaries may neither
disappear nor replace their primary.
Failure-record atomic cleanup cases enter with the same frozen prerequisite
primary `failure_record/file_fsync/after` used by the writer matrix, then retain
the selected `cleanup_unlink` or `cleanup_fsync` point as a secondary in the
exception-note object. At least one case injects an additional descriptor-close
secondary. A secondary may neither disappear nor replace the primary. If the
failure-record destination was already replaced, audit may read that original
primary record, but the audit remains silent about the later writer failure;
only the independent operation oracle and propagated structured note establish
it.

The remaining six nonwriter instances--the three adapter-exit positions and
the three capability/handoff positions--occur outside the trusted failure-
writer region and are also record-free. Their exception and lifecycle evidence
is still mandatory in R5, but a disk failure record naming any of them is
audit-invalid.

The computation-substage enum is complete for every fallible gap between
successful schedule construction and cleanup. Repeated loop stages are
distinguished by the point's validated iteration coordinates:

| Broad phase | Exact computation substages |
|---|---|
| `initial_validation` | `accepted_state_projection`, `accepted_state_registration`, `accepted_state_structure`, `accepted_initial_digest`, `initial_enstrophy_validation`, `step_zero_metadata`, `step_zero_raw_registration` |
| `forward_step_write` | `forward_integrator_step`, `forward_state_registration_replace`, `forward_checkpoint_metadata`, `forward_raw_registration` |
| `terminal_validation` | `terminal_state_structure`, `terminal_state_digest`, `objective_record_construction`, `terminal_covector_construction`, `terminal_covector_registration`, `terminal_covector_digest`, `terminal_covector_snapshot`, `terminal_covector_output_registration`, `accepted_state_release` |
| `manifest_endpoint_validation` | `manifest_construction`, `manifest_reread_validation`, `checkpoint_inventory_validation`, `checkpoint_registry_validation`, `comparison_buffer_construction`, `comparison_registration`, `accepted_replay_projection`, `accepted_replay_registration`, `accepted_replay_digest_validation`, `checkpoint_zero_comparison`, `accepted_replay_release`, `segment_history_empty_validation`, `segment_manifest_validation`, `checkpoint_load_allocation`, `checkpoint_load_registration`, `checkpoint_left_read_validation`, `checkpoint_right_comparison_validation`, `post_segment_inventory_validation`, `final_segment_history_empty_validation` |
| `segment_regeneration` | `regenerated_integrator_step`, `regenerated_state_registration` |
| `adjoint_step` | `incoming_covector_digest`, `adjoint_integrator_step`, `recomputed_endpoint_canonicalization`, `recomputed_endpoint_byte_equality`, `initial_covector_canonicalization`, `covector_registration_replace`, `reverse_digest_record`, `segment_token_release` |
| `result_durability` | `initial_covector_structure`, `initial_covector_digest`, `initial_covector_snapshot`, `initial_covector_output_registration`, `terminal_snapshot_allocation`, `terminal_reload_registration`, `terminal_checkpoint_read_validation`, `terminal_snapshot_freeze`, `terminal_output_registration`, `terminal_physical_overlap`, `terminal_reload_release`, `operation_trace_finalize`, `storage_evidence`, `accepted_payload_construction`, `accepted_payload_digest`, `precleanup_record_construction`, `precleanup_reread_validation` |

Every failure point contains one separately discriminated coordinate variant;
there are no optional "applicable" coordinates:

| Coordinate kind | Required fields and schedule relation | Forbidden fields |
|---|---|---|
| `singleton` | kind only | step, checkpoint, segment, regeneration, reverse, and release fields |
| `forward_step` | `step_index`, with `1 <= step_index <= schedule.step_count` | every checkpoint/segment/local ordinal |
| `checkpoint` | `checkpoint_ordinal`, `step_index`, and `step_index == schedule.indices[checkpoint_ordinal]` | every segment/local ordinal |
| `segment` | `segment_ordinal`, `segment_left`, `segment_right`, and `(left,right) == (schedule.indices[q],schedule.indices[q+1])` for `q=segment_ordinal` | step and local ordinal |
| `segment_endpoint` | the segment fields, `endpoint=left|right`, checkpoint ordinal, and step equal the selected endpoint and corresponding schedule index | regeneration, reverse, and release ordinals |
| `regeneration_step` | the segment fields, `step_index`, `regeneration_ordinal == step_index-segment_left`, and `segment_left <= step_index < segment_right` | checkpoint, reverse, and release ordinals |
| `reverse_step` | the segment fields, `step_index`, `reverse_ordinal == segment_right-1-step_index`, and `segment_left <= step_index < segment_right` | checkpoint, regeneration, and release ordinals |
| `segment_release` | the segment fields, `released_step_index`, `release_ordinal == released_step_index-segment_left`, and `segment_left <= released_step_index <= segment_right` | checkpoint, regeneration, and reverse ordinals |

All integer fields use their existing semantic step/count/index aliases or a
new domain alias added in `types.py`; none is a bare `int`. Segment ordinal is
the position in the forward zip of `schedule.indices[:-1]` and
`schedule.indices[1:]`, even though execution visits segments in reverse.

Coordinate applicability is exact:

- `forward_integrator_step` and `forward_state_registration_replace` use
  `forward_step`;
- `step_zero_metadata`, `step_zero_raw_registration`,
  `forward_checkpoint_metadata`, `forward_raw_registration`,
  `checkpoint_zero_comparison`, and `terminal_checkpoint_read_validation` use
  `checkpoint`;
- `segment_history_empty_validation`, `segment_manifest_validation`, and
  `post_segment_inventory_validation` use `segment`;
- `checkpoint_load_allocation`, `checkpoint_load_registration`, and
  `checkpoint_left_read_validation` use `segment_endpoint` with endpoint
  `left`; `checkpoint_right_comparison_validation` uses it with endpoint
  `right`;
- both segment-regeneration substages use `regeneration_step`;
- every adjoint substage except `segment_token_release` uses `reverse_step`;
- `segment_token_release` uses `segment_release`; and
- every computation substage not listed above uses `singleton`.

The checkpoint refinements are also exact; mere membership in the schedule is
insufficient:

- `step_zero_metadata`, `step_zero_raw_registration`, and
  `checkpoint_zero_comparison` require checkpoint ordinal zero and step zero;
- `forward_checkpoint_metadata` and `forward_raw_registration` require a
  strictly positive checkpoint ordinal and step;
- `terminal_checkpoint_read_validation` requires ordinal `C-1` and
  `step_index == schedule.step_count`;
- `checkpoint_load_allocation`, `checkpoint_load_registration`, and
  `checkpoint_left_read_validation` require checkpoint ordinal equal to the
  segment ordinal; `checkpoint_right_comparison_validation` requires checkpoint
  ordinal one greater than the segment ordinal;
- `checkpoint_unlink_first`, `checkpoint_unlink_interior`, and
  `checkpoint_unlink_last` require ordinal zero, an ordinal strictly between
  zero and `C-1`, and ordinal `C-1`, respectively; and
- a raw writer at ordinal zero has phase `initial_validation`, while every raw
  writer at a positive ordinal has phase `forward_step_write`.

`segment_history_empty_validation` binds exactly once to the existing check at
entry to each reversed segment and carries that segment's coordinates.
`final_segment_history_empty_validation` binds exactly once to the existing
post-loop check and has singleton coordinates. Adding, removing, or moving
either validation fails science preservation.

Raw writer points use `checkpoint`; the other three primary writer roles use
`singleton`. Every failure-record writer-stage origin and every atomic-writer
resource-cleanup origin with role `failure_record` also uses `singleton` and
rejects every other coordinate variant. Lifecycle checkpoint-unlink points use
`checkpoint`; every other record-eligible lifecycle point uses `singleton`. Finalization
`raw_token_release` uses `checkpoint`; every other finalization point uses
`singleton`. Setup points are always `singleton`.

Validators reject an omitted coordinate, a coordinate of the wrong variant,
an extra irrelevant field, a swapped step/ordinal, a non-scheduled checkpoint,
wrong segment endpoints, and any local ordinal mismatch. Paired controls cover
two different forward steps, two regeneration steps, two reverse steps, and
two `segment_token_release` calls from the same segment.
Additional substitutions cover zero for interior, terminal for zero, first for
interior, last for interior, a left endpoint for its right endpoint, and a raw
writer phase inconsistent with its ordinal.

The canonical N=6 successful call has one independent point-coverage oracle
for every setup, computation, and finalization occurrence above. A key is
`point_kind|phase|stage|coordinates|position|real_operation`. Coordinates use
exactly these ASCII renderings:

```text
singleton
forward_step:{step}
checkpoint:{ordinal}:{step}
segment:{segment_ordinal}:{left}:{right}
segment_endpoint:{segment_ordinal}:{left}:{right}:{left|right}:{checkpoint_ordinal}:{step}
regeneration:{segment_ordinal}:{left}:{right}:{step}:{regeneration_ordinal}
reverse:{segment_ordinal}:{left}:{right}:{step}:{reverse_ordinal}
segment_release:{segment_ordinal}:{left}:{right}:{released_step}:{release_ordinal}
```

The independently declared literal oracle uses schedule `(0,2,4)`, forward
steps one through four, reversed-segment execution `(q=1,2,4)` then
`(q=0,0,2)`, every regeneration input step in `[left,right)`, every reverse
step from `right-1` through `left`, every segment release from `left` through
`right`, and every raw-token release in schedule order. Every singleton occurs
once. Every occurrence has exactly one `before` and one `after` key; `during`
is failure-only. This gives exactly `274` unique keys. Sorted
lexicographically, joined with `\n`, terminated with one final `\n`, and
encoded as ASCII, their SHA-256 is
`ca455a84722f5706636a8feabb3f4d98e76e8417e0fb5aaaf52b9c88e2923a10`.

The real-operation token is frozen by this complete mapping; `+` means one
tracker interval around the named composite expression, not two point keys:

| Real-operation token | Exact stage or stages |
|---|---|
| `_CountingIntegrator` | `integrator_construction` |
| `_CountingSpectralOperators` | `operator_construction` |
| `_registry_configuration` | `registry_configuration` |
| `context.backing_registry+_LiveBackingRegistry.__enter__` | `registry_entry` |
| `operators.project+_canonical_field` | `accepted_state_projection`, `accepted_replay_projection` |
| `registry.register_array` | `accepted_state_registration`, `terminal_covector_registration`, `accepted_replay_registration`, `checkpoint_load_registration`, `regenerated_state_registration`, `terminal_reload_registration` |
| `_require_structure` | `accepted_state_structure`, `terminal_state_structure`, `initial_covector_structure` |
| `_field_digest` | `accepted_initial_digest`, `terminal_state_digest`, `terminal_covector_digest`, `incoming_covector_digest`, `initial_covector_digest` |
| `_direct_enstrophy+target_check` | `initial_enstrophy_validation` |
| `_checkpoint_metadata` | `step_zero_metadata`, `forward_checkpoint_metadata` |
| `registry.register_raw_checkpoint` | `step_zero_raw_registration`, `forward_raw_registration` |
| `integrator.step+_canonical_field` | `forward_integrator_step`, `regenerated_integrator_step` |
| `registry.replace_array` | `forward_state_registration_replace`, `covector_registration_replace` |
| `_objective_record` | `objective_record_construction` |
| `_terminal_covector` | `terminal_covector_construction` |
| `freeze_optimizer_fourier_field` | `terminal_covector_snapshot`, `initial_covector_snapshot`, `terminal_snapshot_freeze` |
| `registry.register_output` | `terminal_covector_output_registration`, `initial_covector_output_registration`, `terminal_output_registration` |
| `registry.release` | `accepted_state_release`, `accepted_replay_release`, `segment_token_release`, `terminal_reload_release`, `raw_token_release`, `comparison_token_release`, `covector_token_release` |
| `G2CheckpointManifest.model_construction` | `manifest_construction` |
| `_require_manifest_file` | `manifest_reread_validation`, `segment_manifest_validation` |
| `_require_checkpoint_inventory` | `checkpoint_inventory_validation`, `post_segment_inventory_validation` |
| `_checkpoint_registry_barrier` | `checkpoint_registry_validation` |
| `_ComparisonBuffer` | `comparison_buffer_construction` |
| `registry.register_comparison` | `comparison_registration` |
| `_field_digest+byte_equality` | `accepted_replay_digest_validation` |
| `adapter.compare_registered_checkpoint+digest_equality` | `checkpoint_zero_comparison`, `checkpoint_right_comparison_validation` |
| `registry.require_no_segment_history` | `segment_history_empty_validation`, `final_segment_history_empty_validation` |
| `np.empty` | `checkpoint_load_allocation`, `terminal_snapshot_allocation` |
| `adapter.read_registered_checkpoint+digest_equality` | `checkpoint_left_read_validation`, `terminal_checkpoint_read_validation` |
| `integrator.step_with_adjoint` | `adjoint_integrator_step` |
| `_canonical_field` | `recomputed_endpoint_canonicalization`, `initial_covector_canonicalization` |
| `memoryview_byte_equality` | `recomputed_endpoint_byte_equality` |
| `G2ReverseStepDigest.model_construction` | `reverse_digest_record` |
| `registry.require_terminal_physical_overlap` | `terminal_physical_overlap` |
| `trace.result` | `operation_trace_finalize` |
| `registry.storage_evidence` | `storage_evidence` |
| `_accepted_payload` | `accepted_payload_construction` |
| `canonical_payload_sha256` | `accepted_payload_digest` |
| `G2PrecleanupAdjointRecord.model_construction+canonical_json` | `precleanup_record_construction` |
| `adapter.read_small+strict_model_equality` | `precleanup_reread_validation` |
| `_PendingAdjointOutputs` | `pending_output_construction` |
| `registry.prepare_output_transfers` | `output_transfer_prepare` |
| `registry.transfer_output` | `terminal_state_transfer`, `terminal_covector_transfer`, `initial_covector_transfer` |
| `registry.require_transfers_complete_and_empty` | `output_transfer_completion` |
| `_LiveBackingRegistry.__exit__` | `registry_exit` |
| `G2AcceptedAdjointEnvelope.model_construction+canonical_json` | `envelope_construction` |
| `accepted_writer_completion` | `accepted_write_confirmation` |
| `precleanup_unlink_completion` | `precleanup_removal_confirmation` |
| `final_root_fsync_completion` | `accepted_fsync_confirmation` |
| `_confirm_final_inventory` | `final_inventory_confirmation` |
| `_confirm_accepted_reread` | `accepted_reread_confirmation` |
| `_confirm_pathname_revalidation` | `pathname_revalidation_confirmation` |
| `result_components_tuple` | `result_components_capture` |

The test owns wrappers for these real operations independently of production
stage constants and proves each selected point encloses the named call or
completed durable transition. Exact multiset equality, rather than set-only
equality, rejects an omitted, duplicate, relabeled, unobserved, or coordinate-
substituted occurrence. A production tracker derived from the literal oracle
is forbidden.

The presently empty `_checkpoint_registry_barrier` body is not sufficient. In
the repair it performs a read-only exact cross-check that the schedule's raw
paths, live raw tokens, registry roles, and retained metadata are one-to-one;
the observer proves that validation read the live registry. A no-op call with
the same name fails. `result_components_capture` is the one explicit local-
construction gate: its interval encloses construction of the exact typed tuple
and independent identity checks for all seven members. A bare before/after
label around an assignment fails.

`operator_construction` is nested inside the integrator-construction interval
and encloses the actual `_CountingSpectralOperators(...)` call; observing the
later `integrator.operators` attribute read is a false pass. `registry_entry`
encloses both `context.backing_registry(...)` construction and the resulting
registry `__enter__`; observing only one half is a false pass.

Nested and adjacent operation ownership is singular:

| Real failure locus | Sole primary owner | Rejected alternate owner |
|---|---|---|
| `_CountingSpectralOperators(...)` | inner `operator_construction/during` | enclosing `integrator_construction/during` |
| direct body failure in `adapter.inventory()` between its lifecycle barriers | `final_inventory/during` | `final_inventory_confirmation` |
| descriptor cleanup inside that inventory | `resource_cleanup` enclosing lifecycle `final_inventory` | finalization enclosure or plain lifecycle primary |
| filesystem-read or strict JSON/model-validation failure in the accepted reread between lifecycle barriers | `accepted_reread/during` | `accepted_reread_confirmation` |
| descriptor cleanup inside that reread | `resource_cleanup` enclosing lifecycle `accepted_reread` | finalization enclosure or plain lifecycle primary |
| direct body failure in `adapter.revalidate_pathname()` between the second revalidation lifecycle barriers | `second_pathname_revalidation/during` | `pathname_revalidation_confirmation` |
| descriptor cleanup inside that revalidation | `resource_cleanup` enclosing lifecycle `second_pathname_revalidation` | finalization enclosure or plain lifecycle primary |

An inner operator failure aborts the enclosing integrator interval without
emitting or replacing the inner primary. The three finalization confirmations
are distinct post-operation checks, not second wrappers around the lifecycle
calls. `_confirm_final_inventory` consumes the already captured inventory and
proves its exact singleton value; `_confirm_accepted_reread` consumes the
already parsed envelope and expected envelope and proves strict equality;
`_confirm_pathname_revalidation` consumes the adapter's completed revalidation
count and retained identity evidence and proves the second walk completed.
They perform no filesystem read or walk. Their own failures belong only to the
named finalization point. Positive nested/adjacent controls and alternate-owner
mutants cover every row.

Every named operation receives a before and after tracker update; a real call
failure between them records `during`. Infallible local assignment is not a
new stage. There is no generic `computation` fallback and no use of the last
scientific trace event as the sole substage discriminator.

The two canonicalization stages mean the existing `_canonical_field` calls;
the equality stage means the existing byte comparison. They do not authorize
an `operators.project` call. Adding a spectral projection at either reverse
stage changes the frozen numerical map and fails exact Packet 2B science
preservation.

The computation-state transition is also fixed. Initial substages through
`initial_enstrophy_validation`, including `accepted_initial_digest`, see an
empty root; the two step-zero setup
substages see empty `D`. Forward substages see the exact published raw prefix
bound to forward progress. Terminal substages see all `C` raw files without
`M`. `manifest_construction` sees that same state; every later manifest-
endpoint substage sees `D+M+R[:C]`. Segment-regeneration and adjoint substages
see `D+M+R[:C]`. Result-durability substages through
`precleanup_record_construction` see `D+M+R[:C]`; only
`precleanup_reread_validation` sees `P+D+M+R[:C]`. A writer transition itself
continues to use the separate writer point.

Each failure record also contains one strict frozen `failure_forensics` model
with exactly:

- the canonical inspected scratch root;
- the exact `G2CheckpointSchedule` already built for the consumed request;
- one lifecycle-state literal from the table below;
- the ordered tuple of every present `G2RawCheckpointMetadata` record;
- the complete `G2CheckpointManifest` and its raw file SHA-256 when `M` is
  present, otherwise neither;
- a sorted unique tuple of pre-failure-record artifacts; each directory entry
  contains path, kind, device, and inode, and each file entry additionally
  contains semantic content kind, byte length, and SHA-256; and
- exact artifact count.

The failure record also carries an ordered tuple of strict secondary failure
points. Its discriminated variants cover atomic cleanup (`cleanup_unlink` or
`cleanup_fsync` with primary writer role and exact position), descriptor close
(the same exact descriptor-cleanup origin used by a primary), retained-resource
cleanup (exact finalization instance and strict coordinates), and live-alias
cleanup (the same exact alias-release origin used by a primary). Each secondary
contains exception kind and message. Single-alias and nested full-plus-slice cleanup failures have
separate paired controls; the dual case preserves exact inner-before-outer
ordering. The old tuple of free-form secondary
strings may remain only as human-readable rendering derived from this tuple;
it cannot serve as evidence. To target atomic cleanup, the matrix always enters
with the frozen prerequisite primary
`writer(role, file_fsync, after)`, then injects the selected cleanup secondary.
The serialized primary stays `file_fsync/after`, and the ordered secondary
point names the cleanup target.

Directory and file artifacts are a discriminated union. The snapshot excludes
the failure record being written. It is acquired through retained descriptors
after the primary failure and before failure-record serialization. A failure
before successful completion of checkpoint-schedule construction remains
record-free; a failure writer may not fabricate or partially construct a
schedule. Later setup points are record-eligible because that exact schedule
already exists. Raw metadata already known before manifest
publication is retained as it is created, including a destination made visible
by replace before its parent fsync or later metadata-list append. This supplies
an expected digest for every pre-manifest raw file without reconstructing a
field.

The forensics model derives its inventory from its artifacts and rejects any
count, spelling, type, identity, length, or digest mismatch. Its raw-metadata
paths are exactly the raw-file artifacts in schedule order. When a manifest is
present, the embedded manifest, manifest-file hash, schedule, context digest,
and raw metadata all agree. The failure record's phase and point must admit its
state under this complete phase relation:

| Failure phase | Admissible pre-failure-record state |
|---|---|
| `scratch_preflight` | empty qualified root only; pre-root and qualification failures remain record-free |
| `initial_validation` | empty root, empty `D`, or `D + R[:1]` for the step-zero raw writer |
| `forward_step_write` | `D + R[:j]`, where `0 <= j <= C`, consistent with completed forward progress |
| `terminal_validation` | `D + R[:C]` |
| `manifest_endpoint_validation` | `D + R[:C]` or `D + M + R[:C]` according to manifest-writer transition |
| `segment_regeneration` | `D + M + R[:C]` |
| `adjoint_step` | `D + M + R[:C]` |
| `result_durability` | `D + M + R[:C]` or `P + D + M + R[:C]` according to precleanup-writer transition |
| `cleanup` | `P + D + M + R[j:]`, `P + D + M`, `P + D`, `P`, `P + A`, or `A`, according to the exact lifecycle transition |

Here `R[:j]` is the exact publication prefix and `R[j:]` the exact deletion
suffix of the schedule. For raw-writer before/during/after points, `j` advances
only after the destination replace. For manifest, precleanup, accepted, and
failure-record writers, the destination is absent before replace and present
after replace; a temporary surviving failed best-effort cleanup makes the audit
invalid. Writer parent-fsync or close failures never erase an already replaced
destination.

Every setup point has an empty successfully qualified root. The finalization
state relation is exact:

| Finalization instance | State before and after |
|---|---|
| `raw_token_release` | `P+D`, with the named raw token still live before and released after |
| `comparison_token_release` | `P` |
| `covector_token_release` | `P` |
| `pending_output_construction` | `P` |
| `output_transfer_prepare` | `P` |
| `terminal_state_transfer` | `P` |
| `terminal_covector_transfer` | `P` |
| `initial_covector_transfer` | `P` |
| `output_transfer_completion` | `P` |
| `registry_exit` | `P`; after success exactly one pending call-bound receipt exists |
| `envelope_construction` | `P` |
| `accepted_write_confirmation` | `P+A` |
| `precleanup_removal_confirmation` | `A` |
| `accepted_fsync_confirmation` | `A` |
| `final_inventory_confirmation` | `A` |
| `accepted_reread_confirmation` | `A` |
| `pathname_revalidation_confirmation` | `A` |
| `result_components_capture` | `A` |

Before successful registry exit no receipt exists. After it, exactly one
pending call-bound receipt exists until reservation or rollback. Every failure
inside the record-eligible catch revokes that receipt during unwind; none of
these states permits reservation, result construction, commit, or handoff.
Two mandatory paired controls inject separately at
`comparison_token_release` and `covector_token_release`, and separately at
`terminal_state_transfer` and `terminal_covector_transfer`. Each pair has the
same broad phase, namespace, and last scientific trace event; the strict point
must nevertheless distinguish its two members. A phase/inventory/trace-only
implementation fails.

The exact nonwriter transition relation is:

| Lifecycle instance | Before | After |
|---|---|---|
| `segment_mkdir` | empty root | empty `D` |
| `segment_root_fsync` | empty `D` | empty `D` |
| `segment_open_identity` | empty `D` | empty `D` |
| `checkpoint_unlink_first` | `P+D+M+R[0:]` | `P+D+M+R[1:]` |
| `checkpoint_unlink_interior` | the independently selected interior suffix | that suffix without its first member |
| `checkpoint_unlink_last` | `P+D+M+R[C-1:]` | `P+D+M` |
| `checkpoint_manifest_unlink` | `P+D+M` | `P+D` |
| `segment_cleanup_fsync` | `P+D` | `P+D` |
| `segment_rmdir` | `P+D` | `P` |
| `segment_removal_root_fsync` | `P` | `P` |
| `first_pathname_revalidation` | `P` | `P` |
| `precleanup_unlink` | `P+A` | `A` |
| `final_root_fsync` | `A` | `A` |
| `final_inventory` | `A` | `A` |
| `accepted_reread` | `A` | `A` |
| `second_pathname_revalidation` | `A` | `A` |
| `adapter_exit_first` | `A` | `A` |
| `adapter_exit_middle` | `A` | `A` |
| `adapter_exit_last` | `A` | `A` |
| `capability_eligibility` | `A` | `A` |
| `capability_registry_insertion` | `A` | `A` |
| `result_handoff` | `A` | `A` |

For an injected `before` point use the Before column; for an injected `after`
point use the After column. A `during` real-operation failure uses Before unless
the descriptor oracle proves the destructive namespace transition completed,
in which case it uses After without claiming durability. Atomic-writer states
use the writer transition rule above. The broad phase must be the production
phase active at that instance: the first three are `initial_validation`, raw
unlinks through first pathname revalidation are `cleanup`, and every remaining
nonwriter instance is `cleanup` because production retains that phase through
final publication and authority handoff.

The last six rows define process/exception inventory evidence only. They never
license a serialized `F`; an observed failure record alongside those claimed
points is invalid.

If a strict failure record `F` exists, the audit loader removes `F` from the
observed inventory, strict-validates its forensic structure, independently
rehashes and identifies every remaining artifact, and requires exact equality
with the recorded pre-failure snapshot and the tables above. Coexisting `P`,
`A`, and `M` also receive the complete nonfailure checks. Before manifest
durability, raws must form the exact recorded publication prefix; after cleanup
starts they form the exact deletion suffix. An inventory, digest, root, phase,
point, progress, ledger, or trace inconsistent with the record returns invalid,
not typed failure.

Mandatory audit mutants include a one-byte same-length raw corruption,
manifest digest corruption, missing-interior raw, prefix instead of suffix,
extra raw, raw without manifest, `P+A+D`, `A+M`, mismatched `P/A` payloads,
wrong root, temporary, symlink, nonregular artifact, and failure phase/substage
mismatched to inventory. Every valid frozen state has a positive control.

## R7: exhaustive descriptor evidence

The original `15` targeted close cases remain exact:

```text
3 descriptor positions x 2 hook positions x 2 exception kinds = 12
3 real close-then-fail positions = 3
total = 15 unique cases
```

In addition, the descriptor evidence is frozen by execution class rather than
the undefined phrase "where applicable":

| Execution class | `/proc` baseline | foreign witness | captured owned fds `EBADF` |
|---|---:|---:|---:|
| same-process success | yes | yes | yes |
| same-process deterministic failure | yes | yes | yes |
| same-process `OSError` | yes | yes | yes |
| same-process `KeyboardInterrupt` | yes | yes | yes |
| spawned `os._exit` | child namespace must disappear after join | yes, checked by parent | not claimed across processes |

Every qualification, writer, lifecycle, inventory, audit, corruption, and
close-injection row belongs to exactly one class in this table. Each
same-process row executes the shared three-part check:

1. after forced collection, `/proc/self/fd` returns to the recorded baseline;
2. a separately opened foreign witness descriptor remains open with exact
   device, inode, and content; and
3. every captured adapter- or audit-reader-owned descriptor returns `EBADF`.

Instrumentation records each real registry adoption as descriptor number,
semantic role, device, and inode. Coverage includes ancestor, requested parent,
scratch root, qualification directory, segment directory, operation parent,
payload file, temporary payload, audit ancestor/root/child, and every other
owned role introduced by the repair. Exact expected role-set equality replaces
sampling first/middle/last alone.

Post-close faults call real `os.close` once, remove ownership, prove `EBADF`,
then inject. Pre-close `KeyboardInterrupt` still causes one real close. A
secondary close failure cannot replace the primary. No foreign or unrelated
descriptor may be closed to restore cardinality. Abrupt-process cases prove
child termination and disappearance of the child descriptor namespace from the
parent; they make no same-process `EBADF` claim.

## R8: component and race gates

The `38` real race cases and `24` segment-adoption cases must each equal an
independently built expected set and contain no duplicates.

The race harness retains its test-owned immutable anchor before evaluator
entry. Replacement, rename, symlink creation, observation, and restoration use
directory-relative test-harness descriptors. Each case proves writes remained
in the retained original tree, the substitute tree and external witness stayed
unchanged, the required final identity check rejected the mutation, and no
capability survived.

Component injections record and assert this complete identity for every
component in the initial walk and both revalidation walks:

```text
(walk stage, component index, exact spelling, device id, inode)
```

The component's spelling may not be discarded after selection. These cases
run through the public evaluator and consume one call. Initial-walk failures
prove zero numerical construction. First- and second-revalidation failures
instead prove the exact frozen forward, regenerated, reverse, transform, and
allocation work has completed for that point; they do not falsely claim zero
numerics. The first revalidation occurs before clean registry exit and requires
no receipt. The second occurs after clean registry exit and requires exactly
one pending call-bound receipt before its hook, no capability reservation,
result construction, capability commit, or handoff, and complete receipt
revocation if the revalidation fails.
Mutants skip an ordinal, duplicate another, alter spelling, trust an immutable
prefix, compare only the leaf, follow a symlink, redirect one operation
lexically, or drop either revalidation walk.

## R9: audit-only hostility at the optimizer boundary

For accepted, precleanup, accepted-plus-precleanup, typed failure, invalid,
temporary-bearing, missing, extra, corrupt, copied, symlink, and nonregular
states, the test-owned descriptor snapshot before and after the audit call must
be byte- and identity-exact. No write, unlink, replace, mkdir, rmdir, fsync,
cleanup, receipt, reservation, commit, or capability operation may occur.

Each strict audit-union variant must then be presented first to
`G2OptimizerFixedEnstrophyGeometryRequest.model_validate(..., strict=True)` and,
for hostile instances which bypass normal validation, to
`evaluate_optimizer_fixed_enstrophy_geometry`. Cover all of these
constructions:

1. ordinary validated instance;
2. `model_copy()`;
3. `model_construct()`;
4. a valid geometry request changed with `model_copy(update=...)` to contain
   the audit instance; and
5. a geometry request made with `model_construct(...)` to contain the audit
   instance.

Every case must fail before spectral operators, projections, integrator, FFT,
array, registry, receipt, result, or capability construction. A coherent
metadata rehash remains audit-only and cannot become live authority. Required
mutants return a Fourier field, accepted envelope, or capability; accept a
context; register disk-derived authority; use the root-creating adapter; or
repair forensic debris.

## R10: governed `os.dup`, semantic types, and exact static inventory

This section is the narrow explicit amendment required because the rejected
implementation introduced `os.dup` outside the frozen exhaustive inventory.
Exactly one production `os.dup` call is permitted, inside a descriptor-
registry `duplicate_owned` operation. That method must:

- require the source descriptor is already owned exactly once as
  `scratch_root` or `segment_directory`;
- call `os.dup(source_fd)` exactly once;
- immediately adopt the duplicate as `operation_parent`, with no hook, return,
  or unrelated call while it is unowned;
- close the duplicate exactly once while preserving the primary if adoption
  fails; and
- return the already-adopted operation descriptor, never a raw integer awaiting
  adoption by its caller.

The source remains owned and open until its frozen adapter-exit stage. Each
operation closes only its duplicate. Live gates inject `os.dup` failure,
post-dup adoption `OSError`, post-dup adoption `KeyboardInterrupt`, ordinary
operation failure, and operation interruption. They prove equal `fstat`
identity, `FD_CLOEXEC`/noninheritability, unchanged source and foreign witness,
baseline descriptor count, and `EBADF` for every created duplicate after
cleanup.

This is also a narrow explicit amendment to the frozen `os.close` row. Exactly
one production close locus may consume a not-yet-adopted descriptor: the
adoption-failure branch inside `duplicate_owned`, after its sole `os.dup`
succeeds and before control leaves that method. It calls real `os.close`
exactly once, preserves the adoption exception as primary, attaches any close
exception as ordered secondary evidence, proves `EBADF` after successful
close, leaves the source descriptor open and unchanged, and never returns or
registers the failed duplicate. Every other `os.close` remains restricted to
the ownership registry. Moving, duplicating, or generalizing this exception is
a failure.

The exhaustive search must find exactly one production `os.dup` locus in
`duplicate_owned`. `fcntl` duplication, `/proc/self/fd` reopening as a duplicate
substitute, alias imports, and all other production dup calls must return zero.
Moving the call outside the registry or weakening the source-role check is a
failure. Borrowing the retained source directly and reopening `"."` are not
authorized alternatives because both change a frozen ownership or pathname-
resolution boundary.

The two direct evaluator-orchestration `os.fsync(adapter.root_fd)` seams remain
absent. Every other filesystem operation must appear in the governing frozen
inventory plus this one amendment and at its allowed locus. The one defensive
rejecting `np.memmap` reference remains exact; the other four forbidden-search
families remain zero.

The added semantic aliases `G2ScratchComponentIndex`, `G2ScratchDeviceId`, and
`G2ScratchInode` must be imported and used in every added barrier, retained
identity, traversal record, function signature, and model field to which they
apply. Added functions are fully annotated, use existing semantic aliases or
add a domain alias before use, take at most five arguments, and do not build
untyped API payloads. Pydantic variants remain strict, frozen, and
discriminated.

## R11: exact matrix and mutation locks

The implementation must assert uniqueness and full set equality, using an
independently constructed expected key set, for each of these matrices:

| matrix | exact size |
|---|---:|
| writer role/substage/position/failure kind | 360 |
| lifecycle, including the same accepted-writer cases | 204 |
| qualification stage/position/failure kind | 108 |
| component race point/component/attack | 38 |
| segment adoption stage/position/failure kind | 24 |
| targeted descriptor close cases | 15 |
| successful setup/computation/finalization point | 274 |

Expected keys include exact spellings, not only ordinal positions. Each oracle
is a separately declared immutable literal tuple which is not imported by, or
constructed from, the constants used to generate pytest parameters. Canonical
keys join fields with `|`; the oracle sorts them lexicographically, joins them
with `\n`, appends one final `\n`, encodes ASCII, and has these frozen SHA-256
digests:

| matrix | frozen key-set SHA-256 |
|---|---|
| writer | `add1c0537bfd98c2785e575d3bf5290a361bbf3c550d6a572b0cc71b963d719b` |
| qualification | `ef0ace45d2409a0a4b48a40c948116d3911bec4f712cc762226b7c1b5a516a99` |
| lifecycle | `458093f14c4450a07da9ec8921bb0dab9e010fda453f9472b48d016ac8611fc0` |
| race | `11bea4f2e766ed0591f0f5e54041edc6284f91957f621bcc1685be3569efab8c` |
| segment adoption | `0537a913eba6e951a49008211bb9dbf5faebbf24eba114762e88f97c205af1dd` |
| descriptor close | `91e18e0a9b4f112bef3b5fc771293f26e6e5241983afb6f4761ed6507429ff19` |
| successful point coverage | `ca455a84722f5706636a8feabb3f4d98e76e8417e0fb5aaaf52b9c88e2923a10` |

Writer keys are `role|substage|position|failure_kind`; qualification keys are
`stage|position|failure_kind`; lifecycle keys are either
`nonwriter|instance|position|failure_kind` or
`accepted_writer|substage|position|failure_kind`; race keys are
`point|component|attack`; segment keys are
`stage|position|failure_kind`; descriptor keys are either
`hook|descriptor_position|hook_position|failure_kind` or
`real_close|descriptor_position|post_close_oserror`; successful-point keys use
the six-field grammar and exact occurrence rules frozen above.

Removing one key, duplicating one while dropping another, or relabeling one
actual row must fail while the literal oracle and its digest remain unchanged,
even when length is unchanged. No row may be skipped, xfailed, satisfied before
its selected hook, or counted in two matrices unless this contract explicitly
names the same accepted-writer object in both writer and lifecycle sets.

The complete repair suite must include red-to-green mutation controls for R1
through R10. A mutation control must alter the actual operation, authority,
state, or oracle input; changing only a production stage label is insufficient.

The complete mutant oracle has exactly `162` IDs. For each row below, every ID
maps to the stated public boundary and positive control. The test parameter
source is separate from this literal oracle.

| Requirement | Mutant IDs | Public boundary | Positive control |
|---|---|---|---|
| R1 | `r1_generic_raw`, `r1_wrong_model_path`, `r1_noncanonical_json`, `r1_invalid_json`, `r1_unknown_path`, `r1_copied_field`, `r1_full_field_bytes`, `r1_unregistered_alias`, `r1_stale_token`, `r1_released_token`, `r1_foreign_registry`, `r1_wrong_state_token`, `r1_wrong_raw_path` | `public_adjoint_writer` | `canonical_role_write` |
| R2 | `r2_o_excl_removed`, `r2_flush_omitted`, `r2_flush_duplicated`, `r2_flush_reordered`, `r2_requested_parent_fsync_omitted`, `r2_requested_root_parent_fsync_omitted`, `r2_qualification_root_fsync_omitted`, `r2_qualification_file_fsync_omitted`, `r2_qualification_directory_fsync_omitted`, `r2_qualification_final_root_fsync_omitted`, `r2_writer_file_fsync_omitted`, `r2_writer_parent_fsync_omitted`, `r2_writer_cleanup_fsync_omitted`, `r2_segment_root_fsync_omitted`, `r2_segment_cleanup_fsync_omitted`, `r2_segment_removal_root_fsync_omitted`, `r2_final_root_fsync_omitted`, `r2_fsync_reordered`, `r2_fsync_wrong_descriptor`, `r2_close_before_replace`, `r2_cross_directory_replace`, `r2_labels_without_call`, `r2_zero_write_progress`, `r2_replaced_destination_deleted`, `r2_primary_masked`, `r2_writer_cleanup_mispromoted`, `r2_cleanup_exit_structured_evidence_fabricated`, `r2_cleanup_prerequisite_drift` | `real_atomic_operation_log` | `unmutated_atomic_order` |
| R3 | `r3_path_oracle_reopen`, `r3_production_oracle_reuse`, `r3_raw_same_length_corruption`, `r3_raw_same_size_substitution`, `r3_optimized_accepted_digest_conflated` | `test_descriptor_oracle` | `canonical_descriptor_snapshot` |
| R4 | `r4_direct_adapter`, `r4_integrator_early`, `r4_call_not_consumed`, `r4_receipt_issued`, `r4_capability_issued`, `r4_failure_record_written`, `r4_absent_empty_conflated`, `r4_debris_retry` | `public_qualification` | `qualified_failure_matrix` |
| R5 | `r5_constant_failure_point`, `r5_accepted_without_precleanup`, `r5_accepted_without_receipt`, `r5_receipt_retained_after_failure`, `r5_cleanup_continues`, `r5_forensics_deleted`, `r5_accepted_published_early`, `r5_capability_retained` | `public_lifecycle` | `phase_valid_lifecycle` |
| R6 | `r6_raw_digest_corruption`, `r6_manifest_digest`, `r6_missing_interior`, `r6_prefix_not_suffix`, `r6_extra_raw`, `r6_raw_without_manifest`, `r6_precleanup_accepted_segment`, `r6_accepted_manifest`, `r6_mismatched_records`, `r6_wrong_root`, `r6_temporary`, `r6_symlink`, `r6_nonregular`, `r6_failure_phase_state_mismatch`, `r6_freeform_substage`, `r6_secondary_point_erased` | `audit_loader` | `valid_state_grammar` |
| R6 | `r6_failure_forensics_snapshot_untracked`, `r6_failure_model_construction_untracked`, `r6_failure_serialization_untracked`, `r6_failure_writer_preflight_untracked`, `r6_failure_writer_secondary_erased`, `r6_failure_writer_secondary_promoted`, `r6_failure_record_descriptor_primary_collapsed` | `public_lifecycle` | `structured_failure_note` |
| R6 | `r6_alias_cleanup_erased`, `r6_dual_alias_cleanup_reordered` | `public_lifecycle` | `structured_alias_cleanup` |
| R6 | `r6_accepted_initial_digest_omitted`, `r6_computation_point_collapsed`, `r6_coordinate_omitted`, `r6_coordinate_swapped`, `r6_coordinate_extra`, `r6_segment_release_coordinate_reused`, `r6_failure_record_coordinate_substituted` | `public_lifecycle` | `injective_failure_point` |
| R6 | `r6_primary_alias_cleanup_omitted`, `r6_primary_descriptor_cleanup_omitted`, `r6_cleanup_enclosing_point_promoted`, `r6_alias_full_slice_swapped`, `r6_alias_role_swapped`, `r6_alias_occurrence_swapped`, `r6_alias_span_corrupted`, `r6_cleanup_order_reversed`, `r6_preparation_secondary_erased`, `r6_preparation_secondary_promoted`, `r6_descriptor_occurrence_swapped`, `r6_descriptor_identity_corrupted`, `r6_resource_enclosure_alternate` | `public_lifecycle` | `structured_resource_cleanup` |
| R6 | `r6_checkpoint_zero_substituted`, `r6_checkpoint_terminal_substituted`, `r6_checkpoint_first_interior_swapped`, `r6_checkpoint_last_interior_swapped`, `r6_checkpoint_endpoint_swapped`, `r6_raw_writer_phase_swapped` | `audit_loader` | `semantic_checkpoint_coordinates` |
| R6 | `r6_final_history_stage_omitted`, `r6_segment_history_stage_collapsed` | `public_lifecycle` | `exact_history_validation_points` |
| R6 | `r6_successful_point_omitted`, `r6_successful_point_duplicated`, `r6_successful_point_relabeled`, `r6_successful_point_coordinate_substituted`, `r6_successful_point_operation_unobserved`, `r6_checkpoint_registry_noop`, `r6_result_components_label_only`, `r6_operator_attribute_falsepass`, `r6_registry_enter_factory_omitted` | `public_successful_point_oracle` | `complete_point_multiset` |
| R6 | `r6_operator_outer_primary`, `r6_final_inventory_owner_swapped`, `r6_accepted_reread_owner_swapped`, `r6_path_revalidation_owner_swapped` | `public_lifecycle` | `singular_failure_owner` |
| R7 | `r7_descriptor_leak`, `r7_close_foreign_to_balance`, `r7_fake_close`, `r7_double_close`, `r7_primary_masked` | `descriptor_cleanup` | `three_part_descriptor_control` |
| R8 | `r8_skip_ordinal`, `r8_duplicate_ordinal`, `r8_spelling_ignored`, `r8_trust_prefix`, `r8_leaf_only`, `r8_follow_symlink`, `r8_lexical_redirect`, `r8_drop_first_walk`, `r8_drop_second_walk`, `r8_second_walk_no_receipt`, `r8_second_walk_receipt_not_revoked` | `public_component_race` | `full_identity_walk` |
| R9 | `r9_return_field`, `r9_return_envelope`, `r9_return_capability`, `r9_accept_context`, `r9_disk_authority`, `r9_root_creating_adapter`, `r9_repair_debris`, `r9_model_copy_bypass`, `r9_model_construct_bypass` | `audit_to_geometry` | `strict_boundary_rejection` |
| R10 | `r10_dup_outside_registry`, `r10_dup_role_check_removed`, `r10_duplicate_call_added`, `r10_borrow_source`, `r10_reopen_dot`, `r10_unowned_close_generalized`, `r10_source_closed`, `r10_fsync_seam_restored`, `r10_semantic_alias_removed` | `static_and_dup` | `governed_duplicate` |

Canonical mutant lines are
`mutant_id|requirement|public_boundary|positive_control`, sorted
lexicographically, joined with `\n`, terminated by one final `\n`, and encoded
as ASCII. Their frozen SHA-256 is
`8e480e8db983de7158a17bc1824e6be029b747f7494c522d5dc016b364c9edac`.
The R11 meta-test asserts exact `162`-member equality and this digest before any
mutant runs. Deleting, duplicating, relabeling, or deriving the oracle from the
mutant parameter generator is a failure.

## Verification and acceptance procedure

Before implementation review, record the exact post-repair hashes, exact
evaluator collection count, exact key-set digests for all seven matrices, exact
scanner hashes, and every explained scanner delta in the four owned paths.

Run the complete corrected verification block below. Relative to Packet 2C
Amendment 1 it supersedes only the task-local `UV_CACHE_DIR` and scanner-output
path tokens, changing `packet2c-amendment-1` to `packet2c-repair`. Executables,
test targets, arguments, environment semantics, ownership scope, and pass
criteria are unchanged:

```bash
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-uv-cache uv run --no-sync pytest tests/test_g2_optimizer.py tests/test_spectral.py tests/test_time_integration.py -q
PYTHONDONTWRITEBYTECODE=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-uv-cache uv run --no-sync ruff check src tests
PYTHONDONTWRITEBYTECODE=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-uv-cache uv run --no-sync ruff format --check src/ns_persistence/types.py src/ns_persistence/g2_optimizer_models.py src/ns_persistence/g2_optimizer_evaluator.py tests/test_g2_optimizer_evaluator.py
PYTHONDONTWRITEBYTECODE=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-uv-cache uv run --no-sync mypy --strict src tests
git diff --check
PYTHONDONTWRITEBYTECODE=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-uv-cache uv run --no-sync python local-tools/python_scanner.py src --output /tmp/g2-packet2c-repair-python-scan.json
PYTHONDONTWRITEBYTECODE=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-uv-cache uv run --no-sync python local-tools/pydantic_scanner.py src --output /tmp/g2-packet2c-repair-pydantic-scan.json
```

Every new nonmutation repair test name begins with exactly one
`test_packet2c_repair_r1_` through `test_packet2c_repair_r11_` prefix; shared
matrix tests use the lower-numbered requirement which owns their public
boundary. Mutation tests instead begin with
`test_packet2c_repair_mutant_r1_` through
`test_packet2c_repair_mutant_r11_`.
Run these exact focused commands:

```bash
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'packet2c_repair_r1_'
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'packet2c_repair_r2_'
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'packet2c_repair_r3_'
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'packet2c_repair_r4_'
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'packet2c_repair_r5_'
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'packet2c_repair_r6_'
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'packet2c_repair_r7_'
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'packet2c_repair_r8_'
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'packet2c_repair_r9_'
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'packet2c_repair_r10_'
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'packet2c_repair_r11_'
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'packet2c_repair_mutant_r'
```

Each command must collect at least one owned test and pass with zero failed,
errored, skipped, or xfailed selected cases. A separately named R11 meta-test
requires the selected test-node set to cover every R1--R11 prefix and every
contract-listed mutant key. These selectors supplement, not replace, the seven
exact matrix memberships and complete-module run.

The seven matrix functions have these exact names and commands. Their selected
pass counts are respectively `360`, `108`, `132`, `38`, `24`, `15`, and
`274`:

```bash
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'test_packet2c_repair_r1_writer_matrix'
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'test_packet2c_repair_r4_qualification_matrix'
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'test_packet2c_repair_r5_nonwriter_lifecycle_matrix'
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'test_packet2c_repair_r8_race_matrix'
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'test_packet2c_repair_r8_segment_adoption_matrix'
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'test_packet2c_repair_r7_descriptor_close_matrix'
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'test_packet2c_repair_r6_successful_point_matrix'
```

The complete lifecycle key set is the `132` nonwriter nodes plus references to
the exact accepted-role `72` nodes in the writer matrix; those accepted nodes
are not rerun under a second test ID merely to reach `204`.

Run the six governing source searches with `os.dup` added to the complete
inventory, followed by the four new duplication searches:

```bash
rg -n '(\.write_bytes|\.read_bytes|shutil\.|tempfile\.|np\.save|np\.savez|np\.memmap)' src/ns_persistence/g2_optimizer_evaluator.py
rg -n --pcre2 '(?<!os\.)\bopen\(' src/ns_persistence/g2_optimizer_evaluator.py
rg -n '(ns_persistence\.experiments|g2_adjoint_manifold)' src/ns_persistence/g2_optimizer_evaluator.py
rg -n '(^|[[:space:]])from os import|(^|[[:space:]])import os as' src/ns_persistence/g2_optimizer_evaluator.py
rg -n 'os\.(open|close|dup|stat|fstat|scandir|read|readv|write|writev|fdopen|fsync|mkdir|unlink|rmdir|replace|rename)\b' src/ns_persistence/g2_optimizer_evaluator.py
rg -n 'os\.(writev|rename)\b' src/ns_persistence/g2_optimizer_evaluator.py
rg -n 'os\.dup\(' src/ns_persistence/g2_optimizer_evaluator.py
rg -n '(^|[[:space:]])from (os|fcntl) import|(^|[[:space:]])import (os|fcntl) as|fcntl\.(dup|fcntl)|os\.dup[23]\b|/proc/self/fd' src/ns_persistence/g2_optimizer_evaluator.py
rg -n --pcre2 "os\.open\(\s*['\"]\.['\"]" src/ns_persistence/g2_optimizer_evaluator.py
rg -n 'os\.close\(' src/ns_persistence/g2_optimizer_evaluator.py
```

The first search returns exactly the one defensive non-memmap rejection frozen
by Amendment 1. Governing searches two, three, four, and six return zero. The
seventh returns exactly one call inside `duplicate_owned`; searches eight and
nine return zero. The fifth and tenth outputs are complete reviewed line
inventories. The tenth contains the ownership-registry close loci plus exactly
the one R10 adoption-failure exception; every line is classified. Alias,
multiline, and AST inspection must confirm no call escaped these textual
searches.

Before candidate review, tracked changes are compared to the rejected
checkpoint, not to a movable current `HEAD`. This exact command must output
exactly the repair document, G2 audit, journal, and four owned implementation
paths--seven paths total--because those are the only authorized tracked changes
after `abb74cb`:

```bash
git diff --name-only abb74cb160b6327a832f1aaf408d7655907cd31d --
git ls-files --others --exclude-standard
git status --porcelain=v1 --untracked-files=all
```

The untracked-file command returns zero lines. Implementation remains
uncommitted during candidate review, so status contains exactly four modified
tracked entries for the owned implementation paths and no untracked entry.
The full diff contains these exact seven paths:

```text
research/g2-optimizer-packet2c-implementation-repair.md
research/g2-optimizer-preregistration-audit.md
research/journal.md
src/ns_persistence/g2_optimizer_evaluator.py
src/ns_persistence/g2_optimizer_models.py
src/ns_persistence/types.py
tests/test_g2_optimizer_evaluator.py
```

A commit after the documentation activation and before implementation review,
an untracked fifth path, or any other tracked path is a failure. The four base
source hashes are also recomputed before the first implementation edit, so an
intervening committed source change cannot hide behind the seven-path set.

The complete evaluator count is not frozen before implementation because this
repair necessarily adds cases; the seven exact semantic matrix sizes and full
membership are frozen instead. Report a four-owned-file format result only as
such, never as repository-wide formatting evidence.

Packet 2B preservation requires exact equality, not merely tolerance, for its
accepted science fixtures and serialized evidence. Any changed accepted hash
requires a new independent science review; it cannot be waived by this repair.

Final implementation acceptance requires two fresh read-only hostile reviews
against the same four candidate hashes. Both reviewers inspect the source, run
the complete and focused gates, execute independent bypass/mutation attempts,
and return `GO`. A semantic repair after either vote creates a new candidate
hash and resets both votes. Green tests alone do not confer acceptance.

## Preregistration dual review and freeze

Before any implementation edit:

1. two independent read-only reviewers recompute the bound commit, both
   governing-document hashes, and all four rejected candidate hashes;
2. each checks this complete contract against the rejected code and both
   independent `NO-GO` reports;
3. each returns `GO` or an actionable `NO-GO` without editing a file;
4. any semantic edit creates a new candidate hash and resets both votes;
5. after dual `GO`, only this document's status line may change to frozen;
6. the final frozen hash, votes, rejected checkpoint, and nonclaim are recorded
   in both the G2 audit and research journal and committed; and
7. only that documentation commit authorizes a serial four-path repair.

## Falsifier and ceiling

This repair is falsified if any matrix substitutes a helper for its frozen
public boundary; a stage label substitutes for a real operation; absent and
empty states are conflated; raw bytes bypass live authority; a test oracle uses
lexical paths after entry; a raw digest is unchecked; a descriptor family lacks
the complete applicable cleanup evidence; exact phase/substage evidence is
omitted; a duplicate row preserves a count; `os.dup` moves or multiplies; audit
state reaches optimizer geometry; a Packet 2B science byte changes; an
unrecorded path changes; or implementation begins before this protocol freezes.

Passing proves only the enumerated finite-process scratch-containment,
authority-order, cleanup, crash-remnant, and audit-only properties on Linux,
under the already frozen exclusive-parent adoption precondition. It does not
simulate power loss, prove persistence after machine or storage-device failure,
authorize optimizer production, produce an optimizer result, prove a Navier--
Stokes estimate or trajectory statement, or address a Clay case.

```text
Claim: the rejected Packet 2C implementation has an executable repair contract.
Status: candidate E1 protocol; implementation forbidden until dual review and freeze
Classification: calibration infrastructure
Optimizer output: absent
Clay door: none
Next falsifiable gate: dual hostile review of these exact preregistration bytes
```

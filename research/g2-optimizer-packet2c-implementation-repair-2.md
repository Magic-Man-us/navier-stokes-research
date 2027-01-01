# G2 Packet 2C implementation repair 2: independent evidence closure

Status: frozen E1 repair protocol; implementation authorized after audit/journal commit

Date: 2026-09-05

## Binding inputs

This repair is subordinate to the frozen Packet 2C durability contract at
SHA-256
`582c44e437df8390d2535693754464602ec9d68b43d0429e9092e9afee2f0100`,
its accepted-base Amendment 1 at SHA-256
`c85398517a6dca66ca4cedeba98d44a4a5b62208b62d03d6f685e8f73087eccd`,
and the first implementation-repair contract at SHA-256
`b71c61e7730eb6faca9c123a22e4e1eea30dd346a2e2c65cca2455e089950237`.
It narrows neither their ownership boundary nor any scientific, authority,
durability, lifecycle, audit, mutation, matrix, verification, falsifier, or
ceiling requirement.

The second rejected Packet 2C candidate is preserved at repository commit
`7d91890390f75ef483ecd9192b16456dd2dcde7f`. Its exact hashes are:

- `src/ns_persistence/types.py`:
  `8866e4b25d41f333c47458aa85d680f8b9b38e65005292374897bcd84b339d93`;
- `src/ns_persistence/g2_optimizer_models.py`:
  `cce53b79200825ee48fffdcdb1511dd20c068fce7a0c96d9e6f5efe073d8b84f`;
- `src/ns_persistence/g2_optimizer_evaluator.py`:
  `1e0407312bc59ea40af5e84340dfd050476623beb8779521b5402038b0980798`;
  and
- `tests/test_g2_optimizer_evaluator.py`:
  `7181e70f002765b05666fedca5cb32ebae53a2abd6fb91afad45f15e3cdceada`.

Those bytes passed `1705` evaluator tests, `105` adjacent tests, all seven
reported matrix counts and digests, the `162`-member mutant digest, strict
mypy, Ruff, four-owned-file formatting, both scanners, and `git diff --check`.
They remain rejected. Two independent source-level reviews found that several
large green test families bypassed the public boundary or supplied their own
conclusions, while the public audit loader accepted forbidden artifact states.
This document converts every reproduced defect into a live falsifier. It does
not reinterpret any green result as partial acceptance.

## Scope and ownership

Serial implementation may modify only:

- `src/ns_persistence/types.py`;
- `src/ns_persistence/g2_optimizer_models.py`;
- `src/ns_persistence/g2_optimizer_evaluator.py`; and
- `tests/test_g2_optimizer_evaluator.py`.

No optimizer, spectral, time-integration, Gate 8A/8B, sealed artifact, source
anchor, research plan, audit, journal, or other path becomes implementation
scope. The three production files may change only to close the no-failure
audit grammar, derive and validate failure lifecycle state, validate raw
forensic digests without a manifest, and provide private instrumentation or
typed evidence already required by the frozen contracts. Test convenience is
not a reason to add public production authority or expose internal descriptors.

The numerical map is immutable. Packet 2B byte-parity, transpose,
finite-difference, objective, trajectory, checkpoint schedule, field hashes,
FFT counts, allocation traces, RSS, and authority behavior must remain exact.
The optimizer is not run during this repair.

## Rejected-candidate findings

The following are frozen implementation failures, not optional hardening.

1. The public audit loader types `P+D+M+R[0,4]` as precleanup even though the
   raws contain a gap. Once `P` is valid, the rejected code can return a
   nonfailure result without strict-validating `M`, enforcing the schedule,
   proving exact suffix membership, or streaming each raw digest.
2. A serialized failure record can relabel its lifecycle state while retaining
   the same phase, failure point, and artifacts, and the loader trusts the
   label. Manifestless failure forensics can also carry raw metadata whose
   SHA-256 differs from its corresponding artifact.
3. The `108` qualification cases enter `_ScratchAdapter` directly instead of
   consuming one `evaluate_checkpointed_adjoint` call. The component-index
   cases make the same boundary substitution.
4. Post-entry acceptance assertions use lexical `Path.rglob`, `Path.stat`,
   `Path.read_bytes`, `Path.exists`, and `Path.is_file`. The nominal descriptor
   oracle duplicates a production adapter descriptor after entry, samples only
   three known raws, and cannot see an extra artifact or substituted tree.
5. Writer, qualification, lifecycle, audit, race, corruption, and close cases
   do not all record a `/proc/self/fd` baseline, retain a foreign witness,
   capture the complete semantic owned-descriptor set, and prove every captured
   owned descriptor is closed with `EBADF`. Abrupt children do not prove their
   `/proc/<pid>/fd` namespace disappears after join.
6. Lifecycle rows check broad exceptions and filenames rather than exact
   phase, substage and position, primary message, ordered secondary failures,
   operation prefix, progress, call ledger, phase-valid contents, and authority
   revocation. Abrupt children transmit plain strings instead of the bounded
   typed token required by the frozen contract.
7. Six matrix-digest checks hash locally regenerated expected products but do
   not bind those products to the actual pytest parameter sources. Equal-count
   drop-and-duplicate mutations can therefore stay green.
8. Many of the `162` mutation IDs execute unmutated production, alter a copied
   observation after success, count source strings, or merely prove a hook was
   reached. They do not establish that the named live defect changes behavior
   and is rejected by an independent positive oracle.

## R12: complete no-failure audit grammar

The notation and admissible states from frozen R6 remain exact: `D` is the
retained segment directory, `M` its strict manifest, `P` the precleanup record,
`A` the accepted record, and `R[j:]` one exact deletion suffix of the manifest-
ordered raw schedule.

The public `audit_g2_scratch` path must inventory first and decide the grammar
from the complete observed artifact set. Presence of a valid `P` is not an
early-return condition. Before returning any nonfailure result it must apply
all applicable checks below:

1. Reject every temporary, symlink, nonregular, unknown, misspelled, duplicate,
   or extra entry.
2. Strict-validate canonical bytes for `P`, `A`, and `M`; require embedded root
   equality; recompute canonical payload digests; and require `P` and `A`
   payload equality when both exist.
3. If `D` is absent, reject `M` or any raw. If `D` is present without `M`, only
   `P+D` with an empty `D` is admissible.
4. If `M` is present, require `P`, `D`, exact root and trajectory-context
   binding, exact checkpoint schedule equality, exact manifest digest binding,
   and no nonmanifest child.
5. Derive the surviving raw tuple in manifest order. It must equal exactly one
   suffix `R[j:]`, including `j=0` and the empty `j=C` suffix. Reject a prefix,
   gap, reorder, duplicate, missing interior member, extra raw, raw outside
   `D`, or same-name wrong identity.
6. For every surviving raw, independently compare path, step, dtype, shape,
   layout, format, byte length, and streaming SHA-256 with its strict manifest
   metadata and the frozen expected digest. Aggregate byte count and hashes
   computed from the artifact being judged are not substitutes.
7. Re-inventory and revalidate every retained pathname identity after all
   content reads and before returning.

The exact positive nonfailure state set remains:

```text
A
P+A with identical payloads
P
P+D with D empty
P+D+M+R[j:] for every 0 <= j <= C
```

Mandatory negative controls include `P+D+M+R[0,4]`, a proper publication
prefix, a same-length one-byte raw corruption, a same-size raw substitution, an
extra raw, raw without `M`, raw and `M` without `P`, `P+D` with a child, wrong
manifest root, wrong context digest, wrong schedule, wrong manifest digest,
wrong raw metadata, temporary, symlink, nonregular, and unknown entry. Each
control enters the public loader and is inspected by the independent retained-
descriptor oracle defined below.

## R13: derived failure state and unconditional forensic digest closure

`lifecycle_state` is redundant evidence, never authority. Strict model
validation and the public audit loader must independently derive the sole
admissible durable state from:

- the complete descriptor-relative artifact inventory;
- the strict manifest and ordered raw metadata when present;
- failure phase;
- exact discriminated failure point, coordinates, and before/during/after
  position;
- completed operation prefix, progress, call ledger, and trace;
- writer and nonwriter transition tables; and
- the receipt eligibility permitted by that serialized point, without claiming
  to observe a live receipt.

The context-free audit boundary cannot observe, reconstruct, or validate an
actual live receipt, reservation, capability, or rollback after the evaluator
process has exited. It derives only whether the serialized point is before or
after the transition at which a receipt could be eligible. Actual live receipt
and authority state is proved exclusively by the R14 and R17 public-boundary
harnesses. No durable authority scalar is added to the frozen schema.

The derived durable value must equal the serialized `lifecycle_state` exactly. A
serialized mismatch returns invalid; it is not normalized or silently
corrected. Phase, point, coordinates, operation prefix, progress, ledger,
artifacts, and lifecycle state must describe one row of the frozen transition
relation. A broad phase match alone is insufficient.

Every raw metadata item must match one and only one raw artifact in schedule
order even when no manifest exists. Path, step, length, dtype, shape, layout,
format, and SHA-256 are all compared. A manifestless raw/artifact digest
mismatch must fail strict model validation and the public loader. Manifest
presence adds checks; its absence never disables checks already possible from
forensic artifacts.

The positive matrix includes each phase-valid prefix and suffix transition,
the paired equal-phase points frozen by R6, writer replace-before-parent-fsync,
and failure-record writer states. Negative pairs change exactly one of
serialized lifecycle state, phase, point kind, semantic substage, position,
coordinates, progress, ledger, trace prefix, artifact identity, or raw metadata
and require rejection. Live receipt-state substitutions belong to R14 and R17,
not the disk audit.

## R14: one public-boundary qualification and component harness

Every one of the frozen `108` qualification keys must invoke
`evaluate_checkpointed_adjoint` exactly once. `_ScratchAdapter` may be reached
only through that call. Per row, independent instrumentation must prove:

- exactly one public call was consumed with a fresh call identity;
- complete request revalidation occurred before scratch access;
- the selected real qualification operation was reached at the exact position;
- no schedule, operator, integrator, registry, FFT, numerical field, receipt,
  reservation, result, capability, or failure record was constructed;
- the retained namespace is exactly absent, empty-root, probe-directory,
  partial-temporary, or replaced-probe state required by that row;
- replay of retained debris is rejected; and
- the external witness and descriptor invariants below hold.

The frozen component-index cases also invoke `evaluate_checkpointed_adjoint`
exactly once. They record the full component identity tuple during the initial,
first-revalidation, and second-revalidation walks. Initial-walk faults prove no
numerical construction. First-revalidation faults prove the frozen numerical
prefix and no receipt. Second-revalidation faults prove the frozen numerical
prefix, exactly one pending receipt before the hook, no reservation/result/
commit/handoff, and receipt revocation on failure.

A helper which directly enters `_ScratchAdapter`, calls a private production
inventory, or manually reconstructs only the postcondition fails this gate even
if all expected files and exceptions match.

Abrupt children send one strict discriminated bounded Pydantic token union:

- `qualification` carries matrix key, selected stage and position, one
  consumed-call flag, fixed zero-construction counters, exact bounded
  qualification-operation prefix, child PID, and exit code;
- `component_initial` carries the complete component identity selected in the
  initial walk, one consumed-call flag, fixed zero-construction counters, exact
  bounded walk prefix, child PID, and exit code;
- `component_first_revalidation` carries the complete selected component
  identity, one consumed-call flag, exact frozen numerical-progress counters
  and digests, receipt-absent state, bounded operation prefix, child PID, and
  exit code;
- `component_second_revalidation` carries the same exact numerical-progress
  evidence, exactly-one-pending-receipt state before the hook, no later
  authority-state flags, bounded operation prefix, child PID, and exit code;
  and
- `segment_adoption` carries the exact segment-adoption matrix key, adoption
  stage and injection position, mandatory consumed-public-call flag, frozen
  pre-numerical namespace and progress state, bounded operation prefix, child
  PID, and exit code; numerical, receipt, writer, lifecycle, and cleanup fields
  are forbidden;
- `writer` carries exact writer matrix key, writer role, writer coordinates,
  substage and position, its mandatory consumed-public-call flag, exact bounded
  publication and scientific progress, the writer-specific permitted receipt
  state, operation prefix, child PID, and exit code; lifecycle-only and cleanup-
  only fields are forbidden;
- `lifecycle` carries exact lifecycle matrix key, broad phase, strict lifecycle
  point and coordinates, its mandatory consumed-public-call flag, exact bounded
  scientific and filesystem progress, the lifecycle-specific permitted receipt
  state, operation prefix, child PID, and exit code; writer and cleanup
  coordinates are forbidden; and
- `cleanup` carries exact cleanup target and prerequisite-primary keys, strict
  cleanup coordinates and position, its mandatory consumed-public-call flag,
  exact deletion prefix and secondary-failure progress, the cleanup-specific
  permitted receipt state, operation prefix, child PID, and exit code; writer-
  publication and general lifecycle fields are forbidden.

The top-level discriminant fixes which fields, coordinate model, call flag,
receipt state, and counter restrictions are required and which fields are
forbidden; no conditional consumed-call field exists. A zero-work variant
cannot represent a post-numerical point, and an exact-progress variant cannot
omit its frozen prefix. The parent validates the token strictly,
observes the namespace independently, joins the child, proves the exact exit
status, and proves `/proc/<child_pid>/fd` no longer exists. Plain strings,
dictionaries, unbounded traces, large payloads, Fourier fields, and checkpoint
bytes are forbidden.

## R15: one independent retained-anchor oracle

Tests implement exactly one shared descriptor-relative observation engine for
all post-entry acceptance evidence. Before evaluator or audit entry, the test
opens its own immutable ancestor anchor and records the requested component
spellings and identities. The anchor is not obtained from, duplicated from, or
validated by the production adapter.

From retained test-owned descriptors the oracle:

1. walks every component with no-follow directory-relative opens;
2. retains directory descriptors during observation;
3. inventories every directory using `os.scandir(fd)`;
4. opens every file relative to its retained parent;
5. records spelling, kind, device, inode, length, and bounded exact JSON bytes;
6. streams every raw through one fixed-size buffer to an independently frozen
   SHA-256 expectation;
7. detects extra, missing, substituted, reordered, symlink, and nonregular
   entries;
8. revalidates the complete component identity after observation; and
9. closes every oracle-owned descriptor exactly once.

After entry, no assertion which contributes to qualification, writer,
lifecycle, audit, race, corruption, or close acceptance may use `Path.rglob`,
`Path.read_bytes`, `Path.stat`, `Path.lstat`, `Path.exists`, `Path.is_file`, a
lexical reopen, or a production inventory/digest/pathname helper. `Path` may be
used to create the request and fixture only before the anchor opens. A static
search is necessary but not sufficient; live mutants must redirect a lexical
path, add an extra artifact, corrupt JSON, substitute a same-size raw, and swap
the requested namespace while the retained oracle continues to observe the
original tree.

The canonical descriptor snapshot is compared with immutable literal expected
JSON bytes and raw digests held separately from production records, manifests,
and pytest parameter sources. It never derives an expected digest by first
reading the artifact under judgment.

## R16: shared exhaustive descriptor and abrupt-process evidence

Every same-process qualification, writer, lifecycle, inventory, audit,
corruption, race, component, close-injection, successful-call, and mutant row
uses one shared descriptor harness. Each row must:

1. force collection, record the exact `/proc/self/fd` baseline, and open one
   foreign witness before entry;
2. instrument every real production and oracle adoption as descriptor number,
   semantic role, device, and inode;
3. compare the captured semantic role multiset to the exact expected role
   multiset for that row, with no sampled or unknown descriptor;
4. after unwind and forced collection, prove the `/proc/self/fd` set returns to
   its baseline plus the still-open foreign witness;
5. prove the foreign witness remains open with unchanged device, inode, and
   content; and
6. prove every captured evaluator-, adapter-, audit-reader-, and oracle-owned
   descriptor returns `EBADF`, then close the foreign witness and prove the
   original baseline is restored.

This applies to deterministic success, deterministic rejection, `OSError`, and
`KeyboardInterrupt`. The original `15` close cases retain their exact keys and
also use the harness. A real-close row must preserve the foreign witness; a
pre-close row must prove one actual close during unwind; a post-close row must
prove close occurred once before injection. Closing an unrelated descriptor to
restore cardinality is a mandatory live mutant.

Every spawned `os._exit` row instead records a parent-side baseline and foreign
witness, validates the applicable discriminated child-token variant, joins and
reaps the exact child, and proves `/proc/<pid>/fd` disappears. It does not claim
cross-process `EBADF`. Writer, qualification, segment-adoption, lifecycle,
component, and cleanup abrupt helpers share the parent protocol but never
conflate their token variants or progress semantics. The eight process-exit
members of the frozen `24`-case segment-adoption matrix must use the
`segment_adoption` variant. A live mutant substitutes every other token
discriminant in turn and requires strict rejection.

## R17: full lifecycle evidence in every one of the 204 rows

Every frozen lifecycle row calls `evaluate_checkpointed_adjoint` and reaches
its selected real operation once. The row asserts, rather than merely
constructs or snapshots:

- exact exception class or abrupt exit code;
- exact broad phase, semantic substage, position, and strict coordinates;
- exact primary message and ordered typed secondary failures;
- exact real operation/event prefix;
- exact forward, reverse, checkpoint, allocation, FFT, and call-ledger progress
  permitted at that point;
- exact phase-valid descriptor-relative artifact contents and identities;
- exact failure-record presence and contents, or the exact frozen reason no
  record can exist;
- pending-receipt state before the hook when applicable; and
- absence or revocation of receipt, reservation, result, committed capability,
  and handoff after failure.

The assertion oracle is separately declared from the production failure model
and matrix generator. Broad exception matching, filename-only checks, a
production audit classification alone, or an expected structure generated from
the failure record under test does not satisfy the row.

Abrupt rows use the typed bounded token and parent-observed retained-anchor
oracle. They never fabricate post-exit structured exception or secondary
evidence. The parent proves child PID, exact exit, namespace, witness, and
descriptor-namespace disappearance.

## R18: actual pytest matrix membership binding

The seven immutable literal key oracles and frozen digests remain exactly:

| matrix | count | SHA-256 |
|---|---:|---|
| writer | 360 | `add1c0537bfd98c2785e575d3bf5290a361bbf3c550d6a572b0cc71b963d719b` |
| qualification | 108 | `ef0ace45d2409a0a4b48a40c948116d3911bec4f712cc762226b7c1b5a516a99` |
| lifecycle | 204 | `458093f14c4450a07da9ec8921bb0dab9e010fda453f9472b48d016ac8611fc0` |
| race | 38 | `11bea4f2e766ed0591f0f5e54041edc6284f91957f621bcc1685be3569efab8c` |
| segment adoption | 24 | `0537a913eba6e951a49008211bb9dbf5faebbf24eba114762e88f97c205af1dd` |
| descriptor close | 15 | `91e18e0a9b4f112bef3b5fc771293f26e6e5241983afb6f4761ed6507429ff19` |
| successful point | 274 | `ca455a84722f5706636a8feabb3f4d98e76e8417e0fb5aaaf52b9c88e2923a10` |

For each matrix, one test independently extracts the canonical keys from the
actual object supplied to pytest parameterization, including the union which
forms the `204` lifecycle rows and the actual decorator source for descriptor
cases. It requires:

- actual keys are unique;
- literal expected keys are unique;
- exact actual-versus-literal set equality;
- exact ordered canonical serialization after sorting;
- exact frozen count; and
- exact frozen SHA-256.

Locally regenerating an expected Cartesian product and hashing only that local
product is forbidden. The expected literal tuple cannot be imported from,
aliased to, or procedurally constructed from the parameter source. Mandatory
meta-mutants drop one actual key and duplicate another, relabel one actual key,
change only the expected literal, and mutate decorator membership. All must be
detected even when collection length is unchanged.

## R19: every named mutant must be live and independently rejected

The exact `162` IDs and frozen digest
`8e480e8db983de7158a17bc1824e6be029b747f7494c522d5dc016b364c9edac`
remain unchanged. Each ID must satisfy all four conditions in its own row:

1. installation changes a real operation, authority decision, serialized
   state, retained namespace, or independent-oracle input before the public
   boundary returns;
2. instrumentation proves the named production or oracle hook was reached;
3. an independent positive control proves the unmutated path succeeds or
   yields its exact frozen failure evidence; and
4. the live mutated path is rejected or differs at the named boundary for the
   named reason.

Changing a copied list or model after successful execution, counting source
strings, checking that an ID is present, swallowing an exception, or asserting
only that a hook ran fails R19. Source/AST checks may supplement but never
replace live behavior.

At minimum the second candidate's false-positive families are replaced as
follows:

- all R4 IDs patch or redirect the actual public qualification path and prove
  the complete negative evidence;
- R3 corruption and substitution are installed in the retained namespace and
  rejected by the independent descriptor oracle;
- R8 and successful-point IDs alter the live component walk or point emission,
  never a copied post-success observation;
- R10 injects actual `os.dup`, adoption, operation, ownership, and close faults
  at the governed loci; source counts are only an additional gate;
- R2 changes the selected live atomic operation/order and requires the
  independent operation log to reject it; and
- R11 mutates the actual parameter or mutant source and proves the independent
  literal oracle detects it.

The suite includes a meta-gate which fails if a row lacks any of: live mutation
installation, reached-hook evidence, positive control, and independent
rejection/difference. One generic callback which ignores the mutant ID cannot
satisfy multiple semantic rows.

## Required red-first reproductions

Before production repair, tests must demonstrate these failures on commit
`7d91890390f75ef483ecd9192b16456dd2dcde7f`:

1. `P+D+M+R[0,4]` types as precleanup rather than invalid;
2. a phase-valid failure record with only `lifecycle_state` relabeled still
   types as failure;
3. manifestless forensics with one raw/artifact SHA mismatch validates;
4. a sentinel placed before `evaluate_checkpointed_adjoint` proves the current
   `108` qualification rows never enter it;
5. an extra artifact survives the sampled raw oracle;
6. one deliberately leaked owned descriptor is invisible to a matrix row;
7. a drop-and-duplicate in an actual parameter source preserves the existing
   local digest gate; and
8. one representative each from the false-positive R2, R4, R6, R8, R10, and
   R11 mutant families remains green without changing live production.

Record exact test names and failure messages. A repair which starts by deleting
or rewriting the reproduction rather than making it pass through production
and independent-oracle changes is invalid.

## Verification and acceptance

The complete verification block from the first implementation-repair contract
remains mandatory, with task-local cache and scanner names changed only from
`packet2c-repair` to `packet2c-repair-2`. In addition, final review records:

- exact four candidate hashes and the complete evaluator collection/pass count;
- exact Packet 2B science and adjacent counts;
- all seven actual-parameter counts, key-set equalities, and digests;
- exact `162` live-mutant equality and digest;
- the complete retained-anchor static no-lexical-reopen search and its
  per-hit classification;
- descriptor role-set and `/proc` evidence for every execution class;
- child PID/fd-namespace evidence for every abrupt class;
- exact scanner hashes and every explained delta from the rejected candidate;
- strict mypy, Ruff, four-owned-file format, and `git diff --check`; and
- the recorded exact nonempty subset of the four permitted implementation
  paths, with no outside or untracked path.

Tests may be partitioned for runtime, but the complete evaluator module must
also pass in one invocation under the frozen one-thread environment. Passing a
focused slice cannot substitute for that complete run.

### Repair-2 focused ownership

The inherited R1--R11 selectors remain mandatory. New nonmutation tests use
exactly one prefix `test_packet2c_repair2_r12_` through
`test_packet2c_repair2_r19_`. The eight rejected-candidate reproductions use
`test_packet2c_repair2_redfirst_`. Run these exact additional selectors under
the same one-thread and writable-cache environment:

```bash
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-2-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'packet2c_repair2_r12_'
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-2-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'packet2c_repair2_r13_'
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-2-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'packet2c_repair2_r14_'
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-2-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'packet2c_repair2_r15_'
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-2-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'packet2c_repair2_r16_'
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-2-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'packet2c_repair2_r17_'
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-2-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'packet2c_repair2_r18_'
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-2-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'packet2c_repair2_r19_'
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-repair-2-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q -k 'packet2c_repair2_redfirst_'
```

Each command must collect at least one owned case and finish with zero failure,
error, skip, or xfail. The R18 meta-gate independently inspects collected node
IDs and proves all eight requirement prefixes and all eight red-first
reproductions are present. Empty selection is a failure even if pytest's return
code is mishandled. These selectors supplement the complete module, inherited
R1--R11, seven matrix, and `162` live-mutant commands.

### Executable no-lexical-reopen boundary

The exact static gate is
`test_packet2c_repair2_r15_ast_forbids_post_entry_lexical_evidence`, run by the
R15 selector above. The implementation inserts the unique literal source-line
marker `# PACKET2C_REPAIR2_OWNED_REGION_START` immediately before the first
Packet 2C declaration, including every `_P2C*` type, constant, or parameter
source. The gate locates exactly one marker and parses the complete module. It
asserts that no `_P2C*`, `_packet2c*`, or `test_packet2c*` assignment,
annotation, function, class, decorator target, or generated declaration occurs
before the marker. It then inspects every AST node whose source position is
after the marker through end of file, including module assignments and
annotations, decorator and default expressions, comprehensions, lambdas,
function and class bodies, and every nested scope. The first declaration and
its complete body are included. Within that owned Packet 2C region it requires
zero calls with attribute names `rglob`, `glob`,
`iterdir`, `read_bytes`, `read_text`, `stat`, `lstat`, `exists`, or `is_file`;
zero calls to built-in `open`, `io.open`, or a `Path` constructor; zero local
`pathlib` or aliased `Path` imports; and zero calls to production private
inventory, digest, audit-reader, or pathname-revalidation helpers from an
acceptance assertion. Filesystem fixture construction in the Packet 2C region
must therefore use the same test-owned descriptor-relative utilities even when
it occurs before evaluator entry.

The AST gate resolves import aliases and simple local assignments before
classifying calls, and rejects star imports or dynamic `getattr` used to hide a
forbidden name. It separately inspects every `os.open` in the retained-oracle
methods: only the one initial immutable ancestor-anchor acquisition may omit
`dir_fd`; every descendant open must supply a retained test-owned `dir_fd` and
no-follow flags. Its expected forbidden-call and bypass-category counts are all
zero. The live lexical-redirection, namespace-substitution, extra-artifact,
wrong-JSON, and same-size-raw mutants remain mandatory behavioral backstops;
the AST test alone is never acceptance evidence.

Additional AST meta-mutants place one representative of every forbidden call,
production-helper call, alias import, star import, dynamic-attribute lookup,
and descendant `os.open` without `dir_fd` in a synthetic declaration before the
former `_packet2c_inventory` location but after the frozen region marker. Each
must be rejected. A separate marker-placement mutant moves a Packet 2C
declaration above the marker and must also be rejected.

### Scope-command supersession

The first implementation-repair contract's seven-path diff from `abb74cb...`
is retained only as historical evidence for the first repair. It is explicitly
superseded for Repair 2 because this document necessarily adds an eighth
historical path.

After status-only freeze and the audit/journal record, root creates one
documentation-only activation commit. Before the first implementation edit,
the worker and root both record its exact `git rev-parse HEAD`, verify that its
diff from `7d91890390f75ef483ecd9192b16456dd2dcde7f` contains exactly this repair
document, the G2 audit, and the journal, and bind that recorded HEAD as the
Repair-2 implementation base. No later commit is permitted before candidate
review.

During candidate review, `git rev-parse HEAD` must still equal that recorded
activation commit. Before review, root records the exact nonempty subset of the
four permitted implementation paths which actually changed. Both reviewers
bind that same subset; a later addition, omission, or reversion resets their
votes. These commands must return exactly that recorded subset and no outside
path:

```bash
git diff --name-only HEAD --
git status --porcelain=v1 --untracked-files=all
git ls-files --others --exclude-standard
```

The first command returns each member of the recorded nonempty subset once and
only paths from the four-path permission set. Status contains exactly that same
set as modified tracked entries and no other entry. The untracked command
returns zero lines. No permitted path is required to change gratuitously; if a
types or model delta is unnecessary, byte identity is preferred. A movable
HEAD, intervening commit, unrecorded subset change, outside path, untracked
path, or documentation edit during implementation fails the scope gate.

Final acceptance requires two new independent read-only hostile reviews
against the same exact four hashes. Each reviewer inspects source, runs the
complete and focused gates, independently attempts the eight red-first bypasses,
and returns `GO`. Any semantic edit resets both votes.

## Preregistration review and freeze

Before an implementation edit:

1. two independent read-only reviewers recompute the bound commit, three
   governing-document hashes, and four rejected-candidate hashes;
2. each compares this complete document with both NO-GO reports and the frozen
   R1--R11 contract;
3. each returns `GO` or an actionable `NO-GO` without changing a file;
4. any semantic edit creates a new document hash and resets both votes;
5. after dual `GO`, only the status line may change to frozen;
6. the final hash, votes, rejected commit, exact nonclaim, and next gate are
   recorded in both the G2 audit and research journal and committed; and
7. only that documentation commit authorizes one serial repair within the
   four-path permission boundary; it does not require every permitted path to
   change.

## Falsifier and ceiling

This repair fails if the public audit loader accepts any state outside the
exact grammar; lifecycle state is trusted rather than derived; a raw forensic
digest is unchecked; any public-boundary matrix enters a private helper
directly; any post-entry acceptance fact is proved by lexical reopening or a
production oracle; an applicable row lacks baseline, foreign-witness,
all-owned-`EBADF`, or child-namespace evidence; any lifecycle row omits exact
forensics and authority revocation; any actual matrix source is not bound to
its literal key oracle; any named mutant is label-only or self-oracled; a
scientific byte changes; an extra path changes; an optimizer is run; or a green
test count is reported as acceptance without two source-level GO votes.

Passing proves only the enumerated finite-process scratch-containment,
descriptor-ownership, failure-forensics, crash-remnant, audit-only, and test-
independence properties on Linux under the frozen exclusive-parent adoption
precondition. It does not simulate power loss, prove storage-device durability,
authorize G2 optimizer production, produce an optimizer result, prove any
Navier--Stokes estimate or trajectory statement, or address a Clay case.

```text
Claim: the second rejected Packet 2C candidate has a non-self-oracled repair protocol.
Status: candidate E1 protocol; implementation forbidden until dual review and freeze
Classification: calibration infrastructure
Optimizer output: absent
Clay door: none
Next falsifiable gate: dual hostile review of these exact preregistration bytes
```

# G2 Packet 2C Amendment 1: accepted-base activation

Status: frozen accepted-base activation; implementation authorized after audit/journal commit

Date: 2026-09-05

## Binding inputs

This narrow amendment binds Packet 2C to the accepted Packet 2B state at
repository commit
`0799f013d89ff07c21a0a5b4f58b725b2535c0ba`.

The governing frozen documents are:

- Packet 2 design SHA-256
  `da4d181f4e4dcc2c3f8e7e292c61db7d873131068cb0682fe39d1a794ed08704`;
- Packet 2 projection-order Amendment 1 SHA-256
  `aab6b18e54f8c640bc36a39563e705242e1f678231f3a82e644cd1afcf9244e8`;
- Packet 2B resource preregistration SHA-256
  `587704e22de873450b6905306edd4805d76d41bbed5ec67fbbe7da383935ed60`;
- Packet 2B process/RSS Amendment 2 SHA-256
  `b9a4622ebe7467a959a66b790008ec0b40f9dc589db7d48e791eb5df905f8e8e`;
- Packet 2B implementation repair SHA-256
  `5117cce3608ab26bbddf55ca0d9c041a2234f2af11f3f128347282945606938b`;
- Packet 2B command Amendment 3 SHA-256
  `ebdab621f50c25e15f4cef3c6e9eaf9b0e4352d3f4c2f07634c2d12586019808`;
  and
- Packet 2C durability preregistration SHA-256
  `582c44e437df8390d2535693754464602ec9d68b43d0429e9092e9afee2f0100`.

The historical Repair 2A commit `661ef47` remains provenance for the Packet 2C
document. It is not the Packet 2C implementation base.

The exact accepted Packet 2B implementation hashes at the bound commit are:

- `src/ns_persistence/types.py`:
  `27a7956ab05cac47202dec1017d73dc10095e869451b9f5fb2eeefa6c2e8c5ef`;
- `src/ns_persistence/g2_optimizer_models.py`:
  `3ec9cc065c6f26fa029fd40e249f9c26f243c33769a28866f9cd00be7c12fc4c`;
- `src/ns_persistence/g2_optimizer_evaluator.py`:
  `67125c432bbaa3cb692cf73fad224d556dcea9551eecd2f485dfa280891df8da`;
  and
- `tests/test_g2_optimizer_evaluator.py`:
  `ce8da3e9cb0fc1f6bad223d10a743a1a642b807eceb9d63b65c8f97725894940`.

The Packet 2B prerequisite named at Packet 2C lines 3 and 15--18 is satisfied
only for those exact bytes. Once this amendment is independently accepted,
changed to frozen status without another semantic edit, recorded in the audit
and journal, and committed, Packet 2C implementation may begin. The
implementation worker must verify the four hashes again before its first code
edit. A mismatch restores the block.

## Exact ownership activation

This amendment activates only the four paths already owned by frozen Packet
2C:

- `src/ns_persistence/types.py`;
- `src/ns_persistence/g2_optimizer_models.py`;
- `src/ns_persistence/g2_optimizer_evaluator.py`; and
- `tests/test_g2_optimizer_evaluator.py`.

No other source, test, plan, audit, journal, shared solver, spectral,
time-integration, Packet 1, or sealed Gate 8A/8B path becomes implementation
scope. The implementation must preserve every accepted Packet 2B mathematical,
scientific, authority, alias, storage, transform, allocation, RSS, IPC, and
process-lifecycle result. The implementation may not begin concurrently with
another writer to any of the four owned paths.

The final documentation-only activation commit may contain this amendment and
its audit/journal record after the bound commit. It must not change any of the
four accepted implementation files. That documentation commit, rather than
historical `661ef47`, is the authorized parent for Packet 2C implementation.

## Accepted private authority protocol

Frozen Packet 2C uses the semantic phrases "capability registration
eligibility," "registration insertion," and "result handoff." Those phrases
do not authorize a public registration API. They bind to Packet 2B's accepted
private protocol:

1. clean registry exit creates a call-bound private receipt;
2. after the adapter and all durability, cleanup, reread, inventory, and second
   pathname checks have succeeded, the evaluator privately reserves one
   capability from that receipt;
3. the exact result is constructed and its transferred immutable backing is
   checked;
4. the context privately commits that exact result only after recomputing and
   matching its accepted payload and file digests; and
5. only the returned exact result and capability are authoritative in that
   live context until the next evaluator call or context exit invalidates them.

Packet 2C may extend the private sequencing required to place durability and
cleanup before eligibility, but it must preserve the receipt, reservation,
digest-bound commit, rollback, exact-result reconstruction compatibility, and
next-call invalidation gates. It must not add `register_capability`, expose a
registration token constructor, accept disk state as a receipt, or promote the
audit-only loader to same-process authority.

## Frozen verification-command correction

The frozen Packet 2C full evaluator-module command omits the five inherited
one-thread environment values required by the accepted module-autouse RSS
coordinator. Run literally at the bound hashes, it fails during fixture setup
before a Packet 2C assertion executes. Packet 2B Amendment 3 corrected two
different selections and does not supersede this Packet 2C command.

All seven `uv run` commands in the Packet 2C verification block also inherit a
runtime whose default user cache is read-only. Leaving any of them unchanged
can fail at UV lock creation before its underlying gate executes. This
amendment therefore supersedes the complete Packet 2C verification block at
lines 697--704 except for the unchanged `git diff --check` command. The exact
replacement block is:

```bash
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-amendment-1-uv-cache uv run --no-sync pytest tests/test_g2_optimizer_evaluator.py -q
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-amendment-1-uv-cache uv run --no-sync pytest tests/test_g2_optimizer.py tests/test_spectral.py tests/test_time_integration.py -q
PYTHONDONTWRITEBYTECODE=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-amendment-1-uv-cache uv run --no-sync ruff check src tests
PYTHONDONTWRITEBYTECODE=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-amendment-1-uv-cache uv run --no-sync ruff format --check src/ns_persistence/types.py src/ns_persistence/g2_optimizer_models.py src/ns_persistence/g2_optimizer_evaluator.py tests/test_g2_optimizer_evaluator.py
PYTHONDONTWRITEBYTECODE=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-amendment-1-uv-cache uv run --no-sync mypy --strict src tests
git diff --check
PYTHONDONTWRITEBYTECODE=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-amendment-1-uv-cache uv run --no-sync python local-tools/python_scanner.py src --output /tmp/g2-packet2c-python-scan.json
PYTHONDONTWRITEBYTECODE=1 UV_CACHE_DIR=/tmp/ns-g2-packet2c-amendment-1-uv-cache uv run --no-sync python local-tools/pydantic_scanner.py src --output /tmp/g2-packet2c-pydantic-scan.json
```

Relative to the first frozen command, the test-environment correction is the
five exact thread assignments. The adjacent numerical pytest receives the same
values so both numerical gates execute under one deterministic thread contract.
For every `uv` command, `PYTHONDONTWRITEBYTECODE=1` prevents a
read-only review from creating repository-local cache files,
`UV_CACHE_DIR=/tmp/ns-g2-packet2c-amendment-1-uv-cache` supplies a writable
review cache, and `--no-sync` freezes execution to the already locked and
installed environment instead of authorizing dependency mutation during a
verification run. The invoked executables, test and scan targets, remaining
command arguments, output paths, collection, and pass criteria are unchanged.

The frozen repository-wide format target also cannot pass at the exact bound
baseline: it reports `42` pre-existing files outside Packet 2C ownership as
requiring reformatting. Packet 2C cannot edit those files. The replacement
therefore scopes only `ruff format --check` to the four owned paths. A pass is
evidence about those four files only and must never be reported as a clean
repository-wide format gate.

Every mandatory source-search command at Packet 2C lines 713--730 remains
token-for-token unchanged, but the zero-result rule at line 723 is superseded
for the first search only. At the accepted Packet 2B baseline that command has
exactly one hit:

```text
or isinstance(array, np.memmap)
```

That expression is the second argument of `isinstance` inside
`_LiveBackingRegistry._require_owning_field`; the enclosing rejection branch
raises unless the registered Fourier field is an exact owning non-memmap
`np.ndarray`. It is a defensive type reference, not construction, allocation,
I/O, or accepted storage. The first search must continue to return exactly that
one semantic hit and no other. Zero hits, an additional hit, moving the
reference out of the rejection predicate, accepting a memmap, or constructing
one is a failure. The second, third, fourth, and sixth searches must return
zero. The fifth complete OS inventory remains subject to the frozen per-call
classification.

The accepted baseline fifth-search inventory has `12` `os.open`, `19`
`os.close`, `1` `os.stat`, `7` `os.fstat`, `1` `os.scandir`, `4` `os.read`,
`2` `os.readv`, `2` `os.write`, `10` `os.fsync`, `2` `os.mkdir`, `3`
`os.unlink`, `1` `os.rmdir`, and `2` `os.replace` hits, with zero `os.fdopen`,
`os.writev`, or `os.rename` hits. Every baseline hit satisfies the frozen locus
and operand table except these two exact evaluator-orchestration seams:

- `os.fsync(adapter.root_fd)` after checkpoint-manifest removal and before the
  first pathname revalidation; and
- `os.fsync(adapter.root_fd)` after precleanup-record removal and before the
  `accepted_fsync` barrier and final inventory.

Those two calls are accepted Packet 2B starting state, not permitted Packet 2C
final loci. Packet 2C must move both operations behind a private mutable-adapter
method which syncs only its owned retained root descriptor. Their relative
durability stages and surrounding barriers remain exact. No direct descriptor
escape, third orchestration-level fsync, or grandfathered locus is authorized.

## Dual-review and freeze gate

Before this candidate can be frozen, two independent read-only reviewers must:

1. recompute the bound commit, seven governing-document hashes, and four
   implementation hashes;
2. confirm Packet 2B is recorded as closed and that no accepted Packet 2B
   output is reinterpreted as optimizer or PDE evidence;
3. verify the four-path ownership set and every Packet 2C matrix count,
   threat-model precondition, falsifier, and ceiling remain unchanged;
4. inspect the accepted private receipt/reserve/commit implementation and
   confirm the mapping above neither weakens it nor creates a public authority
   path;
5. reproduce that the unamended full-module command fails at the frozen
   one-thread fixture precondition and that a remaining unamended `uv run`
   command fails at default-cache lock creation, or inspect independent exact
   run records proving both failures;
6. run the complete corrected verification block above against the four
   accepted hashes, require all `364` evaluator tests and all adjacent tests to
   pass, require repository-wide Ruff, four-owned-file formatting, strict mypy,
   and `git diff --check` to pass, and inspect both scanner outputs against the
   accepted Packet 2B baseline; and
7. run all six frozen source-search commands, require the exact defensive
   memmap hit and zero-return results stated above, identify exactly the two
   baseline fsync repair seams, and classify every other complete OS-inventory
   hit against the frozen table.

After both reviewers return `GO`, freezing may change only the status line.
The final amendment hash and review evidence must be recorded in both the audit
and journal before an implementation worker is authorized.

## Preserved falsifier and ceiling

This amendment is falsified if a bound hash differs; implementation begins
before dual review, status-only freeze, audit/journal recording, and commit;
any path outside the frozen four-file ownership set changes during
implementation; the corrected command does not collect and pass exactly the
accepted `364` tests before Packet 2C edits; a public or disk-derived authority
path appears; the existing private capability protocol is weakened; any Packet
2C fault-matrix count, durability order, pathname check, exclusive-parent
precondition, cleanup rule, audit-only restriction, or accepted Packet 2B
result changes; or the historical base is presented as current implementation
authority. A four-file format pass may not be promoted to a repository-wide
format claim. The defensive memmap hit may not be omitted, multiplied,
reclassified as storage, or moved outside its rejecting predicate. Packet 2C
final review fails if either direct `os.fsync(adapter.root_fd)` seam survives,
if another orchestration-level filesystem call appears, or if moving the calls
changes either durability stage.

The exclusive-parent mkdir-to-open adoption gap remains the Packet 2C proof
ceiling. Passing this amendment proves only that the frozen durability work has
an exact accepted implementation base, executable full-module command, and
authority-protocol interpretation. It proves no Packet 2C implementation
property, optimizer result, Navier--Stokes estimate, continuation theorem, or
Clay case. Clay door: none.

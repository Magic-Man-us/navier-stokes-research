# G2 optimizer preregistration audit

Date: 2026-09-04

## Result

```text
Claim: Gate 8C optimizer mechanics and the Gate 9A E0=50 qualitative anchor
       now have a frozen, executable, falsifiable preregistration.
Status: plan frozen; implementation and numerical output absent
Evidence: E1 documentation/protocol evidence only
Clay door: none
Classification: calibration
```

The frozen plan is
`private-plans/g2-finite-time-optimizer-gate.md` (private),
1,338 lines, SHA-256
`2c53a413b63d1d359b72a14f48fe5c112ef7e5b7f7246d7e8354ac408055544f`.
No optimizer was run and no Gate 8C or Gate 9A scientific output was inspected
while selecting any literal in the plan.

## Source boundary

The plan is bound to these repository snapshots:

| Source | SHA-256 |
|---|---|
| `sources/arXiv-1605.05742-ayala-protas-2017.tex` | `55794377814c3787771117dae15e07b6b71925b79ee53b97b944267c6c6caec7` |
| `sources/arXiv-1909.00041-kang-yun-protas-2020.tex` | `d2f28ea33226428a44e526b0766ac151b75d5e3d8d8cb904418084ed79afa384` |

The directly printed Gate 9A source anchor is only `E0=50`,
`T in {0.20,0.30,0.40}`, with the middle node reported optimal. The repository
adds strict refinement-uncertainty separation as its own falsifier. The
symmetric label is explicitly an inference from the authors' broader branch
description, not a literal label attached to that caption.

## Independent final votes

Three read-only reviewers independently re-read and pinned the final bytes:

| Review | Final vote | Scope |
|---|---|---|
| mathematical and source | GO | normalization, adjoint/retraction identities, manufactured oracle, source attribution, refinement logic, claim ceiling |
| implementation | GO | storage, durability, resource accounting, status model, deterministic assembly, replay and mutation executability |
| hostile false-pass | GO | stale or fabricated objectives, reselection, unmatched controls, unresolved tails, hidden histories, unpriced verification, operational/scientific conflation |

Each reviewer verified the final SHA-256 and 1,338-line count. Reversing only
the YAML status transition reconstructs the previously reviewed draft SHA-256
`3fe89704b844553a9f513dd467a3311162ce2e28f297093f5db524271d2dbc70`,
so the final administrative freeze did not alter the approved contract.

## Defects caught before implementation

The review loop prevented the following false passes:

1. resident checkpoint arrays counted as disk-only storage;
2. a streamed comparison buffer excluded from the live-byte ceiling;
3. rolling fields and a separately appended ledger with no atomic commit point;
4. replay scratch colliding with a literal no-write rule or omitted from disk
   high-water accounting;
5. objective, tangent, finite-difference, probe, diagnostic, resume, and failed
   calls omitted from job cost;
6. expected FFT/allocation counts copied from observations rather than derived
   before measurement;
7. a manufactured optimizer oracle with no frozen exact covector;
8. one probe direction replayed sixteen times;
9. a full trajectory hidden in one stacked array, byte buffer, or memory map;
10. parallel workers writing shared completion-ordered ledgers;
11. refinement eligibility selecting its own inputs or falling back to an
    alternate family after the provisional lineage failed;
12. high-mode outputs compared to the wrong resolution or ignored after a tail
    or spectral-interior failure;
13. spatial and temporal controls sharing a final optimized output rather than
    only their required common starting bytes;
14. diagnostics replaying the immutable restart seed while selection used a
    different optimized initial datum;
15. a reported objective not bound to the optimized-field, trajectory-config,
    terminal-state, terminal-time, and directly recomputed enstrophy identities;
16. deterministic evaluation-call exhaustion and nondeterministic
    wall/RSS/scratch/interruption failures sharing one post hoc status;
17. resource timing on unspecified or artificially cheap fields and payloads;
18. an implicit, undefined `N=24` to `N=16` resize in the worker-count test;
19. subtracting adjoint segment memory from a non-adjoint RSS maximum.

Every item now has an executable rule and assigned negative or mutation test in
the frozen plan.

## Frozen next boundary

The plan authorizes implementation work, not numerical production. The initial
implementation phase is split into independently reviewed packets and stops
after:

1. semantic aliases and strict Pydantic v2 protocol models;
2. generic fixed-enstrophy geometry with byte/numerical parity against sealed
   Gate 8B at `E0=100` and direct target tests at `50`, `100`, and `1000`;
3. exact Fourier transfer; and
4. the bounded-memory `N=32` objective/adjoint evaluator with corruption,
   multiple-stride, multiple-length, and centered finite-difference tests.

Packet 1 owns only items 1--3. The bounded-memory evaluator is a subsequent
packet after those foundations pass independent review.

## Packet 1 hostile-review hold

The first implementation candidate was frozen for review at these SHA-256
identities:

| Path | Candidate SHA-256 |
|---|---|
| `src/ns_persistence/types.py` | `31c9ce1fbaa661e4566cce7e4b8a8fedb383059e672255aa3365034f428eff91` |
| `src/ns_persistence/g2_optimizer_models.py` | `2bd25fb1a2d872162648102a8a13c897335ec7e1e32ca128008e543a094f7e36` |
| `src/ns_persistence/g2_optimizer.py` | `f16ddd766f43fcc2e4599e7245731817fa74f85171405c9de9973333538f148e` |
| `tests/test_g2_optimizer.py` | `899a5be85d1a97546400c6414b0e11a10c5722b78641c659a43981732470aa06` |

Its 23 focused tests, two sealed Gate 8B regressions, Ruff, format check, and
focused mypy all passed. Two independent post-implementation reviewers still
returned `NO-GO`. The passing candidate was held rather than promoted because:

1. transfer wrote and checked coefficients with the same signed-mode map, so a
   reflected `k -> -k` mutant could pass;
2. the geometry path could accept a one-sided non-Hermitian covector and report
   zero registered errors;
3. the derivative omitted the leading target/base normalization for bases
   admitted just inside the manifold tolerance;
4. raw transfer asserted temporal-reuse readiness before an archive/reload
   boundary existed;
5. a caller could re-enable writes on an owning NumPy buffer inside a frozen
   request;
6. transient array results and durable evidence were not distinguished, and
   supplied passing diagnostics could be coherently fabricated;
7. one private helper exceeded the five-argument project rule; and
8. zero enstrophy was representable numerically but not by the declared return
   alias.

The suggested rewrite of zero real or imaginary components inside an active
nonzero Fourier coefficient was rejected: it conflicts with Gate 8B byte
parity and the frozen requirement that every copied common coefficient remain
byte-identical. Only an entire complex coefficient equal to zero is
canonicalized; newly allocated transfer modes start as positive zero.

Packet 1 remains uncommitted and unauthorized until an independently checked
repair kills the false passes above.

## Packet 1 repair resolution

Four bounded repair rounds followed the held candidate. Each round retained
the same four-file implementation boundary and ran no optimizer, trajectory,
source-anchor, or production command. The final reviewed identities are:

| Path | Final SHA-256 |
|---|---|
| `src/ns_persistence/types.py` | `dea66cd0d01a6dfef3b972f4a9b373eae1d424010cbfee3ea83678e0719038f4` |
| `src/ns_persistence/g2_optimizer_models.py` | `e5a597a36a8c2889a154620b3ef7bac245d171b32107a27f65fd89bd98b8c87b` |
| `src/ns_persistence/g2_optimizer.py` | `ff704163dbd3f344c9ded3c4359361a6cbdf19555647260c28e93bd0b23b0215` |
| `tests/test_g2_optimizer.py` | `8082159eb57129a67f4d8ae07c983e8a3c06ca86a8eafa2a59700abe7789b0c6` |

The repair replaced mutable array-bearing protocol state with an honestly
typed immutable bytes-backed Fourier snapshot. Raw arrays are validated at the
Pydantic boundary; every numerical operator receives an explicit fresh
read-only array view. The snapshot constructor copies mutable storage and
revalidates shape, exact byte count, dtype interpretation, and finiteness even
when the caller supplies a preconstructed snapshot. Gate-bearing tolerances
are exact typed literals, and the public retraction derivative checks the
structural tolerance at runtime.

The transfer test now locates every coarse coefficient through an independent
signed-integer index oracle and separately kills reflected and identical-index
maps. Geometry rejects one-sided non-Hermitian inputs and validates all five
outputs. Dense deterministic fields freeze one projection order that both the
evaluator and independent reconstruction reproduce. The near-manifold
derivative carries the full `sqrt(E0/E(base))` factor. Raw transfer retains no
temporal-reuse or archived-evidence claim.

Root verification on the final bytes produced 57 focused optimizer tests plus
the two sealed Gate 8B geometry tests, all passing; Ruff, format check, focused
mypy, and `git diff --check` also passed. Independent mathematical and
architecture reviewers both returned `GO` on the exact final hashes after
re-running their hostile probes. Their votes apply only to the four-file
foundations slice.

```text
Claim: Gate 8C packet 1 implements generic fixed-enstrophy geometry and raw
       N-to-2N normalized-Fourier transfer under the frozen contract.
Status: implementation verified; no numerical-production authority
Evidence: T2 tests and C2 independent code review
Clay door: none
Classification: calibration infrastructure
```

Projected optimization, Gate 8C production, cost selection, and every
`E0=50` source-anchor run remain unauthorized until their preceding gates pass
and receive the separate identities required by the plan.

## Packet 1 commit and sealed compatibility

The reviewed Packet 1 bytes were committed at detached HEAD
`b4b03560481be9ec97e7e30ff4c52b0e05dfe099`. The complete frozen Gate 8A
module then passed all 119 tests in 197.82 seconds. A bootstrap-first replay of
the retained Gate 8B v2 checkpoint passed byte-for-byte in 535.17 seconds, and
the two sealed Gate 8B geometry tests passed in 0.36 seconds. These checks show
that Packet 1 did not alter the retained adjoint evidence or its fixed-
enstrophy geometry.

One 29-minute whole-module Gate 8B invocation is retained as invalid command
evidence: ordinary `python -m pytest` imported NumPy before the numerical
bootstrap and therefore violated the frozen runtime gate. It reported 324
passes, 13 failures, and five setup errors in 1,757.86 seconds. Later failures
also encountered the already-published canonical marker and checkpoint, while
several tests in that module deliberately require the preproduction absence
state. No result from that invocation is counted as a gate. The production
marker was briefly moved during diagnosis, immediately restored without byte
change, and reverified at its recorded SHA-256
`049bfda57c8975183dbee92ec638846ef98900b92fc3590289a27ce93574abb0`.

Gate 8B's old production authorization cannot authorize new production after
Packet 1 because `src/ns_persistence/types.py` belongs to its frozen transitive
source closure. This is intentional provenance rejection, not a failure of the
retained public replay. Any Gate 8C production still requires the new identities
and authorization sequence frozen in the Gate 8C plan.

## Falsifier and claim ceiling

The direction fails if a mutation-resistant implementation cannot preserve the
fixed-enstrophy geometry, reproduce the exact discrete gradient with bounded
memory, make deterministic monotone progress, survive durable restart/replay,
or recover the preregistered resolved `E0=50` qualitative anchor.

Even a full Gate 9A pass would be an E2 finite-dimensional numerical
reproduction. It would not certify a local or global maximizer, continuum
convergence, singularity, regularity, or any Clay case.

## Packet 2 bounded-evaluator design freeze

The bounded-memory objective/adjoint evaluator was frozen before code after
seven independent review rounds. The source-mapped findings file has 180 lines
and SHA-256
`c2ea4312bd0f4804e2c46dc4832b3b268a9f2bd5baed5c414eb9de81e2d092c5`.
Three mathematical, implementation, and hostile reviewers voted `GO` on the
631-line design candidate with SHA-256
`3732e5598b94be7babafad459372c702a86b2e06375f47ff6c8b60d3c1a22885`.
The final design changes only its status line from that reviewed candidate;
its final SHA-256 is
`da4d181f4e4dcc2c3f8e7e292c61db7d873131068cb0682fe39d1a794ed08704`.

The review loop closed false passes in objective normalization, redundant
projection, signed-zero comparison, raw-versus-accepted initial identities,
arbitrary-probe versus objective-gradient roles, complete capability binding,
capability rollback, checkpoint/manifest replacement, transform and allocation
counts, hidden Python/NumPy history, failure-prefix evidence, scratch-root and
ancestor races, crash durability, descriptor/reference leakage, and request-
construction work. The checkpointed-adjoint formula is frozen at `20M` forward
and `36M+4` inverse FFTs; the four constant inverse transforms validate the
initial state, terminal state, terminal covector, and returned initial
covector.

The next implementation worker owns exactly five code/test paths. It may run
only calibration tests, including Gate 8B parity and the N=24 fresh-process
storage sentinels. It may not run the optimizer, a resource benchmark, Gate 8C
production, or any `E0=50` source-anchor trajectory.

```text
Claim: Packet 2 now has a source-bound, independently reviewed, falsifiable
       implementation contract.
Status: E1 protocol evidence; implementation absent
Classification: calibration infrastructure
Clay door: none
```

## Packet 2 implementation core held at hostile review

The first five-path Packet 2 implementation candidate was frozen before
repairs at these SHA-256 identities:

| Path | Held SHA-256 |
|---|---|
| `src/ns_persistence/types.py` | `240cebd1676747ada1247600149b154cd53ea757c76d959de0bfde4c1fdd7238` |
| `src/ns_persistence/g2_optimizer_models.py` | `e0afcaeff8f228566f0155f4e30155c762eb695f0a22bb9a8357d52f90fcd47b` |
| `src/ns_persistence/g2_optimizer.py` | `aeb85fb2b297ca5fbd2325ecff289549b1bedf6b038eb3b3c225df24bab7b517` |
| `src/ns_persistence/g2_optimizer_evaluator.py` | `e2969ffe9534d2f336016169e767fa98dfc07e7b46dad7cca518bc1662820a8c` |
| `tests/test_g2_optimizer_evaluator.py` | `a072cf72e972e5d01ac85c89eefd7a6f925f9d1720ae0874ec366cb1c48e8695` |

Root replay passed 143 combined evaluator, Packet 1, spectral, and time-
integration tests in 73.50 seconds. Ruff, formatting, focused strict mypy,
`git diff --check`, and the forbidden evaluator-source search passed. The
live Python and Pydantic scanners reported no parse errors. Their new broad-
exception review sites are at durability and cleanup ownership boundaries;
the nullable failure-trace finding exposes one of the unresolved obligations
below.

An independent mathematical review classified the discrete evaluator core as
GO. It recovered the exact transform formulas `4M/(8M+2)` for state,
`8M/(24M+4)` for state-tangent, and `20M/(36M+4)` for checkpointed adjoint.
Independent NumPy spies at `M=2` observed `8/18`, `16/52`, and `40/76` forward/
inverse transforms. Gate 8B terminal and initial-covector bytes agreed at
strides `1`, `9`, and `80`. The arbitrary transpose error was
`2.380669709425233e-16` with nonvacuity `0.8189179002071432`; the manifold
finite-difference primary error was `3.3706783002234286e-9`, with best adjacent
error `9.732836963231372e-10` and nonvacuity `0.01715523368632022`.

The implementation and hostile reviews still returned NO-GO for Packet 2
authority. The held tests or implementation can false-pass because:

1. structural validation uses the integration absolute tolerance and the
   mixed-tolerance `inverse_real` check instead of the request's frozen
   relative Hermitian tolerance; a divergence-free field with Hermitian
   residual ratio `0.866` was accepted under a loose valid context;
2. the reported live-history maximum counts only the segment list while stale
   aliases keep `accepted_initial` and prior segment arrays alive;
3. failure records discard their partial operation prefix, and interruption
   is classified as deterministic rather than operational;
4. descriptor cleanup can stop at the first failing `close` instead of
   releasing every remaining descriptor;
5. reversal redundantly projects the already derived and structurally checked
   terminal covector, contrary to the frozen no-second-projection ordering;
6. NumPy FFT spying covers state only, reverse digest records are not compared
   with the full-history oracle, and corruption timing covers only terminal
   checkpoint `M` in a one-segment run; and
7. the backing-span allocation registry, fresh-process RSS sentinels, typed
   fixture trace, full count mutants, coherent corruption graph, filesystem
   race/crash matrix, descriptor baseline matrix, and audit-only loader remain
   absent.

The held implementation therefore proves a promising finite-dimensional
numerical core, not the bounded-memory and durable-authority contract. Repairs
are frozen into four sequential packets: structural/failure truth; allocation
and RSS truth; scratch durability/races/loader; then complete counter and
acceptance-matrix closure. Packet 2 remains in progress. No optimizer,
resource benchmark, Gate 8C production, or `E0=50` source-anchor run is
authorized.

```text
Claim: the held Packet 2 core reproduces the exact finite-dimensional
       objective adjoint and its two derivative checks.
Status: T2 numerical core verified; Packet 2 authority withheld
Classification: calibration infrastructure
Clay door: none
Falsifier: any repair changes the frozen parity, transpose, finite-difference,
           transform-count, or bounded-storage result instead of exposing a
           prior false pass.
```

## Packet 2 amendment 1: projection-order contradiction resolved

The held core exposed an inconsistency inside the frozen Packet 2 gates. The
design correctly required reversal to start from the already formed terminal
covector `canonical(P(q^2 P(u_M)))` without a repair projection. The sealed
Gate 8B reverse helper instead starts from `canonical(P(z_T))`, while the
Packet 2 parity clause required its resulting `z_0` bytes. Floating-point
projection is not byte-idempotent: the frozen fixture differs in 4,634
binary64 words at `z_T` and 55,284 words at `z_0`, although the relative
coefficient L2 discrepancies are only `1.3027383494065948e-18` and
`1.8136262127616415e-17`.

Amendment 1 makes the Packet 2 operation order authoritative. Exact `z_0` and
per-step reverse-digest parity now use an independent test-only full-history
oracle seeded with the pre-reprojection `z_T`; legacy Gate 8B `z_0` is retained
only as a `delta_L2 <= 1e-14` compatibility diagnostic. The unchanged
transpose and centered finite-difference gates must be rerun under the amended
order, and the known reprojected-seed path is a required red mutant.

Mathematical and implementation reviewers both voted `GO` on the exact
109-line candidate SHA-256
`8d53086f1876dba7f7c0efb65c367624374f652ab51a716da3d1afa76801721b`.
Only status text changed during the administrative freeze and a later footer
consistency correction. The final file
`research/g2-optimizer-packet2-amendment-1.md` has SHA-256
`aab6b18e54f8c640bc36a39563e705242e1f678231f3a82e644cd1afcf9244e8`.

```text
Claim: Packet 2's terminal-covector operation order and parity oracle are now
       simultaneously executable.
Status: E1 protocol repair frozen; implementation pending
Classification: calibration infrastructure
Clay door: none
```

## Packet 2 Repair 2A accepted

Two repair iterations closed the held core's structural, failure-evidence, and
projection-order defects. The accepted identities are:

| Path | Repair 2A SHA-256 |
|---|---|
| `src/ns_persistence/types.py` | `6993867a86e7fc4a1c0fb3bec761cf1719c2a2efa42c56590fce09bb65615a89` |
| `src/ns_persistence/g2_optimizer_models.py` | `602714256e91f5f418ed69b20890e8bb83299d41e3105e7bdf1e1eae18f2d4dc` |
| `src/ns_persistence/g2_optimizer_evaluator.py` | `190e89cc5d218b121fada720a142a9a0a1dc285609838f0928c9b202cf404248` |
| `tests/test_g2_optimizer_evaluator.py` | `47cad79346fd069c89ab52918b393c3e3b90e90ff1bb06148ee5a0aeeec5dfa8` |

The evaluator now consumes the call before revalidating the complete request,
so `model_copy` and `model_construct` cannot bypass the exact `1e-12`
tolerances. A counted complex structural inverse enforces the relative
Hermitian criterion and rejects the reproduced one-sided-mode ratio
`sqrt(3)/2`. Typed deterministic and operational failure records retain their
append-only event prefix, observed transforms, allocations, progress, and job
ledger. Manifest and post-segment inventory failures record the operation that
failed rather than the preceding phase.

Amendment 1 is implemented: reversal begins from the pre-reprojection `z_T`.
An independent local full-history oracle validates every recomputed endpoint
and every reverse digest at strides `1`, `9`, and `80`. The legacy projection
path remains a detected red mutant and a `delta_L2 <= 1e-14` diagnostic. The
unchanged transpose and centered finite-difference gates pass under the new
order.

Root replay passed 156 evaluator, Packet 1, spectral, and time-integration
tests in 107.72 seconds. The implementation worker separately passed 51
evaluator tests; mathematical and hostile implementation reviewers both
returned `GO` on the exact final bytes after replaying the forged-request and
stale-phase attacks. Ruff, formatting, strict mypy, and `git diff --check`
passed.

This vote is limited to Repair 2A. Packet 2 remains in progress. Allocation
events are not yet backed by a live-span registry, stale-reference and hidden-
history attacks remain, and fresh-process RSS, descriptor/race/crash,
audit-loader, complete corruption, and full counter-mutant matrices are not
yet closed. Gate 8C production remains forbidden.

```text
Claim: Packet 2 Repair 2A enforces truthful structure, adjoint operation order,
       and partial failure evidence at the finite-dimensional evaluator.
Status: implementation verified at T2/C2; Packet 2 authority still withheld
Classification: calibration infrastructure
Clay door: none
```

## Packet 2B live-storage protocol frozen

The resource repair was frozen before implementation after three review
rounds. The first draft's arithmetic was correct but its tests could allocate
the hidden sentinel in both baseline and mutant, conflate disk siblings with
RSS, relabel hidden history as output, inspect raw files only after cleanup,
and demand weak-reference release while an exception traceback still owned the
frame. A later draft also tried to exit the registry at zero while registered
raw checkpoints still existed.

The final protocol assigns every evaluator-owned full-field payload an exact
role, backing kind, maximum bytes, operation-event mapping, release point, and
one-to-one output transfer. It records the real temporary `2F` overlap while a
terminal reload ndarray becomes immutable output. On success, durable
precleanup evidence precedes raw unlink/fsync and token release; true zero-
registry exit precedes accepted-result publication; capability registration
remains last. Failure unwinding releases in-memory references but may retain
forensic raw files without claiming successful cleanup.

Independent evidence combines backing-span rejection, weak references after
traceback release, a pre-reversal descriptor barrier for exact raw counts and
bytes, and serial fresh-process RSS pairs. The N=24 hidden-history thresholds
remain `5,508`, `21,060`, and `46,980` KiB for `(M,s)=(16,4),(64,8),(144,12)`.
Only mutants allocate `H`; stacked-array, immutable-bytes, and multi-owner
Python-cache variants each prove final liveness by streaming digests before the
RSS sample and return only small evidence after sampling. Every baseline/mutant
pair must retain exact scientific digests and counters.

Mathematical/resource and implementation reviewers both voted `GO` on the
280-line candidate SHA-256
`2c336266e6869554b822858a5202f3a74d853373438f890092c609bc9cbd8c9d`.
Only the status line changed during the administrative freeze. The final
`research/g2-optimizer-packet2b-resource-repair.md` SHA-256 is
`587704e22de873450b6905306edd4805d76d41bbed5ec67fbbe7da383935ed60`.

```text
Claim: Packet 2B has a mutation-resistant, independently reviewed
       live-storage and RSS implementation contract.
Status: E1 protocol evidence; implementation absent
Classification: calibration infrastructure
Clay door: none
```

## Packet 2B amendment 2: inherited-HWM oracle repair

The first Packet 2B implementation candidate did not pass its complete test
module. Direct allocation, lifetime, raw-descriptor, and hostile gates passed
`28/28`, and two isolated RSS runs distinguished all three frozen mutants.
The complete evaluator run instead ended `79 passed, 3 failed in 102.50s`;
every late RSS pair reported an exact zero delta. Packet 2B remained `NO-GO`.

The cause was independently reproduced at the operating-system boundary.
After one parent rose from `25,276` to `215,132 KiB`, a fresh exec child began
with `ru_maxrss=215,132 KiB`; a second parent and child both began at
`306,632 KiB`. Linux fork/exec launch therefore preserved the already-heavy
pytest parent's high-water floor even though multiprocessing used `spawn`.
Standalone Run A observed deltas `9,696`, `41,848`, and `93,484 KiB`; Run B
observed `10,712`, `41,528`, and `92,988 KiB`, all above the unchanged frozen
thresholds. The two runs remain separate because an intermediate report
incorrectly blended their absolute peaks; that provenance error was corrected
before freeze.

Amendment 2 replaces only the late direct launcher with one early low-HWM
coordinator. It serially spawns a fresh worker for every baseline and mutant,
uses strict canonical bounded Pydantic JSON messages, receives before joining,
reaps every failure path, and binds each result to coordinator PID and
immediate pre-launch HWM plus worker PID, PPID, and spawn method. Exact paired
launcher-HWM equality is mandatory. A 256 MiB parent-only contaminant must
first reproduce the direct-launch failure and then prove broker separation.
Schedules, hidden-history sizes, thresholds, pair order, `ru_maxrss`, scratch
isolation, sampling point, and all scientific equality gates are unchanged.

The independent hostile reviewer returned `GO` on the 491-line candidate
SHA-256
`dfa3da9e95a6d21ee7352f92d152d8baec24cd9da3e87271a14dad0abdbc5318`.
Only status changed during administrative freeze. Final Amendment 2 SHA-256 is
`b9a4622ebe7467a959a66b790008ec0b40f9dc589db7d48e791eb5df905f8e8e`.

```text
Claim: Packet 2B's RSS oracle now has an executable, order-resistant launch
       contract for the isolated evaluator-module gate.
Status: E1 protocol correction frozen; implementation authorized
Classification: calibration infrastructure
Clay door: none
Falsifier: any amended pair inherits the contaminated pytest-parent HWM,
           launcher HWM drifts within a pair, IPC or process cleanup violates
           the frozen contract, or any numerical digest or threshold changes.
```

## Packet 2C scratch-durability protocol frozen

Packet 2C was frozen only after three hostile reviews. The first review
reproduced the Linux `mkdirat` to `openat` directory-substitution gap, found
missing containing-directory fsyncs, and rejected incomplete hard-crash and
close-failure coverage. The final protocol states the unavoidable exclusive-
parent precondition during directory adoption instead of claiming atomic
create-and-open semantics. Removing that precondition would require an
already-open trusted directory capability outside this packet.

The accepted contract adds root and child-directory durability boundaries,
two full pathname-identity walks, real replacement/symlink attacks for every
test-owned component, non-mutating ordinal faults for the retained immutable
prefix, exact atomic-writer and cleanup crash matrices, exhaustive descriptor
closure, a two-record lifecycle, and a read-only audit union that can never
become same-process authority. Its locked matrices contain 360 writer cases
and 204 lifecycle cases. The OS inventory accounts for descriptor reads,
writes, scans, fsyncs, and mutations; `writev` and `rename` are forbidden.

The third hostile review returned `GO` on the 790-line candidate SHA-256
`7666e3f33f0880141a1e761fc1503e026c12dcef13072850079a894e2bec872e`.
Only status changed during administrative freeze. Final Packet 2C SHA-256 is
`582c44e437df8390d2535693754464602ec9d68b43d0429e9092e9afee2f0100`.
Implementation remains blocked until Packet 2B is accepted at exact source
and test hashes.

```text
Claim: Packet 2C has an independently reviewed scratch-containment,
       durability, crash-state, and audit-only inspection contract.
Status: E1 protocol frozen; implementation blocked on Packet 2B acceptance
Classification: calibration infrastructure
Clay door: none
Falsifier: the exclusive-parent precondition is violated or concealed, any
           matrix case lacks its live hook, a disk remnant becomes authority,
           or accepted Packet 2B mathematical/resource evidence changes.
```

## Packet 2B held implementation rejected and repair protocol frozen

The first Packet 2B implementation remains a checkpointed `NO-GO`. Its exact
held files are:

- `src/ns_persistence/types.py` at
  `2553f48bca756d1b9118be1185473492de9fc1f8d12e0fdf3673e138ead50333`;
- `src/ns_persistence/g2_optimizer_models.py` at
  `3ec9cc065c6f26fa029fd40e249f9c26f243c33769a28866f9cd00be7c12fc4c`;
- `src/ns_persistence/g2_optimizer_evaluator.py` at
  `eaecd2fb6252ee24a0a3921d66fe52e1c1abd6a821d4fe38fc28dde08b2ce1fb`;
  and
- `tests/test_g2_optimizer_evaluator.py` at
  `4bf6932b77d9736ae66ec336641aaf5641ac96f9e1ff081c2fe780e5fdd69c91`.

The implementation did establish useful subordinate evidence. The inherited
evaluator slice passed `51/51`; the direct allocation, lifetime, descriptor,
and hostile matrix passed `28/28`; the adjacent Packet 1, spectral, and time
tests passed `105/105`; and the Amendment 2 focused process slice reached
`15/15` with all three RSS deltas above their frozen thresholds. An intermediate
test hash passed `94/94` in `106.83s`. That evidence does not transfer to the
final held test hash: the latter was changed afterward to refine failure
schemas and was not rerun. On the exact held bytes, collection found 94 tests,
strict mypy passed, and Ruff found two `B904` errors at test lines 1103 and
1127. These facts are retained as diagnostics, not acceptance evidence.

Hostile review then found four production defects. Public
`note_registry_clean()` and `register_capability()` let a caller authorize two
arbitrary capabilities; root reproduced `forged_capabilities_accepted=2`.
Actual writer, reader, and comparator memoryviews were created after a
throwaway validation view and never entered the registry. `replace_array()`
omitted permanent semantic-role history, allowing a released but live
`checkpoint_load` owner to return as `accepted_state`. Finally, the recorded
physical high-water scalar was never asserted and therefore did not prove the
required terminal reload/output overlap.

The same review rejected the Amendment 2 test implementation because its
failure models admitted 22 unreachable phase/code pairs, valid worker failures
could crash their coordinator mapping, response evidence was not bound to the
actual launched process and command, cleanup could mask a primary failure,
and overflow, EOF, shutdown, fixture, and post-start resource paths were not
closed. A direct same-process reproduction confirmed that the public authority
surface was forgeable before any repair was attempted.

The repair preregistration took three exact review rounds. The first 542-line
candidate at
`5996306b2ee4d8bae33344f15564168577a5abaf7a5e2011e720a37af5144ad5`
received mathematical/resource `GO` and hostile implementation `NO-GO`.
It did not reconcile legitimate result reconstruction, lacked a real
comparison-buffer lifetime oracle, permitted a scalar-only `2F` test, and
specified impossible pre-close failure guarantees. The 580-line revision at
`4be161bf8879918e8d2824fd3d24bc617937c9335deddd3619052f36a58bf2e6`
closed those defects but remained `NO-GO`: byte-identical calls could replay a
prior capability, exact EOF contradicted the persistent coordinator, start
failures were forbidden from using their validated command identity, and
positive compatibility cases were mislabeled as rejecting mutants.

Both independent reviewers returned `GO` on the final 639-line candidate at
`273c16d1a119d34f5d27ca0a3f8837a09156e4638df13a669ca93956dc78cefe`.
It freezes one live completed capability invalidated by every subsequent
evaluator call, while exact reconstructed results remain usable for geometry
before that event. It requires private call-bound clean receipts, registry-
managed full and sliced I/O aliases, a weak-referenceable comparison exporter,
permanent semantic owner history, and an actual-record terminal `2F` overlap
observation. The RSS harness now has exact reachable failure variants,
command/process provenance, distinct worker/persistent-coordinator/shutdown
completion rules, exhaustive primary/secondary cleanup, bounded bidirectional
IPC, and unchanged scientific and threshold gates.

Only the status line changed during administrative freeze. The final
`research/g2-optimizer-packet2b-implementation-repair.md` SHA-256 is
`5117cce3608ab26bbddf55ca0d9c041a2234f2af11f3f128347282945606938b`.

```text
Claim: Packet 2B now has an independently reviewed implementation-repair
       contract for the held authority, alias, role-history, physical-overlap,
       and RSS-harness defects.
Status: E1 protocol frozen; held implementation remains NO-GO
Classification: calibration infrastructure
Optimizer output: absent
Clay door: none
Falsifier: any named mutant survives, a later call does not invalidate prior
           authority, an actual I/O alias escapes accounting, scientific bytes
           change, an RSS gate weakens, or a fifth implementation path changes.
```

## Packet 2B R1--R4 implementation accepted; command erratum frozen

The first R1--R4 candidate preserved all production and science boundaries and
passed 53 focused tests, eight exact science-compatibility tests, and 105
adjacent optimizer, spectral, and time-integration tests. Independent
mathematical review returned `GO`, but hostile implementation review correctly
withheld acceptance because the tests had not yet transplanted stale receipts,
retained sibling/cross-context aliases, proved complete atomic rejection state,
or mutated every physical-overlap record field.

The evidence repair changed only
`tests/test_g2_optimizer_evaluator.py`, from candidate SHA
`d236f46ea6cc3af954dfc35989c3fab6c7e6c1afdcf223475dc4a4c745e1d613`
to final SHA
`e893c891e2eed9bf9cba1603d4cb704339c0a029c55b3029d034693de5473b61`.
The complete focused gate then passed `65/65`, and the six named science
selectors produced eight passing parameterized cases. Hostile review found no
remaining supported-path production bypass and verified all 26 R5 function
bodies remained AST-identical to checkpoint `a111600`.

Root replay then exposed a separate preregistration defect: the two frozen
focused commands omitted the five one-thread environment values required by
the module-autouse early coordinator. The unamended R1 command stopped with
`1 error, 92 deselected`; the unamended science command stopped with `1 error,
149 deselected`. Passing runs with added environment values were initially
diagnostic only and were not mislabeled as authority.

Amendment 3 supersedes only those two command invocations by inserting exact
`OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`,
`NUMEXPR_NUM_THREADS=1`, and `VECLIB_MAXIMUM_THREADS=1` assignments. The first
144-line candidate at
`0373f9aa66e9da247c6f31df91dbe6bf97b1b6e4c21e01d8cbb166bed29fc5e6`
was rejected because it assigned the focused command's 92 deselections to the
science command too. Both reviewers returned `GO` only after the provenance
was split correctly in the 156-line candidate at
`7100016941c1457908cc3c97e511c4fb2323829f4bea07b90f1c28f6098880e7`.
Only status changed during administrative freeze. Final Amendment 3 SHA-256 is
`ebdab621f50c25e15f4cef3c6e9eaf9b0e4352d3f4c2f07634c2d12586019808`.

Against the exact final R1 pins, root replay of the corrected commands passed
`65 tests, 92 deselected` and `8 tests, 149 deselected`. The accepted R1--R4
file hashes are:

- `src/ns_persistence/types.py`:
  `27a7956ab05cac47202dec1017d73dc10095e869451b9f5fb2eeefa6c2e8c5ef`;
- `src/ns_persistence/g2_optimizer_models.py`:
  `3ec9cc065c6f26fa029fd40e249f9c26f243c33769a28866f9cd00be7c12fc4c`;
- `src/ns_persistence/g2_optimizer_evaluator.py`:
  `67125c432bbaa3cb692cf73fad224d556dcea9551eecd2f485dfa280891df8da`;
  and
- `tests/test_g2_optimizer_evaluator.py`:
  `e893c891e2eed9bf9cba1603d4cb704339c0a029c55b3029d034693de5473b61`.

These bytes implement a context-generation and call-bound one-shot receipt,
one live capability invalidated before every later evaluator call, exact-result
reconstruction compatibility, registry-managed actual full/slice I/O views,
a weak-referenceable comparison exporter, permanent live-owner role history,
and an actual-record terminal `2F` observation. Strict mypy, production Ruff,
formatting, and `git diff --check` passed. The only remaining four-file Ruff
findings are the two already-frozen R5 `B904` sites.

```text
Claim: Packet 2B R1--R4 authority, alias, role-history, and physical-overlap
       repairs satisfy their frozen hostile and exact-science gates.
Status: T2/C2 accepted slice; Packet 2B remains NO-GO pending R5
Classification: calibration infrastructure
Optimizer output: absent
Clay door: none
Falsifier: any accepted hash changes, an R1--R4 mutant survives, exact science
           parity changes, or R5 evidence is inferred from this partial result.
```

## Packet 2B R5 accepted and Packet 2B closed

R5 required four implementation-review rounds after R1--R4 acceptance. The
first complete candidate changed only the evaluator test module, at SHA-256
`1f56584babaebe592264aef7229f745128700ec62414c1f2065f1d9845b9a9d1`,
and passed 357 tests. That green run was rejected. Its 56 fault cases drove a
parallel synthetic dispatcher instead of the actual launcher and coordinator
shutdown paths; a real `KeyboardInterrupt` after the first worker-endpoint
close escaped with a live child and three open handles. Cleanup after a started
worker was mislabeled as a start failure, and the eleventh shutdown-failure
response variant had no live emission path.

The live-path candidate at
`4ffa38921388172a4f7ff9e8c7f9c54d94e85e0b253cc01b98bcc92b9de3502d`
closed those three defects and passed 363 tests. It was still rejected for two
composition failures. Its HWM sample was separated from the actual
`Process.start()` by fault-controller work, violating Amendment 2's immediate-
pre-start provenance. Also, a failed ordinary request cleaned every coordinator
resource but did not mark the harness closed; mandatory fixture teardown then
polled an already-closed handle and could mask the original typed failure.

The next candidate at
`eb403fd8765f7737411134f68918078633586e55d93130542a91034a2dd09a5b`
made HWM/start adjacent and made repeated harness close verify-only and
idempotent. Review rejected it because the single absolute job deadline was
created after `Process.start()`, excluding spawn time from the frozen 600-second
budget. The final candidate establishes that deadline first, executes the
pre-start fault hook, samples Linux `ru_maxrss`, and then immediately calls the
actual `Process.start()` with no intervening operation or later deadline reset.

Both independent reviewers returned `GO` on final
`tests/test_g2_optimizer_evaluator.py` SHA-256
`ce8da3e9cb0fc1f6bad223d10a743a1a642b807eceb9d63b65c8f97725894940`.
The exact top-level union counts are `4/2/11/5`; all
`12 + 2 + 110 + 20 = 144` ordered discriminator substitutions are rejected at
the complete receiving boundary. Reachable phase/code models, worker versus
launcher provenance, command/PID/PPID/variant/start-method binding, bounded
receive-before-join, worker/persistent-coordinator/shutdown completion rules,
and bidirectional overflow/EOF/trailing-record behavior all have live gates.

All 56 lifecycle injections traverse the real launcher or harness. The cleanup
evidence covers 72 ordered fault cases, all 32 before/after exception variants
for the eight terminate/reap/kill actions, and all 20 post-real-close variants
for the ten owned process/connection close actions. A request failure followed
by fixture teardown and two explicit `close()` calls preserves its original
primary and leaves zero live resources. Cleanup after successful start retains
the exact worker PID, and `_RssShutdownFailure` is emitted, decoded, bound, and
preserved with its ordered child and parent cleanup failures.

Final isolated RSS evidence kept every frozen size, schedule, threshold, and
scientific comparison unchanged:

| mutant | delta KiB | required KiB |
|---|---:|---:|
| stacked history | `8,988` | `5,508` |
| immutable bytes | `41,896` | `21,060` |
| replay cache | `93,556` | `46,980` |

Only the paired deltas and thresholds are promoted here; the exact absolute
peaks remain in the worker run record and were not independently reproduced by
root output. Each pair nevertheless passed the bound command, PID, PPID,
`spawn`, variant, equal-launcher-HWM, liveness-digest, and exact-science gates.

The implementation worker passed the final 364-test module in `136.64s`, the
213-case R5 selector, the three isolated RSS pairs, 65 R1--R4 cases, eight
science cases, and 105 adjacent tests. The hostile reviewer independently
passed the complete isolated module in `138.17s`; the mathematical/resource
reviewer passed the isolated RSS and R1--R4 gates. Root finally replayed the
exact 364-test module in `136.37s`. Root Ruff, format, strict mypy, and
`git diff --check` are clean. Production remains at the R1--R4 accepted hashes;
only the test hash advanced under R5.

```text
Claim: Packet 2B truthfully enforces the frozen finite-dimensional evaluator
       authority, live-storage, alias, RSS, IPC, and process-lifecycle gates.
Status: T2/C2 accepted; Packet 2B closed
Classification: calibration infrastructure
Optimizer output: absent
Clay door: none
Next gate: Packet 2C scratch durability and audit-only inspection
Falsifier: an accepted hash changes, a named lifecycle or storage mutant
           survives, an RSS pair misses its threshold or science equality,
           or later work reads Packet 2B as optimizer or PDE evidence.
```

## Packet 2C accepted-base activation frozen

Frozen Packet 2C deliberately had no implementation base. Its status and lines
15--18 kept implementation blocked until Packet 2B closed and the accepted
four-file state was recorded. Packet 2B closed at commit
`0799f013d89ff07c21a0a5b4f58b725b2535c0ba`, with exact hashes
`27a7956a...`, `3ec9cc06...`, `67125c43...`, and `ce8da3e9...`. Two independent
activation audits nevertheless returned `NO-GO`: the frozen status could not
be inferred away, its full evaluator command omitted the mandatory five-value
thread environment, and its phrase "capability registration" needed an exact
mapping to the accepted private receipt/reserve/digest-bound commit protocol.

The activation amendment then required five review rounds. None of the rejected
candidates authorized implementation:

- candidate `e4b33742825c8206ae3a380d8458fdcd8973e3d1f8dab68ffe686cab574b8d92`
  corrected the thread values but omitted a writable UV cache; root reproduced
  a read-only default-cache lock failure before pytest started;
- candidate `0c47e57af6a1aaf6275ec25d07bb545806298cbde475287d660ce69fa93f7fa8`
  made the full evaluator command executable and passed all `364` tests, but
  preserved six other `uv run` commands which could fail at the same default-
  cache lock;
- candidate `16a987ae2fbffb681428001830bde55736d37c262ce71ec1112a9019da3f0bc6`
  supplied a writable `/tmp` cache, `--no-sync`, and bytecode suppression to
  every UV command, but its repository-wide format check failed on `42`
  pre-existing files outside Packet 2C ownership;
- candidate `bea793789e0bea77cd87d0183571ab95c9a99912fe68417e0cdfad7433a59b7a`
  narrowed formatting to the four owned files, but the frozen first source
  search still contradicted its zero-hit expectation by finding Packet 2B's
  accepted defensive `isinstance(array, np.memmap)` rejection; and
- candidate `735d89b42fd2d3f173103c64aef7146cf100053e85b0a26338c8a3da2bb7ae6d`
  classified that sole defensive type reference, but the complete OS inventory
  then exposed two direct `os.fsync(adapter.root_fd)` calls outside the mutable-
  adapter locus required by final Packet 2C.

The final candidate
`70296fb90d3c11146bd648ca7f4f8b2648f1e5ed9bab1629929c4dd9322ded8b`
records both fsync calls as noncompliant starting-state seams, not exceptions.
Packet 2C must move them behind a private adapter method while retaining their
two exact durability stages. Either surviving direct call, a third orchestration
filesystem call, or stage movement is now a final falsifier. Historical commit
`661ef47` remains provenance and is explicitly not the implementation base.

The corrected verification block passed against unchanged accepted Packet 2B
bytes: `364` evaluator tests, `105` adjacent tests, repository-wide Ruff,
four-owned-file formatting, strict mypy over `397` source files, and
`git diff --check`. Scanner outputs were byte-identical to the accepted Packet
2B baselines, at Python scan SHA-256
`5a7ff752f26fcf79cea6bf7ca66962019deb448b07052d20d2ddd37e4b185647`
and Pydantic scan SHA-256
`2b9e7fb27aa1e1df57c2aefeea7456b318d23eaf0dac62d3fd0dc38a7a2de306`.
The first source search returned exactly the non-memmap rejection; searches
two, three, four, and six returned zero. The complete accepted-baseline OS
inventory contained `12/19/1/7/1/4/2/2/10/2/3/1/2` hits for
open/close/stat/fstat/scandir/read/readv/write/fsync/mkdir/unlink/rmdir/replace,
with zero fdopen/writev/rename hits. Every call except the two declared fsync
repair seams classified under the frozen table.

Both independent reviewers returned `GO` on the final candidate after binding
the unchanged complete-block run evidence and rerunning all six source
searches. Only the status line changed during administrative freeze. Final
Packet 2C Amendment 1 SHA-256 is
`c85398517a6dca66ca4cedeba98d44a4a5b62208b62d03d6f685e8f73087eccd`.

```text
Claim: Packet 2C has an exact accepted Packet 2B implementation base, an
       executable verification contract, and a private-authority interpretation.
Status: E1 activation amendment frozen; Packet 2C implementation authorized
Classification: calibration infrastructure
Optimizer output: absent
Clay door: none
Next gate: implement Packet 2C in exactly four owned paths and pass its complete
           durability, race, crash, cleanup, loader, search, and preservation gates.
Falsifier: a bound hash changes, an unrecorded path changes, either direct fsync
           seam survives final review, a disk artifact becomes authority, or
           activation is promoted as optimizer or PDE evidence.
```

## Packet 2C implementation repair frozen after rejected green candidate

The first Packet 2C implementation candidate at commit `abb74cb` is preserved
as rejected evidence. Its `1132` evaluator tests and `105` adjacent tests were
green, but two hostile reviews reproduced defects that the suite did not see:
generic raw writes bypassed Packet 2B authority; the lifecycle matrix reused
wrong empty-root rows; fault tests trusted stage labels; qualification called a
private adapter; the raw oracle trusted production paths and digests; failure
evidence could not represent reachable primaries and secondaries; audit bypass
models, exact matrix membership, `os.dup` ownership, and semantic aliases were
not closed. The rejected hashes remain bound in the repair contract rather than
being reinterpreted as partial acceptance.

The repair preregistration then required ten read-only review rounds. Early
drafts were rejected before implementation for incomplete failure-record
preparation evidence, missing live-alias cleanup, a missing accepted-state
digest, false projection names, noninjective repeated-stage coordinates, and a
wrong optimized-versus-accepted fixture label. Candidate `6cc41960...` still
could not represent failure-record cleanup secondaries or the accepted initial
digest. Candidate `fd377cb9...` added those fields but still admitted primary
alias/descriptor cleanup under no truthful variant, underconstrained checkpoint
ordinals, ambiguously named the final history check, and lacked successful-call
point coverage. Candidate `76f396f9...` closed those items and received one GO,
but the other reviewer found impossible cleanup primaries, duplicate resource
encodings, and construction points wrapped around attribute access.

Candidate `b61eec6c...` made cleanup secondary-only, made alias ownership
disjoint, and bound the real nested constructors; it was rejected because
`os._exit` cannot create post-exit structured evidence, three filesystem checks
had duplicate lifecycle/finalization owners, and nested constructor ownership
was unspecified. Candidate `7bc37b26...` made crash evidence parent-observable,
froze innermost ownership, separated finalization postconditions, and bound
failure-record coordinates. It received one GO, but the second reviewer found
one remaining collision: accepted-envelope equality belonged to both lifecycle
reread and finalization confirmation.

The final reviewed candidate `a634094862c3a76f6b1c9e821a28ada3eb265fa796c20b2a1dbbb482636b2913`
assigns filesystem read and strict JSON/model validation only to lifecycle and
expected-envelope equality only to `_confirm_accepted_reread`. Both independent
reviewers returned GO on those exact `1383` lines. The only later edit was the
administrative status freeze. Final Packet 2C implementation-repair SHA-256 is
`b71c61e7730eb6faca9c123a22e4e1eea30dd346a2e2c65cca2455e089950237`.

The frozen contract contains seven exact oracles: `360` writer rows, `204`
lifecycle rows, `108` qualification rows, `38` component-race rows, `24`
segment-adoption rows, `15` descriptor-close rows, and `274` successful setup/
computation/finalization points. The successful-point digest is
`ca455a84722f5706636a8feabb3f4d98e76e8417e0fb5aaaf52b9c88e2923a10`.
Its `162` independently named mutation records have digest
`8e480e8db983de7158a17bc1824e6be029b747f7494c522d5dc016b364c9edac`.
The optimized request digest `5cd499fd...` is distinct from the accepted
projected state and step-zero raw digest `6598a052...`; context, schedule,
manifest, and all three raw hashes are frozen separately.

```text
Claim: Packet 2C has an implementation-ready, independently reviewed repair
       contract for nonvacuous scratch durability and audit evidence.
Status: E1 contract frozen; implementation not yet verified
Classification: calibration infrastructure
Optimizer output: absent
Clay door: none
Next gate: implement the frozen repair in exactly four owned paths, run every
           complete/focused/scanner gate, and obtain two new source-level GO votes.
Falsifier: a frozen contract or accepted Packet 2B hash changes, any exact matrix
           or mutant loses membership, a false primary/owner passes, disk state
           becomes authority, or infrastructure is reported as optimizer/PDE evidence.
```

## Packet 2C second implementation candidate rejected and Repair 2 frozen

The second Packet 2C implementation candidate is preserved at commit
`7d91890390f75ef483ecd9192b16456dd2dcde7f`. It passed `1705` evaluator tests,
`105` adjacent tests, all reported matrix counts and digests, the reported
`162`-mutant digest, strict mypy, Ruff, four-owned-file formatting, scanners,
and `git diff --check`. Those green results did not constitute acceptance.

Two independent source-level reviews reproduced six evidence failures. The
public audit loader accepted a gapped raw set `P+D+M+R[0,4]` as precleanup and
trusted a serialized failure lifecycle label rather than deriving it from the
phase, point, progress, and artifacts. Manifestless forensics did not compare
raw metadata SHA-256 with its corresponding artifact. The entire `108`-case
qualification matrix and the component-index cases entered a private adapter
instead of the public evaluator. Post-entry assertions reopened paths
lexically, while the nominal raw oracle sampled production-owned descriptors
and three expected files rather than inventorying the retained namespace.
Descriptor matrices omitted complete baseline, foreign-witness,
all-owned-`EBADF`, and child-namespace evidence. Several lifecycle cases
asserted only broad exceptions and filenames, six matrix digest tests were not
bound to their actual pytest parameter sources, and many named mutants altered
only copied observations, labels, or source strings.

The exact rejected implementation hashes are:

- `types.py` `8866e4b25d41f333c47458aa85d680f8b9b38e65005292374897bcd84b339d93`;
- `g2_optimizer_models.py`
  `cce53b79200825ee48fffdcdb1511dd20c068fce7a0c96d9e6f5efe073d8b84f`;
- `g2_optimizer_evaluator.py`
  `1e0407312bc59ea40af5e84340dfd050476623beb8779521b5402038b0980798`;
  and
- `test_g2_optimizer_evaluator.py`
  `7181e70f002765b05666fedca5cb32ebae53a2abd6fb91afad45f15e3cdceada`.

No code changed during Repair 2 preregistration. Candidate `69000e43...`
received one GO, but the other reviewer found an impossible inherited
seven-path diff, an abrupt token which conflated zero-work qualification with
post-numerical component states, context-free audit claims about unobservable
live receipts, missing R12--R19 selectors, and an unspecified lexical-path
search. Candidate `45175720...` closed those five items; both reviewers found
that its AST scan began after earlier Packet 2C helpers, and one found its
writer/lifecycle/cleanup token variant still under-discriminated.

Candidate `7716ad85...` moved a unique marker before the complete Packet 2C
region and split those token variants. One reviewer then found that the frozen
segment-adoption matrix still had eight abrupt cases without a legal token, and
that the scope command gratuitously required every permitted file to change.
Candidate `a7fbc3c2...` added a strict segment-adoption variant and an exact
nonempty-subset scope rule. Its only remaining NO-GO was one stale acceptance
sentence which still said all four files must differ. Both reviewers returned
GO only after candidate `540bf1cdd02a0df49c4d23e3efbcd53530bbd2bafe90741936050f09f3b4c872`
removed that contradiction. The permitted status-only freeze produced final
Repair 2 SHA-256
`5fd8377ac2137e3de57d1a83e30a8853a90036d15efd27854391d900da53ec4b`.

Repair 2 freezes R12--R19: complete no-failure audit grammar; durable lifecycle
state derived independently from artifacts and transition coordinates;
unconditional manifestless raw-digest checks; public qualification and
component boundaries; one pre-entry test-owned retained-anchor oracle; a full
Packet 2C AST region with zero lexical evidence calls; exhaustive descriptor
and abrupt-process evidence; exact forensics in all `204` lifecycle rows;
literal-oracle equality against actual pytest parameter sources; and live,
independently rejected behavior for every one of the existing `162` mutant
IDs. It also freezes eight red-first reproductions against the rejected commit.

To prevent further infrastructure recursion, this is the only bounded Repair 2
implementation pass. Success requires two new source-level GO votes on one
exact candidate. Failure is preserved and Packet 2C is parked; later scientific
work may proceed only as explicitly non-production reconnaissance. No Packet
2D is authorized.

```text
Claim: the second rejected Packet 2C candidate has a frozen, non-self-oracled repair contract.
Status: E1 Repair 2 frozen; implementation not yet verified
Classification: calibration infrastructure
Optimizer output: absent
Clay door: none
Next falsifiable gate: one serial bounded Repair 2 implementation and two hostile source-level votes
Falsifier: any audit-grammar false pass, private-boundary substitution, lexical
           post-entry oracle, missing descriptor/process evidence, self-derived
           matrix expectation, label-only mutant, science drift, scope drift,
           or candidate promotion without two exact-hash GO votes.
```

## Packet 2C Repair 2 implementation rejected and infrastructure branch parked

The sole bounded Repair 2 implementation candidate is preserved at commit
`f2921fd250a4153d1416dcc093237f3ac145761f`. It changed exactly the recorded
three-file subset and left `types.py` byte-identical. Its exact hashes are:

- `src/ns_persistence/types.py`:
  `8866e4b25d41f333c47458aa85d680f8b9b38e65005292374897bcd84b339d93`;
- `src/ns_persistence/g2_optimizer_models.py`:
  `6ca4d59796ebe93818a0b1895065f7fd0d4afb71f824730613d47ec807d8ffea`;
- `src/ns_persistence/g2_optimizer_evaluator.py`:
  `13235334bd9585bafebc7429e230ec648162a75804616b1b7cdcefcd65038208`;
  and
- `tests/test_g2_optimizer_evaluator.py`:
  `47f044177a897131ecc3e134c46f8ec1172dc2516dc57be26f9ff78d4b5f23bb`.

The candidate's own complete run passed `2059` tests in `595.09s`; adjacent
science passed `105` tests; the exact `162`-row mutant selection passed; the
seven matrix counts and digests remained `360/108/204/38/24/15/274`; and Ruff,
four-owned-file formatting, strict mypy over `397` source files, scanners, and
`git diff --check` were green. These are preserved run facts, not acceptance.

Both independent hostile implementation reviews returned `NO-GO` on those
exact hashes. Each reproduced production failures through strict/public
boundaries. The evaluator replaced immutable expected raw length and SHA-256
with the observed bytes during failure-forensics construction, so corrupting a
raw before snapshot made forensic metadata equal the corrupt artifact and
differ from the manifest while the public audit still returned typed failure.
The model derived lifecycle state from artifacts alone and separately checked
local point shape; it did not bind point, before/after position, phase,
progress, trace, and ledger to the artifact transition. A coherent transition
relabel therefore passed strict validation and public audit.

The reviewers also confirmed nonvacuous evidence failures. Test-owned retained
anchors were commonly opened only after the public call returned. The shared
descriptor harness checked baseline, witness, and `EBADF`, but only one smoke
test compared an exact semantic role multiset. The `204` lifecycle wrappers
checked only a subset of point and namespace fields, omitting complete message,
secondary, operation-prefix, progress, ledger, retained-identity, receipt, and
authority evidence. Five R18 oracles used module globals rather than pytest's
captured decorator membership. Many R19 rows still ran scenarios, altered
post-boundary copies, or made test-local operations rather than installing a
live production mutation. Qualification and abrupt zero-construction counters
remained literal reports rather than independent constructor/FFT/registry/field
observations.

The bounded-pass stop rule now applies. Packet 2C remains rejected and is
parked. No Repair 3 or Packet 2D is authorized. The accepted Packet 2B
scientific/numerical core is unchanged; Packet 2C scratch durability and audit
authority are not certified. A scientific run from this branch may be labeled
only non-production reconnaissance, must use fresh scratch state, must retain
all numerical convergence and science checks, and may never cite Packet 2C as
passed or treat its disk artifacts as authority.

```text
Claim: Packet 2C Repair 2 passes its own suite.
Status: reproduced run fact; hostile acceptance NO-GO
Claim: Packet 2C durability, failure forensics, and audit evidence are certified.
Status: rejected
Classification: parked calibration infrastructure
Optimizer output: absent
Clay door: none
Next falsifiable gate: non-production G2 scientific reconnaissance using only
                       the accepted numerical core and explicit uncertified-I/O label
Falsifier: any future result cites Packet 2C as accepted, trusts its persisted
           audit state as authority, omits the two reproduced production bugs,
           or reports reconnaissance as a theorem or Clay evidence.
```

## Non-production G2 ascent reconnaissance completed

Packet 2C remained parked. Commit
`800fb14d98997447bbf0953a13edf5dda50b72af` added a separate in-memory runner
which never imports `g2_optimizer_evaluator`, writes no checkpoint, invokes no
scratch audit, and makes no durability claim. It composes the accepted Gate 8B
full-history IFRK4 state/adjoint, generic fixed-enstrophy geometry, radial
retraction, and the preregistered Armijo rule on the unmodified three-dimensional
periodic Navier--Stokes equation.

The deterministic sentinel used `N=24`, `nu=0.01`, `E0=37`, `T=0.015`,
`dt=0.0005`, 30 fixed forward timesteps per objective, `ell=1/(2*pi)`, and the
fixed connected rank-three parameters `0.45/0.30/1.75/positive/positive`.
It stopped at the cap of five accepted optimizer iterations. The terminal-
enstrophy objective sequence was

```text
36.61406810279782
37.29356884557428
37.768939045927574
37.99450591007526
38.03038626538484
38.05088888010808
```

The accepted step sizes were `0.19804026957344473`,
`0.25840172395551386`, `0.42461629083985153`, `0.2233111834690931`, and
`0.1571173251542034`. Trial counts were `(1,1,1,2,2)`: iterations three and
four rejected their unhalved trial and accepted backtrack index one. Maximum
accepted relative enstrophy error was `1.1522314633947557e-15`; maximum
slope/Riesz identity error was `1.1135682455703562e-14`.

The first hostile review found no numerical sign or factor error and independently
measured full-history adjoint versus forward tangent relative error
`8.59e-16`, adjoint versus unconstrained centered difference `2.44e-9`, and
the first retracted slope versus centered manifold difference `5.99e-10` at
epsilon `1e-5`. It nevertheless returned NO-GO because the runner did not
freeze numerical-library thread counts and its typed records admitted forged
Armijo and iteration histories. Repair commit
`738059918ef61d18b423fe20d71597a5f2263631` added a pre-numerical bootstrap/
live-environment gate, fresh-process complete-JSON replay, reconstructed trial
predicates and formulas, contiguous iteration identities, objective-chain
continuity, and initial-constraint validation.

A second hostile review rejected that repair because an otherwise coherent
record could still claim backtrack index 25. Final commit
`acccf891dbce55bb12486cc4e42a1b8648c79a73` bounds every trial index by 24
and every iteration by 25 trials. The reviewer then returned GO with no
remaining actionable finding. Root reproduced `33` focused tests, Ruff, and
targeted mypy. Two fresh frozen one-thread processes produced the same complete
result JSON SHA-256
`dbf43aaca713ef4a1a1896979717b80e5c3d6863887449ea60ad20f36f9be90b`.
The final module and test SHA-256 values are respectively
`a14ed95a629538a00c63a06235bb079e7f997ac94499faaeee960458dcff4199`
and `20a1473727a4df153be69d84e5625c1622c3dd32bd25aeee6b6c9bb7577aabf1`.

This is not the full Gate 8C nonlinear sentinel. The retained result does not
contain the two manifold finite-difference families, the final arbitrary-
covector transpose test, resolved trajectory diagnostics, a bounded-memory
gradient, durable resume, or a production artifact. Five improving steps are
not convergence, a local maximum, a continuum result, depletion evidence,
blowup evidence, or a result for Clay door D.

```text
Claim: the accepted discrete gradient produces five deterministic, strictly
       increasing fixed-enstrophy steps on the frozen N=24 nonlinear sentinel.
Status: reproduced non-production finite-dimensional numerical observation
Classification: calibration reconnaissance
Optimizer output: in-memory observation only; no authoritative artifact
Clay door: none
Next falsifiable gate: independently reevaluate the initial and fifth accepted
                       fields at higher spatial resolution and half timestep,
                       and compute the frozen trajectory/depletion diagnostics.
Falsifier: the gain changes sign or materially fails refinement, any constraint,
           adjoint, or environment gate fails, or the short ascent is labeled
           convergence, a theorem, blowup, regularity, or Clay progress.
```

## Non-production G2 fixed-field refinement sealed

Commit `10d29226984ac4300a987e853d08773bdf549cc3` added an in-memory-only
fixed-field reevaluation. It refactored the reconnaissance execution just far
enough to retain the transient initial and fifth accepted `N=24` fields without
changing the public reconnaissance result. The old complete result JSON
therefore retained SHA-256
`dbf43aaca713ef4a1a1896979717b80e5c3d6863887449ea60ad20f36f9be90b`.
The reevaluation did not optimize either field again. It transferred each
frozen field exactly once from `N=24` to `N=48`, then evaluated the same
transferred bytes at the spatial and temporal settings.

The three frozen configurations were

```text
coarse:   N=24  nu=0.01  E0=37  T=0.015  dt=0.0005   steps=30
spatial:  N=48  nu=0.01  E0=37  T=0.015  dt=0.0005   steps=30
temporal: N=48  nu=0.01  E0=37  T=0.015  dt=0.00025  steps=60
```

All field hashes below are SHA-256 of canonical C-order little-endian complex
128-bit raw bytes. The frozen identities were

```text
source initial N24:
  4d0e71c193f2df09634e0deb9538aa6908a6ce6b8014407310b681b2e308cf03
source accepted iteration 5 N24:
  83016e8493f32016211e8e1c8a95dfc354faf81f075995fbcfc05c6d350e57fa
transferred initial N48:
  4efdefcc7b5a98c9096b510b33bbefc83252a4488c6a1475d3a1ec76b3ccd83d
transferred accepted iteration 5 N48:
  760af334598b4daa6530ff4fe23ad1375777b7db7556346d5ba056021c34ae99
```

The six terminal-enstrophy objectives were

```text
field                         J_coarse             J_spatial            J_temporal
initial              36.61406810279782    36.61406810279782    36.61406810279841
accepted iteration 5 38.05088888010808    38.05088944807729    38.05088944810164
```

For each field, the result reconstructs
`r_space=abs(J_spatial-J_coarse)/max(J_spatial,J_coarse,1)`,
`r_time=abs(J_temporal-J_spatial)/max(J_temporal,J_spatial,1)`, and
`U=abs(J_spatial-J_coarse)+abs(J_temporal-J_spatial)`. The frozen thresholds
were `r_space<=0.02` and `r_time<=0.01`. The observed values were

```text
field                         r_space                 r_time                      U
initial                   0.0000000000   1.6107209639341018e-14  5.897504706808832e-13
accepted iteration 5  1.492656854228931e-8 6.399403511371393e-13 5.679935597413532e-7
```

The exact-transfer target-relative errors were
`1.9203857723245952e-16` for the initial field and
`9.601928861622976e-16` for the fifth field. Both transfer-enstrophy relative
errors were exactly zero. The coarse, spatial, and temporal separation gains
were respectively `1.4368207773102597`, `1.4368213452794691`, and
`1.4368213453032297`. The combined uncertainty was
`U_initial+U_fifth=5.679941494918239e-7`; the temporal gain was positive and
exceeded that uncertainty by `1.4368207773090802`, a ratio of
`2529641.1003330452`. The complete fixed-field result JSON SHA-256 was
`a39e02a804069bd54cdb73c6d9a0a0b7b1eedd749374c565153cdf2fce06c7db`.

The first implementation reproduced those values in two fresh processes and
passed `72` focused tests in `77.21s`, targeted Ruff check and format check,
and targeted mypy with no issues in two source files. Its module and test-file
SHA-256 values were respectively
`ac53352ef22c0e5e9e7b8a0a3c6d14e8f7c650b9cb74f6f43faf03da25bff680`
and
`818eeb1b021ed3933c198326f50445fbb206e9d2409c29349a03f203635fb2f7`.
It nevertheless received a hostile-review NO-GO. It evaluated all three
initial-field objectives before validating the fifth source field, fifth
transferred field, and all fifth transfer gates. A drift in the fifth identity
could therefore fail only after unrelated PDE integrations had already run.
It also lacked a captured-input proof that each field's spatial and temporal
calls received identical raw `N=48` bytes. The numerical values were not the
failure; the claimed two-phase preregistration boundary was.

Repair commit `b81a4a9a4ce61dc6f9c6bdaa9bb79c259157cdc8` made the boundary
genuinely fail-fast. Before any of the six objective integrations, it now
validates the original reconnaissance-result hash, both `N=24` source hashes,
both frozen `N=48` target hashes, and every transfer predicate for both fields:
exact identity, common-coefficient equality, positive source-Nyquist zero,
positive new-mode zero, target structure, target-relative-error threshold,
and transfer-enstrophy threshold. Only a complete successful preflight permits
the coarse, spatial, and temporal objectives to run.

Repair tests independently injected drift into the source result, each source
field, each target field, and all seven transfer gates for each field. Every
case observed zero objective calls; fifth-field drift was specifically shown
to fail before the initial objective. A six-call input-capture test recorded
the raw field hash entering every objective and proved that each field's
spatial and temporal calls received its identical frozen `N=48` bytes. A
coherent failed numerical result after a valid identity preflight remained a
valid typed result with `passed=false`, so the model does not force success.
The repair preserved both complete JSON hashes and every numerical value above.

The repair-specific suite passed `21` tests in `23.43s`; the complete focused
suite passed `92` tests in `83.26s`. Targeted Ruff check and format check,
targeted mypy over two files, and `git diff --check` all passed. The repaired
module and test-file SHA-256 values were respectively
`926c3708673d7daae38277f9b6e89b866ee4c6b2337fa3c603dc1f1fd3a4ad9c`
and
`b4fa52da30a015ae9595500b3fb1982bce27b386feecdb8e6251413bbe3c2a2a`.

This is E1 deterministic finite-dimensional numerical evidence and calibration
reconnaissance only, with the spatial- and timestep-refinement components
passed. The dependent trajectory and depletion diagnostic has since passed at
the same E1 ceiling; its full record is
[here](g2-trajectory-depletion-diagnostics.md). E2 is still not reached because
the diagnostic terms and spectral tails lack independent spatial and timestep
refinement, and the fifth field is still gaining enstrophy at the terminal
sample. The observation establishes only that these two fixed fields retain a
positive terminal-enstrophy separation under this exact `N=24` to `N=48`
transfer and half-timestep reevaluation. It does not establish refined-grid
optimizer convergence, an interior local maximum, a completed cascade
generation, a causal depletion mechanism, a continuum limit, regularity, or
blowup. The runner remains non-production and in-memory only, imports no
Packet 2C evaluator, writes no scientific artifact, and has no durable resume
or audit authority.

The hashes are drift sentinels, not independent authentication. A coordinated
edit of executable source, frozen literals, expected hashes, and tests could
produce a different internally self-consistent record. This cotampering limit
means the JSON and raw-field hashes detect accidental or isolated drift only
relative to the sealed commits; acceptance still requires the exact Git commit,
source hashes, independent source review, and fresh replay. No hash here turns
Packet 2C persistence into authority.

```text
Claim: the frozen N24 initial and fifth accepted fields retain a positive
       terminal-enstrophy separation under exact N24-to-N48 spatial transfer
       and half-timestep N48 fixed-field reevaluation.
Status: E1 reproduced non-production finite-dimensional numerical observation;
        spatial/timestep refinement components passed after fail-fast repair;
        dependent trajectory diagnostics passed at E1; E2 not reached
Classification: calibration reconnaissance
Optimizer output: source fields in memory only; no authoritative artifact and
                  no refined-grid optimization
Clay door: none
Next falsifiable gate: preregister a longer fixed-field continuation with
                       independent spatial and timestep refinement, locate an
                       interior fifth-field enstrophy peak, and only then
                       define any generation metric.
Falsifier: any identity or transfer preflight changes, either refinement ratio
           exceeds its threshold, the temporal gain is nonpositive or does not
           exceed U_initial+U_fifth, exact N48 input reuse fails, trajectory
           budgets or identities fail, the peak/cancellation interpretation
           drifts beyond frozen refinement uncertainty, or this observation is
           labeled a proof or progress on a Clay case.
```

# B136 signed-Newton certificate implementation design

Date: 2026-08-29
Status: implementation design; no scientific run and no regularity claim

## Objective

Implement the smallest deterministic substrate that converts the frozen B135
version-6 prose into an executable exact-byte preflight. It must establish that
the later bounded interval computation would start from the reviewed sources,
exact algebra, mode partitions, operation choices, typed schema, canonical
fixture, mutation traces, and resource monitor.

It must not evaluate or report `SignedNewtonCorePass`, because the interval
Taylor, nine-block response, directed channel, nonlinear remainder, and affine
Newton gates have not run.

## Owned paths

The implementation is limited to new B136 production, test, manifest, and
research artifacts. Existing B135-locked files remain byte-for-byte unchanged.

Planned owned paths:

```text
src/ns_persistence/certification/signed_newton/__init__.py
src/ns_persistence/certification/signed_newton/types.py
src/ns_persistence/certification/signed_newton/models.py
src/ns_persistence/certification/signed_newton/algebra.py
src/ns_persistence/certification/signed_newton/witnesses.py
src/ns_persistence/certification/signed_newton/watchdog.py
src/ns_persistence/certification/signed_newton/runner.py
tests/test_b136_signed_newton_core.py
research/b136-environment-lock.txt
research/b136-python-findings.md
research/b136-python-design.md
research/b136-signed-newton-core-implementation.md
research/b136-signed-newton-core-implementation-review.md
```

This is a cohesive feature package rather than one monolith: B135 section 12
requires the exact mathematics, schema, operation executor, runner, and
watchdog to be independently hashable. The top-level certification export is
changed only if the public preflight builder has a stable typed contract worth
exposing.

## Architecture

### Exact algebra layer

Use exact `Fraction` arithmetic internally and explicit semantic aliases for:

- physical and Gamma Fourier modes;
- exact Gaussian scalars and three-vectors;
- exact sparse fields;
- launch literal rows;
- SHA-256 digests and nonempty identifiers.

The layer owns checked `physical <-> Gamma` conversion, `kappa`, `Lambda`,
mean-zero Leray projection, independent convective and rotational kernels,
the Laplacian, band restriction, Hermitian/transverse checks, and canonical
field/mode-set digests. All iteration orders are explicit and sorted where
B135 requires them.

### Exact replay and mode partition layer

Reconstruct the 44 launch rows independently, then derive `C1`, `G1`, `B2`,
`C_dir`, `C_near`, `H_sig`, `H_ball`, and `H_near`. Construction succeeds only
when every frozen count, grade, invariant, and digest matches B135.

The tail-to-core column witness executes `P DN(U0) T` on the declared input and
converts the output to the exact transverse frame. A stored `-4394/3` constant
may be an expected oracle but cannot be the implementation result.

### Boundary model layer

All certificate records are strict frozen Pydantic-v2 `BaseModel` subclasses
with:

```text
extra="forbid"
frozen=True
strict=True
validate_default=True
revalidate_instances="always"
```

Exact rationals use a reduced `numerator, denominator` model. Validators are
deterministic and I/O-free. Raw fixture bytes enter through
`model_validate_json()`; output uses a specified canonical serializer and an
explicit digest-domain model.

The preflight terminal class is distinct from every scientific terminal. The
only successful B136 outcome is `ExactBytePreflightPass`.

### Mutation execution layer

Represent the 29 fixed mutation identifiers and the two variants as enums.
Each witness runner constructs its independent frozen input, executes the
selected operation, and emits a typed canonical trace. The parent validates:

1. baseline operation coverage and exact trace;
2. mutant operation coverage and exact trace;
3. the predeclared baseline/mutant distinction; and
4. absence of import, fixture, digest, or unrelated-boundary failures.

No witness function may accept an expected result as an input. Expected bytes
live only in the parent comparison fixture.

### Watchdog layer

The watchdog is Linux process-tree code with no optional dependency. It reads
process children and process-owned resource counters from `/proc`, represents
samples as strict models, applies predeclared limits, and assigns the first
resource event using the B135 total-order key. Its bounded self-test starts a
controlled child, proves it is included in the sampled tree, triggers one low
limit, terminates the child safely, and emits a deterministic structural trace.

The self-test does not claim that the later 8-worker numerical workload fits
the resource envelope.

## Behavior matrix

The test suite is grouped by actual behavior rather than implementation unit:

| Behavior | Evidence |
| --- | --- |
| exact source/environment closure | all permanent hashes and exact runtime versions are checked before replay |
| coordinate and kernel independence | M02--M04 and M14 execute physical/Gamma conversion and both PDE kernels |
| exact replay and partitions | frozen counts, invariants, grades, and digests plus M05--M10 |
| sign and recurrence closure | M11--M13 execute exact coefficients rather than inspect labels |
| interval primitive choices | M15--M17 execute dyadic rounding and retry control flow |
| complete signed block ownership | M18 executes the nonzero tail-to-core column; M19--M20 execute scalar gates |
| nonlinear and affine definitions | M21--M24 execute the declared field, threshold, affine, and radius operations |
| typed/canonical boundary | M25--M29 execute parsing, assignment, coherence, and digest reconstruction |
| watchdog behavior | process-tree sampling and deterministic limit breach self-test |
| schema/fixture stability | normalized schema, canonical fixture, round trip, strictness, and frozen digests |

The complete mutation-to-operation matrix is:

| ID | operation executed | independent oracle |
| --- | --- | --- |
| M01 | hash actual source bytes and compare the supplied lock | match for `21a...943`, mismatch for `31a...943` |
| M02 | reconstruct all 44 rows, digest, test Hermitian and Gamma membership | baseline `090b...f7e4` and both true; mutant `cf7a...e9ae` and both false |
| M03 | run independently ordered rotational and convective kernels | baseline kernels agree at `2197i/2`; Gamma-gradient mutants disagree |
| M04 | execute the mean branch of Leray | zero vector versus unchanged `(1,2,3)` |
| M05 | construct `H_sig`, then delete the seed partner | 90/Hermitian versus 89/non-Hermitian |
| M06 | construct `H_sig`, then delete the checked ancestry mode | 90/Hermitian versus 89/non-Hermitian |
| M07 | construct `H_sig`, then insert `(0,0,1)` | 90/Hermitian versus 91/non-Hermitian |
| M08 | execute the center-support selector | `supp(C1)` count 658 versus `supp(U0)` count 44 |
| M09 | execute center-universe ownership | 3794 owned modes versus 3136 unowned modes |
| M10 | classify `(0,0,1)` before applying a remote gap | finite-near/no gap versus false `1>=49` remote check |
| M11 | reduce the first coefficient of `F(c2)+g2` | zero versus exact `+2A` |
| M12 | execute the correction-jet recurrence | `b2=A/2` versus `b2=-A/2` |
| M13 | execute the ordered terms of `DN(U0)C1` | `A` versus `A/2` |
| M14 | execute Cartesian and frame Leray | `(1,0,0)` versus `(1,0,1/2)` |
| M15 | execute lower dyadic conversion of `1/3` | floor encloses; ceil does not |
| M16 | execute upper dyadic conversion of `1/3` | ceil encloses; floor does not |
| M17 | execute retry control flow with an always-false inclusion callback | terminal after attempt zero versus an executed attempt one |
| M18 | execute the declared `P DN(U0) T` column through frame conversion | `b1.imag=-4394/3` versus zero |
| M19 | execute the principal-minor endpoint comparator on `[0,0]` | strict false versus non-strict true |
| M20 | execute inverse, right multiplication by `D`, and final scalar reduction | all-entry response 3 versus directed response 1 |
| M21 | execute global `Q(h,h)` on the frozen Hermitian field | `2197i` coefficient versus omitted zero |
| M22 | execute the lower-bound residual-squaring comparison | false `1<1/16` versus true `1<32/16` |
| M23 | execute affine composition at `z=0` | launch coefficient `1400/9` versus zero |
| M24 | construct the radius and execute both inequalities | radius 2 closes versus radius 3 failing `6/5<1` |
| M25 | pass each wire representation through the raw JSON boundary | reduced pair validates; binary64 decimal is rejected |
| M26 | execute scheduling and hash actual worker records | baseline congruent; mutant first fails at index 7 with changed worker hashes |
| M27 | invoke `ResourceLedger.model_validate_json()` | explicit zero validates; omission is missing at the exact field path |
| M28 | invoke the outcome-coherence validator | coherent closed preflight versus missing-P8-failure incoherence |
| M29 | run canonicalization and compare the retained digest | 180 matches; 181 with the original digest does not |

Tests must forbid metadata-only mutation checks, generic unrelated
`ValidationError` success, recomputing M29's retained digest after mutation,
sharing one implementation between M03's independent kernels, or treating a
child failure as a successful parent mutation verdict.

## Verification order

1. Add red tests for source/environment checks, exact replay, and every
   baseline/mutant trace.
2. Implement only enough production behavior to make those tests pass.
3. Add boundary tests for extra fields, missing fields, Python/JSON strictness,
   frozen assignment, nested instance revalidation, schema stability, round
   trip, and mathematical-digest reconstruction.
4. Add and run the bounded watchdog self-test.
5. Run focused B136 tests, adjacent B130/B132/B134 tests, Ruff, strict mypy,
   both repository scanners, and the full test suite in the frozen project
   environment.
6. Freeze implementation/test/schema/fixture/operation/mutation/watchdog
   bytes only after all gates pass, then obtain an independent hostile review.
7. Audit the exact-byte packet against every B135 section-12 item before any
   interval array allocation or scientific launch.

## Acceptance boundary

B136 is complete only if the committed packet is independently replayable and
every one of the 29 mutations is detected by an executed operation or actual
typed boundary. Completion authorizes a later bounded B137 scientific run. It
does not imply that run will close, does not prove a common right inverse, and
does not answer the Clay problem.

# B136 Python findings

Date: 2026-08-29
Status: pre-implementation inventory; no scientific run and no regularity claim

## Scope inspected

The implementation inventory covered:

- `research/b135-signed-newton-core-preflight-design.md`, version 6;
- the permanent B135 source-lock paths;
- `tests/test_b134_continuous_newton_recenter.py`;
- `src/ns_persistence/certification/` and the shared type/model modules;
- `pyproject.toml` and the available, untracked `uv.lock`;
- the current focused exact tests, Ruff gate, strict mypy gate, and the two
  repository scanners required by the Python engineering discipline.

## Confirmed reusable evidence

1. B134 already contains an exact rational Fourier implementation, all 44
   literal launch rows, independent source locks, field digests, Hermitian and
   transversality checks, strict Pydantic-v2 certificate models, JSON round
   trips, and fail-closed mutation tests. It is test-local and cannot be
   imported by production code.
2. The existing B134 file is a permanent B135 source lock. Refactoring or
   editing it would invalidate the reviewed B135 packet. B136 therefore has to
   add an independent production implementation and compare its outputs with
   the frozen B134 values.
3. The B135 source lock fixes the exact launch, center, directed residual,
   core, finite-near, and tail partitions. It also fixes 29 mutation witness
   inputs and their distinct baseline/mutant traces. These witnesses are
   executable without allocating the later interval arrays.
4. The high-value exact oracles available before interval integration are:
   launch support/digest, `C1` support/digest, `G1` support/grades/digest,
   strongest `G1` scalar, all five mode-set counts/digests, and the nonzero
   `P DN(U0) T` column with `b1.imag=-4394/3`.
5. The existing certification package uses frozen, strict Pydantic-v2 models
   and exact `Fraction` arithmetic. B136 can match that local architecture,
   while adding `revalidate_instances="always"`, semantic constrained aliases,
   and direct JSON-boundary validation required by B135 section 12.

## Environment and dependency boundary

The tracked `pyproject.toml` declares Python `>=3.12` and pins Pydantic
`2.12.5`. The ambient `python3` is CPython `3.12.3` with Pydantic `2.13.4` and
pydantic-core `2.46.4`. In contrast, `uv run --locked` resolves the available
project environment as:

```text
CPython       3.14.3
Pydantic      2.12.5
pydantic-core 2.41.5
```

The available `uv.lock` records the pinned dependencies but is pre-existing
and untracked. It is not an authorized B136 source artifact. The B136 packet
must therefore:

1. freeze the actual certificate runtime versions in a new tracked manifest;
2. fail closed when the runtime fingerprint differs;
3. describe that manifest as an exact execution fingerprint, not as a complete
   dependency-supply-chain lock; and
4. leave the pre-existing `uv.lock` untouched and unstaged.

No exact schema, fixture, or mathematical digest may be frozen under the
ambient Pydantic 2.13.4 interpreter.

## Baseline verification

The focused B130/B132/B134 exact suite passed 22 tests before B136 changes.
Under the locked project environment, the repository baselines were:

```text
ruff check src tests: all checks passed
mypy src tests: success, no issues in 179 source files
```

The general Python scanner parsed 179 files and reported zero parse errors,
414 pre-existing incomplete-annotation review sites, and one pre-existing
broad-exception review site. The Pydantic scanner parsed the same 179 files and
reported zero parse errors, 155 `model_construct` review sites, and four
required-nullable-field review sites. These are repository baselines, not
B136 defects; B136 must add no new finding in its owned paths.

The Pydantic scanner created an untracked `pydantic_inventory.json`. This is a
generated diagnostic artifact, not proof evidence and not a source candidate.

## Design hazards

### Coordinate separation

The 44 literal rows store physical modes. B135 mode sets use Gamma coordinates
`K=(a,b,m)`, while gradients, Laplacians, curls, and Leray projections use
`kappa(K)`. A single ambiguous `Mode` type would make mutation M03 impossible
to audit. B136 needs separate semantic aliases and explicit checked conversion
between physical and Gamma modes.

### No test-module dependency

Importing `tests/test_b134_continuous_newton_recenter.py` would make the
certificate unavailable from an installed package and would make a locked
test file executable production input. The production code must own its
literal rows and exact kernels, then cross-check the same frozen digests.

### Executed mutations, not configuration comparisons

A test that merely changes `ops.gradient_multiplier` and asserts that the
configuration field changed is tautological. Every B136 mutation test must
execute the relevant hash, reconstruction, kernel, projection, rounding,
retry, block, inequality, serialization, assignment, validator, or digest
operation on the frozen independent input and compare the canonical trace.

### Canonical fractions

Pydantic's generic `Fraction` JSON representation is not the B135 wire format.
Certificate fractions must cross the boundary as strict reduced integer-pair
models. Binary floating-point values must be rejected before any mathematical
comparison.

### Scientific truth boundary

Passing the exact algebra, schema, mutation, and watchdog preflight cannot
establish the seven M-matrix gates, interval Taylor inclusions, directed
response, nonlinear remainder, or affine Newton inequalities. Those remain
outputs of the later bounded scientific computation. A B136 preflight pass is
authorization evidence for that computation, not a Navier--Stokes theorem.

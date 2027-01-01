# B246 Python findings

## Implementation

The certificate uses strict frozen Pydantic v2 models with forbidden extra
fields, validated defaults, and instance revalidation. Embedded Pydantic
documentation was checked before implementation for `ConfigDict`, frozen
models, validated defaults, model validators, and strict JSON parsing. The
implementation follows the repository's established certificate pattern and
does not alter any sealed B233--B245 source.

Direct dependencies include B227, B233, B234, B244, B245, both B244/B245
reports, B245's numerical identity, both payload identities, and the sealed
B245 commit. Strict B246 parsing rechecks all source/report bytes and parses
the complete B245 report through its production model.

## Executable proof evidence

An exact rational two-dimensional sentinel uses

```text
beta=2,
T=[[0,1],[-1,0]],
f=(3,5),
x=y=(3/2,0).
```

It reconstructs primal residual `(0,7/2)`, dual residual `(0,13/2)`, exact
Schur value `103/5`, corrected value `23/2`, and both sides of the exact
remainder identity as `91/10`. This catches the dual sign and the order of the
primal-dual correction without floating arithmetic.

The alias proof derives the ideal 8192-grid perturbation's structural
properties. The schema freezes those formulas, while the validator reconstructs
grid divisibility, selected mode mapping, exact output magnitude `2048`, and
diffusion-weighted squared magnitude `8388608/134217723 > 1/16`.

The B245 diagnostic model reads the sealed final row and reconstructs
`beta*margin`, the balanced target, the horizontal-only product ratio, and
both vertical-to-target ratios. The model fixes
`sampled_values_used_as_analytic_bounds=false`.

## Validation status

- twelve focused tests pass;
- focused Ruff formatting and lint pass;
- strict mypy passes over 355 source and test files;
- the deterministic Python scanner parses 397 files and 9,572 functions with
  844 historical findings, zero B246 findings, and zero parse errors;
- the Pydantic scanner parses 397 files, 2,032 models, 17,275 fields, and 2,735
  boundary calls with 205 review prompts and zero parse errors;
- its sole B246 prompt is the hostile test's deliberate `model_construct`,
  used only to manufacture a coherently cotampered payload that ordinary
  validated construction cannot create;
- strict report parsing reproduces payload SHA-256
  `a52da39c30defb6c8aa0aeb36a5f0a8b479ce10c1520510f7642b4da5908c4c5`;
- source SHA-256 is
  `09a8e0b645429018e74ea6297576eb8b65ee796bb9d6707965e8cf1e20d27131`;
- report SHA-256 is
  `6592e3400138afead5c9f7d0058a3b69722a893b80e3210bfa50880fc8acece4`.

Both first hostile reviews returned `NO-GO`. They caught that the ideal alias
does not preserve B234's binary64 bytes, that `eta_N` needs an explicit
high-to-high domain, that B227 was an omitted direct dependency, and that the
documented cotamper coverage was incomplete. The repaired schema narrows the
alias to ideal exact nodes, freezes binary64 byte identity as false, seals
B227, records every norm domain, and adds coherent frozen-payload,
dependency-drift, theorem-drift, and actual binary64-node tests. Both final
hostile rereviews independently returned `GO` with no actionable finding.

The repaired B233--B246 transitive suite passes 127 tests in 225.54 seconds
(`3:45.86` wall time), with 19,534,572 KiB maximum RSS and zero process swaps.
Repository Ruff, focused Ruff formatting, strict mypy over 355 source and test
files, and `git diff --check` also pass. A fresh report rebuild byte-matches the
persisted report.

## Scope

The executable artifact records an exact abstract theorem and an exact
ideal-sampling-interface no-go. It does not prove byte identity for B234's
binary64 sampler, numerically approximate an infinite operator, or contain a
directed current-profile residual or margin. It proves no current kernel
decision, stationary solution, trajectory control, regularity theorem, or Clay
result.

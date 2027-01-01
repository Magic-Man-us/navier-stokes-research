# B245 hostile review

## Review contract

Two independent reviewers inspected the exact theorem, centered partition,
block implementation, primal/dual signs, exterior residual construction,
schema, persisted report, tests, and documentation. Neither reviewer edited
the production files.

## Schema-v1 NO-GO

Both reviewers approved the mathematical and numerical core but rejected the
first production schema for the same three reasons:

1. four nondirected fixed-`Nz` rows were described as falsifying a horizontal
   kernel route generally;
2. B233, B235, and B241 were direct runtime dependencies but absent from the
   sealed dependency ledger;
3. changing a structurally unconstrained numerical diagnostic and recomputing
   the payload digest passed strict validation.

The numerical reviewer added two low-severity findings: common-support change
was recorded only for the primal response, and near-null overlap lacked an
upper bound of one.

One reviewer demonstrated the integrity defect by replacing the Ny=129 common
response change with another valid finite value, recomputing the report
digest, and obtaining successful strict validation. This was a coherent
cotamper, not the internally inconsistent margin change covered by the first
test.

## Stable-v2 repairs

Stable v2 makes five material repairs:

1. the verdict is `TESTED_HORIZONTAL_LADDER_REMAINS_NONCERTIFYING`;
2. the truth ledger explicitly sets
   `finite_horizontal_near_kernel_route_falsified=false`;
3. B233, B234, B235, B241, and B244 direct sources are all hashed and checked;
4. the complete numerical evidence has a separately frozen SHA-256 checked by
   the payload validator, so coherent numerical, numerical-digest, and
   payload-digest cotampering fails without an expensive replay;
5. primal and dual common-support changes are separate, and overlap is a
   strict unit-interval field.

The hostile test uses `model_construct` only to create an invalid coherent
payload that normal construction is specifically required to reject.

## Exact-byte identities

~~~text
source SHA-256
cf244c85f9b105012c836b3c292aa1f311aa80c67479f75919c4c8e3ab89ea85

numerical SHA-256
5cb464402f0cdaf6b3fa0445a64a42e162e01b46249b0c868eae4785a0eb1126

payload SHA-256
df3e702634313743d4fd7835a7228a35d9cec5286f9cdb856f42fcb4dc5e73af

report SHA-256
4a8c4670dd4dd985b06e244792e176bcfd96ee6d0f494627287b188feb98059a
~~~

Both final reviewers reproduced these identities and returned `GO` with no
actionable finding.

## Final verification

- Stable-v2 report build: 80.86 seconds, 16,852,548 KiB peak RSS, no process
  swap.
- Nine focused tests: 76.51 seconds, 16,884,212 KiB peak RSS, no process swap.
- Full B233--B245 chain: 115 tests in 438.71 seconds, 19,552,384 KiB peak RSS,
  no process swap.
- Repository Ruff passes.
- Focused Ruff formatting passes.
- Strict mypy passes over 353 source files.
- Python scanner: 395 files, 9,540 functions, 844 historical findings, zero
  B245 findings, zero parse errors.
- Pydantic scanner: 395 files, 2,023 models, 17,165 fields, 2,713 boundary
  calls, 204 review prompts, zero parse errors.
- Six Pydantic prompts are intentionally located in B245: five required
  nullable predecessor fields whose omission must fail and one hostile-test
  `model_construct` used only to manufacture coherent cotampering.
- `git diff --check` passes.
- Independent final focused rereview: 9 tests, repository Ruff, formatting,
  strict mypy over 353 files, and diff check all pass.

## Final scope

B245 proves the exact finite centered block-tridiagonal and block-LDU theorem,
including shared-factor primal and genuine adjoint solves. It reproduces B244
and records one four-row fixed-`Nz=224` sampled-model ladder through Ny=129.

The ladder's weighted proxy falls while its corrected finite margin rises and
plateaus, but the final primal and dual common-support response changes remain
near 4.8 percent. These rows remain noncertifying. They do not reject behavior
beyond Ny=129, direct an analytic quantity, prove an infinite-cutoff limit,
decide a kernel, construct a stationary solution, control a trajectory, prove
Navier--Stokes regularity, or solve the Clay problem.

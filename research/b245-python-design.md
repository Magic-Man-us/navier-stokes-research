# B245 Python design

## Contract

B245 must replace B244's globally dense retained solve without changing the
operator, low basis, primal/dual signs, exterior action, or truth boundary.
Its canonical output is a four-row binary64 continuation at fixed `Nz=224`:

~~~text
Ny = 17, 33, 65, 129.
~~~

The implementation owns one source module, one focused test module, and one
persisted JSON report. The exact proof is independent of the numerical report.

## Data boundaries

All persisted structures are frozen strict Pydantic v2 models. Dependency
identities bind B245 directly to the sealed B233, B234, B235, B241, and B244
sources, plus the B244 commit, report, and payload. Reading the B244 dependency
uses a minimal typed identity model; ordinary B245 report validation does not
trigger B244's 19 GB replay.

Explicit reproduction calls `build_b245_block_schur_continuation()`. Tests
compare that fresh build with the persisted report byte identities. Structural
report parsing and expensive numerical replay are intentionally separate.

## Operator construction

The high census is ordered by centered width-three horizontal groups and then
vertical frequency. The origin plus all eight B233 low modes are excluded.
The implementation separately assembles:

1. every diagonal retained block;
2. every first upper and lower retained block;
3. `low_low`;
4. `low_high`;
5. `high_low`.

Neither cross block is manufactured from an assumed exact skew identity. This
preserves B234's measured binary64 skew defect and makes the B244 comparison
meaningful.

The right block multiplier is evaluated as

~~~text
E_j S_(j-1)^-1
= solve(S_(j-1)^*, E_j^*)^*.
~~~

Using `solve(S,E)` here would compute the wrong product. Primal and adjoint
solves share the stored Schur and triangular factors but use opposite
conjugate-transpose order.

## Numerical reliability

Two same-precision refinement steps form residuals with the original
assembled diagonal, upper, and lower blocks. They do not evaluate against a
reconstructed LDU product. Every cutoff persists both retained relative
residuals and the complete corrected `8 by 8` Schur matrix as real and
imaginary rows.

The small `(3,16)` sentinel constructs the original B234 dense matrix and
requires zero observed defects for the retained and three cross blocks. It
also tests primal and adjoint residuals. A separate seeded nonsymmetric
complex block-tridiagonal test prevents an accidentally self-adjoint solve
path from passing.

## Exterior and continuation evidence

After each retained solve, B245 returns the response to the original
rectangular mode order, constructs primal and dual graphs, and calls B235's
FFT-resolved action with horizontal padding three and all 8,192 signed
vertical slots. The report persists:

- sampled unweighted and diffusion-weighted operator norms;
- weighted horizontal and vertical exterior components;
- global and weighted sampled-model product proxies;
- proxy-to-margin ratio;
- separate primal and dual common-support response changes;
- corrected Schur matrix change;
- phase-free near-null low-vector overlap.

These are nondirected sampled-model diagnostics. Validators reconstruct
dimensions, block exhaustion, singular ordering, product formulas, the B244
reference margin, the canonical cutoff order, and the observed finite trend.

## Resource gate

At fixed `Nz`, maximum block dimension is constant and the number of blocks is
linear in `Ny`. B245 deliberately stops at Ny=129. The stable-v2 report build
used 16,852,548 KiB peak RSS, no swap, and 80.86 seconds wall time. Resource
measurements are operational evidence, not mathematical premises.

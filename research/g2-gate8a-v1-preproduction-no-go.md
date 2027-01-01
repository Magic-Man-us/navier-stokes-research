# G2 Gate 8A v1 pre-production NO-GO

## Decision

Gate 8A v1 is **NO-GO for production**. Production was stopped before execution, so no
canonical Gate 8A run, report, or scientific verdict exists for v1. The blocker is a
contradiction in the preregistered numerical protocol, not an observed failure of the
terminal-enstrophy derivative.

The frozen v1 plan is
`private-plans/g2-gradient-oracle-gate.md`, with SHA-256
`4245db8c4ed2a36692bbd9b56ad1316eaee4c95eece10793bd13ac44bb3aa686`.
That file remains unchanged. Its interval rule is at lines 315--323, its exact-target
normalization gate is at line 327, and its two-operand derivative-identity gates are at
lines 355--363.

## Mathematical incompatibility

The frozen replay interval for a recorded scalar `x` is

```text
I_r(x;s) = [x - r max(|x|,s,1e-30), x + r max(|x|,s,1e-30)],
r = 1e-12.
```

Every threshold must hold at every closed-interval corner. Threshold contact fails
closed, and a gate depending on two or more recorded values must use the full Cartesian
product of their corners.

### Exact recorded value against an exact target

Let the positive recorded value and exact target both equal `a`, with scale `s=a`.
Then `I_r(a;a)=[a(1-r),a(1+r)]`. At the lower corner,

```text
rel(a(1-r),a)
  = |a(1-r)-a| / max(a(1-r),a,1e-30)
  = r
  = 1e-12.
```

The unit-shear normalization tolerance is `1e-13`. Therefore even exact
`K=1/4` and `E=pi^2` have a worst admissible error at least ten times the tolerance.
No exact-target center can have a positive v1 gate margin.

### Two independently recorded equal operands

Let two positive recorded operands both equal `a`. Their independent low/high corner
has relative discrepancy

```text
rel(a(1-r),a(1+r)) = 2r/(1+r)
                    = 1.999999999998...e-12.
```

For the ratio gate, the independent numerator-high/denominator-low corner is

```text
rho_max = (1+r)/(1-r),
rho_max - 1 = 2r/(1-r)
            = 2.000000000002...e-12.
```

Both exceed the frozen `1e-12` curl/negative-Laplacian and `rho_minus` tolerances.
The same independent-corner obstruction applies to the exact shear derivative
comparison. Thus exact equality cannot lie strictly inside the v1 passing region.

## Reproduced witnesses

A read-only model witness using exact analytic values produced:

```text
unit-shear fixture passed: false
unit-shear fixture margin: -9.000889005813408e-13

exact unit-shear identity passed: false
exact shear gate margin: -9.999838544250572e-13
curl/negative-Laplacian gate margin: -9.999838544250572e-13
positive-Laplacian gate margin: 0.999999999998
rho_minus: 1.0
rho_plus: -1.0
```

The repaired raw-corner implementation also rejects the original near-threshold signed
finite-difference false-pass witness:

```text
nominal relative error: 6.000151226140799e-07
raw-corner gate margin: -1.000241957112418e-07
passed: false
```

A zero curl denominator is retained as failed scientific evidence rather than raised as
an infrastructure exception:

```text
rho_minus: null
rho_plus: null
gate margin: -1e-12
passed: false
```

These results prove two separate points: the implementation now fails closed against
the hostile false-pass inputs, and the unchanged v1 radius makes its intended analytic
controls unavoidably fail as well.

## Why production did not run

Running production after this proof would only seal a foreordained `FAILED` report.
That report could not distinguish a correct discrete derivative from a solver defect,
because exact normalization and exact vector-calculus identities already have negative
v1 margins. Treating such a report as a scientific result would misclassify a
preregistered-protocol contradiction as evidence about Navier--Stokes dynamics.

The production command was therefore not executed. The correct durable result for v1
is this pre-production NO-GO, preserving the frozen plan and its hash for audit.

## Hostile defects repaired before the stop

All implementation defects found during packet verification and hostile review were
repaired before reaching the protocol-level NO-GO:

1. A ten-key raw test dictionary was replaced by typed
   `FixedStepIntegrationConfig` construction and boundary-only `model_dump()` mutation.
2. Fixed-step validation now rejects overflow of `step_count*time_step` before tolerance
   arithmetic, preserving the finite 32-ULP acceptance and 33-ULP rejection boundary.
3. Spatial JVP tests separately contaminate the base and direction inputs. They now
   reject either input-projection bypass even when the mutant's output remains masked
   and divergence-free.
4. Tangent-stage projection coverage now injects adversarial longitudinal and strict-
   cutoff coefficients at every stage, replacing an algebraically vacuous check.
5. Signed finite-difference and identity gates now evaluate Cartesian corners of the
   raw recorded operands rather than perturbing already-derived errors or ratios.
6. A vacuous identity denominator is representable as failed scientific evidence with
   null ratios instead of becoming an infrastructure exception.
7. Exact shear control is reconstructed from the frozen formula
   `2*pi^2*exp[-2*nu*(2*pi)^2*T]`; it cannot be moved with self-asserted report data.
8. Exact shear, curl/negative-Laplacian, and positive-Laplacian decisions have
   independent margins and verdict labels.
9. The signed derivative verdict requires the primary epsilon and at least one adjacent
   epsilon. Failures at nonrequired far epsilons remain recorded but are not incorrectly
   conjoined into that gate.
10. Archive replay now rejects compression, metadata drift, comments, trailing bytes,
    member-order drift, dtype drift, layout drift, and coefficient corruption by
    reconstructing the canonical bytes.
11. Provenance records and validates the observed interpreter, arguments, working
    directory, `uv` launcher, recursion depth, and environment instead of accepting a
    fabricated command string.
12. Publication uses Linux `renameat2(..., RENAME_NOREPLACE)` and rejects a destination
    created after the initial existence check.
13. Mutation coverage now flips each of the seventeen `G2GateVerdict` fields and the
    report status independently. Every row first validates its unchanged positive
    control, then reconstructs the payload digest where applicable so rejection reaches
    the intended verdict or status validator rather than stopping at a stale hash.
14. Retained-artifact replay now uses the real canonical config, report, fixture archive,
    terminal archive, writers, strict loaders, scientific-evidence builder, and
    `replay_g2_report`. The positive control does not monkeypatch replay or the evidence
    builder, so it exercises the production reconstruction path end to end.
15. Git provenance no longer derives the retained status through lossy line slicing.
    V1 retains the complete command output and obtains dirty paths from NUL-delimited Git
    path commands. V2 must still replace the status representation itself with typed,
    ordered NUL-delimited porcelain-v1 entries and exact payload reconstruction.

## Source-lock preflight and runtime closure

The primary-source locks are now checked immediately after the Git/source snapshot and
before config writing, fixture construction, integration, or publication. A clean but
wrong committed source digest is an infrastructure failure, produces no scientific
verdict, and leaves no staging directory.

`uv.lock` is part of `G2_SOURCE_CLOSURE_PATHS`, because the exact `uv run` launcher can
consume it before the module starts. Its locked SHA-256 in this pre-production checkout
is `0229285d7deb169b11dfc5482121f143ee9f39abc6b7f47c94cf80866b3f5492`.

The two archived primary-source TeX hashes also remain exact:

```text
55794377814c3787771117dae15e07b6b71925b79ee53b97b944267c6c6caec7  sources/arXiv-1605.05742-ayala-protas-2017.tex
d2f28ea33226428a44e526b0766ac151b75d5e3d8d8cb904418084ed79afa384  sources/arXiv-1909.00041-kang-yun-protas-2020.tex
```

## Verification evidence

- Gate 8A runner suite: worker replay `48 passed in 20.71s`; independent root replay
  `48 passed in 20.15s`.
- Adjacent G1 calibration suite: `38 passed in 1.07s`.
- Spatial/JVP/IFRK4 derivative suite: `64 passed in 96.40s` under independent replay.
- Repository-wide strict mypy replay: `No issues found in 389 source files`.
- Focused strict mypy repairs: no issues found.
- Ruff check and format gates: passed.
- `git diff --check -- . ':(exclude)sources/arXiv-1605.05742-ayala-protas-2017.tex'
  ':(exclude)sources/arXiv-1909.00041-kang-yun-protas-2020.tex'`: no whitespace
  diagnostics. The byte-exact primary-source snapshots retain upstream trailing
  whitespace and are excluded so their locked hashes remain unchanged.
- Final read-only corner/identity witness selection: `5 passed, 22 deselected in 19.89s`.
- No production command was executed.

Passing tests establish that the implementation conforms to the frozen v1 arithmetic;
they do not remove the contradiction in that arithmetic.

## Scope

This work is E2 calibration evidence with `Clay door = none`. It concerns only the
terminal-enstrophy tangent of the repository's strict-dealiased, fixed-step IFRK4 map on
two frozen fixtures. It does not certify a continuous adjoint, projected-manifold
gradient, optimizer, asymmetric branch, scaling law, continuum theorem, global
regularity result, or solution of the Clay problem.

## Falsifier

The v1 production protocol is invalidated if its exact analytic controls do not have
strictly positive raw-corner margins before production. The witnesses above satisfy
that falsifier: exact shear normalization and exact curl/negative-Laplacian equality
have negative margins solely because of `r=1e-12`. Any production artifact created
under the unchanged v1 protocol must therefore be rejected as unauthorized evidence.

## Smallest Gate 8A v2 amendment

Gate 8A v2 should be a new frozen source revision rather than an edit to the v1 plan.
The smallest coherent amendment is:

1. Retain closed raw-operand intervals, full Cartesian corners, and fail-closed
   threshold/zero overlap. Exact zero-mean and strict-mask assertions are categorical,
   byte-exact artifact gates rather than positive-radius scalar intervals; they must be
   exempted explicitly and protected by a tiny-nonzero artifact mutation test.
2. Split the two meanings that v1 conflated: keep semantic report replay at relative
   tolerance `1e-12`, but set the raw scientific gate-stability radius to `1e-14`. The
   latter is below the strictest `1e-13` equality tolerance and below half the `1e-12`
   independent-two-operand tolerance. Neither constant may be substituted for the other.
3. Assign new `g2-gradient-oracle-config-v2` and `g2-gradient-oracle-report-v2` schema
   identifiers because the tolerance semantics and provenance representation change;
   strict v2 loaders must reject mislabeled v1 artifacts.
4. Correct the effective affected surface to thirty-one files, enumerate the exact
   ordered source/runtime closure in the amendment, retain `uv.lock` with its exact
   bytes, and resolve every launcher-consumed or scientific-evidence path explicitly
   rather than inheriting an unstated mutable tuple.
5. Re-run every verdict-field positive and negative test, including all seventeen
   verdict fields, report status, primary-plus-one-adjacent logic, independent identity
   labels, nonvacuity, raw-corner threshold contact, and the original nominal false-pass
   witnesses.
6. Retain real report-and-archive replay through the actual writers, loaders, numerical
   builders, and replay path. Add an internally rehashed artifact mutant whose raw value
   changes by less than the `1e-12` semantic tolerance but crosses a `1e-13` scientific
   threshold under the `1e-14` stability radius; replay must reject the changed margin,
   Boolean, verdict, or status even when another failure leaves the aggregate status
   unchanged.
7. Record typed, ordered, NUL-delimited porcelain-v1 Git status and its exact payload.
   Immediately before publication, recapture the status and independently rehash the
   complete closure and revision, rejecting any unexplained drift from the reviewed
   preflight state.
8. Re-run the complete G1, derivative, Gate 8A, strict mypy, Ruff, formatting, and diff
   gates; perform fresh independent source/math and artifact/replay reviews.

Production remains stopped until that v2 amendment is preregistered, implemented,
independently reviewed, and shown to give positive margins for the exact controls.

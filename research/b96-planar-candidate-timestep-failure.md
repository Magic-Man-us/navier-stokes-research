# B96 planar candidate: bounded timestep-failure audit

Date: 2026-08-29

## Verdict

The current binary64 pseudospectral candidate passes its bounded initial nonlinear-kernel check,
but its proposed ETD2 schedule is rejected.

The evidence separates into three distinct stages:

1. The generic nonlinear kernel matched all 462 exact planar `P-P` output modes with relative
   coefficient-`L2` error `3.22549e-16`.
2. Two early integration attempts failed for different reasons: the first step was too large and
   overflowed; the second exposed an `int64` overflow in the `phi2` denominator before the
   Laplacian was cast to floating point.
3. After the cast-before-square repair, the integration was finite and initially decaying, but the
   frozen schedule became unstable after its first step doubling. It was stable through `t=1e-9`
   with `h=1e-11`; after switching to `h=2e-11`, it had reached

   ```text
   t=2.6e-9,
   R=7.33e7,
   H1=3.17e11,
   ```

   and was stopped.

This is a **candidate timestep failure**, not a Navier--Stokes theorem, trajectory enclosure, or
datum conclusion. No terminal value at the script's target `3e-7` was produced. The run supplies no
bound on time discretization, spatial truncation, roundoff, or the infinite Fourier tail, and it
does not bound the B96 full three-dimensional remainder.

The next numerical attempt must begin from a common checkpoint and use an embedded step-doubling
error test plus fixed timestep and spatial refinement comparisons. It may not continue the current
schedule merely because all coefficients are finite.

## Frozen scratch provenance

The inspected candidate is the current scratch file

```text
/tmp/b96_planar_candidate.py
SHA-256 0b8b213c578773e8cd37d72e000c1ce35c93e9418aa056d9f4ddd6c5541e5bda
249 lines
```

It locks the exact B56 reconstruction source to

```text
tests/test_b56_attenuated_two_scale_launch.py
SHA-256 18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d.
```

The source hash was recomputed during this audit and matches the script's declared lock. The
scratch script also passed Python bytecode compilation. No long integration was launched for this
report.

The run chronology and numerical values below are the bounded live-run evidence supplied with this
audit. There is no immutable raw log or terminal JSON artifact to hash. The scratch script itself
is mutable `/tmp` provenance and is not a repository theorem executable.

## Current candidate definition

The current bytes use:

```text
transformed grid             3200 x 3200
strict cutoff                |a|,|b| <1067
FFT workers                  32
target time                  3e-7
time integrator              two-evaluation ETD2
floating type                complex128 / float64
```

The declared schedule is

| endpoint | step |
| ---: | ---: |
| `1e-9` | `1e-11` |
| `3e-9` | `2e-11` |
| `1e-8` | `5e-11` |
| `3e-8` | `2e-10` |
| `1e-7` | `1e-9` |
| `3e-7` | `1e-8` |

Only the first segment and part of the second segment survived the audited run. Nothing in the
evidence tests the four later step sizes.

The strict cutoff is the correct integer form of the componentwise `|a|,|b|<N/3` rule for
`N=3200`: the retained integers are `-1066,...,1066`. This prevents circular aliasing of retained
quadratic output, but it does not enclose the Fourier modes discarded by the Galerkin grid.

## 1. Initial nonlinear-kernel check

### Observed evidence

Before time integration, a generic kernel comparison reconstructed the exact planar launch and
compared the pseudospectral nonlinearity against the exact `P-P` convolution. It reported

```text
exact output modes                         462
matched output modes                       462
relative coefficient-L2 discrepancy        3.22549e-16.
```

### What this checks

At the initial field, this is strong binary64 evidence for:

- the transformed lattice indexing;
- FFT forward/inverse normalization;
- rotational `u cross curl(u)` evaluation;
- physical Leray projection;
- strict-mask placement; and
- signed complex aggregation on the 462 exact outputs.

### What it does not check

It is one nonlinear evaluation at the exact 40-mode planar launch. It does not validate:

- ETD2 time accuracy or stability;
- later wide-support convolutions;
- accumulated floating error;
- a spatial truncation tail;
- an infinite-dimensional planar solution; or
- the three-dimensional B56 solution.

The relative error is a diagnostic comparison, not an outward enclosure.

## 2. First ETD attempt: oversized step

The first time-integration attempt used

```text
h=2.5e-10
```

and overflowed. It produced no finite candidate trajectory or terminal ledger.

This attempt is evidence only that this step was unusable for that implementation and state. It is
not evidence that the planar PDE is unstable, and it does not determine the maximum stable ETD2
step. No embedded or refined comparison accompanied the attempt.

## 3. Second ETD attempt: `phi2` integer overflow

The second attempt reduced the step to

```text
h=1e-11,
```

but still formed the `phi2` denominator by squaring the integer Laplacian before converting it to
floating point. That intermediate can overflow `int64` even on retained modes.

For the retained corner `(a,b)=(1066,1066)`, the exact Laplacian is

```text
mu=2197*2*1066^2=4993148264,
mu^2=24931529586286213696
    >9223372036854775807=2^63-1.                           (1)
```

On the full stored grid corner `(1600,1600)`,

```text
mu=11248640000,
mu^2=126531901849600000000>2^63-1.                        (2)
```

Thus changing the step cannot repair this denominator construction. The failure occurred before
the intended real-valued `phi2` formula had been evaluated and cannot be interpreted as a
stability result.

### Current repair

The current script computes

```python
np.square(LAPLACIAN[nonzero].astype(np.float64)) * step
```

so conversion occurs before the square. This removes the signed-integer overflow path. The repair
is present in the scratch bytes whose hash is frozen above.

This audit did not compare the repaired `phi2` array against a high-precision reference over its
full argument range. The cancellation-safe numerator uses
`expm1(-argument)+argument`, which is appropriate in form, but its binary64 error remains a
numerical, not interval, quantity.

## 4. Repaired short run

After the cast-before-square repair, ten steps were finite. The reported coefficient `L2` and
`H1` seminorm initially decreased.

This bounded observation establishes that the repaired ETD2 update can advance the exact initial
field for ten `1e-11` steps without producing a nonfinite coefficient. It is not an accuracy test:
there was no same-endpoint result at `h/2`, no embedded defect, and no spatial refinement.

The current method labels every finite step as accepted. Its `accepted_steps` field therefore means
"finite updates performed," not "steps satisfying a numerical error tolerance."

## 5. Full-schedule candidate failure

The repaired run followed the first schedule segment with

```text
h=1e-11 through t=1e-9.
```

The observed path remained finite and stable-looking through that checkpoint. The schedule then
doubled the step to

```text
h=2e-11.
```

By the logged checkpoint at `t=2.6e-9`, the metrics were

```text
coefficient R       7.33e7
H1 seminorm          3.17e11.
```

The run was stopped rather than spending more time on a visibly unstable candidate. It did not
reach the second scheduled endpoint `3e-9`, and it did not emit the terminal `CandidateResult` for
`3e-7`.

### Correct interpretation

The evidence rejects the current schedule as a trustworthy candidate generator. The instability
appeared only after the `phi2` integer-overflow repair, so it is distinct from the second attempt's
implementation defect.

It does **not** yet prove that `h=2e-11` alone is the cause. Without a common-start comparison, the
possibilities remain:

- ETD2 timestep instability at `2e-11`;
- accumulated error inherited from the first segment;
- a resolution/truncation effect as support spreads toward the cutoff;
- sensitivity of the large-amplitude planar dynamics; or
- a combination of these effects.

Likewise, the apparently benign path through `1e-9` is not validated. Finiteness and initial norm
decay do not bound its error.

## 6. Static code audit and truth boundary

The current script has useful fail-fast checks:

- exact B56 source digest;
- exact 40-mode planar launch count;
- transformed-lattice membership;
- initial support inside the strict mask;
- Hermitian-reality check before discarding the inverse FFT's imaginary part;
- zero output mode removal;
- finiteness after every ETD2 step; and
- terminal Hermitian and divergence diagnostics if the schedule completes.

It does not implement:

- an embedded local-error estimator;
- rejection and retry of an inaccurate finite step;
- timestep refinement from a common checkpoint;
- spatial-grid refinement;
- a Galerkin truncation-tail estimate;
- directed roundoff or interval arithmetic;
- a residual enclosure between checkpoints;
- a full-tail planar theorem; or
- any enclosure of the three-dimensional remainder around the planar candidate.

The support statistic counts coefficients above `1e-13` times the current maximum. It is a
floating relative-threshold diagnostic, not exact support and not an omitted-tail bound.

The coefficient `R`, `R1`, `R2`, `L2`, and `H1` metrics sum only represented grid modes. They
cannot be inserted into B95 or any B96 residual theorem without a separately proved spatial,
temporal, and roundoff radius.

## 7. Mandatory next embedded-step test

The next candidate run must not resume the long schedule directly. First freeze a bounded local
experiment starting from one serialized field at the exact checkpoint `t=1e-9`.

For every proposed step `h`, compute from the same incoming field:

```text
u_coarse = ETD2_h(u_n),
u_fine   = ETD2_(h/2)(ETD2_(h/2)(u_n)).                   (3)
```

The embedded discrepancy is

```text
epsilon_h=u_fine-u_coarse.                                (4)
```

Acceptance must require predeclared absolute/relative tolerances in at least all of:

```text
coefficient R,
coefficient L2,
coefficient H1.
```

The error test must use the norm of the difference field, not only the difference of scalar norm
values. The accepted state should be the two-half-step result. A failed step is rejected and
retried at `h/2`; it is not counted merely because its coefficients are finite.

Before integration, freeze:

- the norm definitions and scale factors;
- absolute and relative tolerances;
- the safety factor and step-growth/shrink limits;
- the maximum number of retries;
- exact checkpoint times at which all refinements are compared; and
- a bounded stop time no later than `3e-9` for this diagnostic.

The first required comparison is a three-level branch from the same `t=1e-9` field:

```text
h=2e-11,
h=1e-11,
h=5e-12.                                                   (5)
```

At common checkpoint times, record the full-field `R/L2/H1` differences and an observed
refinement ratio. Failure of the discrepancies to decrease under halving rejects ETD2 candidate
convergence on that interval. No step growth beyond `1e-11` is permitted until this test passes.

## 8. Mandatory spatial refinement

Even a successful timestep refinement is only a finite-grid candidate. Repeat the bounded local
experiment on at least one larger predeclared transformed grid with the same strict
componentwise-`N/3` rule.

Compare at common times:

1. all Fourier coefficients in the common retained region;
2. `R`, `L2`, and `H1` on that common region;
3. the mass in the outer retained annulus of each grid; and
4. Hermitian and divergence errors.

The comparison must use a fixed absolute region and cannot call coefficients below a relative
threshold zero. Growth of the outer-annulus mass or failure of common-mode convergence is a
`SpatialRefinementFailure`, not permission to enlarge the grid after inspecting the result.

This refinement remains diagnostic. The theorem-bearing B96 bridge still needs a rigorous
Galerkin/residual/tail enclosure.

## 9. Falsifiable outcomes for the next bounded run

- `KernelMismatch`: the 462-mode initial convolution comparison no longer matches its frozen
  tolerance and digest.
- `CoefficientConstructionFailure`: `phi1/phi2` high-precision spot checks fail or become
  nonfinite.
- `EmbeddedStepFailure`: the coarse/two-half-step error exceeds the frozen tolerance at the
  minimum step or does not decrease under refinement.
- `TimestepInstability`: a step is nonfinite or produces the predeclared blow-up guard before the
  embedded estimator can accept it.
- `SpatialRefinementFailure`: common modes, norms, or outer-annulus mass do not converge under the
  frozen grid refinement.
- `BoundedCandidatePass`: embedded timestep and spatial refinement gates pass through the bounded
  diagnostic endpoint.

`BoundedCandidatePass` would license only a longer candidate calculation. It would not validate a
PDE slab, a B96 remainder, or B95 entry.

## Final truth boundary

The initial pseudospectral kernel is numerically consistent with the exact planar convolution at
near-machine precision. The cast-before-square change repairs a real `int64` defect. After that
repair, however, the first scheduled step doubling produced a rapidly growing candidate and the
run was correctly stopped.

The current evidence therefore supports one conclusion only:

> Reject the fixed B96 planar schedule and require embedded timestep plus spatial refinement from
> a common checkpoint before spending resources on another long candidate trajectory.

There is no theorem promotion. This audit proves no planar trajectory, no full B56 bridge, no B95
basin entry, no arbitrary-data continuation, no singularity or blowup statement, no global
three-dimensional Navier--Stokes regularity, and no Clay Millennium problem result.

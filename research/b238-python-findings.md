# B238 Python findings

## Inherited evidence

B237 shows that doubling the vertical FFT census changes B236's finite totals
by at most `3.67e-13` relatively and that the newly resolved band carries less
than `7.60e-25` of residual energy. The approximately `4.73e-5` vertical collar
at `(Ny,Nz)=(13,64)` is therefore not explained by 4096-grid aliasing.

## Pre-run findings

1. Sampling-grid refinement and Galerkin-cutoff refinement are different.
   B237 addressed only the first; B238 changes the finite response space.
2. Candidates at different `Nz` require mode-keyed embeddings. Array-prefix
   comparisons would silently pair different Fourier modes.
3. Low-vector coherence alone is insufficient. The high graph response can
   change direction or place material energy in the newly admitted shells.
4. Residual sequences are not known to be monotone. The predeclared gate uses
   the final collar and total ratios rather than requiring every local step to
   decrease.
5. A decreasing 8192-grid collar still is not an infinite-tail theorem. The
   analytic profile coefficients must be bounded outside the sampled census
   with outward arithmetic. Only `Q2` has a direct Gaussian specialization;
   nonlinear `Q1` and `Q3` require strip or convolution majorants.

## Evidence boundary

All B238 values remain finite binary64 reconnaissance. A pass identifies the
next proof-engineering target; it does not establish an infinite approximate
kernel sequence or any Navier--Stokes regularity conclusion.

## Canonical run

B238 passes every frozen coherence and final-ratio criterion. The residual
components are:

| `Nz` | horizontal | vertical | total |
|---:|---:|---:|---:|
| 64 | `1.485660e-4` | `4.729441e-5` | `1.559122e-4` |
| 80 | `1.501051e-4` | `3.744388e-5` | `1.547048e-4` |
| 96 | `1.512731e-4` | `3.189207e-5` | `1.545984e-4` |
| 112 | `1.524063e-4` | `2.219281e-5` | `1.540136e-4` |
| 128 | `1.551791e-4` | `1.363738e-5` | `1.557772e-4` |

The vertical collar decreases monotonically to `0.288351` of baseline, well
inside the frozen `0.75` gate. The total reaches its minimum at `Nz=112`, then
rises at `Nz=128`; its final ratio is `0.999134`. Thus the overall gate passes
only narrowly in the total direction. The vertical improvement is offset by a
growing horizontal exterior.

All rows remain odd. Consecutive diagnostics satisfy:

```text
low overlap                 >=0.999574
common-high overlap         >=0.994964
nested full overlap         >=0.999222
phase-aligned defect        <=0.039678
new-shell energy fraction   <=1.0961e-5
candidate-norm change       <=0.003587.
```

Solve residuals remain below `2.86e-13`, finite-to-FFT action defects below
`1.60e-10`, and Nyquist-edge fractions below `2.19e-26`. The finite Feshbach
singular values stay around `1e-8`; every full residual remains exterior
dominated. B233's direct invertibility proxy stays between `2.08e3` and
`4.45e3`, so the direct margin route remains numerically implausible.

The persisted payload digest is
`d7ed40ffa514764be0bd0a43dfd39066d1a8483336ccc0fd0364239f832e39f8`.

## Decision

B238 shows numerically, on this finite binary64 ladder, that the fixed-`Ny=13`
vertical collar can be pushed down without losing candidate coherence. It also
shows that vertical refinement alone does not generate a decreasing total
sequence: horizontal leakage becomes the dominant bottleneck and the total
rebounds at the last row.

The next finite falsification must therefore alternate directions by extending
`Ny` at fixed `Nz=128`. In parallel, the explicit B234 strip estimate can be
turned into an outward certificate for the beyond-8192 tail. Neither step may
be promoted to an infinite-sequence theorem without a proved joint limit.

## Post-change scan

The final Python scan parsed 381 files and 9,293 functions. It reports the
unchanged 844 pre-existing findings: 843 incomplete-annotation review sites
and one broad exception, with zero B238 findings.

The final Pydantic scan parsed 381 files, 1,960 models, 16,568 fields, and
2,583 boundary calls with zero parse errors. Its 198 findings remain the same
pre-existing categories: 176 `model_construct` calls, 21 required nullable
fields, and one in-function `TypeAdapter`. None is in B238.

# B237 research record: the B236 residuals are stable under grid doubling

## Question

Did the 4096-point vertical FFT omit enough action to explain B236's coherent
decreasing residuals or its persistent vertical collar?

## Result

No, at the tested binary64 scale. Replaying exactly `Ny=9,11,13`, `Nz=64` on
8192 points gives:

| `Ny` | 4096 total | 8192 total | relative change |
|---:|---:|---:|---:|
| 9 | `2.129113388781343e-4` | `2.129113388782123e-4` | `3.6613e-13` |
| 11 | `1.796248669328382e-4` | `1.796248669328160e-4` | `1.2389e-13` |
| 13 | `1.559121877336289e-4` | `1.559121877336207e-4` | `5.2502e-14` |

Every block remains odd. All low-vector overlaps are one after roundoff
clamping; high-vector overlaps differ from one by at most `1.1e-15`.
Vertical-residual relative changes are below `4.2e-12`.

## Newly resolved band

The signed 8192 census contains 4,096 frequencies absent from the 4096 census:

```text
-4096,...,-2049 and 2048,...,4095.
```

Directly summing the full candidate action on that exact asymmetric set gives
only about `7e-25` of total residual energy. Profile coefficients on the shared
band `|j|<=128` agree within `6.3e-16` relatively. The 4096 result is therefore
not hiding a numerically significant high-frequency collar that appears upon
one grid doubling.

## Architecture and verification

B235 remains strictly canonical at grid 4096. A read-only five-property
protocol exposes its residual kernel to B237 without changing B235's schema,
validators, numerical path, or sealed report. A raw B235 configuration changed
to 8192 is still rejected.

B237 assembles `(13,64)` once, principal-slices all three rows, embeds the
validated B236 baseline and complete 8192 replay rows, records every comparison,
and derives its pass from thresholds frozen before execution.

Six independent tests verify the strict configuration split, asymmetric
frequency census, 8192 FFT action against a fresh dense assembly, report
replay, phase-invariant comparisons, direct absent-band reconstruction, truth
flags, and digest rejection.

## Next gate

Sampling stability passes; infinite-tail certification does not. The next
scout holds `Ny=13` and grid 8192 while increasing `Nz` beyond 64. If the
vertical collar decreases without destroying low-vector coherence, construct
an outward Gaussian-tail enclosure. If it plateaus or coherence fails, park
this Galerkin kernel route.

B237 proves no adjoint kernel, source incompatibility, stationary root,
trajectory control, Navier--Stokes regularity, or Clay solution.

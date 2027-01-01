# B238 research record: the vertical collar falls but total residual rebounds

## Question

At fixed `Ny=13` and grid 8192, does increasing `Nz` reduce B236's vertical
collar without changing the candidate direction?

## Result

Yes. The vertical residual falls monotonically from `4.7294e-5` at `Nz=64` to
`1.3637e-5` at `Nz=128`, a final ratio of `0.28835`. All selected blocks remain
odd; low overlaps exceed `0.99957`, nested full overlaps exceed `0.99922`, and
newly admitted shell energy stays below `1.10e-5`.

The predeclared B238 gate therefore passes. Its exact `(13,64)` row reproduces
sealed B237, all solve/action diagnostics remain far inside their thresholds,
and the maximum `(13,128)` matrix is used directly without a second 734 MiB
copy.

## The limiting direction moves

Horizontal exterior residual grows as the vertical response space changes.
The total residual decreases through `Nz=112` but rebounds at `Nz=128`:

```text
Nz=64   1.5591218773e-4
Nz=80   1.5470481075e-4
Nz=96   1.5459836861e-4
Nz=112  1.5401362516e-4
Nz=128  1.5577719246e-4.
```

The final total is only `0.999134` of baseline. B238 therefore supports a
coherent vertical response but not a one-direction approximate-kernel limit.

## Verification and next gate

Six tests reconstruct the strict contract, maximum-matrix identity, phase
invariance, sealed baseline, complete report replay, mode-keyed comparisons,
gate, truth boundary, and digest rejection.

The next numerical falsification holds `Nz=128` and extends `Ny`. Separately,
B234's analytic strip majorant can be developed into a beyond-8192 vertical
tail enclosure. A proof still needs outward rounding, a precise
96-term-versus-infinite profile decision, and a joint normalized sequence with
full residual tending to zero.

B238 proves no adjoint kernel, source incompatibility, stationary root,
trajectory control, Navier--Stokes regularity, or Clay solution.

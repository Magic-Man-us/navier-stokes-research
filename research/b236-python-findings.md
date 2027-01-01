# B236 Python findings

## Inherited evidence

B235 proves the exact finite residual identity and shows that the tested
finite Feshbach singular vectors are dominated by their omitted exterior
equations. At fixed `Nz=64`, the odd subsequence nevertheless decreased from
`3.272e-4` through `2.601e-4` to `2.129e-4` for `Ny=5,7,9`. B236 tests only
whether that finite pattern survives two more odd cutoffs.

## Pre-run findings

1. Increasing only `Ny` isolates the direction that remained unresolved after
   B235's vertical plateau.
2. The profile has horizontal bandwidth three, so B235's three-shell exterior
   calculation remains complete in the horizontal direction at every B236
   row.
3. Reusing B235's 4096-point vertical action leaves exactly the same unresolved
   analytic vertical-tail boundary.
4. Low-vector overlap is necessary context for a residual trend. Singular
   values or residual norms alone cannot show that successive rectangles
   approximate one fixed infinite-dimensional vector.
5. Agreement of the new `(9,64)` row with the sealed B235 artifact tests the
   larger-assembly principal-slice path at the actual production cutoff.

## Evidence boundary

All outputs are binary64. The 4096-point FFT is a resolved finite diagnostic,
not an outward infinite Fourier enclosure. Even exact reproduction and a
continued trend would decide neither an adjoint kernel nor source
incompatibility, and would imply nothing yet about a stationary solution,
trajectory control, global regularity, or the Clay problem.

## Canonical run

The odd horizontal trend survives both extensions:

```text
Ny=9   total=2.1291133888e-4
Ny=11  total=1.7962486693e-4   ratio to prior=0.8436604
Ny=13  total=1.5591218773e-4   ratio to prior=0.8679878
```

The phase-invariant low-vector overlaps are

```text
overlap(9,11)   =0.9999195860
overlap(11,13)  =0.9999973532
overlap(9,13)   =0.9999080089.
```

Thus the decreasing scalar residual is attached to one highly coherent
eight-dimensional low direction at these cutoffs. The full candidate norm
changes only from `1.05552` to `1.06167`.

The improvement is entirely horizontal. Horizontal exterior residuals fall

```text
2.084707e-4, 1.741873e-4, 1.485660e-4,
```

while the vertical collars are

```text
4.325732e-5, 4.386195e-5, 4.729441e-5.
```

The first and third outgoing horizontal shells still dominate and decrease.
The vertical component is now the emerging bottleneck, so extending `Ny`
again at fixed `Nz=64` would confound the next decision.

The finite Feshbach singular value itself worsens from `1.2262e-9` through
`4.9514e-9` to `8.5339e-9`, while the full residual improves. This reinforces
B235's conclusion that the finite singular value and full-operator residual
are different diagnostics. Every candidate remains exterior dominated by at
least four decimal orders.

The eight-column graph exterior norm decreases from `1.8984e-2` to
`1.4861e-2`, but B233's binary64 defect proxy remains between `3.16e3` and
`4.03e3`. Its ratio to the finite singular margin is at least `3.70e11` on the
B236 rows. The direct invertibility gate remains numerically implausible.

Solve defects stay below `1.3e-13`, finite-to-FFT action defects below
`1.1e-9`, residual Pythagorean defects below `3.0e-16`, and Nyquist-edge
fractions below `1.2e-26`. The persisted digest is
`4b97225e91c05b11dd4988ddba4a429e192531b5ea4da03e8b47c33c5d6d1c3e`.

## Decision

B236 passes the predeclared numerical go gate for one grid-8192 replay at the
same `(Ny,Nz)` values. That replay must distinguish resolved vertical-collar
stability from 4096-grid aliasing before any analytic-tail work. No further
fixed-`Nz=64` horizontal extension is justified first.

## Post-change scan

The final Python scan parsed 377 files and 9,228 functions. It returned to the
same 844 pre-existing findings: 843 incomplete-annotation review sites and one
broad exception. Its first pass identified three untyped B236 Pydantic
validator receivers; all now use `self: Self`, leaving zero B236 findings.

The final Pydantic scan parsed 377 files, 1,945 models, 16,403 fields, and
2,554 boundary calls with zero parse errors. Its 198 review findings are the
same pre-existing categories: 176 `model_construct` calls, 21 required
nullable fields, and one in-function `TypeAdapter`. None is in B236.

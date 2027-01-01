# B238 Python design: separated vertical-cutoff replay

## Objective

B238 tests the vertical collar that survived B236 and was shown by B237 not to
be a sampling-grid artifact. It holds

```text
Ny=13,
vertical_grid=8192,
Nz=64,80,96,112,128.
```

The question is whether increasing the actual Galerkin vertical cutoff reduces
the vertical exterior residual while preserving one nested candidate direction.

## Canonical computation

The runner accepts a validated sealed B237 report explicitly. The CLI alone
reads its file. It samples the same B234 heat profile, assembles `(13,128)`
once, and principal-slices the four smaller rectangles. The largest row wraps
the maximum matrix directly rather than copying it.

Every row reuses B235's exact reflection, Feshbach graph-vector, and 8192-grid
FFT-residual pipeline. The recomputed `(13,64)` row must equal B237's replay
row exactly.

The largest complex matrix is about 734 MiB. Sequential cutoff processing
keeps expected peak memory in the low single-digit GiB range; dense solves,
not memory, are the main runtime cost. Cutoffs are not run concurrently.

## Dimension-aware coherence

The mode census is `y`-major, so a smaller coefficient array is not a prefix
of a larger one. All comparisons are keyed by `(y,z)`.

For consecutive cutoffs `N<M`, B238 records:

- phase-invariant low-vector overlap;
- high-vector overlap after restricting the larger vector to common modes;
- full-candidate overlap on the smaller mode space;
- optimal-phase retained relative defect;
- energy fraction in the newly admitted vertical shells;
- changes in candidate norm, finite singular value, total/horizontal/vertical
  residuals, graph norm, cross norm, and B233 defect proxy.

The full retained comparison includes both low and high coefficients. The
new-shell fraction uses the complete larger candidate norm.

## Frozen pass rule

Before observing B238 output, every consecutive pair must satisfy:

```text
same selected parity,
1-low overlap < 1e-2,
1-common-high overlap < 5e-2,
1-nested-full overlap < 1e-2,
phase-aligned retained defect < 0.15,
newly admitted candidate energy fraction < 1e-3,
candidate-norm relative change < 1e-2,
high-block solve defect < 1e-10,
finite-to-FFT action defect < 1e-8.
```

The complete ladder must also satisfy:

```text
vertical_residual(Nz=128)/vertical_residual(Nz=64) < 0.75,
total_residual(Nz=128)/total_residual(Nz=64) < 1.
```

Consecutive total and vertical relative changes are recorded but are not pass
criteria: a large favorable decrease must not fail a stability test.

## Stop/go boundary

Failure parks this Galerkin kernel route before analytic-tail work. Passing
only justifies constructing an outward analytic profile-tail enclosure for
finite candidates and then testing a larger joint `(Ny,Nz)` sequence. Only
the `Q2` component has a direct Gaussian coefficient specialization; `Q1` and
`Q3` require strip or convolution majorants.

B238 uses binary64 and does not prove monotonicity, an infinite residual limit,
an adjoint kernel, source compatibility, a stationary root, trajectory
control, Navier--Stokes regularity, a Clay solution, or literature novelty.

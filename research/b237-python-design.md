# B237 Python design: vertical-grid doubling replay

## Objective

B237 tests whether B236's coherent residual sequence changes when the vertical
FFT grid doubles from 4096 to 8192. It repeats exactly

```text
(Ny,Nz)=(9,64),(11,64),(13,64)
```

and compares every row with the sealed B236 report. This is a sampling-stability
test, not an infinite Fourier-tail enclosure.

## Architectural boundary

`B235Configuration` remains frozen to its canonical 4096 grid. B237 must not
weaken that validator, bypass validation with `model_copy`, or duplicate the
residual mathematics.

B235 exposes a read-only structural protocol containing only the fields its
FFT residual kernel actually needs:

```text
beta,
spectral_value,
vertical_grid,
horizontal_padding,
nyquist_edge_width.
```

The existing B235 configuration and the new strict B237 configuration both
satisfy that interface. Only annotations on the three shared residual-kernel
functions change; B235's report schema and bytes remain untouched.

## Canonical computation

B237 samples the exact B234 heat profile on 8192 points, assembles `(13,64)`
once, obtains the three matrices by principal compression, and reuses B235's
reflection, graph-vector, Feshbach, and FFT-residual pipeline.

The validated B236 report is an explicit runner input. Validators perform no
file I/O. The CLI alone reads the canonical baseline artifact.

## Independent diagnostics

For each cutoff, B237 records:

- selected-parity agreement;
- phase-invariant low- and high-vector overlaps;
- relative changes in the finite singular value, candidate norm, total,
  horizontal, and vertical residuals, graph exterior norm, cross norm, and
  B233 defect proxy;
- the normalized residual on the exact signed 8192-grid frequencies absent
  from the 4096 signed-frequency census;
- that newly resolved band's fraction of total residual energy.

It also compares the two sampled profile coefficient arrays for horizontal
shifts one through three and vertical frequencies `|j|<=128`, normalized by
the corresponding profile scale.

The exact newly resolved set is used instead of the symmetric shorthand
`2048<=|j|<4096`, because an even FFT census contains `-2048` but not `+2048`.

## Frozen pass thresholds

Before running B237, grid stability is defined by all of:

```text
selected parity agrees at every row,
relative total-residual change < 1e-8,
relative vertical-residual change < 1e-8,
1-low-vector overlap < 1e-8,
1-high-vector overlap < 1e-8,
newly-resolved energy fraction < 1e-8.
```

These deliberately loose thresholds sit far above the B234 grid-doubling
roundoff scale and far below a scientifically meaningful change in the B236
trend. They are frozen before observing B237 output.

## Behavior matrix

| Case | Expected result |
|---|---|
| B235 payload changed to grid 8192 | rejected by sealed B235 validator |
| strict B237 canonical configuration | accepted |
| same baseline and replay candidate | overlap one independent of phase |
| output band uses a symmetric absolute-value shortcut | frequency-census test fails |
| baseline digest changed | report comparison or replay test fails |
| payload digest altered | report validation fails |
| every grid threshold passes | only `grid_stability_passed=true` |
| any grid threshold fails | route is parked before analytic-tail work |

## Truth boundary

Grid stability means only that the finite binary64 diagnostic is insensitive
to this one sampling refinement. B237 performs no outward interval arithmetic,
does not sum the infinite Gaussian tail, constructs no normalized infinite
sequence, and decides no adjoint kernel, source compatibility, stationary
root, trajectory, Navier--Stokes regularity, Clay solution, or literature
novelty.

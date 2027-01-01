# B234 Python design: periodic heat-layer Feshbach scout

## Configuration

The canonical scout uses:

```text
heat_time=1/100,
delta=1/100,
beta=delta^4,
lambda=5/2,
theta0=+pi/4,
vertical grids=(2048,4096),
cutoffs=(3,16),(4,24),(5,32).
```

Two continuation ladders reuse the finest vertical grid:

```text
extended cutoffs=(5,32),(6,40),(7,48),
deep cutoffs=(7,48),(8,56),(9,64).
```

Here a cutoff is `(maximum y frequency, maximum z frequency)`. Every matrix
uses the full complex mean-zero rectangle. Reality and reflection are checked
as identities; they are not used to discard half the modes.

## Boundary models

- `HeatLayerConfiguration` validates the positive heat time, canonical
  positive scaling, even vertical grid, ordered cutoffs, spectral value, and
  phase.
- `PhaseDiagnostics` records the mean, winding error, two phase roots, their
  `r4` values, and the finite sine-series truncation.
- `MatrixChangeDiagnostics` makes availability explicit and records a
  nonnullable relative change. It prevents a missing comparison from being
  confused with a numerical zero.
- `CutoffDiagnostics` records matrix dimension, smallest full and Feshbach
  singular values, high-block condition number, transport skew defect, solve
  residual, two distinct boundary diagnostics, and change from the previous
  cutoff. The aggregate diagnostic uses the Frobenius energy of all eight
  response columns. The near-null diagnostic uses only the response to the
  smallest right singular vector of the Feshbach matrix.
- `GridDiagnostics` groups the profile symmetry and cutoff rows for one
  vertical grid.
- `TruthBoundary` fixes binary64 use and every proof/current-kernel/source/root/
  trajectory/regularity/Clay flag.
- `B234HeatLayerAdjointScoutReport` is strict, frozen, digest-bearing, and has
  verdict `RECONNAISSANCE_ONLY`.

All float fields use semantic finite or nonnegative aliases. Counts and
frequencies use semantic integer aliases. Raw configuration enters through
`model_validate_json`; output uses `model_dump_json`.

## Computation

For each grid:

1. evaluate

   ```text
   q_t(x)=sum_(n>=1) a_n exp(-t n^2) sin(nx)
   ```

   through a deterministic truncation whose last retained heat factor is below
   a fixed binary64 reconnaissance threshold;
2. evaluate the phase primitive directly from the integrated product
   `fprime*q_t`, fixing `phi(0)=0` and checking mean winding `-1`;
3. construct

   ```text
   Q1=delta^2 sin(pi/4+phi),
   Q2=delta^3 q_t,
   Q3=-delta^2 sin(pi/4+phi)(1-2 delta^2 q_t^2);
   ```

4. obtain vertical Fourier coefficients with the normalized FFT convention;
5. assemble B233's complex adjoint matrix in lexicographic mode order;
6. check the transport compression is skew-adjoint before adding diffusion;
7. split out the exact eight low modes and compute the finite Schur complement;
8. record singular values, solve residual, condition number, the aggregate
   response-operator boundary fraction, and the boundary fraction of the
   actual near-null response;
9. compare the same eight-by-eight Schur matrix to the previous cutoff.

The phase roots are found by deterministic bracket scan and bisection. Their
`r4` values use B227's displayed jet formula evaluated in binary64.

## Behavior matrix

| Case | Expected result |
|---|---|
| canonical configuration | deterministic reconnaissance report |
| nonpositive heat time or beta | validation failure |
| odd vertical grid | validation failure |
| cutoff omits a low mode | validation failure |
| zero/positive winding mean at chosen time | fail fast; no Feshbach rows |
| matrix sign mutation | skew-adjoint defect test fails |
| mean-zero mode included | mode census test fails |
| low-mode order changes across cutoffs | test fails |
| persisted digest altered | validation failure |
| repeated run | byte-identical JSON |
| any numerical margin | verdict remains `RECONNAISSANCE_ONLY` |

## Verification

Focused tests reconstruct the heat mean, winding sign, phase parity, exact mode
census and low-mode order, hand-derived positive/negative-shift matrix entries,
an independently assembled negative-sign Schur complement, transport skew
defect, complete deterministic replays of all three persisted ladders, digest
tamper rejection, and false truth flags. Ruff, format, strict mypy, and the
Python/Pydantic post-scan delta remain mandatory.

## Stop/go rule

Proceed to directed interval work only if:

- both phase `r4` signs remain nonzero and resolution stable;
- the transport skew defect is near binary64 roundoff;
- the Feshbach singular value stays separated from zero under both grid and
  cutoff refinement;
- the boundary response fraction decreases materially;
- the high-block solve residual is small relative to the Feshbach margin.

The observed cutoff ladder fails the separated-margin condition: its co-varied
rectangles alternate strongly and do not isolate either cutoff direction.
Therefore B234 stops the direct invertibility-certificate route. The late
near-null subsequence instead motivates fixed-direction sweeps and a separate
approximate-kernel residual experiment, but it is not itself theorem evidence.

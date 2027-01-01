# G2 post-horizon implementation findings

Status: implementation reconnaissance complete; no post-horizon trajectory has
been run.

## Existing boundary

The sealed trajectory diagnostic is intentionally specific to the earlier
`N=48`, `T=0.015`, `dt=0.00025` checkpoint. Its schema reconstructs fixed
source and state hashes, the `(3,48,48,48)` shape, 61 samples, the old temporal
configuration, and the exact terminal gain. Parameterizing that module would
weaken an already sealed certificate and change its canonical JSON identity.

The post-horizon checkpoint will therefore be additive. The existing module,
tests, and result SHA-256
`2146dcf288e0d5a8e2e1becac8c88adf72414e7a821cfec64cbc78a321916f69`
remain unchanged.

## Reusable implementation

The current code already provides the required numerical primitives:

- strict componentwise `abs(k_i)<N/3` dealiasing and Leray projection in
  `SpectralOperators`;
- fixed-step integrating-factor RK4 with all stage states exposed for CFL
  checks;
- deterministic N-to-2N signed-mode transfer;
- direct and Fourier kinetic/enstrophy derivative diagnostics;
- composite-Simpson prefix integration;
- immutable Fourier-field wrappers with exact byte serialization.

The N-to-2N transfer must start from the once-projected `N=48` states, not the
raw transferred fields. In particular, the accepted fifth state has raw hash
`760af334598b4daa6530ff4fe23ad1375777b7db7556346d5ba056021c34ae99`
but integration-state hash
`f7433b1283fd7c3ca9e4f1070d74a5e23faaf9631bbd2d51b11f2c1ea62156fa`.
Direct `N=24` to `N=96` transfer is outside the existing contract.

## Hazards found before implementation

1. A grid-relative `0.8 M_N` tail is a different physical band at each grid.
   Cross-resolution comparisons need a fixed common band based on the
   `N=48` complete ball, in addition to each grid's native buffer.
2. Enstrophy tails alone cannot resolve the viscous term. Palinstrophy tails
   must be gated because the dissipation weights each mode by two additional
   powers of wave number.
3. Selecting a peak by extending the horizon after observing an endpoint
   maximum would be post-selection. The horizon and event rule must be frozen
   before the first long step.
4. A sampled maximum alone is not an event. The derivative must cross from
   positive to nonpositive with frozen sign-persistence and post-peak guards.
5. Storing all Fourier states in memory scales as `O(N^3 n_steps)`. The runner
   must stream scalar diagnostics and persist only preregistered analysis
   states.
6. The selected field was optimized and inspected on `[0,0.015]`.
   Cancellation observations on that interval are discovery data; confirmation
   must use the unseen post-horizon interval and remain associative, not causal.

## Repository baseline

The required frozen-process baseline passed:

```text
tests/test_g2_trajectory_depletion_diagnostics.py   30 passed in 86.67 s
```

The repository-wide Python scanner parsed 445 files and reported 1,348 review
hints, almost entirely pre-existing incomplete annotations in historical
research snapshots and tests. The Pydantic scanner parsed the same 445 files
and reported 318 review hints, dominated by historical `model_construct` and
required-nullable patterns. These counts are a baseline, not automatic
violations. The new module will be checked separately so new findings cannot be
hidden inside the repository totals.

## Minimal change surface

Implementation is limited to:

- `src/ns_persistence/experiments/g2_post_horizon_peak_refinement.py`;
- `tests/test_g2_post_horizon_peak_refinement.py`;
- the frozen plan, audit, charter, and journal entries for this checkpoint.

No dependency, lockfile, public-package API, or sealed diagnostic change is
needed.


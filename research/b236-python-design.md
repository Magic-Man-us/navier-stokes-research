# B236 Python design: odd horizontal extension

## Objective

B236 tests the only numerical pattern left live by B235: the decrease of the
full FFT-resolved residual along the odd horizontal cutoffs. It holds
`Nz=64`, extends `Ny=9` to `Ny=11,13`, and records the complete finite
candidate at every row. It remains binary64 reconnaissance.

The scout has two independent questions:

1. Does the normalized full-grid residual continue to decrease?
2. Do the phase-invariant low singular vectors remain coherent as the cutoff
   grows?

A residual trend without vector coherence is not evidence for one approximate
kernel direction. Three finite rows, only two of them new, cannot establish an
infinite sequence, even if both diagnostics look favorable.

## Canonical configuration

```text
heat_time=1/100,
delta=1/100,
beta=delta^4,
lambda=5/2,
vertical_grid=4096,
fixed_Nz=64,
Ny=9,11,13.
```

The implementation assembles the largest `(13,64)` rectangle once and obtains
the smaller two matrices by exact principal slicing. It reuses B235's
reflection decomposition, eight-column high solve, Feshbach calculation,
phase canonicalization, and full 4096-point FFT residual action.

## Independent checks

The test layer does not merely replay the new driver:

- the `(9,64)` row produced from the larger assembly must equal the sealed
  B235 row produced from the `(9,64)` maximum assembly;
- every selected block must remain the odd reflection block;
- the phase-invariant overlap

  ```text
  |<x_N,x_M>|/(||x_N|| ||x_M||)
  ```

  is reconstructed directly from the eight persisted low coefficients;
- the reported total residual is checked against its orthogonal interior and
  exterior pieces;
- all proof-promotion flags remain false;
- report digest tampering must fail validation.

The overlap uses an absolute inner product, so it is independent of any
remaining common complex phase and does not rely on singular-vector signs.

## Decision rule

B236 retires the current Galerkin kernel route if either new residual ceases to
decrease materially or the low-vector overlap loses coherence. If the trend
and direction both survive, the next numerical falsification is a grid-8192
replay at the same cutoffs. Only after that replay may an analytic vertical
tail estimate be worth constructing.

Neither branch proves a kernel or its absence. A positive result still lacks
an infinite normalized sequence with an outward bound on the full residual.
A negative result only rejects this chosen Galerkin sequence.

## Truth boundary

The strict report records all three complete candidates and carries verdict
`RECONNAISSANCE_ONLY`. It certifies no outward interval arithmetic, infinite
Fourier tail, full infinite residual, adjoint kernel, source compatibility,
stationary root, trajectory, Navier--Stokes regularity, Clay solution, or
literature novelty.

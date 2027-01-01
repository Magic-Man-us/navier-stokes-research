# B196 numerical evidence

`b196-pilot.json` is a deterministic bounded ETDRK2 trajectory report. It
contains coarse/fine N=48 runs from the B192 periodized ray-optimal state,
strict-dealiasing audits, CFL caps, sampled centered diagnostics, and a
trapezoidal excess integral. Each run reconstructs every accumulated
trapezoidal value and records the exact continuous identity
`log(x_final/x_initial) - integral(C-2nuV) = 0`. Its reported residual uses
the stored trapezoidal approximation and must strictly decrease under the
checked-in timestep halving.

The report explicitly records that N=64 refinement is absent and that neither
a trajectory limit nor any periodic, regularity, or Clay result is proved.

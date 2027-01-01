# B200 numerical evidence

`b200-pilot.json` is a deterministic finite-time N64/N80 ETDRK2 report. It
pins B197 commit `511c54102d5d69afc9faae60013a3186c7644af4` and its N64-fine
pilot SHA-256
`bca83543777215e7bd183bf6c310dc7f39cc5e37e0fb02e981840558749b5ecf` before
using that ledger as the reference. It reconstructs every stored
trapezoidal-excess value, exact log-`x` change, residual, CFL record, temporal
comparison, spatial comparison, outer-shell edge-tail gate, and overall flag.

N80's explicit edge band is `max_i |k_i| in {25,26}`. Its coarse/fine
timestep gate, both five-percent N64/N80 comparisons, and one-percent edge
gate pass. These are finite-resolution numerical observations only, not a
continuum, trajectory, flux-inequality, regularity, or Clay result.

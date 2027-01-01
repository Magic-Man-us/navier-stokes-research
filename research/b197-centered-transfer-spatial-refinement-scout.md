# B197 centered-transfer spatial-refinement scout

## Scope

B197 is a bounded numerical comparison of the B192 periodized B182 packet at
`lambda=1.5`, `nu=1`, and horizon `5e-4`. It uses strict dealiasing
`abs(k_i)<N/3`, B185's cached-current-nonlinearity ETDRK2 update, and the
B196 validated sample ledger. The three runs are `N=48, dt=2.5e-6`,
`N=64, dt=2.5e-6`, and `N=64, dt=1.25e-6`.

The N=64 launch CFL cap is checked before integration and the run records its
minimum CFL caps, Fourier reality/transversality/strict-mask audits, centered
diagnostics, every trapezoidal excess value, and every endpoint identity
residual. The exact semidiscrete identity is

\[
\log\frac{x(t)}{x(0)}=\int_0^t(C-2\nu V)\,ds,
\]

and the stored residual convention is `exact_log_x_change -
trapezoidal_excess_integral`.

The default N48-fine reference is not regenerated opportunistically: it is
the validated B196 fine ledger from
`research/runs/b196-centered-transfer-trajectory-scout/b196-pilot.json`,
pinned by SHA-256
`20ef47f26d1774cdd692646f5216418739abfd859f43e378b564cfd7187c63b8`.
The B197 validator requires equality to that ledger, and the focused test
rejects a byte-mutated copied B196 baseline.

## Resolution and edge gates

The `matched_dt` comparison is N48-fine versus N64-coarse, both at `2.5e-6`.
The `n64_temporally_refined` comparison is N48-fine versus N64-fine. Each
compares final `R_flux`, excess, excess integral, enstrophy, and `x`; every
relative difference must be at most `5e-2` to pass its declared numerical
spatial-difference gate.

For N=64, strict dealiasing retains integer axial modes through `|k_i|=21`.
Its recorded edge band is explicitly `max_i |k_i| >= 20`, the final two axial
shells. The N64-fine maximum edge-enstrophy fraction must be at most `1e-2`.
The overall scout gate also requires the N64 timestep gate, strict identity
residual reduction, and CFL safety. A failed gate is an observed refinement
warning, not a mathematical disproof.

## Observed bounded result

The N64 timestep refinement passes: its final relative differences are
`6.754149389314587e-5` for `R_flux`, `1.4927278601763147e-7` for excess,
`1.0884996777996956e-5` for the integral, `3.3821285590646673e-6` for
enstrophy, and `1.8045014459355453e-5` for `x`. The identity-residual
magnitude drops from `1.7152028402078745e-5` to `4.274577174057104e-6`.
Both requested N64 steps remain below their minimum CFL caps of approximately
`3.70045e-6`; the N64-fine edge-tail fraction is
`0.001678621736371545`, so its `1e-2` edge gate passes.

The spatial gate fails. At matched timestep, N48-fine to N64-coarse final
relative differences are `0.1173428754208822` (`R_flux`),
`0.14878781554260392` (excess), `0.07104945750793445` (integral),
`0.0022807881024194624` (enstrophy), and `0.033170387685114294` (`x`).
The N64-fine comparison is materially the same. Thus the N48 packet is
underresolved for these derivative-weighted centered diagnostics; N80 is the
next numerical refinement gate, not a theorem consequence.

## Truth boundary

This packet is finite-resolution numerical reconnaissance only. It does not
prove spatial convergence, a trajectory or periodic limit, a flux inequality,
regularity, or any Clay-problem result.

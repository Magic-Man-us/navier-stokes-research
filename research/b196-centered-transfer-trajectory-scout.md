# B196 centered-transfer trajectory scout

## Scope

B196 is a bounded numerical trajectory reconnaissance from the B192
periodized B182 state at `lambda=1.5`, `N=48`, and `nu=1`. It reuses the
Cox--Matthews ETDRK2 step used by B185 and keeps the strict Fourier rule
`abs(k_i)<N/3` at every nonlinear evaluation and stage projection.

The run records `R_flux`, `C-2nuV`, its trapezoidal time integral, `H`, `E`,
`D`, `x`, edge enstrophy, Fourier audits, and the instantaneous advective CFL
cap. A cached current nonlinear evaluation is reused by the ETDRK2 update, so
the diagnostics do not add a redundant first nonlinear transform at each step.

For the centered diagnostics, the exact semidiscrete identity is

\[
  \log\frac{x(t)}{x(0)}=\int_0^t(C-2\nu V)\,ds.
\]

Each stored run reconstructs every cumulative trapezoidal value from adjacent
sample times and excesses. It stores the exact endpoint log change and the
explicit residual convention
`exact_log_x_change - trapezoidal_excess_integral`. At the checked-in endpoint
the residual is `5.474138495070724e-5` for the coarse run and
`1.3604145438661508e-5` for the fine run. Its absolute fine/coarse ratio is
`0.24851664697397735`; the report requires strict reduction when the timestep
halves.

## Bounded ladder

The checked-in pilot uses horizon `5e-4` with both

```text
coarse: dt=5e-6, 100 steps,
fine:   dt=2.5e-6, 200 steps.
```

The comparison records relative final differences for `R_flux`, excess,
integrated excess, `E`, and `x`, as well as the identity-residual reduction.
The N=64 spatial gate is explicitly absent: this packet first establishes only
the completed N=48 time-step replay.

The one-parabolic-time horizon `lambda^-2=4/9` is not attempted. The initial
ray-optimal amplitude is large, making the conservative `0.2` CFL cap roughly
`5.33e-6`; a direct N=48 one-parabolic-time run would require about 83,000
sequential steps before any temporal refinement.

## Truth boundary

This is numerical evidence about a finite, dealiased periodic discretization.
It does not establish a trajectory limit, periodic limit, flux inequality,
continuation result, regularity result, or Clay conclusion.

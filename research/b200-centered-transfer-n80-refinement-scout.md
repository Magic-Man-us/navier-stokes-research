# B200 centered-transfer N80 refinement scout

## Scope

B200 is a finite-resolution numerical continuation of B197's failed N48/N64
spatial gate. It fixes the B192 periodized B182 packet at `lambda=1.5`,
`nu=1`, side length `2*pi`, image radius one, and horizon `5e-4`. It uses
strict dealiasing `abs(k_i)<N/3`, the cached-current-nonlinearity ETDRK2
update from B185/B196, and direct centered diagnostics.

The N64 reference is not recomputed. It is B197's validated N64-fine ledger,
from commit `511c54102d5d69afc9faae60013a3186c7644af4` and the pinned pilot
SHA-256
`bca83543777215e7bd183bf6c310dc7f39cc5e37e0fb02e981840558749b5ecf`.
B200 runs N80 at the matched `dt=1.25e-6` and refined `dt=6.25e-7`.

Every run stores Fourier reality, divergence, zero-mode, and strict-mask
audits; the complete trapezoidal ledger; CFL caps; and the endpoint residual
for the semidiscrete identity

\[
\log\frac{x(t)}{x(0)}=\int_0^t(C-2\nu V)\,ds.
\]

The recorded residual convention is `exact_log_x_change -
trapezoidal_excess_integral`. N80's edge band is explicitly
`max_i |k_i| in {25,26}`, the final two strictly retained axial shells.

## Declared gates and observed result

The N80 launch CFL cap is `2.9810087594720125e-6`; both requested steps are
safe. The minimum caps over the runs are `2.974983108731642e-6` (coarse) and
`2.9749808034047435e-6` (fine). The N80 temporal differences are
`2.222556624005554e-5` for `R_flux`, `1.2970489396461777e-6` for excess,
`3.591732094824759e-6` for the excess integral,
`8.633430405999047e-7` for enstrophy, and `5.175055216295708e-6` for `x`.
Its identity-residual magnitude drops from `4.59081549719631e-6` to
`1.1458493164862027e-6` under timestep halving.

For the matched N64-fine/N80-coarse comparison, the final relative
differences are `0.047101945861699926` (`R_flux`),
`0.04626524768129349` (excess), `0.014444480178032796` (integral),
`0.0002209058184308847` (enstrophy), and `0.006933848347815835` (`x`).
The N80-fine comparison differs only at the temporal level and also passes.
Thus both declared five-percent spatial comparisons pass, although `R_flux`
and excess are close to the threshold. The N80-fine maximum outer-band
enstrophy fraction is `0.0004113576199574986`, passing the one-percent edge
gate.

This repairs neither the observed N48 underresolution nor establishes a
spatial limit: it is one successful N64/N80 finite-resolution gate. The next
meaningful check would be an independently bounded higher-resolution ladder,
not a theorem inference from these values.

## Truth boundary

This packet is numerical reconnaissance only. It proves no trajectory limit,
periodic or continuum limit, flux inequality, regularity result, or
Clay-problem claim.

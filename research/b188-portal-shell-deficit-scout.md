# B188 portal shell-deficit scout

B188 is a finite-resolution falsification scout for a proposed portal-restricted Fourier deficit.
It samples deterministic Hermitian divergence-free fields with shell-energy ratio
`x=D/(2E)` in `[1, 2.0703]`.

The stages use representative modes from shells `{1,2,4}`, all shells through `6`, and all shells
through `12`. Each candidate is a two-shell mixture whose enstrophy weights realize its assigned
`x` exactly. Both ray orientations are covered by `abs(S)`.

For each field the scout records

```text
Lambda = abs(S) / [(2^(5/4)/pi) E^(3/4) D^(3/4)]
```

and the B186 fixed-ray launch supremum over `0<rho<(67/48)U`, together with a direct diagnostic at a
binary64 point strictly below that exact endpoint. This uses `rho/rho_0=exp(sigma)`: the B187
bound `sigma<1/3` and certified `exp(1/3)<=67/48` do not permit the earlier, invalid `4U/3` cap.
Strict `abs(k_i)<N/3` dealiasing, Hermitian symmetry,
transversality, and zero mean are checked for every field.

Each N26 refinement and any N32 near-hit recheck embeds its full deterministic
candidate record. The report reconstructs those fields and binds their grids,
diagnostics, baseline row, and all-measurement extrema; a scalar difference
alone is not accepted as evidence.

`theta_supremum_estimate` is the normalized B186 saturation factor, not a launch-gap value; it is
therefore allowed to be negative.

This checked-in run is exactly a 12-candidate two-shell smoke: three stages times four assigned
ratios, with one deterministic phase/helicity draw per point. It does not meaningfully sample the
high-dimensional shell space. A stable repeated value
`Lambda>(19/20)^(1/4)+1e-4`, or a launch supremum above `0.9505`, would falsify the proposed
uniform-deficit route. Its negative result has no broad-search meaning. It supplies neither a finite-shell
optimization certificate nor a tail bound, and makes no dynamical, regularity, or Clay claim.

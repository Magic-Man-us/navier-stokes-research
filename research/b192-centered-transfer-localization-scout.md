# B192 centered-transfer localization scout

## Question

This numerical reconnaissance asks whether the explicitly periodized B182
one-peak Gaussian field can have a converged ray-optimal centered-flux ratio

```text
R_flux=C/V >= 2,
V=Q3/D-D/(2E), C=2T/D-S/E,
Q3=<Lu,L^2u>, S=<Lu,N>, T=<L^2u,N>.
```

It is not a theorem search by itself. The reported gate is only an empirical
resolution/localization screen for the discretized field.

## Construction

The pilot samples B182's periodized potential centered at `(pi,pi,pi)` with
the `[-1,1]^3` image block, applies Fourier curl and Leray projection, and
enforces the repository's strict `abs(k_i)<N/3` mask. For each localization,
the code flips orientation if necessary and uses the positive ray-optimal
amplitude `4D/(3S)`.

It independently recomputes `N=P(u cross curl u)` from physical products,
then recomputes all diagnostic scalars. The centered action is

```text
<N-(S/(2E))u, L[N-(S/(2E))u]>/(D E).
```

The default ladder is deliberately bounded: `N=24,32,48` at localizations
`1.5,2.0`. It advances from the smaller retained grid to a moderate final
grid; no unrestricted high-resolution campaign is implied. The representative
final row is also recomputed with image radii one and two and is retained only
when both `R_flux` and centered action agree within `1e-12`.

## Current pilot interpretation

The checked-in report records a gate pass only when its final two rungs meet a
5 percent relative repeat criterion and the fine-grid ratio is at least two.
That is a converged numerical ladder, not a proved continuum limit. This does
not prove a continuum limit, a flux inequality, an improvement of a
B182 theorem, a dynamical trajectory, global regularity, or a Clay result.

# B161 Python findings: threshold-surface shooting

Status: proven

Scope: exact threshold geometry plus bounded sampled observations; no PDE
reachability or regularity conclusion.

## Exact result

The division-free computation is closed:

`M=(1+sigma)Q-R^2`,

`b_dot=nu^3 M/[gamma E0 E^3(1+sigma)^2]`.

It is valid for `E,E0>0` and `1+sigma!=0`, including `R=0`. At the initial
threshold, positive `E''` gives outward full-PDE dynamical transversality. The
exact normalized identity is
`E''(c*)/(nu^2*c*^2)=q4(d/s)^2+q3(d/s)+q2`; the base and mixture values are
respectively `576416` and
`10279747048864/1035125`. Thus each seed lies on a local regular threshold
hypersurface in finite Fourier space and `H^m`, `m>=4`.

These are two separate facts. The nonzero amplitude derivative
`dR/dc|c*=nu*d*c*>0` supplies the radial regular-value derivative and hence the
local hypersurface. The positive curvature supplies transversality of the
actual full-PDE vector field through `dR(u(t))/dt|t=0=E''(c*)>0`.

This does not establish support-restricted invariance. A zero of `M` is a
stationary point, not automatically an extremum. Viscosity scaling preserves
`sigma` and `b`, while `Q` and `M` scale as `nu^6`. Same-torus spatial dilation,
for `n` a positive integer, gives the non-invariant law
`b_n(t)=n^-6*b(n^2*t)`.

## Sampled observations

All eight deterministic rows remained finite at the sampled times. The base
rows had maximum sampled `b` between `2.4109e-11` and `2.4355e-11`, with one
sampled `M=0` bracket between approximately `t=.0082` and `.0087`. The mixture
rows had maximum sampled `b` between `3.7940e-13` and `4.2200e-13`, with one
sampled `M=0` bracket between approximately `t=.0016` and `.0019`.

Every row records the exact initial `R=0` point and no sampled `b=1` bracket.
These are discrete observations only: they do not prove continuous signs,
extrema, or absence of events between samples. The grid and timestep changes
are visible and were not promoted into an error theorem.

All stored observational floats and bracket endpoints are canonical at five
significant digits. Model validation rejects hidden within-bucket raw changes,
and the public builder rechecks every source lock before each construction.

## Nonclaims

The sampled scout has no theorem effect. B161 proves no threshold-surface exit,
reachable logarithmic contact, action bound, trajectory tube, endpoint bound,
lifespan, uniqueness, continuation, global regularity, arbitrary-data result,
or Clay solution.

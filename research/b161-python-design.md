# B161 Python design: threshold-surface shooting

Status: proven

Scope: exact threshold-surface algebra and two exact finite-Fourier seeds, followed
by a bounded floating shooting scout with no theorem effect.

## Exact boundary

Let `sigma=log(E/E0)`, `R=E'`,

`b=nu^3 R/[gamma E0 E^2(1+sigma)]`,

`Q=E E''-2R^2`, and `M=(1+sigma)Q-R^2`. Direct differentiation,
using only `sigma_dot=R/E`, gives

`b_dot=nu^3 M/[gamma E0 E^3(1+sigma)^2]`.

This identity does not divide by `R`. It therefore extends smoothly wherever
`E>0`, `E0>0`, and `1+sigma!=0`. At `R=0,E=E0`, it becomes

`b=0`, `b_dot=nu^3 E''/(gamma E0^3)`.

A zero of `M` is a stationary point of `b`, not automatically an extremum.
The executable owns this distinction.

## Exact seeds

The builder strictly revalidates the sealed B159 certificate and independently
reconstructs its Hermitian Fourier representatives. On a ray, the production is
`R(c)=rho*s*c^3-nu*d*c^2`; hence

`c*=nu*d/(rho*s)` and `dR/dc|c*=nu*d*c*>0`.

The nonzero radial derivative is a regular-value statement: the threshold
functional has nonzero derivative in the amplitude direction, so its zero set
is a local regular hypersurface. Separately, positive `E''(c*)` is a dynamical
statement about the full PDE vector field: along the Navier--Stokes solution,
`dR(u(t))/dt|t=0=E''(c*)>0`. Thus the PDE trajectory crosses the threshold
transversely at the seed. Neither statement requires the finite support to be
invariant under the PDE.

The two threshold rows are:

| profile | support | `rho*c*/nu` | `E''(c*)/(nu^2*c*^2)` |
| --- | ---: | ---: | ---: |
| base | 8 | `19` | `576416` |
| translated/dilated mixture | 16 | `6935/91` | `10279747048864/1035125` |

The regular-value conclusion holds near each seed in the finite Fourier space
or in `H^m` for `m>=4`. The distinct full-PDE dynamical transversality conclusion
comes from positive curvature. Neither proves support-restricted invariance.

Under `u_nu(t)=nu*u_1(nu*t)`, `sigma` and `b` are invariant while `Q` and `M`
scale as `nu^6`. For same-torus spatial dilation with `n` a positive integer,
`b_n(t)=n^-6*b(n^2*t)`; `b` is not dilation invariant.

## Observational scout

The scout maps the exact seeds to floating Fourier arrays using the solver
normalization `rho*c*=nu*d/s`. It uses Cox-Matthews ETDRK2, the mandatory
25-term small-argument recurrence, and the strict mask
`3*abs(k_i)<N` in every coordinate. The fixed matrix is:

- grids `N=14,26`;
- steps `dt=1e-4,5e-5`;
- final sampled time `T=0.01`;
- both exact threshold profiles.

The exact initial production is set to zero in the first diagnostic sample.
The independently recomputed floating residual is required to fall in explicit
absolute and relative tolerance buckets. Each row stores sampled `M=0`, `R=0`,
and `b=1` brackets, maximum sampled `b`, and endpoint metrics. Brackets describe
only discrete samples. They establish no continuous sign between samples.

Every stored observational float, including every event-bracket endpoint, is
canonicalized to five significant digits before model construction. Validation
rejects noncanonical raw values even when they fall in the same digest bucket.
The only backend-sensitive cancellation is the floating `R(0)` residual, which
is bound by named tolerance buckets rather than serialized as a false exact
number. A fresh-process test compares default and one-thread BLAS environments.

The public builder revalidates source locks on every invocation before it
constructs the predecessor or any B161 evidence. It has no public cache bypass.

## Evidence boundary

The exact theorem, profiles, source locks, and local import closure are
mathematical evidence. The ETDRK2 matrix is numerical evidence with no theorem
effect. It proves no threshold exit, reachable contact, action bound, tube,
endpoint, lifespan, uniqueness, continuation, global or arbitrary-data
regularity, or Clay claim.

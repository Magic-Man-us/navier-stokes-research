# Pressure--Riccati localized dangerous-storage no-go research record

## Result under audit

The global-cover dangerous-region theorem left the scale-critical endpoint
class `M_Z(R)=O(R^2)` open because both the adverse integral and storage grew
like `n^2`. A localized packet changes that comparison without changing the
true Navier--Stokes equation.

For every `theta<201` and `eta>3/(201-theta)`, a large-cube Følner cutoff of a
periodic vector potential produces one smooth compactly supported Euclidean
field `W` with positive stretching ratio and positive normalized
pressure--Riccati margin. That localization scale is selected once and frozen.
The nonlocal step is explicit: the pressure-Poisson source has zero mean, so
the Euclidean pressure-Hessian multiplier localizes at every nonzero periodic
Fourier mode, while boundary-shell errors are lower order in volume.

The fixed `W` is then periodized once on each expanding torus of side
`2*pi*n`. The expanding-torus solution is pulled back by a diffeomorphism to
the fixed torus:

    b_n=nu eta n,
    u_n(t,x)=b_n V_n(nu n^2 t,n(x-x_0)).

Because source and target tori have different volumes, the pullback carries a
Jacobian `n^-3`. The exact competing scales are

    K(u_n)=O(n^-1),
    integral dangerous pressure--Riccati margin = Omega(n^2).

Uniform large-torus local theory preserves `r>0` and the positive margin over
one common interval in rescaled time. Energy confines both physical endpoints
to an `L2` ball shrinking to zero. Every single endpoint functional uniformly
bounded on one whole `L2` neighborhood of zero therefore contributes only a
fixed constant, and both endpoint orientations fail for large `n`.

Status: analytic E3 route-elimination theorem on genuine 3D periodic
trajectories, with a machine-replayed source and covariance. The compact
witness `W` and constants `c,rho,delta` are existential rather than
numerically enclosed. This is not a global regularity theorem, not a blowup
theorem, and not a Clay solution.

## Why this is stronger than the quadratic coefficient threshold

For the preceding global cover, a specific storage `Z_alpha=alpha K` has a
finite coefficient threshold because its endpoint change is also order
`n^2`. The localized family makes kinetic energy tend to zero. It therefore
defeats every fixed `alpha`, every arbitrary quadratic coefficient, and in
fact every storage uniformly bounded near zero in `L2`.

This does not defeat derivative-sensitive storage. The fields converge to
zero only in `L2`; their derivatives grow. A functional that is unbounded on
every `L2` ball may still contribute at order `n^2` or faster.

## Load-bearing analytic gates

1. Periodic-to-compact localization. With
   `W_L=curl(chi_L A_per)`, the boundary layer must have volume `o(L^3)` and
   the localization scale must be frozen before `n`.
2. Pressure localization. The normalized Euclidean pressure-Hessian pairing
   must converge to the periodic one. The proof uses zero mean of
   `partial_i v_j partial_j v_i`, Fourier concentration of the Følner cubes,
   and the bounded degree-zero Hessian-pressure multiplier.
3. Expanding-torus pressure convergence. For fixed compact `W`, the periodic
   multiplier Riemann sums must converge on the fixed support to the
   Euclidean pressure Hessian. The zero Fourier mode again vanishes.
4. Uniform local time. Raw inhomogeneous `H5` estimates, Sobolev algebra and
   embedding, and multiplier constants must be independent of torus side
   length. They must yield uniform `H3` continuity of `r,H,G,F`.

Each gate is stated and proved in the proof draft rather than hidden behind a
numerical observation. The certificate can bind their exact hypotheses and
conclusions but cannot turn the existential localization scale or local time
into a finite numerical enclosure.

## Exact covariance

For `U` on the expanding torus and `w(x)=b U(n(x-x_0))`, raw integrals obey

    K       -> b^2 n^-3 K,
    E       -> b^2 n^-1 E,
    P       -> b^2 n^1  P,
    R       -> b^3 n^0  R,
    r       -> b^1 n^1  r,
    Q_p     -> b^4 n^1  Q_p,
    Q_nu    -> b^3 n^2  Q_nu.

With `b=nu eta n`, the candidate margin is

    Qcal_nu(w)-theta r_+(w)^2
      =nu^2 eta^2 n^4 F_(theta,eta)(U).

The time change contributes `(nu n^2)^-1`, yielding the `n^2` adverse
integral. The fixed physical constant integrates to order `n^-2`.

## Boundary and falsifier

The theorem is falsified by any failure of the zero-mean pressure source,
normalized Følner multiplier limit, boundary `o(L^3)` estimate,
expanding-torus pressure Riemann sum, uniform local constants, or the `n^-3`
Jacobian. It is also falsified if `W` is allowed to grow with `n`; that would
erase the energy advantage.

The result has shrinking physical horizons and unbounded high Sobolev norms.
It does not control a continuation norm and says nothing about whether a
single smooth datum can repeat this mechanism. The next surviving candidates
are derivative/frequency-unbounded endpoint storage and genuine history
functionals. Any positive proposal must identify a true pressure-Poisson
structure absent from Tao's averaged equation.

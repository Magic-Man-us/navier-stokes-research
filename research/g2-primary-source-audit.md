# G2 Gate 8A primary-source audit

This audit locks the two TeX snapshots used to define the source boundary for Gate 8A. It
separates statements present in the papers from formulas and experiment choices derived in this
repository. The source files are evidence inputs; they are not executable specifications of the
repository's discrete solver.

## Source locks

| Source | Repository snapshot | SHA-256 |
|---|---|---|
| Ayala--Protas, JFM 818 (2017), arXiv:1605.05742 | `sources/arXiv-1605.05742-ayala-protas-2017.tex` | `55794377814c3787771117dae15e07b6b71925b79ee53b97b944267c6c6caec7` |
| Kang--Yun--Protas, JFM 893 (2020), arXiv:1909.00041 | `sources/arXiv-1909.00041-kang-yun-protas-2020.tex` | `d2f28ea33226428a44e526b0766ac151b75d5e3d8d8cb904418084ed79afa384` |

## Facts stated by the sources

Kang--Yun--Protas lines 571--604 define the unforced incompressible Navier--Stokes equation on the
periodic unit cube, set kinematic viscosity to `0.01` and density to one, and define kinetic energy
and enstrophy with a factor of one half. Kang--Yun--Protas lines 805--814 state the fixed-`E0`,
fixed-`T` terminal-enstrophy maximization over divergence-free `H1` initial data satisfying
`E(u0)=E0`.

Kang--Yun--Protas lines 891--936 define the directional differential and the linearized forward
equation. Kang--Yun--Protas lines 911--920 and 960--970 print the terminal pairing and terminal
adjoint state with `+Delta u(T)`. Lines 1171--1195 describe pseudo-spectral spatial derivatives, fourth-order
semi-implicit Runge--Kutta time stepping, Gaussian filtering of the nonlinear term, and resolutions
from `128^3` through `512^3`. Lines 1207--1225 describe a one-sided finite-difference ratio used to
validate the source gradient.

Kang--Yun--Protas lines 1479--1524 identify the asymmetric branch and give the least-squares fit

```text
max_T E(u(T)) ~ (0.224 +/- 0.006) E0^(1.490 +/- 0.004)
```

on `100 <= E0 <= 1000`. The paper does not provide a raw regression table or the repository's six
nodes `100*10^(j/5)`, `j=0,...,5`.

Ayala--Protas lines 592--609 define the instantaneous fixed-enstrophy predecessor. Lines 625--638
give its zero-mean, divergence-free `H2` constraint. Lines 1055--1069 state that the displayed seed
has unit enstrophy and then print equal coefficients `1/(48 pi^2)`. Lines 2420--2437 propose the
finite-time terminal-enstrophy problem as future work.

## Repository derivations and defect boundaries

The following items are repository derivations. Each is not an author statement, and none is a
claim about the authors' unpublished implementation.

1. **Terminal sign.** On the periodic cube, for divergence-free `u` and `h`,

   ```text
   D E(u)[h]
     = integral curl(u) dot curl(h)
     = integral h dot curl(curl(u))
     = -integral h dot Delta(u).
   ```

   The last equality uses `curl(curl(u))=grad(div(u))-Delta(u)` and `div(u)=0`. Therefore the
   `+Delta u(T)` printed at Kang--Yun--Protas lines 911--920 and 960--970 has the opposite sign
   under the paper's Laplacian convention. Gate 8A uses the direct tangent identity and the
   `-Delta` pairing. It does not implement the printed continuous adjoint.

2. **Directional-enstrophy normalization.** Kang--Yun--Protas lines 1365--1377 define each
   component as the integral of one squared vorticity component, without one half, and then state
   that their sum equals the enstrophy defined with one half at lines 594--603. The displayed
   component sum is therefore `2E`. Any later branch classifier must normalize the three component
   integrals by their own sum.

3. **Optimal-time label.** Kang--Yun--Protas lines 1341--1345, 1386--1389, and 1957--1964 label the
   `E0=1000` asymmetric optimum as `T=0.12`, while lines 1886--1893 use `T=0.13`. A future
   reproduction must use a preregistered time scan and an interior-node gate rather than silently
   selecting one printed label.

4. **Ayala--Protas seed normalization.** Ayala--Protas lines 1055--1069 print equal Fourier
   coefficients `a=1/(48 pi^2)` while stating unit enstrophy. For each positive unit-axis mode,
   the displayed coefficient vector has two entries equal to `a`, so

   ```text
   |(2 pi k) cross u_hat(k)|^2 = 8 pi^2 a^2.
   ```

   Summing the positive and negative modes on three axes and applying the enstrophy factor one
   half gives `E=24 pi^2 a^2=1/(96 pi^2)`, not one. Repository fixtures must be projected and
   rescaled by their directly recomputed enstrophy; the printed coefficient is never trusted as
   normalized.

5. **Discrete method boundary.** Gate 8A uses strict componentwise `abs(k_i) < N/3` dealiasing and
   the exact tangent of the repository's fixed-step integrating-factor RK4 map. The source method
   at Kang--Yun--Protas lines 1171--1195 uses Gaussian filtering and semi-implicit RK4, while the
   gradient derivation is continuous optimize-then-discretize. Agreement with Gate 8A is therefore
   an independent derivative check, not a replay of the authors' discretization.

## Reported omissions

The two sources do not state a complete initial-enstrophy grid, a complete time grid, timestep and
per-case resolution map, Gaussian-filter parameters, Sobolev-length schedule, line-search details
and tolerances, stopping tolerance, restart construction, checkpoint policy, spline type, raw
regression values, regression weighting, or uncertainty construction. These missing data prevent
literal numerical replication. Gate 8A adds only a preregistered derivative-oracle experiment; it
does not fill those omissions by attributing repository choices to the authors.

## Gate 8A scope

The archived facts motivate the terminal-enstrophy objective and source-sign sentinels. A passing
Gate 8A result would certify only a tangent derivative of the repository's frozen discrete map on
two deterministic fixtures. It would not certify an adjoint, optimizer, asymmetric branch,
published scaling reproduction, continuum theorem, or Clay conclusion.

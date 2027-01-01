# B183 design and findings: B182 semigroup-range frontier

Status: exact theorem packet under verification

## Question

B182 produced the first static canonical contact in this program that passes
the kinetic-energy budget. B183 asks whether the endpoint can be put in the
range of the forward Navier--Stokes semigroup from its required reference
enstrophy.

## Routes tested

### Direct backward Gaussian route

Critical scaling removes viscosity and concentration from the differential
operator coefficients, not from the terminal-value problem: `U_lambda` and
the torus of side `2pi lambda` retain `lambda`. The Gaussian target has a sharp
linear inverse-heat radius `sigma<1/4`, but the fixed Gaussian Fourier weight
is not closed under quadratic convolution. This identifies the missing
nonlinear Banach-scale theorem; it does not prove nonreachability or
monotonicity in concentration.

The target must lose more than `1-2^-32` of its terminal enstrophy when traced
back to the required reference. Its endpoint backward logarithmic slope is
at most `-9657406/977781`, with magnitude bounded above by
`88672546/8625771`. A frozen-slope comparison puts the required drop between
`3.11` and `3.24` scale-free time units, far beyond `1/4`, but that comparison
is observational because the slope can change.

### Exact invariant-family route

An eigenfunction heat ray realizes an actual first upward canonical contact
with the actual launch reference. It occurs at `z=-3/2` with negative
production, so it is a scope counterexample only to contact statements that
omit the dangerous-sector hypothesis.

For a true 2D3C solution, scaling the passive scalar relative to the planar
base yields affine `H`, `E`, and `R`. The maximum of the necessary `Xi_H` gate
over every scalar amplitude reduces to at most two positive roots of one
quadratic plus the two endpoints. This replaces amplitude grids with exact
algebra.

### Numerical reconnaissance excluded from theorem effect

A deterministic strict-dealiased ETDRK2 scout of the exact periodic shear
ladder

```text
u0=(100 sin y,0,120 sin x),       nu=0.01
```

found `max Xi_H` approximately `1.3342e-7` near `t=0.009`. The `N=24` and
`N=36`, `dt=5e-5` rows agreed at the displayed precision; halving the timestep
changed the maximum by about `2.28e-5` relatively. This is seven orders of
magnitude below the necessary gate and is reconnaissance only. No numerical
row is serialized into the mathematical payload.

The earlier exact B46 slab is even farther from positive production: at the
B52 sign-reversal bracket, its certified stretching is about `2.76e8` while
palinstrophy is about `1.674e27`, so `E'=T-P<0` there. Positive stretching is
not positive enstrophy production.

## Decision

Do not claim a B182 preimage or a range obstruction. Seal only the sharp
linear radius, exact enstrophy-gap bounds, negative-sector quantifier result,
and the 2D3C amplitude reduction. The next constructive attempt should use
the B160 accumulated-action functional on genuinely 3D trajectories or a
rigorous 2D3C crossing followed by a genuinely 3D continuous-dependence
promotion.

The 3D Navier--Stokes Clay problem remains unsolved.

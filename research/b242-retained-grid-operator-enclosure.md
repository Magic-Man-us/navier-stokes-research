# B242 retained-grid operator enclosure

## Decision

The retained analytic-to-sampled profile bridge is not the obstruction in the
B241 candidate. Directed arithmetic proves a uniform finite-support operator
bound

~~~text
||P_G L_infinity - C_bin|| <= 4.297597233539493e-12 < 1e-8
~~~

for every vector supported in `|n|<=17, |m|<=224`. Relative to B241's final
reported normalized residual `1.2036224270495358e-4`, this is
`3.57055264e-8`, a gap greater than 28,006,868.

`C_bin` here is an exact algebraic intermediary: the sealed binary64 profile
coefficients and `beta` are treated as exact dyadics, while the transport
multipliers and all actions are exact. It is not the floating-point B241
matrix-vector evaluation.

## What was closed

The proof separates four terms:

1. infinite heat series to the exact 96-term analytic profile;
2. exact analytic coefficients to the exact cyclic DFT of 8192 samples;
3. those exact DFT coefficients to the sealed binary64 coefficients;
4. exact `beta=1e-8` to the B234 binary64 `beta` input.

The dominant third term is enclosed by an integer fixed-point FFT at scale
`1e30`. The exact sample construction, root recurrence, twiddle products,
butterflies, normalization, coefficient differences, and complex absolute
upper bounds all round outward.

The cyclic term uses the full shift range `[-4320,4319]`. Its derivative
comparison preserves

~~~text
r*q_hat(r) - wrap(r)*D_wrap(r)
~~~

and maps `+4096` to `-4096`. The missing `8192` wrap correction was caught
during hostile design review before the certificate was sealed.

The 8,640 physical shifts reuse 448 signed cyclic representatives. A second
hostile pass caught an initial one-per-grid census; the final conservative
linear-convolution moments count every physical shift, including the reused
edge representatives.

## What remains open

B239 already controls the infinite analytic action outside the vertical grid,
and B242 controls the operator bridge on the grid. The remaining numerical
bridge is narrower: replay the sealed B241 candidate action and norm with
directed complex accumulation, including multiplier rounding and every stored
candidate coefficient.

Only after that replay may the program claim a full analytic residual for one
finite dyadic candidate. Even that would not prove an adjoint kernel. B241
falsified the current finite extension hypothesis, so there is no normalized
cofinal sequence to pass to a limit.

B242 proves no source incompatibility, stationary root, trajectory control,
Navier--Stokes regularity, or Clay solution.

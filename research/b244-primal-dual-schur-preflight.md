# B244 primal-dual Schur preflight

## Decision

Dualizing the B233 response produces a valid and stronger theorem, but it
does not rescue the sealed B241 truncation. The sampled residuals give

~~~text
corrected finite Schur margin       1.890250530004722e-8
sampled-model unweighted proxy      1929.1183402357296
sampled-model weighted proxy        0.7412742052956819
weighted proxy / margin             39,215,659.169466294
~~~

The canonical verdict is `PRIMAL_DUAL_SCHUR_PREFLIGHT_FAILED`. This is a
rejection of the present sampled-model approximation, not a conclusion about
either analytic sufficient norm gate or the exact Schur kernel.

## New exact theorem

For primal and genuine adjoint-high-block response approximations with full
residuals `R` and `R_dagger`, the corrected Schur operator has exact remainder

~~~text
F - F_pd = R_dagger^* B^-1 R.
~~~

B233's coercivity gives the global product bound. Retaining the diffusion
weight proves the sharper estimate

~~~text
||F-F_pd||
<= beta^-1 ||D_Q^-1/2 R_dagger|| ||D_Q^-1/2 R||.
~~~

This improves the sealed-support proxy by a factor of about 2,602. It also
removes B235's explicit cross norm from the error estimate. Neither
improvement is remotely sufficient at the current boundary.

## What the preflight prevents

The retained square solves have Frobenius residuals around `1.5e-15`. Using
those values alone would manufacture a false pass. Stacking the retained rows
with the padded exterior action instead finds sampled primal and dual operator
norms near `0.0054`.

These sampled-model products are not bounds in either direction for the exact
theorem remainder or its analytic residual norms. The profile coefficients,
padded actions, SVDs, and finite margin are binary64 and nondirected. Their
role is numerical preflight only: the current sampled model is many orders
away from the scale that a proof-producing successor would have to enclose.

The dual response uses `B_N^*`, not `B_N`. On exterior outputs the diffusion
cross-block vanishes, so the adjoint action is the negative of the already
implemented B235 adjoint action. This avoids inventing a second convolution
kernel while preserving the required sign.

## Direction exposed

The weighted boundary components are

| residual | horizontal | vertical |
|---|---:|---:|
| primal | 8.4034810892e-5 | 2.0206904460e-5 |
| dual | 8.3883900502e-5 | 2.0196300480e-5 |

The canonical result already shows that dense rectangles cannot reach the
required horizontal distance economically. The next falsifiable route is a
matrix-free or block-banded horizontal response continuation with full
residual measurement and a frozen resource gate.

No analytic residual columns or singular values are directed in B244. There
is no kernel decision, source theorem, stationary root, trajectory estimate,
regularity result, or Clay solution.

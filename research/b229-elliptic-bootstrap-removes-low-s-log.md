# B229 research record: exact roots cannot use the low-s logarithmic escape

## Question

B226's forced `W^4 log|W|` profile belongs to `X=H^(s+2)` when
`3/2<s<5/2`. Does that make it a viable coefficient of an exact nearby
nonzero-beta root?

## Answer

Not in the minimal `Q3/H4` closure. If

\[
 N(v)=\beta(L-\lambda(v))v,
 \qquad
 v\in H^{s+2},
 \qquad
 s>3/2,
 \qquad
 \beta\ne0,
\]

then `N(v) in H^(s+1)`, so elliptic inversion gives `v in H^(s+3)`.
Iteration gives `v in H^m` for every `m`, hence `v` is smooth. This bootstrap
is root-specific and need not be uniform as `beta` tends to zero.

At a simple zero `w=W`, the minimal B226 equation is

\[
 wH_{4,w}-4H_4=-\frac{2h}{3}(R+wR_w).
\]

Its fourth Taylor coefficient requires `r4=0`; when `r4!=0`, the unavoidable
term `-(10h/3)r4 w^4 log|w|` is not smooth. Therefore a certified nonzero
`r4` excludes this minimal exact nonzero-beta rescue for every `s>3/2`, even
though the isolated logarithm belongs to `X` below `s=5/2`.

## Scope boundary

This does not certify the point-layer sign or its finite-width persistence.
It also does not cover a streamwise `H5` beta term, other nonlinear `eta=5`
sources, or simultaneous multichannel trace cancellation. Those additions
change the local equation. The result is an ansatz-scoped stationary-root
corollary, not a root, trajectory estimate, continuation theorem, regularity
result, or Clay claim.

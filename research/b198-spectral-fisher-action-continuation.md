# B198 research record: a spectral Fisher toll

## Why this route

B195 showed that a pointwise centered-transfer absorption estimate can fail badly on concentrated
static fields. That makes a purely instantaneous bound the wrong currency. B198 changes the
question: how much projective motion of the enstrophy distribution is required to move its
spectral centroid upward?

The resulting currency is the nonlinear Fisher action

`(1/nu) integral I_N/x dt`, where `I_N=sum j_k^2/p_k` with an exact extended convention at
`p_k=0`.

The normalization is the repository's physical `L^2` pairing with raw Fourier coefficients. If
`c_T` is the torus volume, then `p_k=c_T|omega_hat_k|^2/(2E)` and
`j_k=c_T Re(conj(omega_hat_k) dot xi_hat_k)/E-(S/E)p_k`. The volume factors are load-bearing:
without them the modal weights would sum to `1/c_T`, not one.

The first unsealed draft omitted these factors while claiming they canceled. Hostile review caught
the defect before checkpointing. Schema v2 corrects the formulas, embeds an exact non-unit-volume
sample, and tests three arbitrary rational volumes. The toll proof itself is unchanged after the
probability and current are normalized correctly.

## What closed

The exact current equation and weighted Cauchy inequality close a complete endpoint theorem:

`Fisher[a,b] >= 8 log(x(b)/x(a))` whenever `x(b)>x(a)`.

The interval need not be a monotone or first-crossing episode. Applying it directly to `[0,t]`
is stronger and cleaner than counting dyadic crossings:

`x(t)<=x(0)exp(Fisher[0,t]/8)`.

The zero-variance-action branch is not an omission. Finite Fisher action and zero variance action
force zero transfer, so an upward endpoint is impossible; otherwise the Fisher action is infinite
and the bound is automatic.

Combining this with `(2E)^2<=2HD` gives `E<=Hx<=H(0)x`. Hence finite total Fisher action controls
the `H^1` norm and, under the standard strong-solution blow-up alternative, gives continuation.

## What did not close

No estimate in this packet proves

`(1/nu) integral_0^T I_N/x dt < infinity`

uniformly for arbitrary smooth initial data. That is now the load-bearing missing gate. The
criterion is exact and potentially useful, but it is conditional.

A kinetic-energy-loss payment cannot supply the missing estimate by itself. Under critical
scaling between `T_(2pi)` and `T_(2pi/Lambda)`, the logarithmic rise, viscous variance action, and
Fisher action are invariant, while `Delta H/(2nu^2)` shrinks like `Lambda^-1`. Any universal
per-episode inequality paying a positive invariant cost only from that kinetic loss is therefore
scale-incompatible.

The raw-coefficient scaling is consistent with this statement: `c_T` scales as `Lambda^-3`,
`omega_hat` as `nu Lambda^2`, and `xi_hat` as `nu^2 Lambda^4`. Hence `p_k` is invariant and `j_k`
scales as `nu Lambda^2`.

## Next falsifiable gate

Seek a trajectory-only estimate for the Fisher action that uses a second scale-invariant or
supercritical budget, rather than kinetic loss alone. A useful candidate must survive the exact
scaling table in the certificate and must control the projective current `j_k`, not merely the
instantaneous centered transfer `C`.

Numerically, the next diagnostic should integrate `I_N/x` along converged trajectories and compare
it directly with `8 log(x(t)/x(0))`. This would test efficiency and saturation only; it would not
certify the all-data finiteness required by the theorem.

## Scope

This record makes no all-data regularity, blowup, Clay, or novelty claim. It does not upgrade the
B195 static family or B196 numerical trajectory into a full-PDE construction. The result is the
conditional theorem and the exact failure of kinetic loss as a universal payment mechanism.

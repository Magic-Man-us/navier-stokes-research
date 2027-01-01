# B243 directed candidate residual

## Decision

The last numerical premise in the B241 residual has been removed. A complete
directed interval replay certifies the exact dyadic candidate's full infinite
analytic residual as

~~~text
1.2036223840735629500950779166e-4
<= ||L_infinity u_*|| / ||u_*||
<= 1.20362247002550763808e-4.
~~~

Therefore this one exact candidate is not in the adjoint kernel. The result
does not say that the adjoint kernel is absent: a different vector could
still lie in it, and B241 did not produce a cofinal sequence.

## What was closed

B243 reads the unique sealed B241 `Ny=17, Nz=224` row and treats all binary64
coefficient fields as exact dyadics. It recomputes the exact candidate norm,
then evaluates B242's exact algebraic cyclic operator using fixed-point
interval FFTs at scale `1e30`.

The action replay includes:

- every exact rational transport multiplier, including `n/3`;
- the signed Nyquist map `+4096 -> -4096`;
- exact-dyadic diffusion with `beta_bin` and exact `lambda=5/2`;
- all 335,872 output rectangles, including the separately projected mean;
- interior, horizontal, vertical, exterior, three outgoing shells, and the
  inherited 64-mode Nyquist-edge mask;
- exact rational squared-energy partitions and directed square roots.

The cyclic normalized residual interval has width `1.719e-21`. B242's
retained-grid operator defect expands it by only `4.297597233539493e-12`.
B239's outside-grid analytic tail is below `1e-148` and enters orthogonally.

## Why this matters

B241's `1.203622427e-4` value is no longer merely a binary64 FFT observation.
The candidate, profile inputs, action arithmetic, norm, retained analytic
bridge, and infinite vertical tail now form one auditable chain. The final
interval is more than seven orders of magnitude above the total uncertainty.

This closes the one-candidate question in the negative. It also prevents an
invalid shortcut: the small finite Feshbach singular value does not make the
sealed full-space candidate a kernel vector.

## What remains open

The logical gap has moved. A Clay-relevant route would need one of the
following genuinely new statements:

1. a uniform lower bound over every normalized vector, proving injectivity;
2. a rigorously normalized cofinal sequence with residual tending to zero,
   followed by a compactness or Fredholm passage;
3. a different mechanism that bypasses this stationary adjoint kernel
   program and controls actual Navier--Stokes trajectories.

B243 supplies none of those quantifiers. It proves no source obstruction,
stationary root, trajectory bound, regularity theorem, or Clay solution.

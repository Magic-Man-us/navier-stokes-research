# B220 research record: the eta-four kernel correction is not small or periodic

## Question

B218 leaves an exact `eta=2` scalar residual with leading coefficient
`12/275`. Because the B208 kernel contains every streamwise-zero scalar
`H(y,z)e1`, the smallest harmonic that can return an `eta=2` response when
multiplied by the B218 planar `eta=2` field is `eta=4`. Can that kernel field
cancel the fatal equation without changing the base by order one?

## Exact reduction

Write

\[
 q=(\Psi'\cos2y,2\Psi\sin2y),
 \qquad
 U_4=K(z)\cos4y\,e_1.
\]

The `eta=2` cancellation condition is exactly

\[
 (\Psi^2K)'=2f'\Psi^2.
\]

At the double zero `z=pi`, the B218 response has a simple zero. Smooth
coefficient comparison gives

\[
 K(\pi)=K'(\pi)=0,
 \qquad
 K''(\pi)=-3.
\]

The response amplitude cancels. Therefore the required scalar is order one
and cannot belong to a family converging to zero in `H^(s+2)`.

## Stronger periodic obstruction

Oddness of `Psi` about `pi` and periodicity give zeros at both `0` and `pi`.
Any smooth periodic solution would have to satisfy

\[
 \int_0^\pi f'\Psi^2=0.
\]

After source-mass normalization, the narrow-layer B218 response converges in
`H^2` to the sine series

\[
 H(x)=\sum_{n\ge1}
 \frac{2n}{(n^2+4)(2n^2+3)}\sin(nx).
\]

For the corresponding half-cell moment, an exact rational sum through mode
80 is greater than `7/1000`. The analytic `n^(-3)` coefficient tail changes
the moment by less than `10^(-5)`. Hence the limiting moment is greater than
`699/100000`, so it is nonzero. Dominated convergence excludes a smooth
periodic `K` for every sufficiently narrow layer.

## New outputs and assessment

The same interaction produces `eta=6`, and interaction with the B218 seed
shifts `eta=+-1` to `eta=+-3,+-5`. The single-harmonic correction therefore
would not close the support graph even if the two direct obstructions were
absent.

This is a rigorous scoped no-go, not a general kernel theorem. Multiple
harmonics or independent streamwise blocks could alter the cell moment and
cancel the new outputs. No stationary root, quartic theorem, continuation,
trajectory, global-regularity, Clay, or novelty claim is made.

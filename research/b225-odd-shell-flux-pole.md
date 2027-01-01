# B225 research record: odd-shell flux reaches a critical-root pole

## Question

B224 leaves an `eta=3` survivor after cancelling the unbalanced Wronskian's
`eta=1` equation.  B225 tests the smallest response: add a planar `eta=3`
mode, cancel through the base shear, and continue outward to `eta=5`.

## Closed point-layer response

In the centered coordinate `x=z-pi`,

\[
 f'=\sin x-2\sin2x.
\]

The normalized point-layer planar response is

\[
 q_0=\sum_{n\ge1}
 \frac{2n\sin(nx)}{(n^2+4)(2n^2+3)}.
\]

Partial fractions and the standard sine series give, for `0<x<2pi`,

\[
 q_0(x)=\frac\pi5\left[
 \frac{\sinh(\sqrt{3/2}(\pi-x))}{\sinh(\sqrt{3/2}\pi)}
 -\frac{\sinh(2(\pi-x))}{\sinh(2\pi)}
 \right].
\]

Its exact mean is `mean(f' q0)=-3/550`.  At
`alpha=acos(1/4)`, monotonicity of
`sinh(cy)/sinh(c pi)` gives `q0(alpha)>0`, while monotonicity of
`c cosh(cy)/sinh(c pi)` gives `q0'(alpha)<0`.

Parity makes `theta0=+-pi/4` exact stress-zero phases.  For either choice,
at least one of `W(alpha),W(-alpha)` is nonzero; otherwise adding the two
phase-zero conditions would force `2 theta0 in pi Z`.

## Smooth first compensator, singular second one

The B223 target identity gives `theta'=f'q0/(AB)` and

\[
 U'=-\frac{f'q_0W}{B^2}.
\]

After the leading `eta=1` cancellation, B224's survivor is

\[
 E_3=f'W\left(1-2q_0^2/B^2\right).
\]

It has the smooth planar base compensator

\[
 Q_3=-W(1-2q_0^2/B^2).
\]

With the constant `eta=2` streamwise coefficient `h`, this mode produces

\[
 T_1=\frac{2h}{3}Q_3',
 \qquad
 T_5=-\frac{2h}{3}Q_3'.
\]

At `x=+-alpha`, `f'=theta'=W'=0`, so at least one root satisfies

\[
 Q_3'=4Wq_0q_0'/B^2\ne0.
\]

The sequential `eta=5` base inverse

\[
 Q_5=\frac{2h}{3f'}Q_3'
\]

therefore has a simple pole.  The minimal planar outward chain stops.

## Exact shell flux

For a real odd planar family, let `J_m=(2h/m)Q_m'`.  Interaction with the
constant `eta=2` kernel contributes at positive odd shell `n`

\[
 T_n=J_{n+2}-J_{n-2}.
\]

For odd `N`,

\[
 \sum_{1\le n\le N,\ n\text{ odd}}T_n=J_N+J_{N+2}.
\]

Thus the chain is a discrete divergence: each correction sends equal and
opposite forcing inward and outward.  A formal smooth base recurrence would
gain `h/m`, but the critical-root trace fails before that contraction is
available.

The new `Q3` also creates `eta=2,4` streamwise coefficients through `H1`,
and its planar interactions occupy shells `1,2,4,5,6`.  These equations are
not closed here.

## Persistence and assessment

For the even finite-width packet, the Fourier multiplier obeys
`|m_epsilon(n)|<=1` and tends pointwise to one.  Since both `sum a_n` and
`sum n a_n` converge, `q_epsilon->q0` in `C1`.  The parity phase and the
nonzero trace persist, so the pole remains for all sufficiently narrow
layers.

This is an exact no-go only for the minimal sequential planar odd chain.
A simultaneous `eta=5` streamwise kernel or other channels may cancel the
critical trace and remain open.  No stationary root, quartic theorem,
branch, trajectory, regularity, Clay, or novelty claim is made.

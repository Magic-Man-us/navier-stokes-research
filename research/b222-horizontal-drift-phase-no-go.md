# B222 research record: the horizontal-drift escape is stress-orthogonal

## Question

B221 shows that a horizontal-average transverse drift `G(z)e2` can advect a
streamwise `eta=2` shear and generate a pure streamwise target with no other
horizontal output.  B222 tests whether this kernel interaction cancels the
B218 `12/275` failure while retaining its `282/275` scalar stress.

## Exact phase obstruction

Write the positive `eta=2` coefficients as

\[
h_2=H e^{2iy}e_1,
\qquad
q_{3,2}=Q(z)e^{2iy}.
\]

The B218 stress is proportional to the weighted integral of

\[
\operatorname{Re}(\overline H Q),
\]

whose exact low-mode coefficient is `282/275`.

For real `G`, the drift interaction is exactly

\[
B(G e_2,h_2)=-2iGH e^{2iy}e_1.
\]

Cancelling the base term requires

\[
2iGH+f'Q=0.
\]

Therefore `Q/H` is purely imaginary wherever `f'!=0`, and

\[
\boxed{\operatorname{Re}(\overline H Q)=0.}
\]

The drift can cancel only the phase-quadrature channel; exact cancellation
kills the scalar stress it was meant to preserve.

## Independent mean obstruction

Because `G e2` is constant in `x,y`, the mean-zero phase space requires

\[
\widehat G(0)=0.
\]

The existing B218 kernel harmonic is independent of `z`, so `G partial_y h`
also has zero vertical-zero coefficient.  The failed streamwise equation has
the nonzero coefficient

\[
-\frac8{25}-2\left(-\frac2{11}\right)=\frac{12}{275}.
\]

Thus the actual decisive coefficient cannot be cancelled even before the
phase/stress conflict is invoked.

## Formal size and interactions

Ignoring both exact obstructions gives

\[
G_{formal}=-\frac{f'Q}{2iH}.
\]

Its fixed-profile sizes are

\[
\|G_{formal}\|_Y
\asymp\frac\nu\tau\varepsilon^{s+1/2},
\qquad
\|G_{formal}\|_X
\asymp\frac\nu\tau\varepsilon^2.
\]

On the quartic ledger these are `delta^2` and `nu`, respectively.  Size
would fit; geometry is the obstruction.

The exact first interaction map is:

- with `h`: only the streamwise `eta=2` target, of `Y` size `delta^3`;
- with the toroidal seed `r`: `-G partial_y r`, returning only to
  `(+-1,+-1)`, with fixed-profile scale `delta^(6-s/2)`;
- with the planar response `q`:
  `-P2(G partial_y q+q3 G' e2)`, remaining at planar `eta=2`, with upper
  scales `delta^5` and `delta^(25/4-s/2)`;
- with itself and the base shear: exactly zero.

The displayed planar upper bound lies above `|beta|nu`, so it does not prove
that the interaction is perturbative.  No lower bound or necessity of
another correction is claimed.

## Assessment

The B221 zero-mode escape does not repair B218.  It is exactly orthogonal to
the stress-bearing phase and cannot carry the required vertical mean.

This is a scoped kernel-pair no-go.  It does not exclude an additional
transverse phase, a `z`-dependent streamwise kernel, poloidal modes, or a
larger kernel chain.  No stationary root, quartic theorem or counterexample,
trajectory, regularity, Clay, or novelty claim is made.

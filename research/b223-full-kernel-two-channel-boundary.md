# B223 research record: full-kernel phase boundary and first off-diagonal escape

## Question

B222 ruled out a real horizontal-average drift as a repair of the B218
`eta=2` failure when the streamwise kernel coefficient was independent of
`z`.  B223 asks whether arbitrary `H(y,z)e1`, or a second transverse
harmonic, changes that conclusion.

## Exact arbitrary-`z` identity

For positive transverse harmonic `m`, write the streamwise kernel and planar
vertical coefficients as `H_m(z)` and `Q_m(z)`.  A real drift `G(z)e2`
produces the diagonal coefficient

\[
 D_m=f'Q_m+imGH_m.
\]

Pointwise,

\[
 \operatorname{Re}(\overline{H_m}D_m)
 =f'\operatorname{Re}(\overline{H_m}Q_m).
\]

Therefore exact diagonal cancellation makes that harmonic's stress density
zero.  This remains true for arbitrary complex `z`-dependent coefficients
and for any number of harmonics.  Extra diagonal phases do not evade B222.

For the complete fields,

\[
 \rho=\langle Hq_3\rangle_y
 =\sum_{m\ge1}2\operatorname{Re}(\overline{H_m}Q_m),
\]

and solenoidality gives

\[
 \Pi_{x,y}B(He_1,q)=-\rho'e_1,
 \qquad
 \langle-\rho',g_0\rangle=\langle\rho,g_0'\rangle.
\]

The latter is the exact horizontal-average output carrying scalar stress;
its part orthogonal to `g0` is still a range equation.

## Exact off-diagonal formula

If `Q_p` is a planar vertical coefficient and `H_q` is a streamwise
coefficient, incompressibility gives `V_p=iQ_p'/p`, and their raw streamwise
output at `p+q` is

\[
 \mathcal C_{p,q}=Q_pH_q'-\frac qpQ_p'H_q.
\]

For channels `|eta|=1,2`, the complete `xi=0` shell set is

\[
 \{0,\mathord\pm1,\mathord\pm2,\mathord\pm3,\mathord\pm4\}.
\]

The `eta=1` self-pair returns `0,2`; mixed `1/2` pairs return `1,3`; and the
`eta=2` self-pair returns `0,4`.  Planar-planar terms occupy the same shell
set, while the drift preserves each input harmonic.

## Smallest exact formal escape

Let `F(z)` be the real B218 `eta=2` coefficient to be added, including its
nonzero `12/275` vertical mean.  Choose `A,B>0` with

\[
 AB=|\langle F\rangle|,
 \qquad
 \Theta'=-F/(AB),
\]

and

\[
 H_1=A\cos(\Theta+\theta_0),
 \qquad
 Q_1=B\sin(\Theta+\theta_0).
\]

The phase winds once around the vertical circle, so the coefficients are
periodic, and

\[
 Q_1H_1'-Q_1'H_1=F
\]

exactly.  The free constant `theta_0` can always be selected so that

\[
 \langle g_0'2H_1Q_1\rangle=0.
\]

Thus this `eta=1` pair cancels the whole declared real `eta=2` profile while
leaving the original B218 `282/275` scalar stress unchanged.  This is a
genuine algebraic escape from the single-channel phase and mean obstruction.

## Why it is not a closure

The new harmonic has

\[
 D_1=f'Q_1+iGH_1,
 \qquad
 |D_1|^2=|f'Q_1|^2+|GH_1|^2.
\]

The drift cannot cancel its aligned linear residual.  The corrector also
creates the nonzero horizontal-average output

\[
 -\partial_z(2H_1Q_1)e_1.
\]

Mixed cancellation of `D_1` would invoke the `eta=1` coefficient from the
`1/2` interaction and simultaneously open `eta=3`; the old `eta=2`
self-pair still has `eta=4`, and planar interactions fill the same shell
ledger.

On the B218 quartic ledger, `F=O(delta^3)`, so only `AB=O(delta^3)` is fixed.
The balanced choice `A=B=O(delta^(3/2))` is optional.  The live asymmetric
choice `A=O(delta)`, `B=O(delta^2)` can put the aligned residual at order
`delta^2`, where quadratic interactions of size-`delta` components may
reach it.  There is no structural order gap.

More generally, the formal fixed-profile norm ledger is

\[
 \|H^{(1)}\|_X\lesssim A K_1,
 \qquad
 \|q^{(1)}\|_X\lesssim B K_2,
\]

with `K2 asymp epsilon^(3/2-s)`, while `K1` is bounded for `s<5/2`, has a
square-root logarithm at `s=5/2`, and scales as `epsilon^(5/2-s)` above it.
Rebalancing `A,B` keeps the full range `3/2<s<=3` live; at `s=3`, the formal
choice is `A asymp delta^(5/4)`, `B asymp delta^(7/4)`.  These are upper
scalings, not a uniform inverse or lower estimate.

## Assessment

The sharp conclusion is not a global two-channel no-go.  Arbitrary
`z`-dependence does not help diagonal drift cancellation, but an exact
off-diagonal `eta=1` Wronskian does repair the B218 real `eta=2` profile and
can preserve its scalar stress.  It moves the first unsatisfied equation to
`eta=1` and to a horizontal-average range output, but amplitude imbalance
prevents a structural order-gap conclusion.

The next gate is exact simultaneous closure of the `eta=0,1,3,4` and planar
outputs with the B218 norm budget.  No stationary root, quartic theorem,
branch, trajectory, regularity, Clay, or novelty claim is made.

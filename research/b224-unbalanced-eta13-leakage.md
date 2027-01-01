# B224 research record: the unbalanced Wronskian transfers its defect to `eta=3`

## Question

B223 leaves a live amplitude imbalance `AB asymp delta^3`.  Can the mixed
interaction with the existing B218 `eta=2` pair cancel the new `eta=1`
linearized equation without a comparable `eta=3` output?

## Exact two-shell identity

Write the real B218 positive coefficients as `H2=h`, `Q2=q(z)` and the
B223 Wronskian pair as `H1=U`, `Q1=W`.  The real aligned coefficients are

\[
 E_1=f'W+qU'+\frac12q'U+2hW',
\]

\[
 E_3=qU'-\frac12q'U-2hW'.
\]

Therefore

\[
 \boxed{E_1+E_3=f'W+2qU'.}
\]

The `q'U` and `hW'` terms which can cancel the new `eta=1` equation return
with the opposite sign at `eta=3`.  If `E1=0`, then exactly

\[
 E_3=f'W+2qU'.
\]

A real drift contributes only the phase-quadrature coefficient `iGU` at
`eta=1` and does not change this real identity.

## B218 size separation

The Wronskian family has

\[
 U=A\cos\vartheta,
 \qquad
 W=B\sin\vartheta,
 \qquad
 AB\asymp\delta^3.
\]

Its winding-one compact profile gives
`||f'W||L2 >= cB` and `||H1||L2 >= cA`, whereas

\[
 \|qU'\|_Y\le C\nu A,
 \qquad
 \nu=\delta^{(11/2-s)/2}.
\]

Because `X` dominates `L2`, the state budget gives `A<=C delta`.  Therefore

\[
 \frac{\nu A}{B}
 \le C\frac{\nu}{\delta}
 =C\delta^{(7/2-s)/2}
 \to0
\]

uniformly for `3/2<s<=3`; the exponent is at least `1/4`.

Consequently

\[
 \max\{\|E_1\|_Y,\|E_3\|_Y\}\ge cB.
\]

The product and state constraints give `B>=c delta^2`, hence

\[
 \max\{\|E_1\|_Y,\|E_3\|_Y\}\ge c\delta^2.
\]

Thus exact `eta=1` cancellation transfers a comparable residual to
`eta=3`, before the repaired `delta^3` coefficient, for every admissible
amplitude imbalance in the fixed B218 family.

## Explicit boundary counterexample

There is no universal algebraic `eta=3` invariant.  Fix nonzero constants
`h,w,c`, choose `C` so

\[
 R=C-\frac{3w}{2c}f>0,
\]

and set

\[
 q=R^{2/3},
 \qquad U=c\sqrt q,
 \qquad W=w.
\]

Then `q'U=-f'w`, `qU'=q'U/2`, and `W'=0`, so `E1=E3=0` exactly.  Its
Wronskian `wU'` has zero vertical mean, and this `q` is not the B218
response.  The B218 scale and nonzero-mean winding hypotheses are therefore
essential.

## Assessment

The unbalanced B223 correction does not close against the existing B218
channel: either `eta=1` remains, or cancelling it opens a comparable
`eta=3` residual.  This is a scoped two-channel theorem, not a finite- or
infinite-chain no-go.  A new `eta=3` state or other source can evade the
two-channel hypothesis and is the next gate.

No stationary root, quartic theorem, branch, trajectory, regularity, Clay,
or novelty claim is made.

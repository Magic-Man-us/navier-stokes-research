# B219 research record: the first leakage correction does not close support

## Question

B218's opposite-streamwise toroidal packets return the desired phase-aligned
planar force but also generate an equally large `xi=+-2` poloidal leakage.
B219 asks whether the smallest correction closes that leakage, what it
generates next, and whether the quartic ledger survives.

## Exact correction reduction

Write

\[
g_\varepsilon
=2\mu^2\varepsilon^{2s+3}\phi_\varepsilon^2.
\]

The positive leakage is

\[
\mathcal L_2=P(g_\varepsilon e_1e^{2ix}).
\]

A poloidal `(2,0)` coefficient has the form

\[
c_2=(iw'/2,0,w)e^{2ix}.
\]

The exact curl identity reduces `Ac2=-L2` to

\[
\boxed{
R_2w=f(w''-4w)-f''w=-g_\varepsilon'.
}
\]

At the double root, put `w=(G/epsilon)W(q/epsilon)` with
`G~mu^2*epsilon^(2s+3)`.  The fixed rescaled equation is

\[
-\frac32(x^2W''-2W)+O(\varepsilon^2)=-(\phi^2)'.
\]

Thus the local fixed-profile correction scale is

\[
\boxed{
\gamma=\|c_2\|_X
\asymp\mu^2\varepsilon^{s-1/2}.
}
\]

This reproduces B218's optimistic `epsilon^(-4)` inverse power, now through
the correct poloidal Rayleigh equation.  It is not a global inverse theorem:
the periodic transmission determinant across all roots of `f` remains
unchecked.  Finite Fourier solves reached relative equation residuals around
`1e-12` to `1e-11`, but their scaled inverse constants were cutoff-sensitive.
That evidence is non-load-bearing.

## What the correction generates

The interaction between `c2` and the original `(+-1,1)` packets returns to
the seed blocks and generates

\[
(\pm3,\pm1).
\]

Its `Y` scale is

\[
\mu^3\varepsilon^{2s+3}.
\]

A further optimistic critical inversion has `X` size

\[
\gamma_3\asymp\mu^3\varepsilon^{2s-1},
\]

so the step-to-step factor is

\[
\boxed{
\rho=\mu\varepsilon^{s-1/2}.
}
\]

The correction also self-doubles.  If

\[
C=(iw'/2,0,w),
\]

then its exact raw `(4,0)` output is

\[
\boxed{
N_{raw}(C,C)_{(4,0)}
=\frac i2(w'^2-ww'')e_1.
}
\]

The horizontal-zero self-output is killed exactly by Leray.  The `(4,0)`
output is nonzero for the forced multimode profile and has scale

\[
\mu^4\varepsilon^{3s+5/2}.
\]

The kernel and planar fields at `eta=2` couple with `c2` only into
`(+-2,+-2)`.  No term containing a single `eta=0` correction can cancel the
independent `xi=0`, `eta=4` planar leakage.

## Separate planar escalation

The final parity-corrected B218 upper scale is

\[
\boxed{
\|N_2(q^{lin})_{|\eta|=4}\|_Y
\lesssim\nu^2\varepsilon^{s+5/2}.
}
\]

It is two-sided only if the fixed low--high Wronskian coefficient is nonzero.
The saturating ledger below makes that additional nondegeneracy assumption.

The even packet bump induces an odd streamfunction about the layer center.
Its low part vanishes to first order there.  This supplies the extra power of
`epsilon` which must not be discarded.

In the saturating case, correction through the beta-elliptic term alone would
require

\[
\nu_4
\asymp
\frac{\nu^2\varepsilon^{s+5/2}}{|\beta|}.
\]

It then generates `eta=2,6` through interaction with the fundamental and
`eta=8` through self-interaction.  Whether those harmonics close requires a
new calculation; no convergent planar chain is proved.

## Quartic ledger

For

\[
\tau=\delta,
\quad
\beta=\delta^4,
\quad
\varepsilon=\delta^{1/2},
\]

\[
\mu=\delta^{(5-s)/2},
\quad
\nu=\delta^{(11/2-s)/2},
\quad
\frac32<s\le3,
\]

the new powers are

| Quantity | Scale |
|---|---:|
| `xi=2` correction in `X` | `delta^((19/2-s)/2)` |
| `xi=3` correction in `X` | `delta^((14-s)/2)` |
| seed-step contraction `rho` | `delta^(9/4)` |
| `xi=4` correction in `X` | `delta^((37/2-s)/2)` |
| planar `eta=4` leakage in `Y` | at most `delta^((27/2-s)/2)` |
| planar `eta=4` correction in `X` | at most `delta^((11/2-s)/2)` |
| missing streamwise `eta=2` equation | `delta^3` |
| scalar stress | `delta^4` |

In particular,

\[
\boxed{\nu_4\lesssim\nu,}
\]

with comparability under the nondegenerate low--high hypothesis.

The earlier tentative `s<=5/2` budget threshold was an artifact of missing
the odd-streamfunction parity.  The corrected `eta=4` mode fits the state
budget for the full B218 range through `s=3`, but it brings no contraction.

## Assessment

The smallest `xi=2` correction is power-small and its seed-driven `Q_x`
cascade has the favorable factor `delta^(9/4)`.  It nevertheless fails to
close finite support because it creates `xi=3` and self-doubles to `xi=4`.
The planar cascade is more serious: its first `eta=4` correction is the same
size as the `eta=2` response.

This is a scoped support-graph conclusion.  A specially phased finite family
might cancel coincident outputs, and an infinite family might converge.
Neither possibility is proved or excluded.  The global periodic Rayleigh
determinant, the planar harmonic chain, and B218's larger streamwise `eta=2`
residual all remain open.

## Truth boundary

- The curl reduction and first support/self-doubling identities are exact.
- The inverse size is a local fixed-profile scale, not a global theorem.
- The `Q_x` and planar infinite-chain closures are unproved.
- No stationary root, quartic theorem or counterexample, branch, trajectory,
  regularity, Clay, or novelty claim is made.

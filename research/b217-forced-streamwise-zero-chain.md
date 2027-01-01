# B217 research record: forced streamwise-zero chain

## Question

B216 rules out a single streamwise-zero Fourier pair as a quartic
obstruction but leaves open a multiblock Hamiltonian chain.  In a full
three-dimensional root, opposite nonzero streamwise frequencies can force
the `xi=0` planar equation.  This record asks whether the planar energy and
enstrophy identities still close that loophole.

## Exact result

Write

\[
v=P_xv+Q_xv=(S,q)+r,
\]

where `q` is divergence free in `(y,z)` and `r` has no `xi=0` block.  If

\[
\mathcal R_q=(P_xN(r))_{y,z},
\]

then every exact stationary root satisfies

\[
N_2(q)+\mathcal R_q=\beta(L-\lambda(v))q.
\]

The two-dimensional energy and enstrophy cancellations give the exact
multiblock square identity

\[
\boxed{
(\mathcal R_q,(L-\lambda)q)
=\beta\|(L-\lambda)q\|_2^2.
}
\]

For

\[
\delta=\|v-v_0\|_{H^{s+2}}\le\frac1{10},
\]

direct Rayleigh-quotient arithmetic gives

\[
\left|\lambda(v)-\frac52\right|\le\frac{67}{162}
\]

and hence

\[
\operatorname{dist}(\lambda(v),\sigma(-\Delta_{y,z}))
\ge\frac7{81}.
\]

Therefore

\[
\boxed{
|\beta|\frac7{81}\|q\|_2\le\|\mathcal R_q\|_2.
}
\]

When the forcing vanishes, this recovers B209's shell obstruction with an
explicit residual constant.  It is a quantitative refinement, not a new
qualitative classification.

## Why this does not prove the mixed gate

Let `Q0` be the scalar compensated stress carried by the `xi=0` piece.  If
`S'=S-<S>_y`, then

\[
\mathcal Q_0=\frac49\langle g_0'S'q_3\rangle.
\]

The forced coercivity gives only

\[
|\beta|\,|\mathcal Q_0|
\lesssim\delta\|\mathcal R_q\|_2.
\]

B214's qualitative nonkernel modulus implies

\[
\|Q_xv\|_{H^{s+1}}
\lesssim\delta\omega_s(C\delta),
\]

so the standard product estimate yields

\[
\|\mathcal R_q\|_2
\lesssim\delta^2\omega_s(C\delta)^2.
\]

Thus

\[
|\beta|\,|\mathcal Q_0|
\lesssim\delta^3\omega_s(C\delta)^2.
\]

The factor `beta` remains on the stress.  Division by it is not uniform near
`beta=0`, so this does not prove the B216 estimate `(M)` or a quartic bound.

## Exact aligned-forcing witness

For any finite positive-frequency set `J`, put

\[
r=\left(0,A\cos x,\sum_{j\in J}B_j\sin(jy-x)\right).
\]

This field is divergence free and has exact support

\[
(\pm1,0,0),\qquad(-1,j,0),(1,-j,0).
\]

Direct calculation gives

\[
(P_xN(r))_{y,z}
=-\frac A2\sum_{j\in J}jB_j\cos(jy)e_3.
\]

For

\[
q=\sum_{j\in J}C_j\cos(jy)e_3,
\]

one has `N2(q)=0`, and the projected planar equation closes exactly when

\[
-\frac{AjB_j}{2}=\beta(j^2-\lambda)C_j.
\]

The forcing is phase aligned with every `q` mode and saturates

\[
|\beta|\,|q|\asymp|r|^2
\]

at fixed frequency.  If `q` has size `delta` and
`beta~delta^p`, the two forcing inputs can both have size
`delta^((p+1)/2)`: `delta^2` at cubic scaling and `delta^(5/2)` at quartic
scaling.  Energy, enstrophy, and phase selection therefore supply no hidden
extra power.

## Where the witness fails

The witness is not a stationary root.  Its first failure is the
streamwise-nonzero equation: at fixed support, `DN(v0)r` has size comparable
to `r`, while the beta and nearby nonlinear terms are lower order.  A true
candidate would need nonzero-`xi` quasimodes and would have to close all of
their generated modes.

Even granting the planar forcing, the smallest two-harmonic streamwise
attempt leaks.  Set

\[
q_3=C_1\cos y+C_2\cos2y,
\qquad
S=f+b(z)\cos y+a(z)\cos2y.
\]

The moving-shear residual has highest coefficients

\[
E_4=\frac12C_2a',
\qquad
E_3=\frac12(C_2b'+C_1a'),
\qquad
E_2=C_2f'+\frac12C_1b'.
\]

With no streamwise forcing at harmonics `3` and `4`, their equations force
`a'=b'=0`, leaving `E2=C2*f'`.  The beta term cannot match this `z` profile
because `a` is then constant, but an external streamwise forcing at
`eta=2` could cancel it.  The ansatz's stress vanishes under the same
constraints.  Thus an internally closed `1+1=2` ansatz fails, while the
weaker calculation only reduces closure to a necessary external `eta=2`
forcing.  Allowing forced harmonics extends the chain.

## Next falsifiable gate

The remaining task is a joint estimate or counterexample for opposite-`xi`
quasimodes that controls both components of

\[
P_xN(r)=(\mathcal R_1,\mathcal R_q)
\]

relative to the full `Q_x` residual, while tracking the higher `y` harmonics
created by the streamwise equation.  The exact witness proves that such an
estimate cannot follow from the planar invariants or phase selection alone.

## Truth boundary

- The forced square identity, spectral constant, and Fourier witness are
  exact.
- The witness solves only the projected planar equation and is not a root.
- The two-harmonic leakage is an internally closed ansatz no-go and an
  external-forcing reduction.
- Estimate `(M)`, a quartic root bound, and root isolation remain open.
- No trajectory, continuation, global-regularity, Clay, or novelty claim is
  made.

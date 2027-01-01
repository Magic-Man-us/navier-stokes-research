# B256 horizontal-mean source provenance plan

## Purpose

B255 proves that the frozen `x`-independent streamwise equation has no
nonzero solution for the complete B234 planar profile. It also shows that the
B233 correction response, when interpreted as a total streamwise field,
leaves the exact residual `-beta Df`.

B256 asks the next necessary question: can the already constructed
nonzero-`x` packets or the state-dependent spectral value supply the missing
source?

The packet is deliberately analytic and finite. It does not run another
inverse solve.

## Exact x-average equation

Fix `s>3/2` and work with real mean-zero divergence-free fields in B214's
space `X=H^(s+2)_(sigma,0)(T3)`. Translate the vertical coordinate by `pi`,
so the B214/B217 base becomes `f=-cos(z)+cos(2z)`. This translation is
unitary, commutes with `L` and `N`, and preserves the `X` and `L2` norms and
the Rayleigh quotient. The planar field `q` is divergence-free in `(y,z)`.

Decompose a mean-zero velocity as

\[
v=G(y,z)e_1+q(y,z)+w(x,y,z),
\qquad
q=(0,V,Q),
\qquad
\Pi_xw=0.
\]

Put

\[
A_q=V\partial_y+Q\partial_z,
\qquad
D_0=-\Delta_{y,z}-\frac52,
\qquad
P_0=A_q+\beta D_0,
\]

and define the nonzero-`x` Reynolds source

\[
R_w=(\Pi_xN(w))_1=-\Pi_x(w\mathbin\cdot\nabla w_1).
\]

Mixed zero/nonzero-`x` terms vanish after `Pi_x`, and three-dimensional Leray
does not change the first component at `xi=0`. Therefore every stationary
state satisfies

\[
P_0G=R_w+\beta(\lambda(v)-5/2)G.
\]

For the B255 response `P_0G=beta D_0f`, full stationarity requires the exact
source-provenance identity

\[
R_w+\beta(\lambda(v)-5/2)G=\beta D_0f.
\]

B233 does not prove this identity.

## Reynolds-flux form and the zero-vertical-remainder boundary

Incompressibility gives

\[
R_w
=-\partial_y\Pi_x(w_1w_2)-\partial_z\Pi_x(w_1w_3).
\]

After averaging in `y`,

\[
\Pi_{x,y}R_w=-\partial_z\Pi_{x,y}(w_1w_3).
\]

At fixed `lambda=5/2`, matching B255's source requires

\[
\Pi_{x,y}R_w
=\frac{3\beta}{2}(\cos z+\cos2z).
\]

Equivalently, up to an arbitrary constant,

\[
\Pi_{x,y}(w_1w_3)
=-\frac{3\beta}{2}\sin z-\frac{3\beta}{4}\sin2z+C.
\]

If the entire nonzero-`x` remainder satisfies `w_3=0`, then its fully
horizontal-mean Reynolds source vanishes. Thus no such remainder, regardless
of finite or infinite horizontal support, can supply the required source at
fixed `lambda=5/2`. A future source must have nonzero vertical velocity and
the displayed streamwise/vertical flux correlation. This statement does not
apply when a zero-vertical packet is merely added to a remainder that already
has a vertical component, because cross products can change `w_1w_3`.

## Current packet support audit

The existing exact packet algebra gives:

- B218 seed: the `xi=0, eta=+-2` output is planar and its streamwise
  component is zero;
- conditional on B219's selection of a real periodic `xi=+-2, eta=0`
  correction, its horizontal-zero self-output is killed by Leray, and
  seed/correction outputs have `xi=+-1,+-3`; B219 did not prove that a global
  periodic correction exists;
- B220 compensator: its `xi=0` streamwise source has `eta=+-2`, while its
  B218 cross terms at `xi=0` have `eta=+-1,+-3`; its `(0,+-4)` output is
  planar;
- B219/B220 cross terms cannot have `xi=0` because their streamwise
  frequencies have magnitudes two and one.

Hence the B218+B220 packet, together with the conditional support ledger for
a selected B219 real periodic correction, satisfies

\[
\widehat R_w(0,0,m)=0
\qquad\text{for every vertical frequency }m.
\]

It cannot equal `beta D_0f`, whose full support is
`(xi,eta,m)=(0,0,+-1),(0,0,+-2)`.

## State-dependent spectral shift and residual floor

Use B217's exact B214-neighborhood estimate. If

\[
\|v-v_0\|_X\le\delta\le\frac1{10},
\]

then

\[
|\lambda(v)-5/2|
\le
\frac{3\delta+(7/2)\delta^2}{(1-\delta)^2}
\le\frac{67}{162}.
\]

Since `||f||_2=1`, the total streamwise coefficient obeys

\[
\|G\|_2\le1+\delta\le\frac{11}{10}.
\]

For a B233/B255 centered response and the B218+B220 packet plus this
conditional B219 support union, the complete streamwise residual is

\[
\mathcal R_{\rm str}
=-\beta D_0f+R_w+\beta(\lambda(v)-5/2)G.
\]

Its fully horizontal mean therefore satisfies the exact lower bound

\[
\|\Pi_{x,y}\mathcal R_{\rm str}\|_2
\ge
\left(\frac32-\frac{67}{162}\frac{11}{10}\right)|\beta|
=\frac{1693}{1620}|\beta|.
\]

At `beta=10^-8`, this is

\[
\frac{1693}{162000000000}>10^{-8}.
\]

Thus the dynamic spectral value is quantitatively too small to repair the
missing source in the B214 `1/10` ball when the Reynolds source has no fully
horizontal-mean component.

## Frozen gates

- exact projected equation and signs;
- exact conservative Reynolds-flux formula;
- required flux coefficients `3 i beta/4` at vertical frequency `+1` and
  `3 i beta/8` at `+2`;
- exact B218+B220 support census plus the conditional selected-support B219
  ledger, including conjugates;
- no `(xi,eta)=(0,0)` streamwise Reynolds output from that support union;
- Rayleigh shift cap `67/162`;
- streamwise norm cap `11/10`;
- spectral correction cap `737 beta/1620`;
- residual floor `1693 beta/1620 > 10^-8`;
- every full-root, trajectory, regularity, Clay, and novelty field false.

## Next gate

B257 should reverse the usual workflow. Instead of guessing another PDE
correction, first solve the exact flux-factorization problem for a real
divergence-free poloidal `w`:

\[
\Pi_{x,y}(w_1w_3)
=-\frac{3\beta}{2}\sin z-\frac{3\beta}{4}\sin2z+C.
\]

Then enumerate every other quadratic output of that candidate before asking
whether its linear and planar equations can close. Failure of a candidate is
an obstruction; success is only a source construction, not a stationary root.

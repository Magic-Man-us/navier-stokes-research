# B195 research record: periodic centered-transfer no-go

## Question

B194 found a Euclidean localized profile with centered transfer ratio above the
critical coefficient two, but left a precise gap: the two new moments

$$
Q_3=\langle Lu,L^2u\rangle,\qquad T=\langle L^2u,N\rangle
$$

had not been transferred to the finite-λ periodic B182 packet.  B195 asks
whether the image errors can be closed without losing the Euclidean margin.

## Outcome

Yes.  At every real concentration λ at least $10^7$, exact order-40
Gaussian image estimates put all five relevant moments $E,D,S,Q_3,T$ in a
common one-percent enclosure.  The resulting sign-preserving interval gives

$$
R_{\rm flux}/\nu>
25871698395126722996/1631989514019511665>15>2.
$$

The large margin also survives a coarse rational bound on the lower-order
remainder $E/(\nu^2\mathcal V)$.  Thus no fixed finite $C_1$ can make the
pointwise estimate

$$
\mathcal C\le(2-\varepsilon)\nu\mathcal V+C_1E/\nu
$$

valid on the whole localized periodic family when $0<\varepsilon<2$.

## Decisions that matter

- The nonlinear convention is $N=P(u\times\omega)$.  This is the sign used by
  the repository spectral operator.
- The $T$ image tail expands three image indices before fixing one.  A
  same-image polynomial for $W\times\omega$ would omit cross-image terms.
- The certificate uses the physical torus integral.  There is no hidden
  $(2\pi)^{-3}$ normalization in the Euclidean unfolding.
- The theorem is normalized as $R_{\rm flux}/\nu>15$.  For unit viscosity this
  reads $R_{\rm flux}>15$; for general viscosity the critical comparison is
  $R_{\rm flux}>2\nu$.
- The Euclidean polynomial arithmetic is reconstructed locally.  B182 and B194
  are byte-locked dependencies, not runtime imports.

## What failed as a route to a global theorem

This packet falsifies a natural statewise absorption inequality.  It does not
falsify a trajectory-only estimate: a solution may avoid these states, or a
signed time integral may exploit cancellation unavailable pointwise.  No NSE
trajectory or history is constructed or excluded here.

## Next falsifiable gate

The remaining high-value direction is a genuinely trajectory-dependent bound,
for example a signed time-integrated estimate for the centered transfer that
uses the NSE evolution rather than a universal inequality on arbitrary smooth
states.  Any such proposal must survive the B195 family pointwise and explain
where temporal cancellation enters.

Nothing here proves all-data continuation, blowup, regularity, or the Clay
problem.

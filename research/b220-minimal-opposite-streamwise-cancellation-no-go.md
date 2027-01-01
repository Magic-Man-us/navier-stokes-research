# B220 research record: minimal opposite-streamwise cancellation no-go

## Question

B218's quartic ledger leaves a streamwise `(xi,eta)=(0,2)` residual

\[
F_\varepsilon=f'(q^{\rm lin})_3e_1,
\qquad
\|F_\varepsilon\|_Y\asymp\delta^3.
\]

Its vertical zero mode is also of order `delta^3`, with the explicit B218
coefficient `12/275`. This record tests the smallest common-profile
toroidal packet that can return a streamwise `(0,2)` force.

## Exact minimal completion

Use

\[
a=(1,0),\quad e_a=(0,1,0),
\]

\[
b=(-1,2),\quad e_b=(-2,-1,0)/\sqrt5,
\]

\[
c=(1,2),\quad e_c=(-2,1,0)/\sqrt5,
\]

with coefficients `A,B,C`, one common normalized double-root profile, and
their conjugates. If `G_rho` is the square of that profile, exact
convolution gives

\[
(N_{raw})_{(0,2)}
=\frac{4i}{\sqrt5}G_\rho
[(AB+\bar AC)e_1+(AB-\bar AC)e_2].
\]

Thus the target can be made purely streamwise exactly. For example,
`A=a0>0` and `B=C=-ib0` give

\[
(N_{raw})_{(0,2)}
=\frac{8a_0b_0}{\sqrt5}G_\rho e_1.
\]

The purity condition is

\[
AB=\bar AC=:D.
\]

It forces the exact companions

\[
(N_{raw})_{(2,2)}=\frac{4i}{\sqrt5}ACG_\rho e_1,
\]

\[
(N_{raw})_{(2,-2)}=-\frac{4i}{\sqrt5}A\bar B G_\rho e_1.
\]

Both are nonzero and each has one half of the raw target amplitude. The
remaining positive outputs are

\[
(N_{raw})_{(2,0)}=-\frac{16i}{5}C\bar B G_\rho e_1,
\]

\[
(N_{raw})_{(0,4)}=\frac{8i}{5}BCG_\rho e_2,
\]

plus conjugates. No other pair in this mode set can cancel `(2,2)` or
`(2,-2)`. Leray preserves their nonzero high-frequency size.

The original B218 toroidal packet has odd horizontal `eta`, while every new
mode above has even `eta`. Its mixed outputs with this B220 packet therefore
have odd `eta` and cannot modify the target or these even-`eta` companions.
This parity sentence does not include B218's later `eta=2` kernel and planar
response fields.

## Fixed-mode mismatch

For a width-`rho` normalized profile,

\[
\widehat G_\rho(0)\asymp\rho^{2s+4},
\qquad
\|G_\rho\|_{H^s}\asymp\rho^{s+7/2}.
\]

Therefore

\[
\frac{|\widehat G_\rho(0)|}{\|G_\rho\|_{H^s}}
\asymp\rho^{s+1/2}\to0.
\]

This gives a sharp dichotomy. If the added target has `Y` size
`O(delta^3)`, its fixed coefficient is `o(delta^3)` and cannot cancel
B218's `12/275` mode. If its fixed coefficient is tuned to order
`delta^3`, its `Y` norm is

\[
\delta^3\rho^{-(s+1/2)}\gg\delta^3.
\]

The obstruction is profile-based, not a phase failure.

## Scaling consequences

Matching the fixed mode requires

\[
|D|\rho^{2s+4}\asymp\delta^3.
\]

With equal input sizes,

\[
|A|\asymp|B|\asymp|C|
\asymp\delta^{3/2}\rho^{-(s+2)},
\]

and each linearized input residual has scale

\[
\delta^{3/2}\rho^{2-s}.
\]

Taking `rho` fixed avoids the vanishing fixed-mode efficiency but restores
B217's fixed-support problem: the linear input residual is comparable to an
input of size at least `delta^(3/2)`, far above the desired `delta^3`
forcing.

## Verdict and next gate

This common-profile toroidal completion is a rigorous scoped no-go. It can
produce the required phase, but it cannot reproduce the global residual at
the correct `Y` scale and it necessarily creates same-order next-shell
companions.

The next falsifiable gate is a packet with genuinely independent vertical
profiles plus the smallest horizontal lines capable of cancelling both
`(2,2)` and `(2,-2)`. Its combined `(0,2)` output must have fixed-mode
efficiency of order one; more copies of one shrinking profile cannot work.

## Truth boundary

- The Fourier coefficients and companion-shell obstruction are exact for
  the displayed reality-completed toroidal mode set.
- The norm powers are fixed-profile localized asymptotics.
- Mixed interactions with B218, poloidal blocks, distinct profiles, and
  larger support are not excluded.
- This is not a stationary root, quartic theorem, branch, trajectory,
  global-regularity result, Clay claim, or novelty claim.

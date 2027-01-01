# B220 draft: minimal opposite-streamwise cancellation no-go

## Status and scope

**EXACT COMMON-PROFILE TOROIDAL ANSATZ NO-GO.** B218 leaves a streamwise
`(xi,eta)=(0,2)` residual of `Y` size `delta^3`. Its fixed vertical mode is
nonzero, with the coefficient `12/275` computed after Leray projection and
elliptic inversion. This note asks whether the smallest toroidal
opposite-streamwise completion can return a streamwise `(0,2)` force.

One asymmetric pair does return such a component, but it also returns a
planar component. Adding the reflected side block cancels that planar
component exactly. The same purity condition then forces nonzero
`(2,2)` and `(2,-2)` companions at one half of the raw target amplitude.
There is also an independent vertical-profile obstruction: a shrinking
double-root product cannot cancel B218's fixed vertical coefficient while
remaining of order `delta^3` in `Y`.

The conclusion is only for the displayed common-profile toroidal blocks.
Different vertical profiles, poloidal blocks, a larger horizontal support,
and a multistage correction chain remain open. No stationary root or
trajectory is constructed.

Work on the normalized `2pi`-periodic cube with

\[
f(z)=\cos z+\cos2z,
\qquad
v_0=f(z)e_1,
\qquad
\mathcal A=DN(v_0),
\]

\[
X=H^{s+2}_{\sigma,0},
\qquad
Y=H^s_{\sigma,0},
\qquad
\frac32<s\le3.
\tag{1}
\]

## 1. The residual to be cancelled

Let `F_epsilon e1` denote B218's uncancelled positive `(0,2)` streamwise
coefficient,

\[
F_\varepsilon=f'(q^{\rm lin})_3.
\tag{2}
\]

At the quartic ledger

\[
\beta=\delta^4,
\qquad
\varepsilon=\delta^{1/2},
\qquad
\mu=\delta^{(5-s)/2},
\tag{3}
\]

B218 gives

\[
\|F_\varepsilon e_1\|_Y\asymp\delta^3.
\tag{4}
\]

More importantly, its vertical zero mode is not an upper estimate. With
B218's normalization,

\[
\widehat F_\varepsilon(0)
=\frac{12}{275}\frac{\mu^2}{\beta}
m_\phi T_\varepsilon^2\varepsilon
+O\left(
\frac{\mu^2}{|\beta|}T_\varepsilon^2\varepsilon^3
\right),
\tag{5}
\]

so

\[
|\widehat F_\varepsilon(0)|\asymp\delta^3.
\tag{6}
\]

Any cancellation must therefore match both the phase and a fixed vertical
Fourier coefficient of order `delta^3`.

## 2. Smallest horizontal completion

Choose a nonzero real even `chi` in `C_c^infty((-1,1))` and put

\[
\chi_\rho(z)=\chi\left(\frac{z-\pi}{\rho}\right),
\qquad
S_\rho=\rho^{s+3/2},
\qquad
G_\rho=S_\rho^2\chi_\rho^2.
\tag{7}
\]

The three positive horizontal representatives are

\[
a=(1,0),
\qquad
b=(-1,2),
\qquad
c=(1,2),
\tag{8}
\]

with toroidal polarizations

\[
e_a=(0,1,0),
\qquad
e_b=\frac1{\sqrt5}(-2,-1,0),
\qquad
e_c=\frac1{\sqrt5}(-2,1,0).
\tag{9}
\]

Let their complex coefficients be

\[
w_a=A S_\rho\chi_\rho e_a,
\qquad
w_b=B S_\rho\chi_\rho e_b,
\qquad
w_c=C S_\rho\chi_\rho e_c,
\tag{10}
\]

and impose reality by `w_-k=conjugate(w_k)`. The parameters `A,B,C` are
actual `X` sizes up to fixed constants. Every block is divergence free and

\[
\|\mathcal A w_a\|_Y\asymp |A|\rho^4,
\quad
\|\mathcal A w_b\|_Y\asymp |B|\rho^4,
\quad
\|\mathcal A w_c\|_Y\asymp |C|\rho^4.
\tag{11}
\]

The single pair `(a,b)` is the smallest asymmetric opposite-streamwise
pair summing to `(0,2)`. The reflected block `c` is the smallest addition
that can remove its planar output, because `(-a)+c=(0,2)`.

## 3. Exact full convolution of the added packet

For two horizontal representatives `p,q`, the raw coefficient is

\[
-i\left[(w_p\mathbin\cdot q)w_q+(w_q\mathbin\cdot p)w_p\right].
\tag{12}
\]

Direct substitution of (8)--(10) gives the complete positive output list:

\[
\boxed{
(N_{\rm raw}(w))_{(0,2)}
=\frac{4i}{\sqrt5}G_\rho
\left[
(AB+\overline A C)e_1+(AB-\overline A C)e_2
\right].
}
\tag{13}
\]

The next-shell outputs are

\[
\boxed{
(N_{\rm raw}(w))_{(2,2)}
=\frac{4i}{\sqrt5}ACG_\rho e_1,
}
\tag{14}
\]

\[
\boxed{
(N_{\rm raw}(w))_{(2,-2)}
=-\frac{4i}{\sqrt5}A\overline B G_\rho e_1,
}
\tag{15}
\]

\[
(N_{\rm raw}(w))_{(2,0)}
=-\frac{16i}{5}C\overline B G_\rho e_1,
\tag{16}
\]

\[
(N_{\rm raw}(w))_{(0,4)}
=\frac{8i}{5}BCG_\rho e_2,
\tag{17}
\]

plus their conjugates. Self-interactions, opposite self-interactions, and
the zero mode vanish. Equations (13)--(17) are every output of the six
reality-completed modes in (8).

B218's original packet has horizontal `eta` equal to `+1` or `-1`, whereas
every new mode in (8) has even `eta`. Every mixed old--new output therefore
has odd `eta`. Such outputs can create additional equations, but they
cannot alter the even-`eta` target (13) or companions (14)--(17).

For example, taking `A=a_0>0` and `B=C=-ib_0` gives

\[
(N_{\rm raw}(w))_{(0,2)}
=\frac{8a_0b_0}{\sqrt5}G_\rho e_1,
\tag{18}
\]

so the desired phase and polarization are attainable exactly.

## 4. Pure target forces a same-order next shell

Because B218 already solves the planar `(0,2)` equation at a much smaller
scale, a new order-`delta^3` planar component would be another leading
failure. Requiring (13) to be purely streamwise gives

\[
AB=\overline A C=:D.
\tag{19}
\]

If the target is nonzero, then `A,B,C,D` are all nonzero. Equations
(14)--(15) cannot vanish. Moreover,

\[
|AC|=|A\overline B|=|D|,
\tag{20}
\]

whereas the streamwise coefficient in (13) is `2D`. Thus each of the raw
`(2,2)` and `(2,-2)` companions has exactly one half of the target
amplitude.

At vertical frequency `n`, Leray acts on their streamwise vector by

\[
P_{(2,\pm2,n)}e_1
=e_1-\frac{2}{8+n^2}(2,\pm2,n).
\tag{21}
\]

This multiplier is nonzero for every `n` and has order-one high-frequency
limit. Consequently the two companions have the same localized `Y` scale
as the target. No other pair in (8) contributes to `(2,2)` or `(2,-2)`, so
they cannot cancel inside this ansatz.

This is an exact algebraic next-shell no-go, independent of the choice of
`rho`, `chi`, or amplitudes.

## 5. Fixed-mode efficiency obstruction

There is a stronger obstruction when the added blocks are themselves
double-root quasimodes, so `rho` tends to zero. Localized rescaling gives

\[
\widehat G_\rho(0)
=m_\chi\rho^{2s+4},
\qquad
\|G_\rho\|_{H^s}\asymp\rho^{s+7/2},
\tag{22}
\]

where

\[
m_\chi=\frac1{2\pi}\int_{\mathbb R}\chi(t)^2\,dt>0.
\]

Hence the fixed-mode efficiency is

\[
\boxed{
\frac{|\widehat G_\rho(0)|}{\|G_\rho\|_{H^s}}
\asymp\rho^{s+1/2}\longrightarrow0.
}
\tag{23}
\]

Let `K_rho=D G_rho e1` be the streamwise target profile in (13), with fixed
nonzero constants suppressed. There are only two possibilities:

1. If `||K_rho||_Y=O(delta^3)`, then

   \[
   |\widehat K_\rho(0)|
   =O(\delta^3\rho^{s+1/2})
   =o(\delta^3),
   \tag{24}
   \]

   so it cannot cancel (6).

2. If its zero mode is tuned to cancel (6), then

   \[
   \|K_\rho\|_Y
   \asymp\delta^3\rho^{-(s+1/2)}
   \gg\delta^3,
   \tag{25}
   \]

   so its high vertical modes create a larger `(0,2)` residual.

The conclusion uses the nonzero `12/275` coefficient in B218, not only a
norm comparison. A compact critical-layer product cannot reproduce the
global elliptically generated residual at its natural `Y` scale.

## 6. Scaling ledger and the noncritical alternative

If one ignores the fixed-mode obstruction and merely tunes the new target
to have `Y` size `delta^3`, then

\[
|D|\rho^{s+7/2}\asymp\delta^3.
\tag{26}
\]

The unavoidable outputs (14)--(15) have the same `delta^3` scale. The
remaining products (16)--(17) depend on `|B|^2` and can be shifted by an
unequal amplitude split, but that cannot change (20).

If instead the zero mode is matched, then

\[
|D|\rho^{2s+4}\asymp\delta^3,
\tag{27}
\]

and all three target/companion profiles have the larger scale in (25). For
an equal split,

\[
|A|\asymp|B|\asymp|C|
\asymp\delta^{3/2}\rho^{-(s+2)},
\tag{28}
\]

while their individual linear residuals have scale

\[
\|\mathcal A w_k\|_Y
\asymp\delta^{3/2}\rho^{2-s}.
\tag{29}
\]

These linear equations are not closed by the displayed packet. Its
quadratic self-interaction has only even streamwise frequencies. No ambient
interaction is asserted to be perturbative for arbitrary `rho`; the exact
target and companion obstructions already close this scoped no-go.

Taking `rho` bounded away from zero avoids (23), but then (11) is comparable
to the new input amplitudes. Since a product of order `delta^3` requires at
least one input of size at least `delta^(3/2)`, its fixed-profile `A`
residual is much larger than the desired `delta^3` forcing. This is exactly
the fixed-support failure already exposed in B217.

## 7. Verdict and next falsifiable gate

The minimal toroidal completion can manufacture the correct streamwise
phase at `(0,2)`, but it cannot close the B218 failure:

- purity forces same-order `(2,2)` and `(2,-2)` companions;
- shrinking critical layers cannot match the nonzero fixed vertical mode
  without a larger high-frequency residual;
- noncritical profiles restore the fixed-support linear `A` obstruction.

The next falsifiable gate is to allow two genuinely independent vertical
profiles and the smallest extra horizontal lines that can also force
`(2,2)` and `(2,-2)`. One must solve the resulting finite horizontal
convolution equations while checking whether the combined `(0,2)` profile
has fixed-mode efficiency bounded away from zero. Merely adding more copies
of the same shrinking product cannot pass (23).

## Truth boundary

- Equations (13)--(21) are exact Fourier algebra for the displayed packet.
- Equations (22)--(29) are fixed-profile localized asymptotics.
- The no-go is restricted to the common-profile toroidal mode set (8) and
  its reality completion.
- Mixed outputs with the original B218 packet are not enumerated; horizontal
  parity proves that they have odd `eta` and cannot alter the displayed
  even-`eta` obstruction.
- Poloidal corrections, distinct vertical profiles, larger horizontal
  supports, and multistage cancellation remain open.
- No stationary root, branch, quartic theorem, trajectory,
  global-regularity, Clay, or novelty claim is made.

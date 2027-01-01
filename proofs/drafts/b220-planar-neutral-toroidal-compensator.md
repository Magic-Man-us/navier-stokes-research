# B220 draft: a planar-neutral toroidal streamwise compensator

## Status and scope

**EXACT HORIZONTAL ALGEBRA AND SCOPED FINITE-PACKET NO-GO.**  This note
addresses the leading streamwise `eta=2` failure in B218.  It proves that
there is no sign, phase, or real-conjugacy obstruction to cancelling that
failure while leaving the B218 planar `eta=2` response unchanged: three
horizontal toroidal representatives give an explicit compensator.

The same calculation also shows why this does not close the root equation.
The compensator necessarily creates diagonal `xi=+-2` leakage at one half
of the cancelled profile.  Its raw self-output also contains `eta=0` and
planar `eta=4` families, which survive Leray whenever `gamma^2` has nonzero
vertical modes.  Cross-interaction with the original B218 packet has odd
transverse support `eta=+-1,+-3`; the extreme shells are present when the
profiles overlap nontrivially.  In the common double-layer subclass, the
state-size and input-block residual requirements are asymptotically
incompatible with the quartic ledger.

This is not a general finite-support obstruction.  Poloidal coefficients,
different vertical profiles, extra same-block linear cancellations, or a
larger designed support are not classified here.  Nothing below is a
stationary root, branch, trajectory, regularity theorem, or Clay claim.

The frozen B218 proof used here has SHA-256 hash

```text
1b563e56ca3c136245d64573167f7ea62e1c2de2f5b1c2bab4ab00f3cfbbfeb6
```

## 1. The coefficient to be cancelled

Use the B218 notation

\[
 f(z)=\cos z+\cos2z,
 \qquad
 A=DN(f e_1),
 \qquad
 X=H^{s+2}_{\sigma,0},
 \qquad
 Y=H^s_{\sigma,0},
 \qquad s>\frac32.
\tag{1}
\]

Let `q_lin` be the phase-aligned planar `eta=2` response constructed there.
In the positive transverse representative, write the dominant uncancelled
streamwise profile as

\[
 \mathcal F_\varepsilon(z)e_1 e^{2iy}
 =\bigl(f'(z)q^{\rm lin}_3(z,y)e_1\bigr)_{\eta=2}.
\tag{2}
\]

The B218 orientation makes `F_epsilon` real.  Its vertical-zero coefficient
has the fixed leading term

\[
 \widehat{\mathcal F_\varepsilon}(0)
 =\frac{12}{275}\frac{\mu^2}{\beta}
 m_\phi T_\varepsilon^2\varepsilon
 +O\left(
 \frac{\mu^2}{|\beta|}T_\varepsilon^2\varepsilon^3
 \right),
\tag{3}
\]

up to the already fixed Fourier orientation sign.  The scalar stress uses
the different, nonzero combination

\[
 \frac32\frac8{25}-3\left(-\frac2{11}\right)
 =\frac{282}{275}.
\tag{4}
\]

The question is whether (2), or at least (3), can be cancelled without
changing the planar `eta=2` force that produced (4).

## 2. Exact three-representative compensator

Take the horizontal wavevectors

\[
 k_0=(1,0),
 \qquad
 k_-=(-1,2),
 \qquad
 k_+=(1,2),
\tag{5}
\]

and the unnormalised toroidal polarizations

\[
 E_0=(0,1,0),
 \qquad
 E_-=(-2,-1,0),
 \qquad
 E_+=(-2,1,0).
\tag{6}
\]

Each polarization is perpendicular to its wavevector.  For arbitrary real
smooth periodic profiles `alpha` and `gamma`, prescribe

\[
 c_{k_0}=\alpha E_0,
 \qquad
 c_{k_-}=-i\gamma E_-,
 \qquad
 c_{k_+}=-i\gamma E_+,
\tag{7}
\]

and impose

\[
 c_{-k}=\overline{c_k}.
\tag{8}
\]

Thus the physical field is real and divergence free.  Its vertical profiles
may depend on `z` arbitrarily because every coefficient has zero vertical
component.

For horizontal modes `p,q`, the coefficient before Leray is exactly

\[
 \widehat {N_{\rm raw}(c)}_{p+q}
 =-i\sum_{p+q=K}(c_p\mathbin\cdot q)c_q.
\tag{9}
\]

Direct substitution of (5)--(8) gives the complete nonzero positive-half
output table

| output `K` | exact raw coefficient |
|---|---|
| `(0,2)` | `8 alpha gamma e1` |
| `(2,2)` | `4 alpha gamma e1` |
| `(2,-2)` | `4 alpha gamma e1` |
| `(2,0)` | `-16 i gamma^2 e1` |
| `(0,4)` | `-8 i gamma^2 e2` |

with the negative representatives fixed by conjugacy.  There is no
horizontal-zero output and no other quadratic output.

The target is already solenoidal for every vertical frequency:

\[
 P_{(0,2,n)}e_1=e_1.
\tag{10}
\]

Consequently the pointwise choice

\[
 \boxed{8\alpha(z)\gamma(z)=-\mathcal F_\varepsilon(z)}
\tag{11}
\]

cancels the entire profile (2), not only its `n=0` coefficient.  For
example, one may take any nonzero real constant `alpha_0` and set

\[
 \alpha=\alpha_0,
 \qquad
 \gamma=-\frac{\mathcal F_\varepsilon}{8\alpha_0}.
\tag{12}
\]

There is therefore no algebraic sign, phase, or real-conjugacy obstruction
to this cancellation.

## 3. What is preserved and what is forced

Equation (10) and the first row of the table show that the compensator has
exactly zero planar `eta=2` output.  The original `q_lin` profile and hence
the coefficient `282/275` in (4) are unchanged at this quadratic forcing
order.  The compensator also has no `(0,0)` output, so it contributes no
direct scalar pairing with `g0`.

The price of (11) is exact.  The two diagonal outputs become

\[
 \boxed{
 \widehat {N_{\rm raw}(c)}_{(2,2)}
 =\widehat {N_{\rm raw}(c)}_{(2,-2)}
 =-\frac12\mathcal F_\varepsilon e_1.
 }
\tag{13}
\]

The remaining two positive representatives are

\[
 \widehat {N_{\rm raw}(c)}_{(2,0)}
 =-16i\gamma^2e_1,
 \qquad
 \widehat {N_{\rm raw}(c)}_{(0,4)}
 =-8i\gamma^2e_2.
\tag{14}
\]

Thus cancelling a nonzero target necessarily produces the diagonal
streamwise leakage.  The displayed `gamma^2` raw shells also occur, but their
projection depends on the vertical profile.

For reference, Leray acts on the positive representatives by

\[
 P_{(2,\pm2,n)}e_1
 =\left(
 \frac{n^2+4}{n^2+8},
 \frac{\mp4}{n^2+8},
 \frac{-2n}{n^2+8}
 \right),
\tag{15}
\]

\[
 P_{(2,0,n)}e_1
 =\left(
 \frac{n^2}{n^2+4},0,\frac{-2n}{n^2+4}
 \right),
\tag{16}
\]

\[
 P_{(0,4,n)}e_2
 =\left(
 0,\frac{n^2}{n^2+16},\frac{-4n}{n^2+16}
 \right).
\tag{17}
\]

The diagonal families in (13) survive for every vertical frequency.  The
two `gamma^2` families in (14) survive on every nonzero vertical mode, but
their `n=0` coefficients are killed.  In particular, a constant nonzero
`gamma` makes both projected families in (14) vanish, while a nonconstant
`gamma^2` generally leaves them nonzero.

## 4. Minimality inside the horizontal-toroidal class

Consider one arbitrary opposite-streamwise toroidal pair returning to
`eta=2`:

\[
 p=(1,m),
 \qquad
 q=(-1,2-m),
\tag{18}
\]

with polarizations

\[
 T_p=(-m,1,0),
 \qquad
 T_q=(m-2,-1,0).
\tag{19}
\]

If its two scalar coefficients are `a(z)` and `b(z)`, (9) gives

\[
 \boxed{
 \widehat {N_{\rm raw}}_{(0,2)}
 =-4iab\,(m-1,-1,0).
 }
\tag{20}
\]

The transverse component is nonzero whenever the streamwise output is
nonzero.  For a nonconstant product `ab`, its nonzero vertical modes survive
planar Leray.  Hence one such pair cannot be exactly planar neutral.

The construction (5)--(8) uses two returned contractions whose transverse
components have opposite signs.  They share the `k0` coefficient through
reality, so only three representatives and their conjugates are needed.
This proves minimality only in the stated horizontal-toroidal,
pointwise-planar-neutral class; it does not classify general poloidal
coefficients.

## 5. Complete cross-shell ledger with the B218 seed

Let

\[
 \sigma(z)=\mu T_\varepsilon\phi_\varepsilon(z).
\tag{21}
\]

Use the unnormalised B218 positive coefficients

\[
 r_{(1,1)}=\frac\sigma{\sqrt2}(-1,1,0),
 \qquad
 r_{(-1,1)}=\frac{i\sigma}{\sqrt2}(1,1,0),
\tag{22}
\]

and their conjugates.  The exact positive-half cross outputs
`B(r,c)=N(r+c)-N(r)-N(c)` are as follows; every displayed vector has third
component zero and carries the common factor `sigma/sqrt(2)`.

| output `K` | coefficient after removing `sigma/sqrt(2)` |
|---|---|
| `(0,1)` | `alpha(1+i, 2-2i) + gamma(3-3i, -2-2i)` |
| `(0,3)` | `gamma(3+3i, 6-6i)` |
| `(2,-3)` | `-i gamma e1` |
| `(2,-1)` | `(alpha+9 gamma)e1` |
| `(2,1)` | `i(alpha-9 gamma)e1` |
| `(2,3)` | `gamma e1` |

Their conjugates are the negative representatives.  Thus the full new
cross support is

\[
 \boxed{
 \{(0,\pm1),(0,\pm3),(\pm2,\pm1),(\pm2,\pm3)\}.
 }
\tag{23}
\]

No choice removes the extreme `eta=+-3` coefficients when
`sigma*gamma` is not identically zero.  These cross outputs contain neither
`(0,0)` nor `(0,+-2)`, so they do not change the leading scalar-stress
coefficient (4).

Interactions with the existing streamwise and planar `xi=0`, `eta=+-2`
fields lie in

\[
 \{(\pm1,0),(\pm1,\pm2),(\pm1,\pm4)\}.
\tag{24}
\]

Equations (13)--(14), (23), and (24) are the complete first-generation
horizontal support ledger relative to the B218 fields.

## 6. Scoped common-layer quartic no-go

The exact factorisation (12) uses a noncritical constant mode and is only an
algebraic compensator.  To test the most favorable quasimode version, put all
three coefficients in one double-critical layer of width `rho`:

\[
 \chi_\rho(z)
 =\rho^{s+3/2}\phi\left(\frac{z-\pi}{\rho}\right),
 \qquad
 \alpha=A\chi_\rho,
 \qquad
 \gamma=B\chi_\rho.
\tag{25}
\]

The constants `A,B` are comparable to the individual `X` sizes.  The
vertical-zero target coefficient is

\[
 8ABm_\phi\rho^{2s+4}.
\tag{26}
\]

On the B218 quartic ledger,

\[
 \tau=\delta,
 \qquad
 \beta=\delta^4,
 \qquad
 \varepsilon=\delta^{1/2},
 \qquad
 \mu=\delta^{(5-s)/2},
\tag{27}
\]

the coefficient (3) has size `delta^3`.  Cancelling it with (26) requires

\[
 \boxed{|AB|\asymp\frac{\delta^3}{\rho^{2s+4}}.}
\tag{28}
\]

If the compensator remains inside an `X` ball of size `C delta`, then
`max(|A|,|B|)<=C delta`, and (28) forces

\[
 \rho^{2s+4}\gtrsim\delta.
\tag{29}
\]

There is a separate input-block obstruction.  Each coefficient in (25) is
a fixed-horizontal-frequency toroidal double-root packet, so

\[
 \|Ac\|_Y
 \asymp\rho^4\max(|A|,|B|).
\tag{30}
\]

Within this finite ansatz, allow every other perturbation coefficient to
have total `X` size `O(delta)`, and even allow an independent quadratic
forcing of size `O(delta^2)` in the three input blocks.  The beta-elliptic
term is smaller.  A necessary input-block balance is therefore

\[
 \rho^4\max(|A|,|B|)\lesssim\delta^2.
\tag{31}
\]

But (28) implies

\[
 \max(|A|,|B|)
 \gtrsim\delta^{3/2}\rho^{-(s+2)}.
\tag{32}
\]

Combining (31)--(32) gives

\[
 \rho^{2-s}\lesssim\delta^{1/2}.
\tag{33}
\]

For `s>=2`, (33) is impossible as `delta` tends to zero because
`0<rho<1`.  For `3/2<s<2`, it requires

\[
 \rho\lesssim\delta^{1/(2(2-s))},
\tag{34}
\]

whereas (29) requires

\[
 \rho\gtrsim\delta^{1/(2s+4)}.
\tag{35}
\]

Since

\[
 \frac1{2(2-s)}>\frac1{2s+4}
 \qquad(s>0),
\]

(34)--(35) are incompatible for sufficiently small `delta`.  In
particular, choosing the original width `rho=epsilon=delta^(1/2)` makes

\[
 |AB|\asymp\delta^{1-s},
\tag{36}
\]

which already leaves every small state for `s>3/2`.

This is a no-go only for the common-layer finite compensator (25) with no
additional same-block linear cancellation.  It is not a global estimate on
all possible tails.

## Verdict and next gate

The coefficient `12/275` is not protected by a phase, sign, support, Leray,
or conjugacy invariant.  The explicit compensator (7), (11) cancels the
whole profile while preserving the `282/275` planar-stress channel at the
same quadratic order.

What blocks this smallest formal repair is closure, not the target algebra:

- diagonal `xi=+-2`, `eta=+-2` leakage is tied to the target with exact
  ratio `1/2`;
- nonconstant `gamma^2` can leave projected `xi=+-2`, `eta=0` and planar
  `eta=+-4` shells, while a constant `gamma` is a stated exception;
- interaction with the seed forces the odd shells (23) when the vertical
  profiles overlap;
- putting the packet into one double-critical layer cannot meet both the
  quartic state budget and its own input-block equation.

The next falsifiable gate is a larger, explicitly phase-coupled support that
cancels (13), (14), and the extreme shells in (23) while also providing
same-block cancellation of the three linearized residuals.  No such support
is constructed or excluded here.

## Truth boundary

- The real-conjugate construction, raw coefficients, Leray multipliers, and
  support tables are exact.
- Preservation of `282/275` is at the displayed quadratic forcing order; it
  is not a statement about all later induced corrections.
- The quartic incompatibility is restricted to the common-layer finite
  ansatz (25) with no extra same-block linear cancellation.
- General poloidal, multiscale, and infinite-support compensators remain
  open.
- No stationary root, quartic theorem or counterexample, branch, trajectory,
  regularity, Clay, or novelty claim is made.

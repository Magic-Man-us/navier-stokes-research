# B218 research record: an opposite-streamwise quartic threat

## Question

B217's explicit opposite-`xi` forcing closes the projected planar equation
but fails immediately because its fixed Fourier inputs are not quasimodes of
`DN(v0)`.  B218 replaces them by B211 double-root toroidal packets and asks
whether B216's square-residual suppression kills the returned forcing.

## Minimal packet

Let

\[
\phi_\varepsilon(z)=\phi((z-\pi)/\varepsilon),
\qquad
T_\varepsilon=\varepsilon^{s+3/2},
\]

with `phi` real, even, smooth, compactly supported, and nonzero.  Use

\[
k_+=(1,1),\quad e_+=(-1,1,0)/\sqrt2,
\]

\[
k_-=(-1,1),\quad e_-=(-1,-1,0)/\sqrt2,
\]

and complex coefficients

\[
u_{k_+}=T_\varepsilon\phi_\varepsilon e_+,
\qquad
u_{k_-}=-iT_\varepsilon\phi_\varepsilon e_-,
\]

plus their conjugates.  The relative `-i` phase makes the returned positive
`eta=2` force real.

Each packet has `X` norm comparable to one and

\[
\|DN(v_0)u_{k_\pm}\|_Y\asymp\varepsilon^4.
\]

For a physical amplitude `mu`, exact convolution gives only two positive
outputs and their conjugates:

\[
N_{raw}(r)_{(0,2)}
=2\mu^2T_\varepsilon^2\phi_\varepsilon^2e_2,
\]

\[
N_{raw}(r)_{(2,0)}
=2\mu^2T_\varepsilon^2\phi_\varepsilon^2e_1.
\]

Self and zero outputs vanish.  These vectors are before Leray.  At vertical
frequency `n`, the exact projections are

\[
P_{(0,2,n)}e_2
=\left(0,\frac{n^2}{4+n^2},-\frac{2n}{4+n^2}\right),
\]

\[
P_{(2,0,n)}e_1
=\left(\frac{n^2}{4+n^2},0,-\frac{2n}{4+n^2}\right).
\]

Thus `R1=0` on `xi=0`, while the desired planar force and unavoidable
`xi=2` leakage satisfy

\[
\|\mathcal R_q\|_Y
\asymp\|\mathcal L_2\|_Y
\asymp\mu^2\varepsilon^{s+7/2}.
\]

Their `L2` scale is `mu^2*epsilon^(2s+7/2)`.

## No B216 square suppression

The input residual is

\[
\|Ar\|_Y\asymp\mu\varepsilon^4.
\]

Consequently

\[
\frac{\|\mathcal R_q\|_Y}{\|Ar\|_Y^2}
\asymp\varepsilon^{s-9/2},
\]

which grows for `3/2<s<9/2`.  Each toroidal block has zero stress, so this
does not contradict B216.  It shows that B216's single-block stress factor
does not control the returned cross-block forcing.

## Projected scalar coefficient

Let

\[
q^{lin}=\beta^{-1}(L-5/2)^{-1}\mathcal R_q,
\qquad
\nu=\|q^{lin}\|_X.
\]

Then

\[
\nu\asymp\frac{\mu^2}{|\beta|}
\varepsilon^{s+7/2}.
\]

The low vertical Fourier coefficients of
`g_epsilon=T_epsilon^2*phi_epsilon^2` are

\[
\widehat g_\varepsilon(n)
=(-1)^nm_\phi T_\varepsilon^2\varepsilon+o(T_\varepsilon^2\varepsilon).
\]

After the exact Leray projection and elliptic inverse, the `q3` multipliers
at `n=1,2` are respectively `8/25` and `-2/11`, including the sign of the
centered Fourier coefficient.  Pairing with

\[
g_0'=\frac32\sin z-3\sin2z
\]

gives

\[
\frac32\frac8{25}-3\left(-\frac2{11}\right)
=\frac{282}{275}\ne0.
\]

For a phase-aligned kernel `h=tau*sin(2y)e1`, the scalar stress therefore
has the nonzero scale

\[
|\mathcal Q_0(h,q^{lin})|
\asymp\frac{\tau\mu^2}{|\beta|}\varepsilon^{2s+4}
\asymp\tau\nu\varepsilon^{s+1/2}.
\]

The coefficient uses the projected and inverted response; it is not an
unprojected shortcut.

## Quartic ledger

Grant scalar balance and choose

\[
\tau=\delta,
\qquad
\beta=\delta^4,
\qquad
\varepsilon=\delta^{1/2}.
\]

Then

\[
\mu=\delta^{(5-s)/2},
\qquad
\nu=\delta^{(11/2-s)/2}.
\]

These are actual `X` sizes: `mu=||r||X` for the physical tail and
`nu=||q_lin||X` for the induced planar response.

Both fit inside a state of size `delta` for

\[
\frac32<s\le3.
\]

The main powers are

| Quantity | Scale |
|---|---:|
| input `Ar` | `delta^((9-s)/2)` |
| returned planar force | `delta^((27/2-s)/2)` |
| `xi=2` leakage | `delta^((27/2-s)/2)` |
| planar `eta=4` self-interaction, nondegenerate profile | `delta^((27/2-s)/2)` |
| streamwise `eta=0,4` moving-shear output | `delta^((19/2-s)/2)` |
| phase-aligned streamwise `eta=2` residual | `delta^3` |
| scalar stress | `delta^4` |

## Why this is not a root

The packet fails five equations or closure steps.

1. The low vertical modes of `q3` leave
   `||f'*q3||Y~nu*epsilon^(s+1/2)=delta^3` in the streamwise `eta=2`
   equation.  This is a lower bound, not only a product estimate: in the
   same normalization used for the `282/275` stress coefficient, its
   vertical zero mode has the nonzero leading coefficient
   `-8/25-2*(-2/11)=12/275`.  The packet has exactly `R1=0`, the beta term
   is lower order, and the displayed `eta=2` kernel/planar product returns
   only `eta=0,4`.
2. No exact interaction is exhibited that cancels the original input
   residual `Ar`.  A smooth size-`delta` interaction merely has the same
   formal power.
3. The exact `xi=2` leakage needs a new poloidal correction.  Dividing its
   size by `epsilon^4` is only an optimistic power count, not an inverse
   theorem.
4. The planar response is not a Laplace eigenmode, so its Hamiltonian
   self-interaction produces `eta=4`.  The even-layer parity gives one power
   of cancellation: the odd low streamfunction vanishes to first order at
   the layer center.  The resulting low--high scale is
   `nu^2*epsilon^(s+5/2)`, comparable to the planar beta fundamental by
   `epsilon^2/delta=1` when the rescaled low--high Wronskian is nonzero.
   Without that profile nondegeneracy, the same expression remains an upper
   scaling and the exact Hamiltonian output is still nonzero.
5. The moving-shear product `q dot grad h` separately produces streamwise
   `eta=0,4` output of scale `tau*nu*epsilon^2`; its scalar low-mode
   projection is the smaller quartic stress, and it does not repair the
   missing `eta=2` equation.

For equal higher `eta`, the desired returned coefficient is
`4*eta/(1+eta^2)`, while the `xi=2` coefficient is
`4*eta^2/(1+eta^2)`.  High `eta` therefore weakens the desired force and
leaves the leakage unsuppressed.  The pair `eta=1` is the minimal and most
favorable member of this family.

## Next falsifiable gate

Add the smallest opposite-`xi` packet whose returned force supplies a
streamwise `eta=2` component at scale `delta^3`, then recompute its own
critical residual, `xi=2` leakage, and coupling to the existing planar
response.  The present calculation says exactly what that extension must
cancel; it does not say the extension exists.

## Truth boundary

- The packet support, phases, raw outputs, Leray multipliers, and scalar
  coefficient are exact.
- The displayed planar `eta=4` power is two-sided under the stated
  low--high nondegeneracy condition and is otherwise an upper scaling.
- The quartic ledger is a scoped scaling threat, not a root.
- B216 is not contradicted; its square factor is inapplicable here.
- No quartic theorem or counterexample, branch, continuation, trajectory,
  global-regularity, Clay, or novelty claim is made.

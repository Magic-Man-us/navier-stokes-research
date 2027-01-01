# B218 draft: opposite-streamwise critical packets and a quartic threat

## Status and scope

**EXACT PACKET ALGEBRA AND SCOPED SCALING THREAT.**  This note replaces the
fixed-frequency forcing witness in B217 by two double-critical-layer
toroidal quasimodes.  Their opposite streamwise frequencies generate a
phase-aligned `xi=0` planar mode while both linearized residuals tend to
zero.  The exact convolution also generates an unavoidable `xi=+-2`
leakage.

The desired cross-block forcing is not bounded by the square of the two
linearized residuals throughout the B213 range.  Thus B216's single-block
stress-square suppression does not apply to this mechanism.  Nevertheless,
the smallest packet is not a stationary root: its first projected failure
is the phase-aligned `xi=0`, `eta=2` streamwise equation, followed by its own
`Q_x` equations, the `xi=+-2` leakage, and the planar `eta=4` Hamiltonian
output.

The quartic ledger below is a falsifiable ansatz scaling, not a root or a
counterexample to a quartic theorem.

Work on the normalized `2pi`-periodic cube.  Put

\[
f(z)=\cos z+\cos2z,
\qquad
v_0=f(z)e_1,
\qquad
A=DN(v_0),
\]

\[
L=-\Delta,
\qquad
N(v)=-P((v\cdot\nabla)v),
\qquad
\lambda_0=\frac52,
\]

\[
g_0=(L-\lambda_0)v_0
=\frac32(\cos2z-\cos z)e_1.
\tag{1}
\]

Fix `s>3/2` and use

\[
X=H^{s+2}_{\sigma,0},
\qquad
Y=H^s_{\sigma,0}.
\tag{2}
\]

## 1. The minimal opposite-streamwise packet

Choose a nonzero even real function

\[
\phi\in C_c^\infty((-1,1))
\]

and, for sufficiently small `epsilon>0`, define periodically

\[
\phi_\varepsilon(z)
=\phi\left(\frac{z-\pi}{\varepsilon}\right),
\qquad
T_\varepsilon=\varepsilon^{s+3/2}.
\tag{3}
\]

The two horizontal wavevectors and toroidal polarizations are

\[
k_+=(1,1),
\qquad
e_+=\frac1{\sqrt2}(-1,1,0),
\]

\[
k_-=(-1,1),
\qquad
e_-=\frac1{\sqrt2}(-1,-1,0).
\tag{4}
\]

Define the complex positive representatives by

\[
u_{k_+}=T_\varepsilon\phi_\varepsilon e_+,
\qquad
u_{k_-}=-iT_\varepsilon\phi_\varepsilon e_-,
\tag{5}
\]

with dependence `exp(i(x+y))` and `exp(i(-x+y))`, respectively, and impose
reality by `u_{-k}=conjugate(u_k)`.  Both coefficients are perpendicular to
their horizontal wavevectors and have no vertical component, so the real
field `u_epsilon` is divergence free.

Localized Sobolev rescaling gives

\[
\|u_{k_+}\|_X+\|u_{k_-}\|_X\asymp1.
\tag{6}
\]

The relative phase `-i` in (5) is chosen so that the returned planar force
is real in the positive `eta=2` representative.  It is load-bearing only
for phase, not for any norm estimate.

## 2. Exact linearized residual

Since both packets are toroidal, `u_3=0`, and

\[
Au=-P(f\partial_xu)=-i\xi fu.
\tag{7}
\]

The vector in (7) is already divergence free.  At the double zero,

\[
f(\pi+z)=-\frac32z^2+O(z^4).
\tag{8}
\]

Therefore each normalized packet satisfies

\[
\boxed{
\|Au_{k_+}\|_Y
+\|Au_{k_-}\|_Y
\asymp\varepsilon^4.
}
\tag{9}
\]

If the physical tail is

\[
r=\mu u_\varepsilon,
\tag{10}
\]

then

\[
\|r\|_X\asymp\mu,
\qquad
\|Ar\|_Y\asymp\mu\varepsilon^4.
\tag{11}
\]

This is the B211 toroidal double-root quasimode, now placed in two different
horizontal blocks.

## 3. Exact convolution and every output

For horizontal representatives `p,q`, the coefficient before Leray is

\[
-i\left[(u_p\cdot q)u_q+(u_q\cdot p)u_p\right].
\tag{12}
\]

Using (4)--(5), direct substitution gives at

\[
k_++k_-=(0,2)
\]

the exact raw coefficient

\[
\boxed{
N_{\rm raw}(r)_{(0,2)}
=2\mu^2T_\varepsilon^2\phi_\varepsilon^2e_2.
}
\tag{13}
\]

At

\[
k_+-k_-=(2,0)
\]

the exact raw coefficient is

\[
\boxed{
N_{\rm raw}(r)_{(2,0)}
=2\mu^2T_\varepsilon^2\phi_\varepsilon^2e_1.
}
\tag{14}
\]

The conjugates give `(-0,-2)` and `(-2,0)`.  Self-interactions, conjugate
self-interactions, and the zero output vanish because each toroidal
polarization is perpendicular to its own wavevector.  Thus (13)--(14) and
their conjugates are the complete quadratic output list.

Equations (13)--(14) are raw vectors.  Leray does not leave them unchanged
because `phi_epsilon^2` contains vertical Fourier frequencies.  If `n` is
the vertical frequency, then exactly

\[
P_{(0,2,n)}e_2
=\left(
0,
\frac{n^2}{4+n^2},
-\frac{2n}{4+n^2}
\right),
\tag{15}
\]

\[
P_{(2,0,n)}e_1
=\left(
\frac{n^2}{4+n^2},
0,
-\frac{2n}{4+n^2}
\right).
\tag{16}
\]

In particular, the vertical mean `n=0` is killed, while high vertical
frequencies pass with a component of order one.  The `xi=0` output has
exactly zero streamwise component:

\[
\boxed{\mathcal R_1=0.}
\tag{17}
\]

Let `mathcal R_q` denote its projected planar part and `mathcal L_2` the
projected `xi=2` leakage.  Localized rescaling and (15)--(16) give

\[
\boxed{
\|\mathcal R_q\|_Y
\asymp
\|\mathcal L_2\|_Y
\asymp
\mu^2\varepsilon^{s+7/2},
}
\tag{18}
\]

\[
\boxed{
\|\mathcal R_q\|_2
\asymp
\|\mathcal L_2\|_2
\asymp
\mu^2\varepsilon^{2s+7/2}.
}
\tag{19}
\]

## 4. The B216 square factor does not control this convolution

Each individual packet has zero compensated stress because it is toroidal.
B216's phase-defect estimate for the stress of one block remains true but
does not apply to the cross-block output (13).

Indeed, (11) and (18) give

\[
\boxed{
\frac{\|\mathcal R_q\|_Y}{\|Ar\|_Y^2}
\asymp\varepsilon^{s-9/2}.
}
\tag{20}
\]

The quotient diverges for

\[
\frac32<s<\frac92.
\]

In the lower norm relevant to B217's forced pairing,

\[
\frac{\|\mathcal R_q\|_2}{\|Ar\|_Y^2}
\asymp\varepsilon^{2s-9/2},
\tag{21}
\]

whose threshold is `s=9/4`.  Neither ratio supplies a square suppression
uniformly on the full B213 range.

## 5. Phase-aligned planar response

Ignore the planar self-interaction for one step and solve the forced
fundamental equation at `lambda=lambda_0`:

\[
q^{\rm lin}
=\frac1\beta(L-\lambda_0)^{-1}\mathcal R_q.
\tag{22}
\]

On the `eta=2` block, `L-lambda_0` is uniformly elliptic because its Fourier
eigenvalues are `4+n^2-5/2`.  Put

\[
\nu=\|q^{\rm lin}\|_X.
\]

Equations (18) and (22) give

\[
\boxed{
\nu\asymp
\frac{\mu^2}{|\beta|}\varepsilon^{s+7/2}.
}
\tag{23}
\]

The vertical component in (15) is in `y` phase quadrature with its second
component.  The kernel permits either phase, so choose

\[
h=\tau\sin(2y)e_1.
\tag{24}
\]

This is phase aligned with the real vertical component of (22) and produces
nonzero scalar stress.

## 6. Exact low-mode coefficient of the scalar stress

The stress is controlled by low vertical Fourier coefficients rather than
by the high-frequency `Y` norm in (18).  This distinction is load-bearing.

Put

\[
g_\varepsilon=T_\varepsilon^2\phi_\varepsilon^2,
\qquad
m_\phi=\frac1{2\pi}\int_{\mathbb R}\phi(t)^2\,dt>0.
\tag{25}
\]

For every fixed integer `n`, evenness of `phi` gives

\[
\widehat g_\varepsilon(n)
=(-1)^nm_\phi T_\varepsilon^2\varepsilon
+O(T_\varepsilon^2\varepsilon^3).
\tag{26}
\]

Combining the raw coefficient `2` in (13), the vertical Leray multiplier in
(15), and the inverse in (22), the positive `eta=2` representative obeys

\[
\widehat q^{\rm lin}_3(2,n)
=-\frac{4\mu^2n}
{\beta(4+n^2)(4+n^2-5/2)}
\widehat g_\varepsilon(n).
\tag{27}
\]

At `n=1`, equations (26)--(27) give the leading coefficient

\[
\frac{8}{25}\frac{\mu^2}{\beta}
m_\phi T_\varepsilon^2\varepsilon,
\]

whereas at `n=2` they give

\[
-\frac{2}{11}\frac{\mu^2}{\beta}
m_\phi T_\varepsilon^2\varepsilon.
\]

Since

\[
g_0'=\frac32\sin z-3\sin2z,
\]

the exact leading combination selected by the normalized pairing with (24)
is, up to its fixed orientation sign,

\[
\boxed{
\frac32\frac8{25}
-3\left(-\frac2{11}\right)
=\frac{12}{25}+\frac6{11}
=\frac{282}{275}\ne0.
}
\tag{28}
\]

Thus the projected and inverted profile, not the raw vector, gives

\[
\boxed{
|\mathcal Q_0(h,q^{\rm lin})|
\asymp
\frac{\tau\mu^2}{|\beta|}
\varepsilon^{2s+4}.
}
\tag{29}
\]

The omitted fixed factor is the normalized `y` Parseval factor times `4/9`
from the definition of `mathcal Q`.  Equation (28) proves that it is not
zero.  Continuity preserves nonvanishing for `lambda` sufficiently close to
`5/2`.

Equivalently, using (23),

\[
|\mathcal Q_0(h,q^{\rm lin})|
\asymp\tau\nu\varepsilon^{s+1/2}.
\tag{30}
\]

## 7. The two new `xi=0` failures

The response (22) does not solve the full `xi=0` equations.

First, the base shear acts on its vertical component.  This term has a
nonzero fixed vertical Fourier coefficient, rather than merely an upper
bound at the claimed scale.  With the same orientation and Fourier
normalization as (28), its vertical zero mode contains the leading
combination

\[
-\frac8{25}-2\left(-\frac2{11}\right)
=-\frac8{25}+\frac4{11}
=\frac{12}{275}\ne0.
\]

Indeed, the weights `-1,-2` are the two sine coefficients of
`f'=-sin z-2sin 2z`, while `8/25,-2/11` are the projected and inverted
coefficients from (27).  Consequently, up to the fixed nonzero Fourier
normalization factor,

\[
\widehat{(f'q^{\rm lin}_3)}(2,0)
=\frac{12}{275}\frac{\mu^2}{\beta}
m_\phi T_\varepsilon^2\varepsilon
+O\!\left(\frac{\mu^2}{|\beta|}
T_\varepsilon^2\varepsilon^3\right).
\]

For completeness, the remaining vertical coefficients do not produce a
larger scale on the quartic-ledger range `3/2<s<=3`.  In the intermediate
range the two centered
Fourier differences from `f'(pi)=0` improve the `n^{-3}` multiplier in
(27) to `n^{-4}`; the layer range gains the physical factor
`|f'(pi+epsilon t)|=O(epsilon)`.  A fixed/medium/layer split therefore gives
the matching upper bound.  Thus

\[
\boxed{
\|f'q^{\rm lin}_3e_1\|_Y
\asymp\nu\varepsilon^{s+1/2}.
}
\tag{31}
\]

This lies in the phase-aligned streamwise `eta=2` equation.  The packet
forcing has `mathcal R_1=0` by (17).  Moreover, the product of the `eta=2`
fields `h` and `q_lin` has only `eta=0` and `eta=4`, not `eta=2`.
Therefore (31) is an uncancelled fundamental unless another external pair
is added specifically to generate `mathcal R_(1,2)`.

Second, the planar self-interaction generates `eta=4`.  In streamfunction
form, write

\[
q^{\rm lin}=(\partial_z\psi,-\partial_y\psi),
\qquad
\psi=\Psi(z)\cos2y,
\]

and put

\[
\Omega=(-\partial_z^2+4)\Psi.
\]

The vorticity nonlinearity is proportional to

\[
(\Psi'\Omega-\Psi\Omega')\sin4y.
\tag{32}
\]

It vanishes only if `Omega` is proportional to `Psi` on every nonzero
interval, which would make the profile a single vertical Laplace
eigenfunction.  The localized forcing (25) has infinitely many vertical
modes, so the response (22) is not such an eigenfunction.  Its low modes
from (26) interact with its layer modes `|n| comparable to epsilon^(-1)`.
The even bump makes the induced streamfunction odd about `z=pi`, so its low
part vanishes to first order at the layer center.  More explicitly, the
low streamfunction has global amplitude
`nu*epsilon^(s+1/2)` but amplitude
`nu*epsilon^(s+3/2)` on the layer, while its derivative has amplitude
`nu*epsilon^(s+1/2)`.  The layer vorticity has amplitude
`nu*epsilon^(s+1/2)` and derivative amplitude
`nu*epsilon^(s-1/2)`.  Hence the low--high Wronskian in (32) has amplitude
`nu^2*epsilon^(2s+1)`.  Inverting one curl derivative and taking the
localized `H^s` norm yields `nu^2*epsilon^(s+5/2)`.  The low--low and
high--high pieces are smaller.  Here nondegenerate means that this rescaled
low--high Wronskian is not identically zero.  Equation (32) proves that the
full output is nonzero; the lower asymptotic in (33) uses this additional
profile condition.  For such a fixed profile this gives

\[
\boxed{
\|N_2(q^{\rm lin})\|_Y
\asymp\nu^2\varepsilon^{s+5/2}.
}
\tag{33}
\]

Equation (33) is an `eta=4` leakage and requires a further planar mode or a
new forcing pair.

There is also a streamwise `eta=0,4` output from
`q_lin dot grad h`.  Its layer part has scale

\[
\boxed{
\|q^{\rm lin}\cdot\nabla h\|_Y
\asymp\tau\nu\varepsilon^2,
}
\tag{33a}
\]

while its low-mode scalar projection is the smaller stress (30).  This
output does not repair the missing `eta=2` equation.

## 8. Quartic-compatible parameter ledger

Let `delta` be the target state distance and grant the scalar balance

\[
|\beta|\asymp|\mathcal Q_0(h,q^{\rm lin})|.
\]

Equations (29)--(30) then require

\[
\boxed{
\beta^2\asymp\tau\mu^2\varepsilon^{2s+4}.
}
\tag{34}
\]

Test quartic scaling by taking

\[
\tau=\delta,
\qquad
\beta=\delta^4,
\qquad
\varepsilon=\delta^{1/2}.
\tag{35}
\]

Equations (23) and (34) fix

\[
\boxed{
\mu=\delta^{(5-s)/2},
\qquad
\nu=\delta^{(11/2-s)/2}.
}
\tag{36}
\]

Here `mu` is the actual `X` size of the physical tail `r`, while `nu` is
the actual `X` size of the induced planar response; neither is the amplitude
of an already normalized combined state.

Both packet sizes are no larger than `delta` provided

\[
\boxed{\frac32<s\le3.}
\tag{37}
\]

The upper endpoint comes from `mu<=delta`; the constraint on `nu` alone
would allow `s<=7/2`.  More generally, `mu<=delta` and the requirement that
a smooth size-`delta` interaction can reach the packet residual give

\[
\varepsilon^{2s+4}\gtrsim\delta^5,
\qquad
\varepsilon^2\lesssim\delta,
\]

which are compatible exactly when `s<=3` within this ansatz.

The complete quartic power ledger is

\[
\begin{array}{c|c}
\text{quantity}&\text{scale}\\ \hline
\|r\|_X&\delta^{(5-s)/2}\\
\|q^{\rm lin}\|_X&\delta^{(11/2-s)/2}\\
\|Ar\|_Y&\delta^{(9-s)/2}\\
\|\mathcal R_q\|_Y,
\ \|\mathcal L_2\|_Y
&\delta^{(27/2-s)/2}\\
\|N_2(q^{\rm lin})\|_Y\quad\text{(nondegenerate profile)}
&\delta^{(27/2-s)/2}\\
\|q^{\rm lin}\cdot\nabla h\|_Y
&\delta^{(19/2-s)/2}\\
\|f'q^{\rm lin}_3\|_Y&\delta^3\\
|\mathcal Q_0|&\delta^4.
\end{array}
\tag{38}
\]

Under the nondegeneracy condition in Section 7, the planar self-interaction
is comparable to its forced fundamental:

\[
\frac{\|N_2(q^{\rm lin})\|_Y}
{|\beta|\|q^{\rm lin}\|_X}
\asymp\frac{\varepsilon^2}{\delta}
=1.
\tag{39}
\]

It therefore needs a new `eta=4` forcing or correction at the same power as
the returned planar fundamental.  The streamwise fundamental (31), of size
`delta^3`, is nevertheless the largest missing equation in absolute norm.

## 9. The `Q_x` equations and optimistic correction size

No exact cancellation of the original packet residual (11) has been
constructed.  Under (35)--(37), it is

\[
\|Ar\|_Y=\delta^{(9-s)/2}.
\tag{40}
\]

A smooth size-`delta` interaction with the packet has the same formal scale

\[
\delta\mu\varepsilon^2
=\delta^{(9-s)/2},
\tag{41}
\]

because multiplication by a smooth coefficient loses the two derivatives
between `X` and `Y`.  Equation (41) is scale compatibility only; no profile
or phase cancellation of (40) is proved.

The unavoidable `xi=+-2` leakage has the scale in (38).  Optimistically
dividing by another toroidal critical ratio `epsilon^4` would require a
correction of `X` size

\[
\delta^{(19/2-s)/2},
\tag{42}
\]

which is smaller than `delta` on (37).  The leakage is poloidal after (16),
however, so (42) is not an inversion theorem.  It is only the most favorable
power count.

## 10. Higher equal-eta pairs are worse

For completeness, take

\[
k_+=(1,\eta),
\qquad
k_-=(-1,\eta),
\qquad
\kappa^2=1+\eta^2,
\]

with their toroidal polarizations and the same relative phase.  Before
Leray, the exact returned coefficients are

\[
N_{\rm raw}(r)_{(0,2\eta)}
=\frac{4\eta}{1+\eta^2}\mu^2T^2\phi_\varepsilon^2e_2,
\tag{43}
\]

\[
N_{\rm raw}(r)_{(2,0)}
=\frac{4\eta^2}{1+\eta^2}\mu^2T^2\phi_\varepsilon^2e_1.
\tag{44}
\]

Thus the desired planar coefficient decays like `1/eta`, while the
`xi=2` leakage approaches a nonzero constant.  Horizontal Sobolev weights
and the Leray projection at output `eta=2eta` only worsen that ratio.
Consequently `eta=1` is the smallest and most favorable member of this
equal-eta toroidal family.

## 11. Verdict and next gate

The opposite-streamwise critical packet is a genuine improvement over
B217's fixed-frequency witness:

- both input `A` residuals tend to zero like `epsilon^4`;
- the phase-aligned planar forcing and its `xi=2` companion are computed
  exactly;
- the scalar stress coefficient is explicitly nonzero after Leray and
  elliptic inversion;
- a quartic-compatible state ledger exists for `3/2<s<=3`.

It still does not solve even the first returned streamwise equation.  The
next falsifiable gate is to add the smallest opposite-`xi` pair whose
`P_xN` has a streamwise `eta=2` component of size `delta^3`, while preserving
the planar forcing, and then test whether its own `A` residual and `xi=2`
leakage can close.  Any such extension must also carry the smaller planar
`eta=4` correction.

## Truth boundary

- Equations (9), (13)--(21), and (25)--(28) are exact packet identities or
  fixed-profile asymptotics.
- Equation (33) is an upper scaling for every even bump and a two-sided
  scaling under the explicit low--high nondegeneracy condition stated
  before it.
- The quartic ledger is a compatible power count, not a root construction.
- B216's square suppression is not disproved as stated; it is inapplicable
  to this cross-block forcing.
- No estimate `(M)`, quartic theorem, or counterexample to one is proved.
- No stationary root, branch, continuation, trajectory, global-regularity,
  Clay, or novelty claim is made.

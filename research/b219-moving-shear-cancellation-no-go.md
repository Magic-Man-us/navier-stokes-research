# B219 research record: moving shear cannot close the B218 input residual

## Question

B218's opposite-streamwise double-root packets have

\[
\|Ar\|_Y\asymp\mu\varepsilon^4.
\]

At the quartic ledger (\varepsilon^2=\delta), a smooth actual
size-(\delta) interaction has the same formal power. This record tests
whether a horizontal-average shear can cancel the residual profile rather
than merely match its norm.

## Exact pair calculation

Retain B218's representatives

\[
p=(1,1),\quad e_+=(-1,1,0)/\sqrt2,
\]

\[
q=(-1,1),\quad e_-=(-1,-1,0)/\sqrt2,
\]

\[
r_p=\mu T_\varepsilon\phi_\varepsilon e_+,
\qquad
r_q=-i\mu T_\varepsilon\phi_\varepsilon e_-.
\]

Let the actual low-mode perturbation be

\[
a_\delta=\delta(U(z),G(z),0),
\qquad
\|(U,G,0)\|_X\le C.
\]

Because the packets are toroidal, Leray introduces no correction and the
two exact residual coefficients are

\[
(A+\delta B)_p
=-i\mu T_\varepsilon\phi_\varepsilon
[f+\delta(U+G)]e_+,
\]

\[
(A+\delta B)_q
=\mu T_\varepsilon\phi_\varepsilon
[f+\delta(U-G)]e_-.
\]

Thus simultaneous cancellation on their common support forces

\[
\boxed{G=0,\qquad U=-f/\delta.}
\]

The B218 relative phase affects the returned nonlinear forcing but cannot
alter these scalar compatibility conditions. There is no hidden profile
ODE: (r_3=0), so derivatives of (U,G) do not enter the interaction.

## Why the exact multiplier is not small

Near (z=\pi),

\[
f(\pi+x)=-\frac32x^2+\frac58x^4+O(x^6).
\]

Exact cancellation requires, wherever the packet is active,

\[
U^{(j)}=-f^{(j)}/\delta,
\qquad G^{(j)}=0.
\]

In particular, for a centered packet,

\[
U(\pi)=U'(\pi)=0,qquad U''(\pi)=3/\delta,
\]

\[
U'''(\pi)=0,qquad U''''(\pi)=-15/\delta.
\]

A local cutoff realization has

\[
\|U\|_{H^{s+2}}\gtrsim\varepsilon^{-s-3/2},
\qquad
\|\delta U\|_{H^{s+2}}
\gtrsim\varepsilon^{1/2-s}\to\infty.
\]

The global choice (U=-f/\delta) has actual contribution
(\delta U=-f): it removes the base shear at order one rather than making a
size-(\delta) correction.

## Positive remainder for bounded shears

For (z=\pi+\varepsilon x), (\delta=\varepsilon^2), a uniformly bounded
normalized shear is locally constant to leading order. If

\[
I_j=\int x^j\phi(x)^2\,dx,
\qquad j=0,2,4,
\]

then minimization over its two leading constants gives

\[
\min_{u,g}\int\phi^2
\left[
(-3x^2/2+u+g)^2+(-3x^2/2+u-g)^2
\right]dx
\]

\[
=\boxed{
\frac92\left(I_4-\frac{I_2^2}{I_0}\right)>0.
}
\]

Consequently

\[
\|(A+\delta B)r\|_Y
\ge c_{\phi,s,C}\mu\varepsilon^4.
\]

The powers match, but the profiles do not.

## Outputs and quartic ledger

The shear interaction preserves the input horizontal blocks and
(N(U,G,0)=0), so it generates no new horizontal wavevector. B218's packet
self-interaction remains

\[
N_{raw}(r)_{(0,2)}
=2\mu^2T_\varepsilon^2\phi_\varepsilon^2e_2,
\]

\[
N_{raw}(r)_{(2,0)}
=2\mu^2T_\varepsilon^2\phi_\varepsilon^2e_1,
\]

plus conjugates. After Leray these are the desired planar forcing and the
unavoidable (\xi=2) leakage, with

\[
\|\mathcal R_q\|_Y
\asymp\|\mathcal L_2\|_Y
\asymp\mu^2\varepsilon^{s+7/2}.
\]

For

\[
\varepsilon=\delta^{1/2},qquad
\beta=\delta^4,qquad
\mu=\delta^{(5-s)/2},qquad
\frac32<s\le3,
\]

the main scales are

| Quantity | Scale |
|---|---:|
| (Ar) | (\delta^{(9-s)/2}) |
| smooth (\delta B(\alpha,r)) | (\delta^{(9-s)/2}) |
| beta term on (r) | (\delta^{(13-s)/2}) |
| planar force and (\xi=2) leakage in (Y) | (\delta^{(27/2-s)/2}) |
| those outputs in (L^2) | (\delta^{27/4}) |

The beta term is smaller than the leading residual by (\delta^2); the
quadratic outputs are smaller by (\delta^{9/4}). Only the smooth shear
interaction reaches the required formal power, and its positive profile
remainder prevents cancellation.

## Truth boundary

- This is a no-go for one explicit B218 pair and the horizontal-average
  shear ansatz only.
- No general (Q_x) coercivity or inverse estimate is proved.
- Non-toroidal correctors, extra horizontal blocks, and multistage
  cancellations remain open.
- The returned planar force and (\xi=2) leakage are unsolved equations.
- No root, branch, quartic theorem, trajectory, global-regularity, Clay, or
  novelty claim is made.

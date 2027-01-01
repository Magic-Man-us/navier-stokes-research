# B226 research record: eta-four kernel rescue has a fourth-order resonance

## Question

B225's smooth planar `eta=3` correction creates an `eta=5` streamwise
source.  Can the existing planar `eta=1` coefficient `W` and a new
streamwise `eta=4` kernel coefficient `H4` cancel it?

## Exact local equation

With

\[
 Q_3=-WR,
 \qquad
 R=1-2q^2/B^2,
\]

the cancellation equation is

\[
 WH_4'-4W'H_4=\frac{2h}{3}Q_3'.
\]

At a simple zero of `W`, use `w=W` as local coordinate.  Then

\[
 wH_{4,w}-4H_4=-\frac{2h}{3}(R+wR_w).
\]

For `R=sum r_n w^n` and `H4=sum c_n w^n`,

\[
 (n-4)c_n=-\frac{2h}{3}(n+1)r_n.
\]

Thus smooth solvability requires `r4=0`.  If it fails, every local solution
contains

\[
 -\frac{10h}{3}r_4w^4\log|w|.
\]

## Invariant coefficient and scaling

With `D_W=(W')^(-1)d/dz`,

\[
 r_4=-\frac1{12B^2}[D_W^4(q^2)]_{W=0}
\]

or

\[
 r_4=-\frac1{6B^2}
 (q q_{wwww}+4q_wq_{www}+3q_{ww}^2)_{w=0}.
\]

If `sigma=cos(theta(z0))` and `y=sigma W/B`, then

\[
 r_4=-\frac1{12B^6}[\partial_y^4(q^2)]_{y=0}.
\]

The sign of `sigma` disappears at fourth order; for a fixed normalized
phase/profile, `r4` scales as `B^(-6)`.

## Sharp regularity boundary

A cutoff `w^4 log|w|` belongs to `H^t` exactly for `t<9/2`.  Since
`X=H^(s+2)`, nonzero `r4` excludes this rescue only for `s>=5/2`.  For
`3/2<s<5/2`, the logarithmic profile remains in `X`.  This is the
load-bearing scope boundary.

## Point-layer reconnaissance

Using the B225 closed form and `AB=3/550`, floating evaluation finds

```text
theta0=+pi/4: x0=0.22810110266147104,
               r4(B=1)=+0.0024786048474566393;
theta0=-pi/4: x0=0.34872505512314933,
               r4(B=1)=+0.00024513616712931084.
```

Both phase zeros are numerically simple.  No interval enclosure is supplied,
so neither sign is theorem evidence and no finite-width persistence is
claimed.

## Boundaries

For constant `R=R0`, the exact smooth solution

\[
 H_4=hR_0/6+C W^4
\]

shows there is no universal resonance obstruction.

The new `H4` also creates `eta=3` through `Q1` and `eta=2,6` through the
existing planar `eta=2` channel.  These equations are not closed.

A planar `Q5` has a planar `beta(L-lambda)Q5` term, which does not enter the
streamwise `eta=5` equation; beta alone does not regularize the minimal
`Q5/H4` obstruction.  A new streamwise `H5` beta term or other nonlinear
`eta=5` sources can change the equation and remain open.

This is an exact local resonance theorem plus numerical reconnaissance, not
a stationary root, quartic theorem, branch, trajectory, regularity result,
Clay claim, or finite/infinite closure no-go.

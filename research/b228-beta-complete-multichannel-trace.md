# B228 research record: beta completion regularizes the local eta-five resonance

## Question

B226 found a fourth-order resonance when `Q3=-WR` and a streamwise `H4`
alone cancel the `eta=5` source.  What changes after restoring the omitted
streamwise beta term `beta(-d_z^2+25-lambda)H5`, and what is the first exact
trace condition when the new `eta=3,6` outputs are imposed simultaneously?

## Scalar beta completion

With `K=H4`, `J=H5`, and `D5=-d_z^2+25-lambda`, the exact equation is

\[
 WK'-4W'K-\frac{2h}{3}Q_3'+\beta D_5J=0.
\]

Setting `K=0` gives the unique smooth periodic solution

\[
 J=\frac{2h}{3\beta}D_5^{-1}Q_3'
\]

when `beta!=0` and `lambda<25`.  The two-sided multiplier estimate is

\[
 \|J\|_{H^{s+2}}\asymp\frac{|h|}{|\beta|}\|Q_3'\|_{H^s}.
\]

For a fixed normalized B225 profile,

\[
 \frac{Q_3'}B=-S'+2t(S\bar q^2)',\qquad t\ge0.
\]

The two derivative profiles are linearly independent.  Their positive Gram
determinant gives `||Q3'||>=kappa B` uniformly over the amplitude split.
With `h~delta`, `beta~delta^4`, and `B>=c delta^2`, the direct solve has
`H^(s+2)` norm at least `c delta^(-1)`.  It is not a small-state escape.

## Cutoff escape

The direct solve is wasteful.  At a simple zero `z0`, put

\[
 \sigma=\cos\vartheta(z_0),
 \qquad
 y=\frac{\sigma W}{B}.
\]

This is a normalized local coordinate with `y'=vartheta'!=0`, and division
of the scalar equation by `W'=sigma B y'` gives the exact resonant operator
`y partial_y-4`.  If

\[
 \widetilde r_4=B^4r_4,
 \qquad
 c_y=-\frac{10h}{3}\widetilde r_4,
\]

where `tilde_r4=(1/4!) partial_y^4 R(0)=B^4 r4`.  The smooth
integrating-factor decomposition is a smooth coefficient plus the complete
nonsmooth term `c_y y^4 log|y|`; no analytic expansion is assumed.  Choose
an even smooth cutoff `chi` which is zero on `[-1,1]` and one outside
`[-2,2]`, and replace `log|y|` by

\[
 \chi(y/\ell)\log|y|+(1-\chi(y/\ell))\log\ell.
\]

The new `H4` is smooth.  Its defect in the divided equation is supported at
width `O(ell)`, has amplitude `O(c_y ell^4)`, and obeys

\[
 \|d_\ell\circ y\|_{H^s_z}\lesssim |c_y|\ell^{9/2-s}.
\]

Returning to the original equation multiplies the defect by
`W'=sigma B y'`.  The exact elliptic correction is therefore

\[
 H5=-\beta^{-1}D_5^{-1}\left(W'(d_\ell\circ y)\right),
\]

and has norm at most `CB|c_y| beta^(-1) ell^(9/2-s)`.  Composition by the
fixed normalized diffeomorphism preserves the Sobolev exponents.

Writing `q=q_low bar q` gives the exact normalized coefficient

\[
 \widetilde r_4=-\frac{q_{low}^2}{12B^2}
 \partial_y^4(\bar q^2),
 \qquad
 c_y=\frac{5h q_{low}^2}{18B^2}\partial_y^4(\bar q^2)
\]

at the zero.  The fourth derivative removes the orientation sign.  The B218
ledger has

\[
 q_{low}\sim\nu\varepsilon^{s+1/2}=\delta^3,
\]

so `|c_y|<=C delta^3`.  With `ell=sqrt(beta)~delta^2`, the `H4` cost for
`5/2<s<=3` is bounded by

\[
 C\delta^{8-2s},
\]

while the `H5` cost has the additional factor `B` and is no larger when
`B<=1`.  This follows because `Q1=B sin(vartheta)` is in the `O(delta)`
state ball and the fixed winding family has a uniform positive `L2` norm,
so in fact `B<=C delta<1`.  Thus the joint safe upper bound is still at most
`C delta^2`.  Below `s=5/2`, `H4=O(delta^3)` and `H5` is smaller.  At the
endpoint, `H4=O(delta^3 sqrt(log(1/delta)))` and `H5=O(B delta^3)`.

These are construction upper bounds.  After a smooth extension of the
localized defect, they solve the scalar `eta=5` equation exactly on the
chosen local chart only.  They do not construct a periodic `H4` across all
zeros of `W` or settle global monodromy.

## Smooth-root boundary

The isolated profile `y^4 log|y|` belongs to `H^(s+2)` for `s<5/2`, but a
nonzero-beta exact root in `H^(s+2)`, `s>3/2`, bootstraps elliptically to
`C-infinity`.  The raw logarithm is therefore not a root-level escape in the
low window.  The smooth cutoff plus `H5` is the relevant local mechanism.

## Simultaneous eta-three, eta-five, eta-six trace

Imposing the adjacent equations without adding `H3` or `H6` gives

\[
 WK'+4W'K+qJ'+\frac52q'J=0,
\]

\[
 qK'-2q'K+WJ'-5W'J=0.
\]

At a simple zero of `W`, put

\[
 p=W',\quad p_2=W'',\quad a=q,\quad b=q',\quad c_2=q''.
\]

Then

\[
 J'=\frac{-4pK-(5/2)bJ}{a},
 \qquad
 K'=\frac{2bK+5pJ}{a},
\]

and

\[
 J''=A_KK+A_JJ,
\]

\[
 A_K=\frac{4(pb-ap_2)}{a^2},
 \qquad
 A_J=\frac{-25p^2+(35/4)b^2-(5/2)ac_2}{a^2}.
\]

The exact trace condition is

\[
 (-4p-\beta A_K)K+\beta(25-\lambda-A_J)J
 =\frac{2h}{3}Q_3'.
\]

Unless both left coefficients vanish, this is one affine line of point
traces.  For small beta the first coefficient is `-4p+O(beta)` and is
nonzero.  There is no generic simple-zero trace obstruction.

The `eta=3,6` equations define a regular first-order system near the zero
because their derivative determinant is `W^2-q^2=-q^2!=0`.  Substituting
that flow into the `eta=5` equation yields a source-span condition over an
interval.  The point trace is necessary but not sufficient.

## Boundary and next check

The smooth local scalar regularization leaves `eta=3,6` and the additional
`eta=1,2,4,7,8` outputs open.  The next falsifiable calculation is to build
the two fundamental solutions of the exact `eta=3,6` first-order system for
the normalized point-layer profile and test whether the `eta=5` source lies
in their two-function trace span.  No closure or root is claimed.

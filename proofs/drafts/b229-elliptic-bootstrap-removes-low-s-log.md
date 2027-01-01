# B229 draft: elliptic bootstrap removes the low-regularity logarithmic escape

## Status and scope

**EXACT CONDITIONAL COROLLARY FOR NONZERO-BETA ROOTS.** B226 found that the
minimal `Q3/H4` cancellation equation forces a local `W^4 log|W|` term when
its fourth-order trace `r4` is nonzero. Considered only as an equation in the
declared state space `X=H^(s+2)`, that logarithm is admissible when
`3/2<s<5/2`.

An exact nonzero-beta root has more structure than an arbitrary element of
`X`: its full nonlinear eigenstate equation is elliptic. Every such root in
the B209 space bootstraps to `C-infinity`. Consequently, once `r4!=0` is
proved for an actual profile, the minimal B226 rescue is impossible for every
`s>3/2`, not only for `s>=5/2`.

This conclusion assumes that the displayed `Q3/H4` terms are the complete
streamwise `eta=5` equation. A streamwise `H5` coefficient, other nonlinear
`eta=5` sources, or a larger simultaneous closure changes that equation and
is not excluded. The result does not certify `r4!=0` for the B218 finite-width
profile and does not construct or exclude general stationary roots. It has no
trajectory or global Navier--Stokes regularity consequence.

## 1. Full nonlinear eigenstate equation

On the standard periodic cube, let

\[
 L=-\Delta,
 \qquad
 N(v)=-P((v\mathbin\cdot\nabla)v),
 \qquad
 \lambda(v)=\frac{(v,Lv)}{(v,v)}.
\tag{1}
\]

Fix `s>3/2` and put

\[
 X=H^{s+2}_{\sigma,0}(\mathbb T^3),
 \qquad
 Y=H^s_{\sigma,0}(\mathbb T^3).
\tag{2}
\]

Suppose that `v` is nonzero, `v in X`, `beta!=0`, and

\[
 F(v,\beta):=N(v)-\beta(L-\lambda(v))v=0
 \quad\hbox{in }Y.
\tag{3}
\]

No finite-support, symmetry, or analyticity hypothesis is imposed.

## 2. Elliptic bootstrap

Set `r=s+2`, so `r>7/2`. More generally, whenever `v in H^r` with
`r>5/2`, Sobolev multiplication on the three-dimensional torus gives

\[
 N(v)\in H^{r-1},
 \qquad
 \|N(v)\|_{H^{r-1}}
 \le C_r\|v\|_{H^r}^2.
\tag{4}
\]

Indeed, one derivative falls on one factor, multiplication by the other
`H^r` factor is bounded on `H^(r-1)`, and the Leray projector is a bounded
Fourier multiplier on every Sobolev space.

Because `beta!=0`, (3) can be rewritten as

\[
 Lv=\beta^{-1}N(v)+\lambda(v)v\in H^{r-1}.
\tag{5}
\]

The mean-zero periodic elliptic estimate for `L=-Delta` yields

\[
 v\in H^{r+1}.
\tag{6}
\]

Repeating (4)--(6), now with `r+1`, proves

\[
 v\in H^m_{\sigma,0}(\mathbb T^3)
 \quad\hbox{for every finite }m.
\tag{7}
\]

Sobolev embedding therefore gives

\[
 \boxed{v\in C^\infty(\mathbb T^3).}
\tag{8}
\]

The constants may diverge as `beta` tends to zero. Nothing here is uniform
along a root sequence, and no quantitative isolation radius follows.

## 3. Consequence for the B226 local resonance

Retain the exact B226 notation near a simple zero `z0` of the planar
coefficient `W`:

\[
 w=W(z),
 \qquad
 Q_3=-W R,
 \qquad
 r_n=\frac1{n!}\partial_w^nR(0).
\tag{9}
\]

Assume the streamwise `eta=5` equation contains exactly the B225 source and
the direct `Q1/H4` repair, with no streamwise `H5` coefficient or other
`eta=5` source. Then exact cancellation is

\[
 w\partial_wH_4-4H_4
 =-\frac{2h}{3}(R+w\partial_wR).
\tag{10}
\]

If `H4` is smooth, comparison of the fourth Taylor coefficient in (10)
gives

\[
 0=-\frac{10h}{3}r_4.
\tag{11}
\]

For the B218 construction `h!=0`. Thus smooth local solvability requires

\[
 r_4=0.
\tag{12}
\]

Equivalently, if `r4!=0`, the B226 integrating-factor calculation forces
the term

\[
 -\frac{10h}{3}r_4 w^4\log|w|,
\tag{13}
\]

in every local solution with a smoother remainder. Nonsmooth one-sided
homogeneous `w^4` pieces do not cancel this logarithmic coefficient. In
particular, no smooth local solution exists at `w=0`.

Now suppose the enlarged field were an exact root of (3) with `beta!=0`.
Section 2 makes every Fourier coefficient of that field smooth in `z`, in
particular `H4`. Equations (11)--(13) then contradict `r4!=0`.

For every `s>3/2`, a certified nonzero B226 trace `r4` therefore excludes an
exact nonzero-beta root whose complete streamwise `eta=5` equation is the
minimal `Q3/H4` equation (10).

The threshold `s=5/2` remains sharp for membership of the isolated logarithm
in `X`; it is simply not the relevant final regularity test for an exact
nonzero-beta root.

## 4. What remains open

The following steps are still required before this can obstruct the actual
B218 escape:

1. certify `r4!=0` for the exact point-layer phases and prove persistence for
   the finite-width smooth profiles used in the root ledger;
2. include a possible streamwise `H5` coefficient and every other source in
   the full `eta=5` equation;
3. close the equations reopened at `eta=1,2,3,4,6`, the horizontal average,
   the diagonal outputs, and all planar components;
4. prove a uniform infinite-dimensional root gap rather than an
   ansatz-specific incompatibility.

Even those stationary-root steps would not control Navier--Stokes
trajectories. No continuation theorem, global regularity theorem, blowup
construction, or Clay claim follows from this conditional incompatibility.

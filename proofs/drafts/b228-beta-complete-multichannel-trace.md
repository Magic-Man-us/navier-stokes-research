# B228 draft: beta-complete eta-five regularization and the three-shell trace

## Status and scope

**EXACT B223--B226 ANSATZ-SCOPED LOCAL CLASSIFICATION AND AN UPPER
REGULARIZATION CONSTRUCTION.**  B226 omitted the streamwise `eta=5`
coefficient from the beta side of the stationary equation.  Restoring it
removes the scalar fourth-order resonance: a smooth `H5` can cancel the
entire `eta=5` source by an elliptic solve.  That direct solve is too large
on the B218 quartic ledger, but it is not the cheapest use of `H5`.

A cutoff of the B226 logarithm at width `ell`, followed by an `H5` elliptic
correction of only the cutoff defect, gives a smooth exact local solution of
the scalar `eta=5` equation.  Taking `ell=sqrt(|beta|)` fits both corrections
inside the B218 state budget for every `3/2<s<=3`.  At `s=5/2` the bound has
the expected square-root logarithm.

The first simultaneous `eta=3,5,6` subsystem has an exact affine trace
condition at a simple zero of `W`.  Generically it has a one-dimensional set
of point traces, not a trace obstruction.  Point solvability is not local
interval solvability: the first-order `eta=3,6` flow must preserve the
`eta=5` constraint.  The construction below solves the scalar `eta=5`
equation only on one chosen local chart.  It leaves `eta=3,6` and the newly
opened `eta=1,2,4,7,8` equations.

Nothing below is a stationary root, branch, trajectory, quartic theorem,
regularity theorem, finite-chain closure, or Clay claim.

## 1. Beta-complete eta-five equation

Use the real `xi=0` convention of B223--B226.  Write

\[
 H_2=h,\qquad H_4=K(z),\qquad H_5=J(z),
\tag{1}
\]

\[
 Q_1=W(z),\qquad Q_2=q(z),\qquad Q_3=-W R,
 \qquad R=1-2\frac{q^2}{B^2}.
\tag{2}
\]

For a planar coefficient `Q_p` and streamwise coefficient `H_r`, the exact
streamwise convolution coefficient at `p+r` is

\[
 \mathcal C_{p,r}=Q_pH_r'-\frac rpQ_p'H_r.
\tag{3}
\]

Thus the two nonlinear `eta=5` terms are

\[
 \mathcal C_{1,4}=WK'-4W'K,
 \qquad
 \mathcal C_{3,2}=-\frac{2h}{3}Q_3'.
\tag{4}
\]

Since `N=-q dot grad S` on the streamwise-zero block and
`L=-Delta`, the streamwise beta term at `eta=5` is

\[
 \beta D_5J,
 \qquad
 D_5=-\partial_z^2+\mu_5,
 \qquad
 \mu_5=25-\lambda.
\tag{5}
\]

The beta-complete equation is therefore

\[
 \boxed{
 WK'-4W'K-\frac{2h}{3}Q_3'+\beta D_5J=0.
 }
\tag{6}
\]

B226 is the restriction `J=0`.

## 2. The direct smooth escape and its exact norm cost

Assume `beta!=0` and `mu5>0`.  Setting `K=0` in (6) gives the unique smooth
periodic solution

\[
 \boxed{
 J=\frac{2h}{3\beta}D_5^{-1}Q_3'.
 }
\tag{7}
\]

For every vertical Fourier frequency `n`, (7) is

\[
 \widehat J(n)
 =\frac{2h}{3\beta}\frac{\widehat{Q_3'}(n)}{n^2+\mu_5}.
\tag{8}
\]

Consequently, for fixed `mu5` in a compact subset of `(0,infinity)`,

\[
 c_{\mu_5}\frac{|h|}{|\beta|}\|Q_3'\|_{H^s}
 \le \|J\|_{H^{s+2}}
 \le
 C_{\mu_5}\frac{|h|}{|\beta|}\|Q_3'\|_{H^s}.
\tag{9}
\]

This is a two-sided Fourier-multiplier estimate.  The lower estimate is not
an inverse upper bound read backwards: the ratio of the `H^(s+2)` and `H^s`
weights is exactly `(1+n^2)/(n^2+mu5)`.

There is also a fixed-profile lower bound for `Q3'`.  Put

\[
 W=B S,\qquad S=\sin\vartheta,
 \qquad q=q_*\bar q.
\tag{10}
\]

The B223 phase is independent of the amplitude split because `AB` is fixed.
Equation (2) gives

\[
 \frac{Q_3'}B
 =-S'+2t(S\bar q^2)',
 \qquad t=\frac{q_*^2}{B^2}\ge0.
\tag{11}
\]

Let `a=S'` and `c=(S bar q^2)'`.  If `a,c` are linearly independent in
`L2`, their Gram determinant is positive and

\[
 \boxed{
 \inf_{t\ge0}\|-a+2tc\|_2=\kappa>0.
 }
\tag{12}
\]

Explicitly, the squared infimum is `||a||2^2` when `(a,c)<=0`, and otherwise

\[
 \|a\|_2^2-\frac{(a,c)^2}{\|c\|_2^2}>0.
\tag{13}
\]

For the B225 point-layer profile the independence is exact.  If
`(S q0^2)'=gamma S'`, integration at a zero of `S` gives
`S(q0^2-gamma)=0`.  On every open interval where `S!=0`, this would make
`q0^2` constant.  The analytic point-layer profile is nonconstant, a
contradiction.  The B225 `C1` convergence of the normalized narrow profiles
and their phases preserves a positive Gram determinant for sufficiently
small layer width.  Hence

\[
 \boxed{\|Q_3'\|_{H^s}\ge\|Q_3'\|_2\ge\kappa B.}
\tag{14}
\]

The constants in (12)--(14) belong to the fixed normalized B218/B225
profile family.  This is not a profile-independent inequality.

On the quartic ledger,

\[
 |h|\asymp\delta,\qquad
 |\beta|\asymp\delta^4,\qquad
 AB\asymp\delta^3,\qquad A\lesssim\delta,
\tag{15}
\]

so `B>=c delta^2`.  Equations (9) and (14) then imply

\[
 \boxed{\|J\|_{H^{s+2}}\gtrsim\delta^{-1}.}
\tag{16}
\]

Thus the direct choice `K=0` is smooth and exact but cannot lie in an
`X`-ball of radius `O(delta)`.

## 3. Why the direct lower bound does not decide the coupled rescue

Equation (16) applies only when `J` carries the whole source.  The B226
coefficient `K` cancels every nonresonant part without the inverse-beta
factor.  Only a smooth cutoff defect has to be assigned to `J`.

Let `z0` be a simple zero of `W` and put

\[
 \sigma=\cos\vartheta(z_0)\in\{\mathord\pm1\},
 \qquad
 y=\frac{\sigma W}{B}=\sigma\sin\vartheta.
\tag{17}
\]

Then `y(z0)=0` and `y'(z0)=vartheta'(z0)!=0`, so `y` is the exact normalized
local coordinate.  Dividing (6) by `W'=sigma B y'` gives

\[
 (y\partial_y-4)K
 =-\frac{2h}{3}(R+yR_y)-\frac{\beta}{W'}D_5J.
\tag{18}
\]

Define the fourth Taylor jet by

\[
 \widetilde r_4
 :=\frac1{4!}\partial_y^4R(0)
 =B^4r_4,
 \qquad
 c_y=-\frac{10h}{3}\widetilde r_4.
\tag{19}
\]

No analytic expansion is assumed.  The integrating-factor formula for
smooth `R`, after solving the nonresonant Taylor terms, gives the exact local
decomposition

\[
 K=K_{\rm smooth}+c_y y^4\log|y|.
\tag{19a}
\]

Thus `c_y y^4 log|y|` is the complete nonsmooth term; the remainder is
smooth.

For a fixed even `chi in C-infinity` with `chi=0` on `|y|<=1` and `chi=1`
on `|y|>=2`, define

\[
 L_\ell(y)
 =\chi(y/\ell)\log|y|
 +(1-\chi(y/\ell))\log\ell,
 \qquad
 \boxed{K_\ell(y)=c_y y^4L_\ell(y).}
\tag{20}
\]

This coefficient is smooth, agrees with the full singular term for
`|y|>=2ell`, and equals the smooth polynomial `c_y y^4 log ell` for
`|y|<=ell`.  Since the divided resonant operator in (18) is exactly
`A4=y partial_y-4`, the defect has the scaled form

\[
 d_\ell(y)
 =A_4K_\ell-c_y y^4
 =c_y\ell^4d(y/\ell)
\tag{21}
\]

with one fixed smooth compactly supported `d`.  Therefore

\[
 \boxed{
 \|d_\ell\circ y\|_{H^s_z}
 \le C_s|c_y|\ell^{9/2-s}.
 }
\tag{22}
\]

Here composition by the fixed normalized local diffeomorphism `y(z)`
preserves the Sobolev exponent.  Returning from the divided equation (18)
to the original equation (6) multiplies the defect by

\[
 W'=\sigma B y'.
\tag{23}
\]

After a smooth extension of the localized defect, solve it exactly by

\[
 \boxed{
 J_\ell=-\beta^{-1}D_5^{-1}
 \left(W'(d_\ell\circ y)\right).
 }
\tag{24}
\]

The sign is fixed by (18).  The periodic inverse or a local solve with smooth
boundary data gives a smooth coefficient on the chosen chart and

\[
 \boxed{
 \|J_\ell\|_{H^{s+2}}
 \le C_s B|c_y|\,|\beta|^{-1}\ell^{9/2-s}.
 }
\tag{25}
\]

Equations (20) and (24), together with the smooth nonresonant local solution,
solve (6) exactly on the chosen chart.  They do not construct one periodic
`K` across every zero of `W`, and they do not address global monodromy.  The
estimates are upper bounds for this local construction, not lower bounds on
every rescue.

The cutoff coefficient obeys

\[
 \|K_\ell\|_{H^{s+2}}\le C_s|c_y|
 \begin{cases}
 1,&3/2<s<5/2,\\
 \sqrt{\log(1/\ell)},&s=5/2,\\
 \ell^{5/2-s},&5/2<s\le3.
 \end{cases}
\tag{26}
\]

The endpoint contains a square-root logarithm because the squared Fourier
norm has one logarithmic divergence.

## 4. Normalized coefficient and the quartic budget

B226 gives

\[
 r_4=-\frac1{12B^2}D_W^4(q^2).
\tag{27}
\]

Because `y=sigma W/B`, the fourth derivative removes the orientation sign
and

\[
 \widetilde r_4=B^4r_4
 =-\frac1{12B^2}\partial_y^4(q^2)(0).
\tag{28}
\]

Put `q=q_low bar q`.  Equations (19) and (28) give the exact normalized
singular coefficient

\[
 \boxed{
 c_y=\frac{5h q_{\rm low}^2}{18B^2}
 \partial_y^4(\bar q^2)(0).
 }
\tag{29}
\]

There is no orientation sign in (29).  For a fixed normalized profile it
gives

\[
 |c_y|\lesssim |h|\frac{q_{\rm low}^2}{B^2}.
\tag{30}
\]

This is two-sided only when the normalized fourth trace in (29) is certified
away from zero.  B226's floating values do not supply that certification.

The B218 fixed vertical modes have amplitude

\[
 q_{\rm low}\asymp\nu\varepsilon^{s+1/2}.
\tag{31}
\]

Using `nu=delta^((11/2-s)/2)` and `epsilon=delta^(1/2)` gives the exact
ledger exponent

\[
 \boxed{q_{\rm low}\asymp\delta^3.}
\tag{32}
\]

Together with `h asymp delta` and `B>=c delta^2`, (30) gives

\[
 \boxed{|c_y|\lesssim\delta^3.}
\tag{33}
\]

Choose

\[
 \ell=\sqrt{|\beta|}\asymp\delta^2.
\tag{34}
\]

For `5/2<s<=3`, (25)--(26) give

\[
 \|K_\ell\|_{H^{s+2}}
 \lesssim |c_y|\,|\beta|^{-(s-5/2)/2}
 \lesssim\boxed{\delta^{8-2s}},
\tag{35}
\]

\[
 \|J_\ell\|_{H^{s+2}}
 \lesssim B|c_y|\,|\beta|^{-(s-5/2)/2}
 \le C\delta^{8-2s},
\tag{36}
\]

where the last safe bound uses `B<=1` in the small-state regime.  Thus the
`H5` estimate is smaller by the explicit factor `B`; the `H4` cost controls
the displayed safe power.  This power ranges from `delta^3` at `s=5/2` to
`delta^2` at `s=3`, hence is `o(delta)`.

Indeed, `Q1=B sin(vartheta)` lies in the `O(delta)` `X`-ball, while the
fixed winding/profile family has a uniform positive `L2` norm by the same
compactness argument as B224.  Hence `B<=C delta<1` for small `delta`.

At `s=5/2`, the `H4` bound is
`O(delta^3 sqrt(log(1/delta)))`; the `H5` bound is `O(B delta^3)`.  For
`3/2<s<5/2`, the `H4` bound is `O(delta^3)` and

\[
 \|J_\ell\|_{H^{s+2}}
 \lesssim B\delta^{8-2s}
 \le\delta^{8-2s},
\tag{37}
\]

whose exponent is greater than `3`.  The local scalar regularization
therefore fits inside the `X` budget on the entire B218 range.

## 5. Smoothness removes the apparent low-regularity exception

The membership

\[
 y^4\log|y|\in H^{s+2}\quad\text{for }s<5/2
\tag{38}
\]

is correct for an isolated coefficient.  It is not an exact-root escape at
nonzero beta.  If `v in H^(s+2)`, `s>3/2`, solves

\[
 N(v)=\beta(L-\lambda(v))v,
 \qquad\beta\ne0,
\tag{39}
\]

then `H^(s+2)` is an algebra and
`N(v) in H^(s+1)`.  Ellipticity in (39) gives `v in H^(s+3)`.
Iteration gives

\[
 \boxed{v\in C^\infty.}
\tag{40}
\]

Thus the unsmoothed B226 logarithm is incompatible with an exact nonzero-beta
root for every `s>3/2`, not only for `s>=5/2`.  The cutoff construction is
smooth and is the relevant local scalar escape.  The threshold `s=5/2`
survives only in its norm cost (26), not as a root-level compatibility
boundary.

## 6. Exact simultaneous eta-three, eta-five, eta-six system

If no new streamwise `H3` or `H6` coefficient is admitted, the first new
`eta=3,6` equations opened by `K,J` are

\[
 \boxed{
 WK'+4W'K+qJ'+\frac52q'J=0,
 }
\tag{41}
\]

\[
 \boxed{
 qK'-2q'K+WJ'-5W'J=0.
 }
\tag{42}
\]

Together, (6), (41), and (42) are the smallest simultaneous subsystem which
contains the missing `H5` beta contribution and both adjacent transmissions.

Let `z0` be a simple zero of `W`.  Put

\[
 p=W'(z_0),\quad p_2=W''(z_0),\quad
 a=q(z_0),\quad b=q'(z_0),\quad c_2=q''(z_0).
\tag{43}
\]

For the B225 phase, `W'=B cos(vartheta) vartheta'` and
`vartheta'=f'q/(AB)`.  Hence `p!=0` implies `a!=0`.

Evaluating (41)--(42) at `z0` gives

\[
 J'=\frac{-4pK-(5/2)bJ}{a},
 \qquad
 K'=\frac{2bK+5pJ}{a}.
\tag{44}
\]

Differentiating (41) once and using (44) gives

\[
 J''=A_KK+A_JJ,
\tag{45}
\]

where

\[
 \boxed{
 A_K=\frac{4(pb-ap_2)}{a^2},
 }
\tag{46}
\]

\[
 \boxed{
 A_J=\frac{-25p^2+(35/4)b^2-(5/2)ac_2}{a^2}.
 }
\tag{47}
\]

Let

\[
 F_5=\frac{2h}{3}Q_3'(z_0).
\tag{48}
\]

Substitution of (45) into (6) gives the exact point trace condition

\[
 \boxed{
 (-4p-\beta A_K)K
 +\beta(\mu_5-A_J)J
 =F_5.
 }
\tag{49}
\]

This has the complete algebraic classification:

1. if the two left coefficients are not both zero, the admissible traces
   form one affine line;
2. if both coefficients and `F5` vanish, every trace is admissible;
3. if both coefficients vanish and `F5!=0`, there is no point jet.

For fixed nonzero `p` and bounded normalized jets, the first coefficient is
`-4p+O(beta)`.  Hence the quartic small-beta regime is in the first case.
At `beta=0`, (49) gives `K=-F5/(4p)`.  Since
`Q3'=-pR` at a zero of `W`, this is `K=hR/6`, matching the constant-`R`
solution in B226.

## 7. Point trace versus local interval compatibility

Near `z0`, the derivative matrix of (41)--(42) is

\[
 \begin{pmatrix}W&q\\q&W\end{pmatrix},
 \qquad
 \det=W^2-q^2.
\tag{50}
\]

It is invertible at `z0` because `q(z0)!=0`.  Thus (41)--(42) define a
smooth first-order system

\[
 Y'=M(z)Y,\qquad Y=(K,J)^T.
\tag{51}
\]

Let `Phi` be its fundamental matrix.  After differentiating the `J'`
component of (51), equation (6) becomes

\[
 \ell(z)Y(z)=F(z)
\tag{52}
\]

for an explicit smooth row `ell`; equation (49) is (52) at `z0`.  Exact
local solvability of all three equations is equivalent to the existence of
one constant vector `Y0` such that

\[
 \boxed{
 \ell(z)\Phi(z)Y_0=F(z)
 }
\tag{53}
\]

throughout the interval.  This is a two-function source-span test.  A point
trace satisfying (49) is necessary but does not prove (53).  Equation (53)
is the next deterministic compatibility gate for the actual normalized
profile.

## 8. Remaining support and verdict

The `H4/H5` pair also opens:

- `eta=1,7` through `Q3/H4`;
- `eta=2,6` through `Q2/H4`;
- `eta=4,6` through `Q1/H5`;
- `eta=3,7` through `Q2/H5`;
- `eta=2,8` through `Q3/H5`;
- the beta equation for `H4` at `eta=4`.

The B228 boundary is therefore:

1. the omitted `beta D5 H5` term destroys B226's scalar smooth resonance as
   a universal obstruction;
2. making `H5` carry the whole source costs at least `delta^(-1)` and is
   outside the B218 ball;
3. splitting the source between a cutoff `H4` and elliptic `H5` gives a
   smooth local scalar `eta=5` solution of upper size at most
   `delta^(8-2s)` for `5/2<s<=3`, with smaller bounds below the endpoint;
4. the exact `eta=3,5,6` point trace is generically affine-solvable;
5. simultaneous interval compatibility (53) and the remaining shells are
   unresolved.

## Truth boundary

- Equations (3)--(9), (41)--(53), and the smoothness bootstrap are exact.
- Equations (12)--(16) are a fixed-normalized-profile lower theorem; they
  are not uniform over arbitrary profiles.
- Equations (17)--(26) are upper bounds for an explicit smooth cutoff and
  elliptic completion on one local chart.  No global periodic `H4` or
  monodromy compatibility is asserted.
- Equations (27)--(37) use the B218/B223 fixed-profile quartic ledger.
- No `eta=3,6` interval solution, remaining-shell closure, stationary root,
  branch, trajectory, regularity theorem, quartic theorem, or Clay claim is
  made.

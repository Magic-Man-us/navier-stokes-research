# B224 draft: unbalanced Wronskian closure forces an `eta=1/3` survivor

## Status and scope

**EXACT TWO-SHELL IDENTITY AND A B218-SCOPED ASYMPTOTIC DICHOTOMY.**  B223
constructs an `eta=1` Wronskian pair which cancels the full real B218
streamwise `eta=2` profile while preserving the original scalar stress.  Its
two amplitudes `A,B` satisfy only `AB asymp delta^3`, so a balanced-amplitude
order obstruction is invalid.  This note tests the full unbalanced family
against the first mixed `eta=1/2` correction.

The exact result is that the real `eta=1` and `eta=3` coefficients have a
sum in which the two apparent cancellation terms disappear.  For the actual
B218 `eta=2` response, that sum is dominated by the new aligned linearized
residual uniformly over every `X`-admissible amplitude split.  Therefore at
least one of the two shells survives.  If `eta=1` is cancelled, `eta=3`
inherits a comparable residual.

This is not a universal algebraic `eta=3` invariant.  An explicit smooth
periodic counterexample outside the B218 scaling cancels both shells.  Extra
`eta=3` state variables, other horizontal channels, critical-layer profiles
outside the fixed B218 family, and larger or infinite chains are not
classified.  Nothing below is a stationary root, quartic theorem, branch,
trajectory, regularity theorem, or Clay claim.

## 1. Frozen inputs and notation

The frozen B223 checkpoint is commit

```text
9ec7e31 docs: checkpoint full-kernel Wronskian escape
```

with artifact hashes

```text
e2a426cf6f099584e0b3afb5b2847bca88b7993663e1429e9c37e35a2fc286e2
2f7bf08dfe4178c4a608e43c93febd43305ec3218c705cffd7b28e1be4dcb2cf
```

for its proof and research records.

Rotate the B218 `eta=2` phase so that its constant streamwise kernel
coefficient and planar vertical coefficient are real.  Write

\[
 H_2=h,
 \qquad
 Q_2=q(z),
 \qquad
 h\asymp\tau=\delta.
\tag{1}
\]

The B223 `eta=1` Wronskian corrector is

\[
 H_1=U(z)=A\cos\vartheta(z),
 \qquad
 Q_1=W(z)=B\sin\vartheta(z),
\tag{2}
\]

where `A,B>0`,

\[
 AB=|\overline{F_B}|\asymp\delta^3,
 \qquad
 \vartheta'=-\frac{F_B}{AB},
\tag{3}
\]

and the additive phase in `vartheta` is selected so that the new channel's
`g0` scalar stress vanishes.  Reality supplies the negative harmonics.

The B218 response size is

\[
 \|q\|_X\le C\nu,
 \qquad
 \nu=\delta^{(11/2-s)/2},
 \qquad
 \frac32<s\le3.
\tag{4}
\]

## 2. Exact mixed coefficients

For planar harmonic `p` and streamwise harmonic `r`, B223 gives the exact
raw coefficient

\[
 \mathcal C_{p,r}
 =Q_pH_r'-\frac rpQ_p'H_r
\tag{5}
\]

at transverse output `p+r`.  Since `H_2'=0`, the real positive `eta=1`
mixed coefficient is

\[
 C_1=qU'+\frac12q'U+2hW',
\tag{6}
\]

whereas the positive `eta=3` coefficient is

\[
 C_3=qU'-\frac12q'U-2hW'.
\tag{7}
\]

The base shear adds `f'W` at `eta=1` and has no `eta=3` coefficient.  Define
the real aligned residuals

\[
 E_1=f'W+C_1
 =f'W+qU'+\frac12q'U+2hW',
\tag{8}
\]

\[
 E_3=C_3
 =qU'-\frac12q'U-2hW'.
\tag{9}
\]

A real horizontal-average drift adds `iGU` at `eta=1`.  It is in phase
quadrature with (8), does not enter (9), and cannot cancel the real
coefficient considered here.

Adding (8) and (9) cancels both terms which one might use to close the new
equation:

\[
 \boxed{E_1+E_3=f'W+2qU'.}
\tag{10}
\]

Consequently

\[
 \max\{\|E_1\|_Y,\|E_3\|_Y\}
 \ge\frac12\|f'W+2qU'\|_Y.
\tag{11}
\]

In particular, exact cancellation of the aligned `eta=1` equation requires

\[
 f'W+qU'+\frac12q'U+2hW'=0,
\tag{12}
\]

and then the exact remaining coefficient is

\[
 \boxed{E_3=f'W+2qU'.}
\tag{13}
\]

No elliptic estimate or asymptotic truncation enters (5)--(13).

## 3. Uniform lower bound for the aligned term

The normalized B218 profiles `F_B/overline(F_B)` are bounded in `H^s`, and
the lifted phases in (3) wind once around the vertical circle.  After
including the compact additive phase, this family is precompact in `C^0`.
Therefore, after decreasing `c_0` if necessary,

\[
 \boxed{
 \|f'\sin\vartheta\|_{L^2}\ge c_0,
 \qquad
 \|\cos\vartheta\|_{L^2}\ge c_0
 }
\tag{14}
\]

uniformly along the fixed B218 family.

To prove (14), suppose a sequence made the left side tend to zero.  A
uniformly convergent subsequence would have `f' sin(vartheta_*)=0`.  On the
open dense set where `f'!=0`, continuity would force
`sin(vartheta_*)=0`.  The circle-valued phase would then be constant modulo
`pi`, contradicting its degree `+-1`.  The cosine bound follows identically:
vanishing would make the phase constant modulo `pi` after a shift by
`pi/2`.  This compactness proof also permits the stress-zero choice of
additive phase because that phase lies in a compact circle.

Equation (2) now gives

\[
 \|f'W\|_{L^2}\ge c_0B.
\tag{15}
\]

## 4. The B218 mixed term is asymptotically smaller

The same fixed normalized profile bound gives

\[
 \|U'\|_Y\le C A.
\tag{16}
\]

Sobolev multiplication and (4) imply

\[
 \|qU'\|_Y\le C\nu A.
\tag{17}
\]

Since the `X` norm dominates `L^2`, the second bound in (14) and the ambient
state constraint give the genuine lower-to-upper implication

\[
 c_0A\le\|H_1\|_{L^2}\le\|H_1\|_X\le C\delta,
 \qquad
 A\le C\delta.
\tag{18}
\]

Using `B=|overline(F_B)|/A`, (3), and (18),

\[
 \frac{\nu A}{B}
 =\frac{\nu A^2}{AB}
 \le C\frac{\nu}{\delta}
 =C\delta^{(7/2-s)/2}.
\tag{19}
\]

The exponent in (19) is at least `1/4` throughout `3/2<s<=3`.  Hence

\[
 \nu A=o(B)
\tag{20}
\]

uniformly over every B223 amplitude split satisfying the streamwise state
budget (18).

Combining (11), (15), (17), and (20), for sufficiently small `delta`,

\[
 \boxed{
 \max\{\|E_1\|_Y,\|E_3\|_Y\}\ge cB.
 }
\tag{21}
\]

In particular, if the exact leading `eta=1` equation (12) is imposed, then

\[
 \boxed{\|E_3\|_Y\ge cB.}
\tag{22}
\]

The product constraint and (18) also give the uniform lower amplitude

\[
 B\ge c\delta^2.
\tag{23}
\]

Thus at least one surviving shell obeys the uniform bound

\[
 \boxed{\|E_j\|_Y\ge c\delta^2}
 \qquad\text{for some }j\in\{1,3\}.
\tag{24}
\]

This output precedes the `delta^3` coefficient repaired by the Wronskian.

The `beta=delta^4` right-hand side on an `X`-size-`delta` state is
`O(delta^5)` in `Y` and cannot affect (21).  The same conclusion holds for
an `o(B)` remainder in either shell.  An independently added `eta=3` state
or another nonlinear source need not be `o(B)` and is outside the theorem.

## 5. Why this is not a universal `eta=3` invariant

The B218 size separation in (20) is load-bearing.  Without it, both leading
equations can vanish.

Fix nonzero real constants `h,w,c`.  Choose `C` large enough that

\[
 R(z)=C-\frac{3w}{2c}f(z)>0
\tag{25}
\]

for every `z`, and set

\[
 q(z)=R(z)^{2/3},
 \qquad
 U(z)=c\sqrt{q(z)},
 \qquad
 W(z)=w.
\tag{26}
\]

Then

\[
 q'U=-f'w,
 \qquad
 qU'=\frac12q'U,
 \qquad
 W'=0.
\tag{27}
\]

Substitution into (8)--(9) gives the exact identities

\[
 \boxed{E_1=E_3=0.}
\tag{28}
\]

This counterexample is smooth and periodic.  Its Wronskian target is

\[
 WU'-W'U=wU',
\tag{29}
\]

whose vertical mean is zero.  It is neither the B218 response nor an
admissible replacement for the nonzero-mean B223 corrector.  It proves that
one must not promote (23) to a profile-independent algebraic theorem.

## 6. Result and next falsifiable gate

For the frozen B218 `eta=2` response and the full unbalanced B223
stress-zero Wronskian family:

1. equations (8)--(10) give the exact `eta=1/3` coupling;
2. the B218 scale makes `2qU'` negligible relative to `f'W` for every
   `X`-admissible amplitude split;
3. at least one of `eta=1` or `eta=3` survives at order at least `delta^2`;
4. exact cancellation of `eta=1` transfers that residual to `eta=3`.

The next falsifiable gate is to introduce the smallest genuine `eta=3`
state or external source of size (24), solve its own base equation, and map
its outputs with the `eta=1,2` fields.  The support will extend at least to
the sum/difference shells created by that new channel; no closure statement
is made here.

## Truth boundary

- Equations (5)--(13) and (25)--(29) are exact calculus identities.
- Equations (14)--(24) are a fixed-B218-family asymptotic theorem using the
  compact winding profile, the B218 response size, and the B223 state budget.
- The result concerns the existing B218 `eta=2` channel plus the B223
  `eta=1` Wronskian channel.  It does not include a new `eta=3` state,
  additional horizontal blocks, or an infinite chain.
- The counterexample proves there is no universal profile-independent
  `eta=3` invariant.
- No stationary root, branch, local isolation, quartic theorem, trajectory,
  regularity, Clay, or novelty claim is made.

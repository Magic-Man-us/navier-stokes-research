# B219 draft: poloidal leakage correction and the nonclosing cascade

## Status and scope

**EXACT BLOCK REDUCTION AND SCOPED CASCADE SCOUT.**  This note starts from
the B218 opposite-streamwise toroidal packet and treats its unavoidable
`xi=+-2` output.  It reduces cancellation of that output to one exact
Rayleigh transmission equation, derives the smallest fixed-layer correction
scale, computes the correction's new quadratic support, and records the
separate planar `eta=4` escalation.

The local correction power is closed, but a uniform periodic inverse theorem
is not.  Likewise, the successive fixed-profile correction scheme has
infinite support, but no theorem below excludes every possible finite-support
cancellation using additional phases and polarizations.  Nothing here is a
stationary root, a quartic theorem, or a statement about a Navier--Stokes
trajectory.

The B218 proof and research records used for the final parity-corrected input
had SHA-256 hashes

```text
1b563e56ca3c136245d64573167f7ea62e1c2de2f5b1c2bab4ab00f3cfbbfeb6
a294becc59288b774d15c20a1a9c58e5e85bec1982f5f9120c6ceb9342aecce0
```

respectively.

## 1. B218 input

Put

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

Let

\[
 \phi_\varepsilon(z)=\phi\left(\frac{z-\pi}{\varepsilon}\right),
 \qquad
 T_\varepsilon=\varepsilon^{s+3/2},
\tag{2}
\]

where `phi` is fixed, real, even, smooth, compactly supported, and nonzero.
The positive horizontal representatives of the physical tail
`r=mu*u_epsilon` are

\[
 k_+=(1,1),
 \quad
 r_{k_+}=\mu T_\varepsilon\phi_\varepsilon
 \frac{(-1,1,0)}{\sqrt2},
\tag{3}
\]

\[
 k_-=(-1,1),
 \quad
 r_{k_-}=-i\mu T_\varepsilon\phi_\varepsilon
 \frac{(-1,-1,0)}{\sqrt2},
\tag{4}
\]

with conjugates imposed for reality.  B218 proves

\[
 \|r\|_X\asymp\mu,
 \qquad
 \|Ar\|_Y\asymp\mu\varepsilon^4.
\tag{5}
\]

The only positive raw quadratic outputs are `(0,2)` and `(2,0)`.  Write

\[
 g_\varepsilon
 =2\mu^2T_\varepsilon^2\phi_\varepsilon^2.
\tag{6}
\]

Then the `xi=2` leakage is

\[
 \mathcal L_2
 =P\left(g_\varepsilon e_1 e^{2ix}\right),
 \qquad
 \|\mathcal L_2\|_Y
 \asymp\mu^2\varepsilon^{s+7/2}.
\tag{7}
\]

Its conjugate is the `xi=-2` leakage.

## 2. Exact `xi=2` correction equation

Every poloidal coefficient in the `(2,0)` block has the form

\[
 c_2
 =\left(\frac{i}{2}w',0,w\right)e^{2ix}.
\tag{8}
\]

It is solenoidal.  The exact curl identity is

\[
 (\operatorname{curl}Ac_2)_2=R_2w,
 \qquad
 R_2w=f(w''-4w)-f''w.
\tag{9}
\]

Since curl commutes with Leray,

\[
 \left(\operatorname{curl}P(g_\varepsilon e_1e^{2ix})\right)_2
 =g_\varepsilon'e^{2ix}.
\]

There is no curl-free solenoidal coefficient in a nonzero horizontal block.
Consequently the exact cancellation condition

\[
 Ac_2=-\mathcal L_2
\]

is equivalent to

\[
 \boxed{R_2w=-g_\varepsilon'.}
\tag{10}
\]

Thus the optimistic `epsilon^(-4)` division in B218 is not a toroidal
inverse.  It is the power predicted by this poloidal Rayleigh transmission
problem.

## 3. Fixed-layer correction scale

Let

\[
 G=2\mu^2T_\varepsilon^2
 \asymp\mu^2\varepsilon^{2s+3},
 \qquad
 q=z-\pi,
 \qquad
 x=\frac q\varepsilon.
\tag{11}
\]

At the double root,

\[
 f(\pi+q)=-\frac32q^2+O(q^4),
 \qquad
 f''(\pi+q)=-3+O(q^2).
\tag{12}
\]

Set

\[
 w(\pi+\varepsilon x)=\frac G\varepsilon W_\varepsilon(x).
\tag{13}
\]

Substitution in (10) gives, on the fixed layer,

\[
 -\frac32\left[x^2W_\varepsilon''-2W_\varepsilon
 -4\varepsilon^2x^2W_\varepsilon\right]
 =-(\phi^2)' +O(\varepsilon^2)_{C^m}.
\tag{14}
\]

The leading fixed-profile equation is nondegenerate on the smooth branch at
`x=0`; its singular homogeneous branch is `x^(-1)` and its smooth homogeneous
branch is `x^2`.  Therefore every fixed-profile transmission solution with a
nonzero smooth trace has

\[
 |w|\asymp G\varepsilon^{-1},
 \qquad
 |w'|\asymp G\varepsilon^{-2}
\tag{15}
\]

on a set of width `epsilon`.  The first component in (8) dominates its `X`
norm, giving the candidate smallest correction size

\[
 \boxed{
 \gamma:=\|c_2\|_X
 \asymp
 G\varepsilon^{-s-7/2}
 =\mu^2\varepsilon^{s-1/2}.
 }
\tag{16}
\]

Equations (7) and (16) have the exact local ratio

\[
 \frac{\|\mathcal L_2\|_Y}{\gamma}\asymp\varepsilon^4.
\tag{17}
\]

### 3.1 What is not proved by the rescaling

Equation (14) does not by itself solve the global periodic transmission
problem.  A periodic smooth solution of (10) must cross the double root and
both simple roots of `f`; the coefficient of the smooth `q^2` branch must
simultaneously remove every singular transmission coefficient.  The needed
global determinant and a cutoff-uniform bound for its inverse are not proved
here.  Hence (16) is a fixed-layer candidate inverse scale, not a certified
bounded inverse for `A`.

### 3.2 Non-load-bearing Galerkin scout

For reconnaissance, (10) was truncated directly in vertical Fourier space.
The matrix entries used were exact:

\[
 (R_2)_{n,n-\ell}
 =\frac12\left(-(n-\ell)^2-4+\ell^2\right),
 \qquad \ell\in\{-2,-1,1,2\}.
\tag{18}
\]

The test used `s=2`, `mu=1`, and
`phi(x)=exp(-1/(1-x^2))` on `|x|<1`.  The last column is
`||c2||X/epsilon^(s-1/2)`.

| `epsilon` | vertical cutoff | relative equation residual | scaled correction |
|---:|---:|---:|---:|
| 0.25 | 128 | `1.15e-12` | 218.84 |
| 0.16 | 160 | `2.05e-12` | 115.28 |
| 0.10 | 256 | `5.53e-12` | 116.60 |
| 0.07 | 320 | `8.45e-12` | 89.17 |

The small finite-dimensional residual corroborates algebraic solvability at
each cutoff.  The scaled constants are not monotone and changed under other
cutoff choices.  This table is therefore not evidence of cutoff convergence,
a uniform determinant, or the global estimate (16).

## 4. Exact new support and its powers

Assume only for this section that a real correction satisfying (10) and
(16) has been selected.  The source in (10) is real and odd, so take `w` real.
Then the first component of (8) is imaginary.  In particular, the correction
itself is phase-quadrature stress null.

### 4.1 Seed--correction outputs

Let

\[
 \sigma=\mu T_\varepsilon\phi_\varepsilon,
 \qquad
 d=\frac12w'.
\]

The interaction of `(1,1)` with `(2,0)` gives `(3,1)`.  Before Leray, direct
substitution in `-[(u dot grad)c+(c dot grad)u]` gives

\[
 N_{\rm raw}(r,c_2)_{(3,1)}
 =\frac1{\sqrt2}
 \left(
 -3\sigma d+w\sigma',
 \sigma d-w\sigma',
 2i\sigma w
 \right).
\tag{19}
\]

All horizontal outputs of the seed--correction interaction are

\[
 (\pm3,\pm1)
 \quad\hbox{and returns to}\quad
 (\pm1,\pm1).
\tag{20}
\]

The returned modes modify the original packet equations; the `|xi|=3`
modes are new leakage.  Equations (2), (15), and (19) give

\[
 \boxed{
 \|B(r,c_2)_{|\xi|=3}\|_Y
 \asymp\mu^3\varepsilon^{2s+3}
 }
\tag{21}
\]

for a nondegenerate fixed profile.  A further critical inverse at the same
optimistic ratio `epsilon^(-4)` would require

\[
 \gamma_3\asymp\mu^3\varepsilon^{2s-1}.
\tag{22}
\]

The relative cascade factor is

\[
 \boxed{
 \rho=\frac{\gamma_3}{\gamma}
 =\mu\varepsilon^{s-1/2}.
 }
\tag{23}
\]

### 4.2 Exact self-doubling of the poloidal correction

For the positive coefficient

\[
 C=(iw'/2,0,w),
\]

its self-interaction at `(4,0)` is exactly

\[
 \boxed{
 N_{\rm raw}(C,C)_{(4,0)}
 =\frac i2\left(w'^2-ww''\right)e_1.
 }
\tag{24}
\]

The interaction of `(2,0)` with `(-2,0)` is

\[
 -4ww'e_3.
\]

Leray kills this entire horizontal-zero coefficient: every nonzero vertical
mode is parallel to its wavevector, and the zero vertical coefficient is the
integral of a derivative.  Thus the correction has no `xi=0` self-output,
but it has a generically nonzero `xi=+-4` output.

The projected coefficient in (24) could vanish only if
`w'^2-w*w''` were constant.  On every interval where `w` is nonzero, this
identity implies

\[
 w'^2=C+Kw^2.
\]

A nonconstant periodic solution is therefore a single sinusoid.  Such a
profile cannot solve (10) for the compactly supported, vertically multimode
right side `g_epsilon'`.  Hence the fixed correction generated by (10)
self-doubles.

Its scale is

\[
 \boxed{
 \|N(c_2)_{|\xi|=4}\|_Y
 \asymp\mu^4\varepsilon^{3s+5/2}.
 }
\tag{25}
\]

Another optimistic critical inversion would require

\[
 \gamma_4\asymp\mu^4\varepsilon^{3s-3/2}.
\tag{26}
\]

### 4.3 Coupling to the existing `xi=0` fields

B218 also contains the kernel mode

\[
 h=\tau\sin(2y)e_1
\]

and the planar response `q_lin` of `X` size `nu`.  Their interactions with
`c2` lie only in

\[
 (\pm2,\pm2).
\tag{27}
\]

For the smooth kernel mode,

\[
 \|B(h,c_2)\|_Y\asymp\tau\gamma\varepsilon^2.
\tag{28}
\]

For the parity-corrected low--layer structure of `q_lin`, the leading fixed-
profile count is

\[
 \|B(q^{\rm lin},c_2)\|_Y
 \lesssim\gamma\nu\varepsilon^{s+5/2}.
\tag{29}
\]

Most importantly, no interaction containing one `eta=0`, `xi=+-2`
correction can generate an `xi=0`, `eta=4` output.  The correction cannot
remove the independent planar leakage described next.

## 5. The separate planar `eta=4` escalation

The final parity-corrected B218 calculation gives the upper scale

\[
 \boxed{
 \|N_2(q^{\rm lin})_{|\eta|=4}\|_Y
 \lesssim\nu^2\varepsilon^{s+5/2}.
 }
\tag{30}
\]

It is two-sided, with `lesssim` replaced by `asymp`, only when the fixed
low--high Wronskian coefficient is nonzero.  B219 does not assume that
nondegeneracy unless explicitly discussing the saturating power count.

The power `s+5/2` is load-bearing.  Because the original bump is even, the
induced streamfunction is odd about `z=pi`; its low part vanishes to first
order on the critical layer.  Omitting this parity factor would incorrectly
replace (30) by `s+3/2` and create a false regularity threshold.

If the `eta=4` leakage saturates (30) and is corrected only through the
beta-elliptic term, its required `X` size is

\[
 \boxed{
 \nu_4
 \asymp\frac{\nu^2\varepsilon^{s+5/2}}{|\beta|}.
 }
\tag{31}
\]

It creates new planar harmonics `eta=2,6` by interaction with `q_lin` and
`eta=8` by self-interaction.  Unlike the `Q_x` correction cascade, (31) has
no small contraction at the quartic ledger below.  It also does not prove
divergence: the higher-harmonic elliptic factors, phases, and low--high parity
must be recomputed at every step.

The moving-shear product separately generates streamwise `eta=0,4` output:

\[
 \|q^{\rm lin}\cdot\nabla h\|_Y
 \asymp\tau\nu\varepsilon^2.
\tag{32}
\]

This is in a different component from (30), and neither output repairs the
missing streamwise `eta=2` residual of B218.

## 6. Quartic ledger

Retain the B218 choice

\[
 \tau=\delta,
 \qquad
 \beta=\delta^4,
 \qquad
 \varepsilon=\delta^{1/2},
\tag{33}
\]

\[
 \mu=\delta^{(5-s)/2},
 \qquad
 \nu=\delta^{(11/2-s)/2},
 \qquad
 \frac32<s\le3.
\tag{34}
\]

Then

\[
 \boxed{
 \gamma=\delta^{(19/2-s)/2},
 \qquad
 \rho=\delta^{9/4}.
 }
\tag{35}
\]

The correction and its `Q_x` descendants are safely below the state budget.
The full power ledger is

| Quantity | Scale |
|---|---:|
| original tail `r` in `X` | `delta^((5-s)/2)` |
| planar `q2` response in `X` | `delta^((11/2-s)/2)` |
| `xi=2` correction `c2` in `X` | `delta^((19/2-s)/2)` |
| seed--`c2` leakage in `Y` | `delta^((18-s)/2)` |
| optimistic `xi=3` correction in `X` | `delta^((14-s)/2)` |
| `c2` self-leakage in `Y` | `delta^((45/2-s)/2)` |
| optimistic `xi=4` correction in `X` | `delta^((37/2-s)/2)` |
| kernel--`c2` output in `Y` | `delta^((27/2-s)/2)` |
| planar `eta=4` leakage in `Y` | at most `delta^((27/2-s)/2)` |
| planar `eta=4` correction `nu4` in `X` | at most `delta^((11/2-s)/2)` |
| moving-shear streamwise `eta=0,4` output | `delta^((19/2-s)/2)` |
| missing streamwise `eta=2` residual | `delta^3` |
| scalar stress | `delta^4` |

In particular,

\[
 \boxed{\nu_4\lesssim\nu,}
\tag{36}
\]

with comparability in the nondegenerate low--high case.

There is no `s<=5/2` state-budget threshold.  That apparent threshold comes
from omitting the odd-streamfunction parity gain in (30).  With the corrected
power, both `nu` and `nu4` are no larger than `delta` throughout the actual
B218 range `3/2<s<=3`.  The problem is neutral planar propagation, not an
immediate state-size contradiction.

The `xi=2` correction is phase-quadrature stress null, so it does not alter
the leading B218 scalar relation

\[
 \beta^2\asymp\tau\mu^2\varepsilon^{2s+4}.
\tag{37}
\]

## 7. Finite closure versus infinite cascade

Within the successive fixed-profile `A`-correction scheme, finite support
does not close:

1. cancelling `(2,0)` requires a poloidal coefficient;
2. equation (24) generates `(4,0)`;
3. seed--correction interactions generate `|xi|=3`, `eta=1`;
4. every newly inverted poloidal extreme generically self-doubles;
5. the independent planar response generates `eta=4`, and further planar
   interactions generate `eta=6,8,...`.

The `Q_x` side is at least power-contracting by `rho=delta^(9/4)` for each
seed-interaction/inversion step, so an infinite tail is not ruled out by the
Sobolev ledger.  The planar side has `nu4` comparable to `nu`, so the first
harmonic correction has no small parameter.

This is not a global finite-support impossibility theorem.  Additional
blocks can make several pairs land on the same output and can cancel through
phase or polarization.  No argument here excludes such a designed finite
closure, and no infinite correction series is constructed or proved to
converge.  The next falsifiable gate is the joint periodic transmission and
harmonic closure problem, with the streamwise `eta=2` residual retained.

## Truth boundary

- The curl reduction (10), support identities (19)--(24), and self-doubling
  formula are exact.
- The correction size (16) is a fixed-profile local transmission scale, not
  a uniform global inverse theorem.
- The Galerkin table is non-load-bearing and does not prove cutoff
  convergence.
- The parity-corrected `eta=4` upper scale has no `s<=5/2` threshold; a
  two-sided scale additionally requires the stated low--high nondegeneracy.
- The displayed correction scheme has an infinite support graph, but finite
  closure and infinite-chain convergence are both unproved globally.
- No stationary root, quartic theorem or counterexample, branch, trajectory,
  regularity, Clay, or novelty claim is made.

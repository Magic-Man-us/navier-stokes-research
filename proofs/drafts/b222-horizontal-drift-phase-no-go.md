# B222 draft: horizontal-drift phase and mean obstruction

## Status and scope

**EXACT ROOT-SPECIFIC KERNEL NO-GO WITH A FORMAL SIZE AUDIT.**  B221
classifies the sole horizontal-zero escape from its common-profile toroidal
closure theorem: a transverse drift can advect a streamwise `eta=2` shear
and generate only the desired streamwise harmonic.  This note tests that
escape against the actual B218 phase-aligned packet.

The formal correction has a compatible `X` size on the quartic ledger.
Nevertheless, it cannot cancel the B218 failure while retaining the
`282/275` scalar-stress channel.  There are two independent exact reasons:

1. a real horizontal-average drift rotates the streamwise coefficient by
   ninety degrees in transverse Fourier phase, whereas the scalar stress
   uses the aligned phase;
2. the mean-zero phase space forces the drift's vertical mean to vanish,
   whereas the failed streamwise equation has the nonzero `12/275` vertical
   coefficient.

The theorem concerns one real horizontal-average drift acting on the
existing `z`-independent B218 kernel harmonic.  Additional transverse
phases, `z`-dependent streamwise kernels, poloidal modes, and larger kernel
chains are not classified.  Nothing below is a stationary root, branch,
trajectory, regularity theorem, or Clay claim.

## 1. Complex phase convention

Retain

\[
 X=H^{s+2}_{\sigma,0},
 \qquad
 Y=H^s_{\sigma,0},
 \qquad
 \frac32<s\le3.
\tag{1}
\]

Write the positive `eta=2` coefficients of the B218 streamwise kernel and
the vertical component of its planar response as

\[
 h_2=H e^{2iy}e_1,
 \qquad
 q_{3,2}=Q(z)e^{2iy},
\tag{2}
\]

with conjugates imposed for reality.  Here `H` is a nonzero complex
constant with

\[
 |H|\asymp\tau,
\tag{3}
\]

and `Q` is a complex vertical profile.  The B218 phase choice makes the
pairing

\[
 \operatorname{Re}(\overline H Q)
\tag{4}
\]

nonzero after the `g0'`-weighted vertical integration.  Its exact low-mode
combination is

\[
 \frac32\frac8{25}-3\left(-\frac2{11}\right)
 =\frac{282}{275}.
\tag{5}
\]

The corresponding failed streamwise equation contains

\[
 -f'(z)Q(z)e^{2iy}e_1,
\tag{6}
\]

up to the fixed common orientation sign.  Its vertical-zero coefficient has
the nonzero leading combination

\[
 -\frac8{25}-2\left(-\frac2{11}\right)
 =\frac{12}{275}.
\tag{7}
\]

## 2. Exact horizontal-average drift interaction

Add a real horizontal-average kernel coefficient

\[
 k_G=G(z)e_2,
 \qquad G(z)\in\mathbb R.
\tag{8}
\]

It is solenoidal.  Since it has `xi=eta=0`, zero vertical component, and no
`x` dependence,

\[
 DN(f e_1)k_G=0.
\tag{9}
\]

Its only interaction with `h2` is advection in `y`:

\[
 B(k_G,h_2)
 =-(G e_2\mathbin\cdot\nabla)h_2.
\tag{10}
\]

Thus its positive `eta=2` coefficient is exactly

\[
 \boxed{-2iG(z)H e^{2iy}e_1.}
\tag{11}
\]

The drift has no self-interaction, and `h2` does not advect it.

## 3. Phase obstruction to preserving scalar stress

Pointwise cancellation of (6) by (11) requires, up to the fixed orientation
sign,

\[
 \boxed{2iG(z)H+f'(z)Q(z)=0.}
\tag{12}
\]

On every interval where `f'` is nonzero, division by `H f'` gives

\[
 \frac{Q(z)}H=-\frac{2iG(z)}{f'(z)}.
\tag{13}
\]

The right side is purely imaginary because `G` and `f'` are real.  Hence

\[
 \boxed{\operatorname{Re}(\overline H Q(z))=0}
\tag{14}
\]

there.  Continuity extends the identity across the isolated zeros of `f'`.
The scalar-stress pairing carried by this `h2,Q` pair is therefore exactly
zero.

Conversely, rotate the transverse phase so that `H` is real.  The B218
stress-bearing component of `Q` is its real, phase-aligned part.  Equation
(11) is purely imaginary in that convention.  A real `G` can cancel only
the phase-quadrature component of `Q`; it cannot touch the aligned component
which produces (5).  Thus the drift cannot simultaneously cancel the failed
equation and retain the `282/275` stress.

## 4. Independent vertical-mean obstruction

The phase space in (1) has zero total spatial mean.  Since (8) is constant
in `x,y`, admissibility requires

\[
 \boxed{\widehat G(0)=0.}
\tag{15}
\]

The B218 kernel coefficient `H` is independent of `z`.  Therefore (11) has
vertical-zero coefficient

\[
 -2iH\widehat G(0)=0.
\tag{16}
\]

But the failed coefficient (6) has the nonzero asymptotic (7).  Consequently
even cancellation of only the decisive vertical-zero coefficient is
impossible inside the mean-zero phase space.

This obstruction is independent of (14).  Allowing a nonzero mean for `G`
would violate the phase space; subtracting that mean removes exactly the
part needed to affect (7).

## 5. Formal size if both exact constraints are ignored

The size calculation is useful only to identify the nature of the failure.
Formally solving (12) gives

\[
 G_{\rm formal}
 =-\frac{f'Q}{2iH}.
\tag{17}
\]

The B218 fixed-profile decomposition has

\[
 \|f'Q\|_Y
 \asymp\nu\varepsilon^{s+1/2}.
\tag{18}
\]

Its high-layer contribution in `X` has the formal scale

\[
 \|f'Q\|_X
 \asymp\nu\varepsilon^2,
\tag{19}
\]

while the fixed low modes are smaller in `X` for `s>3/2`.  Equations
(3), (17)--(19) give

\[
 \|G_{\rm formal}\|_Y
 \asymp\frac\nu\tau\varepsilon^{s+1/2},
 \qquad
 \|G_{\rm formal}\|_X
 \asymp\frac\nu\tau\varepsilon^2.
\tag{20}

On the quartic ledger

\[
 \tau=\delta,
 \qquad
 \beta=\delta^4,
 \qquad
 \varepsilon=\delta^{1/2},
 \qquad
 \mu=\delta^{(5-s)/2},
 \qquad
 \nu=\delta^{(11/2-s)/2},
\tag{21}
\]

this becomes

\[
 \boxed{
 \|G_{\rm formal}\|_Y\asymp\delta^2,
 \qquad
 \|G_{\rm formal}\|_X\asymp\nu.
 }
\tag{22}
\]

Thus size is not the obstruction: `nu<=delta` throughout the B218 range.
The failure is the exact phase and mean geometry in Sections 3--4.

Equation (19) is a fixed-profile scaling statement, not a uniform estimate
over arbitrary planar responses.  It is non-load-bearing for the no-go.

## 6. Every first interaction of the formal drift

This section continues to ignore the exact obstructions solely to record the
closure cost.

### 6.1 Existing streamwise kernel

Equation (11) is the only `G`--`h` output.  It stays in the streamwise
`eta=2` block and has

\[
 \|B(k_G,h)\|_Y
 \asymp\tau\|G\|_Y
 \asymp\nu\varepsilon^{s+1/2}
 =\delta^3.
\tag{23}

There is no `eta=0` or `eta=4` companion from this pair.

### 6.2 Original nonzero-streamwise packet

Every B218 seed coefficient is toroidal and has zero vertical component.
It cannot differentiate `G(z)`.  Hence the cross term is exactly

\[
 \boxed{B(k_G,r)=-G\partial_y r.}
\tag{24}
\]

It returns only to the original

\[
 (\pm1,\pm1)
\tag{25}
\]

blocks and creates no new horizontal shell.  The fixed-profile low--layer
count gives

\[
 \|B(k_G,r)\|_Y
 \lesssim
 \frac{\mu\nu}{\tau}\varepsilon^{s+7/2}.
\tag{26}
\]

On (21), this is

\[
 \delta^{6-s/2}.
\tag{27}
\]

### 6.3 Existing planar response

In planar `(y,z)` coordinates write

\[
 q=(q_2,q_3),
 \qquad
 k_G=(G,0).
\tag{28}
\]

Their exact raw planar interaction is

\[
 \boxed{
 B_2(k_G,q)
 =-P_2\left(G\partial_yq+q_3G'e_2\right).
 }
\tag{29}

It remains in the planar `eta=2` block.  The fixed-profile low--low and
low--layer counts give the non-load-bearing upper scaling

\[
 \|B_2(k_G,q)\|_Y
 \lesssim
 \frac{\nu^2}{\tau}
 \left(
 \varepsilon^{2s+1}
 +\varepsilon^{s+7/2}
 \right).
\tag{30}

Under (21), the two displayed terms are

\[
 \delta^5,
 \qquad
 \delta^{25/4-s/2},
\tag{31}

respectively.  The larger upper-bound term is `delta^5` for `s<=5/2` and
the second for `s>=5/2`.  Both upper-bound powers are larger than the beta-
elliptic planar scale

\[
 |\beta|\nu=\delta^{27/4-s/2}.
\tag{32}

Thus (30) does not place the formal drift interaction below the beta-
elliptic scale.  It supplies no lower bound, nonvanishing coefficient, or
proof that a new planar correction is required.

### 6.4 Vanishing interactions

The exact identities

\[
 N(k_G)=0,
 \qquad
 B(k_G,f(z)e_1)=0
\tag{33}

hold because neither field differentiates the other in a direction on which
it depends.  The drift is in the kernel (9), but the stationary beta term
would still contribute `beta(L-lambda)k_G`.

## Verdict

The B221 horizontal-zero drift is an exact algebraic closure mechanism, but
it cannot repair the B218 quartic threat:

- its `eta=2` output is phase-quadrature to the stress-bearing channel;
- exact cancellation forces the `h,q` scalar stress to vanish;
- mean-zero removes the vertical coefficient needed to cancel `12/275`;
- even if those constraints are ignored, the available planar estimate does
  not prove that the drift interaction is below its beta-elliptic term.

The next kernel attempt must add genuinely new phase or vertical structure,
not merely the real horizontal-average drift acting on the existing B218
kernel harmonic.

## Truth boundary

- The phase identity (12)--(14), vertical-mean obstruction (15)--(16), and
  interaction formulas (24), (29), (33) are exact.
- The norm powers in Sections 5--6 are fixed-profile formal scalings and are
  not used to prove the no-go.
- The theorem does not exclude a second transverse phase, a `z`-dependent
  streamwise kernel, poloidal modes, or a larger kernel chain.
- No stationary root, quartic theorem or counterexample, branch, trajectory,
  regularity, Clay, or novelty claim is made.

# B217 draft: forced streamwise-zero chain coercivity

## Status and scope

**EXACT REDUCTION AND EXPLICIT NONROOT WITNESS.**  This note studies the
streamwise-zero Hamiltonian chain left open by B216.  It proves an exact
positive-square identity for the planar part of the `xi=0` equation, gives
an explicit quantitative spectral gap near the base shear, and constructs
the smallest phase-aligned `xi`/`-xi` forcing pair showing why that identity
does not close the mixed estimate `(M)` from the separate B216 gate.

The unforced consequence is a quantitative residual refinement of B209's
already proved qualitative `2D3C` shell obstruction.  The forced example
closes only the projected planar equation.  It is not a stationary root.
The first equations it fails are identified below.

Work on the normalized `2pi`-periodic cube.  Put

\[
L=-\Delta,
\qquad
N(v)=-P((v\cdot\nabla)v),
\]

\[
v_0=f(z)e_1,
\qquad
f(z)=\cos z+\cos2z,
\qquad
\lambda_0=\lambda(v_0)=\frac52,
\]

and

\[
g_0=(L-\lambda_0)v_0
=\frac32(\cos2z-\cos z)e_1,
\qquad
\|v_0\|_2=1,
\qquad
\|g_0\|_2=\frac32.
\tag{1}
\]

Fix `s>3/2` and retain

\[
X=H^{s+2}_{\sigma,0}(\mathbb T^3),
\qquad
Z=H^{s+1}_{\sigma,0}(\mathbb T^3),
\qquad
Y=H^s_{\sigma,0}(\mathbb T^3).
\tag{2}
\]

No statement below concerns a Navier--Stokes trajectory.

## 1. Exact forced `2D3C` split

Let `P_x` be streamwise averaging and `Q_x=I-P_x`.  Decompose an arbitrary
solenoidal field as

\[
v=a+r,
\qquad
a=P_xv=(S,q),
\qquad
q=(q_2,q_3),
\qquad
r=Q_xv.
\tag{3}
\]

Here `S` is the streamwise scalar and `q` is divergence free on the `yz`
torus.  Since `a` has streamwise frequency zero while `r` has none,
frequency conservation gives

\[
P_xB(a,r)=0,
\qquad
P_xN(v)=N(a)+P_xN(r).
\tag{4}
\]

On `xi=0`, the three-dimensional Leray projection is the identity on the
first component and the planar Leray projection `P_2` on the last two.
Consequently

\[
N(a)=\left(-q\cdot\nabla_{y,z}S,\,N_2(q)\right),
\qquad
N_2(q)=-P_2(q\cdot\nabla_{y,z}q).
\tag{5}
\]

Define the forcing produced by the streamwise-nonzero modes by

\[
\mathcal R=P_xN(r)=(\mathcal R_1,\mathcal R_q).
\tag{6}
\]

For an exact stationary root

\[
N(v)=\beta(L-\lambda(v))v,
\tag{7}
\]

the projected equations are exactly

\[
-q\cdot\nabla S+\mathcal R_1
=\beta(L-\lambda)S,
\tag{8}
\]

\[
N_2(q)+\mathcal R_q
=\beta(L-\lambda)q.
\tag{9}
\]

Thus the remaining `xi=0` problem in a full three-dimensional root is
forced.  The unforced B209 classification cannot simply be applied to it.

## 2. Forced energy--enstrophy square identity

For every sufficiently regular planar divergence-free `q`, the two standard
two-dimensional cancellations are

\[
(N_2(q),q)=0,
\qquad
(N_2(q),Lq)=0.
\tag{10}
\]

The first is energy conservation.  For the second, put
`omega=curl_(y,z) q`.  Then

\[
\operatorname{curl}N_2(q)=-q\cdot\nabla\omega
\]

and periodic integration gives

\[
(N_2(q),Lq)
=-\int(q\cdot\nabla\omega)\omega=0.
\]

Pairing (9) with `(L-lambda)q` and using both cancellations proves the exact
identity

\[
\boxed{
(\mathcal R_q,(L-\lambda)q)
=\beta\|(L-\lambda)q\|_2^2.
}
\tag{11}
\]

This is a full multiblock identity: no Fourier support assumption and no
division by `beta` enter its proof.  In Fourier variables

\[
q=\sum_{k\in\mathbb Z^2}\widehat q_k e^{ik\cdot(y,z)},
\qquad
\mathcal R_q=\sum_k\widehat{\mathcal R}_{q,k}e^{ik\cdot(y,z)},
\]

it reads

\[
\beta\sum_k(|k|^2-\lambda)^2|\widehat q_k|^2
=\sum_k(|k|^2-\lambda)
\operatorname{Re}
\left(
\widehat{\mathcal R}_{q,k}\cdot\overline{\widehat q_k}
\right).
\tag{12}
\]

Therefore only a forcing mode with the same wavevector and a nonorthogonal
phase can support a given planar mode.

## 3. Explicit spectral gap near the base

The qualitative unforced consequence of (11) is already contained in B209.
The following constant is a quantitative refinement useful for the forced
problem.

Let

\[
e=v-v_0,
\qquad
\delta=\|e\|_X\le\frac1{10}.
\]

Since the `X` norm controls `H^1`, expansion around the Rayleigh quotient
gives

\[
\lambda(v)-\frac52
=\frac{2(e,g_0)+(e,(L-\frac52)e)}{\|v\|_2^2}.
\tag{13}
\]

Using (1), `||v||_2>=1-delta`, and the deliberately nonsharp bound

\[
|(e,(L-\tfrac52)e)|
\le\|\nabla e\|_2^2+\frac52\|e\|_2^2
\le\frac72\delta^2,
\]

one obtains

\[
\left|\lambda(v)-\frac52\right|
\le
\frac{3\delta+\frac72\delta^2}{(1-\delta)^2}
\le\frac{67}{162}.
\tag{14}
\]

The planar torus spectrum is

\[
\sigma(L_{y,z})
=\{m^2+n^2:(m,n)\in\mathbb Z^2\}.
\]

There is no shell strictly between `2` and `4`.  Equation (14) therefore
implies

\[
\lambda(v)\in
\left[\frac{169}{81},\frac{236}{81}\right]
\subset(2,3),
\qquad
\boxed{
\operatorname{dist}(\lambda(v),\sigma(L_{y,z}))
\ge\frac7{81}.
}
\tag{15}
\]

Combining (11), Cauchy--Schwarz, and (15) gives the quantitative forced
coercivity estimate

\[
\boxed{
|\beta|\frac7{81}\|q\|_2
\le\|\mathcal R_q\|_2.
}
\tag{16}
\]

If `mathcal R_q=0` and `beta!=0`, then `q=0`.  Equation (8) then says that
`S` is a scalar Laplacian eigenfunction.  This is again impossible under
(15).  Hence every exact, sufficiently close, purely `x`-independent root
has `beta=0`.  This last qualitative statement is B209's result, not a new
B217 theorem.

## 4. What (16) gives for a full root

The scalar stress of the `x`-independent piece is

\[
\mathcal Q_0(a)
=\frac{(N_1(a),g_0)}{\|g_0\|_2^2}
=\frac49\left\langle g_0'S' q_3\right\rangle,
\tag{17}
\]

where

\[
S'=S-\langle S\rangle_y.
\]

Indeed, the `y` average of `q_3` is constant in `z` by incompressibility and
is zero by the ambient mean-zero condition.  Periodic integration gives

\[
-(g_0,q\cdot\nabla S)=(g_0'S,q_3)=(g_0'S',q_3).
\]

For `delta<=1/10`, equations (16)--(17) imply only

\[
|\beta|\,|\mathcal Q_0(a)|
\le C_s\delta\|\mathcal R_q\|_2.
\tag{18}
\]

The distinction remains after importing the qualitative B214 compactness
modulus.  Its normalized nonkernel estimate implies for the streamwise-
nonzero tail

\[
\|r\|_Z
\le\delta\,\omega_s(C_s\delta).
\tag{19}
\]

Since `Z times Z -> Y` under the Navier--Stokes bilinear map,

\[
\|\mathcal R_q\|_2
\le C_s\delta^2\omega_s(C_s\delta)^2.
\tag{20}
\]

Consequently

\[
|\beta|\|q\|_2
\le C_s\delta^2\omega_s(C_s\delta)^2,
\tag{21}
\]

\[
|\beta|\,|\mathcal Q_0(a)|
\le C_s\delta^3\omega_s(C_s\delta)^2.
\tag{22}
\]

Estimate `(M)` needs a division-free bound on the normalized mixed stress.
Equations (21)--(22) do not provide one.  Dividing them by `beta` is not
uniform near the stationary root `beta=0`.  Thus the exact square identity
reduces the forced loophole to a forcing estimate but does not close `(M)`.

## 5. Exact phase-aligned forcing witness

The beta-division loss in Section 4 is not an artifact of Cauchy--Schwarz.
Fix a finite set `J` of positive `y` frequencies and define

\[
r(x,y,z)
=\left(
0,
A\cos x,
\sum_{j\in J}B_j\sin(jy-x)
\right).
\tag{23}
\]

This field is real and divergence free.  Its exact Fourier support is

\[
(\pm1,0,0),
\qquad
(-1,j,0),(1,-j,0),
\quad j\in J.
\tag{24}
\]

Because every component is independent of `z`, Leray leaves the third
component of the nonlinearity unchanged.  Direct calculation gives

\[
(r\cdot\nabla)r
=\left(
0,
0,
A\cos x\sum_{j\in J}jB_j\cos(jy-x)
\right)
\]

and hence

\[
\boxed{
(P_xN(r))_{y,z}
=-\frac A2\sum_{j\in J}jB_j\cos(jy)e_3.
}
\tag{25}
\]

The discarded streamwise-nonzero outputs have wavevectors
`(2,-j,0)` and `(-2,j,0)`.

Now put

\[
q(y,z)=\sum_{j\in J}C_j\cos(jy)e_3.
\tag{26}
\]

Then `q` is divergence free and `N_2(q)=0` exactly.  The forced planar
equation (9) closes mode by mode if and only if

\[
\boxed{
-\frac{AjB_j}{2}
=\beta(j^2-\lambda)C_j,
\qquad j\in J.
}
\tag{27}
\]

The forcing and `q` have the same cosine phase, so every corresponding term
in (12) is nonzero.  Equations (25)--(27) exactly saturate the algebraic
scaling

\[
|\beta|\,|q|\asymp|r|^2
\tag{28}
\]

at fixed frequencies.  If `|q|` has the ambient perturbation size `delta`
and `|beta|` is of order `delta^p`, the two input amplitudes may both have
size

\[
|A|\asymp|B_j|\asymp\delta^{(p+1)/2}.
\tag{29}
\]

They are `delta^2` for cubic beta scaling and `delta^(5/2)` for quartic
scaling.  Such sizes are compatible with a streamwise-nonzero tail that is
flat relative to the leading `xi=0` perturbation.  Therefore no additional
power follows from the planar pairings alone.

## 6. First failure of the forcing witness

The family (23)--(27) is not a root.  At fixed Fourier support its first
failure is the streamwise-nonzero equation.  For example, the
`(+-1,0,0)` component satisfies

\[
DN(v_0)\bigl(A\cos x\,e_2\bigr)
=A f(z)\sin x\,e_2,
\tag{30}
\]

up to the harmless sign convention for the amplitude `A`.  Its norm is
`Theta(|A|)`.  At a nearby root the beta term, perturbative cross terms, and
the quadratic forcing are only

\[
O((|\beta|+\delta)|A|+|r|^2)
\tag{31}
\]

on this fixed-mode ansatz.  They cannot cancel (30) as `delta` tends to
zero.  A genuine construction would have to replace (23) by a
streamwise-nonzero quasimode chain and close every new output.  No such
replacement is made here.

## 7. Smallest `1+1=2` streamwise chain and its leakage

It is useful to grant the planar forcing and inspect the smallest two-block
streamwise equation separately.  Put

\[
q=(0,0,C_1\cos y+C_2\cos2y),
\tag{32}
\]

\[
S=f(z)+b(z)\cos y+a(z)\cos2y,
\qquad
C_1C_2\ne0.
\tag{33}
\]

Again `N_2(q)=0`.  The moving-shear term in (8) is

\[
E=q\cdot\nabla S
=(C_1\cos y+C_2\cos2y)
(f'+b'\cos y+a'\cos2y).
\tag{34}
\]

Using the elementary cosine product identities, its harmonics are

\[
\begin{aligned}
E_0&=\frac12(C_1b'+C_2a'),\\
E_1&=C_1f'+\frac12(C_2b'+C_1a'),\\
E_2&=C_2f'+\frac12C_1b',\\
E_3&=\frac12(C_2b'+C_1a'),\\
E_4&=\frac12C_2a'.
\end{aligned}
\tag{35}
\]

The right side `beta(L-lambda)S` has no `eta=3` or `eta=4` harmonic.  If
the streamwise forcing `mathcal R_1` also has none, its highest equation is

\[
E_4=0.
\]

Since `C_2!=0`, this forces `a'=0`.  The next equation `E_3=0` then forces
`b'=0`, after which

\[
E_2=C_2f'\ne0.
\tag{36}
\]

Thus the smallest internally generated `1+1=2` return chain leaks first into
`eta=4`, then into `eta=3`.  Removing those two harmonics does not close the
chain: it leaves the phase-aligned residual (36), which requires an external
`mathcal R_1` forcing in `eta=2`.  The beta term cannot supply its `f'(z)`
profile once `a'=0`, because `(L-lambda)(a cos(2y))` is then independent of
`z`.  Moreover, `a` and `b` become constant under the leakage constraints,
so the ansatz's scalar stress

\[
\mathcal Q_0
=\frac29\int g_0'(C_1b+C_2a)\,dz
\tag{37}
\]

vanishes as well.

This is a no-go only for an internally closed two-harmonic ansatz.  Under
the weaker assumption that `mathcal R_1` vanishes only in harmonics `3` and
`4`, the calculation reduces closure to a necessary external `eta=2`
forcing; it does not exclude that forcing.  Allowing forced harmonics
returns to the unresolved full problem.

## 8. Verdict and next gate

The exact forced identity (11) is the sharp honest replacement for the
unforced B209 shell argument.  It supplies a squared spectral defect and the
explicit coercivity constant `7/81`, but it controls `beta*q`, not `q`.
The witness (23)--(29) proves that the forcing can be phase aligned and can
saturate this product scaling.  Therefore the identity alone does not prove
the B216 mixed estimate `(M)`.

A falsifiable next step is to combine streamwise-nonzero quasimodes in
opposite `xi` blocks and measure both generated forcings

\[
(\mathcal R_1,\mathcal R_q)=P_xN(r)
\]

against their full `Q_x` residual.  A useful theorem would need a joint
estimate that gains a power beyond

\[
\|\mathcal R_q\|_2\lesssim\|r\|_Z^2
\]

when `mathcal R_q` is phase aligned with a stress-carrying `q`, while also
controlling the `eta=3,4,...` streamwise leakage.  The explicit witness shows
that no such gain can come from energy/enstrophy or Fourier phase selection
alone.

## Truth boundary

- The square identity and the constant `7/81` are exact.
- The pure `xi=0` qualitative no-root consequence is a refinement of B209,
  not a new qualitative result.
- The forcing witness solves only the projected planar equation.
- The two-harmonic calculation is an internally closed ansatz no-go and an
  external-forcing reduction, not a multiblock theorem.
- Estimate `(M)` is not proved or disproved.
- No quartic stationary-root bound, stationary root, or branch is produced.
- No continuation, trajectory, global-regularity, Clay, or novelty claim is
  made.
